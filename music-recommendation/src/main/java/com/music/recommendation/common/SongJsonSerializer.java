package com.music.recommendation.common;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.fasterxml.jackson.databind.SerializationFeature;
import com.fasterxml.jackson.datatype.jsr310.JavaTimeModule;
import com.music.recommendation.entity.Song;
import org.springframework.stereotype.Component;

import java.net.URLEncoder;
import java.nio.charset.StandardCharsets;
import java.util.LinkedHashMap;
import java.util.Map;

/**
 * 歌曲 JSON 序列化器
 *
 * 职责：负责把 Song 实体转换为 JSON 字符串，用于 Thymeleaf 模板内联到 data-* 属性。
 * 为什么不在 Song 实体里？
 *   - 实体类应只做数据承载（字段 + JPA 注解 + @PrePersist 回调）
 *   - 序列化属于"展示层适配"逻辑，不应耦合进 Entity
 *   - Jackson ObjectMapper 是基础设施，也不应放在 Entity 里
 *
 * 使用方式（Thymeleaf 模板）：
 *   th:data-song="${@songJsonSerializer.toJson(song)}"
 *
 * 2026-10-26: 从 Song.java 迁移，移除 Entity 的业务逻辑。
 */
@Component("songJsonSerializer")
public class SongJsonSerializer {

    private static final ObjectMapper MAPPER;
    static {
        MAPPER = new ObjectMapper();
        MAPPER.registerModule(new JavaTimeModule());
        MAPPER.disable(SerializationFeature.WRITE_DATES_AS_TIMESTAMPS);
    }

    /**
     * 把 Song 序列化为 JSON 字符串（用于 Thymeleaf 内联 data-song）
     * 处理特殊字符转义、null 值安全、中文 Unicode
     */
    public String toJson(Song song) {
        if (song == null) return "{}";
        try {
            Map<String, Object> m = new LinkedHashMap<>();
            m.put("id", song.getId());
            m.put("title", nullSafe(song.getTitle()));
            m.put("artist", nullSafe(song.getArtist()));
            m.put("album", nullSafe(song.getAlbum()));
            m.put("coverUrl", nullSafe(song.getCoverUrl()));
            m.put("audioUrl", nullSafe(song.getAudioUrl()));
            m.put("genre", nullSafe(song.getGenre()));
            m.put("duration", nullSafe(song.getDuration()));
            m.put("externalUrl", buildExternalUrl(song));
            m.put("playCount", song.getPlayCount() != null ? song.getPlayCount() : 0);
            m.put("likeCount", song.getLikeCount() != null ? song.getLikeCount() : 0);
            m.put("description", nullSafe(song.getDescription()));
            m.put("reason", nullSafe(song.getReason()));
            return MAPPER.writeValueAsString(m);
        } catch (Exception e) {
            return "{}"; // 兜底：序列化异常返回安全空对象
        }
    }

    /** 生成外部播放链接（网易云音乐搜索页面） */
    public String buildExternalUrl(Song song) {
        if (song == null) return "https://music.163.com";
        try {
            String query = URLEncoder.encode(
                    nullSafe(song.getTitle()) + " " + nullSafe(song.getArtist()),
                    StandardCharsets.UTF_8.name()
            );
            return "https://music.163.com/#/search/m/?s=" + query;
        } catch (Exception e) {
            return "https://music.163.com";
        }
    }

    private static String nullSafe(String s) {
        return s != null ? s : "";
    }
}
