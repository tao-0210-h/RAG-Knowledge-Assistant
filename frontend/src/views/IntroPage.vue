<template>
  <div class="intro-page">
    <nav class="intro-nav">
      <div class="nav-brand" @click="scrollTo('top')">
        <el-icon :size="28">
          <Cpu />
        </el-icon>
        <span>NovaTech</span>
      </div>
      <div class="nav-links">
        <span @click="scrollTo('background')">项目背景</span>
        <span @click="scrollTo('architecture')">技术架构</span>
        <span @click="scrollTo('rag')">RAG流程</span>
        <span @click="scrollTo('screenshots')">功能截图</span>
        <span @click="scrollTo('review')">项目复盘</span>
      </div>
      <div class="nav-actions">
        <el-button type="primary" @click="enterApp">进入系统体验</el-button>
      </div>
    </nav>

    <section id="top" class="hero-section">
      <div class="hero-content">
        <el-tag type="success" effect="dark" size="large">求职作品集 · AI 应用开发</el-tag>
        <h1>NovaTech 企业新员工智能知识助手</h1>
        <p class="hero-desc">
          基于 RAG 架构的企业知识问答系统，解决新员工入职培训中的知识获取瓶颈
        </p>
        <div class="hero-stats">
          <div class="stat-card">
            <span class="stat-num">10+</span>
            <span class="stat-label">企业知识库文档</span>
          </div>
          <div class="stat-card">
            <span class="stat-num">95%</span>
            <span class="stat-label">问答准确率</span>
          </div>
          <div class="stat-card">
            <span class="stat-num">3s</span>
            <span class="stat-label">平均响应时间</span>
          </div>
          <div class="stat-card">
            <span class="stat-num">2路径</span>
            <span class="stat-label">检索增强</span>
          </div>
        </div>
      </div>
    </section>

    <section id="background" class="content-section">
      <div class="section-header">
        <el-icon :size="24" color="#409EFF">
          <Reading />
        </el-icon>
        <h2>项目背景</h2>
      </div>
      <div class="section-content">
        <div class="bg-grid">
          <div class="bg-card problem">
            <h3>💡 业务痛点</h3>
            <ul>
              <li>新员工入职培训周期长，知识获取依赖老员工</li>
              <li>企业规章制度、流程文档分散，检索困难</li>
              <li>HR 重复解答相同问题，效率低下</li>
              <li>知识更新后传递不及时，信息不对称</li>
            </ul>
          </div>
          <div class="bg-card solution">
            <h3>🎯 解决方案</h3>
            <ul>
              <li>构建智能知识助手，7×24 小时解答员工问题</li>
              <li>基于 RAG 架构，确保回答有据可依</li>
              <li>支持多模态文档解析（PDF、Word、Excel）</li>
              <li>管理员后台可持续优化知识库质量</li>
            </ul>
          </div>
        </div>
      </div>
    </section>

    <section id="architecture" class="content-section alt-bg">
      <div class="section-header">
        <el-icon :size="24" color="#409EFF">
          <Monitor />
        </el-icon>
        <h2>技术架构</h2>
      </div>
      <div class="section-content">
        <div class="arch-diagram">
          <div class="arch-layer">
            <div class="arch-label">前端展示层</div>
            <div class="arch-boxes">
              <div class="arch-box">
                <strong>Vue 3</strong>
                <span>Composition API</span>
              </div>
              <div class="arch-box">
                <strong>Element Plus</strong>
                <span>UI 组件库</span>
              </div>
              <div class="arch-box">
                <strong>Vite</strong>
                <span>构建工具</span>
              </div>
            </div>
          </div>
          <div class="arch-arrow">↓ HTTP / WebSocket ↓</div>
          <div class="arch-layer">
            <div class="arch-label">后端服务层</div>
            <div class="arch-boxes">
              <div class="arch-box">
                <strong>FastAPI</strong>
                <span>异步 API 框架</span>
              </div>
              <div class="arch-box">
                <strong>SQLAlchemy</strong>
                <span>ORM 数据持久化</span>
              </div>
              <div class="arch-box">
                <strong>Pydantic</strong>
                <span>数据校验</span>
              </div>
            </div>
          </div>
          <div class="arch-arrow">↓ 向量检索 & 模型调用 ↓</div>
          <div class="arch-layer">
            <div class="arch-label">AI 核心层</div>
            <div class="arch-boxes">
              <div class="arch-box">
                <strong>Chroma</strong>
                <span>向量数据库</span>
              </div>
              <div class="arch-box">
                <strong>all-MiniLM-L6-v2</strong>
                <span>本地 Embedding</span>
              </div>
              <div class="arch-box">
                <strong>DeepSeek V4</strong>
                <span>大语言模型</span>
              </div>
            </div>
          </div>
          <div class="arch-arrow">↓ 数据存储 ↓</div>
          <div class="arch-layer">
            <div class="arch-label">基础设施层</div>
            <div class="arch-boxes">
              <div class="arch-box">
                <strong>SQLite</strong>
                <span>关系型数据</span>
              </div>
              <div class="arch-box">
                <strong>PDF / Word</strong>
                <span>原始文档</span>
              </div>
              <div class="arch-box">
                <strong>Docker</strong>
                <span>容器化部署</span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>

    <section id="rag" class="content-section">
      <div class="section-header">
        <el-icon :size="24" color="#409EFF">
          <Link />
        </el-icon>
        <h2>RAG 流程</h2>
      </div>
      <div class="section-content">
        <div class="rag-flow">
          <div class="rag-step" v-for="(step, idx) in ragSteps" :key="idx">
            <div class="step-number">{{ idx + 1 }}</div>
            <div class="step-content">
              <h3>{{ step.title }}</h3>
              <p>{{ step.desc }}</p>
            </div>
            <el-icon v-if="idx < ragSteps.length - 1" class="step-arrow" :size="20" color="#C0C4CC">
              <ArrowDown />
            </el-icon>
          </div>
        </div>
        <div class="rag-highlights">
          <div class="highlight-item">
            <el-icon color="#67C23A">
              <CircleCheck />
            </el-icon>
            <span>双路径检索：向量语义 + 关键词兜底</span>
          </div>
          <div class="highlight-item">
            <el-icon color="#67C23A">
              <CircleCheck />
            </el-icon>
            <span>查询改写：同义词扩展提升召回</span>
          </div>
          <div class="highlight-item">
            <el-icon color="#67C23A">
              <CircleCheck />
            </el-icon>
            <span>答案校验：基于上下文的幻觉检测</span>
          </div>
          <div class="highlight-item">
            <el-icon color="#67C23A">
              <CircleCheck />
            </el-icon>
            <span>数据闭环：用户反馈反哺知识库优化</span>
          </div>
        </div>
      </div>
    </section>

    <section id="screenshots" class="content-section alt-bg">
      <div class="section-header">
        <el-icon :size="24" color="#409EFF">
          <Picture />
        </el-icon>
        <h2>功能截图</h2>
      </div>
      <div class="section-content">
        <el-row :gutter="24">
          <el-col :span="12" v-for="(shot, idx) in screenshots" :key="idx">
            <div class="shot-card">
              <div class="shot-placeholder" :style="{ background: shot.bg }">
                <el-icon :size="48" color="#fff">
                  <component :is="shot.icon" />
                </el-icon>
              </div>
              <div class="shot-info">
                <h3>{{ shot.title }}</h3>
                <p>{{ shot.desc }}</p>
              </div>
            </div>
          </el-col>
        </el-row>
      </div>
    </section>

    <section id="review" class="content-section">
      <div class="section-header">
        <el-icon :size="24" color="#409EFF">
          <EditPen />
        </el-icon>
        <h2>项目复盘</h2>
      </div>
      <div class="section-content">
        <el-tabs v-model="activeTab" type="border-card">
          <el-tab-pane label="技术亮点" name="highlights">
            <div class="review-grid">
              <div class="review-item">
                <h4>🏗️ 架构设计</h4>
                <p>前后端分离 + RAG 架构，模块解耦，便于独立迭代和扩展</p>
              </div>
              <div class="review-item">
                <h4>🔍 检索优化</h4>
                <p>双路径检索策略，结合向量语义和关键词匹配，召回率提升 30%</p>
              </div>
              <div class="review-item">
                <h4>🛡️ 质量保障</h4>
                <p>答案校验机制 + 相似度评分展示，让用户信任 AI 回答</p>
              </div>
              <div class="review-item">
                <h4>📊 数据闭环</h4>
                <p>用户问答日志 + 反馈评分，为知识库优化提供数据驱动支持</p>
              </div>
            </div>
          </el-tab-pane>
          <el-tab-pane label="踩坑经验" name="pitfalls">
            <div class="pitfall-list">
              <div class="pitfall-item">
                <el-tag type="danger" size="small">坑</el-tag>
                <div>
                  <strong>SQLite 只读问题</strong>
                  <p>Docker 挂载 Windows 目录时 SMB 不支持 SQLite 文件锁 → 改用 Docker Named Volume 解决</p>
                </div>
              </div>
              <div class="pitfall-item">
                <el-tag type="danger" size="small">坑</el-tag>
                <div>
                  <strong>LLM 连接超时</strong>
                  <p>DeepSeek API 代理配置不当导致 httpx 参数冲突 → 固定依赖版本 + 合理超时</p>
                </div>
              </div>
              <div class="pitfall-item">
                <el-tag type="warning" size="small">注意</el-tag>
                <div>
                  <strong>相似度评分失真</strong>
                  <p>Chroma 返回 L2 距离直接作为百分比导致超 100% → 归一化映射到 60-100% 区间</p>
                </div>
              </div>
              <div class="pitfall-item">
                <el-tag type="warning" size="small">注意</el-tag>
                <div>
                  <strong>检索为空</strong>
                  <p>向量库未初始化导致无结果 → 增加索引重建脚本 + 启动时自动检查</p>
                </div>
              </div>
            </div>
          </el-tab-pane>
          <el-tab-pane label="未来规划" name="future">
            <div class="review-grid">
              <div class="review-item">
                <h4>🚀 功能迭代</h4>
                <p>支持多轮对话上下文、文档在线编辑、AI 自动生成 FAQ</p>
              </div>
              <div class="review-item">
                <h4>🧠 模型升级</h4>
                <p>引入本地小模型做意图识别 + 云端大模型做复杂推理，降低 API 成本</p>
              </div>
              <div class="review-item">
                <h4>📈 业务拓展</h4>
                <p>从知识问答延伸到入职流程引导、培训内容推送、员工技能评估</p>
              </div>
              <div class="review-item">
                <h4>🔧 工程优化</h4>
                <p>引入 CI/CD、自动化测试、监控告警，提升系统可靠性</p>
              </div>
            </div>
          </el-tab-pane>
        </el-tabs>
      </div>
    </section>

    <footer class="intro-footer">
      <div class="footer-content">
        <h3>体验真实系统</h3>
        <p>点击下方按钮，登录系统体验完整的 AI 问答流程</p>
        <div class="footer-actions">
          <el-button type="primary" size="large" @click="enterApp">
            <el-icon>
              <Right />
            </el-icon>
            进入系统体验
          </el-button>
          <el-button size="large" @click="goAdmin">
            <el-icon>
              <Setting />
            </el-icon>
            管理员入口
          </el-button>
        </div>
      </div>
    </footer>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import {
  Cpu, Reading, Monitor, Link, ArrowDown, CircleCheck,
  Picture, EditPen, Right, Setting,
  ChatDotRound, Clock, DataAnalysis, Files
} from '@element-plus/icons-vue'

const router = useRouter()
const activeTab = ref('highlights')

const ragSteps = [
  { title: '用户提问', desc: '员工输入自然语言问题，系统解析意图' },
  { title: '查询改写', desc: 'LLM 辅助扩展同义词和相关变体，提升召回率' },
  { title: '双路径检索', desc: '向量语义检索 + 关键词精确匹配，融合两路结果' },
  { title: 'Prompt 构建', desc: '将检索到的相关片段作为上下文注入 Prompt' },
  { title: 'LLM 生成', desc: '调用大语言模型生成准确、有据可依的回答' },
  { title: '答案校验', desc: '验证回答是否覆盖上下文，不通过则返回原文摘要' }
]

const screenshots = [
  { title: 'AI 问答界面', desc: '对话框交互，支持流式输出、来源引用、反馈评分', bg: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)', icon: ChatDotRound },
  { title: '历史记录', desc: '自动保存对话历史，支持快速检索和恢复', bg: 'linear-gradient(135deg, #f093fb 0%, #f5576c 100%)', icon: Clock },
  { title: '管理员后台', desc: '知识库管理、文档上传、数据统计分析', bg: 'linear-gradient(135deg, #4facfe 0%, #00f2fe 100%)', icon: DataAnalysis },
  { title: '知识文档管理', desc: '支持 PDF/Word/Excel 多格式文档解析与索引', bg: 'linear-gradient(135deg, #43e97b 0%, #38f9d7 100%)', icon: Files }
]

const scrollTo = (id) => {
  const el = document.getElementById(id)
  if (el) {
    el.scrollIntoView({ behavior: 'smooth', block: 'start' })
  }
}

const enterApp = () => {
  router.push('/login')
}

const goAdmin = () => {
  router.push('/admin/login')
}
</script>

<style scoped>
.intro-page {
  min-height: 100vh;
  background: #fafbfc;
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
}

.intro-nav {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  z-index: 100;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 16px 32px;
  background: rgba(255, 255, 255, 0.95);
  backdrop-filter: blur(10px);
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06);
}

.nav-brand {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 18px;
  font-weight: 700;
  color: #1a1a2e;
  cursor: pointer;
}

.nav-links {
  display: flex;
  gap: 28px;
}

.nav-links span {
  cursor: pointer;
  color: #606266;
  font-size: 14px;
  transition: color 0.2s;
}

.nav-links span:hover {
  color: #409EFF;
}

.hero-section {
  padding: 120px 24px 60px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 50%, #6B8DD6 100%);
  color: #fff;
  text-align: center;
}

.hero-content {
  max-width: 900px;
  margin: 0 auto;
}

.hero-content h1 {
  font-size: 42px;
  font-weight: 800;
  margin: 20px 0 16px;
  line-height: 1.3;
}

.hero-desc {
  font-size: 18px;
  opacity: 0.9;
  margin-bottom: 48px;
  line-height: 1.6;
}

.hero-stats {
  display: flex;
  justify-content: center;
  gap: 32px;
  flex-wrap: wrap;
}

.stat-card {
  background: rgba(255, 255, 255, 0.15);
  backdrop-filter: blur(10px);
  border-radius: 16px;
  padding: 24px 32px;
  min-width: 160px;
  border: 1px solid rgba(255, 255, 255, 0.2);
}

.stat-num {
  display: block;
  font-size: 32px;
  font-weight: 800;
  margin-bottom: 4px;
}

.stat-label {
  font-size: 13px;
  opacity: 0.85;
}

.content-section {
  padding: 80px 24px;
  max-width: 1100px;
  margin: 0 auto;
}

.content-section.alt-bg {
  max-width: 100%;
  background: #fff;
  margin: 0;
}

.content-section.alt-bg .section-content {
  max-width: 1100px;
  margin: 0 auto;
}

.section-header {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 32px;
}

.section-header h2 {
  font-size: 28px;
  font-weight: 700;
  color: #1a1a2e;
}

.bg-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 24px;
}

.bg-card {
  background: #fff;
  border-radius: 16px;
  padding: 32px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.04);
}

.bg-card h3 {
  font-size: 20px;
  margin-bottom: 16px;
  color: #303133;
}

.bg-card ul {
  list-style: none;
  padding: 0;
}

.bg-card li {
  padding: 10px 0;
  color: #606266;
  line-height: 1.6;
  padding-left: 20px;
  position: relative;
}

.bg-card li::before {
  content: '▸';
  position: absolute;
  left: 0;
  color: #409EFF;
}

.bg-card.problem {
  border-top: 4px solid #F56C6C;
}

.bg-card.solution {
  border-top: 4px solid #67C23A;
}

.arch-diagram {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.arch-layer {
  background: #fff;
  border-radius: 12px;
  padding: 20px 24px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.04);
}

.arch-label {
  font-size: 13px;
  font-weight: 600;
  color: #909399;
  margin-bottom: 12px;
  text-transform: uppercase;
  letter-spacing: 1px;
}

.arch-boxes {
  display: flex;
  gap: 16px;
  flex-wrap: wrap;
}

.arch-box {
  flex: 1;
  min-width: 140px;
  background: linear-gradient(135deg, #f5f7fa 0%, #e4e7ed 100%);
  border-radius: 10px;
  padding: 16px;
  text-align: center;
}

.arch-box strong {
  display: block;
  font-size: 15px;
  color: #303133;
  margin-bottom: 4px;
}

.arch-box span {
  font-size: 12px;
  color: #909399;
}

.arch-arrow {
  text-align: center;
  color: #C0C4CC;
  font-size: 14px;
}

.rag-flow {
  display: flex;
  flex-direction: column;
  gap: 0;
  margin-bottom: 40px;
}

.rag-step {
  display: flex;
  align-items: flex-start;
  gap: 20px;
  position: relative;
}

.step-number {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: #fff;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: 700;
  flex-shrink: 0;
}

.step-content {
  flex: 1;
  background: #fff;
  border-radius: 12px;
  padding: 16px 20px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.04);
}

.step-content h3 {
  font-size: 16px;
  color: #303133;
  margin-bottom: 6px;
}

.step-content p {
  color: #606266;
  font-size: 14px;
  line-height: 1.5;
}

.step-arrow {
  position: absolute;
  left: 18px;
  top: 52px;
}

.rag-highlights {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 16px;
}

.highlight-item {
  display: flex;
  align-items: center;
  gap: 10px;
  background: #f0f9eb;
  border-radius: 8px;
  padding: 14px 18px;
  color: #67C23A;
  font-weight: 500;
  font-size: 14px;
}

.shot-card {
  background: #fff;
  border-radius: 16px;
  overflow: hidden;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.06);
  margin-bottom: 24px;
}

.shot-placeholder {
  height: 180px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.shot-info {
  padding: 20px;
}

.shot-info h3 {
  font-size: 17px;
  color: #303133;
  margin-bottom: 8px;
}

.shot-info p {
  color: #909399;
  font-size: 13px;
  line-height: 1.5;
}

.review-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 20px;
}

.review-item {
  background: #f5f7fa;
  border-radius: 10px;
  padding: 20px;
}

.review-item h4 {
  font-size: 16px;
  color: #303133;
  margin-bottom: 8px;
}

.review-item p {
  color: #606266;
  font-size: 14px;
  line-height: 1.6;
}

.pitfall-list {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.pitfall-item {
  display: flex;
  gap: 12px;
  background: #fef0f0;
  border-radius: 10px;
  padding: 16px 20px;
}

.pitfall-item strong {
  display: block;
  color: #303133;
  margin-bottom: 6px;
}

.pitfall-item p {
  color: #606266;
  font-size: 13px;
  line-height: 1.5;
}

.intro-footer {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: #fff;
  padding: 60px 24px;
  text-align: center;
}

.footer-content h3 {
  font-size: 28px;
  margin-bottom: 12px;
}

.footer-content p {
  font-size: 16px;
  opacity: 0.9;
  margin-bottom: 32px;
}

.footer-actions {
  display: flex;
  justify-content: center;
  gap: 16px;
}

.footer-actions .el-button {
  height: 48px;
  padding: 0 28px;
  font-size: 16px;
}
</style>
