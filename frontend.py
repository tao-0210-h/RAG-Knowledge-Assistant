import streamlit as st
import requests
import json
import time

# =========================
# 配置
# =========================
API_URL = "http://localhost:5000"
MAX_RETRIES = 3
REQUEST_TIMEOUT = 30

# =========================
# 页面配置
# =========================
st.set_page_config(
    page_title="NovaTech 智能知识助手",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =========================
# 自定义样式
# =========================
st.markdown("""
<style>
    /* 卡片样式 */
    .card {
        background: #ffffff;
        border-radius: 12px;
        padding: 16px;
        box-shadow: 0 2px 8px rgba(0,0,0,0.08);
        margin-bottom: 12px;
        border: 1px solid #e8e8e8;
    }
    
    .card-header {
        font-weight: 600;
        color: #1f2937;
        margin-bottom: 12px;
        font-size: 16px;
    }
    
    .card-content {
        color: #4b5563;
        font-size: 14px;
    }
    
    /* 来源卡片 */
    .source-card {
        background: #f9fafb;
        border-radius: 8px;
        padding: 12px;
        margin-bottom: 8px;
        border-left: 4px solid #3b82f6;
    }
    
    .source-card-used {
        border-left-color: #10b981;
        background: #f0fdf4;
    }
    
    /* 可信度指示器 */
    .confidence-high { color: #10b981; }
    .confidence-medium { color: #f59e0b; }
    .confidence-low { color: #ef4444; }
    
    /* 按钮样式 */
    .btn-primary {
        background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%);
        color: white;
        border: none;
        border-radius: 8px;
        padding: 8px 16px;
        font-weight: 500;
    }
    
    .btn-secondary {
        background: #f3f4f6;
        color: #374151;
        border: none;
        border-radius: 8px;
        padding: 8px 16px;
    }
    
    /* 滚动条样式 */
    ::-webkit-scrollbar {
        width: 6px;
        height: 6px;
    }
    ::-webkit-scrollbar-track {
        background: #f1f1f1;
        border-radius: 3px;
    }
    ::-webkit-scrollbar-thumb {
        background: #c1c1c1;
        border-radius: 3px;
    }
    ::-webkit-scrollbar-thumb:hover {
        background: #a1a1a1;
    }
    
    /* 禁用按钮样式 */
    button:disabled {
        opacity: 0.5 !important;
        cursor: not-allowed !important;
    }
</style>
""", unsafe_allow_html=True)

# =========================
# 初始化会话状态
# =========================
if "messages" not in st.session_state:
    st.session_state.messages = []
if "is_processing" not in st.session_state:
    st.session_state.is_processing = False
if "processing_question" not in st.session_state:
    st.session_state.processing_question = None
if "input_key" not in st.session_state:
    st.session_state.input_key = 0
if "current_result" not in st.session_state:
    st.session_state.current_result = None
if "hot_topics" not in st.session_state:
    st.session_state.hot_topics = []
if "knowledge_overview" not in st.session_state:
    st.session_state.knowledge_overview = {}

# =========================
# 工具函数
# =========================
def get_hot_topics():
    """获取热门问题"""
    try:
        response = requests.get(f"{API_URL}/hot_topics?limit=9", timeout=5)
        if response.status_code == 200:
            return response.json().get("hot_topics", [])
    except Exception as e:
        print(f"Error getting hot topics: {e}")
    return [
        "公司年假有多少天？",
        "报销流程是什么？",
        "工作时间是怎样的？",
        "社保缴纳比例是多少？",
        "培训机会有哪些？",
        "节日福利有哪些？"
    ]

def get_knowledge_overview():
    """获取知识库概览"""
    try:
        response = requests.get(f"{API_URL}/knowledge/overview", timeout=5)
        if response.status_code == 200:
            return response.json()
    except Exception as e:
        print(f"Error getting knowledge overview: {e}")
    return {"total_chunks": 0, "total_documents": 0, "document_list": []}

def query_api_sync(question):
    """同步调用API查询（用于按钮点击）"""
    # 防止重复请求
    if st.session_state.is_processing:
        print(f"[Frontend] Already processing: {st.session_state.processing_question}")
        return None
    
    st.session_state.is_processing = True
    st.session_state.processing_question = question
    
    try:
        print(f"[Frontend] Querying: {question}")
        start_time = time.time()
        
        response = requests.post(
            f"{API_URL}/api/v1/query",
            json={"question": question},
            timeout=REQUEST_TIMEOUT
        )
        
        elapsed = time.time() - start_time
        print(f"[Frontend] Query completed in {elapsed:.2f}s")
        
        if response.status_code == 200:
            return response.json()
        else:
            print(f"[Frontend] API error: {response.status_code}")
            return None
    except Exception as e:
        print(f"[Frontend] Error querying API: {e}")
        return None
    finally:
        st.session_state.is_processing = False
        st.session_state.processing_question = None

def process_query(question):
    """处理查询请求"""
    if st.session_state.is_processing:
        print(f"[Frontend] Rejected duplicate request: {question}")
        return
    
    result = query_api_sync(question)
    
    if result:
        st.session_state.current_result = result
        
        # 添加消息
        st.session_state.messages.append({
            "role": "user",
            "content": question,
            "time": time.strftime("%H:%M")
        })
        st.session_state.messages.append({
            "role": "assistant",
            "content": result.get("answer", ""),
            "time": time.strftime("%H:%M"),
            "confidence": result.get("confidence", 0),
            "sources": result.get("sources", []),
            "related_questions": result.get("related_questions", []),
            "status": result.get("status", "success")
        })
        
        # 更新热门话题
        st.session_state.hot_topics = result.get("related_questions", [])
    else:
        st.session_state.messages.append({
            "role": "assistant",
            "content": "查询失败，请稍后重试",
            "time": time.strftime("%H:%M"),
            "confidence": 0,
            "sources": [],
            "related_questions": [],
            "status": "failed"
        })

def render_confidence(confidence):
    """渲染可信度评分"""
    if confidence >= 80:
        return "高可信度", "high"
    elif confidence >= 50:
        return "中可信度", "medium"
    else:
        return "低可信度", "low"

def truncate_text(text, max_length=100):
    """截断文本"""
    if len(text) > max_length:
        return text[:max_length] + "..."
    return text

# =========================
# 主界面 - 三栏布局
# =========================

# 侧边栏（知识库概览）
with st.sidebar:
    st.markdown("### 📚 知识库")
    
    # 知识库统计卡片（只加载一次）
    if not st.session_state.knowledge_overview:
        with st.spinner("加载知识库概览..."):
            st.session_state.knowledge_overview = get_knowledge_overview()
    
    overview = st.session_state.knowledge_overview
    
    with st.container():
        st.markdown("""
        <div class="card">
            <div class="card-header">📊 知识库概览</div>
            <div class="card-content">
                <p>📄 文档数: <strong>{}</strong></p>
                <p>🧩 Chunk数: <strong>{}</strong></p>
            </div>
        </div>
        """.format(overview.get("total_documents", 0), overview.get("total_chunks", 0)), unsafe_allow_html=True)
    
    # 文档列表
    docs = overview.get("document_list", [])
    if docs:
        st.markdown("""
        <div class="card">
            <div class="card-header">📁 文档列表</div>
            <div class="card-content">
        """, unsafe_allow_html=True)
        
        for doc in docs[:5]:
            st.markdown(f"- {doc}")
        
        if len(docs) > 5:
            st.markdown(f"还有 {len(docs) - 5} 个文档...")
        
        st.markdown("</div></div>", unsafe_allow_html=True)
    
    # 热门问题
    st.markdown("---")
    st.markdown("### 🔥 热门问题")
    
    # 只加载一次热门话题
    if not st.session_state.hot_topics:
        with st.spinner("加载热门问题..."):
            st.session_state.hot_topics = get_hot_topics()
    
    col1, col2 = st.columns([4, 1])
    with col1:
        st.markdown("快速提问")
    with col2:
        if st.button("🔄", key="refresh_hot", use_container_width=True):
            with st.spinner("刷新中..."):
                st.session_state.hot_topics = get_hot_topics()
    
    # 热门问题按钮
    for i, topic in enumerate(st.session_state.hot_topics[:6]):
        disabled = st.session_state.is_processing
        btn_key = f"hot_{i}_{st.session_state.input_key}"
        
        if st.button(
            f"💬 {truncate_text(topic, 20)}",
            key=btn_key,
            use_container_width=True,
            disabled=disabled
        ):
            with st.spinner("处理中..."):
                process_query(topic)
                st.session_state.input_key += 1

# 主内容区（对话区域）
main_content = st.container()

with main_content:
    st.markdown("""
    <div class="card">
        <div class="card-header" style="display: flex; align-items: center; gap: 8px;">
            <span style="font-size: 24px;">🤖</span>
            <span>NovaTech 智能知识助手</span>
            <span style="margin-left: auto; font-size: 12px; color: #9ca3af;">v1.0</span>
        </div>
        <div class="card-content" style="color: #6b7280; font-size: 13px;">
            基于知识库的智能问答系统 · 纯RAG架构 · 防幻觉机制
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    # 消息列表
    messages_container = st.container()
    
    with messages_container:
        if st.session_state.messages:
            for idx, msg in enumerate(st.session_state.messages):
                if msg["role"] == "user":
                    st.markdown(f"""
                    <div style="display: flex; gap: 12px; margin-bottom: 16px;">
                        <div style="width: 36px; height: 36px; border-radius: 50%; background: linear-gradient(135deg, #6366f1 0%, #8b5cf6 100%); display: flex; align-items: center; justify-content: center; color: white; font-weight: bold; flex-shrink: 0;">
                            U
                        </div>
                        <div style="flex: 1;">
                            <div style="display: flex; align-items: center; gap: 8px; margin-bottom: 4px;">
                                <span style="font-weight: 600; color: #1f2937;">用户</span>
                                <span style="font-size: 12px; color: #9ca3af;">{msg['time']}</span>
                            </div>
                            <div style="background: #f3f4f6; border-radius: 0 12px 12px 12px; padding: 12px; color: #374151;">
                                {msg['content']}
                            </div>
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
                else:
                    # AI回答卡片
                    confidence = msg.get("confidence", 0)
                    conf_label, conf_level = render_confidence(confidence)
                    is_no_result = msg.get("status") == "no_result"
                    
                    st.markdown(f"""
                    <div style="display: flex; gap: 12px; margin-bottom: 16px;">
                        <div style="width: 36px; height: 36px; border-radius: 50%; background: linear-gradient(135deg, #10b981 0%, #34d399 100%); display: flex; align-items: center; justify-content: center; color: white; font-weight: bold; flex-shrink: 0;">
                            AI
                        </div>
                        <div style="flex: 1;">
                            <div style="display: flex; align-items: center; gap: 8px; margin-bottom: 8px;">
                                <span style="font-weight: 600; color: #1f2937;">智能助手</span>
                                <span style="font-size: 12px; color: #9ca3af;">{msg['time']}</span>
                                <span style="font-size: 12px; padding: 2px 8px; border-radius: 10px; background: {'#d1fae5' if conf_level == 'high' else '#fef3c7' if conf_level == 'medium' else '#fee2e2'}; color: {'#065f46' if conf_level == 'high' else '#92400e' if conf_level == 'medium' else '#991b1b'};">
                                    {'🟢' if conf_level == 'high' else '🟡' if conf_level == 'medium' else '🔴'} {confidence}%
                                </span>
                            </div>
                            <div style="background: {'#fef2f2' if is_no_result else '#ffffff'}; border: 1px solid {'#fecaca' if is_no_result else '#e5e7eb'}; border-radius: 12px; padding: 16px; color: {'#dc2626' if is_no_result else '#374151'};">
                                {msg['content']}
                            </div>
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
        else:
            st.markdown("""
            <div style="text-align: center; padding: 60px 20px; color: #9ca3af;">
                <div style="font-size: 48px; margin-bottom: 16px;">👋</div>
                <h3 style="color: #374151; margin-bottom: 8px;">欢迎使用智能知识助手</h3>
                <p>请在下方输入框中提出您的问题，或点击左侧热门问题快速开始</p>
            </div>
            """, unsafe_allow_html=True)
    
    # 输入区域
    st.markdown("---")
    col_input, col_send = st.columns([4, 1])
    
    with col_input:
        question = st.text_input(
            "请输入您的问题",
            placeholder="例如：公司年假有多少天？",
            key=f"question_input_{st.session_state.input_key}",
            disabled=st.session_state.is_processing,
            label_visibility="collapsed"
        )
    
    with col_send:
        send_button = st.button(
            "🚀 发送",
            disabled=st.session_state.is_processing or not question.strip(),
            use_container_width=True
        )
    
    if send_button and question.strip() and not st.session_state.is_processing:
        with st.spinner("正在查询知识库..."):
            process_query(question)
            st.session_state.input_key += 1

# 右侧面板（来源/统计）
right_panel = st.container()

with right_panel:
    st.markdown("### 📊 查询详情")
    
    if st.session_state.current_result:
        result = st.session_state.current_result
        
        # 状态概览卡片
        st.markdown("""
        <div class="card">
            <div class="card-header">📈 查询状态</div>
            <div class="card-content">
                <div style="display: grid; grid-template-columns: repeat(2, 1fr); gap: 12px;">
                    <div style="background: #f3f4f6; padding: 12px; border-radius: 8px;">
                        <div style="font-size: 20px; font-weight: bold; color: #374151;">{}</div>
                        <div style="font-size: 12px; color: #6b7280;">检索到Chunk</div>
                    </div>
                    <div style="background: #f3f4f6; padding: 12px; border-radius: 8px;">
                        <div style="font-size: 20px; font-weight: bold; color: #374151;">{}</div>
                        <div style="font-size: 12px; color: #6b7280;">引用Chunk</div>
                    </div>
                </div>
            </div>
        </div>
        """.format(len(result.get("retrieved_chunks", [])), len(result.get("used_chunks", []))), unsafe_allow_html=True)
        
        # 可信度评估卡片
        confidence = result.get("confidence", 0)
        conf_label, conf_level = render_confidence(confidence)
        
        st.markdown("""
        <div class="card">
            <div class="card-header">🎯 可信度评估</div>
            <div class="card-content">
                <div style="margin-bottom: 8px;">
                    <div style="display: flex; justify-content: space-between; margin-bottom: 4px;">
                        <span style="font-size: 12px; color: #6b7280;">可信度</span>
                        <span style="font-size: 14px; font-weight: bold; color: {};">{}%</span>
                    </div>
                    <div style="height: 8px; background: #e5e7eb; border-radius: 4px; overflow: hidden;">
                        <div style="height: 100%; width: {}%; background: {}; border-radius: 4px;"></div>
                    </div>
                </div>
                <div style="font-size: 12px; color: #6b7280;">
                    {} - 回答基于知识库内容生成
                </div>
            </div>
        </div>
        """.format(
            "#10b981" if conf_level == "high" else "#f59e0b" if conf_level == "medium" else "#ef4444",
            confidence,
            confidence,
            "linear-gradient(90deg, #10b981, #34d399)" if conf_level == "high" else 
            "linear-gradient(90deg, #f59e0b, #fbbf24)" if conf_level == "medium" else 
            "linear-gradient(90deg, #ef4444, #f87171)",
            conf_label
        ), unsafe_allow_html=True)
        
        # 来源引用卡片
        sources = result.get("sources", [])
        used_chunks = result.get("used_chunks", [])
        
        st.markdown("""
        <div class="card">
            <div class="card-header">📚 来源引用</div>
            <div class="card-content">
        """, unsafe_allow_html=True)
        
        if sources:
            # 按相似度排序
            sorted_sources = sorted(sources, key=lambda x: x.get("similarity_score", 0), reverse=True)
            
            for src in sorted_sources:
                chunk_id = src.get("chunk_id", 0)
                source_name = src.get("source", "未知")
                content = src.get("content", "")
                similarity = src.get("similarity_score", 0)
                page = src.get("page", "未知")
                is_used = chunk_id in used_chunks
                
                with st.expander(f"{'⭐' if is_used else '📄'} {source_name} (相似度: {similarity:.3f})", expanded=is_used):
                    st.markdown(f"""
                    <div style="display: grid; grid-template-columns: repeat(2, 1fr); gap: 8px; margin-bottom: 8px;">
                        <div style="font-size: 12px;">
                            <span style="color: #6b7280;">文件:</span>
                            <span style="font-weight: 500; margin-left: 4px;">{source_name}</span>
                        </div>
                        <div style="font-size: 12px;">
                            <span style="color: #6b7280;">页码:</span>
                            <span style="font-weight: 500; margin-left: 4px;">{page}</span>
                        </div>
                        <div style="font-size: 12px;">
                            <span style="color: #6b7280;">相似度:</span>
                            <span style="font-weight: 500; margin-left: 4px;">{similarity:.4f}</span>
                        </div>
                        <div style="font-size: 12px;">
                            <span style="color: #6b7280;">状态:</span>
                            <span style="font-weight: 500; margin-left: 4px; color: {'#10b981' if is_used else '#6b7280'};">{'已引用' if is_used else '候选'}</span>
                        </div>
                    </div>
                    <div style="padding: 8px; background: {'#f0fdf4' if is_used else '#f9fafb'}; border-radius: 4px; font-size: 13px; color: #374151;">
                        {content}
                    </div>
                    """, unsafe_allow_html=True)
        else:
            st.markdown("<div style='color: #6b7280; font-size: 13px; text-align: center; padding: 16px;'>未检索到相关文档</div>", unsafe_allow_html=True)
        
        st.markdown("</div></div>", unsafe_allow_html=True)
        
        # 相关问题建议
        related_questions = result.get("related_questions", [])
        if related_questions:
            st.markdown("""
            <div class="card">
                <div class="card-header">💡 相关问题</div>
                <div class="card-content">
            """, unsafe_allow_html=True)
        
            for q in related_questions[:5]:
                btn_key = f"related_{q}_{st.session_state.input_key}"
                if st.button(f"🔗 {truncate_text(q, 25)}", key=btn_key, use_container_width=True, disabled=st.session_state.is_processing):
                    with st.spinner("处理中..."):
                        process_query(q)
                        st.session_state.input_key += 1
        
            st.markdown("</div></div>", unsafe_allow_html=True)
    else:
        st.markdown("""
        <div class="card">
            <div class="card-content" style="text-align: center; padding: 40px 20px; color: #9ca3af;">
                <div style="font-size: 32px; margin-bottom: 12px;">🔍</div>
                <p>输入问题后，这里将显示详细的查询信息</p>
                <p style="font-size: 12px; margin-top: 8px;">包括来源引用、可信度评分等</p>
            </div>
        </div>
        """, unsafe_allow_html=True)

# 底部信息
st.markdown("---")
st.caption("💡 提示：本助手严格基于知识库内容回答，无法回答时会明确说明。")
