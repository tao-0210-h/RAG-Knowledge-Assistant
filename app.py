from flask import Flask, request, jsonify, send_from_directory
from core.rag_engine import RAGEngine
import json
import sys
import os

app = Flask(__name__)
rag = RAGEngine()   # 启动时加载向量库

# 知识库目录
KNOWLEDGE_BASE_DIR = "./knowledge_base"

# ============================================
# 产品级API：标准化输出结构
# ============================================

@app.route("/api/v1/query", methods=["POST"])
def api_v1_query():
    """
    产品级查询接口 - 标准化输出
    返回格式：{answer, sources, confidence, related_questions}
    
    输出字段说明：
    - answer: 回答内容（字符串）
    - sources: 来源列表（包含chunk_id, source, content, page, similarity_score）
    - confidence: 可信度评分（0-100）
    - related_questions: 相关问题建议（数组）
    - status: 状态码（success/failed/no_result）
    - used_chunks: AI实际引用的chunk编号列表
    - retrieved_chunks: 所有检索到的chunk信息
    """
    try:
        # 获取问题
        if request.content_type and 'application/json' in request.content_type:
            data = request.get_data(as_text=True)
            try:
                json_data = json.loads(data)
            except:
                data_bytes = request.get_data()
                json_data = json.loads(data_bytes.decode('utf-8'))
        else:
            json_data = request.form
        
        question = json_data.get("question", "").strip()
        
        if not question:
            return jsonify({
                "answer": "请输入有效的问题",
                "sources": [],
                "confidence": 0,
                "related_questions": [],
                "status": "failed",
                "used_chunks": [],
                "retrieved_chunks": []
            }), 400
        
        # 执行纯RAG查询（直接调用新的query方法）
        print(f"[API] Processing question: {question}")
        result = rag.query(question)
        print(f"[API] Result status: {result.get('status')}")
        
        # 返回标准化响应
        return jsonify(result)
    
    except Exception as e:
        print(f"ERROR: {e}")
        return jsonify({
            "answer": f"请求处理失败: {str(e)}",
            "sources": [],
            "confidence": 0,
            "related_questions": [],
            "status": "failed",
            "used_chunks": [],
            "retrieved_chunks": []
        }), 500


# ============================================
# 兼容旧版本接口
# ============================================

@app.route("/query", methods=["POST"])
def query():
    """
    兼容旧版本查询接口
    """
    return api_v1_query()


@app.route("/query/structured", methods=["POST"])
def query_structured():
    """
    结构化查询接口（兼容旧版本）
    """
    return api_v1_query()


@app.route("/hot_topics", methods=["GET"])
def hot_topics():
    """
    获取动态热门问题
    """
    try:
        limit = request.args.get('limit', 6, type=int)
        topics = rag.get_hot_topics(limit=limit)
        return jsonify({"hot_topics": topics})
    except Exception as e:
        print(f"ERROR: {e}")
        return jsonify({"hot_topics": []}), 500


@app.route("/knowledge/overview", methods=["GET"])
def knowledge_overview():
    """
    获取知识库概览
    """
    try:
        overview = rag.get_knowledge_overview()
        return jsonify(overview)
    except Exception as e:
        print(f"ERROR: {e}")
        return jsonify({
            "total_chunks": 0,
            "total_documents": 0,
            "document_list": []
        }), 500


@app.route("/health")
def health():
    return jsonify({"status": "ok", "version": "2.0.0"})


@app.route("/download/pdf/<filename>", methods=["GET"])
def download_pdf(filename):
    try:
        if not filename.endswith(".pdf"):
            return jsonify({"error": "只允许下载PDF文件"}), 400
        
        file_path = os.path.join(KNOWLEDGE_BASE_DIR, filename)
        
        if not os.path.abspath(file_path).startswith(os.path.abspath(KNOWLEDGE_BASE_DIR)):
            return jsonify({"error": "文件路径不安全"}), 400
        
        if not os.path.exists(file_path):
            return jsonify({"error": "文件不存在"}), 404
        
        return send_from_directory(KNOWLEDGE_BASE_DIR, filename, as_attachment=True)
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ============================================
# API文档端点
# ============================================

@app.route("/api/v1/docs", methods=["GET"])
def api_docs():
    """
    API文档
    """
    docs = {
        "version": "2.0.0",
        "endpoints": {
            "/api/v1/query": {
                "method": "POST",
                "description": "产品级查询接口（纯RAG）",
                "request": {"question": "string (必填)"},
                "response": {
                    "answer": "string - 回答内容",
                    "sources": "array - 来源列表(chunk级别)",
                    "confidence": "int - 可信度评分(0-100)",
                    "related_questions": "array - 相关问题建议",
                    "status": "string - 状态(success/failed/no_result)",
                    "used_chunks": "array - AI引用的chunk编号",
                    "retrieved_chunks": "array - 所有检索到的chunk"
                }
            },
            "/hot_topics": {"method": "GET", "description": "获取动态热门问题"},
            "/knowledge/overview": {"method": "GET", "description": "知识库概览"},
            "/health": {"method": "GET", "description": "健康检查"}
        }
    }
    return jsonify(docs)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
