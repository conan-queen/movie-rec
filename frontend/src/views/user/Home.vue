<template>
  <div class="home">

    <!-- 轮播横幅 -->
    <div class="banner">
      <el-carousel height="320px" autoplay>
        <el-carousel-item v-for="i in 3" :key="i">
          <div class="banner-slide" :style="{ background: bannerColors[i-1] }">
            <div class="banner-text">
              <div class="banner-title">🎬 电影推荐系统</div>
              <div class="banner-sub">发现好电影，分享好时光</div>
              <el-button type="primary" size="large" @click="router.push('/movies')">
                浏览全部电影
              </el-button>
            </div>
          </div>
        </el-carousel-item>
      </el-carousel>
    </div>

    <!-- 热门推荐 -->
    <section class="section">
      <div class="section-header">
        <span class="section-title">🔥 热门推荐</span>
        <span class="section-sub">近期热度与口碑均衡的影片</span>
        <router-link to="/movies" class="more">更多 →</router-link>
      </div>
      <div class="movie-grid" v-loading="hotLoading">
        <div class="movie-card" v-for="m in hotMovies" :key="m.id"
          @click="router.push(`/movies/${m.id}`)">
          <div class="movie-cover">
            <img :src="m.cover || defaultCover" :alt="m.title" />
            <div class="movie-score">评分 {{ m.score || '暂无' }}</div>
          </div>
          <div class="movie-info">
            <div class="movie-title">{{ m.title }}</div>
            <div class="movie-meta">
              <el-tag size="small" type="info">{{ m.category_name }}</el-tag>
              <span class="movie-views">点赞 {{ m.likes }}</span>
              <span class="movie-views">评论 {{ m.comments_count }}</span>
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- 兴趣推荐（登录后） -->
    <section class="section" v-if="store.isLoggedIn">
      <div class="section-header">
        <span class="section-title">🎯 为你推荐</span>
        <span class="section-sub">基于你的喜好智能推荐</span>
        <router-link to="/recommend" class="more">更多 →</router-link>
      </div>
      <div class="movie-grid" v-loading="recLoading">
        <div class="movie-card" v-for="m in recMovies" :key="m.id"
          @click="router.push(`/movies/${m.id}`)">
          <div class="movie-cover">
            <img :src="m.cover || defaultCover" :alt="m.title" />
            <div class="movie-score">评分 {{ m.score || '暂无' }}</div>
          </div>
          <div class="movie-info">
            <div class="movie-title">{{ m.title }}</div>
            <div class="movie-meta">
              <el-tag size="small" type="info">{{ m.category_name }}</el-tag>
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- 未登录时的引导 -->
    <section class="section" v-else>
      <div class="login-tip">
        <div class="login-tip-icon">🎯</div>
        <div class="login-tip-text">登录后即可获得个性化电影推荐</div>
        <div style="display:flex;gap:12px;justify-content:center;margin-top:16px">
          <el-button type="primary" @click="router.push('/login')">立即登录</el-button>
          <el-button @click="router.push('/register')">免费注册</el-button>
        </div>
      </div>
    </section>

  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { moviesApi, recommendApi } from '@/api/index.js'
import { useUserStore } from '@/store/user.js'

const router = useRouter()
const store  = useUserStore()

const hotMovies  = ref([])
const recMovies  = ref([])
const hotLoading = ref(false)
const recLoading = ref(false)

const defaultCover = 'https://via.placeholder.com/200x280?text=暂无封面'
const bannerColors = [
  'linear-gradient(135deg,#1a237e,#1565c0)',
  'linear-gradient(135deg,#4a148c,#7b1fa2)',
  'linear-gradient(135deg,#b71c1c,#e53935)',
]

async function loadHot() {
  hotLoading.value = true
  try {
    const res = await moviesApi.hot()
    hotMovies.value = res.data.slice(0, 10)
  } finally { hotLoading.value = false }
}

async function loadRec() {
  if (!store.isLoggedIn) return
  recLoading.value = true
  try {
    const res = await recommendApi.list()
    recMovies.value = res.data.slice(0, 10)
  } finally { recLoading.value = false }
}

onMounted(() => {
  loadHot()
  loadRec()
})
</script>

<style scoped>
.home { display: flex; flex-direction: column; gap: 32px; }

/* 轮播 */
.banner { border-radius: 12px; overflow: hidden; }
.banner-slide {
  height: 320px; display: flex;
  align-items: center; justify-content: center;
}
.banner-text { text-align: center; color: #fff; }
.banner-title { font-size: 36px; font-weight: bold; margin-bottom: 12px; }
.banner-sub { font-size: 16px; opacity: .8; margin-bottom: 24px; }

/* 区块 */
.section { background: #fff; border-radius: 12px; padding: 24px; }
.section-header {
  display: flex; align-items: center; gap: 12px; margin-bottom: 20px;
}
.section-title { font-size: 18px; font-weight: bold; color: #222; }
.section-sub { font-size: 13px; color: #999; flex: 1; }
.more { font-size: 13px; color: #1565c0; }
.more:hover { text-decoration: underline; }

/* 电影网格 */
.movie-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(150px, 1fr));
  gap: 16px;
}
.movie-card {
  cursor: pointer; border-radius: 8px; overflow: hidden;
  transition: transform .2s, box-shadow .2s;
  background: #f9f9f9;
}
.movie-card:hover { transform: translateY(-4px); box-shadow: 0 8px 24px rgba(0,0,0,0.12); }
.movie-cover { position: relative; aspect-ratio: 2/3; overflow: hidden; }
.movie-cover img { width: 100%; height: 100%; object-fit: cover; }
.movie-score {
  position: absolute; top: 6px; left: 6px;
  background: rgba(0,0,0,.6); color: #ffd700;
  font-size: 11px; padding: 2px 6px; border-radius: 4px;
}
.movie-info { padding: 8px; }
.movie-title {
  font-size: 13px; font-weight: 600; color: #222;
  overflow: hidden; text-overflow: ellipsis; white-space: nowrap;
  margin-bottom: 6px;
}
.movie-meta { display: flex; align-items: center; gap: 6px; flex-wrap: wrap; }
.movie-views { font-size: 11px; color: #999; }

/* 登录引导 */
.login-tip {
  text-align: center; padding: 40px 0;
  color: #666;
}
.login-tip-icon { font-size: 48px; margin-bottom: 12px; }
.login-tip-text { font-size: 16px; }
</style>