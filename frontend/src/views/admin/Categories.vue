<template>
  <div class="dashboard">

    <!-- 统计卡片 -->
    <div class="stat-cards">
      <div class="stat-card" v-for="s in stats" :key="s.label">
        <div class="stat-icon" :style="{ background: s.color }">
          <el-icon size="24" color="#fff"><component :is="s.icon" /></el-icon>
        </div>
        <div class="stat-info">
          <div class="stat-num">{{ s.value }}</div>
          <div class="stat-label">{{ s.label }}</div>
        </div>
      </div>
    </div>

    <div class="dashboard-row">

      <!-- 热门电影 -->
      <div class="card">
        <div class="card-header">
          <span class="card-title">🔥 热门电影</span>
          <el-button size="small" text @click="loadData">刷新数据</el-button>
        </div>
        <div class="hot-list">
          <div class="hot-item" v-for="(m, i) in hotMovies" :key="m.id">
            <div class="hot-rank" :class="'rank-' + (i+1)">{{ i + 1 }}</div>
            <div class="hot-info">
              <div class="hot-title">{{ m.title }}</div>
            </div>
            <div class="hot-stats">
              <span>👀 {{ m.views }}</span>
              <span>⭐ {{ m.likes }}</span>
            </div>
          </div>
        </div>
      </div>

      <!-- 热门分类 -->
      <div class="card">
        <div class="card-header">
          <span class="card-title">🗂 热门分类</span>
        </div>
        <div class="cat-list">
          <div class="cat-item" v-for="c in categories" :key="c.name">
            <div class="cat-name">
              <el-icon><Film /></el-icon>
              {{ c.name }}
            </div>
            <div class="cat-count">{{ c.count }} 部</div>
          </div>
        </div>
      </div>

    </div>

    <!-- 系统状态 -->
    <div class="card system-card">
      <div class="card-title">⚙️ 系统状态</div>
      <div class="system-row">
        <div class="system-item">
          <div class="system-label">服务器时间</div>
          <div class="system-value">{{ currentTime }}</div>
        </div>
        <div class="system-item">
          <div class="system-label">系统版本</div>
          <div class="system-value">v1.0.0</div>
        </div>
        <div class="system-item">
          <div class="system-label">运行状态</div>
          <div class="system-value">
            <el-tag type="success">正常运行</el-tag>
          </div>
        </div>
      </div>
    </div>

  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import { adminApi } from '@/api/index.js'

const hotMovies  = ref([])
const categories = ref([])
const currentTime = ref('')
const stats = ref([
  { label: '总用户数', value: 0, icon: 'User',         color: '#1565c0' },
  { label: '总电影数', value: 0, icon: 'Film',         color: '#7b1fa2' },
  { label: '总评论数', value: 0, icon: 'ChatDotRound', color: '#e65100' },
  { label: '总帖子数', value: 0, icon: 'Memo',         color: '#2e7d32' },
])

async function loadData() {
  const res = await adminApi.dashboard()
  const d   = res.data
  stats.value[0].value = d.user_count
  stats.value[1].value = d.movie_count
  stats.value[2].value = d.comment_count
  stats.value[3].value = d.post_count
  hotMovies.value  = d.hot_movies
  categories.value = d.categories
}

let timer
onMounted(() => {
  loadData()
  const update = () => { currentTime.value = new Date().toLocaleString('zh-CN') }
  update(); timer = setInterval(update, 1000)
})
onUnmounted(() => clearInterval(timer))
</script>

<style scoped>
.dashboard { display: flex; flex-direction: column; gap: 20px; }

.stat-cards { display: grid; grid-template-columns: repeat(4, 1fr); gap: 16px; }
.stat-card {
  background: #fff; border-radius: 12px; padding: 20px;
  display: flex; align-items: center; gap: 16px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.06);
}
.stat-icon { width: 52px; height: 52px; border-radius: 12px; display: flex; align-items: center; justify-content: center; }
.stat-num { font-size: 28px; font-weight: bold; color: #222; }
.stat-label { font-size: 13px; color: #999; margin-top: 2px; }

.dashboard-row { display: grid; grid-template-columns: 1fr 1fr; gap: 20px; }
.card {
  background: #fff; border-radius: 12px; padding: 20px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.06);
}
.card-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 16px; }
.card-title { font-size: 15px; font-weight: bold; color: #222; margin-bottom: 16px; display: block; }

.hot-list { display: flex; flex-direction: column; gap: 14px; }
.hot-item { display: flex; align-items: center; gap: 12px; }
.hot-rank {
  width: 24px; height: 24px; border-radius: 6px;
  background: #e0e0e0; color: #666;
  font-size: 12px; font-weight: bold;
  display: flex; align-items: center; justify-content: center;
}
.rank-1 { background: #ffd700; color: #fff; }
.rank-2 { background: #c0c0c0; color: #fff; }
.rank-3 { background: #cd7f32; color: #fff; }
.hot-info { flex: 1; }
.hot-title { font-size: 14px; color: #333; }
.hot-stats { display: flex; gap: 12px; font-size: 12px; color: #999; }

.cat-list { display: flex; flex-direction: column; gap: 12px; }
.cat-item { display: flex; align-items: center; justify-content: space-between; padding: 8px 12px; background: #f9f9f9; border-radius: 8px; }
.cat-name { display: flex; align-items: center; gap: 8px; font-size: 14px; color: #444; }
.cat-count { font-size: 13px; color: #1565c0; font-weight: bold; }

.system-card .card-title { margin-bottom: 16px; }
.system-row { display: grid; grid-template-columns: repeat(3, 1fr); gap: 16px; }
.system-item { text-align: center; padding: 16px; background: #f9f9f9; border-radius: 10px; }
.system-label { font-size: 13px; color: #999; margin-bottom: 8px; }
.system-value { font-size: 15px; font-weight: bold; color: #333; }
</style>