"""
批量抓取豆瓣电影数据并导入数据库
运行方式：python fetch_movies.py
"""
import requests
import time
import sys
import os
sys.path.insert(0, os.path.dirname(__file__))

from app import create_app
from extensions import db
from models import Movie, Category

# 豆瓣电影分类和对应ID
DOUBAN_TAGS = [
    ('动作片', '动作'),
    ('喜剧片', '喜剧'),
    ('爱情片', '爱情'),
    ('科幻片', '科幻'),
    ('剧情片', '剧情'),
    ('战争片', '战争'),
    ('动画片', '动画'),
    ('恐怖片', '恐怖'),
]

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
    'Referer': 'https://movie.douban.com',
}

def fetch_movies_by_tag(tag, count=20):
    """抓取豆瓣某分类下的电影"""
    url = f'https://movie.douban.com/j/search_subjects'
    params = {
        'type': 'movie',
        'tag': tag,
        'sort': 'recommend',
        'page_limit': count,
        'page_start': 0,
    }
    try:
        res = requests.get(url, params=params, headers=HEADERS, timeout=10)
        data = res.json()
        return data.get('subjects', [])
    except Exception as e:
        print(f'  抓取失败: {e}')
        return []

def fetch_movie_detail(douban_id):
    """抓取电影详情"""
    url = f'https://movie.douban.com/subject/{douban_id}/'
    try:
        res = requests.get(url, headers=HEADERS, timeout=10)
        from bs4 import BeautifulSoup
        soup = BeautifulSoup(res.text, 'html.parser')

        # 简介
        desc = ''
        intro = soup.select_one('#link-report-intra .all.hidden span')
        if not intro:
            intro = soup.select_one('#link-report-intra span[property="v:summary"]')
        if intro:
            desc = intro.get_text(strip=True)

        # 导演
        director = ''
        d = soup.select_one('a[rel="v:directedBy"]')
        if d:
            director = d.get_text(strip=True)

        # 主演
        actors = []
        for a in soup.select('a[rel="v:starring"]')[:5]:
            actors.append(a.get_text(strip=True))

        # 年份
        year = ''
        y = soup.select_one('span.year')
        if y:
            year = y.get_text(strip=True).strip('()')

        # 国家
        country = ''
        info = soup.select_one('#info')
        if info:
            text = info.get_text()
            for line in text.split('\n'):
                if '制片国家/地区' in line or '产地' in line:
                    country = line.split(':')[-1].strip().split('/')[0].strip()
                    break

        return {
            'description': desc[:200] if desc else '',
            'director': director,
            'actors': '、'.join(actors),
            'year': int(year) if year.isdigit() else None,
            'country': country[:20] if country else '',
        }
    except Exception as e:
        return {}

app = create_app()

with app.app_context():
    cat_map = {c.name: c.id for c in Category.query.all()}
    total_added = 0

    for cat_name, tag in DOUBAN_TAGS:
        print(f'\n📽  正在抓取【{cat_name}】...')
        cat_id = cat_map.get(cat_name)
        if not cat_id:
            print(f'  分类不存在，跳过')
            continue

        movies = fetch_movies_by_tag(tag, count=15)
        print(f'  获取到 {len(movies)} 部电影')

        for m in movies:
            title = m.get('title', '')
            cover = m.get('cover', '')
            rate  = float(m.get('rate', 0) or 0)
            douban_id = m.get('id', '')

            # 跳过已存在的
            if Movie.query.filter_by(title=title).first():
                print(f'  跳过（已存在）: {title}')
                continue

            # 抓取详情
            detail = {}
            if douban_id:
                print(f'  获取详情: {title}')
                detail = fetch_movie_detail(douban_id)
                time.sleep(1)  # 避免请求太快

            movie = Movie(
                title=title,
                category_id=cat_id,
                cover=cover,
                score=rate,
                score_count=100 if rate > 0 else 0,
                description=detail.get('description', ''),
                director=detail.get('director', ''),
                actors=detail.get('actors', ''),
                year=detail.get('year'),
                country=detail.get('country', ''),
                views=0,
                likes=0,
            )
            db.session.add(movie)
            total_added += 1
            print(f'  ✅ 添加: {title} ({rate}分)')

        db.session.commit()
        print(f'  本分类完成，等待3秒...')
        time.sleep(3)

    print(f'\n🎉 全部完成！共添加 {total_added} 部电影')
    print(f'   数据库现有电影: {Movie.query.count()} 部')