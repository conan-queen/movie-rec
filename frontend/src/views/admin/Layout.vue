<template>
  <div class="admin-layout">

    <!-- 左侧菜单 -->
    <aside class="sidebar">
      <div class="sidebar-logo">🎬 电影推荐系统</div>
      <el-menu
        :default-active="route.path"
        router background-color="#1e3a5f"
        text-color="rgba(255,255,255,0.75)"
        active-text-color="#ffffff"
      >
        <el-menu-item index="/admin">
          <el-icon><DataBoard /></el-icon>仪表板
        </el-menu-item>
        <el-menu-item index="/admin/users">
          <el-icon><User /></el-icon>用户管理
        </el-menu-item>
        <el-menu-item index="/admin/categories">
          <el-icon><Grid /></el-icon>分类管理
        </el-menu-item>
        <el-menu-item index="/admin/movies">
          <el-icon><Film /></el-icon>电影管理
        </el-menu-item>
        <el-menu-item index="/admin/comments">
          <el-icon><ChatDotRound /></el-icon>评论管理
        </el-menu-item>
        <el-menu-item index="/admin/posts">
          <el-icon><Memo /></el-icon>论坛管理
        </el-menu-item>
        <el-menu-item index="/admin/banners">
          <el-icon><Picture /></el-icon>轮播图管理
        </el-menu-item>
      </el-menu>
    </aside>

    <!-- 右侧内容 -->
    <div class="admin-main">

      <!-- 顶部栏 -->
      <header class="admin-header">
        <div class="breadcrumb">
          管理端 / {{ pageTitle }}
        </div>
        <div class="header-right">
          <el-dropdown @command="handleCmd">
            <div class="admin-user">
              <el-avatar :size="30" :src="store.avatar">{{ store.nickname?.charAt(0) }}</el-avatar>
              <span>{{ store.nickname }}</span>
              <el-icon><ArrowDown /></el-icon>
            </div>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item command="home">回到前台</el-dropdown-item>
                <el-dropdown-item divided command="logout">退出登录</el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </div>
      </header>

      <!-- 页面内容 -->
      <main class="admin-content">
        <router-view />
      </main>

    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessageBox, ElMessage } from 'element-plus'
import { useUserStore } from '@/store/user.js'

const route  = useRoute()
const router = useRouter()
const store  = useUserStore()

const titleMap = {
  '/admin':            '仪表板',
  '/admin/users':      '用户管理',
  '/admin/categories': '分类管理',
  '/admin/movies':     '电影管理',
  '/admin/comments':   '评论管理',
  '/admin/posts':      '论坛管理',
  '/admin/banners':    '轮播图管理',
}
const pageTitle = computed(() => titleMap[route.path] || '管理端')

function handleCmd(cmd) {
  if (cmd === 'home') router.push('/')
  if (cmd === 'logout') {
    ElMessageBox.confirm('确定退出登录？', '提示', { type: 'warning' })
      .then(() => { store.logout(); router.push('/login'); ElMessage.success('已退出') })
      .catch(() => {})
  }
}
</script>

<style scoped>
.admin-layout { display: flex; min-height: 100vh; }

.sidebar {
  width: 210px; flex-shrink: 0;
  background: #1e3a5f;
  display: flex; flex-direction: column;
  position: fixed; top: 0; left: 0;
  height: 100vh; z-index: 100;
  overflow-y: auto;
}
.sidebar-logo {
  height: 60px; display: flex; align-items: center;
  justify-content: center; font-size: 16px;
  font-weight: bold; color: #fff;
  border-bottom: 1px solid rgba(255,255,255,0.1);
  flex-shrink: 0;
}
.el-menu { border-right: none; flex: 1; }

.admin-main {
  margin-left: 210px; flex: 1;
  display: flex; flex-direction: column;
  min-height: 100vh;
}
.admin-header {
  height: 60px; background: #fff;
  border-bottom: 1px solid #eee;
  display: flex; align-items: center;
  justify-content: space-between;
  padding: 0 24px;
  position: sticky; top: 0; z-index: 99;
  box-shadow: 0 2px 8px rgba(0,0,0,0.06);
}
.breadcrumb { font-size: 14px; color: #666; }
.admin-user {
  display: flex; align-items: center; gap: 8px;
  cursor: pointer; font-size: 14px; color: #333;
}
.admin-content {
  flex: 1; padding: 24px;
  background: #f5f6fa;
}
</style>