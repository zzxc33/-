package com.music.recommendation.controller;

import com.music.recommendation.entity.Comment;
import com.music.recommendation.entity.CommentLike;
import com.music.recommendation.entity.Song;
import com.music.recommendation.entity.User;
import com.music.recommendation.repository.CommentLikeRepository;
import com.music.recommendation.repository.CommentRepository;
import com.music.recommendation.repository.UserRepository;
import com.music.recommendation.service.SongService;
import com.music.recommendation.service.UserService;
import org.springframework.stereotype.Controller;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.ui.Model;
import org.springframework.web.bind.annotation.*;

import java.time.format.DateTimeFormatter;
import java.util.*;
import java.util.stream.Collectors;

@Controller
@RequestMapping("/song")
public class SongController {

    private final SongService songService;
    private final UserService userService;
    private final CommentRepository commentRepository;
    private final CommentLikeRepository commentLikeRepository;
    private final UserRepository userRepository;

    public SongController(SongService songService, UserService userService,
                          CommentRepository commentRepository,
                          CommentLikeRepository commentLikeRepository,
                          UserRepository userRepository) {
        this.songService = songService;
        this.userService = userService;
        this.commentRepository = commentRepository;
        this.commentLikeRepository = commentLikeRepository;
        this.userRepository = userRepository;
    }

    /** 歌曲详情页 */
    @GetMapping("/{id}")
    public String songDetail(@PathVariable Long id, Model model) {
        // Bug #6 修复：歌曲不存在时返回 404 页面，而非重定向到搜索页（UX 糟糕）
        Song song = songService.getSongById(id).orElse(null);
        if (song == null) {
            throw new org.springframework.web.server.ResponseStatusException(
                    org.springframework.http.HttpStatus.NOT_FOUND, "歌曲不存在");
        }
        model.addAttribute("song", song);

        // 记录播放（访客匿名时跳过用户关联）
        User currentUser = getCurrentEntityUser();
        Long userId = currentUser != null && currentUser.getId() != null ? currentUser.getId() : 0L;
        final Long sessionUserId = userId;
        songService.recordPlay(userId, id);

        // 获取相关歌曲推荐（基于内容）
        model.addAttribute("recommendedSongs", songService.getRelatedSongs(id, 6));

        // 获取真实评论数据
        List<Comment> comments = commentRepository.findBySongIdOrderByCreatedAtDesc(id);
        // 为每个评论填充用户名和头像
        Set<Long> commentUserIds = comments.stream().map(Comment::getUserId).collect(Collectors.toSet());
        Map<Long, User> commentUserMap = userRepository.findAllById(commentUserIds)
                .stream().collect(Collectors.toMap(User::getId, u -> u));
        comments.forEach(c -> {
            User cu = commentUserMap.get(c.getUserId());
            if (cu != null) {
                c.setUsername((cu.getNickname() != null && !cu.getNickname().isEmpty()) ? cu.getNickname() : cu.getUsername());
                c.setUserAvatar(cu.getAvatarUrl());
            } else {
                c.setUsername("匿名用户");
            }
        });
        // 填充点赞状态与删除权限（仅登录用户可见）
        comments.forEach(c -> {
            c.setLikedByCurrentUser(sessionUserId > 0 && commentLikeRepository.existsByCommentIdAndUserId(c.getId(), sessionUserId));
            c.setCanDelete(sessionUserId > 0 && c.getUserId().equals(sessionUserId));
        });
        model.addAttribute("comments", comments);
        model.addAttribute("commentCount", comments.size());

        // 查询当前用户是否已点赞这首歌
        boolean isLiked = userId > 0 && songService.isLiked(userId, id);
        model.addAttribute("isLiked", isLiked);

        return "song-detail";
    }

    /** 搜索页面 */
    @GetMapping("/search")
    public String searchPage(@RequestParam(defaultValue = "") String keyword, Model model) {
        List<Song> results = songService.searchSongs(keyword);
        model.addAttribute("songs", results);
        model.addAttribute("keyword", keyword);
        return "search";
    }

    /** 分类浏览 */
    @GetMapping("/genre/{genre}")
    public String genrePage(@PathVariable String genre, Model model) {
        List<Song> songs = songService.getSongsByGenre(genre);
        model.addAttribute("songs", songs);
        model.addAttribute("currentGenre", genre);
        model.addAttribute("genres", songService.getAllGenres());
        return "genre";
    }

    /** API：搜索歌曲（JSON） */
    @GetMapping("/api/search")
    @ResponseBody
    public Map<String, Object> apiSearch(@RequestParam String keyword) {
        Map<String, Object> result = new HashMap<>();
        result.put("songs", songService.searchSongs(keyword));
        return result;
    }

    /** API：播放并记录（需登录才关联用户，未登录也允许匿名播放） */
    @PostMapping("/api/play/{id}")
    @ResponseBody
    public Map<String, Object> apiPlay(@PathVariable Long id) {
        User currentUser = getCurrentEntityUser();
        Long userId = currentUser != null && currentUser.getId() != null ? currentUser.getId() : 0L;
        songService.recordPlay(userId, id);
        Map<String, Object> result = new HashMap<>();
        result.put("success", true);
        return result;
    }

    /** API：切换点赞/取消点赞（必须登录） */
    @PostMapping("/api/like/{id}")
    @ResponseBody
    public Map<String, Object> apiLike(@PathVariable Long id) {
        Map<String, Object> result = new HashMap<>();
        User currentUser = getCurrentEntityUser();
        if (currentUser == null || currentUser.getId() == null) {
            throw new org.springframework.web.server.ResponseStatusException(
                    org.springframework.http.HttpStatus.UNAUTHORIZED, "请先登录");
        }
        Long userId = currentUser.getId();
        songService.recordLike(userId, id);

        // 查询当前点赞状态返回给前端
        boolean nowLiked = songService.isLiked(userId, id);

        result.put("success", true);
        result.put("liked", nowLiked);
        // 同时返回更新后的喜欢数
        songService.getSongById(id).ifPresent(song ->
            result.put("likeCount", song.getLikeCount())
        );
        return result;
    }

    /** 解析当前登录的用户实体（兼容 JWT 注入的 entity.User 与表单登录的 Spring UserDetails） */
    private User getCurrentEntityUser() {
        org.springframework.security.core.Authentication auth =
                org.springframework.security.core.context.SecurityContextHolder.getContext().getAuthentication();
        if (auth == null) {
            return null;
        }
        Object principal = auth.getPrincipal();
        if (principal instanceof User u) {
            return u; // JWT 登录注入的就是 entity.User
        }
        if (principal instanceof org.springframework.security.core.userdetails.User ud) {
            return userRepository.findByUsername(ud.getUsername()).orElse(null); // 表单登录回退
        }
        return null;
    }

    /** API：提交评论 */
    @PostMapping("/api/comment")
    @ResponseBody
    public Map<String, Object> apiComment(@RequestParam Long songId,
                                       @RequestParam String content) {
        Map<String, Object> result = new HashMap<>();
        User currentUser = getCurrentEntityUser();
        if (currentUser == null) {
            throw new org.springframework.web.server.ResponseStatusException(
                    org.springframework.http.HttpStatus.UNAUTHORIZED, "请先登录");
        }
        if (content == null || content.trim().isEmpty()) {
            result.put("success", false);
            result.put("message", "评论内容不能为空");
            return result;
        }
        if (content.trim().length() > 500) {
            result.put("success", false);
            result.put("message", "评论内容不能超过500字");
            return result;
        }
        if (songId == null) {
            result.put("success", false);
            result.put("message", "歌曲ID不能为空");
            return result;
        }

        Long userId = currentUser.getId();
        if (userId == null) {
            throw new org.springframework.web.server.ResponseStatusException(
                    org.springframework.http.HttpStatus.UNAUTHORIZED, "用户未登录");
        }

        // 检查歌曲是否存在
        if (songService.getSongById(songId).isEmpty()) {
            result.put("success", false);
            result.put("message", "歌曲不存在");
            return result;
        }

        Comment comment = new Comment(songId, userId, content.trim());
        commentRepository.save(comment);

        result.put("success", true);
        result.put("message", "评论发布成功");
        // 返回完整评论信息，前端可直接插入列表顶部局部渲染
        result.put("comment", buildCommentMap(comment, userId, true));
        return result;
    }

    /** API：获取歌曲评论列表 */
    @GetMapping("/api/comments/{songId}")
    @ResponseBody
    public List<Map<String, Object>> apiGetComments(@PathVariable Long songId) {
        List<Comment> comments = commentRepository.findBySongIdOrderByCreatedAtDesc(songId);
        User currentUser = getCurrentEntityUser();
        Long currentUserId = currentUser != null ? (currentUser.getId() != null ? currentUser.getId() : 0L) : 0L;
        return comments.stream()
                .map(c -> buildCommentMap(c, currentUserId, false))
                .collect(Collectors.toList());
    }

    /** API：点赞/取消点赞评论 */
    @PostMapping("/api/comment/{id}/like")
    @ResponseBody
    @org.springframework.transaction.annotation.Transactional
    public Map<String, Object> apiCommentLike(@PathVariable Long id) {
        Map<String, Object> result = new HashMap<>();
        User currentUser = getCurrentEntityUser();
        if (currentUser == null) {
            throw new org.springframework.web.server.ResponseStatusException(
                    org.springframework.http.HttpStatus.UNAUTHORIZED, "请先登录");
        }
        Long userId = currentUser.getId();
        if (userId == null) {
            throw new org.springframework.web.server.ResponseStatusException(
                    org.springframework.http.HttpStatus.UNAUTHORIZED, "用户未登录");
        }

        Comment comment = commentRepository.findById(id).orElse(null);
        if (comment == null) {
            result.put("success", false);
            result.put("message", "评论不存在");
            return result;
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

        result.put("success", true);
        result.put("liked", nowLiked);
        result.put("likeCount", comment.getLikeCount());
        return result;
    }

    /** API：删除评论（仅作者本人）
     * 加 @Transactional 保障删除操作的原子性
     */
    @DeleteMapping("/api/comment/{id}")
    @ResponseBody
    @Transactional
    public Map<String, Object> apiDeleteComment(@PathVariable Long id) {
        Map<String, Object> result = new HashMap<>();
        User currentUser = getCurrentEntityUser();
        if (currentUser == null) {
            throw new org.springframework.web.server.ResponseStatusException(
                    org.springframework.http.HttpStatus.UNAUTHORIZED, "请先登录");
        }
        Long userId = currentUser.getId();
        if (userId == null) {
            throw new org.springframework.web.server.ResponseStatusException(
                    org.springframework.http.HttpStatus.UNAUTHORIZED, "用户未登录");
        }

        Comment comment = commentRepository.findById(id).orElse(null);
        if (comment == null) {
            result.put("success", false);
            result.put("message", "评论不存在");
            return result;
        }
        if (!comment.getUserId().equals(userId)) {
            result.put("success", false);
            result.put("message", "无权限删除他人评论");
            return result;
        }

        // 删除评论，comment_likes 由外键 CASCADE 自动清理
        commentRepository.delete(comment);
        result.put("success", true);
        result.put("message", "评论已删除");
        return result;
    }

    /** 组装评论响应 Map（含用户名、是否已赞、是否有删除权限） */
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