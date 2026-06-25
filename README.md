# NovaTech 企业新员工智能知识助手

基于 LangChain + DeepSeek + Streamlit 构建的企业新员工智能知识问答系统。

## 功能特性

- 📚 基于企业知识库的智能问答
- 🔍 支持 PDF 文档解析与检索
- 🧠 RAG (Retrieval-Augmented Generation) 技术
- 🎨 简洁美观的 Web 前端界面
- 📊 来源文档可追溯展示
- 🔥 热门问题快捷提问

## 技术架构

```
┌─────────────────────────────────────────────────────────────┐
│                    Streamlit 前端                          │
│  (用户界面、问题输入、答案展示、来源文档)                    │
└───────────────────────────┬─────────────────────────────────┘
                            │ HTTP POST /query
                            ▼
┌─────────────────────────────────────────────────────────────┐
│                     Flask API                              │
│  (接收请求、调用 RetrievalQA、返回结果)                     │
└───────────────────────────┬─────────────────────────────────┘
                            │
            ┌───────────────┴───────────────┐
            ▼                               ▼
┌───────────────────┐           ┌─────────────────────┐
│   Chroma 向量库    │           │   DeepSeek LLM      │
│  (存储文档向量)    │           │  (生成回答)         │
└───────────────────┘           └─────────────────────┘
```

## 项目目录结构

```
NovaTech企业新员工智能知识助手/
├── knowledge_base/          # 知识库目录（存放PDF文档）
│   ├── 员工手册.pdf
│   ├── 考勤制度.pdf
│   ├── 报销制度.pdf
│   └── 福利制度.pdf
├── test_data/               # 测试数据目录
│   └── 测试问题.xlsx
├── vector_store/            # 向量数据库存储目录（自动生成）
├── app.py                   # Flask API 服务
├── frontend.py              # Streamlit 前端页面
├── build_vector_db.py       # 向量数据库构建脚本
├── requirements.txt         # 依赖列表
├── .env                     # 环境变量配置
└── README.md                # 项目说明文档
```

## 安装步骤

```bash
# 安装依赖
pip install -r requirements.txt
```

## API 配置

在 `.env` 文件中配置 DeepSeek API 密钥：

```env
DEEPSEEK_API_KEY=your_deepseek_api_key_here
DEEPSEEK_API_BASE=https://api.deepseek.com/v1
```

获取 DeepSeek API 密钥：[https://platform.deepseek.com/](https://platform.deepseek.com/)

## 向量库构建

```bash
# 构建/更新向量数据库
python build_vector_db.py
```

该脚本会：
1. 加载 `knowledge_base/` 目录下的所有 PDF 文件
2. 使用中文优化的文本分割器进行文档分割
3. 将文档向量化并存储到 `vector_store/` 目录

## 启动方式

**步骤 1：启动 Flask API 服务**

```bash
python app.py
```

服务将在 `http://localhost:5000` 启动。

**步骤 2：启动 Streamlit 前端**

```bash
streamlit run frontend.py
```

前端将在浏览器中打开，默认地址：`http://localhost:8501`

## API 接口

### 查询接口

**POST** `/query`

请求体：
```json
{
    "question": "你的问题"
}
```

响应：
```json
{
    "question": "你的问题",
    "answer": "AI 回答内容",
    "source_documents": [
        {
            "document_name": "文档名称.pdf",
            "content": "引用内容片段...",
            "page": "页码"
        }
    ]
}
```

### 健康检查

**GET** `/health`

响应：
```json
{"status": "ok"}
```

## 使用说明

1. 在前端页面输入框中输入问题
2. 点击「发送」按钮或按回车键
3. 等待 AI 生成回答
4. 查看来源文档（可展开查看详细内容）
5. 也可以点击热门问题快速提问

## 技术栈

| 技术 | 版本 | 说明 |
|------|------|------|
| Flask | 2.3.3 | Web API 框架 |
| LangChain | 0.1.10 | LLM 应用开发框架 |
| langchain-openai | 0.1.6 | OpenAI 兼容 API 支持 |
| Chroma | 0.4.22 | 向量数据库 |
| sentence-transformers | 2.2.2 | 嵌入模型 |
| PyPDF | 4.1.0 | PDF 文档解析 |
| Streamlit | 1.32.2 | Web 前端框架 |
| python-dotenv | 1.0.0 | 环境变量管理 |

## 注意事项

1. 确保 Python 版本 >= 3.8
2. 首次运行需要下载嵌入模型（约 400MB）
3. 建议在构建向量库前确保 `knowledge_base/` 目录有 PDF 文件
4. DeepSeek API 需要有效的 API 密钥

## 项目截图

项目运行后，前端界面包含：
- 热门问题快捷按钮
- 问题输入框
- AI 回答展示区域
- 来源文档展开区域
