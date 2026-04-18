"""
测试数据初始化 + 接口冒烟测试
运行方式：python test_api.py
"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))

from app import create_app
from extensions import db
from models import User, Category, Movie

app = create_app()

# ── 1. 插入测试电影 ─────────────────────────────────────
def seed_movies():
    sample_movies = [
        ("熊出没·原始时代", "动画片", "熊大熊二与光头强的冒险故事", 4.8),
        ("飞驰人生2", "剧情片", "赛车手重回赛场的热血故事", 4.6),
        ("无问西东", "剧情片", "跨越时代的青春与理想", 4.5),
        ("唐人街探案3", "喜剧片", "侦探组合在东京的推理冒险", 4.3),
        ("长津湖", "战争片", "抗美援朝战场上的英雄史诗", 4.8),
        ("流浪地球2", "科幻片", "人类联合拯救太阳系的壮举", 4.7),
        ("消失的她", "悬疑片", "婚姻中的谎言与真相", 4.4),
        ("满江红", "剧情片", "岳飞精神的传承与坚守", 4.5),
        ("封神第一部", "动作片", "商周之战的神话史诗", 4.6),
        ("年会不能停", "喜剧片", "职场喜剧年终狂欢", 4.4),
        ("飞驰人生", "剧情片", "被禁赛赛车手的复出之路", 4.5),
        ("我和我的家乡", "喜剧片", "五个家乡故事的温情集锦", 4.3),
    ]
    cat_map = {c.name: c.id for c in Category.query.all()}

    added = 0
    for title, cat_name, desc, score in sample_movies:
        if not Movie.query.filter_by(title=title).first():
            cat_id = cat_map.get(cat_name) or cat_map.get('其他')
            m = Movie(
                title=title,
                category_id=cat_id,
                description=desc,
                score=score,
                score_count=100,
                views=1000 + added * 317,
                likes=200 + added * 51,
            )
            db.session.add(m)
            added += 1
    db.session.commit()
    print(f"✅ 插入 {added} 部测试电影，共 {Movie.query.count()} 部")

# ── 2. HTTP 接口测试 ─────────────────────────────────────
def test_apis():
    client = app.test_client()
    results = []

    def check(label, resp, expect_code=200):
        ok = resp.status_code == expect_code and resp.get_json().get('code') == 200
        status = "✅" if ok else "❌"
        results.append(f"  {status} {label} [{resp.status_code}]")

    # 注册
    r = client.post('/api/auth/register', json={
        'username': 'testuser', 'email': 'test@test.com', 'password': 'test123456'
    })
    j = r.get_json()
    check("POST /api/auth/register", r)
    token = j.get('data', {}).get('token', '')

    # 重复注册
    r2 = client.post('/api/auth/register', json={
        'username': 'testuser', 'email': 'test@test.com', 'password': 'test123456'
    })
    dup_blocked = r2.get_json().get('code') != 200
    results.append(f"  {'✅' if dup_blocked else '❌'} 重复注册被拦截")

    # 登录
    r = client.post('/api/auth/login', json={'username': 'testuser', 'password': 'test123456'})
    check("POST /api/auth/login", r)
    token = r.get_json().get('data', {}).get('token', token)

    # 管理员登录
    r = client.post('/api/auth/login', json={'username': 'admin', 'password': 'admin123'})
    check("POST /api/auth/login (admin)", r)
    admin_token = r.get_json().get('data', {}).get('token', '')

    headers = {'Authorization': f'Bearer {token}'}
    admin_headers = {'Authorization': f'Bearer {admin_token}'}

    # 获取个人信息
    r = client.get('/api/auth/me', headers=headers)
    check("GET  /api/auth/me", r)

    # 电影列表
    r = client.get('/api/movies/')
    check("GET  /api/movies/", r)
    movies = r.get_json().get('data', {}).get('list', [])
    results.append(f"  📽  返回电影数: {len(movies)}")

    if movies:
        mid = movies[0]['id']
        # 电影详情
        r = client.get(f'/api/movies/{mid}')
        check(f"GET  /api/movies/{mid} (详情)", r)

        # 点赞
        r = client.post(f'/api/movies/{mid}/like', headers=headers)
        check(f"POST /api/movies/{mid}/like", r)

        # 收藏
        r = client.post(f'/api/movies/{mid}/favorite', headers=headers)
        check(f"POST /api/movies/{mid}/favorite", r)

        # 评分
        r = client.post(f'/api/movies/{mid}/score', json={'score': 4.5}, headers=headers)
        check(f"POST /api/movies/{mid}/score", r)

        # 评论
        r = client.post(f'/api/movies/{mid}/comments',
                        json={'content': '这部电影太棒了！', 'rating': 4.5}, headers=headers)
        check(f"POST /api/movies/{mid}/comments", r)

    # 关键词搜索
    r = client.get('/api/movies/search_suggest?keyword=飞')
    check("GET  /api/movies/search_suggest", r)

    # 兴趣推荐（需登录）
    r = client.get('/api/recommend/', headers=headers)
    check("GET  /api/recommend/", r)
    rec_count = len(r.get_json().get('data', []))
    results.append(f"  🎯 推荐电影数: {rec_count}")

    # 论坛发帖
    r = client.post('/api/forum/posts',
                    json={'title': '推荐几部好电影', 'content': '最近看了很多好电影，来分享一下'},
                    headers=headers)
    check("POST /api/forum/posts", r)
    if r.get_json().get('code') == 200:
        pid = r.get_json()['data']['id']
        r = client.post(f'/api/forum/posts/{pid}/replies',
                        json={'content': '强烈推荐流浪地球2！'}, headers=headers)
        check(f"POST /api/forum/posts/{pid}/replies", r)

    # 管理员仪表板
    r = client.get('/api/admin/dashboard', headers=admin_headers)
    check("GET  /api/admin/dashboard", r)
    if r.get_json().get('code') == 200:
        d = r.get_json()['data']
        results.append(f"  📊 用户:{d['user_count']} 电影:{d['movie_count']} 评论:{d['comment_count']}")

    # 无权限访问管理接口
    r = client.get('/api/admin/dashboard', headers=headers)
    blocked = r.get_json().get('code') != 200
    results.append(f"  {'✅' if blocked else '❌'} 普通用户无法访问管理接口")

    print("\n── 接口测试结果 ──────────────────────────────")
    for line in results:
        print(line)

# ── 主入口 ─────────────────────────────────────────────
with app.app_context():
    print("── Step 1: 插入测试数据 ──")
    seed_movies()
    print("\n── Step 2: 接口冒烟测试 ──")
    test_apis()
    print("\n🎉 后端启动验证完成！")
    print("   运行 `python app.py` 即可启动后端服务（端口 5000）")
    print("   管理员账号: admin / admin123")
