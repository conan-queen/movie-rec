from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity, verify_jwt_in_request
from extensions import db
from models import Movie, Category, UserBehavior, Comment, User
from sqlalchemy import or_

movies_bp = Blueprint('movies', __name__)


def ok(data=None, msg='success'):
    return jsonify({'code': 200, 'msg': msg, 'data': data})


def err(msg='error', code=400):
    return jsonify({'code': code, 'msg': msg}), 200


@movies_bp.route('/', methods=['GET'])
def list_movies():
    page = int(request.args.get('page', 1))
    page_size = int(request.args.get('page_size', 20))
    category_id = request.args.get('category_id')
    keyword = request.args.get('keyword', '').strip()
    sort = request.args.get('sort', 'created_at')
    order = request.args.get('order', 'desc')

    query = Movie.query.filter_by(status=1)
    if category_id:
        query = query.filter_by(category_id=int(category_id))
    if keyword:
        query = query.filter(Movie.title.contains(keyword))

    sort_col = getattr(Movie, sort, Movie.created_at)
    if order == 'desc':
        query = query.order_by(sort_col.desc())
    else:
        query = query.order_by(sort_col.asc())

    total = query.count()
    movies = query.offset((page - 1) * page_size).limit(page_size).all()
    return ok({
        'list': [m.to_dict(simple=True) for m in movies],
        'total': total,
        'page': page,
        'page_size': page_size,
    })


@movies_bp.route('/search_suggest', methods=['GET'])
def search_suggest():
    keyword = request.args.get('keyword', '').strip()
    if not keyword:
        return ok([])
    movies = Movie.query.filter(
        Movie.title.contains(keyword), Movie.status == 1
    ).limit(8).all()
    return ok([{'id': m.id, 'title': m.title, 'cover': m.cover} for m in movies])


@movies_bp.route('/hot', methods=['GET'])
def hot_movies():
    movies = Movie.query.filter_by(status=1).order_by(Movie.views.desc()).limit(10).all()
    return ok([m.to_dict(simple=True) for m in movies])


@movies_bp.route('/<int:movie_id>', methods=['GET'])
def get_movie(movie_id):
    movie = Movie.query.get_or_404(movie_id)
    # 增加浏览量
    movie.views += 1
    # 记录浏览行为（如已登录）
    try:
        verify_jwt_in_request(optional=True)
        uid = get_jwt_identity()
        if uid:
            _record_behavior(int(uid), movie_id, 'view', 1.0)
    except Exception:
        pass
    db.session.commit()
    return ok(movie.to_dict())


@movies_bp.route('/<int:movie_id>/like', methods=['POST'])
@jwt_required()
def like_movie(movie_id):
    uid = int(get_jwt_identity())
    movie = Movie.query.get_or_404(movie_id)
    existing = UserBehavior.query.filter_by(
        user_id=uid, movie_id=movie_id, behavior_type='like'
    ).first()
    if existing:
        db.session.delete(existing)
        movie.likes = max(0, movie.likes - 1)
        db.session.commit()
        return ok({'liked': False, 'likes': movie.likes})
    else:
        _record_behavior(uid, movie_id, 'like', 1.0)
        movie.likes += 1
        db.session.commit()
        return ok({'liked': True, 'likes': movie.likes})


@movies_bp.route('/<int:movie_id>/favorite', methods=['POST'])
@jwt_required()
def favorite_movie(movie_id):
    uid = int(get_jwt_identity())
    movie = Movie.query.get_or_404(movie_id)
    existing = UserBehavior.query.filter_by(
        user_id=uid, movie_id=movie_id, behavior_type='favorite'
    ).first()
    if existing:
        db.session.delete(existing)
        movie.favorites = max(0, movie.favorites - 1)
        db.session.commit()
        return ok({'favorited': False})
    else:
        _record_behavior(uid, movie_id, 'favorite', 1.0)
        movie.favorites += 1
        db.session.commit()
        return ok({'favorited': True})


@movies_bp.route('/<int:movie_id>/score', methods=['POST'])
@jwt_required()
def score_movie(movie_id):
    uid = int(get_jwt_identity())
    data = request.get_json()
    score = float(data.get('score', 0))
    if score < 1 or score > 5:
        return err('评分范围1-5')

    movie = Movie.query.get_or_404(movie_id)
    existing = UserBehavior.query.filter_by(
        user_id=uid, movie_id=movie_id, behavior_type='score'
    ).first()

    if existing:
        old_score = existing.value
        existing.value = score
        # 重新计算平均分
        total = movie.score * movie.score_count - old_score + score
        movie.score = total / movie.score_count
    else:
        existing = UserBehavior(user_id=uid, movie_id=movie_id, behavior_type='score', value=score)
        db.session.add(existing)
        total = movie.score * movie.score_count + score
        movie.score_count += 1
        movie.score = total / movie.score_count

    db.session.commit()
    return ok({'score': round(movie.score, 2)})


@movies_bp.route('/<int:movie_id>/user_status', methods=['GET'])
@jwt_required()
def user_status(movie_id):
    uid = int(get_jwt_identity())
    liked = UserBehavior.query.filter_by(user_id=uid, movie_id=movie_id, behavior_type='like').first() is not None
    favorited = UserBehavior.query.filter_by(user_id=uid, movie_id=movie_id, behavior_type='favorite').first() is not None
    scored = UserBehavior.query.filter_by(user_id=uid, movie_id=movie_id, behavior_type='score').first()
    return ok({
        'liked': liked,
        'favorited': favorited,
        'score': scored.value if scored else 0,
    })


@movies_bp.route('/<int:movie_id>/comments', methods=['GET'])
def get_comments(movie_id):
    page = int(request.args.get('page', 1))
    page_size = int(request.args.get('page_size', 10))
    query = Comment.query.filter_by(movie_id=movie_id, status=1).order_by(Comment.created_at.desc())
    total = query.count()
    comments = query.offset((page - 1) * page_size).limit(page_size).all()
    return ok({'list': [c.to_dict() for c in comments], 'total': total})


@movies_bp.route('/<int:movie_id>/comments', methods=['POST'])
@jwt_required()
def add_comment(movie_id):
    uid = int(get_jwt_identity())
    data = request.get_json()
    content = data.get('content', '').strip()
    rating = float(data.get('rating', 0))
    if not content:
        return err('评论内容不能为空')

    movie = Movie.query.get_or_404(movie_id)
    comment = Comment(user_id=uid, movie_id=movie_id, content=content, rating=rating)
    db.session.add(comment)
    movie.comments_count += 1

    # 同步评分行为
    if rating > 0:
        _record_behavior(uid, movie_id, 'score', rating)

    db.session.commit()
    return ok(comment.to_dict(), '评论成功')


@movies_bp.route('/categories', methods=['GET'])
def get_categories():
    cats = Category.query.filter_by(status=1).order_by(Category.sort.asc()).all()
    return ok([c.to_dict() for c in cats])


def _record_behavior(user_id, movie_id, behavior_type, value):
    existing = UserBehavior.query.filter_by(
        user_id=user_id, movie_id=movie_id, behavior_type=behavior_type
    ).first()
    if existing:
        existing.value = value
    else:
        b = UserBehavior(user_id=user_id, movie_id=movie_id, behavior_type=behavior_type, value=value)
        db.session.add(b)
