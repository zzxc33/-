package com.music.recommendation.controller;

import com.music.recommendation.common.ApiResponse;
import com.music.recommendation.entity.Song;
import com.music.recommendation.service.recommendation.VectorRecommender;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.web.bind.annotation.*;

import java.util.List;

/**
 * Node2Vec 异构图向量推荐 — 独立演示端点
 * <p>
 * 这是可选的第 6 路推荐信号，目前独立暴露。后续可以集成进
 * HybridRecommenderServiceImpl 做六路自适应混合。
 */
@RestController
@RequestMapping("/api/recommend")
public class VectorRecommendController {

    private static final Logger log = LoggerFactory.getLogger(VectorRecommendController.class);

    private final VectorRecommender vectorRecommender;

    public VectorRecommendController(VectorRecommender vectorRecommender) {
        this.vectorRecommender = vectorRecommender;
    }

    /**
     * Node2Vec 异构图向量推荐
     * <p>
     * 算法流程（前端看到的推荐就是下面这些步骤的产物）：
     * <pre>
     * 1. 查用户交互过的歌曲 → 提取对应歌曲的 Node2Vec 向量（Caffeine 缓存命中）
     * 2. 加权平均 = 用户向量（点赞权重 3，播放权重 1）
     * 3. 与系统所有歌曲向量做余弦相似度点积
     * 4. 过滤已交互歌曲，取 Top-N 返回
     * </pre>
     * 冷启动用户（0 交互）：退化到"有向量的热门歌曲"
     *
     * @param userId 用户 ID（可选，默认 0 表示冷启动）
     * @param limit  返回数量，默认 10，范围 [1, 200]
     */
    @GetMapping("/vector")
    public ApiResponse<List<Song>> vectorRecommend(
            @RequestParam(required = false, defaultValue = "0") Long userId,
            @RequestParam(defaultValue = "10") int limit) {

        // 参数校验：防御非法 limit
        if (limit < 1) limit = 1;
        if (limit > 200) limit = 200;

        if (!vectorRecommender.isAvailable()) {
            return ApiResponse.error(503, "向量推荐未就绪：song_vectors 表为空。" +
                    "请先运行 python scripts/train_node2vec.py");
        }
        log.info("[VectorRecommendController] userId={} limit={}", userId, limit);
        List<Song> result = vectorRecommender.recommend(userId, limit);
        return ApiResponse.ok(result);
    }

    /**
     * 向量推荐服务状态（管理页可用）
     */
    @GetMapping("/vector/status")
    public ApiResponse<java.util.Map<String, Object>> status() {
        java.util.Map<String, Object> map = new java.util.HashMap<>();
        map.put("available", vectorRecommender.isAvailable());
        return ApiResponse.ok(map);
    }
}
