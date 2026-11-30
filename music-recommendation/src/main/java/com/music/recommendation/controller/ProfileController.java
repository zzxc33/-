package com.music.recommendation.controller;

import com.music.recommendation.common.SecurityUtils;
import com.music.recommendation.controller.AuthApiController;
import com.music.recommendation.entity.Comment;
import com.music.recommendation.entity.Playlist;
import com.music.recommendation.entity.Song;
import com.music.recommendation.entity.User;
import com.music.recommendation.repository.CommentRepository;
import com.music.recommendation.repository.PlaylistRepository;
import com.music.recommendation.repository.UserRepository;
import com.music.recommendation.service.SongService;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.stereotype.Controller;
import org.springframework.ui.Model;
import org.springframework.web.bind.annotation.*;

import java.time.format.DateTimeFormatter;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

@Controller
@RequestMapping("/profile")
public class ProfileController {

    private final UserRepository userRepository;
    private final PlaylistRepository playlistRepository;
    private final CommentRepository commentRepository;
    private final SongService songService;
    private final PasswordEncoder passwordEncoder;

    public ProfileController(UserRepository userRepository, PlaylistRepository playlistRepository,
                             CommentRepository commentRepository,
                             SongService songService, PasswordEncoder passwordEncoder) {
        this.userRepository = userRepository;
        this.playlistRepository = playlistRepository;
        this.commentRepository = commentRepository;
        this.songService = songService;
        this.passwordEncoder = passwordEncoder;
    }

    /** 个人中心页面 */
    @GetMapping
    public String profilePage(Model model) {
        User user = SecurityUtils.getCurrentUser();
        if (user == null) {
            return "redirect:/login";
        }
        Long userId = user.getId();

        long totalPlayed = songService.countTotalPlayed(userId);
        long totalLiked = songService.countTotalLiked(userId);
        List<Playlist> userPlaylists = playlistRepository.findByUserId(userId);
        int playlistCount = userPlaylists.size();
        List<Song> likedSongs = songService.getLikedSongs(userId);
        Map<String, Long> genreStats = songService.getUserGenreStats(userId);

        model.addAttribute("user", user);
        model.addAttribute("totalPlayed", totalPlayed);
        model.addAttribute("totalLiked", totalLiked);
        model.addAttribute("playlistCount", playlistCount);
        model.addAttribute("likedSongs", likedSongs);
        model.addAttribute("genreStats", genreStats);
        model.addAttribute("displayName",
                (user.getNickname() != null && !user.getNickname().isEmpty()) ? user.getNickname() : user.getUsername());

        // 加载我的评论（含所属歌曲信息）
        List<Comment> myComments = commentRepository.findByUserIdOrderByCreatedAtDesc(userId);
        DateTimeFormatter fmt = DateTimeFormatter.ofPattern("yyyy-MM-dd HH:mm");
        List<Map<String, Object>> myCommentsData = new ArrayList<>();
        for (Comment c : myComments) {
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
            myCommentsData.add(m);
        }
        model.addAttribute("myComments", myCommentsData);
        model.addAttribute("myCommentCount", myCommentsData.size());

        return "profile";
    }

    /** API：更新个人资料 */
    @PostMapping("/api/update")
    @ResponseBody
    public Map<String, Object> apiUpdate(
            @RequestParam(required = false) String nickname,
            @RequestParam(required = false) String email,
            @RequestParam(required = false) String phone,
            @RequestParam(required = false) String favoriteGenre) {
        Map<String, Object> result = new HashMap<>();
        User user = SecurityUtils.getCurrentUser();
        if (user == null) {
            result.put("success", false);
            result.put("message", "用户未登录");
            return result;
        }
        if (nickname != null) user.setNickname(nickname);
        if (email != null) user.setEmail(email);
        if (phone != null) user.setPhone(phone);
        if (favoriteGenre != null) user.setFavoriteGenre(favoriteGenre);
        userRepository.save(user);
        result.put("success", true);
        result.put("message", "更新成功");
        return result;
    }

    /** API：修改密码 */
    @PostMapping("/api/changePassword")
    @ResponseBody
    public Map<String, Object> apiChangePassword(
            @RequestParam String oldPassword,
            @RequestParam String newPassword) {
        Map<String, Object> result = new HashMap<>();
        User user = SecurityUtils.getCurrentUser();
        if (user == null) {
            result.put("success", false);
            result.put("message", "用户未登录");
            return result;
        }
        // 验证旧密码（BCrypt匹配）
        if (!passwordEncoder.matches(oldPassword, user.getPassword())) {
            result.put("success", false);
            result.put("message", "旧密码错误");
            return result;
        }
        user.setPassword(passwordEncoder.encode(newPassword));
        userRepository.save(user);
        // 🔴 Bug #7 修复：密码修改后立即使该用户所有 JWT Token 失效
        // （防止密码泄露后攻击者仍持有旧 token 访问）
        AuthApiController.invalidateTokensForUser(user.getId());
        result.put("success", true);
        result.put("message", "密码修改成功，请重新登录");
        return result;
    }
}
