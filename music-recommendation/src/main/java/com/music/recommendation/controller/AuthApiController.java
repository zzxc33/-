package com.music.recommendation.controller;

import com.music.recommendation.common.ApiResponse;
import com.music.recommendation.entity.User;
import com.music.recommendation.service.UserService;
import jakarta.annotation.PostConstruct;
import jakarta.annotation.PreDestroy;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.http.HttpStatus;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.server.ResponseStatusException;

import java.util.HashMap;
import java.util.Map;
import java.util.UUID;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.Executors;
import java.util.concurrent.ScheduledExecutorService;
import java.util.concurrent.TimeUnit;

/**
 * 小程序认证 API（简化版 Token 方案 + 暴力破解防护）
 *
 * 安全改造（2026-10-26）：
 *   1. 暴力破解防护：同一 username 连续 5 次密码错误 → 锁定 60 秒
 *   2. Token 过期自动清理：后台定时扫描 TOKENS 池，移除过期条目，防止 OOM
 *
 * 注：全部基于内存存储。生产环境应换 Redis + 分布式限流框架。
 */
@RestController
@RequestMapping("/api/auth")
public class AuthApiController {

    private static final Logger log = LoggerFactory.getLogger(AuthApiController.class);

    private final UserService userService;

    // ==================== Token 存储 ====================
    private static final Map<String, User> TOKENS = new ConcurrentHashMap<>();
    private static final Map<String, Long> TOKEN_CREATED = new ConcurrentHashMap<>();
    /** Token 有效期：7 天（毫秒） */
    private static final long TOKEN_TTL = 7L * 24 * 60 * 60 * 1000;

    // ==================== 暴力破解防护 ====================
    /** 每个 username 的连续失败次数 */
    private static final Map<String, Integer> FAILED_ATTEMPTS = new ConcurrentHashMap<>();
    /** 每个 username 的锁定截止时间（epoch ms），超过这个时间才允许再次登录 */
    private static final Map<String, Long> LOCKED_UNTIL = new ConcurrentHashMap<>();
    /** 连续失败多少次后触发锁定 */
    private static final int MAX_LOGIN_FAILURES = 5;
    /** 锁定持续时间：60 秒 */
    private static final long LOCKOUT_MS = 60L * 1000;

    // ==================== Token 清理 ====================
    private ScheduledExecutorService tokenCleaner;

    public AuthApiController(UserService userService) {
        this.userService = userService;
    }

    @PostConstruct
    public void startCleanupTask() {
        // 每 10 分钟扫一次 TOKENS 池，移除过期条目 + 清理陈旧的锁定记录
        tokenCleaner = Executors.newSingleThreadScheduledExecutor(r -> {
            Thread t = new Thread(r, "token-cleaner");
            t.setDaemon(true);
            return t;
        });
        tokenCleaner.scheduleAtFixedRate(() -> {
            long now = System.currentTimeMillis();
            // 清理过期 Token
            int removed = 0;
            for (Map.Entry<String, Long> e : TOKEN_CREATED.entrySet()) {
                if (now - e.getValue() > TOKEN_TTL) {
                    TOKENS.remove(e.getKey());
                    TOKEN_CREATED.remove(e.getKey());
                    removed++;
                }
            }
            // 清理陈旧的锁定记录（已过期的 username 从 FAILED_ATTEMPTS 中删掉）
            LOCKED_UNTIL.entrySet().removeIf(e -> now > e.getValue());
            log.debug("[AuthCleanup] 清理过期 Token {} 条，当前 Token 池 {} 条，活跃锁定 {} 个",
                    removed, TOKENS.size(), LOCKED_UNTIL.size());
        }, 10, 10, TimeUnit.MINUTES);
        log.info("[Auth] Token 过期定时清理器已启动");
    }

    @PreDestroy
    public void stopCleanupTask() {
        if (tokenCleaner != null) {
            tokenCleaner.shutdownNow();
        }
    }

    // ==================== 端点 ====================

    /** 注册 */
    @PostMapping("/register")
    public ApiResponse<Map<String, Object>> register(@RequestBody Map<String, String> body) {
        String username = body.get("username");
        String password = body.get("password");
        String email = body.get("email");

        if (username == null || username.length() < 2)
            throw new ResponseStatusException(HttpStatus.BAD_REQUEST, "用户名至少 2 个字符");
        if (password == null || password.length() < 6)
            throw new ResponseStatusException(HttpStatus.BAD_REQUEST, "密码至少 6 位");

        boolean ok = userService.register(username, password, email);
        if (!ok) throw new ResponseStatusException(HttpStatus.CONFLICT, "用户名已存在");

        // 注册成功自动登录
        return login(body);
    }

    /**
     * 登录（含暴力破解防护）
     *
     * 流程：
     *   1. 检查 username 是否处于锁定期 → 是则返回 429
     *   2. 用户名不存在 / 密码错误 → 累加失败次数，满 5 次触发锁定
     *   3. 登录成功 → 重置该 username 的失败计数
     */
    @PostMapping("/login")
    public ApiResponse<Map<String, Object>> login(@RequestBody Map<String, String> body) {
        String username = body.get("username");
        String password = body.get("password");

        if (username == null || password == null)
            throw new ResponseStatusException(HttpStatus.BAD_REQUEST, "用户名和密码不能为空");

        // ① 锁定检查：该 username 是否在冷却期？
        Long lockedUntil = LOCKED_UNTIL.get(username);
        if (lockedUntil != null && System.currentTimeMillis() < lockedUntil) {
            long remainSec = (lockedUntil - System.currentTimeMillis()) / 1000;
            log.warn("[Auth] 账号 {} 被锁定，剩余 {} 秒", username, remainSec);
            throw new ResponseStatusException(HttpStatus.TOO_MANY_REQUESTS,
                    "登录尝试过于频繁，请 " + remainSec + " 秒后再试");
        }
        // 锁定已过期 → 清除记录
        LOCKED_UNTIL.remove(username);

        // ② 凭据验证
        User user = userService.findByUsername(username).orElse(null);
        boolean authenticated = user != null && userService.checkPassword(password, user.getPassword());

        if (!authenticated) {
            int failures = FAILED_ATTEMPTS.merge(username, 1, Integer::sum);
            log.warn("[Auth] 登录失败: username={}, 累计失败次数={}", username, failures);

            if (failures >= MAX_LOGIN_FAILURES) {
                long lockUntil = System.currentTimeMillis() + LOCKOUT_MS;
                LOCKED_UNTIL.put(username, lockUntil);
                log.warn("[Auth] 账号 {} 触发 {} 秒锁定（{} 次连续失败）",
                        username, LOCKOUT_MS / 1000, failures);
                // 达到阈值才"清零"计数，方便后续继续累加
                FAILED_ATTEMPTS.remove(username);
                throw new ResponseStatusException(HttpStatus.TOO_MANY_REQUESTS,
                        "密码错误次数过多，账号已被锁定 " + (LOCKOUT_MS / 1000) + " 秒");
            }
            throw new ResponseStatusException(HttpStatus.UNAUTHORIZED,
                    "用户名或密码错误（剩余 " + (MAX_LOGIN_FAILURES - failures) + " 次尝试机会）");
        }

        // ③ 登录成功 → 重置失败计数 + 生成 Token
        FAILED_ATTEMPTS.remove(username);

        String token = UUID.randomUUID().toString().replace("-", "");
        TOKENS.put(token, user);
        TOKEN_CREATED.put(token, System.currentTimeMillis());

        Map<String, Object> data = new HashMap<>();
        data.put("token", token);
        data.put("user", toPublicUser(user));
        log.info("[Auth] 登录成功: username={}", username);
        return ApiResponse.ok(data);
    }

    /** 登出 */
    @PostMapping("/logout")
    public ApiResponse<Map<String, Object>> logout(
            @RequestHeader(value = "Authorization", required = false) String auth) {
        if (auth != null && auth.startsWith("Bearer ")) {
            String token = auth.substring(7);
            TOKENS.remove(token);
            TOKEN_CREATED.remove(token);
        }
        return ApiResponse.ok(Map.of("success", true));
    }

    /** 根据 Token 获取当前用户信息 */
    @GetMapping("/me")
    public ApiResponse<Map<String, Object>> me(
            @RequestHeader(value = "Authorization", required = false) String auth) {
        User user = resolveUser(auth);
        if (user == null) {
            throw new org.springframework.web.server.ResponseStatusException(
                    org.springframework.http.HttpStatus.UNAUTHORIZED, "未登录或 Token 已过期");
        }
        return ApiResponse.ok(toPublicUser(user));
    }

    /** 工具方法：从 Authorization 头解析用户（含过期自动清理） */
    public static User resolveUser(String auth) {
        if (auth == null || !auth.startsWith("Bearer ")) return null;
        String token = auth.substring(7);
        Long created = TOKEN_CREATED.get(token);
        if (created == null) return null;
        if (System.currentTimeMillis() - created > TOKEN_TTL) {
            TOKENS.remove(token);
            TOKEN_CREATED.remove(token);
            return null;
        }
        return TOKENS.get(token);
    }

    /**
     * 🔴 Bug #7 修复：使指定用户的所有 Token 立即失效
     *
     * 调用场景：密码修改、账户被禁用、管理员强制登出等
     * （密码泄露后，攻击者持有的旧 Token 必须一并作废）
     *
     * @param userId 用户 ID
     * @return 被失效的 Token 数量
     */
    public static int invalidateTokensForUser(Long userId) {
        if (userId == null) return 0;
        int removed = 0;
        // 遍历 TOKENS 找属于该用户的 token（ConcurrentHashMap 迭代安全）
        for (Map.Entry<String, User> entry : TOKENS.entrySet()) {
            User u = entry.getValue();
            if (u != null && userId.equals(u.getId())) {
                TOKENS.remove(entry.getKey());
                TOKEN_CREATED.remove(entry.getKey());
                removed++;
            }
        }
        if (removed > 0) {
            log.info("[Auth] 已失效用户 {} 的 {} 个 Token", userId, removed);
        }
        return removed;
    }

    /** 脱敏后的用户信息（不返回密码） */
    private Map<String, Object> toPublicUser(User user) {
        Map<String, Object> u = new HashMap<>();
        u.put("id", user.getId());
        u.put("username", user.getUsername());
        u.put("nickname", user.getNickname());
        u.put("email", user.getEmail());
        u.put("phone", user.getPhone());
        u.put("role", user.getRole());
        u.put("avatarUrl", user.getAvatarUrl());
        return u;
    }
}
