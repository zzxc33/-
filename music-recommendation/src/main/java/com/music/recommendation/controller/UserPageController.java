package com.music.recommendation.controller;

import com.music.recommendation.entity.Comment;
import com.music.recommendation.entity.Playlist;
import com.music.recommendation.entity.User;
import com.music.recommendation.repository.CommentRepository;
import com.music.recommendation.repository.PlaylistRepository;
import com.music.recommendation.repository.UserRepository;
import com.music.recommendation.service.SongService;
import org.springframework.stereotype.Controller;
import org.springframework.ui.Model;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.RequestMapping;

import java.time.format.DateTimeFormatter;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

/**
 * 公开用户主页
 * 从歌曲详情页评论区的头像/昵称点击进入，展示用户公开资料与其最近评论。
 */
@Controller
@RequestMapping("/user")
public class UserPageController {

    private final UserRepository userRepository;
    private final CommentRepository commentRepository;
    private final PlaylistRepository playlistRepository;
    private final SongService songService;

    public UserPageController(UserRepository userRepository,
                              CommentRepository commentRepository,
                              PlaylistRepository playlistRepository,
                              SongService songService) {
        this.userRepository = userRepository;
        this.commentRepository = commentRepository;
        this.playlistRepository = playlistRepository;
        this.songService = songService;
    }

    /** 公开用户主页 */
    @GetMapping("/{id}")
    public String userPage(@PathVariable Long id, Model model) {
        User user = userRepository.findById(id).orElse(null);
        // 用户不存在时回到首页
        if (user == null) {
            return "redirect:/index";
        }
        model.addAttribute("user", user);
        model.addAttribute("displayName",
                (user.getNickname() != null && !user.getNickname().isEmpty()) ? user.getNickname() : user.getUsername());

        // 公开统计
        long totalPlayed = songService.countTotalPlayed(id);
        long totalLiked = songService.countTotalLiked(id);
        int playlistCount = playlistRepository.findByUserId(id).size();
        model.addAttribute("totalPlayed", totalPlayed);
        model.addAttribute("totalLiked", totalLiked);
        model.addAttribute("playlistCount", playlistCount);

        // 用户最近评论（含所属歌曲信息）
        List<Comment> comments = commentRepository.findByUserIdOrderByCreatedAtDesc(id);
        DateTimeFormatter fmt = DateTimeFormatter.ofPattern("yyyy-MM-dd HH:mm");
        List<Map<String, Object>> userComments = new ArrayList<>();
        for (Comment c : comments) {
            Map<String, Object> m = new HashMap<>();
            m.put("id", c.getId());
            m.put("content", c.getContent());
            m.put("likeCount", c.getLikeCount() != null ? c.getLikeCount() : 0L);
            m.put("createdAt", c.getCreatedAt() != null ? c.getCreatedAt().format(fmt) : "");
            m.put("songId", c.getSongId());
            songService.getSongById(c.getSongId()).ifPresent(s -> {
                m.put("songTitle", s.getTitle());
                m.put("songArtist", s.getArtist());
            });
            userComments.add(m);
        }
        model.addAttribute("userComments", userComments);
        model.addAttribute("commentCount", userComments.size());
        return "user";
    }
}