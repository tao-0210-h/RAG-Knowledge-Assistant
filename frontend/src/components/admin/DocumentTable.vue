<template>
  <div class="document-table">
    <div class="toolbar">
      <div class="toolbar-left">
        <el-input
          v-model="filters.keyword"
          placeholder="搜索文档名称..."
          size="default"
          clearable
          style="width: 240px"
          @clear="handleSearch"
          @keyup.enter="handleSearch"
        >
          <template #prefix>
            <el-icon><Search /></el-icon>
          </template>
        </el-input>

        <el-select
          v-model="filters.status"
          placeholder="状态筛选"
          clearable
          size="default"
          style="width: 140px"
          @change="handleSearch"
        >
          <el-option label="上传中" value="uploading" />
          <el-option label="处理中" value="processing" />
          <el-option label="已索引" value="completed" />
          <el-option label="失败" value="failed" />
        </el-select>

        <el-select
          v-model="filters.fileType"
          placeholder="类型筛选"
          clearable
          size="default"
          style="width: 140px"
          @change="handleSearch"
        >
          <el-option label="PDF" value="pdf" />
          <el-option label="Word" value="docx" />
          <el-option label="TXT" value="txt" />
          <el-option label="Markdown" value="md" />
        </el-select>
      </div>

      <div class="toolbar-right">
        <el-button :icon="Refresh" @click="$emit('refresh')">刷新</el-button>
      </div>
    </div>

    <el-table
      :data="documents"
      stripe
      style="width: 100%"
      v-loading="loading"
      :row-key="(row) => row.id"
    >
      <el-table-column prop="id" label="ID" width="70" />

      <el-table-column label="文档名称" min-width="220" show-overflow-tooltip>
        <template #default="{ row }">
          <div class="file-name">
            <el-icon class="file-icon" :size="18"><Document /></el-icon>
            <span>{{ row.original_name || row.filename }}</span>
          </div>
        </template>
      </el-table-column>

      <el-table-column label="类型" width="90">
        <template #default="{ row }">
          <el-tag size="small" effect="plain">{{ (row.file_type || '').toUpperCase() || '-' }}</el-tag>
        </template>
      </el-table-column>

      <el-table-column label="大小" width="100">
        <template #default="{ row }">
          <span class="file-size">{{ formatSize(row.file_size) }}</span>
        </template>
      </el-table-column>

      <el-table-column prop="chunk_count" label="分块数" width="90" align="center">
        <template #default="{ row }">
          <span v-if="row.chunk_count > 0" class="chunk-count">{{ row.chunk_count }}</span>
          <span v-else class="text-muted">-</span>
        </template>
      </el-table-column>

      <el-table-column label="状态" width="110">
        <template #default="{ row }">
          <DocumentStatusTag :status="row.status" :is-indexed="row.is_indexed" />
        </template>
      </el-table-column>

      <el-table-column label="上传时间" width="170">
        <template #default="{ row }">
          <span class="time-text">{{ formatTime(row.upload_time) }}</span>
        </template>
      </el-table-column>

      <el-table-column label="操作" width="180" fixed="right">
        <template #default="{ row }">
          <el-tooltip content="重新索引" placement="top">
            <el-button
              type="warning"
              size="small"
              text
              :icon="Refresh"
              :disabled="row.status === 'processing'"
              @click="$emit('reindex', row)"
            />
          </el-tooltip>
          <el-tooltip content="删除" placement="top">
            <el-button
              type="danger"
              size="small"
              text
              :icon="Delete"
              @click="$emit('delete', row)"
            />
          </el-tooltip>
        </template>
      </el-table-column>
    </el-table>

    <div class="pagination-container" v-if="total > 0">
      <el-pagination
        v-model:current-page="pagination.page"
        v-model:page-size="pagination.pageSize"
        :total="total"
        :page-sizes="[10, 20, 50]"
        layout="total, sizes, prev, pager, next, jumper"
        background
        @size-change="handleSizeChange"
        @current-change="handleCurrentChange"
      />
    </div>
  </div>
</template>

<script setup>
import { reactive, watch } from 'vue'
import { Document, Refresh, Delete, Search } from '@element-plus/icons-vue'
import DocumentStatusTag from './DocumentStatusTag.vue'

const props = defineProps({
  documents: {
    type: Array,
    default: () => []
  },
  total: {
    type: Number,
    default: 0
  },
  loading: {
    type: Boolean,
    default: false
  },
  initialPage: {
    type: Number,
    default: 1
  },
  initialPageSize: {
    type: Number,
    default: 20
  }
})

const emit = defineEmits(['search', 'refresh', 'reindex', 'delete', 'page-change'])

const filters = reactive({
  keyword: '',
  status: '',
  fileType: ''
})

const pagination = reactive({
  page: props.initialPage,
  pageSize: props.initialPageSize
})

watch(() => props.initialPage, (v) => { pagination.page = v })
watch(() => props.initialPageSize, (v) => { pagination.pageSize = v })

const handleSearch = () => {
  emit('search', {
    keyword: filters.keyword,
    status: filters.status,
    fileType: filters.fileType,
    page: 1,
    pageSize: pagination.pageSize
  })
  pagination.page = 1
}

const handleSizeChange = (size) => {
  pagination.pageSize = size
  emit('page-change', {
    keyword: filters.keyword,
    status: filters.status,
    fileType: filters.fileType,
    page: pagination.page,
    pageSize: size
  })
}

const handleCurrentChange = (page) => {
  pagination.page = page
  emit('page-change', {
    keyword: filters.keyword,
    status: filters.status,
    fileType: filters.fileType,
    page,
    pageSize: pagination.pageSize
  })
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
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit'
  })
}
</script>

<style scoped>
.document-table {
  width: 100%;
}

.toolbar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
  flex-wrap: wrap;
  gap: 12px;
}

.toolbar-left {
  display: flex;
  gap: 12px;
  flex-wrap: wrap;
}

.toolbar-right {
  display: flex;
  gap: 8px;
}

.file-name {
  display: flex;
  align-items: center;
  gap: 8px;
}

.file-icon {
  color: #667eea;
  flex-shrink: 0;
}

.chunk-count {
  font-weight: 600;
  color: #303133;
}

.text-muted {
  color: #c0c4cc;
}

.file-size {
  color: #606266;
  font-size: 13px;
}

.time-text {
  color: #606266;
  font-size: 13px;
}

.pagination-container {
  display: flex;
  justify-content: flex-end;
  margin-top: 20px;
}
</style>