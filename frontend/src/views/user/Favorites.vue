<template>
  <div class="favorites-page">
    <div class="page-header">
      <h2>⭐ 我的收藏</h2>
      <span class="sub">共收藏 {{ total }} 部电影</span>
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
      description="还没有收藏任何电影，快去收藏吧～" />

    <div class="pagination" v-if="total > 20">
      <el-pagination v-model:current-page="page" :page-size="20"
        :total="total" layout="prev, pager, next"
        @current-change="loadFavorites" />
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { userApi } from '@/api/index.js'

const router = useRouter()
const movies  = ref([])
const total   = ref(0)
const page    = ref(1)
const loading = ref(false)
const defaultCover = 'https://via.placeholder.com/200x280?text=暂无封面'

async function loadFavorites() {
  loading.value = true
  try {
    const res = await userApi.getFavorites({ page: page.value, page_size: 20 })
    movies.value = res.data.list
    total.value  = res.data.total
  } finally { loading.value = false }
}

onMounted(loadFavorites)
</script>

<style scoped>
.favorites-page { display: flex; flex-direction: column; gap: 20px; }
.page-header h2 { font-size: 22px; color: #222; margin-bottom: 4px; }
.sub { font-size: 13px; color: #999; }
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
.pagination { display: flex; justify-content: center;
  background: #fff; border-radius: 10px; padding: 14px; }
</style>