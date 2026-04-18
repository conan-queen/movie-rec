<template>
  <div class="recommend-page">
    <div class="page-header">
      <h2>🎯 兴趣推荐</h2>
      <span class="sub">基于你的评分、收藏、浏览行为智能推荐</span>
    </div>

    <div class="tip-card">
      <el-icon size="20" color="#1565c0"><InfoFilled /></el-icon>
      <span>系统通过<b>协同过滤算法</b>分析与你口味相似的用户，为你推荐可能感兴趣的电影。
        多评分、多收藏，推荐会越来越准！</span>
    </div>

    <div class="movie-grid" v-loading="loading">
      <div class="movie-card" v-for="m in movies" :key="m.id"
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

    <el-empty v-if="!loading && movies.length === 0"
      description="暂无推荐，先去看几部电影评个分吧～" />
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { recommendApi } from '@/api/index.js'

const router = useRouter()
const movies  = ref([])
const loading = ref(false)
const defaultCover = 'https://via.placeholder.com/200x280?text=暂无封面'

onMounted(async () => {
  loading.value = true
  try {
    const res = await recommendApi.list()
    movies.value = res.data
  } finally { loading.value = false }
})
</script>

<style scoped>
.recommend-page { display: flex; flex-direction: column; gap: 20px; }
.page-header h2 { font-size: 22px; color: #222; margin-bottom: 4px; }
.sub { font-size: 13px; color: #999; }

.tip-card {
  background: #e8f0fe; border-radius: 10px;
  padding: 14px 20px; display: flex;
  align-items: flex-start; gap: 10px;
  font-size: 14px; color: #444; line-height: 1.6;
}

.movie-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(160px, 1fr));
  gap: 16px;
}
.movie-card {
  background: #fff; border-radius: 10px;
  overflow: hidden; cursor: pointer;
  transition: transform .2s, box-shadow .2s;
}
.movie-card:hover { transform: translateY(-4px); box-shadow: 0 8px 24px rgba(0,0,0,0.12); }
.movie-cover { position: relative; aspect-ratio: 2/3; overflow: hidden; }
.movie-cover img { width: 100%; height: 100%; object-fit: cover; }
.movie-score {
  position: absolute; top: 6px; left: 6px;
  background: rgba(0,0,0,.6); color: #ffd700;
  font-size: 11px; padding: 2px 6px; border-radius: 4px;
}
.movie-info { padding: 10px; }
.movie-title {
  font-size: 13px; font-weight: 600; color: #222;
  overflow: hidden; text-overflow: ellipsis; white-space: nowrap;
  margin-bottom: 6px;
}
</style>