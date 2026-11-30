package com.music.recommendation.common;

import com.music.recommendation.entity.User;
import com.music.recommendation.repository.UserRepository;
import org.springframework.boot.context.event.ApplicationReadyEvent;
import org.springframework.context.ApplicationContext;
import org.springframework.context.ApplicationContextAware;
import org.springframework.context.annotation.Lazy;
import org.springframework.context.event.EventListener;
import org.springframework.security.core.Authentication;
import org.springframework.security.core.context.SecurityContextHolder;
import org.springframework.stereotype.Component;

/**
 * 安全上下文工具类
 * 统一封装「从 SecurityContext 获取当前登录用户」的兼容逻辑。
 *
 * 项目有两种认证方式：
 *   1. JWT Token（小程序） —— JwtAuthFilter 注入 principal 为 entity.User
 *   2. 表单登录（Web Thymeleaf） —— Spring Security 注入 principal 为 UserDetails
 *
 * 调用方无需关心差异，直接使用静态方法即可。
 */
@Component
public class SecurityUtils implements ApplicationContextAware {

    private static volatile ApplicationContext applicationContext;

    private final UserRepository userRepository;

    public SecurityUtils(@Lazy UserRepository userRepository) {
        this.userRepository = userRepository;
    }

    @Override
    public void setApplicationContext(ApplicationContext ctx) {
        applicationContext = ctx;
    }

    // ========== 实例方法（供 Bean 内部使用） ==========

    /** 从 SecurityContext 解析完整的 entity.User（同时支持 JWT / 表单登录） */
    public User resolveCurrentUser() {
        Authentication auth = SecurityContextHolder.getContext().getAuthentication();
        if (auth == null) return null;
        Object principal = auth.getPrincipal();

        // JWT 路径：JwtAuthFilter 直接把 entity.User 塞进 principal
        if (principal instanceof User u) return u;

        // 表单登录路径：Spring Security 把 UserDetails 作为 principal
        // 查库拿到完整的 entity.User
        if (principal instanceof org.springframework.security.core.userdetails.User ud) {
            return userRepository.findByUsername(ud.getUsername()).orElse(null);
        }

        return null;
    }

    public Long resolveCurrentUserId() {
        User user = resolveCurrentUser();
        return user != null && user.getId() != null ? user.getId() : 0L;
    }

    public boolean resolveIsAuthenticated() {
        Authentication auth = SecurityContextHolder.getContext().getAuthentication();
        return auth != null
                && auth.isAuthenticated()
                && !(auth.getPrincipal() instanceof String); // 匿名用户 principal 为 "anonymousUser"
    }

    // ========== 静态便捷方法（保持与原有调用方的兼容性） ==========

    public static User getCurrentUser() {
        SecurityUtils bean = getBean();
        return bean != null ? bean.resolveCurrentUser() : null;
    }

    public static Long getCurrentUserId() {
        SecurityUtils bean = getBean();
        return bean != null ? bean.resolveCurrentUserId() : 0L;
    }

    public static boolean isAuthenticated() {
        SecurityUtils bean = getBean();
        return bean != null && bean.resolveIsAuthenticated();
    }

    private static SecurityUtils getBean() {
        try {
            if (applicationContext != null) {
                return applicationContext.getBean(SecurityUtils.class);
            }
        } catch (Exception ignored) {}
        return null;
    }
}
