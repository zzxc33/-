package com.music.recommendation.controller;

import com.music.recommendation.common.SecurityUtils;
import com.music.recommendation.entity.Playlist;
import com.music.recommendation.entity.Song;
import com.music.recommendation.entity.User;
import com.music.recommendation.repository.PlaylistRepository;
import com.music.recommendation.service.SongService;
import com.music.recommendation.service.UserService;
import org.springframework.stereotype.Controller;
import org.springframework.ui.Model;
import org.springframework.web.bind.annotation.GetMapping;

import java.util.List;

@Controller
public class HomeController {

    private final SongService songService;
    private final UserService userService;
    private final PlaylistRepository playlistRepository;

    public HomeController(SongService songService, UserService userService, PlaylistRepository playlistRepository) {
        this.songService = songService;
        this.userService = userService;
        this.playlistRepository = playlistRepository;
    }

    @GetMapping("/index")
    public String index(Model model) {
        // 兼容未登录用户：getCurrentUser() 为 null 时走冷启动推荐
        User user = SecurityUtils.getCurrentUser();
        Long userId = user != null && user.getId() != null ? user.getId() : 0L;
        String username = "访客";
        String nickname = "音乐爱好者";
        boolean isAdmin = false;
        boolean isLoggedIn = user != null;

        if (isLoggedIn) {
            username = user.getUsername();
            nickname = user.getNickname() != null ? user.getNickname() : user.getUsername();
            isAdmin = "ROLE_ADMIN".equals(user.getRole());
        }

        // 获取推荐歌曲（混合推荐引擎）
        List<Song> recommendedSongs = songService.getRecommendedSongs(userId, 12);
        // 获取热门歌曲
        List<Song> hotSongs = songService.getHotSongs(8);
        // 获取最新歌曲
        List<Song> newSongs = songService.getNewSongs(8);
        // 获取所有风格
        List<String> genres = songService.getAllGenres();

        // 统计卡数据（未登录时都是 0）
        long totalPlayed = songService.countTotalPlayed(userId);
        long totalLiked = songService.countTotalLiked(userId);
        List<Playlist> userPlaylists = userId > 0 ? playlistRepository.findByUserId(userId) : List.of();
        int playlistCount = userPlaylists.size();

        model.addAttribute("recommendedSongs", recommendedSongs);
        model.addAttribute("hotSongs", hotSongs);
        model.addAttribute("newSongs", newSongs);
        model.addAttribute("genres", genres);
        model.addAttribute("username", username);
        model.addAttribute("nickname", nickname);
        model.addAttribute("totalPlayed", totalPlayed);
        model.addAttribute("totalLiked", totalLiked);
        model.addAttribute("playlistCount", playlistCount);
        model.addAttribute("likedSongs", songService.getLikedSongs(userId));
        model.addAttribute("isAdmin", isAdmin);
        model.addAttribute("isLoggedIn", isLoggedIn);

        return "index";
    }

    @GetMapping("/")
    public String root() {
        return "redirect:/index";
    }
}