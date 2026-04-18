<template>
  <div class="admin-page">
    <div class="page-header">
      <div>
        <h2>论坛管理</h2>
        <span class="sub">共 {{ total }} 个帖子</span>
      </div>
    </div>
    <div class="toolbar">
      <el-input v-model="keyword" placeholder="搜索帖子标题"
        style="width:260px" clearable @keyup.enter="search" />
      <el-button type="primary" @click="search">搜索</el-button>
      <el-button @click="reset">重置</el-button>
    </div>
    <div class="card">
      <el-table :data="posts" v-loading="loading" stripe>
        <el-table-column label="ID"   prop="id"          width="60" />
        <el-table-column label="标题" prop="title"       min-width="200" show-overflow-tooltip />
        <el-table-column label="作者" prop="username"    width="100" />
        <el-table-column label="回复" prop="reply_count" width="80" />
        <el-table-column label="浏览" prop="views"       width="80" />
        <el-table-column label="点赞" prop="likes"       width="80" />
        <el-table-column label="状态" width="90">
          <template #default="{ row }">
            <el-tag :type="row.status === 1 ? 'success' : 'danger'" size="small">
              {{ row.status === 1 ? '正常' : '已屏蔽' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="发布时间" prop="created_at" width="160" />
        <el-table-column label="操作" width="140" fixed="right">
          <template #default="{ row }">
            <el-button size="small" text
              :type="row.status === 1 ? 'warning' : 'success'"
              @click="toggleStatus(row)">
              {{ row.status === 1 ? '屏蔽' : '恢复' }}
            </el-button>
            <el-button size="small" text type="danger" @click="handleDelete(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
      <div class="pagination">
        <el-pagination
          v-model:current-page="page"
          v-model:page-size="pageSize"
          :total="total"
          :page-sizes="[20, 50]"
          layout="total, sizes, prev, pager, next"
          @change="loadPosts"
        />
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { adminApi } from '@/api/index.js'

const posts    = ref([])
const total    = ref(0)
const page     = ref(1)
const pageSize = ref(20)
const keyword  = ref('')
const loading  = ref(false)

async function loadPosts() {
  loading.value = true
  try {
    const res = await adminApi.listPosts({
      page: page.value,
      page_size: pageSize.value,
      keyword: keyword.value
    })
    posts.value = res.data.list
    total.value = res.data.total
  } finally {
    loading.value = false
  }
}

function search() {
  page.value = 1
  loadPosts()
}

function reset() {
  keyword.value = ''
  page.value = 1
  loadPosts()
}

async function toggleStatus(row) {
  await adminApi.updatePost(row.id, { status: row.status === 1 ? 0 : 1 })
  ElMessage.success('更新成功')
  loadPosts()
}

async function handleDelete(row) {
  await ElMessageBox.confirm(
    '确定删除帖子「' + row.title + '」？',
    '警告',
    { type: 'warning' }
  )
  await adminApi.deletePost(row.id)
  ElMessage.success('删除成功')
  loadPosts()
}

onMounted(loadPosts)
</script>

<style scoped>
.admin-page { display: flex; flex-direction: column; gap: 16px; }
.page-header { display: flex; justify-content: space-between; align-items: flex-start; }
.page-header h2 { font-size: 20px; color: #222; margin-bottom: 4px; }
.sub { font-size: 13px; color: #999; }
.toolbar { background: #fff; border-radius: 10px; padding: 16px 20px; display: flex; gap: 10px; }
.card { background: #fff; border-radius: 10px; padding: 20px; }
.pagination { display: flex; justify-content: flex-end; margin-top: 16px; }
</style>