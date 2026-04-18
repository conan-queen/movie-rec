<template>
  <div class="detail" v-loading="loading">
    <template v-if="movie">

      <!-- 顶部信息 -->
      <div class="detail-top">
        <div class="cover-wrap">
          <img :src="movie.cover || defaultCover" :alt="movie.title" class="cover" />
        </div>
        <div class="info">
          <h1>{{ movie.title }}</h1>
          <div class="tags">
            <el-tag type="info">{{ movie.category_name }}</el-tag>
            <el-tag type="warning" v-if="movie.year">{{ movie.year }}年</el-tag>
            <el-tag type="success" v-if="movie.country">{{ movie.country }}</el-tag>
            <el-tag v-if="movie.duration">{{ movie.duration }}分钟</el-tag>
          </div>
          <div class="score-row">
            <span class="score-num">{{ movie.score || '暂无' }}</span>
            <el-rate :model-value="movie.score" disabled show-score
              text-color="#ff9900" style="margin-left:8px" />
            <span class="score-count">{{ movie.score_count }} 人评分</span>
          </div>
          <p class="desc">{{ movie.description }}</p>
          <div class="extra" v-if="movie.director">
            <span><b>导演：</b>{{ movie.director }}</span>
          </div>
          <div class="extra" v-if="movie.actors">
            <span><b>主演：</b>{{ movie.actors }}</span>
          </div>

          <!-- 操作按钮 -->
          <div class="actions">
            <el-button :type="userStatus.liked ? 'primary' : 'default'"
              :icon="userStatus.liked ? 'StarFilled' : 'Star'"
              @click="handleLike">
              {{ userStatus.liked ? '已点赞' : '点赞' }} {{ movie.likes }}
            </el-button>
            <el-button :type="userStatus.favorited ? 'warning' : 'default'"
              :icon="userStatus.favorited ? 'CollectionTag' : 'Collection'"
              @click="handleFavorite">
              {{ userStatus.favorited ? '已收藏' : '收藏' }} {{ movie.favorites }}
            </el-button>
          </div>

          <!-- 我的评分 -->
          <div class="my-score" v-if="store.isLoggedIn">
            <span>我的评分：</span>
            <el-rate v-model="myScore" @change="handleScore"
              allow-half show-score text-color="#ff9900" />
          </div>
        </div>
      </div>

      <!-- 详情介绍 -->
      <div class="section" v-if="movie.detail">
        <div class="section-title">📖 详情介绍</div>
        <div class="detail-content">{{ movie.detail }}</div>
      </div>

      <!-- 评论区 -->
      <div class="section">
        <div class="section-title">💬 评论区（{{ movie.comments_count }}）</div>

        <!-- 发评论 -->
        <div class="comment-form" v-if="store.isLoggedIn">
          <div class="comment-score">
            <span>评分：</span>
            <el-rate v-model="commentForm.rating" allow-half />
          </div>
          <el-input v-model="commentForm.content" type="textarea" :rows="3"
            placeholder="写下你的评论..." maxlength="500" show-word-limit />
          <el-button type="primary" style="margin-top:10px"
            :loading="submitting" @click="submitComment">发表评论</el-button>
        </div>
        <div class="login-tip" v-else>
          <router-link to="/login">登录</router-link> 后发表评论
        </div>

        <!-- 评论列表 -->
        <div class="comment-list">
          <div class="comment-item" v-for="c in comments" :key="c.id">
            <el-avatar :size="36" :src="c.avatar">{{ c.username?.charAt(0) }}</el-avatar>
            <div class="comment-body">
              <div class="comment-header">
                <span class="comment-user">{{ c.username }}</span>
                <el-rate v-if="c.rating" :model-value="c.rating"
                  disabled size="small" style="margin-left:8px" />
                <span class="comment-time">{{ c.created_at }}</span>
              </div>
              <div class="comment-content">{{ c.content }}</div>
            </div>
          </div>
          <el-empty v-if="comments.length === 0" description="暂无评论" />
        </div>

        <!-- 评论分页 -->
        <el-pagination v-if="commentTotal > 10"
          v-model:current-page="commentPage"
          :page-size="10" :total="commentTotal"
          layout="prev, pager, next"
          @current-change="loadComments"
          style="margin-top:16px;justify-content:center;display:flex"
        />
      </div>

    </template>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { moviesApi } from '@/api/index.js'
import { useUserStore } from '@/store/user.js'

const route  = useRoute()
const router = useRouter()
const store  = useUserStore()

const movie       = ref(null)
const loading     = ref(false)
const comments    = ref([])
const commentTotal = ref(0)
const commentPage  = ref(1)
const submitting  = ref(false)
const myScore     = ref(0)
const userStatus  = ref({ liked: false, favorited: false, score: 0 })
const commentForm = ref({ content: '', rating: 0 })
const defaultCover = 'https://via.placeholder.com/200x280?text=暂无封面'

const id = route.params.id

async function loadMovie() {
  loading.value = true
  try {
    const res = await moviesApi.get(id)
    movie.value = res.data
  } finally { loading.value = false }
}

async function loadUserStatus() {
  if (!store.isLoggedIn) return
  try {
    const res = await moviesApi.userStatus(id)
    userStatus.value = res.data
    myScore.value = res.data.score || 0
  } catch {}
}

async function loadComments() {
  const res = await moviesApi.getComments(id, { page: commentPage.value, page_size: 10 })
  comments.value = res.data.list
  commentTotal.value = res.data.total
}

async function handleLike() {
  if (!store.isLoggedIn) return router.push('/login')
  const res = await moviesApi.like(id)
  userStatus.value.liked = res.data.liked
  movie.value.likes = res.data.likes
}

async function handleFavorite() {
  if (!store.isLoggedIn) return router.push('/login')
  const res = await moviesApi.favorite(id)
  userStatus.value.favorited = res.data.favorited
  ElMessage.success(res.data.favorited ? '收藏成功' : '已取消收藏')
}

async function handleScore(val) {
  if (!store.isLoggedIn) return router.push('/login')
  const res = await moviesApi.score(id, val)
  movie.value.score = res.data.score
  ElMessage.success('评分成功')
}

async function submitComment() {
  if (!commentForm.value.content.trim()) return ElMessage.warning('请输入评论内容')
  submitting.value = true
  try {
    await moviesApi.addComment(id, commentForm.value)
    ElMessage.success('评论成功')
    commentForm.value = { content: '', rating: 0 }
    movie.value.comments_count++
    loadComments()
  } finally { submitting.value = false }
}

onMounted(() => {
  loadMovie()
  loadUserStatus()
  loadComments()
})
</script>

<style scoped>
.detail { display: flex; flex-direction: column; gap: 24px; }

.detail-top {
  background: #fff; border-radius: 12px;
  padding: 28px; display: flex; gap: 32px;
}
.cover-wrap { flex-shrink: 0; }
.cover { width: 200px; border-radius: 10px; box-shadow: 0 8px 24px rgba(0,0,0,0.15); }
.info { flex: 1; }
.info h1 { font-size: 26px; color: #222; margin-bottom: 12px; }
.tags { display: flex; gap: 8px; flex-wrap: wrap; margin-bottom: 14px; }
.score-row { display: flex; align-items: center; margin-bottom: 14px; }
.score-num { font-size: 32px; font-weight: bold; color: #ff9900; }
.score-count { font-size: 13px; color: #999; margin-left: 8px; }
.desc { color: #555; line-height: 1.7; margin-bottom: 12px; }
.extra { font-size: 14px; color: #666; margin-bottom: 6px; }
.actions { display: flex; gap: 12px; margin: 16px 0; }
.my-score { display: flex; align-items: center; gap: 8px; font-size: 14px; color: #555; }

.section { background: #fff; border-radius: 12px; padding: 24px; }
.section-title { font-size: 16px; font-weight: bold; color: #222; margin-bottom: 16px; }
.detail-content { color: #555; line-height: 1.8; white-space: pre-wrap; }

.comment-form { margin-bottom: 24px; padding-bottom: 24px; border-bottom: 1px solid #f0f0f0; }
.comment-score { display: flex; align-items: center; gap: 8px; margin-bottom: 10px; font-size: 14px; }
.login-tip { color: #999; font-size: 14px; margin-bottom: 16px; }
.login-tip a { color: #1565c0; }

.comment-list { display: flex; flex-direction: column; gap: 20px; }
.comment-item { display: flex; gap: 12px; }
.comment-body { flex: 1; }
.comment-header { display: flex; align-items: center; gap: 8px; margin-bottom: 6px; }
.comment-user { font-weight: 600; font-size: 14px; }
.comment-time { font-size: 12px; color: #999; margin-left: auto; }
.comment-content { font-size: 14px; color: #444; line-height: 1.6; }
</style>