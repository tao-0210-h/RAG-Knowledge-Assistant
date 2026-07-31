<template>
  <div class="eval-management">
    <div class="eval-stats-row">
      <el-card class="stat-card" shadow="hover">
        <div class="stat-item">
          <div class="stat-icon" style="background: #667eea">
            <el-icon :size="22" color="#ffffff"><Tickets /></el-icon>
          </div>
          <div class="stat-info">
            <div class="stat-value">{{ questionCount }}</div>
            <div class="stat-label">评测题库</div>
          </div>
        </div>
      </el-card>
      <el-card class="stat-card" shadow="hover">
        <div class="stat-item">
          <div class="stat-icon" style="background: #43e97b">
            <el-icon :size="22" color="#ffffff"><Promotion /></el-icon>
          </div>
          <div class="stat-info">
            <div class="stat-value">{{ stats.total_runs || 0 }}</div>
            <div class="stat-label">执行次数</div>
          </div>
        </div>
      </el-card>
      <el-card class="stat-card" shadow="hover">
        <div class="stat-item">
          <div class="stat-icon" style="background: #f5576c">
            <el-icon :size="22" color="#ffffff"><DataLine /></el-icon>
          </div>
          <div class="stat-info">
            <div class="stat-value">{{ ((stats.avg_hit_rate || 0) * 100).toFixed(1) }}%</div>
            <div class="stat-label">平均命中率</div>
          </div>
        </div>
      </el-card>
      <el-card class="stat-card" shadow="hover">
        <div class="stat-item">
          <div class="stat-icon" style="background: #4facfe">
            <el-icon :size="22" color="#ffffff"><Timer /></el-icon>
          </div>
          <div class="stat-info">
            <div class="stat-value">{{ Math.round(stats.avg_duration_ms || 0) }}</div>
            <div class="stat-label">平均耗时(ms)</div>
          </div>
        </div>
      </el-card>
    </div>

    <el-card class="section-card" shadow="never">
      <template #header>
        <div class="section-header">
          <span class="section-title">评测题库</span>
          <div class="header-actions">
            <el-button type="primary" :icon="Plus" @click="openCreateDialog">创建问题</el-button>
            <el-button type="success" :icon="Promotion" :loading="running" @click="runAll">全部执行</el-button>
          </div>
        </div>
      </template>

      <div class="filter-bar">
        <el-input v-model="questionSearch" placeholder="搜索问题..." size="small" clearable style="width: 200px" />
        <el-select v-model="filterCategory" placeholder="分类" size="small" style="width: 140px" clearable>
          <el-option v-for="c in categoryOptions" :key="c" :label="c" :value="c" />
        </el-select>
        <el-select v-model="filterDifficulty" placeholder="难度" size="small" style="width: 120px" clearable>
          <el-option label="简单" value="easy" />
          <el-option label="中等" value="medium" />
          <el-option label="困难" value="hard" />
        </el-select>
      </div>

      <el-table :data="filteredQuestions" stripe style="width: 100%" v-loading="questionsLoading">
        <el-table-column type="index" width="60" label="序号" />
        <el-table-column prop="question" label="问题" min-width="250" show-overflow-tooltip />
        <el-table-column label="预期来源" min-width="200">
          <template #default="{ row }">
            <el-tag v-if="row.expected_sources" size="small" type="info">
              {{ row.expected_sources?.replace(/[\\[\\]"]/g, '').substring(0, 60) }}
            </el-tag>
            <span v-else class="text-muted">-</span>
          </template>
        </el-table-column>
        <el-table-column label="分类" width="100">
          <template #default="{ row }">
            <el-tag v-if="row.category" size="small">{{ row.category }}</el-tag>
            <span v-else class="text-muted">-</span>
          </template>
        </el-table-column>
        <el-table-column label="难度" width="80">
          <template #default="{ row }">
            <el-tag :type="row.difficulty === 'hard' ? 'danger' : row.difficulty === 'medium' ? 'warning' : 'success'" size="small">
              {{ difficultyText(row.difficulty) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="220" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" size="small" link @click="runSingle(row.id)">执行</el-button>
            <el-button type="warning" size="small" link @click="openEditDialog(row)">编辑</el-button>
            <el-button type="danger" size="small" link @click="deleteQuestion(row.id)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>

      <div class="pagination-container" v-if="questionTotal > questionPageSize">
        <el-pagination
          v-model:current-page="questionPage"
          :page-size="questionPageSize"
          :total="questionTotal"
          layout="prev, pager, next, total"
          @current-change="fetchQuestions"
        />
      </div>
    </el-card>

    <el-card class="section-card" shadow="never">
      <template #header>
        <div class="section-header">
          <span class="section-title">评测结果</span>
          <el-button size="small" @click="fetchRuns" :icon="Refresh">刷新</el-button>
        </div>
      </template>

      <el-table :data="runList" stripe style="width: 100%" v-loading="runsLoading">
        <el-table-column type="index" width="60" label="序号" />
        <el-table-column prop="question" label="问题" min-width="200" show-overflow-tooltip />
        <el-table-column label="回答摘要" min-width="200" show-overflow-tooltip>
          <template #default="{ row }">
            {{ truncateText(row.answer, 80) }}
          </template>
        </el-table-column>
        <el-table-column label="命中率" width="120">
          <template #default="{ row }">
            <el-progress
              :percentage="Math.round((row.hit_rate || 0) * 100)"
              :color="hitRateColor(row.hit_rate)"
              :stroke-width="10"
              style="width: 100px"
            />
          </template>
        </el-table-column>
        <el-table-column prop="duration_ms" label="耗时(ms)" width="100" />
        <el-table-column label="时间" width="160">
          <template #default="{ row }">
            {{ formatTime(row.create_time) }}
          </template>
        </el-table-column>
      </el-table>

      <div class="pagination-container" v-if="runTotal > runPageSize">
        <el-pagination
          v-model:current-page="runPage"
          :page-size="runPageSize"
          :total="runTotal"
          layout="prev, pager, next, total"
          @current-change="fetchRuns"
        />
      </div>
    </el-card>

    <el-dialog v-model="dialogVisible" :title="isEditing ? '编辑评测问题' : '创建评测问题'" width="560px">
      <el-form :model="formData" label-width="100px">
        <el-form-item label="问题内容" required>
          <el-input v-model="formData.question" type="textarea" :rows="3" placeholder="输入需要评测的问题" />
        </el-form-item>
        <el-form-item label="预期来源">
          <el-input v-model="formData.expected_sources" type="textarea" :rows="2"
            placeholder='JSON数组格式，如: ["员工手册.pdf","制度.pdf"]' />
        </el-form-item>
        <el-form-item label="分类">
          <el-input v-model="formData.category" placeholder="如：HR、技术、行政" />
        </el-form-item>
        <el-form-item label="难度">
          <el-select v-model="formData.difficulty" style="width: 100%">
            <el-option label="简单" value="easy" />
            <el-option label="中等" value="medium" />
            <el-option label="困难" value="hard" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submitForm">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import {
  adminEvalQuestionList, adminEvalCreateQuestion, adminEvalUpdateQuestion,
  adminEvalDeleteQuestion, adminEvalRunSingle, adminEvalRunAll,
  adminEvalRunList, adminEvalStats
} from '@/api/index.js'
import {
  Plus, Promotion, Tickets, DataLine, Timer, Refresh
} from '@element-plus/icons-vue'

const questionsLoading = ref(false)
const runsLoading = ref(false)
const running = ref(false)

const questionPage = ref(1)
const questionPageSize = 20
const questionTotal = ref(0)
const questionList = ref([])

const runPage = ref(1)
const runPageSize = 20
const runTotal = ref(0)
const runList = ref([])

const stats = ref({})
const questionCount = ref(0)

const questionSearch = ref('')
const filterCategory = ref('')
const filterDifficulty = ref('')

const categoryOptions = computed(() => {
  const set = new Set()
  questionList.value.forEach(q => { if (q.category) set.add(q.category) })
  return Array.from(set)
})

const filteredQuestions = computed(() => {
  let result = questionList.value
  if (questionSearch.value) {
    result = result.filter(q => q.question?.includes(questionSearch.value))
  }
  if (filterCategory.value) {
    result = result.filter(q => q.category === filterCategory.value)
  }
  if (filterDifficulty.value) {
    result = result.filter(q => q.difficulty === filterDifficulty.value)
  }
  return result
})

const dialogVisible = ref(false)
const isEditing = ref(false)
const editingId = ref(null)
const formData = ref({
  question: '',
  expected_sources: '',
  category: '',
  difficulty: 'medium'
})

onMounted(() => {
  fetchQuestions()
  fetchRuns()
  fetchStats()
})

const fetchQuestions = async () => {
  questionsLoading.value = true
  try {
    const res = await adminEvalQuestionList(questionPage.value, questionPageSize)
    const data = res.data.data || res.data
    questionList.value = data.list || []
    questionTotal.value = data.total || 0
    questionCount.value = data.total || 0
  } catch (e) {
    console.warn('Fetch eval questions failed:', e)
  } finally {
    questionsLoading.value = false
  }
}

const fetchRuns = async () => {
  runsLoading.value = true
  try {
    const res = await adminEvalRunList(runPage.value, runPageSize)
    const data = res.data.data || res.data
    runList.value = data.list || []
    runTotal.value = data.total || 0
  } catch (e) {
    console.warn('Fetch eval runs failed:', e)
  } finally {
    runsLoading.value = false
  }
}

const fetchStats = async () => {
  try {
    const res = await adminEvalStats()
    stats.value = res.data.data || res.data || {}
  } catch (e) {
    console.warn('Fetch eval stats failed:', e)
  }
}

const openCreateDialog = () => {
  isEditing.value = false
  editingId.value = null
  formData.value = { question: '', expected_sources: '', category: '', difficulty: 'medium' }
  dialogVisible.value = true
}

const openEditDialog = (row) => {
  isEditing.value = true
  editingId.value = row.id
  formData.value = {
    question: row.question,
    expected_sources: row.expected_sources || '',
    category: row.category || '',
    difficulty: row.difficulty || 'medium'
  }
  dialogVisible.value = true
}

const submitForm = async () => {
  if (!formData.value.question?.trim()) {
    ElMessage.warning('请填写问题内容')
    return
  }
  try {
    if (isEditing.value) {
      await adminEvalUpdateQuestion(editingId.value, formData.value)
      ElMessage.success('更新成功')
    } else {
      await adminEvalCreateQuestion(formData.value)
      ElMessage.success('创建成功')
    }
    dialogVisible.value = false
    fetchQuestions()
  } catch (e) {
    ElMessage.error(e?.response?.data?.detail || '操作失败')
  }
}

const deleteQuestion = async (id) => {
  try {
    await ElMessageBox.confirm('确定要删除此评测问题吗？', '删除确认', { type: 'warning' })
    await adminEvalDeleteQuestion(id)
    ElMessage.success('删除成功')
    fetchQuestions()
  } catch {}
}

const runSingle = async (id) => {
  running.value = true
  try {
    const res = await adminEvalRunSingle(id)
    const data = res.data.data || res.data
    ElMessage.success(`评测完成，命中率 ${Math.round((data.hit_rate || 0) * 100)}%，耗时 ${data.duration_ms}ms`)
    fetchRuns()
    fetchStats()
  } catch (e) {
    ElMessage.error('评测执行失败')
  } finally {
    running.value = false
  }
}

const runAll = async () => {
  if (questionCount.value === 0) {
    ElMessage.warning('题库为空，请先创建评测问题')
    return
  }
  try {
    await ElMessageBox.confirm(`确定要执行全部 ${questionCount.value} 条评测吗？`, '执行确认')
    running.value = true
    const res = await adminEvalRunAll()
    const data = res.data.data || res.data
    ElMessage.success(`完成 ${data?.length || 0} 条评测`)
    fetchRuns()
    fetchStats()
  } catch (e) {
    if (e !== 'cancel') ElMessage.error('执行失败')
  } finally {
    running.value = false
  }
}

const difficultyText = (d) => ({ easy: '简单', medium: '中等', hard: '困难' }[d] || '中等')

const hitRateColor = (rate) => {
  const pct = (rate || 0) * 100
  if (pct >= 80) return '#67c23a'
  if (pct >= 50) return '#e6a23c'
  return '#f56c6c'
}

const formatTime = (ts) => {
  if (!ts) return '-'
  return new Date(ts).toLocaleString('zh-CN', {
    year: 'numeric', month: '2-digit', day: '2-digit',
    hour: '2-digit', minute: '2-digit', second: '2-digit'
  })
}

const truncateText = (text, max) => {
  if (!text) return '-'
  return text.length <= max ? text : text.substring(0, max) + '...'
}
</script>

<style scoped>
.eval-management {
  max-width: 100%;
}

.eval-stats-row {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 16px;
  margin-bottom: 20px;
}

.stat-card {
  border-radius: 12px !important;
}

.stat-item {
  display: flex;
  align-items: center;
  gap: 14px;
}

.stat-icon {
  width: 44px;
  height: 44px;
  border-radius: 10px;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.stat-info .stat-value {
  font-size: 24px;
  font-weight: 700;
  color: var(--text-primary);
  line-height: 1.2;
}

.stat-info .stat-label {
  font-size: 13px;
  color: var(--text-secondary);
}

.section-card {
  border-radius: 12px !important;
  margin-bottom: 20px;
}

.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.section-title {
  font-size: 16px;
  font-weight: 600;
}

.header-actions {
  display: flex;
  gap: 10px;
}

.filter-bar {
  display: flex;
  gap: 12px;
  margin-bottom: 16px;
}

.pagination-container {
  display: flex;
  justify-content: flex-end;
  margin-top: 16px;
}

.text-muted {
  color: #909399;
}
</style>