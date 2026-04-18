from flask import Blueprint, request, jsonify, current_app
from flask_jwt_extended import jwt_required, get_jwt_identity
from extensions import db
from models import User, UserBehavior, Movie
import os, uuid
from datetime import datetime

user_bp = Blueprint('user', __name__)


def ok(data=None, msg='success'):
    return jsonify({'code': 200, 'msg': msg, 'data': data})


def err(msg='error'):
    return jsonify({'code': 400, 'msg': msg}), 200


@user_bp.route('/profile', methods=['GET'])
@jwt_required()
def get_profile():
    uid = int(get_jwt_identity())
    user = User.query.get_or_404(uid)
    return ok(user.to_dict())


@user_bp.route('/profile', methods=['PUT'])
@jwt_required()
def update_profile():
    uid = int(get_jwt_identity())
    user = User.query.get_or_404(uid)
    data = request.get_json()

    if 'nickname' in data:
        user.nickname = data['nickname']
    if 'gender' in data:
        user.gender = data['gender']
    if 'birthday' in data and data['birthday']:
        try:
            user.birthday = datetime.strptime(data['birthday'], '%Y-%m-%d').date()
        except Exception:
            pass
    if 'bio' in data:
        user.bio = data['bio']
    if 'phone' in data:
        user.phone = data['phone']

    db.session.commit()
    return ok(user.to_dict(), '保存成功')


@user_bp.route('/change_password', methods=['POST'])
@jwt_required()
def change_password():
    uid = int(get_jwt_identity())
    user = User.query.get_or_404(uid)
    data = request.get_json()
    old_pwd = data.get('old_password', '')
    new_pwd = data.get('new_password', '')

    if not user.check_password(old_pwd):
        return err('原密码错误')
    if len(new_pwd) < 6:
        return err('新密码至少6位')

    user.set_password(new_pwd)
    db.session.commit()
    return ok(msg='密码修改成功')


@user_bp.route('/avatar', methods=['POST'])
@jwt_required()
def upload_avatar():
    uid = int(get_jwt_identity())
    user = User.query.get_or_404(uid)

    if 'file' not in request.files:
        return err('请选择文件')
    file = request.files['file']
    if file.filename == '':
        return err('文件名不能为空')

    ext = file.filename.rsplit('.', 1)[-1].lower()
    if ext not in current_app.config['ALLOWED_EXTENSIONS']:
        return err('不支持的文件格式')

    filename = f"{uuid.uuid4().hex}.{ext}"
    save_path = os.path.join(current_app.config['UPLOAD_FOLDER'], 'avatars', filename)
    file.save(save_path)

    user.avatar = f"/uploads/avatars/{filename}"
    db.session.commit()
    return ok({'avatar': user.avatar}, '头像上传成功')


@user_bp.route('/favorites', methods=['GET'])
@jwt_required()
def get_favorites():
    uid = int(get_jwt_identity())
    page = int(request.args.get('page', 1))
    page_size = int(request.args.get('page_size', 20))

    query = UserBehavior.query.filter_by(
        user_id=uid, behavior_type='favorite'
    ).order_by(UserBehavior.created_at.desc())
    total = query.count()
    behaviors = query.offset((page - 1) * page_size).limit(page_size).all()

    movies = []
    for b in behaviors:
        m = Movie.query.get(b.movie_id)
        if m:
            movies.append(m.to_dict(simple=True))

    return ok({'list': movies, 'total': total})
