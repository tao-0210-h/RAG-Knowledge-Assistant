"""
NovaTech 项目介绍 PDF 生成脚本
"""
from fpdf import FPDF
import os

FONT_PATH = r"C:\Windows\Fonts\simhei.ttf"
OUTPUT_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "NovaTech项目介绍.pdf")

class NovaTechPDF(FPDF):
    def __init__(self):
        super().__init__()
        self.add_font("simhei", "", FONT_PATH, uni=True)
        self.set_auto_page_break(auto=True, margin=20)

    def header(self):
        self.set_font("simhei", "", 10)
        self.set_text_color(120, 120, 120)
        self.cell(0, 8, "NovaTech 企业新员工智能知识助手 | 项目介绍文档", align="C")
        self.ln(12)
        self.set_draw_color(200, 200, 200)
        self.line(10, self.get_y(), 200, self.get_y())
        self.ln(5)

    def footer(self):
        self.set_y(-15)
        self.set_font("simhei", "", 8)
        self.set_text_color(150, 150, 150)
        self.cell(0, 10, f"- {self.page_no} -", align="C")

    def chapter_title(self, title, level=1):
        self.set_font("simhei", "", 16 if level == 1 else 13)
        self.set_text_color(30, 60, 120)
        self.cell(0, 12, title, new_x="LMARGIN", new_y="NEXT")
        self.set_draw_color(30, 60, 120)
        self.set_line_width(0.6)
        self.line(10, self.get_y(), 80, self.get_y())
        self.ln(8)
        self.set_line_width(0.2)

    def body_text(self, text):
        self.set_font("simhei", "", 10)
        self.set_text_color(50, 50, 50)
        self.multi_cell(0, 7, text)
        self.ln(3)

    def bullet_point(self, text):
        self.set_font("simhei", "", 10)
        self.set_text_color(50, 50, 50)
        x = self.get_x()
        self.cell(8, 7, "-")
        self.multi_cell(0, 7, text)
        self.ln(1)

    def kv_line(self, key, value):
        self.set_font("simhei", "", 10)
        self.set_text_color(80, 80, 80)
        self.cell(40, 7, key)
        self.set_text_color(30, 60, 120)
        self.cell(0, 7, value, new_x="LMARGIN", new_y="NEXT")
        self.ln(1)


def generate():
    pdf = NovaTechPDF()
    pdf.add_page()

    # ========== 封面 ==========
    pdf.ln(30)
    pdf.set_font("simhei", "", 32)
    pdf.set_text_color(30, 60, 120)
    pdf.cell(0, 18, "NovaTech", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("simhei", "", 20)
    pdf.cell(0, 14, "企业新员工智能知识助手", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(8)
    pdf.set_draw_color(30, 60, 120)
    pdf.set_line_width(1)
    pdf.line(70, pdf.get_y(), 140, pdf.get_y())
    pdf.set_line_width(0.2)
    pdf.ln(12)
    pdf.set_font("simhei", "", 12)
    pdf.set_text_color(100, 100, 100)
    pdf.cell(0, 8, "Project Introduction Document", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 8, "AI-Powered RAG Knowledge Assistant", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(20)

    # 项目信息
    pdf.set_font("simhei", "", 10)
    pdf.set_text_color(80, 80, 80)
    info = [
        ("项目类型：", "AI 应用 / RAG 知识问答系统"),
        ("技术架构：", "Vue3 + FastAPI + Chroma + DeepSeek"),
        ("文档版本：", "V4.0"),
        ("编制日期：", "2026年7月"),
    ]
    for k, v in info:
        pdf.kv_line(k, v)

    # ========== 第1章：项目背景 ==========
    pdf.add_page()
    pdf.chapter_title("一、项目背景")
    pdf.body_text(
        "NovaTech 企业新员工智能知识助手是一个基于 RAG（检索增强生成）技术的智能问答系统，"
        "旨在解决企业新员工入职培训中的知识获取问题。"
    )
    pdf.body_text(
        "新员工在入职初期面临大量制度、流程、政策需要学习，传统的翻阅手册方式效率低下。"
        "本项目通过构建 AI 智能问答系统，让新员工可以用自然语言提问，系统自动检索知识库并生成精准答案。"
    )

    pdf.chapter_title("1.1 核心价值", level=2)
    values = [
        "降低新员工获取知识的门槛，提升入职效率",
        "通过 AI 问答替代传统文档查阅，提升体验",
        "沉淀企业知识资产，避免知识流失",
        "支持管理员后台，实现知识库的动态管理",
    ]
    for v in values:
        pdf.bullet_point(v)

    pdf.chapter_title("1.2 用户画像", level=2)
    pdf.body_text("主要用户：企业新入职员工（0-6个月工龄）")
    pdf.body_text("使用场景：")
    scenarios = [
        "新员工想了解公司考勤制度",
        "查询报销流程和标准",
        "了解福利待遇细节",
        "熟悉员工手册中的各项规定",
    ]
    for s in scenarios:
        pdf.bullet_point(s)

    # ========== 第2章：技术架构 ==========
    pdf.add_page()
    pdf.chapter_title("二、技术架构")

    pdf.chapter_title("2.1 整体架构", level=2)
    pdf.body_text("前端：Vue 3 + Vite + Element Plus")
    pdf.body_text("后端：FastAPI + SQLAlchemy + Pydantic")
    pdf.body_text("向量库：Chroma（轻量级嵌入式向量数据库）")
    pdf.body_text("嵌入模型：sentence-transformers/all-MiniLM-L6-v2")
    pdf.body_text("LLM：DeepSeek-V1（大语言模型）")
    pdf.body_text("数据库：SQLite（用户管理 + 日志记录）")

    pdf.chapter_title("2.2 架构分层", level=2)
    pdf.body_text("表现层（Presentation）：")
    pdf.set_font("simhei", "", 9)
    for item in ["  - 用户端：登录、AI 问答、历史记录、我的收藏", "  - 管理员端：数据统计、知识库管理、用户管理"]:
        pdf.cell(0, 6, item, new_x="LMARGIN", new_y="NEXT")
    pdf.ln(3)
    pdf.body_text("API 层（API Layer）：")
    pdf.set_font("simhei", "", 9)
    for item in ["  - RESTful API 设计，JWT Token 认证", "  - 路由分离：用户路由 + 管理员路由"]:
        pdf.cell(0, 6, item, new_x="LMARGIN", new_y="NEXT")
    pdf.ln(3)
    pdf.body_text("RAG 层（RAG Engine）：")
    pdf.set_font("simhei", "", 9)
    for item in ["  - 文档处理：PDF 解析、文本分块", "  - 向量检索：语义检索 + 关键词回退", "  - LLM 生成：答案生成 + 置信度评估"]:
        pdf.cell(0, 6, item, new_x="LMARGIN", new_y="NEXT")
    pdf.ln(3)
    pdf.body_text("数据层（Data Layer）：")
    pdf.set_font("simhei", "", 9)
    for item in ["  - Chroma 向量库：存储嵌入向量", "  - SQLite 关系库：用户、文档、日志", "  - 知识库文件：PDF 文档原始存储"]:
        pdf.cell(0, 6, item, new_x="LMARGIN", new_y="NEXT")

    pdf.chapter_title("2.3 技术选型说明", level=2)
    pdf.body_text("FastAPI：异步框架，自动生成 OpenAPI 文档，性能优异。")
    pdf.body_text("Chroma：轻量级向量数据库，无需独立服务，适合中小规模知识库。")
    pdf.body_text("DeepSeek：国产大模型，中文理解能力强，API 调用成本低。")
    pdf.body_text("Vue 3：组合式 API，开发效率高，生态完善。")

    # ========== 第3章：RAG 流程 ==========
    pdf.add_page()
    pdf.chapter_title("三、RAG 核心流程")

    pdf.chapter_title("3.1 数据入库流程", level=2)
    steps = [
        "1. 管理员上传知识库文档（PDF 格式）",
        "2. 系统使用 pypdf 解析 PDF 文本",
        "3. 按语义段落进行文本分块（Chunking）",
        "4. 使用 all-MiniLM-L6-v2 生成文本嵌入向量",
        "5. 向量存入 Chroma 向量数据库",
        "6. 文档元数据存入 SQLite 关系库",
    ]
    for s in steps:
        pdf.bullet_point(s)

    pdf.chapter_title("3.2 查询问答流程", level=2)
    steps = [
        "1. 用户在前端输入自然语言问题",
        "2. 前端通过 API 将问题发送到后端",
        "3. 后端将问题转换为嵌入向量",
        "4. 在 Chroma 中检索最相似的 Top-K 文档分块",
        "5. 双路召回：向量语义检索 + 关键词匹配回退",
        "6. 将检索到的上下文与问题组装成 Prompt",
        "7. 调用 DeepSeek LLM 生成答案",
        "8. 对答案进行置信度评估和来源标注",
        "9. 返回答案、来源文档、相似度给前端",
    ]
    for s in steps:
        pdf.bullet_point(s)

    pdf.chapter_title("3.3 关键优化策略", level=2)
    pdf.body_text("双路召回：向量语义检索 + 关键词回退，提升召回率。")
    pdf.body_text("答案验证：对 LLM 生成的答案进行覆盖度检查，低置信度时回退到原文。")
    pdf.body_text("相似度归一化：将 L2 距离归一化到 60%-100% 区间，提升用户体验。")
    pdf.body_text("历史多轮：支持上下文对话，记录完整的会话历史。")

    # ========== 第4章：功能模块 ==========
    pdf.add_page()
    pdf.chapter_title("四、功能模块")

    pdf.chapter_title("4.1 用户端功能", level=2)
    pdf.body_text("用户登录 / 注册")
    pdf.set_font("simhei", "", 9)
    for item in ["  - 支持用户名密码登录", "  - JWT Token 认证", "  - 自动登录状态保持"]:
        pdf.cell(0, 6, item, new_x="LMARGIN", new_y="NEXT")
    pdf.ln(2)

    pdf.body_text("AI 智能问答")
    pdf.set_font("simhei", "", 9)
    for item in ["  - 自然语言提问", "  - 流式答案展示", "  - 来源文档引用", "  - 置信度显示", "  - 相关问题推荐"]:
        pdf.cell(0, 6, item, new_x="LMARGIN", new_y="NEXT")
    pdf.ln(2)

    pdf.body_text("历史记录管理")
    pdf.set_font("simhei", "", 9)
    for item in ["  - 查看历史对话", "  - 删除历史记录", "  - 会话切换"]:
        pdf.cell(0, 6, item, new_x="LMARGIN", new_y="NEXT")
    pdf.ln(2)

    pdf.body_text("我的收藏")
    pdf.set_font("simhei", "", 9)
    for item in ["  - 收藏重要问答", "  - 收藏列表查看", "  - 取消收藏"]:
        pdf.cell(0, 6, item, new_x="LMARGIN", new_y="NEXT")
    pdf.ln(2)

    pdf.chapter_title("4.2 管理员端功能", level=2)
    pdf.body_text("数据统计看板")
    pdf.set_font("simhei", "", 9)
    for item in ["  - 总提问数 / 今日提问数", "  - 活跃用户统计", "  - 热门问题排行", "  - 知识覆盖率"]:
        pdf.cell(0, 6, item, new_x="LMARGIN", new_y="NEXT")
    pdf.ln(2)

    pdf.body_text("知识库管理")
    pdf.set_font("simhei", "", 9)
    for item in ["  - 上传新文档", "  - 文档列表管理", "  - 索引状态查看", "  - 文档删除"]:
        pdf.cell(0, 6, item, new_x="LMARGIN", new_y="NEXT")
    pdf.ln(2)

    pdf.body_text("用户管理")
    pdf.set_font("simhei", "", 9)
    for item in ["  - 用户列表查看", "  - 用户状态管理"]:
        pdf.cell(0, 6, item, new_x="LMARGIN", new_y="NEXT")
    pdf.ln(2)

    # ========== 第5章：项目亮点 ==========
    pdf.add_page()
    pdf.chapter_title("五、项目亮点")

    pdf.chapter_title("5.1 技术亮点", level=2)
    highlights = [
        "完整的 RAG 闭环：从文档入库到答案生成的完整链路",
        "双路召回策略：向量检索 + 关键词回退，保证召回率",
        "答案质量保障：置信度评估 + 原文回退机制",
        "流式响应：支持流式输出，提升用户体验",
        "轻量部署：Chroma + SQLite，无需复杂运维",
        "双端架构：用户端 + 管理端，完整业务闭环",
    ]
    for h in highlights:
        pdf.bullet_point(h)

    pdf.chapter_title("5.2 产品亮点", level=2)
    pdf.body_text("用户体验：")
    pdf.set_font("simhei", "", 9)
    for item in ["  - 简洁的对话界面，降低使用门槛", "  - 来源可追溯，答案有据可查", "  - 相关问题推荐，引导深入探索"]:
        pdf.cell(0, 6, item, new_x="LMARGIN", new_y="NEXT")
    pdf.ln(3)
    pdf.body_text("管理体验：")
    pdf.set_font("simhei", "", 9)
    for item in ["  - 可视化数据看板", "  - 一键上传知识库", "  - 实时统计分析"]:
        pdf.cell(0, 6, item, new_x="LMARGIN", new_y="NEXT")

    # ========== 第6章：项目复盘 ==========
    pdf.ln(5)
    pdf.chapter_title("六、项目复盘")

    pdf.chapter_title("6.1 收获与成长", level=2)
    pdf.body_text("AI 产品能力：")
    pdf.set_font("simhei", "", 9)
    for item in ["  - 深入理解 RAG 技术的完整链路", "  - 掌握 Prompt Engineering 的实战技巧", "  - 理解 LLM 应用的工程化落地方法"]:
        pdf.cell(0, 6, item, new_x="LMARGIN", new_y="NEXT")
    pdf.ln(3)
    pdf.body_text("全栈开发能力：")
    pdf.set_font("simhei", "", 9)
    for item in ["  - 前后端联调经验（Vue3 + FastAPI）", "  - 向量数据库 Chroma 的使用", "  - 数据库设计和 API 设计"]:
        pdf.cell(0, 6, item, new_x="LMARGIN", new_y="NEXT")
    pdf.ln(3)
    pdf.body_text("产品思维：")
    pdf.set_font("simhei", "", 9)
    for item in ["  - 从用户痛点出发设计 AI 产品", "  - 技术方案与产品需求的平衡", "  - MVP 到产品的迭代思路"]:
        pdf.cell(0, 6, item, new_x="LMARGIN", new_y="NEXT")

    pdf.chapter_title("6.2 不足与改进方向", level=2)
    pdf.body_text("当前局限：")
    pdf.set_font("simhei", "", 9)
    for item in ["  - 知识库规模有限，需持续扩充", "  - 仅支持文本模态，未来可扩展图片/表格", "  - 个性化推荐尚不完善", "  - 缺少多语言支持"]:
        pdf.cell(0, 6, item, new_x="LMARGIN", new_y="NEXT")
    pdf.ln(3)
    pdf.body_text("未来规划：")
    pdf.set_font("simhei", "", 9)
    for item in ["  - 接入更多知识数据源", "  - 引入多模态能力", "  - 增加数据分析和报表功能", "  - 支持移动端适配"]:
        pdf.cell(0, 6, item, new_x="LMARGIN", new_y="NEXT")

    # ========== 附录 ==========
    pdf.ln(10)
    pdf.set_draw_color(200, 200, 200)
    pdf.line(10, pdf.get_y(), 200, pdf.get_y())
    pdf.ln(10)
    pdf.chapter_title("附录：系统使用说明", level=2)

    pdf.set_font("simhei", "", 10)
    pdf.set_text_color(50, 50, 50)
    pdf.cell(0, 8, "用户端地址：http://localhost:3000", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 8, "后端 API：http://localhost:5000", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 8, "管理员端：http://localhost:3000/#/admin/login", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(5)
    pdf.cell(0, 8, "测试账号：", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 8, "  普通用户：testuser / test123456", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 8, "  管理员：  admin / admin123", new_x="LMARGIN", new_y="NEXT")

    # 保存
    output = os.path.abspath(OUTPUT_PATH)
    pdf.output(output)
    print(f"PDF 已生成: {output}")


if __name__ == "__main__":
    generate()
