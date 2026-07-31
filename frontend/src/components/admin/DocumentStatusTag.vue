<template>
  <el-tag :type="tagType" size="small" :effect="effect">
    <el-icon v-if="isLoading" class="is-loading"><Loading /></el-icon>
    {{ displayText }}
  </el-tag>
</template>

<script setup>
import { computed } from 'vue'
import { Loading } from '@element-plus/icons-vue'

const props = defineProps({
  status: {
    type: String,
    default: 'uploading'
  },
  isIndexed: {
    type: Boolean,
    default: false
  },
  effect: {
    type: String,
    default: 'light'
  }
})

const tagType = computed(() => {
  const map = {
    uploading: 'info',
    processing: 'warning',
    completed: 'success',
    failed: 'danger',
    deleted: 'info'
  }
  return map[props.status] || 'info'
})

const displayText = computed(() => {
  const map = {
    uploading: '上传中',
    processing: '处理中',
    completed: '已索引',
    failed: '失败',
    deleted: '已删除'
  }
  return map[props.status] || props.status
})

const isLoading = computed(() => props.status === 'processing')
</script>

<style scoped>
.is-loading {
  animation: rotate 1s linear infinite;
}
@keyframes rotate {
  from { transform: rotate(0deg); }
  to { transform: rotate(360deg); }
}
</style>