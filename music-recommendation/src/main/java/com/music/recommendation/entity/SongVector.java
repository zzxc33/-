package com.music.recommendation.entity;

import jakarta.persistence.*;
import lombok.AllArgsConstructor;
import lombok.Data;
import lombok.NoArgsConstructor;

import java.time.LocalDateTime;

/**
 * Node2Vec 异构图训练产生的歌曲向量
 * <p>
 * 数据由 {@code scripts/train_node2vec.py} 离线训练后写入，
 * Java 侧只做读取（在线检索）。vector 字段用 JSON 数组存储，
 * 运行时反序列化为 double[]。
 */
@Entity
@Table(name = "song_vectors")
@Data
@NoArgsConstructor
@AllArgsConstructor
public class SongVector {

    @Id
    @Column(name = "song_id")
    private Long songId;

    /** JSON 序列化的 double[] 向量 */
    @Column(name = "vector", columnDefinition = "TEXT", nullable = false)
    private String vectorJson;

    /** 向量维度（训练时固定，方便 Java 侧校验） */
    @Column(name = "dim", nullable = false)
    private Integer dim;

    @Column(name = "trained_at")
    private LocalDateTime trainedAt;
}
