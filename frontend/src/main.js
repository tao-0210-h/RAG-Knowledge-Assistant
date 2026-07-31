import { createApp } from 'vue'
import { createRouter, createWebHashHistory } from 'vue-router'
import ElementPlus from 'element-plus'
import 'element-plus/dist/index.css'
import * as ElementPlusIconsVue from '@element-plus/icons-vue'
import App from './App.vue'
import UserHome from './views/UserHome.vue'
import UserLogin from './views/UserLogin.vue'
import AdminLogin from './views/AdminLogin.vue'
import AdminDashboard from './views/AdminDashboard.vue'
import IntroPage from './views/IntroPage.vue'
import './style.css'

const router = createRouter({
  history: createWebHashHistory(),
  routes: [
    { path: '/intro', name: 'IntroPage', component: IntroPage },
    { path: '/login', name: 'UserLogin', component: UserLogin },
    { path: '/', name: 'UserHome', component: UserHome, meta: { requiresUserAuth: true } },
    { path: '/admin/login', name: 'AdminLogin', component: AdminLogin },
    { path: '/admin/dashboard', name: 'AdminDashboard', component: AdminDashboard, meta: { requiresAdminAuth: true } }
  ]
})

router.beforeEach((to, from, next) => {
  if (to.meta.requiresAdminAuth) {
    const token = localStorage.getItem('admin_token')
    if (!token) {
      next('/admin/login')
    } else {
      next()
    }
  } else if (to.meta.requiresUserAuth) {
    const token = localStorage.getItem('user_token')
    if (!token) {
      next('/login')
    } else {
      next()
    }
  } else {
    next()
  }
})

const app = createApp(App)

for (const [key, component] of Object.entries(ElementPlusIconsVue)) {
  app.component(key, component)
}

app.use(router)
app.use(ElementPlus)
app.mount('#app')
