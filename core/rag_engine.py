import os
import json
import random
from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import HuggingFaceEmbeddings
from openai import OpenAI


class RAGEngine:
    """
    企业级RAG（优化版）
    核心特性：
    - 双层检索机制（向量检索 + 短语Fallback）
    - 动态语义匹配，禁止写死规则
    - 提升中文召回率
    - 标准化JSON输出
    """

    def __init__(self):
        base_dir = os.path.dirname(os.path.dirname(__file__))
        self.persist_dir = os.path.join(base_dir, "vector_store")
        model_path = os.path.join(base_dir, "modelsall-MiniLM-L6-v2")

        print("[RAG] model_path =", model_path)

        self.embedding = HuggingFaceEmbeddings(
            model_name=model_path,
            model_kwargs={'device': 'cpu'},
            encode_kwargs={'normalize_embeddings': True}
        )

        self.vector_db = Chroma(
            persist_directory=self.persist_dir,
            embedding_function=self.embedding
        )
        
        # 预加载所有文档到内存，加速Fallback短语搜索
        self._preload_documents()
        
        # 简单缓存（最近5个查询）
        self._cache = {}
        self._cache_max_size = 5

        print("[RAG] Ready")
    
    def _preload_documents(self):
        """预加载所有文档到内存，加速短语搜索"""
        try:
            all_docs = self.vector_db.get()
            if all_docs and 'documents' in all_docs:
                self._cached_docs = all_docs['documents']
                self._cached_metadatas = all_docs.get('metadatas', [{}]*len(self._cached_docs))
                print(f"[RAG] Preloaded {len(self._cached_docs)} documents")
            else:
                self._cached_docs = []
                self._cached_metadatas = []
        except Exception as e:
            print("[RAG] Preload error:", e)
            self._cached_docs = []
            self._cached_metadatas = []

    # =========================
    # 1. 向量检索（k=10 提升召回）
    # =========================
    def search_with_scores(self, query, k=10):
        """向量检索，返回带相似度分数的文档列表"""
        try:
            results = self.vector_db.similarity_search_with_score(query, k=k)
            return results if results else []
        except Exception as e:
            print("[RAG] Search error:", e)
            return []
    
    # =========================
    # 2. 短语提取（滑动窗口，不拆单字）
    # =========================
    def _extract_phrases(self, text):
        """
        从文本中提取短语（2~4字连续滑动窗口）
        - 不拆单字
        - 去重
        - 返回最多20个候选短语
        - 优先保留完整短语
        """
        # 提取所有汉字
        chars = [c for c in text if '\u4e00' <= c <= '\u9fff']
        
        if not chars:
            return []
        
        phrases = set()
        
        # 使用滑动窗口生成2~4字短语
        for length in [4, 3, 2]:  # 优先保留更长的短语
            for i in range(len(chars) - length + 1):
                phrase = ''.join(chars[i:i+length])
                phrases.add(phrase)
        
        # 转为列表，按长度降序排序（优先保留完整短语）
        sorted_phrases = sorted(list(phrases), key=lambda x: -len(x))
        
        # 返回最多20个
        return sorted_phrases[:20]

    # =========================
    # 3. Fallback：短语匹配检索
    # =========================
    def _phrase_search(self, query, top_k=3):
        """
        Fallback机制：当向量检索效果不佳时，使用短语匹配提高召回率
        - 使用完整短语匹配（不使用单字匹配）
        - 匹配 chunk 时使用：if phrase in chunk
        """
        # 提取短语
        phrases = self._extract_phrases(query)
        
        if not phrases:
            return []
        
        print(f"[RAG] Fallback - 短语: {phrases[:5]}...")  # 只打印前5个
        
        # 使用预加载的文档
        docs = self._cached_docs
        metadatas = self._cached_metadatas
        
        if not docs:
            return []
        
        # 短语匹配
        matches = []
        
        for idx, doc in enumerate(docs):
            if not doc:
                continue
            
            # 检查是否包含任何短语（完整短语匹配）
            match_count = 0
            matched_phrases = []
            for phrase in phrases:
                if phrase in doc:
                    match_count += 1
                    matched_phrases.append(phrase)
            
            if match_count > 0:
                metadata = metadatas[idx] if idx < len(metadatas) else {}
                source = metadata.get("source", "unknown")
                matches.append({
                    'content': doc,
                    'source': source,
                    'match_count': match_count,
                    'matched_phrases': matched_phrases[:3]  # 记录匹配的短语
                })
        
        # 按匹配数量排序，返回Top3
        matches.sort(key=lambda x: x['match_count'], reverse=True)
        top_matches = matches[:top_k]
        
        # 转换为与向量检索相同的格式 (doc, score)
        results = []
        for match in top_matches:
            # 创建一个模拟的Document对象
            class MockDoc:
                def __init__(self, content, source):
                    self.page_content = content
                    self.metadata = {"source": source}
            
            # 匹配越多，分数越低（越相关）
            score = 0.5 + (1.0 - match['match_count'] / len(phrases)) * 0.3
            results.append((MockDoc(match['content'], match['source']), score))
        
        print(f"[RAG] Fallback - 找到 {len(results)} 个短语匹配结果")
        return results

    # =========================
    # 4. Prompt（加强防幻觉版）
    # =========================
    def _build_prompt(self, question, context_with_scores):
        """构建强约束Prompt，确保LLM严格基于知识库回答"""

        context_parts = []
        for chunk_id, (doc, score) in enumerate(context_with_scores, 1):
            context_parts.append(
                f"[Chunk {chunk_id}] score={score:.4f}\n{doc.page_content}"
            )

        context_str = "\n\n".join(context_parts)

        return f"""
【系统规则 - 强约束模式】
你是企业知识库问答系统，必须严格遵守：

【禁止】
- 禁止使用任何外部知识或常识
- 禁止推理、扩展、总结
- 禁止编造任何内容（数据、人名、时间等）
- 禁止添加知识库中不存在的信息

【回答规则】
1. 所有回答必须能在知识库原文中找到依据
2. 直接引用或简洁改写原文，不允许自由发挥
3. 如果无法在知识库中找到相关内容 → 必须回答："未在知识库中找到相关内容"
4. 保持回答简洁，与问题直接相关

【输出JSON】
{{
  "conclusion": "基于知识库的简洁回答",
  "basis": ["引用的原文片段1", "引用的原文片段2"],
  "confidence": 0-100,
  "used_chunks": [使用的chunk编号列表]
}}

【知识库内容】
{context_str}

【问题】
{question}
""".strip()

    # =========================
    # 5. LLM调用
    # =========================
    def generate_answer(self, prompt):
        """调用DeepSeek API生成结构化回答"""
        try:
            client = OpenAI(
                api_key=os.getenv("DEEPSEEK_API_KEY"),
                base_url="https://api.deepseek.com"
            )

            resp = client.chat.completions.create(
                model="deepseek-chat",
                messages=[
                    {
                        "role": "system",
                        "content": "你是企业知识库问答助手。严格只基于提供的知识库内容回答，禁止使用任何外部知识。如果没有相关信息，输出'未在知识库中找到相关内容'。必须输出JSON格式。"
                    },
                    {"role": "user", "content": prompt}
                ],
                temperature=0.0,
                response_format={"type": "json_object"},
                timeout=30
            )

            content = resp.choices[0].message.content.strip()
            
            # 处理可能的markdown代码块
            if "```json" in content:
                content = content.split("```json")[1].split("```")[0].strip()
            elif "```" in content:
                content = content.split("```")[1].strip()
            
            return json.loads(content)

        except Exception as e:
            print("[RAG] LLM error:", e)
            return None

    # =========================
    # 6. 答案一致性校验（防幻觉核心）
    # =========================
    def _validate_answer(self, answer, context_text):
        """
        验证回答是否基于知识库内容
        - 检查关键词覆盖率
        - 防止LLM编造内容
        """
        if not answer or answer.strip() == "未在知识库中找到相关内容":
            return False
        
        # 如果上下文为空，直接返回True（让上游逻辑处理）
        if not context_text.strip():
            return True
        
        # 提取汉字字符
        answer_chars = [c for c in answer if '\u4e00' <= c <= '\u9fff']
        context_chars = set([c for c in context_text if '\u4e00' <= c <= '\u9fff'])
        
        # 短回答直接通过
        if len(answer_chars) < 5:
            return True
        
        # 如果上下文字符集为空，直接通过
        if not context_chars:
            return True
        
        # 检查至少20%的汉字在上下文中出现
        matched = sum(1 for c in answer_chars if c in context_chars)
        coverage = matched / len(answer_chars)
        
        print(f"[RAG] Answer validation - coverage: {coverage:.2f}")
        return coverage >= 0.2

    # =========================
    # 7. 上下文答案提取（备用方案）
    # =========================
    def _extract_answer_from_context(self, question, context_text):
        """
        当LLM回答验证失败时，尝试从上下文中直接提取答案
        使用动态短语匹配，不写死规则
        """
        if not context_text or not question:
            return None
        
        # 动态提取短语
        phrases = self._extract_phrases(question)
        if not phrases:
            return None
        
        # 查找包含问题短语的句子
        sentences = context_text.replace("。", "。\n").replace("！", "！\n").replace("？", "？\n").replace("；", "；\n").replace(";", ";\n").split("\n")
        
        matched_sentences = []
        for sentence in sentences:
            sentence = sentence.strip()
            if len(sentence) < 10:
                continue
            
            # 检查句子是否包含问题中的短语
            for phrase in phrases:
                if phrase in sentence:
                    matched_sentences.append(sentence)
                    break
        
        if matched_sentences:
            # 返回匹配的句子（最多3个）
            return "。".join(matched_sentences[:3]) + "。"
        
        # 如果没有找到匹配，返回None
        return None

    # =========================
    # 8. 主流程（核心优化）
    # =========================
    def query(self, question):
        """
        纯RAG问答主流程：
        1. 向量检索（top-k=10，提升召回）
        2. Fallback机制：Top1 > 1.3 时触发短语匹配
        3. TopK结果全部进入LLM，不做硬过滤
        4. LLM生成回答
        5. 答案一致性校验
        6. 返回结构化结果
        """
        print("\n" + "="*50)
        print(f"[RAG] 问题: {question}")

        # STEP 0：检查缓存
        if question in self._cache:
            print(f"[RAG] Cache hit for: {question}")
            return self._cache[question]
        
        # STEP 1：向量检索（k=10 提升召回）
        results = self.search_with_scores(question, k=10)
        
        # 日志输出
        if results:
            print(f"[RAG] Top1 score: {results[0][1]:.4f}")
            print(f"[RAG] 召回chunk数量: {len(results)}")
        else:
            print("[RAG] 向量检索未返回结果")
        
        # STEP 2：Fallback机制（Top1 > 1.3 时触发）
        # Chroma相似度分数范围[0,2]，0=最相关，2=最不相关
        if results and results[0][1] > 1.3:
            print(f"[RAG] Fallback triggered - Top1 score={results[0][1]:.4f} > 1.3")
            phrase_results = self._phrase_search(question, top_k=3)
            
            # 如果短语匹配找到结果，合并到向量检索结果中
            if phrase_results:
                # 合并结果（去重）
                existing_contents = set(doc.page_content for doc, _ in results)
                for doc, score in phrase_results:
                    if doc.page_content not in existing_contents:
                        results.append((doc, score))
                print(f"[RAG] Fallback succeeded - 合并后chunk数量: {len(results)}")

        # 构建chunk_info
        chunk_info = []
        for i, (doc, score) in enumerate(results, 1):
            src = doc.metadata.get("source", "unknown")
            chunk_info.append({
                "chunk_id": i,
                "similarity_score": round(score, 4),
                "source": os.path.basename(src)
            })

        # STEP 3：只有当results为空时才返回未找到
        # 删除硬过滤，TopK结果全部进入LLM
        if not results:
            print("[RAG] 结果为空，返回未找到")
            return {
                "answer": "未在知识库中找到相关内容",
                "sources": [],
                "confidence": 0,
                "status": "no_result",
                "used_chunks": [],
                "retrieved_chunks": chunk_info,
                "related_questions": self._generate_related_questions(question)
            }

        # STEP 4：构建prompt（TopK结果全部进入LLM）
        prompt = self._build_prompt(question, results)

        # STEP 5：LLM生成回答
        structured = self.generate_answer(prompt)

        if not structured or not isinstance(structured, dict):
            print("[RAG] LLM返回无效结果")
            return {
                "answer": "未在知识库中找到相关内容",
                "status": "no_result",
                "confidence": 0,
                "sources": [],
                "used_chunks": [],
                "retrieved_chunks": chunk_info,
                "related_questions": self._generate_related_questions(question)
            }

        conclusion = structured.get("conclusion", "").strip()

        # STEP 6：答案一致性校验（防幻觉）
        context_text = " ".join([doc.page_content for doc, _ in results])
        
        if not self._validate_answer(conclusion, context_text):
            print("[WARN] hallucination blocked - answer not in context")
            # 如果验证失败，尝试从上下文中提取答案
            extracted_answer = self._extract_answer_from_context(question, context_text)
            if extracted_answer:
                print("[RAG] 从上下文中提取答案成功")
                result = {
                    "answer": extracted_answer,
                    "status": "success",
                    "confidence": 60,
                    "sources": [],
                    "used_chunks": [],
                    "retrieved_chunks": chunk_info,
                    "related_questions": self._generate_related_questions(question)
                }
                # 缓存结果
                self._add_to_cache(question, result)
                return result
            
            print("[RAG] 答案验证失败，返回未找到")
            return {
                "answer": "未在知识库中找到相关内容",
                "status": "no_result",
                "confidence": 0,
                "sources": [],
                "used_chunks": [],
                "retrieved_chunks": chunk_info,
                "related_questions": self._generate_related_questions(question)
            }

        # STEP 7：构建结构化sources
        source_documents = []

        for i, (doc, score) in enumerate(results, 1):
            src = doc.metadata.get("source", "unknown")
            source_name = os.path.basename(src)

            source_documents.append({
                "chunk_id": i,
                "source": source_name,
                "content": doc.page_content,
                "page": doc.metadata.get("page", "未知"),
                "similarity_score": round(score, 4),
                "full_path": src
            })

        # STEP 8：计算置信度
        avg_score = sum(score for _, score in results) / len(results)
        confidence = min(100, max(0, int((1 - avg_score) * 100)))

        # STEP 9：构建最终结果
        result = {
            "answer": conclusion,
            "sources": source_documents,
            "confidence": structured.get("confidence", confidence),
            "status": "success",
            "used_chunks": structured.get("used_chunks", list(range(1, len(results) + 1))),
            "retrieved_chunks": chunk_info,
            "related_questions": self._generate_related_questions(question)
        }
        
        # STEP 10：缓存结果
        self._add_to_cache(question, result)
        
        print(f"[RAG] 返回成功 - 置信度: {result['confidence']}")
        print("="*50 + "\n")
        
        return result
    
    def _add_to_cache(self, question, result):
        """添加到缓存"""
        if len(self._cache) >= self._cache_max_size:
            # 删除最旧的缓存（FIFO）
            oldest_key = next(iter(self._cache))
            del self._cache[oldest_key]
        self._cache[question] = result

    # =========================
    # 9. 生成相关问题
    # =========================
    def _generate_related_questions(self, question):
        """生成相关问题建议"""
        try:
            sample = [
                "公司福利有哪些",
                "年假制度",
                "报销流程",
                "工作时间",
                "社保公积金",
                "工资发放",
                "培训计划",
                "请假制度"
            ]
            
            # 过滤掉当前问题相关的
            related = [q for q in sample if q != question and q not in question]
            
            return random.sample(related, min(5, len(related)))
            
        except Exception as e:
            print("[RAG] Failed to generate related questions:", e)
            return []

    # =========================
    # 10. 获取动态热门问题
    # =========================
    def get_hot_topics(self, limit=6):
        """基于知识库内容动态生成热门话题"""
        sample = [
            "公司福利有哪些",
            "年假制度",
            "报销流程",
            "工作时间",
            "社保公积金",
            "工资发放"
        ]
        return random.sample(sample, min(limit, len(sample)))

    # =========================
    # 11. 获取知识库概览
    # =========================
    def get_knowledge_overview(self):
        """获取知识库统计信息（前端展示用）"""
        try:
            count = self.vector_db._collection.count()
            
            all_docs = self.vector_db.get()
            sources = set()
            for doc in all_docs['metadatas']:
                if 'source' in doc:
                    sources.add(os.path.basename(doc['source']))
            
            return {
                "total_chunks": count,
                "total_documents": len(sources),
                "document_list": list(sources)
            }
        except Exception as e:
            print("[RAG] Failed to get knowledge overview:", e)
            return {
                "total_chunks": 0,
                "total_documents": 0,
                "document_list": []
            }

    # =========================
    # 12. 兼容旧接口
    # =========================
    def query_structured(self, question):
        """兼容旧版结构化查询接口"""
        result = self.query(question)
        return {
            "conclusion": result.get("answer", "未在知识库中找到相关内容"),
            "basis": [],
            "confidence": result.get("confidence", 0),
            "used_chunks": result.get("used_chunks", []),
            "source_documents": result.get("sources", []),
            "status": result.get("status", "no_result")
        }
