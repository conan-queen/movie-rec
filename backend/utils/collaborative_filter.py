"""
协同过滤推荐算法（用户基础）
基于用户的评分、收藏、浏览行为计算用户相似度，推荐目标用户可能感兴趣的电影
"""
import numpy as np
from collections import defaultdict
from extensions import db
from models import UserBehavior, Movie


# 行为权重
BEHAVIOR_WEIGHTS = {
    'score': 1.0,      # 评分（最高权重，最能反映偏好）
    'favorite': 0.8,   # 收藏
    'like': 0.5,       # 点赞
    'view': 0.1,       # 浏览
}


def build_user_movie_matrix():
    """构建用户-电影评分矩阵"""
    behaviors = UserBehavior.query.all()
    user_movie = defaultdict(lambda: defaultdict(float))

    for b in behaviors:
        weight = BEHAVIOR_WEIGHTS.get(b.behavior_type, 0.1)
        if b.behavior_type == 'score':
            # 评分归一化到0-1: (score/5) * weight_score
            user_movie[b.user_id][b.movie_id] += (b.value / 5.0) * weight
        else:
            user_movie[b.user_id][b.movie_id] += weight

    return dict(user_movie)


def cosine_similarity(vec1, vec2):
    """计算两个用户向量的余弦相似度"""
    common_movies = set(vec1.keys()) & set(vec2.keys())
    if not common_movies:
        return 0.0

    dot = sum(vec1[m] * vec2[m] for m in common_movies)
    norm1 = np.sqrt(sum(v ** 2 for v in vec1.values()))
    norm2 = np.sqrt(sum(v ** 2 for v in vec2.values()))

    if norm1 == 0 or norm2 == 0:
        return 0.0
    return dot / (norm1 * norm2)


def get_recommendations(user_id, top_k=20, neighbor_k=10):
    """
    为目标用户生成推荐列表
    :param user_id: 目标用户ID
    :param top_k: 推荐电影数量
    :param neighbor_k: 相似用户数量
    :return: 推荐电影ID列表
    """
    user_movie_matrix = build_user_movie_matrix()

    if user_id not in user_movie_matrix:
        # 冷启动：返回热门电影
        hot = Movie.query.filter_by(status=1).order_by(
            Movie.views.desc()
        ).limit(top_k).all()
        return [m.id for m in hot]

    target_vec = user_movie_matrix[user_id]
    target_movies = set(target_vec.keys())

    # 计算与其他用户的相似度
    similarities = []
    for uid, vec in user_movie_matrix.items():
        if uid == user_id:
            continue
        sim = cosine_similarity(target_vec, vec)
        if sim > 0:
            similarities.append((uid, sim))

    # 取最相似的K个用户
    similarities.sort(key=lambda x: x[1], reverse=True)
    neighbors = similarities[:neighbor_k]

    if not neighbors:
        # 没有相似用户，返回热门
        hot = Movie.query.filter_by(status=1).order_by(
            Movie.views.desc()
        ).limit(top_k).all()
        return [m.id for m in hot]

    # 加权求和推荐分数
    movie_scores = defaultdict(float)
    sim_sum = defaultdict(float)

    for neighbor_id, sim in neighbors:
        neighbor_vec = user_movie_matrix[neighbor_id]
        for movie_id, score in neighbor_vec.items():
            if movie_id not in target_movies:  # 只推荐用户未接触过的电影
                movie_scores[movie_id] += sim * score
                sim_sum[movie_id] += sim

    # 归一化
    final_scores = {}
    for movie_id, score in movie_scores.items():
        if sim_sum[movie_id] > 0:
            final_scores[movie_id] = score / sim_sum[movie_id]

    # 排序取TopK
    sorted_movies = sorted(final_scores.items(), key=lambda x: x[1], reverse=True)
    recommended_ids = [mid for mid, _ in sorted_movies[:top_k]]

    # 如果推荐不够，用热门补足
    if len(recommended_ids) < top_k:
        hot = Movie.query.filter_by(status=1).order_by(Movie.views.desc()).limit(top_k * 2).all()
        for m in hot:
            if m.id not in target_movies and m.id not in recommended_ids:
                recommended_ids.append(m.id)
            if len(recommended_ids) >= top_k:
                break

    return recommended_ids[:top_k]
