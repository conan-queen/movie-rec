from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
from extensions import db


class User(db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    avatar = db.Column(db.String(255), default='')
    nickname = db.Column(db.String(50), default='')
    gender = db.Column(db.String(10), default='')
    birthday = db.Column(db.Date, nullable=True)
    bio = db.Column(db.Text, default='')
    phone = db.Column(db.String(20), default='')
    role = db.Column(db.String(20), default='user')  # user / admin
    status = db.Column(db.Integer, default=1)  # 1=正常 0=禁用
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'avatar': self.avatar,
            'nickname': self.nickname or self.username,
            'gender': self.gender,
            'birthday': self.birthday.isoformat() if self.birthday else '',
            'bio': self.bio,
            'phone': self.phone,
            'role': self.role,
            'status': self.status,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S'),
        }


class Category(db.Model):
    __tablename__ = 'categories'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), nullable=False)
    description = db.Column(db.String(255), default='')
    icon = db.Column(db.String(255), default='')
    sort = db.Column(db.Integer, default=0)
    status = db.Column(db.Integer, default=1)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    movies = db.relationship('Movie', backref='category', lazy='dynamic')

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'icon': self.icon,
            'sort': self.sort,
            'status': self.status,
            'movie_count': self.movies.count(),
        }


class Movie(db.Model):
    __tablename__ = 'movies'
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    category_id = db.Column(db.Integer, db.ForeignKey('categories.id'), nullable=True)
    description = db.Column(db.Text, default='')
    detail = db.Column(db.Text, default='')
    cover = db.Column(db.String(255), default='')
    director = db.Column(db.String(100), default='')
    actors = db.Column(db.String(500), default='')
    year = db.Column(db.Integer, nullable=True)
    country = db.Column(db.String(50), default='')
    duration = db.Column(db.Integer, default=0)
    status = db.Column(db.Integer, default=1)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    # stats
    views = db.Column(db.Integer, default=0)
    likes = db.Column(db.Integer, default=0)
    favorites = db.Column(db.Integer, default=0)
    score = db.Column(db.Float, default=0.0)
    score_count = db.Column(db.Integer, default=0)
    comments_count = db.Column(db.Integer, default=0)

    def to_dict(self, simple=False):
        d = {
            'id': self.id,
            'title': self.title,
            'category_id': self.category_id,
            'category_name': self.category.name if self.category else '未分类',
            'cover': self.cover,
            'description': self.description,
            'score': round(self.score, 1),
            'views': self.views,
            'likes': self.likes,
            'favorites': self.favorites,
            'comments_count': self.comments_count,
            'status': self.status,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S'),
        }
        if not simple:
            d.update({
                'detail': self.detail,
                'director': self.director,
                'actors': self.actors,
                'year': self.year,
                'country': self.country,
                'duration': self.duration,
                'score_count': self.score_count,
            })
        return d


class UserBehavior(db.Model):
    """用户行为表：浏览/点赞/收藏/评分"""
    __tablename__ = 'user_behaviors'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    movie_id = db.Column(db.Integer, db.ForeignKey('movies.id'), nullable=False)
    behavior_type = db.Column(db.String(20), nullable=False)  # view/like/favorite/score
    value = db.Column(db.Float, default=1.0)  # score时为1-5
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    __table_args__ = (
        db.UniqueConstraint('user_id', 'movie_id', 'behavior_type', name='uq_user_movie_behavior'),
    )


class Comment(db.Model):
    __tablename__ = 'comments'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    movie_id = db.Column(db.Integer, db.ForeignKey('movies.id'), nullable=False)
    content = db.Column(db.Text, nullable=False)
    rating = db.Column(db.Float, default=0)  # 0=未评分
    status = db.Column(db.Integer, default=1)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    user = db.relationship('User', backref='comments')
    movie = db.relationship('Movie', backref='comments')

    def to_dict(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'movie_id': self.movie_id,
            'username': self.user.nickname or self.user.username,
            'avatar': self.user.avatar,
            'movie_title': self.movie.title,
            'content': self.content,
            'rating': self.rating,
            'status': self.status,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S'),
        }


class Post(db.Model):
    __tablename__ = 'posts'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    title = db.Column(db.String(200), nullable=False)
    content = db.Column(db.Text, nullable=False)
    views = db.Column(db.Integer, default=0)
    likes = db.Column(db.Integer, default=0)
    reply_count = db.Column(db.Integer, default=0)
    status = db.Column(db.Integer, default=1)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    user = db.relationship('User', backref='posts')
    replies = db.relationship('Reply', backref='post', lazy='dynamic')

    def to_dict(self, detail=False):
        d = {
            'id': self.id,
            'user_id': self.user_id,
            'username': self.user.nickname or self.user.username,
            'avatar': self.user.avatar,
            'title': self.title,
            'views': self.views,
            'likes': self.likes,
            'reply_count': self.reply_count,
            'status': self.status,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S'),
        }
        if detail:
            d['content'] = self.content
        return d


class Reply(db.Model):
    __tablename__ = 'replies'
    id = db.Column(db.Integer, primary_key=True)
    post_id = db.Column(db.Integer, db.ForeignKey('posts.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    content = db.Column(db.Text, nullable=False)
    likes = db.Column(db.Integer, default=0)
    status = db.Column(db.Integer, default=1)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    user = db.relationship('User', backref='replies')

    def to_dict(self):
        return {
            'id': self.id,
            'post_id': self.post_id,
            'user_id': self.user_id,
            'username': self.user.nickname or self.user.username,
            'avatar': self.user.avatar,
            'content': self.content,
            'likes': self.likes,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S'),
        }


class Banner(db.Model):
    __tablename__ = 'banners'
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), default='')
    image = db.Column(db.String(255), nullable=False)
    link = db.Column(db.String(255), default='')
    sort = db.Column(db.Integer, default=0)
    status = db.Column(db.Integer, default=1)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'image': self.image,
            'link': self.link,
            'sort': self.sort,
            'status': self.status,
        }
