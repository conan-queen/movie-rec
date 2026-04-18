<template>
  <div class="layout">

    <!-- 顶部导航 -->
    <header class="header">
      <div class="header-inner">

        <!-- Logo -->
        <div class="logo" @click="router.push('/')">🎬 电影推荐系统</div>

        <!-- 导航菜单 -->
        <nav class="nav">
          <router-link to="/">首页</router-link>
          <router-link to="/movies">电影大全</router-link>
          <router-link to="/recommend">兴趣推荐</router-link>
          <router-link to="/forum">电影论坛</router-link>
          <router-link to="/favorites">我的收藏</router-link>
          <router-link v-if="store.isAdmin" to="/admin">管理后台</router-link>
        </nav>

        <!-- 搜索框 -->
        <div class="search-wrap">
          <el-autocomplete
            v-model="keyword"
            :fetch-suggestions="fetchSuggest"
            placeholder="搜索电影标题..."
            @select="goMovie"
            @keyup.enter="goSearch"
            style="width:220px"
          >
            <template #suffix>
              <el-icon @click="goSearch" style="cursor:pointer"><Search /></el-icon>
            </template>
            <template #default="{ item }">
              <span>{{ item.title }}</span>
            </template>
          </el-autocomplete>
        </div>

        <!-- 用户区域 -->
        <div class="user-area">
          <template v-if="store.isLoggedIn">
            <el-dropdown @command="handleCmd">
              <div class="avatar-wrap">
                <el-avatar :size="34" :src="store.avatar" >
                  {{ store.nickname?.charAt(0) }}
                </el-avatar>
                <span class="nickname">{{ store.nickname }}</span>
                <el-icon><ArrowDown /></el-icon>
              </div>
              <template #dropdown>
                <el-dropdown-menu>
                  <el-dropdown-item command="profile">个人信息</el-dropdown-item>
                  <el-dropdown-item command="favorites">我的收藏</el-dropdown-item>
                  <el-dropdown-item v-if="store.isAdmin" command="admin">管理后台</el-dropdown-item>
                  <el-dropdown-item divided command="logout">退出登录</el-dropdown-item>
                </el-dropdown-menu>
              </template>
            </el-dropdown>
          </template>
          <template v-else>
            <el-button @click="router.push('/login')" size="small">登录</el-button>
            <el-button type="primary" @click="router.push('/register')" size="small">注册</el-button>
          </template>
        </div>

      </div>
    </header>

    <!-- 页面内容 -->
    <main class="main">
      <router-view />
    </main>

    <!-- 底部 -->
    <footer class="footer">
      <div>电影推荐系统（用户端）&nbsp;&nbsp;·&nbsp;&nbsp;发现 · 收藏 · 交流</div>
      <div class="footer-links">
        <router-link to="/">首页</router-link>
        <router-link to="/movies">电影大全</router-link>
        <router-link to="/recommend">兴趣推荐</router-link>
        <router-link to="/forum">电影论坛</router-link>
      </div>
    </footer>

  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { useUserStore } from '@/store/user.js'
import { moviesApi } from '@/api/index.js'

const router = useRouter()
const store  = useUserStore()
const keyword = ref('')

async function fetchSuggest(query, cb) {
  if (!query) return cb([])
  try {
    const res = await moviesApi.suggest(query)
    cb(res.data.map(m => ({ value: m.title, ...m })))
  } catch { cb([]) }
}

function goMovie(item) {
  router.push(`/movies/${item.id}`)
  keyword.value = ''
}

function goSearch() {
  if (!keyword.value.trim()) return
  router.push(`/movies?keyword=${keyword.value}`)
  keyword.value = ''
}

function handleCmd(cmd) {
  if (cmd === 'profile')   router.push('/profile')
  if (cmd === 'favorites') router.push('/favorites')
  if (cmd === 'admin')     router.push('/admin')
  if (cmd === 'logout') {
    ElMessageBox.confirm('确定退出登录？', '提示', { type: 'warning' })
      .then(() => { store.logout(); router.push('/login'); ElMessage.success('已退出') })
      .catch(() => {})
  }
}
</script>

<style scoped>
.layout { min-height: 100vh; display: flex; flex-direction: column; background: #f5f6fa; }

.header {
  background: #fff;
  border-bottom: 1px solid #eee;
  position: sticky; top: 0; z-index: 100;
  box-shadow: 0 2px 8px rgba(0,0,0,0.06);
}
.header-inner {
  max-width: 1300px; margin: 0 auto;
  height: 60px;
  display: flex; align-items: center; gap: 24px;
  padding: 0 24px;
}
.logo {
  font-size: 18px; font-weight: bold;
  color: #1565c0; cursor: pointer; white-space: nowrap;
}
.nav { display: flex; gap: 4px; }
.nav a {
  padding: 6px 12px; border-radius: 6px;
  color: #555; font-size: 14px; transition: all .2s;
}
.nav a:hover, .nav a.router-link-active {
  color: #1565c0; background: #e8f0fe;
}
.search-wrap { flex: 1; max-width: 260px; }
.user-area { display: flex; align-items: center; gap: 8px; white-space: nowrap; }
.avatar-wrap {
  display: flex; align-items: center; gap: 6px;
  cursor: pointer; padding: 4px 8px; border-radius: 8px;
}
.avatar-wrap:hover { background: #f5f6fa; }
.nickname { font-size: 14px; color: #333; max-width: 80px; overflow: hidden; text-overflow: ellipsis; }

.main { flex: 1; max-width: 1300px; width: 100%; margin: 0 auto; padding: 24px; }

.footer {
  background: #1a237e; color: rgba(255,255,255,0.7);
  padding: 24px; text-align: center; font-size: 13px;
  display: flex; flex-direction: column; gap: 10px; align-items: center;
}
.footer-links { display: flex; gap: 20px; }
.footer-links a { color: rgba(255,255,255,0.6); }
.footer-links a:hover { color: #fff; }
</style>
