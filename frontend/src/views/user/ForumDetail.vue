<template>
  <div class="forum-detail" v-loading="loading">
    <template v-if="post">

      <!-- 帖子内容 -->
      <div class="post-card">
        <div class="post-header">
          <el-avatar :size="40" :src="post.avatar">{{ post.username?.charAt(0) }}</el-avatar>
          <div class="post-author">
            <div class="author-name">{{ post.username }}</div>
            <div class="post-time">{{ post.created_at }}</div>
          </div>
          <div class="post-actions">
            <el-button size="small" @click="handleLike">
              ❤️ 点赞 {{ post.likes }}
            </el-button>
          </div>
        </div>
        <h1 class="post-title">{{ post.title }}</h1>
        <div class="post-content">{{ post.content }}</div>
        <div class="post-stats">
          <span>👀 {{ post.views }} 浏览</span>
          <span>💬 {{ post.reply_count }} 回复</span>
        </div>
      </div>

      <!-- 回复列表 -->
      <div class="reply-section">
        <div class="section-title">💬 全部回复（{{ post.reply_count }}）</div>

        <div class="reply-list">
          <div class="reply-item" v-for="(r, i) in replies" :key="r.id">
            <div class="reply-index">{{ i + 1 }}</div>
            <el-avatar :size="36" :src="r.avatar">{{ r.username?.charAt(0) }}</el-avatar>
            <div class="reply-body">
              <div class="reply-header">
                <span class="reply-user">{{ r.username }}</span>
                <span class="reply-time">{{ r.created_at }}</span>
              </div>
              <div class="reply-content">{{ r.content }}</div>
            </div>
          </div>
          <el-empty v-if="replies.length === 0" description="暂无回复，来说第一句吧～" />
        </div>

        <!-- 分页 -->
        <el-pagination v-if="replyTotal > 20"
          v-model:current-page="replyPage" :page-size="20"
          :total="replyTotal" layout="prev, pager, next"
          @current-change="loadReplies"
          style="margin-top:16px;display:flex;justify-content:center"
        />
      </div>

      <!-- 发回复 -->
      <div class="reply-form">
        <div class="section-title">✏️ 发表回复</div>
        <template v-if="store.isLoggedIn">
          <el-input v-model="replyContent" type="textarea" :rows="4"
            placeholder="写下你的回复..." maxlength="1000" show-word-limit />
          <el-button type="primary" style="margin-top:10px"
            :loading="submitting" @click="submitReply">发表回复</el-button>
        </template>
        <div class="login-tip" v-else>
          <router-link to="/login">登录</router-link> 后发表回复
        </div>
      </div>

    </template>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { forumApi } from '@/api/index.js'
import { useUserStore } from '@/store/user.js'

const route  = useRoute()
const router = useRouter()
const store  = useUserStore()
const id     = route.params.id

const post         = ref(null)
const replies      = ref([])
const replyTotal   = ref(0)
const replyPage    = ref(1)
const loading      = ref(false)
const submitting   = ref(false)
const replyContent = ref('')

async function loadPost() {
  loading.value = true
  try {
    const res = await forumApi.getPost(id)
    post.value = res.data
  } finally { loading.value = false }
}

async function loadReplies() {
  const res = await forumApi.getReplies(id, { page: replyPage.value, page_size: 20 })
  replies.value    = res.data.list
  replyTotal.value = res.data.total
}

async function handleLike() {
  if (!store.isLoggedIn) return router.push('/login')
  const res = await forumApi.likePost(id)
  post.value.likes = res.data.likes
}

async function submitReply() {
  if (!replyContent.value.trim()) return ElMessage.warning('请输入回复内容')
  submitting.value = true
  try {
    await forumApi.addReply(id, { content: replyContent.value })
    ElMessage.success('回复成功')
    replyContent.value = ''
    post.value.reply_count++
    loadReplies()
  } finally { submitting.value = false }
}

onMounted(() => { loadPost(); loadReplies() })
</script>

<style scoped>
.forum-detail { display: flex; flex-direction: column; gap: 20px; }

.post-card { background: #fff; border-radius: 12px; padding: 28px; }
.post-header { display: flex; align-items: center; gap: 12px; margin-bottom: 20px; }
.post-author { flex: 1; }
.author-name { font-weight: 600; font-size: 15px; color: #222; }
.post-time { font-size: 12px; color: #999; margin-top: 2px; }
.post-title { font-size: 22px; font-weight: bold; color: #222; margin-bottom: 16px; }
.post-content { font-size: 15px; color: #444; line-height: 1.8; white-space: pre-wrap; }
.post-stats { display: flex; gap: 20px; font-size: 13px; color: #999; margin-top: 20px; padding-top: 16px; border-top: 1px solid #f0f0f0; }

.reply-section { background: #fff; border-radius: 12px; padding: 24px; }
.section-title { font-size: 16px; font-weight: bold; color: #222; margin-bottom: 20px; }

.reply-list { display: flex; flex-direction: column; gap: 20px; }
.reply-item { display: flex; align-items: flex-start; gap: 12px; }
.reply-index {
  width: 24px; height: 24px; border-radius: 50%;
  background: #e8f0fe; color: #1565c0;
  font-size: 12px; font-weight: bold;
  display: flex; align-items: center; justify-content: center;
  flex-shrink: 0; margin-top: 6px;
}
.reply-body { flex: 1; }
.reply-header { display: flex; align-items: center; gap: 10px; margin-bottom: 6px; }
.reply-user { font-weight: 600; font-size: 14px; color: #222; }
.reply-time { font-size: 12px; color: #999; }
.reply-content { font-size: 14px; color: #444; line-height: 1.7; }

.reply-form { background: #fff; border-radius: 12px; padding: 24px; }
.login-tip { color: #999; font-size: 14px; }
.login-tip a { color: #1565c0; }
</style>
