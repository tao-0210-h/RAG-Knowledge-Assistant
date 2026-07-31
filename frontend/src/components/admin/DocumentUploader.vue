<template>
  <div class="document-uploader">
    <el-upload
      ref="uploadRef"
      :show-upload-list="false"
      :before-upload="beforeUpload"
      :http-request="handleUpload"
      :disabled="uploading"
      multiple
      drag
      accept=".pdf,.doc,.docx,.txt,.md,.markdown"
      class="upload-area"
    >
      <div class="upload-content">
        <el-icon :size="48" class="upload-icon"><UploadFilled /></el-icon>
        <div class="upload-title">点击或拖拽文件到此处上传</div>
        <div class="upload-subtitle">
          支持 PDF、Word、TXT、Markdown 格式，单个文件不超过 50MB
        </div>
        <div class="upload-actions">
          <el-button type="primary" :icon="Upload" :loading="uploading">
            {{ uploading ? '上传中...' : '选择文件' }}
          </el-button>
        </div>
      </div>
    </el-upload>

    <div v-if="uploadProgress.length > 0" class="upload-progress">
      <div v-for="(item, index) in uploadProgress" :key="index" class="progress-item">
        <div class="progress-info">
          <span class="progress-name">{{ item.name }}</span>
          <span class="progress-status">
            <el-tag v-if="item.status === 'uploading'" type="warning" size="small">上传中</el-tag>
            <el-tag v-else-if="item.status === 'processing'" type="warning" size="small">解析中</el-tag>
            <el-tag v-else-if="item.status === 'success'" type="success" size="small">完成</el-tag>
            <el-tag v-else type="danger" size="small">{{ item.error || '失败' }}</el-tag>
          </span>
        </div>
        <el-progress
          :percentage="item.progress"
          :status="item.status === 'error' ? 'exception' : (item.status === 'success' ? 'success' : undefined)"
          :show-text="false"
          :stroke-width="6"
        />
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { ElMessage } from 'element-plus'
import { Upload, UploadFilled } from '@element-plus/icons-vue'
import { adminUploadDocument } from '@/api/index.js'

const emit = defineEmits(['upload-success', 'upload-error'])

const uploadRef = ref(null)
const uploading = ref(false)
const uploadProgress = ref([])

const ALLOWED_EXTENSIONS = ['.pdf', '.doc', '.docx', '.txt', '.md', '.markdown']
const MAX_SIZE = 50 * 1024 * 1024

const beforeUpload = (file) => {
  const ext = '.' + file.name.split('.').pop().toLowerCase()
  if (!ALLOWED_EXTENSIONS.includes(ext)) {
    ElMessage.error(`不支持的文件类型: ${ext}`)
    return false
  }
  if (file.size > MAX_SIZE) {
    ElMessage.error('文件超过 50MB 限制')
    return false
  }
  return true
}

const handleUpload = async (options) => {
  const file = options.file
  const progressItem = {
    name: file.name,
    status: 'uploading',
    progress: 0,
    error: ''
  }
  uploadProgress.value.unshift(progressItem)

  try {
    uploading.value = true
    progressItem.progress = 30

    const response = await adminUploadDocument(file)
    progressItem.progress = 70
    progressItem.status = 'processing'

    const data = response.data?.data || response.data
    if (data && data.status === 'failed') {
      progressItem.status = 'error'
      progressItem.error = data.message || '解析失败'
      ElMessage.error(`${file.name}: ${data.message || '解析失败'}`)
      emit('upload-error', { file, error: data.message })
    } else {
      progressItem.progress = 100
      progressItem.status = 'success'
      const chunkCount = data?.chunk_count || 0
      ElMessage.success(`${file.name} 上传成功，${chunkCount} 个分块`)
      emit('upload-success', { file, data })
    }
  } catch (error) {
    progressItem.status = 'error'
    progressItem.error = error.response?.data?.detail || error.message || '上传失败'
    ElMessage.error(`${file.name}: ${progressItem.error}`)
    emit('upload-error', { file, error: progressItem.error })
  } finally {
    uploading.value = false
    setTimeout(() => {
      const idx = uploadProgress.value.indexOf(progressItem)
      if (idx > -1) uploadProgress.value.splice(idx, 1)
    }, 5000)
  }
}
</script>

<style scoped>
.document-uploader {
  width: 100%;
}

.upload-area {
  width: 100%;
  border: 2px dashed #dcdfe6 !important;
  border-radius: 12px !important;
  background: #fafbfc;
  transition: all 0.3s;
}

.upload-area:hover {
  border-color: #667eea !important;
  background: #f5f7fa;
}

.upload-content {
  padding: 48px 24px;
  text-align: center;
}

.upload-icon {
  color: #667eea;
  margin-bottom: 16px;
}

.upload-title {
  font-size: 16px;
  font-weight: 600;
  color: #303133;
  margin-bottom: 8px;
}

.upload-subtitle {
  font-size: 13px;
  color: #909399;
  margin-bottom: 24px;
}

.upload-progress {
  margin-top: 20px;
}

.progress-item {
  padding: 12px 16px;
  background: #f5f7fa;
  border-radius: 8px;
  margin-bottom: 8px;
}

.progress-info {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 6px;
}

.progress-name {
  font-size: 13px;
  color: #303133;
  font-weight: 500;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  max-width: 70%;
}

.progress-status {
  flex-shrink: 0;
}
</style>