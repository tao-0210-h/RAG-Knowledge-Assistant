<template>
  <div class="user-login">
    <div class="login-container">
      <div class="login-header">
        <div class="logo-icon">
          <el-icon :size="40" color="#ffffff">
            <Cpu />
          </el-icon>
        </div>
        <h1>NovaTech 知识助手</h1>
        <p>企业新员工智能知识平台</p>
      </div>

      <el-card class="login-card" shadow="never">
        <el-tabs v-model="activeTab" class="login-tabs">
          <el-tab-pane label="登录" name="login">
            <el-form ref="loginFormRef" :model="loginForm" :rules="loginRules" @submit.prevent="handleLogin">
              <el-form-item prop="username">
                <el-input v-model="loginForm.username" placeholder="请输入用户名" size="large" :disabled="isLoading">
                  <template #prefix>
                    <el-icon>
                      <UserFilled />
                    </el-icon>
                  </template>
                </el-input>
              </el-form-item>

              <el-form-item prop="password">
                <el-input v-model="loginForm.password" type="password" placeholder="请输入密码" size="large" show-password
                  :disabled="isLoading" @keyup.enter="handleLogin">
                  <template #prefix>
                    <el-icon>
                      <Lock />
                    </el-icon>
                  </template>
                </el-input>
              </el-form-item>

              <el-form-item>
                <el-button type="primary" size="large" style="width: 100%" :loading="isLoading" @click="handleLogin">
                  {{ isLoading ? '登录中...' : '登 录' }}
                </el-button>
              </el-form-item>
            </el-form>
          </el-tab-pane>

          <el-tab-pane label="注册" name="register">
            <el-form ref="registerFormRef" :model="registerForm" :rules="registerRules"
              @submit.prevent="handleRegister">
              <el-form-item prop="username">
                <el-input v-model="registerForm.username" placeholder="请设置用户名 (3-50位)" size="large"
                  :disabled="isLoading">
                  <template #prefix>
                    <el-icon>
                      <UserFilled />
                    </el-icon>
                  </template>
                </el-input>
              </el-form-item>

              <el-form-item prop="password">
                <el-input v-model="registerForm.password" type="password" placeholder="请设置密码 (至少6位)" size="large"
                  show-password :disabled="isLoading">
                  <template #prefix>
                    <el-icon>
                      <Lock />
                    </el-icon>
                  </template>
                </el-input>
              </el-form-item>

              <el-form-item prop="confirmPassword">
                <el-input v-model="registerForm.confirmPassword" type="password" placeholder="请再次确认密码" size="large"
                  show-password :disabled="isLoading" @keyup.enter="handleRegister">
                  <template #prefix>
                    <el-icon>
                      <Lock />
                    </el-icon>
                  </template>
                </el-input>
              </el-form-item>

              <el-form-item prop="displayName">
                <el-input v-model="registerForm.displayName" placeholder="昵称 (选填)" size="large" :disabled="isLoading">
                  <template #prefix>
                    <el-icon>
                      <User />
                    </el-icon>
                  </template>
                </el-input>
              </el-form-item>

              <el-form-item prop="email">
                <el-input v-model="registerForm.email" placeholder="邮箱 (选填)" size="large" :disabled="isLoading">
                  <template #prefix>
                    <el-icon>
                      <Message />
                    </el-icon>
                  </template>
                </el-input>
              </el-form-item>

              <el-form-item prop="department">
                <el-input v-model="registerForm.department" placeholder="部门 (选填)" size="large" :disabled="isLoading">
                  <template #prefix>
                    <el-icon>
                      <OfficeBuilding />
                    </el-icon>
                  </template>
                </el-input>
              </el-form-item>

              <el-form-item>
                <el-button type="primary" size="large" style="width: 100%" :loading="isLoading" @click="handleRegister">
                  {{ isLoading ? '注册中...' : '注 册' }}
                </el-button>
              </el-form-item>
            </el-form>
          </el-tab-pane>
        </el-tabs>

        <div class="login-footer">
          <el-link type="info" :underline="false" @click="goIntro">
            <el-icon>
              <Reading />
            </el-icon>
            <span>项目介绍</span>
          </el-link>
          <el-divider direction="vertical" />
          <el-link type="info" :underline="false" @click="goAdmin">
            <el-icon>
              <Setting />
            </el-icon>
            <span>管理员入口</span>
          </el-link>
        </div>
      </el-card>

      <div class="login-tips">
        <p>登录后即可使用智能知识助手查询公司制度、流程等信息</p>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { userLogin, userRegister } from '@/api/index.js'
import {
  Cpu, UserFilled, User, Lock, Message, OfficeBuilding, Setting, Reading
} from '@element-plus/icons-vue'

const router = useRouter()
const activeTab = ref('login')
const loginFormRef = ref(null)
const registerFormRef = ref(null)
const isLoading = ref(false)

const loginForm = reactive({
  username: '',
  password: ''
})

const loginRules = {
  username: [
    { required: true, message: '请输入用户名', trigger: 'blur' }
  ],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' }
  ]
}

const registerForm = reactive({
  username: '',
  password: '',
  confirmPassword: '',
  displayName: '',
  email: '',
  department: ''
})

const validateConfirmPassword = (rule, value, callback) => {
  if (value !== registerForm.password) {
    callback(new Error('两次输入的密码不一致'))
  } else {
    callback()
  }
}

const registerRules = {
  username: [
    { required: true, message: '请输入用户名', trigger: 'blur' },
    { min: 3, max: 50, message: '用户名长度为 3-50 个字符', trigger: 'blur' }
  ],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' },
    { min: 6, max: 128, message: '密码长度至少 6 位', trigger: 'blur' }
  ],
  confirmPassword: [
    { required: true, message: '请再次输入密码', trigger: 'blur' },
    { validator: validateConfirmPassword, trigger: 'blur' }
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
    const response = await userLogin(loginForm.username, loginForm.password)
    const { token, user_info } = response.data.data || response.data

    localStorage.setItem('user_token', token)
    if (user_info) {
      localStorage.setItem('user_info', JSON.stringify(user_info))
    }

    ElMessage.success('登录成功')
    router.push('/')
  } catch (error) {
    const message = error.response?.data?.detail || error.message || '登录失败，请重试'
    ElMessage.error(message)
  } finally {
    isLoading.value = false
  }
}

const handleRegister = async () => {
  if (!registerFormRef.value) return

  try {
    await registerFormRef.value.validate()
  } catch {
    return
  }

  isLoading.value = true
  try {
    const response = await userRegister({
      username: registerForm.username,
      password: registerForm.password,
      display_name: registerForm.displayName || undefined,
      email: registerForm.email || undefined,
      department: registerForm.department || undefined
    })
    const { token, user_info } = response.data.data || response.data

    localStorage.setItem('user_token', token)
    if (user_info) {
      localStorage.setItem('user_info', JSON.stringify(user_info))
    }

    ElMessage.success('注册成功，欢迎加入！')
    router.push('/')
  } catch (error) {
    const message = error.response?.data?.detail || error.message || '注册失败，请重试'
    ElMessage.error(message)
  } finally {
    isLoading.value = false
  }
}

const goIntro = () => {
  router.push('/intro')
}

const goAdmin = () => {
  router.push('/admin/login')
}
</script>

<style scoped>
.user-login {
  min-height: 100vh;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  display: flex;
  align-items: center;
  justify-content: center;
}

.login-container {
  width: 100%;
  max-width: 440px;
  padding: 20px;
}

.login-header {
  text-align: center;
  margin-bottom: 28px;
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
  padding: 28px 28px 20px;
}

.login-tabs :deep(.el-tabs__item) {
  font-size: 15px;
  font-weight: 500;
}

.login-tabs :deep(.el-tabs__item.is-active) {
  color: var(--el-color-primary);
}

.login-tabs :deep(.el-tabs__active-bar) {
  height: 3px;
  border-radius: 2px;
}

.login-tabs :deep(.el-tabs__nav-wrap::after) {
  height: 1px;
}

.login-footer {
  text-align: center;
  margin-top: 12px;
  padding-top: 12px;
  border-top: 1px solid var(--el-border-color-lighter);
}

.login-tips {
  text-align: center;
  margin-top: 20px;
  color: rgba(255, 255, 255, 0.7);
  font-size: 12px;
}

.login-tips p {
  margin: 0;
}
</style>