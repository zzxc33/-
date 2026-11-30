package com.music.recommendation.controller;

import com.music.recommendation.common.ApiResponse;
import com.music.recommendation.common.SecurityUtils;
import com.music.recommendation.entity.Comment;
import com.music.recommendation.entity.CommentLike;
import com.music.recommendation.entity.User;
import com.music.recommendation.repository.CommentLikeRepository;
import com.music.recommendation.repository.CommentRepository;
import com.music.recommendation.repository.UserRepository;
import com.music.recommendation.service.SongService;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.web.bind.annotation.*;

import java.time.format.DateTimeFormatter;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.stream.Collectors;

/**
 * 小程序/H5 端评论 API（/api/**）
 *
 * 逻辑与 Web 端 SongController 的 /song/api/comment* 保持一致：
 *  - 内联使用 CommentRepository / CommentLikeRepository，不引入额外 Service
 *  - buildCommentMap 返回结构（id/content/username/avatar/createdAt/likeCount/isLikedByCurrentUser/canDelete 等）
 *  - 点赞为切换（comment_likes 有 UNIQUE(comment_id, user_id) 约束，先查后插/删）
 *  - 删除仅作者本人，comment_likes 由外键 ON DELETE CASCADE 自动清理
 */
@RestController
@RequestMapping("/api")
public class CommentApiController {

    private final SongService songService;
    private final CommentRepository commentRepository;
    private final CommentLikeRepository commentLikeRepository;
    private final UserRepository userRepository;

    public CommentApiController(SongService songService,
                                CommentRepository commentRepository,
                                CommentLikeRepository commentLikeRepository,
                                UserRepository userRepository) {
        this.songService = songService;
        this.commentRepository = commentRepository;
        this.commentLikeRepository = commentLikeRepository;
        this.userRepository = userRepository;
    }

    /** 获取歌曲评论列表（按时间倒序；登录后返回 isLikedByCurrentUser / canDelete） */
    @GetMapping("/songs/{songId}/comments")
    public ApiResponse<List<Map<String, Object>>> getComments(@PathVariable Long songId) {
        List<Comment> comments = commentRepository.findBySongIdOrderByCreatedAtDesc(songId);
        User currentUser = getCurrentEntityUser();
        Long currentUserId = currentUser != null && currentUser.getId() != null ? currentUser.getId() : 0L;
        List<Map<String, Object>> list = comments.stream()
                .map(c -> buildCommentMap(c, currentUserId, false))
                .collect(Collectors.toList());
        return ApiResponse.ok(list);
    }

    /** 发布评论（需登录）。兼容 JSON body {content} 与 form 参数 content */
    @PostMapping("/songs/{songId}/comments")
    public ApiResponse<Map<String, Object>> addComment(
            @PathVariable Long songId,
            @RequestBody(required = false) Map<String, String> body,
            @RequestParam(required = false) String content) {
        User currentUser = getCurrentEntityUser();
        if (currentUser == null || currentUser.getId() == null) {
            throw new org.springframework.web.server.ResponseStatusException(
                    org.springframework.http.HttpStatus.UNAUTHORIZED, "请先登录");
        }
        if (content == null && body != null) {
            content = body.get("content");
        }
        if (content == null || content.trim().isEmpty()) {
            return ApiResponse.badRequest("评论内容不能为空");
        }
        if (content.trim().length() > 500) {
            return ApiResponse.badRequest("评论内容不能超过500字");
        }
        if (songService.getSongById(songId).isEmpty()) {
            return ApiResponse.notFound("歌曲不存在");
        }

        Long userId = currentUser.getId();
        Comment comment = new Comment(songId, userId, content.trim());
        commentRepository.save(comment);

        return ApiResponse.ok(buildCommentMap(comment, userId, true));
    }

    /** 点赞/取消点赞评论（需登录，切换式） */
    @PostMapping("/comments/{id}/like")
    @Transactional
    public ApiResponse<Map<String, Object>> likeComment(@PathVariable Long id) {
        User currentUser = getCurrentEntityUser();
        if (currentUser == null || currentUser.getId() == null) {
            throw new org.springframework.web.server.ResponseStatusException(
                    org.springframework.http.HttpStatus.UNAUTHORIZED, "请先登录");
        }
        Long userId = currentUser.getId();

        Comment comment = commentRepository.findById(id).orElse(null);
        if (comment == null) {
            return ApiResponse.notFound("评论不存在");
        }

        boolean nowLiked;
        if (commentLikeRepository.findByCommentIdAndUserId(id, userId).isPresent()) {
            // 取消点赞
            commentLikeRepository.deleteByCommentIdAndUserId(id, userId);
            comment.setLikeCount(Math.max(0L, (comment.getLikeCount() != null ? comment.getLikeCount() : 0L) - 1));
            nowLiked = false;
        } else {
            // 点赞
            commentLikeRepository.save(new CommentLike(id, userId));
            comment.setLikeCount((comment.getLikeCount() != null ? comment.getLikeCount() : 0L) + 1);
            nowLiked = true;
        }
        commentRepository.save(comment);

        Map<String, Object> result = new HashMap<>();
        result.put("liked", nowLiked);
        result.put("likeCount", comment.getLikeCount());
        return ApiResponse.ok(result);
    }

    /** 删除评论（需登录，仅作者本人）
     * 加 @Transactional 保障：虽然 comment_likes 由外键 CASCADE 自动清理，
     * 但如果 commentRepository.delete(comment) 中途抛异常，方法需要回滚。
     * 同 Controller 的 likeComment 已加注解，这里补齐。
     */
    @DeleteMapping("/comments/{id}")
    @Transactional
    public ApiResponse<Map<String, Object>> deleteComment(@PathVariable Long id) {
        User currentUser = getCurrentEntityUser();
        if (currentUser == null || currentUser.getId() == null) {
            throw new org.springframework.web.server.ResponseStatusException(
                    org.springframework.http.HttpStatus.UNAUTHORIZED, "请先登录");
        }
        Long userId = currentUser.getId();

        Comment comment = commentRepository.findById(id).orElse(null);
        if (comment == null) {
            return ApiResponse.notFound("评论不存在");
        }
        if (!comment.getUserId().equals(userId)) {
            throw new org.springframework.web.server.ResponseStatusException(
                    org.springframework.http.HttpStatus.FORBIDDEN, "无权限删除他人评论");
        }

        // 删除评论，comment_likes 由外键 CASCADE 自动清理
        commentRepository.delete(comment);
        return ApiResponse.ok(Map.of("success", true));
    }

    /** 解析当前登录的用户实体（统一用 SecurityUtils，消除重复 principal 解析逻辑） */
    private User getCurrentEntityUser() {
        return SecurityUtils.getCurrentUser();
    }

    /** 组装评论响应 Map（与 SongController.buildCommentMap 保持一致） */
    private Map<String, Object> buildCommentMap(Comment c, Long currentUserId, boolean isSelfComment) {
        DateTimeFormatter fmt = DateTimeFormatter.ofPattern("yyyy-MM-dd HH:mm");
        Map<String, Object> m = new HashMap<>();
        m.put("id", c.getId());
        m.put("content", c.getContent());
        m.put("likeCount", c.getLikeCount() != null ? c.getLikeCount() : 0L);
        m.put("createdAt", c.getCreatedAt() != null ? c.getCreatedAt().format(fmt) : "");
        // 获取用户名与头像
        User commentUser = userRepository.findById(c.getUserId()).orElse(null);
        String uname = commentUser != null
                ? ((commentUser.getNickname() != null && !commentUser.getNickname().isEmpty()) ? commentUser.getNickname() : commentUser.getUsername())
                : "匿名用户";
        m.put("username", uname);
        m.put("userId", c.getUserId());
        m.put("userAvatar", commentUser != null ? commentUser.getAvatarUrl() : null);
        // 当前用户是否已点赞
        m.put("isLikedByCurrentUser", currentUserId != null && currentUserId > 0
                && commentLikeRepository.existsByCommentIdAndUserId(c.getId(), currentUserId));
        // 是否作者本人（有删除权限）
        m.put("canDelete", isSelfComment
                || (currentUserId != null && currentUserId > 0 && currentUserId.equals(c.getUserId())));
        return m;
    }
}
