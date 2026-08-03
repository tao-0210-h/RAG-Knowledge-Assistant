# NovaTech 企业新员工智能知识助手

基于 **RAG架构** 的企业级智能问答系统，专为新员工提供知识库查询服务。

## 功能特性

- 智能问答：基于企业知识库的精准问答
- 双端口架构：用户端(5000) + 管理员端(5001)
- 向量检索 + 短语匹配Fallback：提升中文召回率
- 防幻觉机制：严格约束LLM只能基于检索内容生成回答
- 管理员后台：知识库管理、查询日志、系统配置
- Docker一键部署

## 项目预览

### 用户智能问答
基于 RAG 架构的精准知识检索，展示引用来源和相似度评分，支持多轮对话。

![用户问答界面](docs/images/user-chat.png)

### 管理员数据仪表盘
实时监控系统使用情况，包括知识文档数、提问次数、平均置信度、热门问题 TOP5 等关键指标。

![管理员仪表盘](docs/images/admin-dashboard.png)

## 技术栈

| 技术 | 说明 |
|------|------|
| FastAPI | 后端Web框架（异步） |
| Vue3 + Element Plus | 前端框架 |
| LangChain + Chroma | RAG引擎 + 向量数据库 |
| MySQL + SQLAlchemy | 数据库 |
| Docker + Nginx | 容器化部署 |

## 项目结构

```
NovaTech企业新员工智能知识助/
├── backend/                    # 后端代码
│   ├── api/routes/             # API路由
│   ├── config/                 # 配置管理
│   ├── core/                   # 核心业务（RAG引擎）
│   ├── db/                     # 数据库
│   ├── schemas/                # 数据模型
│   ├── scripts/                # 脚本工具
│   ├── services/               # 服务层
│   ├── utils/                  # 工具函数
│   ├── app.py                  # 应用工厂
│   └── run.py                  # 启动脚本
├── frontend/                   # 前端代码
│   ├── src/views/              # Vue组件
│   ├── src/api/                # API封装
│   └── vite.config.js          # Vite配置
├── knowledge_base/             # 知识库文档
├── models/                     # Embedding模型
├── .env                        # 环境变量
├── requirements.txt            # Python依赖
├── Dockerfile                  # 后端Docker配置
├── Dockerfile.frontend         # 前端Docker配置
├── docker-compose.yml          # Docker Compose
└── nginx.conf                  # Nginx配置
```

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置环境变量

编辑 `.env` 文件：

```
DEEPSEEK_API_KEY=your_api_key
```

### 3. 索引知识库

```bash
python backend/scripts/index_knowledge.py
```

### 4. 启动服务

```bash
python backend/run.py user     # 用户端 (端口5000)
python backend/run.py admin    # 管理端 (端口5001)
python backend/run.py all      # 双端启动
```

### 5. Docker部署

```bash
docker-compose up -d
```

## API接口

### 用户端 (端口5000)

| 接口 | 方法 | 说明 |
|------|------|------|
| `/api/v1/query` | POST | 知识查询 |
| `/api/v1/hot_topics` | GET | 热门问题 |
| `/api/v1/knowledge/overview` | GET | 知识库概览 |
| `/api/v1/health` | GET | 健康检查 |
| `/api/v1/download/pdf/{filename}` | GET | PDF下载 |

### 管理端 (端口5001)

| 接口 | 方法 | 说明 |
|------|------|------|
| `/admin/login` | POST | 管理员登录 |
| `/admin/dashboard` | GET | 数据概览 |
| `/admin/knowledge-base` | GET | 知识库列表 |
| `/admin/knowledge-base/upload` | POST | 上传文档 |
| `/admin/knowledge-base/{filename}` | DELETE | 删除文档 |
| `/admin/query-logs` | GET | 查询日志 |

## 管理后台

访问 `http://localhost:5001`，默认账号：admin / admin123

## 前端开发

```bash
cd frontend
npm install
npm run dev
```

前端开发服务器运行在 `http://localhost:3000`，自动代理API请求。
