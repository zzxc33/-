package com.music.recommendation.repository;

import com.music.recommendation.entity.SongVector;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;

import java.util.List;

public interface SongVectorRepository extends JpaRepository<SongVector, Long> {

    /** 取全部已训练的向量，用于启动时预加载 */
    @Query("SELECT sv FROM SongVector sv")
    List<SongVector> findAllVectors();

    /** 某个 song 是否有向量 */
    boolean existsById(Long songId);
}
