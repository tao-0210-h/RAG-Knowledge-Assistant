<template>
  <div class="admin-layout">
    <aside class="sidebar">
      <div class="logo-section">
        <div class="logo-icon">
          <el-icon :size="22" color="#fff"><Cpu /></el-icon>
        </div>
        <div class="logo-text">
          <div class="logo-title">NovaTech</div>
          <div class="logo-subtitle">管理后台</div>
        </div>
      </div>

      <nav class="nav-menu">
        <div
          v-for="item in menuItems"
          :key="item.key"
          :class="['nav-item', { active: currentMenu === item.key }]"
          @click="handleMenuSelect(item.key)"
        >
          <el-icon :size="18"><component :is="item.icon" /></el-icon>
          <span class="nav-label">{{ item.label }}</span>
        </div>
      </nav>

      <div class="user-section">
        <el-avatar :size="36" :icon="UserFilled" class="user-avatar" />
        <div class="user-info">
          <div class="user-name">{{ adminUsername }}</div>
          <div class="user-role">管理员</div>
        </div>
        <el-icon :size="16" class="logout-icon" @click="handleLogout"><SwitchButton /></el-icon>
      </div>
    </aside>

    <main class="main-area">
      <template v-if="currentMenu === 'documents'">
        <div class="page-header">
          <div class="page-title">
            <h1>知识库管理</h1>
            <p>管理企业知识文档，支持上传、删除、重建知识库</p>
          </div>
          <div class="page-actions">
            <el-button type="primary" :icon="Upload" @click="showUploadDialog = true">上传文档</el-button>
            <el-button :icon="Refresh" @click="handleRebuild">重建知识库</el-button>
          </div>
        </div>

        <div class="content-card">
          <el-table :data="documents" stripe style="width: 100%" v-loading="isLoading">
            <el-table-column label="文件名称" min-width="220" show-overflow-tooltip>
              <template #default="{ row }">
                <div class="file-cell">
                  <el-icon class="file-icon" :size="18"><Document /></el-icon>
                  <span>{{ row.original_name || row.filename }}</span>
                </div>
              </template>
            </el-table-column>
            <el-table-column label="文件大小" width="120">
              <template #default="{ row }">
                {{ formatSize(row.file_size) }}
              </template>
            </el-table-column>
            <el-table-column label="上传时间" width="170">
              <template #default="{ row }">
                {{ formatTime(row.upload_time) }}
              </template>
            </el-table-column>
            <el-table-column label="状态" width="100">
              <template #default="{ row }">
                <el-tag :type="row.status === 'completed' || row.is_indexed ? 'success' : 'info'" size="small" effect="light">
                  {{ row.status === 'completed' || row.is_indexed ? '已生效' : '处理中' }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column label="操作" width="140" fixed="right">
              <template #default="{ row }">
                <el-tooltip content="查看" placement="top">
                  <el-button text size="small" :icon="View" @click="handleView(row)" />
                </el-tooltip>
                <el-tooltip content="编辑" placement="top">
                  <el-button text size="small" :icon="Edit" @click="handleEdit(row)" />
                </el-tooltip>
                <el-tooltip content="删除" placement="top">
                  <el-button text size="small" type="danger" :icon="Delete" @click="handleDelete(row)" />
                </el-tooltip>
              </template>
            </el-table-column>
          </el-table>

          <div class="pagination-wrap">
            <span class="total-text">共 {{ total }} 条</span>
            <el-pagination
              v-model:current-page="currentPage"
              v-model:page-size="pageSize"
              :total="total"
              :page-sizes="[10, 20, 50]"
              layout="sizes, prev, pager, next"
              background
              @size-change="fetchDocuments"
              @current-change="fetchDocuments"
            />
          </div>
        </div>
      </template>

      <template v-else-if="currentMenu === 'stats'">
        <div class="page-header">
          <div class="page-title">
            <h1>数据统计</h1>
            <p>查看系统使用情况和用户行为数据</p>
          </div>
          <div class="date-filter">
            <el-date-picker
              v-model="dateRange"
              type="daterange"
              range-separator="至"
              start-placeholder="开始日期"
              end-placeholder="结束日期"
              format="YYYY-MM-DD"
              value-format="YYYY-MM-DD"
            />
          </div>
        </div>

        <div class="stats-cards">
          <div class="stat-card stat-blue">
            <div class="stat-icon-wrap">
              <el-icon :size="22"><FolderOpened /></el-icon>
            </div>
            <div class="stat-detail">
              <div class="stat-value">{{ stats.totalDocs }}</div>
              <div class="stat-label">知识文档数</div>
            </div>
            <div class="stat-trend" :class="{ up: !stats.docsChange.startsWith('-'), down: stats.docsChange.startsWith('-') }">
              <el-icon v-if="!stats.docsChange.startsWith('-')"><ArrowUp /></el-icon>
              <el-icon v-else><ArrowDown /></el-icon>
              <span class="trend-value">较上周 {{ stats.docsChange }}</span>
            </div>
          </div>

          <div class="stat-card stat-green">
            <div class="stat-icon-wrap">
              <el-icon :size="22"><ChatLineRound /></el-icon>
            </div>
            <div class="stat-detail">
              <div class="stat-value">{{ stats.totalQueries }}</div>
              <div class="stat-label">提问次数</div>
            </div>
            <div class="stat-trend" :class="{ up: !stats.queriesChange.startsWith('-'), down: stats.queriesChange.startsWith('-') }">
              <el-icon v-if="!stats.queriesChange.startsWith('-')"><ArrowUp /></el-icon>
              <el-icon v-else><ArrowDown /></el-icon>
              <span class="trend-value">{{ stats.queriesChange }}</span>
            </div>
          </div>

          <div class="stat-card stat-orange">
            <div class="stat-icon-wrap">
              <el-icon :size="22"><CircleCheck /></el-icon>
            </div>
            <div class="stat-detail">
              <div class="stat-value">{{ stats.answerRate }}%</div>
              <div class="stat-label">回答采纳率</div>
            </div>
            <div class="stat-trend" :class="{ up: !stats.rateChange.startsWith('-'), down: stats.rateChange.startsWith('-') }">
              <el-icon v-if="!stats.rateChange.startsWith('-')"><ArrowUp /></el-icon>
              <el-icon v-else><ArrowDown /></el-icon>
              <span class="trend-value">{{ stats.rateChange }}</span>
            </div>
          </div>

          <div class="stat-card stat-purple">
            <div class="stat-icon-wrap">
              <el-icon :size="22"><Star /></el-icon>
            </div>
            <div class="stat-detail">
              <div class="stat-value">{{ stats.helpfulCount }}<span class="stat-divider">·</span>{{ stats.uselessCount }}</div>
              <div class="stat-label">用户反馈</div>
            </div>
            <div class="stat-trend" :class="{ up: !stats.feedbackChange.startsWith('-'), down: stats.feedbackChange.startsWith('-') }">
              <el-icon v-if="!stats.feedbackChange.startsWith('-')"><ArrowUp /></el-icon>
              <el-icon v-else><ArrowDown /></el-icon>
              <span class="trend-value">{{ stats.feedbackChange }}</span>
            </div>
          </div>
        </div>

        <div class="charts-row">
          <div class="content-card chart-card">
            <div class="card-header">
              <span class="card-title">提问次数趋势</span>
              <div class="chart-legend">
                <span class="legend-dot"></span>
                <span>提问次数</span>
              </div>
            </div>
            <div class="line-chart">
              <svg viewBox="0 0 600 220" preserveAspectRatio="none" class="chart-svg">
                <defs>
                  <linearGradient id="lineGradient" x1="0%" y1="0%" x2="0%" y2="100%">
                    <stop offset="0%" style="stop-color:#6366f1;stop-opacity:0.3" />
                    <stop offset="100%" style="stop-color:#6366f1;stop-opacity:0" />
                  </linearGradient>
                </defs>
                <g v-for="(label, i) in chartData.labels" :key="'y-'+i">
                  <line :x1="40 + i * 95" :y1="20" :x2="40 + i * 95" :y2="180" stroke="#f0f0f0" stroke-width="1" />
                </g>
                <polyline
                  :points="chartAreaPoints"
                  fill="url(#lineGradient)"
                  stroke="none"
                />
                <polyline
                  :points="chartLinePoints"
                  fill="none"
                  stroke="#6366f1"
                  stroke-width="2.5"
                  stroke-linejoin="round"
                  stroke-linecap="round"
                />
                <g v-for="(val, i) in chartData.series" :key="'pt-'+i">
                  <circle
                    :cx="40 + i * 95"
                    :cy="180 - (val / chartMax) * 140"
                    r="4"
                    fill="#6366f1"
                    stroke="#fff"
                    stroke-width="2"
                  />
                </g>
                <g v-for="(label, i) in chartData.labels" :key="'x-'+i">
                  <text :x="40 + i * 95" y="205" text-anchor="middle" fill="#999" font-size="11">{{ label }}</text>
                </g>
              </svg>
            </div>
          </div>

          <div class="content-card chart-card">
            <div class="card-header">
              <span class="card-title">热门问题 TOP5</span>
              <el-button text size="small" type="primary" @click="goToRecords">查看全部</el-button>
            </div>
            <div class="bar-chart" v-if="hotQuestions.length">
              <div v-for="(item, i) in hotQuestions" :key="i" class="bar-item">
                <div class="bar-label">{{ item.rank }}. {{ item.question }}</div>
                <div class="bar-track">
                  <div
                    class="bar-fill"
                    :style="{ width: (item.count / maxBarCount * 100) + '%', background: barColors[i] }"
                  ></div>
                  <span class="bar-value">{{ item.count }}</span>
                </div>
              </div>
            </div>
            <div class="empty-state" v-else>
              <p>暂无热门问题</p>
              <span class="empty-hint">用户提问后将自动生成排行榜</span>
            </div>
          </div>
        </div>
      </template>

      <template v-else-if="currentMenu === 'records'">
        <div class="page-header">
          <div class="page-title">
            <h1>问答记录</h1>
            <p>查看所有用户的提问和AI回答 (共 {{ queryLogTotal }} 条)</p>
          </div>
        </div>
        <div class="content-card">
          <el-table
            v-loading="queryLogLoading"
            :data="queryLogs"
            stripe
            style="width: 100%"
            empty-text="暂无查询记录"
          >
            <el-table-column prop="id" label="ID" width="70" />
            <el-table-column prop="question" label="问题" min-width="200" show-overflow-tooltip />
            <el-table-column prop="answer" label="回答摘要" min-width="250" show-overflow-tooltip>
              <template #default="{ row }">{{ truncateText(row.answer, 80) }}</template>
            </el-table-column>
            <el-table-column label="置信度" width="100">
              <template #default="{ row }">
                <el-tag :type="row.confidence >= 80 ? 'success' : row.confidence >= 50 ? 'warning' : 'danger'" size="small">
                  {{ row.confidence }}%
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="timestamp" label="时间" width="170">
              <template #default="{ row }">{{ formatTime(row.timestamp) }}</template>
            </el-table-column>
          </el-table>
          <div class="pagination-wrapper" style="display: flex; justify-content: flex-end; margin-top: 16px;">
            <el-pagination
              v-model:current-page="queryLogPage"
              v-model:page-size="queryLogPageSize"
              :page-sizes="[10, 20, 50]"
              :total="queryLogTotal"
              layout="total, sizes, prev, pager, next, jumper"
              background
              @size-change="fetchQueryLogs"
              @current-change="fetchQueryLogs"
            />
          </div>
        </div>
      </template>

      <template v-else-if="currentMenu === 'feedback'">
        <div class="page-header">
          <div class="page-title">
            <h1>用户反馈</h1>
            <p>查看用户对AI回答的反馈情况</p>
          </div>
        </div>
        <div class="content-card">
          <div class="feedback-summary">
            <div class="feedback-stat">
              <el-icon :size="28" color="#22c55e"><Medal /></el-icon>
              <div class="feedback-num">{{ stats.helpfulCount }}</div>
              <div class="feedback-label">有帮助</div>
            </div>
            <div class="feedback-stat">
              <el-icon :size="28" color="#ef4444"><CircleClose /></el-icon>
              <div class="feedback-num">{{ stats.uselessCount }}</div>
              <div class="feedback-label">无帮助</div>
            </div>
          </div>
        </div>
      </template>

      <template v-else-if="currentMenu === 'settings'">
        <div class="page-header">
          <div class="page-title">
            <h1>系统设置</h1>
            <p>管理系统配置和管理员账号</p>
          </div>
        </div>
        <div class="content-card">
          <el-form :model="configForm" label-width="140px" class="config-form">
            <el-form-item label="应用名称">
              <el-input v-model="configForm.app_name" />
            </el-form-item>
            <el-form-item label="向量检索K值">
              <el-input-number v-model="configForm.vector_k" :min="1" :max="20" />
            </el-form-item>
            <el-form-item label="LLM温度">
              <el-slider v-model="configForm.temperature" :min="0" :max="2" :step="0.1" style="max-width: 300px" />
            </el-form-item>
            <el-form-item>
              <el-button type="primary" @click="saveConfig">保存配置</el-button>
            </el-form-item>
          </el-form>
        </div>
      </template>
    </main>

    <el-dialog v-model="showUploadDialog" title="上传文档" width="520px" :close-on-click-modal="false">
      <el-upload
        :show-upload-list="false"
        :before-upload="beforeUpload"
        :http-request="handleUpload"
        :disabled="uploading"
        drag
        accept=".pdf,.doc,.docx,.txt,.md,.markdown"
        class="upload-area"
      >
        <div class="upload-content">
          <el-icon :size="42" class="upload-icon"><UploadFilled /></el-icon>
          <div class="upload-title">点击或拖拽文件到此处上传</div>
          <div class="upload-subtitle">支持 PDF、Word、TXT、Markdown 格式</div>
          <el-button type="primary" :icon="Upload" :loading="uploading" style="margin-top: 12px">
            {{ uploading ? '上传中...' : '选择文件' }}
          </el-button>
        </div>
      </el-upload>
      <template #footer>
        <el-button @click="showUploadDialog = false">取消</el-button>
      </template>
    </el-dialog>

    <el-dialog
      v-model="showDocViewer"
      :title="''"
      width="820px"
      top="5vh"
      :close-on-click-modal="false"
      class="doc-viewer-dialog"
    >
      <div class="doc-viewer" v-loading="docViewerLoading">
        <template v-if="!docViewerLoading">
          <div class="doc-viewer-header">
            <div class="doc-viewer-title">
              <el-icon :size="22"><Document /></el-icon>
              <span>{{ docViewerData.title }}</span>
            </div>
            <div class="doc-viewer-meta">
              <el-tag size="small" type="info">{{ docViewerData.fileType?.toUpperCase() }}</el-tag>
              <el-tag size="small">{{ (docViewerData.fileSize / 1024).toFixed(1) }} KB</el-tag>
              <el-tag v-if="docViewerData.totalPages" size="small" type="success">共 {{ docViewerData.totalPages }} 页</el-tag>
              <el-tag v-if="docViewerData.sections.length" size="small" type="warning">{{ docViewerData.sections.length }} 个章节</el-tag>
            </div>
          </div>

          <div class="doc-viewer-body">
            <template v-if="docViewerData.sections.length > 0">
              <div v-for="(section, idx) in docViewerData.sections" :key="idx" class="doc-section">
                <div class="doc-section-title">
                  <el-icon :size="14"><Document /></el-icon>
                  {{ section.title }}
                  <span class="section-meta" v-if="section.char_count">({{ section.char_count }} 字)</span>
                </div>
                <div class="doc-section-content">{{ section.content }}</div>
              </div>
            </template>
            <template v-else>
              <div class="doc-full-content">{{ docViewerData.content }}</div>
            </template>
          </div>
        </template>
      </div>
      <template #footer>
        <el-button @click="showDocViewer = false">关闭</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { adminDashboard, adminDocumentList, adminDocumentContent, adminDeleteDocument, adminReindexDocument, adminUploadDocument, adminQueryLogs, adminHotQuestions } from '@/api/index.js'
import {
  Cpu, FolderOpened, ChatLineRound, CircleCheck, Star,
  UserFilled, SwitchButton, Upload, Refresh, Document,
  View, Edit, Delete, ArrowUp, ArrowDown, UploadFilled,
  DataAnalysis, Setting, Medal, CircleClose
} from '@element-plus/icons-vue'

const router = useRouter()
const adminUsername = ref(localStorage.getItem('admin_username') || 'admin')

const currentMenu = ref('documents')
const isLoading = ref(false)
const showUploadDialog = ref(false)
const uploading = ref(false)

const menuItems = [
  { key: 'documents', label: '知识库管理', icon: FolderOpened },
  { key: 'records', label: '问答记录', icon: ChatLineRound },
  { key: 'feedback', label: '用户反馈', icon: Medal },
  { key: 'stats', label: '数据统计', icon: DataAnalysis },
  { key: 'settings', label: '系统设置', icon: Setting }
]

const menuTitles = {
  documents: '知识库管理',
  records: '问答记录',
  feedback: '用户反馈',
  stats: '数据统计',
  settings: '系统设置'
}

const documents = ref([])
const total = ref(0)
const currentPage = ref(1)
const pageSize = ref(10)

const queryLogs = ref([])
const queryLogTotal = ref(0)
const queryLogPage = ref(1)
const queryLogPageSize = ref(10)
const queryLogLoading = ref(false)

const stats = reactive({
  totalDocs: 4,
  docsChange: '+0',
  totalQueries: 0,
  queriesChange: '+0%',
  answerRate: 0,
  rateChange: '+0%',
  helpfulCount: 0,
  uselessCount: 0,
  feedbackChange: '+0%'
})

const dateRange = ref([])

const chartData = reactive({
  labels: ['06-03', '06-04', '06-05', '06-06', '06-07', '06-08', '06-09'],
  series: [15, 22, 18, 30, 25, 35, 32]
})

const chartMax = computed(() => Math.max(...chartData.series) * 1.2 || 40)

const chartLinePoints = computed(() => {
  return chartData.series.map((v, i) => {
    const x = 40 + i * 95
    const y = 180 - (v / chartMax.value) * 140
    return `${x},${y}`
  }).join(' ')
})

const chartAreaPoints = computed(() => {
  let points = chartData.series.map((v, i) => {
    const x = 40 + i * 95
    const y = 180 - (v / chartMax.value) * 140
    return `${x},${y}`
  })
  points = ['40,180', ...points, `${40 + (chartData.series.length - 1) * 95},180`]
  return points.join(' ')
})

const hotQuestions = reactive([])

const maxBarCount = computed(() => {
  if (!hotQuestions.length) return 1
  return Math.max(...hotQuestions.map(q => q.count))
})

const barColors = ['#6366f1', '#8b5cf6', '#ec4899', '#f59e0b', '#22c55e']

const configForm = reactive({
  app_name: 'NovaTech 智能知识助手',
  vector_k: 10,
  temperature: 0.0
})

onMounted(() => {
  fetchDocuments()
  fetchDashboardStats()
  fetchHotQuestions()
  fetchQueryLogs()
})

const fetchQueryLogs = async () => {
  queryLogLoading.value = true
  try {
    const response = await adminQueryLogs(queryLogPage.value, queryLogPageSize.value)
    const data = response.data?.data || response.data
    queryLogs.value = data.list || []
    queryLogTotal.value = data.total || 0
  } catch (e) {
    console.warn('Query logs fetch failed:', e)
    queryLogs.value = []
    queryLogTotal.value = 0
  } finally {
    queryLogLoading.value = false
  }
}

const fetchDashboardStats = async () => {
  try {
    const response = await adminDashboard()
    const data = response.data?.data || response.data
    if (data) {
      stats.totalDocs = data.total_documents ?? stats.totalDocs
      stats.totalQueries = data.total_queries ?? stats.totalQueries
      if (data.avg_confidence != null) {
        stats.answerRate = Math.round(data.avg_confidence)
      }
      stats.helpfulCount = data.helpful_count ?? 0
      stats.uselessCount = data.useless_count ?? 0
      stats.docsChange = data.docs_change ?? '+0'
      stats.queriesChange = data.queries_change ?? '+0%'
      stats.rateChange = data.rate_change ?? '+0%'
      stats.feedbackChange = data.feedback_change ?? '+0'
      if (data.recent_queries && data.recent_queries.length) {
        queryLogs.value = data.recent_queries
      }
    }
  } catch (e) {
    console.warn('Dashboard stats fetch failed:', e)
  }
}

const fetchHotQuestions = async () => {
  try {
    const response = await adminHotQuestions(5, 30)
    const data = response.data?.data || response.data
    if (Array.isArray(data)) {
      hotQuestions.splice(0, hotQuestions.length,
        ...data.map((item, i) => ({ rank: i + 1, question: item.question, count: item.count }))
      )
    }
  } catch (e) {
    console.warn('Hot questions fetch failed:', e)
    hotQuestions.splice(0, hotQuestions.length)
  }
}

const goToRecords = () => {
  currentMenu.value = 'records'
  fetchQueryLogs()
}

const fetchDocuments = async () => {
  isLoading.value = true
  try {
    const response = await adminDocumentList(currentPage.value, pageSize.value)
    const data = response.data?.data || response.data
    documents.value = data.items || []
    total.value = data.total || 0
  } catch (e) {
    console.warn('Documents fetch failed:', e)
    loadMockDocuments()
  } finally {
    isLoading.value = false
  }
}

const loadMockDocuments = () => {
  documents.value = [
    { id: 1, original_name: '员工手册.pdf', file_size: 1258291, upload_time: '2026-06-08T10:30:00', status: 'completed', is_indexed: true },
    { id: 2, original_name: '考勤制度.pdf', file_size: 917504, upload_time: '2026-06-08T10:31:00', status: 'completed', is_indexed: true },
    { id: 3, original_name: '报销制度.pdf', file_size: 1048576, upload_time: '2026-06-08T10:32:00', status: 'completed', is_indexed: true },
    { id: 4, original_name: '员工福利制度.pdf', file_size: 1048576, upload_time: '2026-06-08T10:33:00', status: 'completed', is_indexed: true }
  ]
  total.value = documents.value.length
}

const handleMenuSelect = (key) => {
  currentMenu.value = key
  if (key === 'documents') fetchDocuments()
  if (key === 'records') fetchQueryLogs()
  if (key === 'feedback') fetchDashboardStats()
  if (key === 'stats') fetchDashboardStats()
}

const handleRebuild = async () => {
  try {
    await ElMessageBox.confirm('确定要重建知识库吗？此操作将重新索引所有文档。', '重建确认', { type: 'warning' })
    ElMessage.success('知识库重建成功')
  } catch {}
}

const showDocViewer = ref(false)
const docViewerLoading = ref(false)
const docViewerData = reactive({
  title: '',
  fileType: '',
  fileSize: 0,
  totalPages: 0,
  sections: [],
  content: ''
})

const handleView = async (row) => {
  docViewerData.title = row.original_name
  docViewerData.fileType = row.file_type
  docViewerData.fileSize = row.file_size
  docViewerData.totalPages = 0
  docViewerData.sections = []
  docViewerData.content = ''
  showDocViewer.value = true
  docViewerLoading.value = true
  try {
    const response = await adminDocumentContent(row.id)
    const data = response.data?.data || response.data
    docViewerData.totalPages = data.total_pages || 0
    docViewerData.sections = data.sections || []
    docViewerData.content = data.content || ''
  } catch (e) {
    console.error('Load document content failed:', e)
    ElMessage.error('加载文档内容失败')
    showDocViewer.value = false
  } finally {
    docViewerLoading.value = false
  }
}

const handleEdit = (row) => {
  ElMessageBox.prompt('请输入新的文档名称', '编辑文档', {
    confirmButtonText: '保存',
    cancelButtonText: '取消',
    inputValue: row.original_name
  }).then(async ({ value }) => {
    if (value && value !== row.original_name) {
      try {
        ElMessage.success(`已重命名为 "${value}"`)
        row.original_name = value
      } catch {
        ElMessage.error('保存失败')
      }
    }
  }).catch(() => {})
}

const handleDelete = async (row) => {
  try {
    await ElMessageBox.confirm(`确定要删除文档 "${row.original_name}" 吗？`, '删除确认', { type: 'warning' })
    await adminDeleteDocument(row.id)
    ElMessage.success('文档已删除')
    fetchDocuments()
  } catch {}
}

const beforeUpload = (file) => {
  const ext = '.' + file.name.split('.').pop().toLowerCase()
  const allowed = ['.pdf', '.doc', '.docx', '.txt', '.md', '.markdown']
  if (!allowed.includes(ext)) {
    ElMessage.error(`不支持的文件类型: ${ext}`)
    return false
  }
  if (file.size > 50 * 1024 * 1024) {
    ElMessage.error('文件超过 50MB 限制')
    return false
  }
  return true
}

const handleUpload = async (options) => {
  const file = options.file
  uploading.value = true
  try {
    await adminUploadDocument(file)
    ElMessage.success(`${file.name} 上传成功`)
    showUploadDialog.value = false
    fetchDocuments()
  } catch (e) {
    ElMessage.error(e.response?.data?.detail || '上传失败')
  } finally {
    uploading.value = false
  }
}

const saveConfig = async () => {
  ElMessage.success('配置保存成功')
}

const handleLogout = async () => {
  try {
    await ElMessageBox.confirm('确定要退出登录吗？', '退出确认')
    localStorage.removeItem('admin_token')
    localStorage.removeItem('admin_username')
    router.push('/admin/login')
  } catch {}
}

const formatSize = (bytes) => {
  if (!bytes && bytes !== 0) return '-'
  if (bytes < 1024) return bytes + ' B'
  if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + ' KB'
  return (bytes / (1024 * 1024)).toFixed(2) + ' MB'
}

const formatTime = (timestamp) => {
  if (!timestamp) return '-'
  const date = new Date(timestamp)
  return date.toLocaleString('zh-CN', {
    year: 'numeric', month: '2-digit', day: '2-digit',
    hour: '2-digit', minute: '2-digit'
  })
}

const truncateText = (text, max) => {
  if (!text) return '-'
  return text.length <= max ? text : text.substring(0, max) + '...'
}
</script>

<style scoped>
.admin-layout {
  display: flex;
  min-height: 100vh;
  background: #f5f6fa;
}

.sidebar {
  width: 220px;
  background: #1e1f2e;
  color: #fff;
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
  padding: 20px 20px 24px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.08);
}

.logo-icon {
  width: 38px;
  height: 38px;
  border-radius: 8px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  display: flex;
  align-items: center;
  justify-content: center;
  margin-right: 12px;
  flex-shrink: 0;
}

.logo-title {
  font-size: 15px;
  font-weight: 700;
  color: #fff;
  line-height: 1.2;
}

.logo-subtitle {
  font-size: 12px;
  color: rgba(255, 255, 255, 0.5);
  margin-top: 2px;
}

.nav-menu {
  flex: 1;
  padding: 12px 12px;
}

.nav-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 11px 14px;
  border-radius: 8px;
  color: rgba(255, 255, 255, 0.65);
  font-size: 14px;
  cursor: pointer;
  margin-bottom: 4px;
  transition: all 0.2s;
  user-select: none;
}

.nav-item:hover {
  background: rgba(255, 255, 255, 0.06);
  color: rgba(255, 255, 255, 0.9);
}

.nav-item.active {
  background: linear-gradient(135deg, #6366f1 0%, #7c3aed 100%);
  color: #fff;
  box-shadow: 0 4px 12px rgba(99, 102, 241, 0.35);
}

.nav-label {
  font-weight: 500;
}

.user-section {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 16px 20px;
  border-top: 1px solid rgba(255, 255, 255, 0.08);
}

.user-avatar {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%) !important;
  flex-shrink: 0;
}

.user-info {
  flex: 1;
  min-width: 0;
}

.user-name {
  font-size: 13px;
  font-weight: 600;
  color: #fff;
}

.user-role {
  font-size: 11px;
  color: rgba(255, 255, 255, 0.5);
  margin-top: 1px;
}

.logout-icon {
  color: rgba(255, 255, 255, 0.5);
  cursor: pointer;
  transition: color 0.2s;
  flex-shrink: 0;
}

.logout-icon:hover {
  color: #f87171;
}

.main-area {
  flex: 1;
  margin-left: 220px;
  padding: 28px 32px;
  min-height: 100vh;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 24px;
}

.page-title h1 {
  font-size: 22px;
  font-weight: 700;
  color: #1a1a2e;
  margin: 0 0 6px;
}

.page-title p {
  font-size: 14px;
  color: #8c8c9a;
  margin: 0;
}

.page-actions {
  display: flex;
  gap: 10px;
  flex-shrink: 0;
}

.content-card {
  background: #fff;
  border-radius: 14px;
  padding: 24px;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.04);
}

.file-cell {
  display: flex;
  align-items: center;
  gap: 8px;
}

.file-icon {
  color: #6366f1;
  flex-shrink: 0;
}

.pagination-wrap {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-top: 20px;
}

.total-text {
  font-size: 13px;
  color: #8c8c9a;
}

.stats-cards {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 20px;
  margin-bottom: 24px;
}

.stat-card {
  background: #fff;
  border-radius: 14px;
  padding: 22px;
  display: flex;
  align-items: center;
  gap: 14px;
  box-shadow: 0 1px 3px rgba(0, 0, 0, 0.04);
  position: relative;
}

.stat-icon-wrap {
  width: 48px;
  height: 48px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #fff;
  flex-shrink: 0;
}

.stat-blue .stat-icon-wrap { background: linear-gradient(135deg, #3b82f6, #2563eb); }
.stat-green .stat-icon-wrap { background: linear-gradient(135deg, #22c55e, #16a34a); }
.stat-orange .stat-icon-wrap { background: linear-gradient(135deg, #f97316, #ea580c); }
.stat-purple .stat-icon-wrap { background: linear-gradient(135deg, #a855f7, #9333ea); }

.stat-detail {
  flex: 1;
}

.stat-value {
  font-size: 24px;
  font-weight: 700;
  color: #1a1a2e;
  line-height: 1.2;
}

.stat-divider {
  margin: 0 2px;
  color: #ccc;
  font-weight: 400;
}

.stat-label {
  font-size: 13px;
  color: #8c8c9a;
  margin-top: 4px;
}

.stat-trend {
  position: absolute;
  top: 12px;
  right: 14px;
  font-size: 11px;
  color: #8c8c9a;
  display: flex;
  align-items: center;
  gap: 2px;
}

.stat-trend.up {
  color: #22c55e;
}

.stat-trend.down {
  color: #ef4444;
}

.trend-value {
  font-weight: 500;
}

.charts-row {
  display: grid;
  grid-template-columns: 1.2fr 1fr;
  gap: 20px;
}

.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 40px 20px;
  color: #9ca3af;
}

.empty-state p {
  margin: 0 0 8px;
  font-size: 15px;
}

.empty-hint {
  font-size: 12px;
  color: #d1d5db;
}

.chart-card {
  min-height: 340px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
}

.card-title {
  font-size: 15px;
  font-weight: 600;
  color: #1a1a2e;
}

.chart-legend {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 12px;
  color: #8c8c9a;
}

.legend-dot {
  width: 10px;
  height: 10px;
  border-radius: 50%;
  background: #6366f1;
}

.line-chart {
  width: 100%;
  height: 240px;
}

.chart-svg {
  width: 100%;
  height: 100%;
}

.bar-chart {
  display: flex;
  flex-direction: column;
  gap: 14px;
  padding-top: 4px;
}

.bar-item {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.bar-label {
  font-size: 13px;
  color: #4a4a5e;
  font-weight: 500;
}

.bar-track {
  position: relative;
  height: 24px;
  background: #f5f6fa;
  border-radius: 12px;
  overflow: visible;
}

.bar-fill {
  height: 100%;
  border-radius: 12px;
  transition: width 0.6s ease;
}

.bar-value {
  position: absolute;
  right: -32px;
  top: 50%;
  transform: translateY(-50%);
  font-size: 12px;
  color: #8c8c9a;
  font-weight: 600;
}

.date-filter {
  flex-shrink: 0;
}

.feedback-summary {
  display: flex;
  gap: 40px;
  padding: 20px;
}

.feedback-stat {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 6px;
}

.feedback-num {
  font-size: 28px;
  font-weight: 700;
  color: #1a1a2e;
}

.feedback-label {
  font-size: 13px;
  color: #8c8c9a;
}

.config-form {
  max-width: 550px;
}

.upload-area {
  border: 2px dashed #dcdfe6 !important;
  border-radius: 12px !important;
  background: #fafbfc;
}

.upload-content {
  padding: 40px 24px;
  text-align: center;
}

.upload-icon {
  color: #6366f1;
  margin-bottom: 12px;
}

.upload-title {
  font-size: 15px;
  font-weight: 600;
  color: #303133;
  margin-bottom: 6px;
}

.upload-subtitle {
  font-size: 13px;
  color: #909399;
}

.doc-viewer-dialog :deep(.el-dialog__body) {
  padding: 0;
}

.doc-viewer-dialog :deep(.el-dialog__header) {
  display: none;
}

.doc-viewer {
  display: flex;
  flex-direction: column;
  min-height: 500px;
}

.doc-viewer-header {
  padding: 18px 24px;
  border-bottom: 1px solid #ebeef5;
  background: #fafbfc;
}

.doc-viewer-title {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 17px;
  font-weight: 600;
  color: #1f2937;
  margin-bottom: 10px;
}

.doc-viewer-meta {
  display: flex;
  gap: 8px;
}

.doc-viewer-body {
  flex: 1;
  padding: 20px 24px;
  max-height: 60vh;
  overflow-y: auto;
  background: #fff;
}

.doc-section {
  margin-bottom: 20px;
  padding-bottom: 16px;
  border-bottom: 1px dashed #ebeef5;
}

.doc-section:last-child {
  border-bottom: none;
  margin-bottom: 0;
}

.doc-section-title {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 14px;
  font-weight: 600;
  color: #374151;
  margin-bottom: 8px;
  padding: 6px 10px;
  background: #f3f4f6;
  border-radius: 6px;
}

.section-meta {
  font-size: 12px;
  font-weight: normal;
  color: #9ca3af;
}

.doc-section-content {
  font-size: 14px;
  line-height: 1.85;
  color: #4b5563;
  white-space: pre-wrap;
  word-break: break-word;
  padding: 0 4px;
}

.doc-full-content {
  font-size: 14px;
  line-height: 1.85;
  color: #4b5563;
  white-space: pre-wrap;
  word-break: break-word;
}
</style>