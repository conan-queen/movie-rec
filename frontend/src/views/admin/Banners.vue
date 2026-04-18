<template>
  <div class="admin-page">
    <div class="page-header">
      <div>
        <h2>轮播图管理</h2>
        <span class="sub">管理首页轮播横幅</span>
      </div>
      <el-button type="primary" icon="Plus" @click="openDialog()">新增轮播图</el-button>
    </div>

    <div class="card">
      <el-table :data="banners" v-loading="loading" stripe>
        <el-table-column label="ID"   prop="id"    width="60" />
        <el-table-column label="图片" width="160">
          <template #default="{ row }">
            <el-image :src="row.image"
              style="width:120px;height:60px;border-radius:6px" fit="cover">
              <template #error>
                <div style="width:120px;height:60px;background:#f0f0f0;display:flex;align-items:center;justify-content:center;font-size:12px;color:#999">无图片</div>
              </template>
            </el-image>
          </template>
        </el-table-column>
        <el-table-column label="标题" prop="title" min-width="150" />
        <el-table-column label="链接" prop="link"  min-width="150" show-overflow-tooltip />
        <el-table-column label="排序" prop="sort"  width="80" />
        <el-table-column label="状态" width="90">
          <template #default="{ row }">
            <el-tag :type="row.status === 1 ? 'success' : 'danger'" size="small">
              {{ row.status === 1 ? '显示' : '隐藏' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="150" fixed="right">
          <template #default="{ row }">
            <el-button size="small" text type="primary" @click="openDialog(row)">编辑</el-button>
            <el-button size="small" text
              :type="row.status === 1 ? 'warning' : 'success'"
              @click="toggleStatus(row)">
              {{ row.status === 1 ? '隐藏' : '显示' }}
            </el-button>
            <el-button size="small" text type="danger" @click="handleDelete(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </div>

    <!-- 弹窗 -->
    <el-dialog v-model="showDialog"
      :title="editRow ? '编辑轮播图' : '新增轮播图'" width="480px">
      <el-form :model="form" label-width="80px" ref="formRef">
        <el-form-item label="标题">
          <el-input v-model="form.title" placeholder="轮播图标题（可选）" />
        </el-form-item>
        <el-form-item label="图片">
          <div style="display:flex;flex-direction:column;gap:10px;width:100%">
            <el-upload :show-file-list="false" :before-upload="uploadImage" accept="image/*">
              <el-button size="small" icon="Upload">上传图片</el-button>
            </el-upload>
            <el-image v-if="form.image" :src="form.image"
              style="width:100%;height:120px;border-radius:6px" fit="cover" />
            <el-input v-model="form.image" placeholder="或直接输入图片URL" />
          </div>
        </el-form-item>
        <el-form-item label="跳转链接">
          <el-input v-model="form.link" placeholder="点击跳转地址（可选）" />
        </el-form-item>
        <el-form-item label="排序">
          <el-input-number v-model="form.sort" :min="0" />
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

const banners    = ref([])
const loading    = ref(false)
const saving     = ref(false)
const showDialog = ref(false)
const editRow    = ref(null)
const formRef    = ref()
const form       = ref({ title: '', image: '', link: '', sort: 0 })

async function loadBanners() {
  loading.value = true
  try {
    const res = await adminApi.listBanners()
    banners.value = res.data
  } finally { loading.value = false }
}

function openDialog(row = null) {
  editRow.value = row
  form.value = row
    ? { title: row.title, image: row.image, link: row.link, sort: row.sort }
    : { title: '', image: '', link: '', sort: 0 }
  showDialog.value = true
}

async function uploadImage(file) {
  const fd = new FormData()
  fd.append('file', file)
  const res = await adminApi.uploadBanner(fd)
  form.value.image = res.data.url
  ElMessage.success('图片上传成功')
  return false
}

async function handleSave() {
  saving.value = true
  try {
    if (editRow.value) {
      await adminApi.updateBanner(editRow.value.id, form.value)
    } else {
      await adminApi.createBanner(form.value)
    }
    ElMessage.success('保存成功')
    showDialog.value = false
    loadBanners()
  } finally { saving.value = false }
}

async function toggleStatus(row) {
  await adminApi.updateBanner(row.id, { status: row.status === 1 ? 0 : 1 })
  ElMessage.success('更新成功')
  loadBanners()
}

async function handleDelete(row) {
  await ElMessageBox.confirm('确定删除这张轮播图？', '警告', { type: 'warning' })
  await adminApi.deleteBanner(row.id)
  ElMessage.success('删除成功')
  loadBanners()
}

onMounted(loadBanners)
</script>

<style scoped>
.admin-page { display: flex; flex-direction: column; gap: 16px; }
.page-header { display: flex; justify-content: space-between; align-items: flex-start; }
.page-header h2 { font-size: 20px; color: #222; margin-bottom: 4px; }
.sub { font-size: 13px; color: #999; }
.card { background: #fff; border-radius: 10px; padding: 20px; }
</style>