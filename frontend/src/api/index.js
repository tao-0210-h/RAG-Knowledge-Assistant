import axios from 'axios'

// 本地开发模式：使用真实后端 API，禁用 mock 拦截器
const userApi = axios.create({
  baseURL: '/api/v1',
  timeout: 60000
})

const adminApi = axios.create({
  baseURL: '/api/admin',
  timeout: 60000
})

adminApi.interceptors.request.use((config) => {
  const token = localStorage.getItem('admin_token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

adminApi.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('admin_token')
      window.location.href = '/admin/login'
    }
    return Promise.reject(error)
  }
)

userApi.interceptors.request.use((config) => {
  const token = localStorage.getItem('user_token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

userApi.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('user_token')
      localStorage.removeItem('user_info')
      window.location.href = '/login'
    }
    return Promise.reject(error)
  }
)

export const userLogin = (username, password) =>
  userApi.post('/auth/login', { username, password })

export const userRegister = (data) =>
  userApi.post('/auth/register', data)

export const userGetProfile = () => userApi.get('/auth/me')

export const userUpdateProfile = (data) => userApi.put('/auth/me', data)

export const queryKnowledge = (question) => userApi.post('/query', { question })

export const getQueryHistory = (page = 1, pageSize = 100) =>
  userApi.get(`/query-history?page=${page}&page_size=${pageSize}`)

export const submitFeedback = (queryLogId, rating, comment = null) => {
  const body = { query_log_id: queryLogId, rating }
  if (comment) body.comment = comment
  return userApi.post('/feedback', body)
}

export const getFeedbackStats = (queryLogId) =>
  userApi.get(`/feedback?query_log_id=${queryLogId}`)

export const deleteFeedback = (queryLogId) =>
  userApi.delete(`/feedback?query_log_id=${queryLogId}`)

export const getHotTopics = (limit = 6) => userApi.get(`/hot_topics?limit=${limit}`)

export const getKnowledgeOverview = () => userApi.get('/knowledge/overview')

export const getHealth = () => userApi.get('/health')

export const adminLogin = (username, password) =>
  adminApi.post('/login', { username, password })

export const adminDashboard = () => adminApi.get('/dashboard')

export const adminDocumentList = (page = 1, pageSize = 20, keyword = '', status = '', fileType = '') => {
  const params = new URLSearchParams({ page, page_size: pageSize })
  if (keyword) params.append('keyword', keyword)
  if (status) params.append('status', status)
  if (fileType) params.append('file_type', fileType)
  return adminApi.get(`/documents?${params.toString()}`)
}

export const adminDocumentDetail = (docId) => adminApi.get(`/documents/${docId}`)

export const adminDocumentContent = (docId) => adminApi.get(`/documents/${docId}/content`)

export const adminUploadDocument = (file) => {
  const formData = new FormData()
  formData.append('file', file)
  return adminApi.post('/documents/upload', formData, {
    headers: { 'Content-Type': 'multipart/form-data' }
  })
}

export const adminDeleteDocument = (docId) => adminApi.delete(`/documents/${docId}`)

export const adminReindexDocument = (docId) => adminApi.post(`/documents/${docId}/reindex`)

export const adminQueryLogs = (page = 1, pageSize = 20) =>
  adminApi.get(`/query-logs?page=${page}&page_size=${pageSize}`)

export const adminHotQuestions = (limit = 5, days = 30) =>
  adminApi.get(`/hot-questions?limit=${limit}&days=${days}`)

export const adminSystemConfig = () => adminApi.get('/system/config')

export const downloadPdf = (filename) =>
  userApi.get(`/download/pdf/${encodeURIComponent(filename)}`, { responseType: 'blob' })

export const adminEvalQuestionList = (page = 1, pageSize = 20, category = '') => {
  const params = new URLSearchParams({ page, page_size: pageSize })
  if (category) params.append('category', category)
  return adminApi.get(`/eval/questions?${params.toString()}`)
}

export const adminEvalCreateQuestion = (data) =>
  adminApi.post('/eval/questions', data)

export const adminEvalUpdateQuestion = (id, data) =>
  adminApi.put(`/eval/questions/${id}`, data)

export const adminEvalDeleteQuestion = (id) =>
  adminApi.delete(`/eval/questions/${id}`)

export const adminEvalRunSingle = (id) =>
  adminApi.post(`/eval/questions/${id}/run`)

export const adminEvalRunBatch = (ids) =>
  adminApi.post('/eval/run-batch', { eval_ids: ids })

export const adminEvalRunAll = () =>
  adminApi.post('/eval/run-all')

export const adminEvalRunList = (page = 1, pageSize = 20, evalId = null) => {
  const params = new URLSearchParams({ page, page_size: pageSize })
  if (evalId) params.append('eval_id', evalId)
  return adminApi.get(`/eval/runs?${params.toString()}`)
}

export const adminEvalStats = (evalId = null) => {
  const params = new URLSearchParams()
  if (evalId) params.append('eval_id', evalId)
  const qs = params.toString()
  return adminApi.get(`/eval/stats${qs ? '?' + qs : ''}`)
}

export const toggleFavorite = (queryLogId) =>
  userApi.post('/favorites', { query_log_id: queryLogId })

export const getFavorites = (page = 1, pageSize = 20) =>
  userApi.get(`/favorites?page=${page}&page_size=${pageSize}`)

export const checkFavorite = (queryLogId) =>
  userApi.get(`/favorites/check?query_log_id=${queryLogId}`)

export const uploadAvatar = (file) => {
  const fd = new FormData()
  fd.append('file', file)
  return userApi.post('/auth/avatar', fd, {
    headers: { 'Content-Type': 'multipart/form-data' }
  })
}
