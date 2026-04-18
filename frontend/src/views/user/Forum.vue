<template>
  <div class="forum-page">
    <div class="page-header">
      <div>
        <h2>电影论坛</h2>
        <span class="sub">围绕电影展开讨论与分享</span>
      </div>
      <el-button type="primary" icon="EditPen" @click="showCreate = true">
        发表帖子
      </el-button>
    </div>

    <!-- 排序 -->
    <div class="toolbar">
      <el-radio-group v-model="sort" @change="loadPosts">
        <el-radio-button value="latest">最新</el-radio-button>
        <el-radio-button value="hot">热门</el-radio-button>
        <el-radio-button value="reply">回复数</el-radio-button>
      </el-radio-group>
    </div>

    <!-- 帖子列表 -->
    <div class="post-list" v-loading="loading">
      <div class="post-item" v-for="p in posts" :key="p.id"
        @click="router.push(`/forum/${p.id}`)">
        <div class="post-main">
          <div class="post-title">{{ p.title }}</div>
          <div class="post-meta">
            <el-avatar :size="20" :src="p.avatar">{{ p.username?.charAt(0) }}</el-avatar>
            <span class="post-user">{{ p.username }}</span>
            <span class="post-time">{{ p.created_at }}</span>
          </div>
        </div>
        <div class="post-stats">
          <span>💬 {{ p.reply_count }}</span>
          <span>👀 {{ p.views }}</span>
          <span>❤️ {{ p.likes }}</span>
        </div>
      </div>
      <el-empty v-if="!loading && posts.length === 0" description="暂无帖子" />
    </div>

    <!-- 分页 -->
    <div class="pagination" v-if="total > 0">
      <el-pagination v-model:current-page="page" :page-size="10"
        :total="total" layout="prev, pager, next" @current-change="loadPosts" />
    </div>

    <!-- 发帖弹窗 -->
    <el-dialog v-model="showCreate" title="发表帖子" width="600px">
      <el-form :model="form" ref="formRef">
        <el-form-item label="标题" prop="title"
          :rules="[{ required: true, message: '请输入标题' }]">
          <el-input v-model="form.title" placeholder="帖子标题" maxlength="100" show-word-limit />
        </el-form-item>
        <el-form-item label="内容" prop="content"
          :rules="[{ required: true, message: '请输入内容' }]">
          <el-input v-model="form.content" type="textarea" :rows="6"
            placeholder="帖子内容..." maxlength="2000" show-word-limit />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showCreate = false">取消</el-button>
        <el-button type="primary" :loading="submitting" @click="submitPost">发布</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { forumApi } from '@/api/index.js'
import { useUserStore } from '@/store/user.js'

const router = useRouter()
const store  = useUserStore()

const posts      = ref([])
const total      = ref(0)
const page       = ref(1)
const sort       = ref('latest')
const loading    = ref(false)
const showCreate = ref(false)
const submitting = ref(false)
const formRef    = ref()
const form       = ref({ title: '', content: '' })

async function loadPosts() {
  loading.value = true
  try {
    const res = await forumApi.listPosts({ page: page.value, page_size: 10, sort: sort.value })
    posts.value = res.data.list
    total.value = res.data.total
  } finally { loading.value = false }
}

async function submitPost() {
  if (!store.isLoggedIn) return router.push('/login')
  await formRef.value.validate()
  submitting.value = true
  try {
    await forumApi.createPost(form.value)
    ElMessage.success('发布成功')
    showCreate.value = false
    form.value = { title: '', content: '' }
    loadPosts()
  } finally { submitting.value = false }
}

onMounted(loadPosts)
</script>

<style scoped>
.forum-page { display: flex; flex-direction: column; gap: 16px; }
.page-header {
  display: flex; justify-content: space-between; align-items: flex-start;
}
.page-header h2 { font-size: 22px; color: #222; margin-bottom: 4px; }
.sub { font-size: 13px; color: #999; }

.toolbar { background: #fff; border-radius: 10px; padding: 14px 20px; }

.post-list { display: flex; flex-direction: column; gap: 2px; }
.post-item {
  background: #fff; padding: 18px 24px;
  display: flex; justify-content: space-between; align-items: center;
  cursor: pointer; border-bottom: 1px solid #f5f5f5;
  transition: background .15s;
}
.post-item:first-child { border-radius: 10px 10px 0 0; }
.post-item:last-child  { border-radius: 0 0 10px 10px; border-bottom: none; }
.post-item:hover { background: #f9fbff; }
.post-title { font-size: 15px; font-weight: 600; color: #222; margin-bottom: 8px; }
.post-meta { display: flex; align-items: center; gap: 8px; font-size: 12px; color: #999; }
.post-user { color: #1565c0; }
.post-stats { display: flex; gap: 16px; font-size: 13px; color: #999; white-space: nowrap; }

.pagination { display: flex; justify-content: center;
  background: #fff; border-radius: 10px; padding: 14px; }
</style>