from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from extensions import db
from models import Post, Reply

forum_bp = Blueprint('forum', __name__)


def ok(data=None, msg='success'):
    return jsonify({'code': 200, 'msg': msg, 'data': data})


def err(msg='error'):
    return jsonify({'code': 400, 'msg': msg}), 200


@forum_bp.route('/posts', methods=['GET'])
def list_posts():
    page = int(request.args.get('page', 1))
    page_size = int(request.args.get('page_size', 10))
    sort = request.args.get('sort', 'latest')

    query = Post.query.filter_by(status=1)
    if sort == 'hot':
        query = query.order_by(Post.views.desc())
    elif sort == 'reply':
        query = query.order_by(Post.reply_count.desc())
    else:
        query = query.order_by(Post.created_at.desc())

    total = query.count()
    posts = query.offset((page - 1) * page_size).limit(page_size).all()
    return ok({'list': [p.to_dict() for p in posts], 'total': total})


@forum_bp.route('/posts', methods=['POST'])
@jwt_required()
def create_post():
    uid = int(get_jwt_identity())
    data = request.get_json()
    title = data.get('title', '').strip()
    content = data.get('content', '').strip()
    if not title or not content:
        return err('标题和内容不能为空')

    post = Post(user_id=uid, title=title, content=content)
    db.session.add(post)
    db.session.commit()
    return ok(post.to_dict(detail=True), '发布成功')


@forum_bp.route('/posts/<int:post_id>', methods=['GET'])
def get_post(post_id):
    post = Post.query.get_or_404(post_id)
    post.views += 1
    db.session.commit()
    return ok(post.to_dict(detail=True))


@forum_bp.route('/posts/<int:post_id>/like', methods=['POST'])
@jwt_required()
def like_post(post_id):
    post = Post.query.get_or_404(post_id)
    post.likes += 1
    db.session.commit()
    return ok({'likes': post.likes})


@forum_bp.route('/posts/<int:post_id>/replies', methods=['GET'])
def get_replies(post_id):
    page = int(request.args.get('page', 1))
    page_size = int(request.args.get('page_size', 20))
    query = Reply.query.filter_by(post_id=post_id, status=1).order_by(Reply.created_at.asc())
    total = query.count()
    replies = query.offset((page - 1) * page_size).limit(page_size).all()
    return ok({'list': [r.to_dict() for r in replies], 'total': total})


@forum_bp.route('/posts/<int:post_id>/replies', methods=['POST'])
@jwt_required()
def add_reply(post_id):
    uid = int(get_jwt_identity())
    data = request.get_json()
    content = data.get('content', '').strip()
    if not content:
        return err('回复内容不能为空')

    post = Post.query.get_or_404(post_id)
    reply = Reply(post_id=post_id, user_id=uid, content=content)
    db.session.add(reply)
    post.reply_count += 1
    db.session.commit()
    return ok(reply.to_dict(), '回复成功')
