<template>
  <div class="knowledge-base">
    <el-card class="upload-card" shadow="never">
      <template #header>
        <div class="card-header">
          <span class="card-title">上传文档</span>
          <span class="card-desc">支持批量上传，系统将自动解析、分块并向量化</span>
        </div>
      </template>
      <DocumentUploader
        @upload-success="handleUploadSuccess"
        @upload-error="handleUploadError"
      />
    </el-card>

    <el-card class="table-card" shadow="never">
      <template #header>
        <div class="card-header">
          <span class="card-title">文档列表</span>
          <span class="card-desc">共 {{ total }} 篇文档</span>
        </div>
      </template>

      <DocumentTable
        :documents="documents"
        :total="total"
        :loading="isLoading"
        :initial-page="currentPage"
        :initial-page-size="pageSize"
        @search="handleSearch"
        @refresh="fetchDocuments"
        @reindex="handleReindex"
        @delete="handleDelete"
        @page-change="handlePageChange"
      />
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import DocumentUploader from '@/components/admin/DocumentUploader.vue'
import DocumentTable from '@/components/admin/DocumentTable.vue'
import { adminDocumentList, adminDeleteDocument, adminReindexDocument } from '@/api/index.js'

const documents = ref([])
const total = ref(0)
const currentPage = ref(1)
const pageSize = ref(20)
const isLoading = ref(false)

onMounted(() => {
  fetchDocuments()
})

const fetchDocuments = async (params = {}) => {
  isLoading.value = true
  try {
    const page = params.page || currentPage.value
    const size = params.pageSize || pageSize.value
    const keyword = params.keyword || ''
    const status = params.status || ''
    const fileType = params.fileType || ''

    const response = await adminDocumentList(page, size, keyword, status, fileType)
    const data = response.data?.data || response.data
    documents.value = data.items || []
    total.value = data.total || 0
    currentPage.value = data.page || page
    pageSize.value = data.page_size || size
  } catch (e) {
    console.error('Fetch documents failed:', e)
    ElMessage.error('加载文档列表失败')
  } finally {
    isLoading.value = false
  }
}

const handleSearch = (params) => {
  currentPage.value = 1
  fetchDocuments({ ...params, page: 1 })
}

const handlePageChange = (params) => {
  currentPage.value = params.page
  pageSize.value = params.pageSize
  fetchDocuments(params)
}

const handleUploadSuccess = () => {
  fetchDocuments()
}

const handleUploadError = () => {
  fetchDocuments()
}

const handleReindex = async (row) => {
  try {
    await ElMessageBox.confirm(
      `确定要重新索引文档 "${row.original_name || row.filename}" 吗？`,
      '重新索引',
      { confirmButtonText: '确定', cancelButtonText: '取消', type: 'warning' }
    )

    ElMessage.info('正在重新索引...')

    const response = await adminReindexDocument(row.id)
    const data = response.data?.data || response.data

    if (data && data.status === 'failed') {
      ElMessage.error(data.message || '重新索引失败')
    } else {
      ElMessage.success(data?.message || '重新索引成功')
    }
    fetchDocuments({ page: currentPage.value, pageSize: pageSize.value })
  } catch {
    // cancelled
  }
}

const handleDelete = async (row) => {
  try {
    await ElMessageBox.confirm(
      `确定要删除文档 "${row.original_name || row.filename}" 吗？此操作将同时清除向量库中的数据，且不可恢复。`,
      '删除确认',
      { confirmButtonText: '确定删除', cancelButtonText: '取消', type: 'warning' }
    )

    await adminDeleteDocument(row.id)
    ElMessage.success('文档已删除')

    if (documents.value.length === 1 && currentPage.value > 1) {
      currentPage.value -= 1
    }
    fetchDocuments({ page: currentPage.value, pageSize: pageSize.value })
  } catch {
    // cancelled
  }
}
</script>

<style scoped>
.knowledge-base {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.upload-card {
  border-radius: 12px !important;
  border: 1px solid var(--border-color) !important;
}

.table-card {
  border-radius: 12px !important;
  border: 1px solid var(--border-color) !important;
}

.card-header {
  display: flex;
  align-items: baseline;
  gap: 12px;
}

.card-title {
  font-size: 16px;
  font-weight: 600;
  color: var(--text-primary);
}

.card-desc {
  font-size: 13px;
  color: var(--text-tertiary);
}
</style>