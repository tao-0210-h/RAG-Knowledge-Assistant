<template>
  <div class="admin-login">
    <div class="login-container">
      <div class="login-header">
        <div class="logo-icon">
          <el-icon :size="40" color="#ffffff"><Cpu /></el-icon>
        </div>
        <h1>NovaTech 管理后台</h1>
        <p>企业新员工智能知识助手</p>
      </div>

      <el-card class="login-card" shadow="never">
        <el-form
          ref="loginFormRef"
          :model="loginForm"
          :rules="loginRules"
          @submit.prevent="handleLogin"
        >
          <el-form-item prop="username">
            <el-input
              v-model="loginForm.username"
              placeholder="请输入用户名"
              size="large"
              :disabled="isLoading"
            >
              <template #prefix>
                <el-icon><UserFilled /></el-icon>
              </template>
            </el-input>
          </el-form-item>

          <el-form-item prop="password">
            <el-input
              v-model="loginForm.password"
              type="password"
              placeholder="请输入密码"
              size="large"
              show-password
              :disabled="isLoading"
              @keyup.enter="handleLogin"
            >
              <template #prefix>
                <el-icon><Lock /></el-icon>
              </template>
            </el-input>
          </el-form-item>

          <el-form-item>
            <el-button
              type="primary"
              size="large"
              style="width: 100%"
              :loading="isLoading"
              @click="handleLogin"
            >
              {{ isLoading ? '登录中...' : '登录' }}
            </el-button>
          </el-form-item>
        </el-form>

        <div class="login-footer">
          <el-link type="info" :underline="false" @click="goBack">
            <el-icon><ArrowLeft /></el-icon>
            <span>返回首页</span>
          </el-link>
        </div>
      </el-card>

      <div class="login-tips">
        <p>默认管理员账号：admin / admin123</p>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { adminLogin } from '@/api/index.js'
import { Cpu, UserFilled, Lock, ArrowLeft } from '@element-plus/icons-vue'

const router = useRouter()
const loginFormRef = ref(null)
const isLoading = ref(false)

const loginForm = reactive({
  username: '',
  password: ''
})

const loginRules = {
  username: [
    { required: true, message: '请输入用户名', trigger: 'blur' },
    { min: 3, max: 50, message: '用户名长度为 3-50 个字符', trigger: 'blur' }
  ],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' },
    { min: 6, max: 100, message: '密码长度为 6-100 个字符', trigger: 'blur' }
  ]
}

const handleLogin = async () => {
  if (!loginFormRef.value) return

  try {
    await loginFormRef.value.validate()
  } catch {
    return
  }

  isLoading.value = true
  try {
    const response = await adminLogin(loginForm.username, loginForm.password)
    const { token } = response.data.data || response.data

    localStorage.setItem('admin_token', token)
    localStorage.setItem('admin_username', loginForm.username)

    ElMessage.success('登录成功')
    router.push('/admin/dashboard')
  } catch (error) {
    const message = error.response?.data?.detail || error.message || '登录失败，请重试'
    ElMessage.error(message)
  } finally {
    isLoading.value = false
  }
}

const goBack = () => {
  router.push('/')
}
</script>

<style scoped>
.admin-login {
  min-height: 100vh;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  display: flex;
  align-items: center;
  justify-content: center;
}

.login-container {
  width: 100%;
  max-width: 420px;
  padding: 20px;
}

.login-header {
  text-align: center;
  margin-bottom: 32px;
  color: #ffffff;
}

.logo-icon {
  width: 72px;
  height: 72px;
  border-radius: 16px;
  background: rgba(255, 255, 255, 0.2);
  display: flex;
  align-items: center;
  justify-content: center;
  margin: 0 auto 16px;
  backdrop-filter: blur(10px);
}

.login-header h1 {
  font-size: 24px;
  font-weight: 600;
  margin-bottom: 8px;
}

.login-header p {
  font-size: 14px;
  opacity: 0.8;
}

.login-card {
  border-radius: 16px !important;
  border: none !important;
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.2) !important;
}

.login-card :deep(.el-card__body) {
  padding: 32px;
}

.login-footer {
  text-align: center;
  margin-top: 16px;
}

.login-tips {
  text-align: center;
  margin-top: 24px;
  color: rgba(255, 255, 255, 0.7);
  font-size: 12px;
}

.login-tips p {
  margin: 0;
}
</style>