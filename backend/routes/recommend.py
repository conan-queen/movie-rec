from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from models import Movie
from utils.collaborative_filter import get_recommendations

recommend_bp = Blueprint('recommend', __name__)


def ok(data=None, msg='success'):
    return jsonify({'code': 200, 'msg': msg, 'data': data})


@recommend_bp.route('/', methods=['GET'])
@jwt_required()
def recommend():
    uid = int(get_jwt_identity())
    movie_ids = get_recommendations(uid, top_k=20)
    movies = []
    for mid in movie_ids:
        m = Movie.query.get(mid)
        if m and m.status == 1:
            movies.append(m.to_dict(simple=True))
    return ok(movies)
