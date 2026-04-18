import axios from 'axios'
import { ElMessage } from 'element-plus'
import router from '@/router/index.js'

const request = axios.create({
  baseURL: '/api',
  timeout: 15000,
})

request.interceptors.request.use(config => {
  const token = localStorage.getItem('token')
  if (token) config.headers['Authorization'] = `Bearer ${token}`
  return config
})

request.interceptors.response.use(
  res => {
    if (res.data.code !== 200) {
      ElMessage.error(res.data.msg || '请求失败')
      return Promise.reject(new Error(res.data.msg))
    }
    return res.data
  },
  err => {
    if (err.response?.status === 401) {
      localStorage.removeItem('token')
      router.push('/login')
    }
    ElMessage.error(err.message || '网络错误')
    return Promise.reject(err)
  }
)

export default request

export const authApi = {
  register: data => request.post('/auth/register', data),
  login:    data => request.post('/auth/login', data),
  me:       ()   => request.get('/auth/me'),
}

export const moviesApi = {
  list:       params => request.get('/movies/', { params }),
  get:        id     => request.get(`/movies/${id}`),
  hot:        ()     => request.get('/movies/hot'),
  suggest:    kw     => request.get('/movies/search_suggest', { params: { keyword: kw } }),
  categories: ()     => request.get('/movies/categories'),
  like:       id     => request.post(`/movies/${id}/like`),
  favorite:   id     => request.post(`/movies/${id}/favorite`),
  score:      (id,s) => request.post(`/movies/${id}/score`, { score: s }),
  userStatus: id     => request.get(`/movies/${id}/user_status`),
  getComments:(id,p) => request.get(`/movies/${id}/comments`, { params: p }),
  addComment: (id,d) => request.post(`/movies/${id}/comments`, d),
}

export const recommendApi = {
  list: () => request.get('/recommend/'),
}

export const forumApi = {
  listPosts:  params => request.get('/forum/posts', { params }),
  createPost: data   => request.post('/forum/posts', data),
  getPost:    id     => request.get(`/forum/posts/${id}`),
  likePost:   id     => request.post(`/forum/posts/${id}/like`),
  getReplies: (id,p) => request.get(`/forum/posts/${id}/replies`, { params: p }),
  addReply:   (id,d) => request.post(`/forum/posts/${id}/replies`, d),
}

export const userApi = {
  getProfile:     ()   => request.get('/user/profile'),
  updateProfile:  data => request.put('/user/profile', data),
  changePassword: data => request.post('/user/change_password', data),
  uploadAvatar:   form => request.post('/user/avatar', form, { headers: { 'Content-Type': 'multipart/form-data' } }),
  getFavorites:   p    => request.get('/user/favorites', { params: p }),
}

export const adminApi = {
  dashboard:      ()       => request.get('/admin/dashboard'),
  listUsers:      params   => request.get('/admin/users', { params }),
  createUser:     data     => request.post('/admin/users', data),
  updateUser:     (id,d)   => request.put(`/admin/users/${id}`, d),
  deleteUser:     id       => request.delete(`/admin/users/${id}`),
  listCategories: ()       => request.get('/admin/categories'),
  createCategory: data     => request.post('/admin/categories', data),
  updateCategory: (id,d)   => request.put(`/admin/categories/${id}`, d),
  deleteCategory: id       => request.delete(`/admin/categories/${id}`),
  listMovies:     params   => request.get('/admin/movies', { params }),
  getMovie:       id       => request.get(`/admin/movies/${id}`),
  createMovie:    data     => request.post('/admin/movies', data),
  updateMovie:    (id,d)   => request.put(`/admin/movies/${id}`, d),
  deleteMovie:    id       => request.delete(`/admin/movies/${id}`),
  uploadCover:    form     => request.post('/admin/movies/upload_cover', form, { headers: { 'Content-Type': 'multipart/form-data' } }),
  listComments:   params   => request.get('/admin/comments', { params }),
  updateComment:  (id,d)   => request.put(`/admin/comments/${id}`, d),
  deleteComment:  id       => request.delete(`/admin/comments/${id}`),
  listPosts:      params   => request.get('/admin/posts', { params }),
  updatePost:     (id,d)   => request.put(`/admin/posts/${id}`, d),
  deletePost:     id       => request.delete(`/admin/posts/${id}`),
  listBanners:    ()       => request.get('/admin/banners'),
  createBanner:   data     => request.post('/admin/banners', data),
  updateBanner:   (id,d)   => request.put(`/admin/banners/${id}`, d),
  deleteBanner:   id       => request.delete(`/admin/banners/${id}`),
  uploadBanner:   form     => request.post('/admin/banners/upload', form, { headers: { 'Content-Type': 'multipart/form-data' } }),
}
