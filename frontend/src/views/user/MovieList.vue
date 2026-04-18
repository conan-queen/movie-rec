<template>
  <div class="movie-list">
    <div class="page-header">
      <h2>电影大全</h2>
      <span class="sub">按分类、关键词与热度等条件筛选</span>
    </div>

    <!-- 筛选栏 -->
    <div class="filter-bar">
      <el-form inline>
        <el-form-item label="分类">
          <el-select v-model="params.category_id" placeholder="全部分类"
            clearable style="width:130px" @change="search">
            <el-option v-for="c in categories" :key="c.id"
              :label="c.name" :value="c.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="关键词">
          <el-input v-model="params.keyword" placeholder="电影标题"
            style="width:160px" clearable @keyup.enter="search" />
        </el-form-item>
        <el-form-item label="排序">
          <el-select v-model="params.sort" style="width:120px" @change="search">
            <el-option label="创建时间" value="created_at" />
            <el-option label="评分"     value="score" />
            <el-option label="热度"     value="views" />
            <el-option label="点赞"     value="likes" />
          </el-select>
        </el-form-item>
        <el-form-item label="顺序">
          <el-select v-model="params.order" style="width:100px" @change="search">
            <el-option label="降序" value="desc" />
            <el-option label="升序" value="asc" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="search">筛选</el-button>
          <el-button @click="reset">重置</el-button>
        </el-form-item>
      </el-form>
    </div>

    <!-- 电影网格 -->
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
          <div class="movie-stats">
            <span>点赞 {{ m.likes }}</span>
            <span>评论 {{ m.comments_count }}</span>
          </div>
        </div>
      </div>
    </div>

    <!-- 空状态 -->
    <el-empty v-if="!loading && movies.length === 0" description="暂无电影" />

    <!-- 分页 -->
    <div class="pagination" v-if="total > 0">
      <el-pagination
        v-model:current-page="params.page"
        v-model:page-size="params.page_size"
        :total="total"
        :page-sizes="[20, 40, 60]"
        layout="total, sizes, prev, pager, next"
        @change="loadMovies"
      />
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, watch } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { moviesApi } from '@/api/index.js'

const router = useRouter()
const route  = useRoute()

const movies     = ref([])
const categories = ref([])
const total      = ref(0)
const loading    = ref(false)
const defaultCover = 'https://via.placeholder.com/200x280?text=暂无封面'

const params = ref({
  page: 1, page_size: 20,
  category_id: '', keyword: '',
  sort: 'created_at', order: 'desc',
})

async function loadMovies() {
  loading.value = true
  try {
    const p = { ...params.value }
    if (!p.category_id) delete p.category_id
    if (!p.keyword)     delete p.keyword
    const res = await moviesApi.list(p)
    movies.value = res.data.list
    total.value  = res.data.total
  } finally { loading.value = false }
}

async function loadCategories() {
  const res = await moviesApi.categories()
  categories.value = res.data
}

function search() {
  params.value.page = 1
  loadMovies()
}

function reset() {
  params.value = { page: 1, page_size: 20, category_id: '', keyword: '', sort: 'created_at', order: 'desc' }
  loadMovies()
}

// 支持从首页搜索跳转带关键词
watch(() => route.query.keyword, val => {
  if (val) { params.value.keyword = val; search() }
}, { immediate: true })

onMounted(() => {
  loadCategories()
  if (!route.query.keyword) loadMovies()
})
</script>

<style scoped>
.movie-list { display: flex; flex-direction: column; gap: 20px; }

.page-header h2 { font-size: 22px; color: #222; margin-bottom: 4px; }
.sub { font-size: 13px; color: #999; }

.filter-bar {
  background: #fff; border-radius: 12px;
  padding: 20px 24px 4px;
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
.movie-meta { margin-bottom: 4px; }
.movie-stats { display: flex; gap: 8px; font-size: 11px; color: #999; margin-top: 4px; }

.pagination {
  display: flex; justify-content: center;
  background: #fff; border-radius: 12px; padding: 16px;
}
</style>