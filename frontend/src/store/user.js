import { defineStore } from 'pinia'
import { authApi } from '@/api/index.js'

export const useUserStore = defineStore('user', {
  state: () => ({
    token: localStorage.getItem('token') || '',
    userInfo: JSON.parse(localStorage.getItem('userInfo') || 'null'),
  }),
  getters: {
    isLoggedIn: state => !!state.token,
    isAdmin: state => state.userInfo?.role === 'admin',
    nickname: state => state.userInfo?.nickname || state.userInfo?.username || '',
    avatar: state => state.userInfo?.avatar || '',
  },
  actions: {
    setToken(token) {
      this.token = token
      localStorage.setItem('token', token)
    },
    setUserInfo(info) {
      this.userInfo = info
      localStorage.setItem('userInfo', JSON.stringify(info))
    },
    async fetchMe() {
      try {
        const res = await authApi.me()
        this.setUserInfo(res.data)
      } catch (e) {
        this.logout()
      }
    },
    logout() {
      this.token = ''
      this.userInfo = null
      localStorage.removeItem('token')
      localStorage.removeItem('userInfo')
    },
  },
})
