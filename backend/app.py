from flask import Flask, send_from_directory
from config import Config
from extensions import db, jwt, cors
import os


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)
    jwt.init_app(app)
    cors.init_app(app, resources={r"/api/*": {"origins": "*"}})

    # 注册蓝图
    from routes.auth import auth_bp
    from routes.movies import movies_bp
    from routes.recommend import recommend_bp
    from routes.forum import forum_bp
    from routes.user import user_bp
    from routes.admin import admin_bp

    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    app.register_blueprint(movies_bp, url_prefix='/api/movies')
    app.register_blueprint(recommend_bp, url_prefix='/api/recommend')
    app.register_blueprint(forum_bp, url_prefix='/api/forum')
    app.register_blueprint(user_bp, url_prefix='/api/user')
    app.register_blueprint(admin_bp, url_prefix='/api/admin')

    # 静态文件服务（上传的图片）
    @app.route('/uploads/<path:filename>')
    def uploaded_file(filename):
        upload_folder = app.config['UPLOAD_FOLDER']
        return send_from_directory(upload_folder, filename)

    # 确保上传目录存在
    os.makedirs(os.path.join(app.config['UPLOAD_FOLDER'], 'avatars'), exist_ok=True)
    os.makedirs(os.path.join(app.config['UPLOAD_FOLDER'], 'covers'), exist_ok=True)
    os.makedirs(os.path.join(app.config['UPLOAD_FOLDER'], 'banners'), exist_ok=True)

    with app.app_context():
        db.create_all()
        _init_data()

    return app


def _init_data():
    """初始化基础数据"""
    from models import User, Category
    # 创建管理员账号
    if not User.query.filter_by(username='admin').first():
        admin = User(
            username='admin',
            email='admin@example.com',
            nickname='管理员',
            role='admin',
            phone='13888888888',
        )
        admin.set_password('admin123')
        db.session.add(admin)

    # 创建默认分类
    default_categories = ['动作片','动画片','剧情片','科幻片','恐怖片','喜剧片','爱情片','战争片','纪录片','其他']
    for name in default_categories:
        if not Category.query.filter_by(name=name).first():
            db.session.add(Category(name=name))

    db.session.commit()


if __name__ == '__main__':
    app = create_app()
    app.run(debug=True, host='0.0.0.0', port=5000)
