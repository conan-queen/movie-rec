<template>
  <div class="admin-page">
    <div class="page-header">
      <div>
        <h2>电影管理</h2>
        <span class="sub">共 {{ total }} 部电影</span>
      </div>
      <el-button type="primary" icon="Plus" @click="openDialog()">新增电影</el-button>
    </div>

    <!-- 搜索栏 -->
    <div class="toolbar">
      <el-input v-model="keyword" placeholder="搜索电影名称/分类"
        style="width:240px" clearable @keyup.enter="search" />
      <el-select v-model="filterCat" placeholder="全部分类"
        clearable style="width:140px" @change="search">
        <el-option v-for="c in categories" :key="c.id" :label="c.name" :value="c.id" />
      </el-select>
      <el-button type="primary" @click="search">搜索</el-button>
      <el-button @click="reset">重置</el-button>
    </div>

    <!-- 表格 -->
    <div class="card">
      <el-table :data="movies" v-loading="loading" stripe>
        <el-table-column label="序号" type="index" width="60" />
        <el-table-column label="封面" width="70">
          <template #default="{ row }">
            <el-image :src="row.cover" style="width:40px;height:56px;border-radius:4px"
              fit="cover" :preview-src-list="row.cover ? [row.cover] : []">
              <template #error>
                <div style="width:40px;height:56px;background:#f0f0f0;display:flex;align-items:center;justify-content:center;font-size:10px;color:#999">无图</div>
              </template>
            </el-image>
          </template>
        </el-table-column>
        <el-table-column label="电影信息" min-width="180">
          <template #default="{ row }">
            <div style="font-weight:600;color:#222">{{ row.title }}</div>
            <el-tag size="small" type="info" style="margin-top:4px">{{ row.category_name }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="数据统计" width="120">
          <template #default="{ row }">
            <div style="font-size:12px;color:#666">
              <div>👀 {{ row.views }}</div>
              <div>⭐ {{ row.likes }}</div>
              <div>⭐ 评分 {{ row.score }}</div>
            </div>
          </template>
        </el-table-column>
        <el-table-column label="状态" width="90">
          <template #default="{ row }">
            <el-tag :type="row.status === 1 ? 'success' : 'danger'" size="small">
              {{ row.status === 1 ? '上架' : '下架' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="创建时间" prop="created_at" width="160" />
        <el-table-column label="操作" width="160" fixed="right">
          <template #default="{ row }">
            <el-button size="small" text type="primary" @click="openDialog(row)">编辑</el-button>
            <el-button size="small" text
              :type="row.status === 1 ? 'warning' : 'success'"
              @click="toggleStatus(row)">
              {{ row.status === 1 ? '下架' : '上架' }}
            </el-button>
            <el-button size="small" text type="danger" @click="handleDelete(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>

      <div class="pagination">
        <el-pagination v-model:current-page="page" v-model:page-size="pageSize"
          :total="total" :page-sizes="[20, 50]"
          layout="total, sizes, prev, pager, next"
          @change="loadMovies" />
      </div>
    </div>

    <!-- 新增/编辑弹窗 -->
    <el-dialog v-model="showDialog"
      :title="editRow ? '编辑电影' : '新增电影'"
      width="660px" top="5vh">
      <el-form :model="form" label-width="80px" ref="formRef">
        <el-row :gutter="16">
          <el-col :span="14">
            <el-form-item label="名称" prop="title"
              :rules="[{ required: true, message: '请输入电影名称' }]">
              <el-input v-model="form.title" />
            </el-form-item>
          </el-col>
          <el-col :span="10">
            <el-form-item label="分类">
              <el-select v-model="form.category_id" style="width:100%" clearable>
                <el-option v-for="c in categories" :key="c.id" :label="c.name" :value="c.id" />
              </el-select>
            </el-form-item>
          </el-col>
        </el-row>
        <el-form-item label="简介">
          <el-input v-model="form.description" type="textarea" :rows="2" />
        </el-form-item>
        <el-form-item label="详情">
          <el-input v-model="form.detail" type="textarea" :rows="4" />
        </el-form-item>
        <el-row :gutter="16">
          <el-col :span="12">
            <el-form-item label="导演">
              <el-input v-model="form.director" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="年份">
              <el-input v-model="form.year" type="number" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row :gutter="16">
          <el-col :span="12">
            <el-form-item label="国家">
              <el-input v-model="form.country" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="时长(分)">
              <el-input v-model="form.duration" type="number" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-form-item label="主演">
          <el-input v-model="form.actors" placeholder="多个演员用逗号分隔" />
        </el-form-item>
        <el-form-item label="封面图片">
          <div style="display:flex;align-items:flex-start;gap:12px">
            <el-upload :show-file-list="false" :before-upload="uploadCover" accept="image/*">
              <el-button size="small" icon="Upload">上传封面</el-button>
            </el-upload>
            <el-image v-if="form.cover" :src="form.cover"
              style="width:60px;height:84px;border-radius:4px" fit="cover" />
          </div>
        </el-form-item>
        <el-form-item label="状态">
          <el-switch v-model="form.status" :active-value="1" :inactive-value="0"
            active-text="上架" inactive-text="下架" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showDialog = false">取消</el-button>
        <el-button type="primary" :loading="saving" @click="handleSave">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { adminApi } from '@/api/index.js'

const movies     = ref([])
const categories = ref([])
const total      = ref(0)
const page       = ref(1)
const pageSize   = ref(20)
const keyword    = ref('')
const filterCat  = ref('')
const loading    = ref(false)
const saving     = ref(false)
const showDialog = ref(false)
const editRow    = ref(null)
const formRef    = ref()
const form       = ref({})

const defaultForm = () => ({
  title: '', category_id: '', description: '', detail: '',
  director: '', actors: '', year: '', country: '',
  duration: '', cover: '', status: 1
})

async function loadMovies() {
  loading.value = true
  try {
    const res = await adminApi.listMovies({
      page: page.value, page_size: pageSize.value,
      keyword: keyword.value,
      category_id: filterCat.value || undefined
    })
    movies.value = res.data.list
    total.value  = res.data.total
  } finally { loading.value = false }
}

async function loadCategories() {
  const res = await adminApi.listCategories()
  categories.value = res.data
}

function search() { page.value = 1; loadMovies() }
function reset()  { keyword.value = ''; filterCat.value = ''; page.value = 1; loadMovies() }

function openDialog(row = null) {
  editRow.value = row
  form.value = row ? { ...row } : defaultForm()
  showDialog.value = true
}

async function uploadCover(file) {
  const fd = new FormData()
  fd.append('file', file)
  const res = await adminApi.uploadCover(fd)
  form.value.cover = res.data.url
  ElMessage.success('封面上传成功')
  return false
}

async function handleSave() {
  await formRef.value.validate()
  saving.value = true
  try {
    if (editRow.value) {
      await adminApi.updateMovie(editRow.value.id, form.value)
    } else {
      await adminApi.createMovie(form.value)
    }
    ElMessage.success('保存成功')
    showDialog.value = false
    loadMovies()
  } finally { saving.value = false }
}

async function toggleStatus(row) {
  await adminApi.updateMovie(row.id, { status: row.status === 1 ? 0 : 1 })
  ElMessage.success('更新成功')
  loadMovies()
}

async function handleDelete(row) {
  await ElMessageBox.confirm(`确定删除电影「${row.title}」？`, '警告', { type: 'warning' })
  await adminApi.deleteMovie(row.id)
  ElMessage.success('删除成功')
  loadMovies()
}

onMounted(() => { loadMovies(); loadCategories() })
</script>

<style scoped>
.admin-page { display: flex; flex-direction: column; gap: 16px; }
.page-header { display: flex; justify-content: space-between; align-items: flex-start; }
.page-header h2 { font-size: 20px; color: #222; margin-bottom: 4px; }
.sub { font-size: 13px; color: #999; }
.toolbar { background: #fff; border-radius: 10px; padding: 16px 20px; display: flex; gap: 10px; align-items: center; }
.card { background: #fff; border-radius: 10px; padding: 20px; }
.pagination { display: flex; justify-content: flex-end; margin-top: 16px; }
</style>