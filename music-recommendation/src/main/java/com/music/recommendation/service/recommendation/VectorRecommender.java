package com.music.recommendation.service.recommendation;

import com.music.recommendation.entity.Song;

import java.util.List;

/**
 * 基于 Node2Vec 异构图向量的推荐服务
 * <p>
 * 可选的第 6 路推荐信号。与现有的 CF/ALS/CB/热度/探索完全解耦：
 * 如果 song_vectors 表为空（未跑过训练脚本），{@link #recommend} 返回空列表，
 * 不会影响混合引擎的其余 5 路。
 */
public interface VectorRecommender {

    /**
     * 为指定用户做向量推荐
     *
     * @param userId 用户 ID（用于计算用户向量 = 已点赞歌曲向量的加权平均）
     * @param limit  需要返回的候选数量
     * @return 候选歌曲列表；向量表为空或用户无点赞时返回空列表
     */
    List<Song> recommend(Long userId, int limit);

    /**
     * 系统是否已加载向量。可以在 Controller/管理页展示状态
     */
    boolean isAvailable();
}
