from flask import Blueprint, request, jsonify
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
from extensions import db
from models import User

auth_bp = Blueprint('auth', __name__)


def ok(data=None, msg='success'):
    return jsonify({'code': 200, 'msg': msg, 'data': data})


def err(msg='error', code=400):
    return jsonify({'code': code, 'msg': msg}), 200


@auth_bp.route('/register', methods=['POST'])
def register():
    data = request.get_json()
    username = data.get('username', '').strip()
    email = data.get('email', '').strip()
    password = data.get('password', '')

    if not username or not email or not password:
        return err('请填写完整信息')
    if len(password) < 6:
        return err('密码至少6位')
    if User.query.filter_by(username=username).first():
        return err('用户名已存在')
    if User.query.filter_by(email=email).first():
        return err('邮箱已被注册')

    user = User(username=username, email=email, nickname=username)
    user.set_password(password)
    db.session.add(user)
    db.session.commit()

    token = create_access_token(identity=str(user.id))
    return ok({'token': token, 'user': user.to_dict()}, '注册成功')


@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    username = data.get('username', '').strip()
    password = data.get('password', '')

    user = User.query.filter(
        (User.username == username) | (User.email == username)
    ).first()

    if not user or not user.check_password(password):
        return err('用户名或密码错误')
    if user.status == 0:
        return err('账号已被禁用')

    token = create_access_token(identity=str(user.id))
    return ok({'token': token, 'user': user.to_dict()}, '登录成功')


@auth_bp.route('/me', methods=['GET'])
@jwt_required()
def me():
    uid = int(get_jwt_identity())
    user = User.query.get(uid)
    if not user:
        return err('用户不存在', 401)
    return ok(user.to_dict())
