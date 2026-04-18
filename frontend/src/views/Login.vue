<template>
  <div class="auth-page">
    <div class="auth-box">
      <div class="auth-logo">🎬 电影推荐系统</div>
      <h2>登录</h2>
      <el-form :model="form" :rules="rules" ref="formRef" size="large">
        <el-form-item prop="username">
          <el-input v-model="form.username" placeholder="用户名 / 邮箱" prefix-icon="User" />
        </el-form-item>
        <el-form-item prop="password">
          <el-input v-model="form.password" type="password" placeholder="密码"
            prefix-icon="Lock" show-password @keyup.enter="handleLogin" />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" style="width:100%" :loading="loading"
            @click="handleLogin">登 录</el-button>
        </el-form-item>
      </el-form>
      <div class="auth-footer">
        没有账号？<router-link to="/register">立即注册</router-link>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { authApi } from '@/api/index.js'
import { useUserStore } from '@/store/user.js'

const router = useRouter()
const store  = useUserStore()
const formRef = ref()
const loading = ref(false)

const form = ref({ username: '', password: '' })
const rules = {
  username: [{ required: true, message: '请输入用户名', trigger: 'blur' }],
  password: [{ required: true, message: '请输入密码',   trigger: 'blur' }],
}

async function handleLogin() {
  await formRef.value.validate()
  loading.value = true
  try {
    const res = await authApi.login(form.value)
    store.setToken(res.data.token)
    store.setUserInfo(res.data.user)
    ElMessage.success('登录成功')
    router.push(store.isAdmin ? '/admin' : '/')
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.auth-page {
  min-height: 100vh;
  background: linear-gradient(135deg, #1a237e 0%, #0d47a1 50%, #1565c0 100%);
  display: flex;
  align-items: center;
  justify-content: center;
}
.auth-box {
  background: #fff;
  border-radius: 16px;
  padding: 48px 40px;
  width: 400px;
  box-shadow: 0 20px 60px rgba(0,0,0,0.3);
}
.auth-logo {
  text-align: center;
  font-size: 22px;
  font-weight: bold;
  color: #1565c0;
  margin-bottom: 24px;
}
h2 {
  text-align: center;
  margin-bottom: 28px;
  color: #333;
}
.auth-footer {
  text-align: center;
  color: #999;
  font-size: 14px;
  margin-top: 16px;
}
.auth-footer a { color: #1565c0; }
</style>