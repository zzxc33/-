package com.music.recommendation.service.recommendation;

import com.fasterxml.jackson.core.type.TypeReference;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.github.benmanes.caffeine.cache.Cache;
import com.github.benmanes.caffeine.cache.Caffeine;
import com.music.recommendation.entity.Song;
import com.music.recommendation.entity.SongVector;
import com.music.recommendation.repository.SongRepository;
import com.music.recommendation.repository.SongVectorRepository;
import com.music.recommendation.repository.UserSongInteractionRepository;
import jakarta.annotation.PostConstruct;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.stereotype.Service;

import java.util.*;
import java.util.concurrent.TimeUnit;
import java.util.stream.Collectors;

/**
 * Node2Vec 异构图在线向量检索
 * <p>
 * 流程：
 * <pre>
 * 用户已点赞歌曲 ──加权平均──▶ 用户向量 (128维)
 *                                  │
 *                                  ▼
 * 系统所有 song 向量 ──余弦相似度──▶ Top-N 候选 ──过滤已交互──▶ 返回
 * </pre>
 * <p>
 * 向量全部预加载进 Caffeine（启动时 + 后台刷新），推荐时 O(N) 余弦点积，
 * 70 首歌 ≈ 微秒级，万级歌库也能保持毫秒级。
 */
@Service
public class VectorRecommenderServiceImpl implements VectorRecommender {

    private static final Logger log = LoggerFactory.getLogger(VectorRecommenderServiceImpl.class);
    private static final ObjectMapper MAPPER = new ObjectMapper();

    private final SongVectorRepository vectorRepo;
    private final SongRepository songRepo;
    private final UserSongInteractionRepository interactionRepo;

    /** 启动时预加载全部 songId → double[] */
    private Cache<Long, double[]> vectors;

    public VectorRecommenderServiceImpl(SongVectorRepository vectorRepo,
                                       SongRepository songRepo,
                                       UserSongInteractionRepository interactionRepo) {
        this.vectorRepo = vectorRepo;
        this.songRepo = songRepo;
        this.interactionRepo = interactionRepo;
    }

    @PostConstruct
    public void init() {
        this.vectors = Caffeine.newBuilder()
                .maximumSize(50000)          // 预留万级歌库容量
                .expireAfterAccess(24, TimeUnit.HOURS)
                .build();
        reload();
    }

    /** 从数据库重载所有向量。Python 训练完可以手动触发刷新 */
    public void reload() {
        List<SongVector> all = vectorRepo.findAllVectors();
        vectors.invalidateAll();
        for (SongVector sv : all) {
            try {
                double[] vec = MAPPER.readValue(sv.getVectorJson(), new TypeReference<>() {});
                vectors.put(sv.getSongId(), vec);
            } catch (Exception e) {
                log.warn("向量解析失败 songId={}", sv.getSongId(), e);
            }
        }
        log.info("[VectorRecommender] 已加载 {}/{} 个歌曲向量", all.size(), songRepo.count());
    }

    @Override
    public boolean isAvailable() {
        return vectors.estimatedSize() > 0;
    }

    @Override
    public List<Song> recommend(Long userId, int limit) {
        long totalVectors = vectors.estimatedSize();
        if (totalVectors == 0) {
            log.debug("[VectorRecommender] 向量表为空，跳过推荐");
            return Collections.emptyList();
        }

        // === Step 1: 找用户交互过的歌曲并计算用户向量 ===
        // 权重 = like_count * 3 + play_count（点赞权重大）
        Map<Long, double[]> allVectors = vectors.asMap();
        Set<Long> interactedIds = new HashSet<>();
        double[] userVec = computeUserVector(userId, allVectors, interactedIds);

        if (userVec == null) {
            // 用户无交互 → 退化成"最热门向量节点"
            log.debug("[VectorRecommender] userId={} 无交互，退化为全局热门", userId);
            return fallbackPopularity(limit);
        }

        // === Step 2: 余弦相似度排序 ===
        int dim = userVec.length;
        List<Map.Entry<Long, Double>> scored = new ArrayList<>();
        for (Map.Entry<Long, double[]> e : allVectors.entrySet()) {
            Long songId = e.getKey();
            if (interactedIds.contains(songId)) continue;   // 过滤已交互
            double sim = cosine(userVec, e.getValue(), dim);
            if (!Double.isNaN(sim)) scored.add(Map.entry(songId, sim));
        }

        // === Step 3: Top-N + 批量加载 ===
        List<Long> topIds = scored.stream()
                .sorted(Map.Entry.<Long, Double>comparingByValue().reversed())
                .limit(limit * 2)
                .map(Map.Entry::getKey)
                .collect(Collectors.toList());

        Map<Long, Song> songMap = songRepo.findAllById(topIds).stream()
                .collect(Collectors.toMap(Song::getId, s -> s));

        List<Song> results = topIds.stream()
                .map(songMap::get)
                .filter(Objects::nonNull)
                .limit(limit)
                .collect(Collectors.toList());

        log.info("[VectorRecommender] userId={} → {} 首推荐 (userVecDim={}, candidatesScored={})",
                userId, results.size(), dim, scored.size());
        return results;
    }

    // -----------------------------------------------------------------------
    // 内部工具
    // -----------------------------------------------------------------------

    /**
     * 计算用户向量 = 交互过的歌曲向量的加权平均
     * 返回 null 表示该用户没有任何歌曲向量
     */
    private double[] computeUserVector(Long userId, Map<Long, double[]> allVectors, Set<Long> interactedIdsOut) {
        var interactions = interactionRepo.findByUserId(userId);
        if (interactions.isEmpty()) return null;

        double[] weighted = null;
        double totalWeight = 0;

        for (var it : interactions) {
            Long songId = it.getSongId();
            double[] vec = allVectors.get(songId);
            if (vec == null) continue;   // 这首歌没训练过向量

            interactedIdsOut.add(songId);

            double w = (it.getPlayCount() != null ? it.getPlayCount() : 0);
            if (Boolean.TRUE.equals(it.getIsLiked())) w += 3.0;
            if (w <= 0) w = 1.0;       // 兜底：有交互记录就算 1 分

            if (weighted == null) {
                weighted = new double[vec.length];
            }
            for (int i = 0; i < vec.length; i++) {
                weighted[i] += vec[i] * w;
            }
            totalWeight += w;
        }

        if (weighted == null || totalWeight == 0) return null;
        for (int i = 0; i < weighted.length; i++) {
            weighted[i] /= totalWeight;
        }

        // L2 归一化（余弦相似度计算所需）
        l2Normalize(weighted);
        return weighted;
    }

    private List<Song> fallbackPopularity(int limit) {
        // 没有任何交互信号时，退化为"播放量最高的、有向量的歌"
        List<Long> allSongIds = new ArrayList<>(vectors.asMap().keySet());
        return songRepo.findAllById(allSongIds).stream()
                .sorted(Comparator.comparing(Song::getPlayCount).reversed())
                .limit(limit)
                .collect(Collectors.toList());
    }

    /** 余弦相似度（两向量必须同维度） */
    private static double cosine(double[] a, double[] b, int dim) {
        double dot = 0, normA = 0, normB = 0;
        for (int i = 0; i < dim; i++) {
            dot   += a[i] * b[i];
            normA += a[i] * a[i];
            normB += b[i] * b[i];
        }
        double denom = Math.sqrt(normA) * Math.sqrt(normB);
        return denom == 0 ? 0 : dot / denom;
    }

    private static void l2Normalize(double[] v) {
        double n = 0;
        for (double x : v) n += x * x;
        n = Math.sqrt(n);
        if (n > 0) for (int i = 0; i < v.length; i++) v[i] /= n;
    }
}
