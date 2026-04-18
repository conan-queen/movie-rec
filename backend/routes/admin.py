from flask import Blueprint, request, jsonify, current_app
from flask_jwt_extended import jwt_required, get_jwt_identity
from functools import wraps
from extensions import db
from models import User, Movie, Category, Comment, Post, Reply, Banner
import os, uuid

admin_bp = Blueprint('admin', __name__)


def ok(data=None, msg='success'):
    return jsonify({'code': 200, 'msg': msg, 'data': data})


def err(msg='error', code=400):
    return jsonify({'code': code, 'msg': msg}), 200


def admin_required(fn):
    @wraps(fn)
    @jwt_required()
    def wrapper(*args, **kwargs):
        uid = int(get_jwt_identity())
        user = User.query.get(uid)
        if not user or user.role != 'admin':
            return err('无权限', 403)
        return fn(*args, **kwargs)
    return wrapper


# ===== 仪表板 =====
@admin_bp.route('/dashboard', methods=['GET'])
@admin_required
def dashboard():
    from sqlalchemy import func
    user_count = User.query.count()
    movie_count = Movie.query.count()
    comment_count = Comment.query.count()
    post_count = Post.query.count()

    hot_movies = Movie.query.order_by(Movie.views.desc()).limit(5).all()
    categories = Category.query.filter_by(status=1).all()

    return ok({
        'user_count': user_count,
        'movie_count': movie_count,
        'comment_count': comment_count,
        'post_count': post_count,
        'hot_movies': [{'id': m.id, 'title': m.title, 'views': m.views, 'likes': m.likes} for m in hot_movies],
        'categories': [{'name': c.name, 'count': c.movies.filter_by(status=1).count()} for c in categories],
    })


# ===== 用户管理 =====
@admin_bp.route('/users', methods=['GET'])
@admin_required
def list_users():
    page = int(request.args.get('page', 1))
    page_size = int(request.args.get('page_size', 20))
    keyword = request.args.get('keyword', '').strip()

    query = User.query
    if keyword:
        query = query.filter(
            (User.username.contains(keyword)) | (User.email.contains(keyword)) | (User.nickname.contains(keyword))
        )
    total = query.count()
    users = query.order_by(User.created_at.desc()).offset((page - 1) * page_size).limit(page_size).all()
    return ok({'list': [u.to_dict() for u in users], 'total': total})


@admin_bp.route('/users/<int:uid>', methods=['GET'])
@admin_required
def get_user(uid):
    user = User.query.get_or_404(uid)
    return ok(user.to_dict())


@admin_bp.route('/users', methods=['POST'])
@admin_required
def create_user():
    data = request.get_json()
    username = data.get('username', '').strip()
    email = data.get('email', '').strip()
    password = data.get('password', 'abc123456')

    if User.query.filter_by(username=username).first():
        return err('用户名已存在')
    if User.query.filter_by(email=email).first():
        return err('邮箱已存在')

    user = User(
        username=username, email=email,
        nickname=data.get('nickname', username),
        role=data.get('role', 'user'),
        phone=data.get('phone', ''),
    )
    user.set_password(password)
    db.session.add(user)
    db.session.commit()
    return ok(user.to_dict(), '创建成功')


@admin_bp.route('/users/<int:uid>', methods=['PUT'])
@admin_required
def update_user(uid):
    user = User.query.get_or_404(uid)
    data = request.get_json()
    for field in ['nickname', 'email', 'phone', 'role', 'status', 'gender']:
        if field in data:
            setattr(user, field, data[field])
    if data.get('password'):
        user.set_password(data['password'])
    db.session.commit()
    return ok(user.to_dict(), '更新成功')


@admin_bp.route('/users/<int:uid>', methods=['DELETE'])
@admin_required
def delete_user(uid):
    user = User.query.get_or_404(uid)
    db.session.delete(user)
    db.session.commit()
    return ok(msg='删除成功')


# ===== 分类管理 =====
@admin_bp.route('/categories', methods=['GET'])
@admin_required
def list_categories():
    cats = Category.query.order_by(Category.sort.asc()).all()
    return ok([c.to_dict() for c in cats])


@admin_bp.route('/categories', methods=['POST'])
@admin_required
def create_category():
    data = request.get_json()
    cat = Category(
        name=data.get('name', ''),
        description=data.get('description', ''),
        sort=int(data.get('sort', 0)),
    )
    db.session.add(cat)
    db.session.commit()
    return ok(cat.to_dict(), '创建成功')


@admin_bp.route('/categories/<int:cid>', methods=['PUT'])
@admin_required
def update_category(cid):
    cat = Category.query.get_or_404(cid)
    data = request.get_json()
    for field in ['name', 'description', 'sort', 'status']:
        if field in data:
            setattr(cat, field, data[field])
    db.session.commit()
    return ok(cat.to_dict(), '更新成功')


@admin_bp.route('/categories/<int:cid>', methods=['DELETE'])
@admin_required
def delete_category(cid):
    cat = Category.query.get_or_404(cid)
    db.session.delete(cat)
    db.session.commit()
    return ok(msg='删除成功')


# ===== 电影管理 =====
@admin_bp.route('/movies', methods=['GET'])
@admin_required
def list_movies():
    page = int(request.args.get('page', 1))
    page_size = int(request.args.get('page_size', 20))
    keyword = request.args.get('keyword', '').strip()
    category_id = request.args.get('category_id')

    query = Movie.query
    if keyword:
        query = query.filter(Movie.title.contains(keyword))
    if category_id:
        query = query.filter_by(category_id=int(category_id))

    total = query.count()
    movies = query.order_by(Movie.created_at.desc()).offset((page - 1) * page_size).limit(page_size).all()
    return ok({'list': [m.to_dict() for m in movies], 'total': total})


@admin_bp.route('/movies', methods=['POST'])
@admin_required
def create_movie():
    data = request.get_json()
    movie = Movie(
        title=data.get('title', ''),
        category_id=data.get('category_id') or None,
        description=data.get('description', ''),
        detail=data.get('detail', ''),
        cover=data.get('cover', ''),
        director=data.get('director', ''),
        actors=data.get('actors', ''),
        year=data.get('year') or None,
        country=data.get('country', ''),
        duration=int(data.get('duration', 0)),
        status=int(data.get('status', 1)),
    )
    db.session.add(movie)
    db.session.commit()
    return ok(movie.to_dict(), '创建成功')


@admin_bp.route('/movies/<int:mid>', methods=['GET'])
@admin_required
def get_movie(mid):
    movie = Movie.query.get_or_404(mid)
    return ok(movie.to_dict())


@admin_bp.route('/movies/<int:mid>', methods=['PUT'])
@admin_required
def update_movie(mid):
    movie = Movie.query.get_or_404(mid)
    data = request.get_json()
    for field in ['title', 'category_id', 'description', 'detail', 'cover', 'director', 'actors', 'year', 'country', 'duration', 'status']:
        if field in data:
            setattr(movie, field, data[field])
    db.session.commit()
    return ok(movie.to_dict(), '更新成功')


@admin_bp.route('/movies/<int:mid>', methods=['DELETE'])
@admin_required
def delete_movie(mid):
    movie = Movie.query.get_or_404(mid)
    db.session.delete(movie)
    db.session.commit()
    return ok(msg='删除成功')


@admin_bp.route('/movies/upload_cover', methods=['POST'])
@admin_required
def upload_cover():
    if 'file' not in request.files:
        return err('请选择文件')
    file = request.files['file']
    ext = file.filename.rsplit('.', 1)[-1].lower()
    filename = f"{uuid.uuid4().hex}.{ext}"
    save_path = os.path.join(current_app.config['UPLOAD_FOLDER'], 'covers', filename)
    file.save(save_path)
    return ok({'url': f"/uploads/covers/{filename}"})


# ===== 评论管理 =====
@admin_bp.route('/comments', methods=['GET'])
@admin_required
def list_comments():
    page = int(request.args.get('page', 1))
    page_size = int(request.args.get('page_size', 20))
    keyword = request.args.get('keyword', '').strip()

    query = Comment.query
    if keyword:
        query = query.filter(Comment.content.contains(keyword))

    total = query.count()
    comments = query.order_by(Comment.created_at.desc()).offset((page - 1) * page_size).limit(page_size).all()
    return ok({'list': [c.to_dict() for c in comments], 'total': total})


@admin_bp.route('/comments/<int:cid>', methods=['PUT'])
@admin_required
def update_comment(cid):
    comment = Comment.query.get_or_404(cid)
    data = request.get_json()
    if 'status' in data:
        comment.status = data['status']
    db.session.commit()
    return ok(msg='更新成功')


@admin_bp.route('/comments/<int:cid>', methods=['DELETE'])
@admin_required
def delete_comment(cid):
    comment = Comment.query.get_or_404(cid)
    db.session.delete(comment)
    db.session.commit()
    return ok(msg='删除成功')


# ===== 论坛管理 =====
@admin_bp.route('/posts', methods=['GET'])
@admin_required
def list_posts():
    page = int(request.args.get('page', 1))
    page_size = int(request.args.get('page_size', 20))
    keyword = request.args.get('keyword', '').strip()

    query = Post.query
    if keyword:
        query = query.filter(Post.title.contains(keyword))

    total = query.count()
    posts = query.order_by(Post.created_at.desc()).offset((page - 1) * page_size).limit(page_size).all()
    return ok({'list': [p.to_dict() for p in posts], 'total': total})


@admin_bp.route('/posts/<int:pid>', methods=['PUT'])
@admin_required
def update_post(pid):
    post = Post.query.get_or_404(pid)
    data = request.get_json()
    if 'status' in data:
        post.status = data['status']
    db.session.commit()
    return ok(msg='更新成功')


@admin_bp.route('/posts/<int:pid>', methods=['DELETE'])
@admin_required
def delete_post(pid):
    post = Post.query.get_or_404(pid)
    db.session.delete(post)
    db.session.commit()
    return ok(msg='删除成功')


# ===== 轮播图管理 =====
@admin_bp.route('/banners', methods=['GET'])
@admin_required
def list_banners():
    banners = Banner.query.order_by(Banner.sort.asc()).all()
    return ok([b.to_dict() for b in banners])


@admin_bp.route('/banners', methods=['POST'])
@admin_required
def create_banner():
    data = request.get_json()
    banner = Banner(
        title=data.get('title', ''),
        image=data.get('image', ''),
        link=data.get('link', ''),
        sort=int(data.get('sort', 0)),
    )
    db.session.add(banner)
    db.session.commit()
    return ok(banner.to_dict(), '创建成功')


@admin_bp.route('/banners/<int:bid>', methods=['PUT'])
@admin_required
def update_banner(bid):
    banner = Banner.query.get_or_404(bid)
    data = request.get_json()
    for field in ['title', 'image', 'link', 'sort', 'status']:
        if field in data:
            setattr(banner, field, data[field])
    db.session.commit()
    return ok(banner.to_dict(), '更新成功')


@admin_bp.route('/banners/<int:bid>', methods=['DELETE'])
@admin_required
def delete_banner(bid):
    banner = Banner.query.get_or_404(bid)
    db.session.delete(banner)
    db.session.commit()
    return ok(msg='删除成功')


@admin_bp.route('/banners/upload', methods=['POST'])
@admin_required
def upload_banner():
    if 'file' not in request.files:
        return err('请选择文件')
    file = request.files['file']
    ext = file.filename.rsplit('.', 1)[-1].lower()
    filename = f"{uuid.uuid4().hex}.{ext}"
    save_path = os.path.join(current_app.config['UPLOAD_FOLDER'], 'banners', filename)
    file.save(save_path)
    return ok({'url': f"/uploads/banners/{filename}"})
