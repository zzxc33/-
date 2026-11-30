package com.music.recommendation.repository;

import com.music.recommendation.entity.CommentLike;
import org.springframework.data.jpa.repository.JpaRepository;

import java.util.Optional;

public interface CommentLikeRepository extends JpaRepository<CommentLike, Long> {

    /** 判断用户是否已点赞某评论 */
    boolean existsByCommentIdAndUserId(Long commentId, Long userId);

    /** 查询用户对某评论的点赞记录 */
    Optional<CommentLike> findByCommentIdAndUserId(Long commentId, Long userId);

    /** 删除用户对某评论的点赞记录（取消点赞） */
    void deleteByCommentIdAndUserId(Long commentId, Long userId);
}