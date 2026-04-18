import { createRouter, createWebHistory } from 'vue-router'
import { useUserStore } from '@/store/user.js'

const routes = [
  // 登录注册
  { path: '/login', component: () => import('@/views/Login.vue') },
  { path: '/register', component: () => import('@/views/Register.vue') },

  // 用户端
  {
    path: '/',
    component: () => import('@/views/user/Layout.vue'),
    children: [
      { path: '', component: () => import('@/views/user/Home.vue') },
      { path: 'movies', component: () => import('@/views/user/MovieList.vue') },
      { path: 'movies/:id', component: () => import('@/views/user/MovieDetail.vue') },
      { path: 'recommend', component: () => import('@/views/user/Recommend.vue'), meta: { requiresAuth: true } },
      { path: 'forum', component: () => import('@/views/user/Forum.vue') },
      { path: 'forum/:id', component: () => import('@/views/user/ForumDetail.vue') },
      { path: 'favorites', component: () => import('@/views/user/Favorites.vue'), meta: { requiresAuth: true } },
      { path: 'profile', component: () => import('@/views/user/Profile.vue'), meta: { requiresAuth: true } },
    ]
  },

  // 管理端
  {
    path: '/admin',
    component: () => import('@/views/admin/Layout.vue'),
    meta: { requiresAuth: true, requiresAdmin: true },
    children: [
      { path: '', component: () => import('@/views/admin/Dashboard.vue') },
      { path: 'users', component: () => import('@/views/admin/Users.vue') },
      { path: 'categories', component: () => import('@/views/admin/Categories.vue') },
      { path: 'movies', component: () => import('@/views/admin/Movies.vue') },
      { path: 'comments', component: () => import('@/views/admin/Comments.vue') },
      { path: 'posts', component: () => import('@/views/admin/Posts.vue') },
      { path: 'banners', component: () => import('@/views/admin/Banners.vue') },
    ]
  },

  // 404
  { path: '/:pathMatch(.*)*', redirect: '/' }
]

const router = createRouter({
  history: createWebHistory(),
  routes,
  scrollBehavior: () => ({ top: 0 })
})

// 路由守卫：未登录跳转登录页
router.beforeEach((to, from, next) => {
  const store = useUserStore()
  if (to.meta.requiresAuth && !store.isLoggedIn) {
    next('/login')
  } else if (to.meta.requiresAdmin && !store.isAdmin) {
    next('/')
  } else {
    next()
  }
})

export default router
