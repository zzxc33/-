package com.music.recommendation.controller;

import com.music.recommendation.common.ApiResponse;
import com.music.recommendation.common.SecurityUtils;
import com.music.recommendation.entity.Song;
import com.music.recommendation.entity.User;
import com.music.recommendation.service.PlaylistService;
import com.music.recommendation.service.SongService;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.HashMap;
import java.util.List;
import java.util.Map;

/**
 * 小程序/H5 端 REST API
 * 统一返回 JSON，路径前缀 /api
 */
@RestController
@RequestMapping("/api")
public class MusicApiController {

    private final SongService songService;
    private final PlaylistService playlistService;

    public MusicApiController(SongService songService,
                              PlaylistService playlistService) {
        this.songService = songService;
        this.playlistService = playlistService;
    }

    // ==================== 首页聚合接口 ====================

    /**
     * 首页一次性返回：推荐 + 热门 + 最新 + 风格
     * 安全改造：登录时 userId 以安全上下文为准，忽略前端传入（防止篡改他人身份获取个性化推荐）
     */
    @GetMapping("/home")
    public ApiResponse<Map<String, Object>> home(
            @RequestParam(required = false, defaultValue = "0") Long userId) {
        Long effectiveUserId = SecurityUtils.isAuthenticated() ? SecurityUtils.getCurrentUserId() : userId;
        Map<String, Object> data = new HashMap<>();
        data.put("recommend", songService.getRecommendedSongs(effectiveUserId, 12));
        data.put("hot", songService.getHotSongs(10));
        data.put("new", songService.getNewSongs(10));
        data.put("genres", songService.getAllGenres());
        return ApiResponse.ok(data);
    }

    // ==================== 推荐 ====================

    @GetMapping("/recommend")
    public ApiResponse<List<?>> recommend(
            @RequestParam(required = false, defaultValue = "0") Long userId,
            @RequestParam(required = false, defaultValue = "12") int limit) {
        // 登录时用真实身份，防止通过 userId 参数窥探他人推荐列表
        Long effectiveUserId = SecurityUtils.isAuthenticated() ? SecurityUtils.getCurrentUserId() : userId;
        return ApiResponse.ok(songService.getRecommendedSongs(effectiveUserId, limit));
    }

    // ==================== 歌曲 ====================

    @GetMapping("/songs")
    public ApiResponse<Map<String, Object>> songs(
            @RequestParam(required = false, defaultValue = "0") int page,
            @RequestParam(required = false, defaultValue = "20") int size) {
        int safePage = Math.max(page, 0);
        int safeSize = Math.min(Math.max(size, 1), 50);
        Map<String, Object> data = new HashMap<>();
        data.put("songs", songService.getSongsPage(safePage, safeSize));
        return ApiResponse.ok(data);
    }

    @GetMapping("/songs/hot")
    public ApiResponse<List<?>> hotSongs(
            @RequestParam(required = false, defaultValue = "10") int limit) {
        return ApiResponse.ok(songService.getHotSongs(clampLimit(limit)));
    }

    @GetMapping("/songs/new")
    public ApiResponse<List<?>> newSongs(
            @RequestParam(required = false, defaultValue = "10") int limit) {
        return ApiResponse.ok(songService.getNewSongs(clampLimit(limit)));
    }

    @GetMapping("/songs/{id}")
    public ResponseEntity<ApiResponse<Map<String, Object>>> songDetail(@PathVariable Long id) {
        return songService.getSongById(id)
                .<ResponseEntity<ApiResponse<Map<String, Object>>>>map(s -> {
                    Map<String, Object> data = new HashMap<>();
                    data.put("song", s);
                    data.put("related", songService.getRelatedSongs(id, 6));
                    return ResponseEntity.ok(ApiResponse.ok(data));
                })
                .orElse(ApiResponse.notFoundEntity("歌曲不存在"));
    }

    @GetMapping("/songs/search")
    public ApiResponse<List<?>> search(@RequestParam String keyword) {
        if (keyword == null || keyword.isBlank()) return ApiResponse.ok(List.of());
        return ApiResponse.ok(songService.searchSongs(keyword.trim()));
    }

    @GetMapping("/songs/genres")
    public ApiResponse<List<?>> genres() {
        return ApiResponse.ok(songService.getAllGenres());
    }

    @GetMapping("/songs/genre/{genre}")
    public ApiResponse<List<?>> songsByGenre(@PathVariable String genre) {
        return ApiResponse.ok(songService.getSongsByGenre(genre));
    }

    // ==================== 歌单 ====================

    @GetMapping("/playlists")
    public ApiResponse<List<?>> hotPlaylists(
            @RequestParam(required = false, defaultValue = "10") int limit) {
        return ApiResponse.ok(playlistService.getHotPlaylists(clampLimit(limit)));
    }

    /**
     * 当前登录用户的歌单列表（JWT 或表单登录均可）
     * 安全改造：统一使用 SecurityUtils，消除原先 15 行重复 principal 解析逻辑
     */
    @GetMapping("/playlists/mine")
    public ResponseEntity<ApiResponse<List<?>>> myPlaylists() {
        if (!SecurityUtils.isAuthenticated()) {
            return ApiResponse.unauthorizedEntity("请先登录");
        }
        User currentUser = SecurityUtils.getCurrentUser();
        if (currentUser == null || currentUser.getId() == null) {
            return ApiResponse.unauthorizedEntity("登录状态异常，请重新登录");
        }
        return ResponseEntity.ok(ApiResponse.ok(playlistService.getUserPlaylists(currentUser.getId())));
    }

    @GetMapping("/playlists/search")
    public ApiResponse<List<?>> searchPlaylists(@RequestParam String keyword) {
        if (keyword == null || keyword.isBlank()) return ApiResponse.ok(List.of());
        return ApiResponse.ok(playlistService.searchPlaylists(keyword.trim()));
    }

    @GetMapping("/playlists/{id}")
    public ResponseEntity<ApiResponse<Map<String, Object>>> playlistDetail(@PathVariable Long id) {
        return playlistService.getPlaylistById(id)
                .<ResponseEntity<ApiResponse<Map<String, Object>>>>map(p -> {
                    Map<String, Object> data = new HashMap<>();
                    data.put("playlist", p);
                    data.put("songs", playlistService.getPlaylistSongs(id));
                    return ResponseEntity.ok(ApiResponse.ok(data));
                })
                .orElse(ApiResponse.notFoundEntity("歌单不存在"));
    }

    @GetMapping("/users/{userId}/playlists")
    public ApiResponse<List<?>> userPlaylists(@PathVariable Long userId) {
        return ApiResponse.ok(playlistService.getUserPlaylists(userId));
    }

    // ==================== 用户交互（点赞/播放计数） ====================

    /**
     * 记录播放
     * 安全改造：userId 从 JWT/表单登录的 SecurityContext 取，彻底阻止前端伪造他人身份刷播放量
     * 未登录时 userId=0 仅更新歌曲总播放计数，不写入 user_song_interactions 表
     */
    @PostMapping("/songs/{id}/play")
    public ApiResponse<Map<String, Object>> recordPlay(@PathVariable Long id) {
        Long userId = SecurityUtils.isAuthenticated() ? SecurityUtils.getCurrentUserId() : 0L;
        songService.recordPlay(userId, id);
        return ApiResponse.ok(Map.of("success", true));
    }

    /**
     * 切换点赞
     * 安全改造：强制要求登录，userId 必须从 SecurityContext 获取
     * —— 攻击者即使传 ?userId=1 也不会生效
     */
    @PostMapping("/songs/{id}/like")
    public ApiResponse<Map<String, Object>> toggleLike(@PathVariable Long id) {
        if (!SecurityUtils.isAuthenticated()) {
            throw new org.springframework.web.server.ResponseStatusException(
                    org.springframework.http.HttpStatus.UNAUTHORIZED, "请先登录");
        }
        Long userId = SecurityUtils.getCurrentUserId();
        songService.recordLike(userId, id);
        boolean liked = songService.isLiked(userId, id);
        return ApiResponse.ok(Map.of("liked", liked));
    }

    /**
     * 当前登录用户的收藏歌曲
     * 安全改造：强制要求登录，仅返回当前用户自己的收藏，忽略路径中的 userId 参数
     * （路径保留 /users/{userId}/liked 是为了小程序路由兼容）
     */
    @GetMapping("/users/{userId}/liked")
    public ApiResponse<List<?>> likedSongs(@PathVariable Long userId) {
        if (!SecurityUtils.isAuthenticated()) {
            throw new org.springframework.web.server.ResponseStatusException(
                    org.springframework.http.HttpStatus.UNAUTHORIZED, "请先登录");
        }
        // 忽略路径参数 userId，只认安全上下文中的真实用户
        return ApiResponse.ok(songService.getLikedSongs(SecurityUtils.getCurrentUserId()));
    }

    /**
     * 当前登录用户的最近播放记录
     * 安全改造：同 likedSongs，仅当前用户本人可查看
     */
    @GetMapping("/users/{userId}/recent")
    public ApiResponse<List<?>> recentPlays(@PathVariable Long userId,
            @RequestParam(required = false, defaultValue = "30") int limit) {
        if (!SecurityUtils.isAuthenticated()) {
            throw new org.springframework.web.server.ResponseStatusException(
                    org.springframework.http.HttpStatus.UNAUTHORIZED, "请先登录");
        }
        return ApiResponse.ok(songService.getUserRecentPlays(SecurityUtils.getCurrentUserId(), clampLimit(limit)));
    }

    // ==================== 藝人/歌手 ====================

    @GetMapping("/artists/{name}/songs")
    public ApiResponse<List<?>> artistSongs(@PathVariable String name) {
        return ApiResponse.ok(songService.getSongsByArtist(name));
    }

    // ==================== 排行榜 ====================

    @GetMapping("/ranking")
    public ApiResponse<List<?>> ranking(
            @RequestParam(required = false, defaultValue = "50") int limit) {
        return ApiResponse.ok(songService.getRankingByPlayCount(clampLimit(limit)));
    }

    // ==================== 隨機 ====================

    @GetMapping("/songs/random")
    public ApiResponse<Map<String, Object>> randomSong() {
        Song s = songService.getRandomSong();
        if (s == null) return ApiResponse.notFound("暫無歌曲");
        Map<String, Object> data = new HashMap<>();
        data.put("song", s);
        return ApiResponse.ok(data);
    }

    // ==================== 工具 ====================

    /** 安全的 limit 范围：1 ~ 100，防止数据库爆量或参数非法 */
    private int clampLimit(int limit) {
        return Math.min(Math.max(limit, 1), 100);
    }
}
