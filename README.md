# 🎬 电影推荐系统

基于协同过滤算法的电影推荐系统，支持个性化推荐、电影评分、论坛交流等功能。

![Python](https://img.shields.io/badge/Python-3.10-blue)
![Flask](https://img.shields.io/badge/Flask-3.0-green)
![Vue](https://img.shields.io/badge/Vue-3.0-brightgreen)
![MySQL](https://img.shields.io/badge/MySQL-8.0-orange)
## 🌐 在线演示

- 用户端：http://47.122.114.160
- 管理后台：http://47.122.114.160/admin
## ✨ 功能介绍

### 用户端
- **登录注册**：支持注册、登录、退出，未登录自动跳转
- **电影浏览**：首页推荐、电影大全分页、分类筛选、关键词搜索
- **协同过滤推荐**：基于用户评分、收藏、浏览行为进行个性化推荐
- **电影互动**：点赞、收藏、评分、评论
- **电影论坛**：发帖、回帖、点赞
- **个人中心**：编辑资料、上传头像、修改密码、管理收藏

### 管理端
- **数据仪表板**：用户数、电影数、评论数、帖子数等核心指标
- **用户管理**：增删改查、角色和状态维护
- **电影管理**：增删改查、封面上传、上下架
- **分类管理**：增删改查、排序
- **评论审核**：屏蔽 / 恢复 / 删除
- **论坛审核**：屏蔽 / 恢复 / 删除
- **轮播图管理**：首页轮播图增删改查

## 🛠 技术栈

| 层级 | 技术 |
|------|------|
| 前端 | Vue 3 + Vite + Element Plus |
| 后端 | Python + Flask |
| 数据库 | MySQL 8.0 |
| 推荐算法 | 基于用户的协同过滤（User-Based CF） |
| 部署 | Nginx + Gunicorn + 阿里云 |
## 📁 项目结构
movie-rec/
├── backend/                 # 后端代码
│   ├── app.py               # 应用入口
│   ├── config.py            # 配置文件
│   ├── models.py            # 数据库模型
│   ├── extensions.py        # Flask 扩展
│   ├── routes/              # 路由模块
│   │   ├── auth.py          # 登录注册
│   │   ├── movies.py        # 电影接口
│   │   ├── recommend.py     # 推荐接口
│   │   ├── forum.py         # 论坛接口
│   │   ├── user.py          # 用户接口
│   │   └── admin.py         # 管理接口
│   └── utils/
│       └── collaborative_filter.py  # 协同过滤算法
└── frontend/                # 前端代码
├── src/
│   ├── views/
│   │   ├── user/        # 用户端页面
│   │   └── admin/       # 管理端页面
│   ├── api/             # 接口封装
│   ├── router/          # 路由配置
│   └── store/           # 状态管理
└── vite.config.js

## 🚀 本地运行

### 1. 克隆项目

```bash
git clone https://github.com/conan-queen/movie-rec.git
cd movie-rec
```

### 2. 启动后端

```bash
cd backend
python -m venv venv

# Windows
venv\Scripts\activate
# Mac/Linux
source venv/bin/activate

pip install -r requirements.txt
python app.py
```

### 3. 启动前端

```bash
cd frontend
npm install
npm run dev
```

访问 👉 http://localhost:3000

### 4. 初始化测试数据

```bash
cd backend
python test_api.py
```

## 🤖 推荐算法说明

采用**基于用户的协同过滤算法（User-Based CF）**：

1. 收集用户行为（浏览 / 点赞 / 收藏 / 评分）
2. 计算用户间的余弦相似度
3. 找到最相似的 K 个邻居用户
4. 推荐邻居喜欢但当前用户未接触过的电影

| 行为 | 权重 |
|------|------|
| 评分 | 1.0 |
| 收藏 | 0.8 |
| 点赞 | 0.5 |
| 浏览 | 0.1 |

> 新用户冷启动时默认推荐热门电影，随着行为数据积累推荐越来越准。

## ⚙️ 环境变量配置

部署时建议通过环境变量配置敏感信息：

```bash
export SECRET_KEY=your_secret_key
export JWT_SECRET_KEY=your_jwt_secret
export DATABASE_URL=mysql+pymysql://user:password@host:3306/movie_rec
```

## 📄 License

MIT License
