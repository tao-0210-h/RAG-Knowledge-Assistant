<template>
  <div class="user-layout">
    <el-container>
      <el-aside width="240px" class="sidebar">
        <div class="logo-section">
          <div class="logo-icon">
            <el-icon :size="20" color="#ffffff">
              <Cpu />
            </el-icon>
          </div>
          <div class="logo-text">
            <div class="logo-title">NovaTech</div>
            <div class="logo-subtitle">智能知识助手</div>
          </div>
        </div>

        <div class="new-chat-btn">
          <el-button type="primary" style="width: 100%" @click="startNewChat">
            <el-icon>
              <Plus />
            </el-icon>
            <span>新建对话</span>
          </el-button>
        </div>

        <el-menu :default-active="currentMenu" @select="handleMenuSelect" class="nav-menu" background-color="#ffffff"
          :border-width="0">
          <el-menu-item index="home">
            <el-icon>
              <ChatDotRound />
            </el-icon>
            <span>对话</span>
          </el-menu-item>
          <el-menu-item index="history">
            <el-icon>
              <Document />
            </el-icon>
            <span>历史记录</span>
          </el-menu-item>
          <el-menu-item index="favorites">
            <el-icon>
              <Star />
            </el-icon>
            <span>我的收藏</span>
          </el-menu-item>
          <el-menu-item index="help">
            <el-icon>
              <QuestionFilled />
            </el-icon>
            <span>帮助中心</span>
          </el-menu-item>
        </el-menu>

        <div class="user-section">
          <el-avatar v-if="userAvatarUrl" :size="36" :src="userAvatarUrl"
            style="background-color: #e5e7eb; color: #6b7280" />
          <el-avatar v-else :size="36" :icon="UserFilled" style="background-color: #e5e7eb; color: #6b7280" />
          <div class="user-info">
            <div class="user-name">{{ currentUser.display_name || currentUser.username || '用户' }}</div>
          </div>
          <el-dropdown trigger="click" @command="handleUserCommand">
            <el-icon class="user-menu-icon">
              <ArrowDown />
            </el-icon>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item command="profile">
                  <el-icon>
                    <UserFilled />
                  </el-icon>个人信息
                </el-dropdown-item>
                <el-dropdown-item command="logout" divided>
                  <el-icon>
                    <SwitchButton />
                  </el-icon>退出登录
                </el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </div>
      </el-aside>

      <el-container>
        <el-main class="main-content">
          <div class="content-wrapper">
            <template v-if="currentMenu === 'home'">
              <div v-if="messages.length === 0" class="welcome-state">
                <div class="welcome-section">
                  <div class="welcome-logo">
                    <el-icon :size="48" color="#6366f1">
                      <Cpu />
                    </el-icon>
                  </div>
                  <h1 class="welcome-title">NovaTech 智能知识助手</h1>
                  <p class="welcome-desc">您好！我是您的智能知识助手，有什么可以帮助您？</p>
                </div>

                <div class="search-card">
                  <div class="search-bar">
                    <el-input v-model="inputValue" size="large" placeholder="请输入您的问题..." :disabled="isLoading"
                      @keyup.enter="handleSearch(inputValue)" clearable>
                      <template #prefix>
                        <el-icon>
                          <Search />
                        </el-icon>
                      </template>
                    </el-input>
                    <el-button type="primary" size="large" :icon="Promotion" :disabled="isLoading || !inputValue.trim()"
                      :loading="isLoading" @click="handleSearch(inputValue)">
                      发送
                    </el-button>
                  </div>
                </div>

                <div class="topics-card">
                  <div class="topics-header">
                    <span class="topics-title">热门问题</span>
                    <el-button size="small" :icon="Refresh" @click="fetchHotTopics" :disabled="isLoading">
                      换一批
                    </el-button>
                  </div>
                  <div class="topics-grid">
                    <el-button v-for="(topic, index) in hotTopics" :key="index" class="topic-btn" :disabled="isLoading"
                      @click="handleSearch(topic)">
                      {{ topic }}
                    </el-button>
                  </div>
                </div>
              </div>

              <div v-else class="chat-state">
                <div class="chat-messages" ref="chatMessagesRef">
                  <div v-for="(msg, index) in messages" :key="msg.id || index" class="chat-message" :class="msg.role">
                    <div v-if="msg.role === 'user'" class="message-row user-row">
                      <div class="message-content user-content">
                        <div class="message-text">{{ msg.content }}</div>
                        <div class="message-time">{{ msg.time }}</div>
                      </div>
                      <el-avatar :size="32" :icon="UserFilled" class="user-avatar-chat" />
                    </div>

                    <div v-else class="message-row assistant-row">
                      <el-avatar :size="32" :icon="Cpu" class="assistant-avatar-chat" />
                      <div class="message-content assistant-content">
                        <div class="markdown-body" v-html="renderMarkdown(msg.content)"></div>

                        <div v-if="msg.sources && msg.sources.length > 0" class="sources-section">
                          <div class="sources-label">
                            <el-icon>
                              <Document />
                            </el-icon>
                            <span>引用来源</span>
                          </div>
                          <div class="sources-list">
                            <div v-for="(source, sIdx) in msg.sources" :key="sIdx" class="source-chip">
                              <span class="source-file">{{ source.source }}</span>
                              <span v-if="source.page" class="source-page">P{{ source.page }}</span>
                              <span v-if="source.similarity_score" class="source-score">>{{ source.similarity_score
                                }}%</span>
                            </div>
                          </div>
                        </div>

                        <div class="message-actions">
                          <div class="feedback-group">
                            <el-button size="small" circle :type="msg.user_feedback === 'up' ? 'primary' : 'default'"
                              :disabled="!msg.query_log_id" @click="handleFeedback(msg, 'up')" title="有帮助">
                              <el-icon>
                                <Promotion />
                              </el-icon>
                            </el-button>
                            <el-button size="small" circle :type="msg.user_feedback === 'down' ? 'primary' : 'default'"
                              :disabled="!msg.query_log_id" @click="handleFeedback(msg, 'down')" title="无帮助">
                              <el-icon>
                                <RefreshLeft />
                              </el-icon>
                            </el-button>
                            <el-button size="small" circle :type="msg.is_favorited ? 'warning' : 'default'"
                              :disabled="!msg.query_log_id" @click="handleToggleFavorite(msg)"
                              :title="msg.is_favorited ? '取消收藏' : '收藏'">
                              <el-icon>
                                <component :is="msg.is_favorited ? 'StarFilled' : 'Star'" />
                              </el-icon>
                            </el-button>
                          </div>
                          <div class="message-time assistant-time">{{ msg.time }}</div>
                        </div>
                      </div>
                    </div>
                  </div>

                  <div v-if="isLoading" class="chat-message assistant">
                    <div class="message-row assistant-row">
                      <el-avatar :size="32" :icon="Cpu" class="assistant-avatar-chat" />
                      <div class="message-content assistant-content loading-content">
                        <div class="loading-indicator">
                          <span class="loading-text">AI 思考中</span>
                          <span class="loading-dots">
                            <span></span><span></span><span></span>
                          </span>
                        </div>
                      </div>
                    </div>
                  </div>
                </div>

                <div class="chat-input-area">
                  <div class="input-wrapper">
                    <el-input v-model="inputValue" size="large" placeholder="继续提问..." :disabled="isLoading"
                      @keyup.enter="handleSearch(inputValue)" clearable>
                      <template #prefix>
                        <el-icon>
                          <Search />
                        </el-icon>
                      </template>
                    </el-input>
                    <el-button type="primary" size="large" :icon="Promotion" :disabled="isLoading || !inputValue.trim()"
                      :loading="isLoading" @click="handleSearch(inputValue)">
                      发送
                    </el-button>
                  </div>
                </div>
              </div>
            </template>

            <template v-else-if="currentMenu === 'history'">
              <div class="page-header">
                <h2>历史记录</h2>
                <p>查看您之前的查询记录</p>
              </div>
              <div v-if="historyLoading" class="history-loading">
                <el-icon class="is-loading" :size="32"><Loading /></el-icon>
                <p>加载历史记录中...</p>
              </div>
              <el-empty v-else-if="history.length === 0" description="暂无历史记录" />
              <div v-else class="history-list">
                <el-card v-for="(item, index) in history" :key="index" class="history-card" shadow="never" hoverable
                  @click="viewDetail(item)">
                  <div class="history-item">
                    <div class="history-main">
                      <div class="history-question">{{ item.question || '未知问题' }}</div>
                      <div v-if="item.answer" class="history-answer">{{ item.answer }}</div>
                      <div class="history-meta">
                        <el-tag size="small" :type="getTagType(item.confidence)">
                          置信度: {{ item.confidence }}%
                        </el-tag>
                        <span v-if="item.date || item.time" class="history-time">{{ item.date }} {{ item.time }}</span>
                      </div>
                    </div>
                    <el-button :icon="isFavorite(item) ? StarFilled : Star" circle
                      :type="isFavorite(item) ? 'warning' : 'default'" @click.stop="toggleFavorite(item)" />
                  </div>
                </el-card>
              </div>
            </template>

            <template v-else-if="currentMenu === 'favorites'">
              <div class="page-header">
                <h2>我的收藏</h2>
                <p>查看您收藏的问答内容</p>
              </div>
              <el-empty v-if="favorites.length === 0" description="暂无收藏内容" />
              <div v-else class="favorites-list">
                <el-card v-for="(item, index) in favorites" :key="index" class="history-card" shadow="never" hoverable
                  @click="viewDetail(item)">
                  <div class="history-item">
                    <div class="history-main">
                      <div class="history-question">{{ item.question }}</div>
                      <div class="history-answer">{{ item.answer }}</div>
                      <div class="history-meta">
                        <el-tag size="small" type="warning">置信度: {{ item.confidence }}%</el-tag>
                        <span class="history-time">{{ item.date }} {{ item.time }}</span>
                      </div>
                    </div>
                    <el-button :icon="StarFilled" circle type="warning" @click.stop="toggleFavorite(item)" />
                  </div>
                </el-card>
              </div>
            </template>

            <template v-else-if="currentMenu === 'profile'">
              <div class="page-header">
                <h2>个人信息</h2>
                <p>查看和编辑您的个人资料</p>
              </div>
              <div class="profile-container">
                <el-card class="profile-avatar-card" shadow="never">
                  <div class="avatar-section">
                    <div class="avatar-wrapper" @click="triggerAvatarUpload">
                      <el-avatar v-if="userAvatarUrl" :size="88" :src="userAvatarUrl" class="profile-avatar" />
                      <el-avatar v-else :size="88" :icon="UserFilled" class="profile-avatar" />
                      <div class="avatar-upload-hint">
                        <el-icon :size="16">
                          <Upload />
                        </el-icon>
                      </div>
                      <input ref="avatarInputRef" type="file" accept="image/*" style="display: none"
                        @change="handleAvatarChange" />
                    </div>
                    <h3 class="profile-name">{{ profileForm.display_name || profileForm.username || '用户' }}</h3>
                    <p class="profile-username">@{{ profileForm.username }}</p>
                    <el-tag v-if="profileForm.is_active" type="success" size="small">已激活</el-tag>
                    <el-tag v-else type="info" size="small">未激活</el-tag>
                  </div>
                  <el-divider />
                  <div class="profile-stats">
                    <div class="stat-item">
                      <div class="stat-value">{{ stats.totalQueries }}</div>
                      <div class="stat-label">累计提问</div>
                    </div>
                    <div class="stat-divider"></div>
                    <div class="stat-item">
                      <div class="stat-value">{{ stats.helpfulCount }}</div>
                      <div class="stat-label">有帮助</div>
                    </div>
                    <div class="stat-divider"></div>
                    <div class="stat-item">
                      <div class="stat-value">{{ stats.favoriteCount }}</div>
                      <div class="stat-label">收藏</div>
                    </div>
                  </div>
                </el-card>

                <el-card class="profile-info-card" shadow="never">
                  <template #header>
                    <div class="card-header">
                      <span class="card-title">基本信息</span>
                      <template v-if="!isEditing">
                        <el-button type="primary" link :icon="Edit" @click="startEdit">编辑资料</el-button>
                      </template>
                      <template v-else>
                        <el-button link @click="cancelEdit">取消</el-button>
                        <el-button type="primary" link :icon="Check" @click="saveProfile">保存</el-button>
                      </template>
                    </div>
                  </template>
                  <el-form :model="profileForm" :disabled="!isEditing" label-position="top" class="profile-form">
                    <el-form-item label="用户名">
                      <el-input v-model="profileForm.username" disabled />
                    </el-form-item>
                    <el-form-item label="昵称">
                      <el-input v-model="profileForm.display_name" placeholder="请输入昵称" :disabled="!isEditing" />
                    </el-form-item>
                    <el-form-item label="邮箱">
                      <el-input v-model="profileForm.email" placeholder="请输入邮箱" :disabled="!isEditing" />
                    </el-form-item>
                    <el-form-item label="部门">
                      <el-input v-model="profileForm.department" placeholder="请输入部门" :disabled="!isEditing" />
                    </el-form-item>
                  </el-form>
                  <el-divider />
                  <div class="account-info">
                    <h4>账户信息</h4>
                    <div class="info-grid">
                      <div class="info-item">
                        <span class="info-label">注册时间</span>
                        <span class="info-value">{{ formatDateTime(profileForm.create_time) }}</span>
                      </div>
                      <div class="info-item">
                        <span class="info-label">上次登录</span>
                        <span class="info-value">{{ formatDateTime(profileForm.last_login) }}</span>
                      </div>
                      <div class="info-item">
                        <span class="info-label">账户状态</span>
                        <span class="info-value">
                          <el-tag :type="profileForm.is_active ? 'success' : 'info'" size="small">
                            {{ profileForm.is_active ? '正常' : '已禁用' }}
                          </el-tag>
                        </span>
                      </div>
                    </div>
                  </div>
                </el-card>
              </div>
            </template>

            <template v-else-if="currentMenu === 'help'">
              <div class="page-header">
                <h2>帮助中心</h2>
                <p>了解如何使用 NovaTech 智能知识助手</p>
              </div>
              <el-card shadow="never" class="help-card">
                <h3>常见问题</h3>
                <el-divider />
                <div class="help-item">
                  <h4>如何使用知识助手？</h4>
                  <p>在首页搜索框中输入您的问题，点击发送按钮或按回车键，系统将从知识库中检索相关内容并生成回答。</p>
                </div>
                <el-divider />
                <div class="help-item">
                  <h4>回答中的引用来源是什么？</h4>
                  <p>每个回答下方会显示引用的文档来源，包括文件名、页码和相似度，方便您快速定位原始内容。</p>
                </div>
                <el-divider />
                <div class="help-item">
                  <h4>如何反馈回答质量？</h4>
                  <p>在每个 AI 回答下方，您可以点击 👍 标记"有帮助"或 👎 标记"无帮助"，帮助我们持续改进服务质量。</p>
                </div>
                <el-divider />
                <div class="help-item">
                  <h4>可信度标签说明</h4>
                  <p><span class="high">高可信度</span>：回答内容与知识库高度匹配；<span class="medium">中可信度</span>：回答内容部分匹配；<span
                      class="low">低可信度</span>：回答内容匹配度较低。</p>
                </div>
              </el-card>
            </template>
          </div>
        </el-main>
      </el-container>
    </el-container>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, nextTick, computed, watch } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { queryKnowledge, getHotTopics, submitFeedback, userGetProfile, userUpdateProfile, toggleFavorite as toggleFavoriteApi, getFavorites as getFavoritesApi, getQueryHistory } from '@/api/index.js'
import { marked } from 'marked'
import {
  Cpu, HomeFilled, Document, Star, StarFilled, QuestionFilled,
  UserFilled, Search, Promotion, Refresh, RefreshLeft, ArrowDown,
  SwitchButton, Plus, ChatDotRound, Edit, Check, Upload, Loading
} from '@element-plus/icons-vue'

marked.setOptions({
  breaks: true,
  gfm: true
})

const router = useRouter()
const currentMenu = ref('home')
const inputValue = ref('')
const messages = ref([])
const hotTopics = ref([])
const isLoading = ref(false)
const history = ref([])
const historyLoading = ref(false)
const favorites = ref([])
const chatMessagesRef = ref(null)
const avatarInputRef = ref(null)
const userAvatarUrl = ref('')

const profileForm = reactive({
  id: null,
  username: '',
  display_name: '',
  email: '',
  department: '',
  avatar: '',
  is_active: true,
  create_time: null,
  last_login: null
})
const isEditing = ref(false)
const profileLoading = ref(false)
const profileSnapshot = ref(null)

const stats = computed(() => ({
  totalQueries: history.value.length,
  helpfulCount: messages.value.filter(m => m.user_feedback === 'up').length,
  favoriteCount: favorites.value.length
}))

const currentUser = computed(() => {
  try {
    const info = localStorage.getItem('user_info')
    return info ? JSON.parse(info) : {}
  } catch {
    return {}
  }
})

const DEFAULT_HOT_TOPICS = [
  '年假规定',
  '工作时间',
  '考勤制度',
  '员工福利',
  '报销流程',
  '节日福利'
]

onMounted(() => {
  fetchHotTopics()
  loadHistory()
  loadFavorites()
})

watch(messages, () => {
  nextTick(() => {
    if (chatMessagesRef.value) {
      chatMessagesRef.value.scrollTop = chatMessagesRef.value.scrollHeight
    }
  })
}, { deep: true })

const renderMarkdown = (text) => {
  if (!text) return ''
  try {
    return marked.parse(text)
  } catch {
    return text
  }
}

const fetchHotTopics = async () => {
  try {
    const response = await getHotTopics(6)
    hotTopics.value = response.data.hot_topics || DEFAULT_HOT_TOPICS
  } catch {
    hotTopics.value = DEFAULT_HOT_TOPICS
  }
}

const loadHistory = async () => {
  historyLoading.value = true
  try {
    const response = await getQueryHistory(1, 100)
    const data = response.data?.data || response.data || {}
    const items = data.items || data.list || []
    if (items.length > 0) {
      // 按时间倒序排列（最新记录在最上方）
      const sortedItems = [...items].sort((a, b) => {
        const timeA = a.timestamp ? new Date(a.timestamp).getTime() : 0
        const timeB = b.timestamp ? new Date(b.timestamp).getTime() : 0
        return timeB - timeA
      })
      history.value = sortedItems.map(item => ({
        question: item.question || '',
        answer: item.answer || '',
        confidence: item.confidence <= 1 ? Math.round((item.confidence || 0) * 100) : (item.confidence || 0),
        query_log_id: item.id || item.query_log_id,
        date: item.timestamp ? new Date(item.timestamp).toLocaleDateString('zh-CN') : '',
        time: item.timestamp ? new Date(item.timestamp).toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' }) : ''
      }))
    } else {
      history.value = []
    }
  } catch (error) {
    console.error('加载历史记录失败:', error)
    history.value = []
  } finally {
    historyLoading.value = false
  }
}

const loadFavorites = async () => {
  try {
    const response = await getFavoritesApi(1, 100)
    const items = response.data?.data?.items || response.data?.items || []
    favorites.value = items.map(item => ({
      ...item,
      date: item.favorite_time ? new Date(item.favorite_time).toLocaleDateString('zh-CN') : '',
      time: item.favorite_time ? new Date(item.favorite_time).toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' }) : ''
    }))
  } catch {
    favorites.value = []
  }
}

const saveHistory = (newItem) => {
  const updated = [newItem, ...history.value.filter(h => h.question !== newItem.question)]
  history.value = updated.slice(0, 100)
  localStorage.setItem('chat_history', JSON.stringify(updated.slice(0, 100)))
}

const isFavorite = (item) => {
  if (item.query_log_id) {
    return favorites.value.some(f => f.query_log_id === item.query_log_id)
  }
  return favorites.value.some(f => f.question === item.question)
}

const toggleFavorite = async (item) => {
  try {
    const response = await toggleFavoriteApi(item.query_log_id)
    if (!response.data?.favorited) {
      favorites.value = favorites.value.filter(f => f.query_log_id !== item.query_log_id)
      ElMessage.success('已取消收藏')
    } else {
      ElMessage.success('已收藏')
      loadFavorites()
    }
  } catch (error) {
    ElMessage.error(error.response?.data?.detail || '操作失败')
  }
}

const startNewChat = () => {
  messages.value = []
  inputValue.value = ''
  currentMenu.value = 'home'
}

const handleSearch = async (question) => {
  if (!question.trim() || isLoading.value) return

  isLoading.value = true

  const userMessage = {
    id: Date.now(),
    role: 'user',
    content: question.trim(),
    time: formatTime(new Date())
  }
  messages.value.push(userMessage)
  inputValue.value = ''

  try {
    const response = await queryKnowledge(question.trim())
    const result = response.data

    const assistantMessage = {
      id: Date.now() + 1,
      role: 'assistant',
      content: result.answer || '未在知识库中找到相关内容',
      time: formatTime(new Date()),
      confidence: result.confidence || 0,
      sources: result.sources || [],
      query_log_id: result.query_log_id || null,
      user_feedback: null,
      is_favorited: false
    }
    messages.value.push(assistantMessage)

    saveHistory({
      question: question.trim(),
      answer: result.answer || '未在知识库中找到相关内容',
      confidence: result.confidence || 0,
      sources: result.sources || [],
      date: formatDate(new Date()),
      time: formatTime(new Date()),
      query_log_id: result.query_log_id || null
    })
  } catch (error) {
    messages.value.push({
      id: Date.now() + 1,
      role: 'assistant',
      content: '抱歉，服务暂时不可用，请稍后再试',
      time: formatTime(new Date()),
      confidence: 0,
      sources: [],
      query_log_id: null
    })
  } finally {
    isLoading.value = false
    nextTick(() => {
      if (chatMessagesRef.value) {
        chatMessagesRef.value.scrollTop = chatMessagesRef.value.scrollHeight
      }
    })
  }
}

const handleFeedback = async (msg, rating) => {
  if (!msg.query_log_id) {
    ElMessage.warning('反馈功能暂不可用')
    return
  }
  try {
    if (msg.user_feedback === rating) {
      await submitFeedback(msg.query_log_id, rating)
      msg.user_feedback = null
      ElMessage.success('已取消反馈')
    } else {
      await submitFeedback(msg.query_log_id, rating)
      msg.user_feedback = rating
      ElMessage.success(rating === 'up' ? '感谢您的反馈！' : '我们会继续改进')
    }
  } catch (error) {
    const message = error.response?.data?.detail || '反馈提交失败'
    ElMessage.error(message)
  }
}

const handleToggleFavorite = async (msg) => {
  if (!msg.query_log_id) {
    ElMessage.warning('收藏功能暂不可用')
    return
  }
  try {
    const response = await toggleFavoriteApi(msg.query_log_id)
    msg.is_favorited = response.data.favorited
    ElMessage.success(response.data.message)
  } catch (error) {
    const message = error.response?.data?.detail || '操作失败'
    ElMessage.error(message)
  }
}

const handleMenuSelect = (key) => {
  currentMenu.value = key
  if (key === 'favorites') {
    loadFavorites()
  }
}

const viewDetail = (item) => {
  messages.value = [
    {
      id: Date.now(),
      role: 'user',
      content: item.question,
      time: item.time
    },
    {
      id: Date.now() + 1,
      role: 'assistant',
      content: item.answer,
      time: item.time,
      confidence: item.confidence,
      sources: item.sources || [],
      query_log_id: null,
      user_feedback: null
    }
  ]
  currentMenu.value = 'home'
}

const getTagType = (confidence) => {
  if (confidence >= 80) return 'success'
  if (confidence >= 50) return 'warning'
  return 'danger'
}

const formatTime = (date) => {
  return date.toLocaleTimeString('zh-CN', { hour: '2-digit', minute: '2-digit' })
}

const formatDate = (date) => {
  return date.toLocaleDateString('zh-CN')
}

const loadProfile = async () => {
  profileLoading.value = true
  try {
    const response = await userGetProfile()
    const data = response.data.data || response.data
    Object.assign(profileForm, {
      id: data.id,
      username: data.username,
      display_name: data.display_name || '',
      email: data.email || '',
      department: data.department || '',
      avatar: data.avatar || '',
      is_active: data.is_active ?? true,
      create_time: data.create_time || null,
      last_login: data.last_login || null
    })
    if (data.avatar) {
      userAvatarUrl.value = data.avatar.startsWith('http') ? data.avatar : (window.location.origin + data.avatar)
    } else {
      userAvatarUrl.value = ''
    }
    localStorage.setItem('user_info', JSON.stringify({
      id: data.id,
      username: data.username,
      display_name: data.display_name,
      email: data.email,
      department: data.department,
      avatar: data.avatar,
      is_active: data.is_active
    }))
  } catch {
    const info = localStorage.getItem('user_info')
    if (info) {
      try {
        const local = JSON.parse(info)
        Object.assign(profileForm, {
          id: local.id || null,
          username: local.username || '',
          display_name: local.display_name || '',
          email: local.email || '',
          department: local.department || '',
          is_active: local.is_active ?? true,
          create_time: null,
          last_login: null
        })
      } catch { }
    }
  } finally {
    profileLoading.value = false
  }
}

const triggerAvatarUpload = () => {
  avatarInputRef.value?.click()
}

const handleAvatarChange = async (event) => {
  const file = event.target.files?.[0]
  if (!file) return

  if (!file.type.startsWith('image/')) {
    ElMessage.warning('请选择图片文件')
    return
  }

  const reader = new FileReader()
  reader.onload = (e) => {
    const previewUrl = e.target.result
    userAvatarUrl.value = previewUrl
  }
  reader.readAsDataURL(file)

  try {
    const { uploadAvatar } = await import('@/api/index.js')
    const response = await uploadAvatar(file)
    const avatarPath = response.data.avatar
    userAvatarUrl.value = window.location.origin + avatarPath
    profileForm.avatar = avatarPath
    const userInfo = JSON.parse(localStorage.getItem('user_info') || '{}')
    userInfo.avatar = avatarPath
    localStorage.setItem('user_info', JSON.stringify(userInfo))
    ElMessage.success('头像更新成功')
  } catch (error) {
    ElMessage.error('头像上传失败')
    loadProfile()
  }

  event.target.value = ''
}

const startEdit = () => {
  profileSnapshot.value = {
    display_name: profileForm.display_name,
    email: profileForm.email,
    department: profileForm.department
  }
  isEditing.value = true
}

const cancelEdit = () => {
  if (profileSnapshot.value) {
    profileForm.display_name = profileSnapshot.value.display_name
    profileForm.email = profileSnapshot.value.email
    profileForm.department = profileSnapshot.value.department
  }
  isEditing.value = false
}

const saveProfile = async () => {
  try {
    await userUpdateProfile({
      display_name: profileForm.display_name || null,
      email: profileForm.email || null,
      department: profileForm.department || null,
      avatar: profileForm.avatar || null
    })
    isEditing.value = false
    profileSnapshot.value = null
    ElMessage.success('资料更新成功')
    loadProfile()
  } catch (error) {
    const message = error.response?.data?.detail || '更新失败，请重试'
    ElMessage.error(message)
  }
}

const formatDateTime = (value) => {
  if (!value) return '-'
  try {
    const date = new Date(value)
    return date.toLocaleString('zh-CN', {
      year: 'numeric',
      month: '2-digit',
      day: '2-digit',
      hour: '2-digit',
      minute: '2-digit'
    })
  } catch {
    return value
  }
}

const handleUserCommand = async (command) => {
  if (command === 'logout') {
    try {
      await ElMessageBox.confirm('确定要退出登录吗？', '提示', {
        confirmButtonText: '退出',
        cancelButtonText: '取消',
        type: 'warning'
      })
      localStorage.removeItem('user_token')
      localStorage.removeItem('user_info')
      ElMessage.success('已退出登录')
      router.push('/login')
    } catch { }
  } else if (command === 'profile') {
    currentMenu.value = 'profile'
    loadProfile()
  }
}
</script>

<style scoped>
.user-layout {
  min-height: 100vh;
}

.sidebar {
  background: #ffffff;
  border-right: 1px solid var(--border-color);
  display: flex;
  flex-direction: column;
  position: fixed;
  height: 100vh;
  left: 0;
  top: 0;
}

.logo-section {
  display: flex;
  align-items: center;
  padding: 20px 24px 16px;
  border-bottom: 1px solid var(--border-color);
}

.logo-icon {
  width: 40px;
  height: 40px;
  border-radius: 8px;
  background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%);
  display: flex;
  align-items: center;
  justify-content: center;
  margin-right: 12px;
}

.logo-title {
  font-size: 16px;
  font-weight: 600;
  color: var(--text-primary);
}

.logo-subtitle {
  font-size: 12px;
  color: var(--text-tertiary);
}

.new-chat-btn {
  padding: 12px 16px;
}

.nav-menu {
  flex: 1;
  border: none !important;
}

.nav-menu :deep(.el-menu-item) {
  border: none !important;
  margin: 4px 12px;
  border-radius: 8px;
}

.nav-menu :deep(.el-menu-item.is-active) {
  background-color: #e8f0fe !important;
  color: var(--primary-color) !important;
}

.user-section {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 16px 24px;
  border-top: 1px solid var(--border-color);
}

.user-name {
  font-size: 14px;
  font-weight: 500;
  color: var(--text-primary);
}

.user-role {
  font-size: 12px;
  color: var(--text-tertiary);
}

.user-menu-icon {
  margin-left: auto;
  cursor: pointer;
  color: var(--text-tertiary);
  transition: color 0.2s;
}

.user-menu-icon:hover {
  color: var(--primary-color);
}

.main-content {
  margin-left: 240px;
  padding: 0;
  background: #f9fafb;
  min-height: 100vh;
  height: 100vh;
  overflow: hidden;
  display: flex;
  flex-direction: column;
}

.content-wrapper {
  max-width: 900px;
  margin: 0 auto;
  width: 100%;
  height: 100%;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

.welcome-state {
  flex: 1;
  display: flex;
  flex-direction: column;
  justify-content: center;
  padding: 48px 32px;
  overflow-y: auto;
}

.welcome-section {
  text-align: center;
  margin-bottom: 32px;
}

.welcome-logo {
  width: 80px;
  height: 80px;
  border-radius: 20px;
  background: linear-gradient(135deg, #eef2ff 0%, #f5f3ff 100%);
  display: flex;
  align-items: center;
  justify-content: center;
  margin: 0 auto 20px;
}

.welcome-title {
  font-size: 28px;
  font-weight: 600;
  color: var(--text-primary);
  margin-bottom: 8px;
}

.welcome-desc {
  font-size: 15px;
  color: var(--text-secondary);
}

.search-card {
  margin-bottom: 32px;
}

.search-bar {
  display: flex;
  gap: 12px;
}

.search-bar .el-input {
  flex: 1;
}

.search-bar .el-input :deep(.el-input__wrapper) {
  height: 48px;
  border-radius: 12px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06);
}

.search-bar .el-button {
  height: 48px;
  padding: 0 28px;
  border-radius: 12px;
}

.topics-card {
  background: transparent;
}

.topics-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
}

.topics-title {
  font-size: 16px;
  font-weight: 600;
  color: var(--text-primary);
}

.topics-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 10px;
}

.topic-btn {
  text-align: left;
  justify-content: flex-start;
  height: auto;
  min-height: 44px;
  padding: 12px 16px;
  border-radius: 12px;
  background: #ffffff;
  border: 1px solid #e5e7eb;
  font-size: 14px;
  color: var(--text-primary);
  transition: all 0.2s;
}

.topic-btn:hover {
  border-color: #6366f1;
  background: #f5f3ff;
  color: #6366f1;
}

.chat-state {
  flex: 1;
  display: flex;
  flex-direction: column;
  height: 100%;
  overflow: hidden;
}

.chat-messages {
  flex: 1;
  overflow-y: auto;
  padding: 32px 24px 16px;
  scroll-behavior: smooth;
}

.chat-message {
  margin-bottom: 24px;
}

.message-row {
  display: flex;
  gap: 12px;
  align-items: flex-start;
}

.user-row {
  flex-direction: row-reverse;
}

.assistant-row {
  flex-direction: row;
}

.user-avatar-chat {
  flex-shrink: 0;
  background: linear-gradient(135deg, #6b7280 0%, #9ca3af 100%) !important;
  color: #ffffff !important;
}

.assistant-avatar-chat {
  flex-shrink: 0;
  background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%) !important;
  color: #ffffff !important;
}

.message-content {
  max-width: 75%;
  min-width: 200px;
}

.user-content {
  background: #ffffff;
  border: 1px solid #e5e7eb;
  border-radius: 16px 4px 16px 16px;
  padding: 12px 16px;
  box-shadow: 0 1px 2px rgba(0, 0, 0, 0.04);
}

.user-content .message-text {
  font-size: 14px;
  line-height: 1.7;
  color: var(--text-primary);
  white-space: pre-wrap;
  word-break: break-word;
}

.user-content .message-time {
  text-align: right;
  margin-top: 6px;
}

.assistant-content {
  background: #ffffff;
  border: 1px solid #e5e7eb;
  border-radius: 4px 16px 16px 16px;
  padding: 16px 20px;
  box-shadow: 0 1px 2px rgba(0, 0, 0, 0.04);
}

.markdown-body {
  font-size: 14px;
  line-height: 1.75;
  color: var(--text-primary);
  word-break: break-word;
}

.markdown-body :deep(h1),
.markdown-body :deep(h2),
.markdown-body :deep(h3) {
  margin: 16px 0 8px;
  font-weight: 600;
  line-height: 1.3;
}

.markdown-body :deep(h1) {
  font-size: 20px;
}

.markdown-body :deep(h2) {
  font-size: 18px;
}

.markdown-body :deep(h3) {
  font-size: 16px;
}

.markdown-body :deep(p) {
  margin: 8px 0;
}

.markdown-body :deep(ul),
.markdown-body :deep(ol) {
  margin: 8px 0;
  padding-left: 24px;
}

.markdown-body :deep(li) {
  margin: 4px 0;
}

.markdown-body :deep(code) {
  background: #f3f4f6;
  padding: 2px 6px;
  border-radius: 4px;
  font-size: 13px;
  font-family: 'Consolas', 'Monaco', monospace;
}

.markdown-body :deep(pre) {
  background: #1f2937;
  color: #f9fafb;
  padding: 16px;
  border-radius: 8px;
  overflow-x: auto;
  margin: 12px 0;
}

.markdown-body :deep(pre code) {
  background: transparent;
  padding: 0;
  color: inherit;
}

.markdown-body :deep(blockquote) {
  border-left: 3px solid #6366f1;
  padding-left: 16px;
  margin: 12px 0;
  color: var(--text-secondary);
  background: #f9fafb;
  padding: 12px 16px;
  border-radius: 0 8px 8px 0;
}

.markdown-body :deep(strong) {
  font-weight: 600;
}

.markdown-body :deep(a) {
  color: #6366f1;
  text-decoration: none;
}

.markdown-body :deep(a:hover) {
  text-decoration: underline;
}

.markdown-body :deep(table) {
  border-collapse: collapse;
  width: 100%;
  margin: 12px 0;
}

.markdown-body :deep(th),
.markdown-body :deep(td) {
  border: 1px solid #e5e7eb;
  padding: 8px 12px;
  text-align: left;
}

.markdown-body :deep(th) {
  background: #f9fafb;
  font-weight: 600;
}

.sources-section {
  margin-top: 14px;
  padding-top: 12px;
  border-top: 1px solid #f3f4f6;
}

.sources-label {
  display: flex;
  align-items: center;
  gap: 4px;
  font-size: 12px;
  font-weight: 600;
  color: var(--text-secondary);
  margin-bottom: 8px;
}

.sources-list {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}

.source-chip {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  padding: 4px 10px;
  background: #f5f3ff;
  border: 1px solid #ede9fe;
  border-radius: 6px;
  font-size: 12px;
  line-height: 1.4;
}

.source-file {
  color: #6366f1;
  font-weight: 500;
}

.source-page {
  color: var(--text-tertiary);
  padding: 0 4px;
  border-left: 1px solid #ede9fe;
}

.source-score {
  color: #10b981;
  font-weight: 600;
}

.message-actions {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-top: 12px;
  padding-top: 10px;
  border-top: 1px solid #f3f4f6;
}

.feedback-group {
  display: flex;
  gap: 8px;
}

.feedback-group .el-button {
  transition: all 0.2s;
}

.feedback-group .el-button:hover {
  transform: scale(1.1);
}

.assistant-time {
  font-size: 11px;
  color: var(--text-tertiary);
}

.message-time {
  font-size: 11px;
  color: var(--text-tertiary);
  margin-top: 6px;
}

.loading-content {
  display: flex;
  align-items: center;
  min-height: 40px;
}

.loading-indicator {
  display: flex;
  align-items: center;
  gap: 8px;
}

.loading-text {
  font-size: 14px;
  color: var(--text-secondary);
}

.loading-dots {
  display: inline-flex;
  gap: 3px;
}

.loading-dots span {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: #6366f1;
  animation: bounce 1.4s infinite ease-in-out both;
}

.loading-dots span:nth-child(1) {
  animation-delay: -0.32s;
}

.loading-dots span:nth-child(2) {
  animation-delay: -0.16s;
}

@keyframes bounce {

  0%,
  80%,
  100% {
    transform: scale(0);
  }

  40% {
    transform: scale(1);
  }
}

.chat-input-area {
  padding: 16px 24px 24px;
  background: #f9fafb;
  border-top: 1px solid #e5e7eb;
}

.input-wrapper {
  display: flex;
  gap: 12px;
  max-width: 760px;
  margin: 0 auto;
}

.input-wrapper .el-input {
  flex: 1;
}

.input-wrapper .el-input :deep(.el-input__wrapper) {
  height: 48px;
  border-radius: 12px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06);
}

.input-wrapper .el-button {
  height: 48px;
  padding: 0 28px;
  border-radius: 12px;
}

.page-header {
  margin-bottom: 32px;
  padding: 48px 32px 0;
  flex-shrink: 0;
}

.page-header h2 {
  font-size: 24px;
  font-weight: 600;
  color: var(--text-primary);
  margin-bottom: 8px;
}

.page-header p {
  font-size: 14px;
  color: var(--text-secondary);
}

.history-loading {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 12px;
  padding: 80px 32px;
  color: var(--text-secondary);
}

.history-loading p {
  margin: 0;
  font-size: 14px;
}

.history-list,
.favorites-list {
  display: flex;
  flex-direction: column;
  gap: 16px;
  padding: 0 24px 24px 32px;
  overflow-y: auto;
  /* 默认最多显示8条：8*150px卡片高度 + 7*16px间距 + 24px底部padding */
  /* 同时不超过视口高度（减去顶部标题区约200px）防止整页滚动 */
  max-height: min(1328px, calc(100vh - 200px));
  flex: none;
  scrollbar-gutter: stable;
  /* Firefox 滚动条样式 */
  scrollbar-width: thin;
  scrollbar-color: #d1d5db transparent;
}

.history-card {
  flex-shrink: 0;
  border-radius: 12px !important;
  border: 1px solid var(--border-color) !important;
  box-shadow: 0 1px 2px rgba(0, 0, 0, 0.04) !important;
  cursor: pointer;
  transition: all 0.2s;
}

.history-card:hover {
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08) !important;
}

.history-item {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
}

.history-main {
  flex: 1;
}

.history-question {
  font-size: 14px;
  font-weight: 600;
  color: var(--text-primary);
  margin-bottom: 8px;
}

.history-answer {
  font-size: 13px;
  color: var(--text-secondary);
  line-height: 1.6;
  max-height: 48px;
  overflow: hidden;
}

.history-meta {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-top: 12px;
}

.history-time {
  font-size: 12px;
  color: var(--text-tertiary);
}

.help-card {
  margin: 0 32px;
  border-radius: 12px !important;
  border: 1px solid var(--border-color) !important;
  box-shadow: 0 1px 2px rgba(0, 0, 0, 0.04) !important;
}

.help-card h3 {
  font-size: 16px;
  font-weight: 600;
  color: var(--text-primary);
  margin-bottom: 20px;
}

.help-item h4 {
  font-size: 14px;
  font-weight: 500;
  color: var(--text-primary);
  margin-bottom: 8px;
}

.help-item p {
  font-size: 14px;
  color: var(--text-secondary);
  line-height: 1.8;
}

.help-item .high {
  color: var(--success-color);
  font-weight: 500;
}

.help-item .medium {
  color: var(--warning-color);
  font-weight: 500;
}

.help-item .low {
  color: var(--danger-color);
  font-weight: 500;
}

.profile-container {
  display: grid;
  grid-template-columns: 320px 1fr;
  gap: 20px;
  padding: 0 32px 32px;
  overflow-y: auto;
  flex: 1;
}

.profile-avatar-card {
  border-radius: 12px !important;
  border: 1px solid var(--border-color) !important;
  box-shadow: 0 1px 2px rgba(0, 0, 0, 0.04) !important;
  height: fit-content;
}

.avatar-section {
  text-align: center;
  padding: 16px 0 8px;
}

.avatar-wrapper {
  position: relative;
  display: inline-block;
  cursor: pointer;
  margin-bottom: 12px;
  border-radius: 50%;
  transition: transform 0.2s ease;
}

.avatar-wrapper:hover {
  transform: scale(1.03);
}

.avatar-wrapper:hover .avatar-upload-hint {
  opacity: 1;
}

.avatar-upload-hint {
  position: absolute;
  bottom: 0;
  left: 50%;
  transform: translateX(-50%);
  background: rgba(0, 0, 0, 0.55);
  color: #fff;
  padding: 4px 10px;
  border-radius: 0 0 50% 50%;
  font-size: 12px;
  opacity: 0;
  transition: opacity 0.2s ease;
  display: flex;
  align-items: center;
  justify-content: center;
  width: 100%;
}

.profile-avatar {
  background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%) !important;
  color: #ffffff !important;
}

.profile-name {
  font-size: 18px;
  font-weight: 600;
  color: var(--text-primary);
  margin: 0 0 4px;
}

.profile-username {
  font-size: 13px;
  color: var(--text-tertiary);
  margin: 0 0 12px;
}

.profile-stats {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 16px;
  padding: 8px 0;
}

.stat-item {
  text-align: center;
  flex: 1;
}

.stat-value {
  font-size: 20px;
  font-weight: 600;
  color: var(--primary-color);
}

.stat-label {
  font-size: 12px;
  color: var(--text-tertiary);
  margin-top: 2px;
}

.stat-divider {
  width: 1px;
  height: 32px;
  background: var(--border-color);
}

.profile-info-card {
  border-radius: 12px !important;
  border: 1px solid var(--border-color) !important;
  box-shadow: 0 1px 2px rgba(0, 0, 0, 0.04) !important;
}

.card-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.card-title {
  font-size: 16px;
  font-weight: 600;
  color: var(--text-primary);
}

.profile-form :deep(.el-form-item__label) {
  font-weight: 500;
  color: var(--text-primary);
}

.profile-form :deep(.el-input__wrapper) {
  border-radius: 8px;
}

.account-info h4 {
  font-size: 14px;
  font-weight: 600;
  color: var(--text-primary);
  margin: 0 0 16px;
}

.info-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 16px 24px;
}

.info-item {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.info-label {
  font-size: 12px;
  color: var(--text-tertiary);
}

.info-value {
  font-size: 14px;
  color: var(--text-primary);
  font-weight: 500;
}

@media (max-width: 768px) {
  .profile-container {
    grid-template-columns: 1fr;
  }
}

/* 历史记录列表滚动条 - 简洁样式 */
.history-list::-webkit-scrollbar,
.favorites-list::-webkit-scrollbar {
  width: 8px;
}

.history-list::-webkit-scrollbar-track,
.favorites-list::-webkit-scrollbar-track {
  background: transparent;
  border-radius: 4px;
}

.history-list::-webkit-scrollbar-thumb,
.favorites-list::-webkit-scrollbar-thumb {
  background: #d1d5db;
  border-radius: 4px;
  transition: background 0.2s;
}

.history-list::-webkit-scrollbar-thumb:hover,
.favorites-list::-webkit-scrollbar-thumb:hover {
  background: #9ca3af;
}
</style>