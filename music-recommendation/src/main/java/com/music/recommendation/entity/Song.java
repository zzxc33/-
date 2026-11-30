package com.music.recommendation.entity;

import jakarta.persistence.*;
import lombok.Data;
import lombok.NoArgsConstructor;
import lombok.AllArgsConstructor;
import com.fasterxml.jackson.annotation.JsonInclude;
import java.time.LocalDateTime;

/**
 * 歌曲实体 —— 纯数据承载
 *
 * 设计说明：
 *   - 实体类只放字段 + JPA 映射 + @PrePersist 回调，不承载业务逻辑
 *   - 序列化/URL 拼装等"展示层适配"逻辑已迁移到 SongJsonSerializer
 *   - @Transient 字段 reason / lastPlayedAt 用于推荐来源标签和最近播放时间，
 *     不映射到数据库，属于"数据承载"范畴，保留在此
 */
@Data
@NoArgsConstructor
@AllArgsConstructor
@Entity
@Table(name = "songs")
public class Song {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @Column(nullable = false, length = 200)
    private String title;

    @Column(nullable = false, length = 200)
    private String artist;

    @Column(length = 200)
    private String album;

    @Column(name = "cover_url", length = 500)
    private String coverUrl;

    @Column(name = "audio_url", length = 500)
    private String audioUrl;

    @Column(length = 50)
    private String genre;

    @Column(name = "duration", length = 20)
    private String duration;

    @Column(name = "play_count", columnDefinition = "BIGINT DEFAULT 0")
    private Long playCount = 0L;

    @Column(name = "like_count", columnDefinition = "BIGINT DEFAULT 0")
    private Long likeCount = 0L;

    @Column(columnDefinition = "TEXT")
    private String description;

    @Column(name = "created_at")
    private LocalDateTime createdAt;

    /** 推荐来源标签（仅推荐场景填充，非数据库字段）：如 "相似用户也喜欢"、"同流派热门" */
    @Transient
    @JsonInclude(JsonInclude.Include.NON_NULL)
    private String reason;

    /** 最近播放时间（仅最近播放场景填充，非数据库字段），格式 yyyy-MM-dd HH:mm */
    @Transient
    @JsonInclude(JsonInclude.Include.NON_NULL)
    private String lastPlayedAt;

    @PrePersist
    protected void onCreate() {
        createdAt = LocalDateTime.now();
        if (playCount == null) playCount = 0L;
        if (likeCount == null) likeCount = 0L;
    }
}
