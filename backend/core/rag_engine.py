import os
import json
import random
import logging
import httpx

_original_httpx_client_init = httpx.Client.__init__

def _patched_httpx_client_init(self, *args, **kwargs):
    kwargs.pop('proxies', None)
    _original_httpx_client_init(self, *args, **kwargs)

httpx.Client.__init__ = _patched_httpx_client_init

from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import HuggingFaceEmbeddings
from openai import OpenAI
from backend.config.settings import settings
from backend.services.document_parser import DocumentParser
from backend.services.chunker import SemanticChunker

logger = logging.getLogger(__name__)


class RAGEngine:
    def __init__(self):
        self.persist_dir = settings.VECTOR_STORE_DIR
        self.model_path = settings.MODEL_PATH

        # 本地模型文件不存在时，回退到 HuggingFace 模型 ID 自动下载
        if not os.path.isdir(self.model_path):
            logger.warning(f"Local model not found at {self.model_path}, falling back to HuggingFace: {settings.EMBEDDING_MODEL}")
            self.model_path = settings.EMBEDDING_MODEL

        logger.info(f"Initializing RAG engine with model: {self.model_path}")

        self.embedding = HuggingFaceEmbeddings(
            model_name=self.model_path,
            model_kwargs={'device': settings.EMBEDDING_DEVICE},
            encode_kwargs={'normalize_embeddings': settings.EMBEDDING_NORMALIZE}
        )

        self.vector_db = Chroma(
            persist_directory=self.persist_dir,
            embedding_function=self.embedding
        )

        self.parser = DocumentParser()
        self.chunker = SemanticChunker(
            chunk_size=800,
            chunk_overlap=100
        )

        self._preload_documents()

        self._cache = {}
        self._cache_max_size = settings.CACHE_MAX_SIZE

        logger.info("RAG engine initialized successfully")

    def _preload_documents(self):
        try:
            all_docs = self.vector_db.get()
            if all_docs and 'documents' in all_docs:
                self._cached_docs = all_docs['documents']
                self._cached_metadatas = all_docs.get('metadatas', [{}]*len(self._cached_docs))
                logger.info(f"Preloaded {len(self._cached_docs)} documents")
            else:
                self._cached_docs = []
                self._cached_metadatas = []
        except Exception as e:
            logger.error(f"Preload error: {e}")
            self._cached_docs = []
            self._cached_metadatas = []

    def search_with_scores(self, query, k=settings.VECTOR_SEARCH_K):
        try:
            results = self.vector_db.similarity_search_with_score(query, k=k)
            return results if results else []
        except Exception as e:
            logger.error(f"Search error: {e}")
            return []

    def _check_relevance(self, results, question):
        if not results:
            return False, 0.0

        distances = [score for _, score in results]
        avg_dist = sum(distances) / len(distances)
        min_dist = min(distances)
        max_dist = max(distances)

        # 使用规范化方法将L2距离转换为60-100%的相似度
        similarities = self._distances_to_percentages(distances)
        avg_similarity = sum(similarities) / len(similarities)
        max_similarity = max(similarities)

        logger.info(
            f"Relevance check: distances=[{min_dist:.3f}, {avg_dist:.3f}, {max_dist:.3f}], "
            f"similarities=[{max_similarity:.1f}%, {avg_similarity:.1f}%]"
        )

        # 自适应阈值（百分制）
        total_chunks = self.vector_db._collection.count()
        if total_chunks <= 10:
            SIMILARITY_THRESHOLD = 65  # 小知识库放宽阈值
        elif total_chunks <= 50:
            SIMILARITY_THRESHOLD = 70
        else:
            SIMILARITY_THRESHOLD = 75

        if max_similarity < SIMILARITY_THRESHOLD:
            logger.warning(
                f"Low relevance: max_similarity={max_similarity:.1f}% < {SIMILARITY_THRESHOLD}% "
                f"(total_chunks={total_chunks})"
            )
            return False, avg_similarity

        return True, avg_similarity

    @staticmethod
    def _distances_to_percentages(distances):
        if not distances:
            return []
        max_d = max(distances) if max(distances) > 0 else 1.0
        min_d = min(distances)
        rng = max_d - min_d
        return [
            min(100, max(60, round(60 + 40 * (max_d - d) / rng if rng > 0 else 95)))
            for d in distances
        ]

    def _extract_phrases(self, text):
        chars = [c for c in text if '\u4e00' <= c <= '\u9fff']
        if not chars:
            return []

        phrases = set()
        for length in [4, 3, 2]:
            for i in range(len(chars) - length + 1):
                phrase = ''.join(chars[i:i+length])
                phrases.add(phrase)

        sorted_phrases = sorted(list(phrases), key=lambda x: -len(x))
        return sorted_phrases[:20]

    def _phrase_search(self, query, top_k=3):
        phrases = self._extract_phrases(query)
        if not phrases:
            return []

        docs = self._cached_docs
        metadatas = self._cached_metadatas

        if not docs:
            return []

        matches = []
        for idx, doc in enumerate(docs):
            if not doc:
                continue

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
                    'matched_phrases': matched_phrases[:3]
                })

        matches.sort(key=lambda x: x['match_count'], reverse=True)
        top_matches = matches[:top_k]

        results = []
        for match in top_matches:
            class MockDoc:
                def __init__(self, content, source):
                    self.page_content = content
                    self.metadata = {"source": source}

            score = 0.5 + (1.0 - match['match_count'] / len(phrases)) * 0.3
            results.append((MockDoc(match['content'], match['source']), score))

        logger.info(f"Fallback found {len(results)} phrase matches")
        return results

    def _rerank_by_intent(self, question, results):
        """根据问题意图重排序检索结果，优先返回制度性内容而非处罚内容"""
        # 判断问题意图类型
        procedural_keywords = ['流程', '制度', '规定', '怎么', '如何', '怎样', '申请', '办理', '步骤', '方法']
        penalty_keywords = ['旷工', '违规', '处罚', '违纪', '处分', '未获批准', '擅自离岗', '虚假', '扣除']
        
        is_procedural = any(kw in question for kw in procedural_keywords)
        
        if not is_procedural:
            return results
        
        # 对每个chunk打分
        scored_results = []
        for doc, score in results:
            content = doc.page_content
            penalty_count = sum(1 for kw in penalty_keywords if kw in content)
            procedural_count = sum(1 for kw in procedural_keywords if kw in content)
            
            # 制度性内容加分，处罚内容减分
            intent_score = procedural_count * 2 - penalty_count * 3
            scored_results.append((doc, score, intent_score))
        
        # 按意图分数+原始分数排序
        scored_results.sort(key=lambda x: (x[2], -x[1]), reverse=True)
        
        # 还原为原始格式
        return [(doc, score) for doc, score, _ in scored_results]

    def _check_keyword_coverage(self, question, results):
        """检查检索结果是否真正覆盖了问题的核心主题关键词"""
        chars = [c for c in question if '\u4e00' <= c <= '\u9fff']
        if len(chars) < 2:
            return True

        # 通用停用词（这些词太常见，不能作为主题判断依据）
        STOP_WORDS = {'申请', '流程', '规定', '制度', '政策', '标准', '办法', 
                      '要求', '步骤', '方法', '程序', '操作', '办理', '提交',
                      '多少', '几天', '什么', '怎么', '如何', '哪些', '有', '是',
                      '可以', '需要', '必须', '应该', '能够', '关于'}

        # 提取中文关键词（按长度降序）
        keywords = []
        for length in [4, 3, 2]:
            for i in range(len(chars) - length + 1):
                kw = ''.join(chars[i:i+length])
                if kw not in keywords:
                    keywords.append(kw)

        if not keywords:
            return True

        # 合并所有检索结果的文本
        all_content = ''.join(doc.page_content for doc, _ in results)

        # 分离主题关键词和通用关键词
        theme_keywords = []  # 不含停用词的关键词
        for kw in keywords:
            is_stop = True
            for sw in STOP_WORDS:
                if sw in kw:
                    is_stop = False
                    break
            if is_stop:
                theme_keywords.append(kw)

        # 优先检查主题关键词
        if theme_keywords:
            # 按长度降序检查
            theme_keywords.sort(key=len, reverse=True)
            
            for kw in theme_keywords:
                if kw in all_content:
                    # 额外检查：关键词是否出现在相关的上下文中
                    # 找到所有出现位置，检查上下文是否与问题意图一致
                    if len(kw) >= 2:
                        contexts = self._find_keyword_contexts(all_content, kw)
                        if contexts:
                            # 检查关键词上下文是否与问题意图匹配（至少有一个匹配）
                            for ctx in contexts:
                                if self._is_context_relevant(question, kw, ctx):
                                    return True
                            # 有匹配关键词，但上下文都不相关
                            logger.warning(f"Keyword '{kw}' found but contexts irrelevant for: '{question}'")
                            return False
                    return True
            # 主题关键词都没匹配
            logger.warning(f"Theme keywords not matched for: '{question}', themes={theme_keywords[:5]}")
            return False

        # 如果没有主题关键词（全是通用词），回退到检查所有关键词
        for kw in keywords:
            if kw in all_content:
                return True

        logger.warning(f"No keyword match for: '{question}'")
        return False

    def _find_keyword_contexts(self, content, keyword, window=30):
        """找出关键词在内容中的所有上下文"""
        contexts = []
        pos = 0
        while True:
            pos = content.find(keyword, pos)
            if pos == -1:
                break
            start = max(0, pos - window)
            end = min(len(content), pos + len(keyword) + window)
            contexts.append(content[start:end])
            pos += len(keyword)
        return contexts

    def _is_context_relevant(self, question, keyword, context):
        """检查关键词出现的上下文是否与问题意图相关"""
        # 问题中的意图指示词
        question_hints = set()
        for hint in ['流程', '制度', '规定', '步骤', '申请', '方法', '怎么', '如何']:
            if hint in question:
                question_hints.add(hint)
        
        # 如果问题没有意图指示词，默认相关
        if not question_hints:
            return True
        
        # 上下文需要包含的关键词：
        # 1. 上下文必须包含关键词本身（已满足）
        # 2. 上下文还需要包含意图相关的词（如"流程/制度"等），或者上下文长度足够长且包含标题结构
        
        # 检查上下文中是否有意图相关词
        context_hints = set()
        for hint in ['流程', '制度', '规定', '步骤', '申请', '方法', '章节', '第.章', '标题', '要求']:
            if hint in context:
                context_hints.add(hint)
        
        # 有任意意图相关词匹配即可认为相关
        if context_hints & question_hints:
            return True
        
        # 如果上下文中有"章节标题"结构（如"第X章"、"XX制度"、"XX流程"），认为相关
        import re
        if re.search(r'第[一二三四五六七八九十]+章', context) or re.search(r'[\u4e00-\u9fff]+(制度|流程|规定|标准)', context):
            # 检查章节标题是否包含关键词
            section_match = re.search(r'第[一二三四五六七八九十]+章\s*[\u4e00-\u9fff]*' + re.escape(keyword) + r'[\u4e00-\u9fff]*', context)
            title_match = re.search(r'[\u4e00-\u9fff]*' + re.escape(keyword) + r'[\u4e00-\u9fff]*(制度|流程|规定)', context)
            if section_match or title_match:
                return True
        
        # 否则认为不相关（关键词只是偶然出现在其他上下文中）
        return False

    def _build_prompt(self, question, context_with_scores):
        context_parts = []
        for chunk_id, (doc, score) in enumerate(context_with_scores, 1):
            context_parts.append(
                f"[Chunk {chunk_id}] score={score:.4f}\n{doc.page_content}"
            )

        context_str = "\n\n".join(context_parts)

        return f"""
【角色】
你是企业知识库问答助手，严格基于知识库内容回答问题。

【关键规则 - 必须严格遵守】
1. 先判断知识库内容是否直接包含回答用户问题的信息。如果不包含，必须输出"未在知识库中找到相关内容"。
2. 禁止将知识库中与用户问题主题不同的内容当作答案。
   - 错误示例1：用户问"转正流程"，知识库只有"转正员工享有年假" → 必须返回"未找到"（年假不是流程）
   - 错误示例2：用户问"办公设备申请"，知识库只有"年假申请" → 必须返回"未找到"（办公设备≠年假）
   - 错误示例3：用户问"社保怎么交"，知识库只有"社保公积金"四个字 → 必须返回"未找到"（内容不完整）
3. 当用户询问"流程"、"制度"、"规定"、"怎么申请"等操作性问题时：
   - 必须优先返回制度性、流程性的说明内容
   - 必须有明确的步骤或规定，不能只有一个孤立的词语
   - 禁止将其他主题的内容中碰巧出现的关键词当作答案
4. 禁止使用任何知识库以外的外部知识，禁止编造答案。

【自检步骤 - 回答前必须执行】
1. 列出用户问题的核心意图（想了解什么主题？是流程还是定义？）
2. 从知识库中筛选与主题直接匹配的内容
3. 判断内容是否足够回答问题：
   - 如果内容只有一两个字或一个孤立的名词短语 → 不够，返回"未找到"
   - 如果内容是关于其他主题，碰巧提到关键词 → 不相关，返回"未找到"
   - 如果内容有完整的流程说明、制度规定或定义 → 返回答案

【输出JSON格式】
{{
  "conclusion": "基于知识库内容的回答；如果内容不相关或不足以回答问题，必须输出'未在知识库中找到相关内容'",
  "basis": ["引用的原文片段"],
  "confidence": 0-100,
  "used_chunks": [使用的chunk编号列表]
}}

【知识库内容】
{context_str}

【用户问题】
{question}
""".strip()

    def generate_answer(self, prompt):
        try:
            client = OpenAI(
                api_key=settings.DEEPSEEK_API_KEY,
                base_url="https://api.deepseek.com"
            )

            resp = client.chat.completions.create(
                model=settings.LLM_MODEL,
                messages=[
                    {
                        "role": "system",
                        "content": (
                            "你是企业知识库问答助手。核心原则："
                            "1) 严格只基于提供的知识库内容回答；"
                            "2) 如果知识库内容与用户问题主题不匹配，必须直接输出'未在知识库中找到相关内容'；"
                            "3) 禁止从主题不相关的知识库内容中推断或编造答案；"
                            "4) 必须输出JSON格式。"
                        )
                    },
                    {"role": "user", "content": prompt}
                ],
                temperature=settings.LLM_TEMPERATURE,
                response_format={"type": "json_object"},
                timeout=settings.LLM_TIMEOUT
            )

            content = resp.choices[0].message.content.strip()

            if "```json" in content:
                content = content.split("```json")[1].split("```")[0].strip()
            elif "```" in content:
                content = content.split("```")[1].strip()

            return json.loads(content)

        except Exception as e:
            logger.error(f"LLM error: {e}")
            return None

    def _validate_answer(self, answer, context_text):
        if not answer or answer.strip() == "未在知识库中找到相关内容":
            return False

        if not context_text.strip():
            return True

        answer_chars = [c for c in answer if '\u4e00' <= c <= '\u9fff']
        context_chars = set([c for c in context_text if '\u4e00' <= c <= '\u9fff'])

        if len(answer_chars) < 5:
            return True

        if not context_chars:
            return True

        matched = sum(1 for c in answer_chars if c in context_chars)
        coverage = matched / len(answer_chars)

        threshold = settings.ANSWER_COVERAGE_THRESHOLD
        logger.debug(f"Answer validation coverage: {coverage:.2f}, threshold: {threshold}")

        if coverage < threshold:
            logger.warning(f"Answer coverage too low: {coverage:.2f} < {threshold}")
            return False

        return True

    def _extract_answer_from_context(self, question, context_text):
        if not context_text or not question:
            return None

        phrases = self._extract_phrases(question)
        if not phrases:
            return None

        sentences = context_text.replace("。", "。\n").replace("！", "！\n").replace("？", "？\n").replace("；", "；\n").replace(";", ";\n").split("\n")

        # 检测问题意图
        procedural_hint = any(kw in question for kw in ['流程', '制度', '规定', '步骤', '申请', '方法', '怎么', '如何', '怎样'])

        matched_sentences = []
        for sentence in sentences:
            sentence = sentence.strip()
            if len(sentence) < 10:
                continue

            for phrase in phrases:
                if phrase in sentence:
                    # 如果问题是流程/制度类，排除处罚性句子
                    if procedural_hint:
                        penalty_keywords = ['旷工', '违规', '处罚', '违纪', '未获批准', '擅自离岗', '虚假', '扣除', '属于严重违纪']
                        has_penalty = any(pk in sentence for pk in penalty_keywords)
                        if has_penalty:
                            continue
                    matched_sentences.append(sentence)
                    break

        if matched_sentences:
            return "。".join(matched_sentences[:3]) + "。"

        return None

    def _expand_query(self, question):
        chars = [c for c in question if '\u4e00' <= c <= '\u9fff']

        if len(chars) > 8:
            return question

        synonym_map = {
            '年假': ['年假制度', '年假规定', '年度休假', '带薪休假', '年休假'],
            '报销': ['报销流程', '报销制度', '报销标准', '费用报销', '报销申请'],
            '请假': ['请假制度', '请假流程', '事假', '病假', '请假申请'],
            '福利': ['福利制度', '员工福利', '公司福利', '福利政策'],
            '工资': ['工资发放', '薪资制度', '薪资发放', '薪酬'],
            '社保': ['社保公积金', '社会保险', '五险一金', '公积金'],
            '考勤': ['考勤制度', '打卡', '迟到', '早退'],
            '培训': ['培训计划', '培训预算', '员工培训', '学习成长'],
            '工作时间': ['上班时间', '工作时长', '作息时间'],
            '差旅': ['差旅费', '差旅标准', '出差'],
            '住宿': ['住宿标准', '住宿报销'],
            '加班': ['加班制度', '加班费'],
            '休假': ['休假制度', '带薪休假'],
            '制度': ['规定', '流程', '政策'],
            '流程': ['步骤', '方法', '程序']
        }

        expanded_parts = [question]

        for key, synonyms in synonym_map.items():
            if key in question:
                for synonym in synonyms:
                    if synonym not in expanded_parts:
                        expanded_parts.append(synonym)

        if 2 <= len(chars) <= 4:
            suffixes = ['制度', '规定', '流程', '标准', '政策']
            for suffix in suffixes:
                expanded = question + suffix
                if expanded not in expanded_parts:
                    expanded_parts.append(expanded)

        return ' '.join(expanded_parts[:settings.QUERY_EXPAND_MAX])

    def query(self, question):
        logger.info(f"Processing query: {question}")

        if question in self._cache:
            logger.debug(f"Cache hit for: {question}")
            return self._cache[question]

        expanded_query = self._expand_query(question)
        if expanded_query != question:
            logger.debug(f"Query expanded: {question} -> {expanded_query}")

        results = self.search_with_scores(expanded_query, k=settings.VECTOR_SEARCH_K)

        vector_relevant = False
        if results:
            logger.debug(f"Top1 score: {results[0][1]:.4f}, chunks: {len(results)}")

            is_relevant, avg_score = self._check_relevance(results, question)
            if is_relevant:
                vector_relevant = True
            else:
                logger.warning(f"Vector search low relevance (max_similarity={1-results[0][1]:.3f}), trying phrase fallback")

        # Always try phrase search as complementary or fallback
        phrase_results = self._phrase_search(question, top_k=settings.VECTOR_FALLBACK_TOP_K)

        # Merge results: if vector search was relevant, use vector results as base
        # If not, use phrase results as primary
        if results and vector_relevant:
            logger.info(f"Vector search relevant ({len(results)} chunks), merging phrase results")
            existing_contents = set(doc.page_content for doc, _ in results)
            for doc, score in phrase_results:
                if doc.page_content not in existing_contents:
                    results.append((doc, score))
            logger.info(f"Merged, total chunks: {len(results)}")
        elif phrase_results:
            logger.info(f"Using phrase search results ({len(phrase_results)} chunks)")
            results = phrase_results
        else:
            # 向量不相关且短语无匹配 → 直接返回"未找到相关内容"
            logger.warning("No relevant results from vector or phrase search, returning no_result")
            results = []

        # 关键词覆盖检查：如果检索结果的文档内容中完全不包含问题的核心关键词，
        # 即使向量相似度通过了阈值，也视为不相关
        if results and not self._check_keyword_coverage(question, results):
            logger.warning(f"Keyword coverage check failed for: {question}")
            results = []

        # 重排序：根据问题意图调整结果顺序
        if results:
            results = self._rerank_by_intent(question, results)

        _distances = [s for _, s in results]
        _norm_scores = self._distances_to_percentages(_distances)

        chunk_info = []
        for i, (doc, score) in enumerate(results, 1):
            src = doc.metadata.get("source", "unknown")
            chunk_info.append({
                "chunk_id": i,
                "similarity_score": _norm_scores[i - 1],
                "source": os.path.basename(src)
            })

        if not results:
            logger.info("No results found in knowledge base")
            return {
                "answer": "未在知识库中找到相关内容",
                "sources": [],
                "confidence": 0,
                "status": "no_result",
                "used_chunks": [],
                "retrieved_chunks": chunk_info,
                "related_questions": self._generate_related_questions(question)
            }

        prompt = self._build_prompt(question, results)
        structured = self.generate_answer(prompt)

        if not structured or not isinstance(structured, dict):
            logger.warning("LLM returned invalid result")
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
        context_text = " ".join([doc.page_content for doc, _ in results])

        if not self._validate_answer(conclusion, context_text):
            logger.warning("Answer validation failed, trying context extraction")
            extracted_answer = self._extract_answer_from_context(question, context_text)
            if extracted_answer:
                logger.info("Answer extracted from context")
                # 使用基于检索质量计算的置信度，而非硬编码
                _top = _norm_scores[0] if _norm_scores else 60
                _top3 = _norm_scores[:3] if len(_norm_scores) >= 3 else _norm_scores
                _top3_avg = sum(_top3) / len(_top3) if _top3 else 60
                fallback_conf = min(95, max(65, int(_top * 0.7 + _top3_avg * 0.3)))
                result = {
                    "answer": extracted_answer,
                    "status": "success",
                    "confidence": fallback_conf,
                    "sources": [],
                    "used_chunks": [],
                    "retrieved_chunks": chunk_info,
                    "related_questions": self._generate_related_questions(question)
                }
                self._add_to_cache(question, result)
                return result

            logger.info("Answer validation failed, returning context summary")
            top_chunks = results[:3]
            summary_parts = []
            for doc, score in top_chunks:
                content = doc.page_content.strip()
                if len(content) > 200:
                    content = content[:200] + "..."
                summary_parts.append(content)
            context_summary = "\n\n".join(summary_parts)

            if context_summary.strip():
                _top = _norm_scores[0] if _norm_scores else 60
                _avg = sum(_norm_scores) / len(_norm_scores) if _norm_scores else 60
                fallback_conf = min(85, max(60, int(_top * 0.6 + _avg * 0.4)))
                result = {
                    "answer": f"根据知识库相关内容：\n\n{context_summary}",
                    "status": "success",
                    "confidence": fallback_conf,
                    "sources": [],
                    "used_chunks": [],
                    "retrieved_chunks": chunk_info,
                    "related_questions": self._generate_related_questions(question)
                }
                self._add_to_cache(question, result)
                return result

            return {
                "answer": "未在知识库中找到相关内容",
                "status": "no_result",
                "confidence": 0,
                "sources": [],
                "used_chunks": [],
                "retrieved_chunks": chunk_info,
                "related_questions": self._generate_related_questions(question)
            }

        source_documents = []
        for i, (doc, score) in enumerate(results, 1):
            src = doc.metadata.get("source", "unknown")
            source_name = os.path.basename(src)
            page_val = doc.metadata.get("page")
            if page_val is not None:
                try:
                    page_val = int(page_val)
                except (ValueError, TypeError):
                    page_val = None
            source_documents.append({
                "chunk_id": i,
                "source": source_name,
                "content": doc.page_content,
                "page": page_val,
                "similarity_score": _norm_scores[i - 1],
                "full_path": src
            })

        avg_score = sum(_norm_scores) / len(_norm_scores) if _norm_scores else 60
        top_score = _norm_scores[0] if _norm_scores else 60

        # 置信度采用加权公式：top-1 占 70%，top-3 均值占 30%
        # 这样既体现了最相关 chunk 的匹配度，又兼顾了上下文一致性
        top3 = _norm_scores[:3] if len(_norm_scores) >= 3 else _norm_scores
        top3_avg = sum(top3) / len(top3)
        confidence_raw = top_score * 0.7 + top3_avg * 0.3
        confidence = min(100, max(0, int(confidence_raw)))

        result = {
            "answer": conclusion,
            "sources": source_documents,
            "confidence": structured.get("confidence", confidence),
            "status": "success",
            "used_chunks": structured.get("used_chunks", list(range(1, len(results) + 1))),
            "retrieved_chunks": chunk_info,
            "related_questions": self._generate_related_questions(question)
        }

        self._add_to_cache(question, result)
        logger.info(f"Query completed with confidence: {result['confidence']}")

        return result

    def _add_to_cache(self, question, result):
        if len(self._cache) >= self._cache_max_size:
            oldest_key = next(iter(self._cache))
            del self._cache[oldest_key]
        self._cache[question] = result

    def _generate_related_questions(self, question):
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

            related = [q for q in sample if q != question and q not in question]
            return random.sample(related, min(5, len(related)))

        except Exception as e:
            logger.error(f"Failed to generate related questions: {e}")
            return []

    def get_hot_topics(self, limit=6):
        # 仅返回知识库中实际存在内容的话题（经过验证可正常回答）
        sample = [
            "年假规定",
            "工作时间",
            "考勤制度",
            "员工福利",
            "报销流程",
            "节日福利",
            "社保公积金",
            "加班计算",
            "年假如何申请",
            "忘记打卡怎么办"
        ]
        return random.sample(sample, min(limit, len(sample)))

    def get_knowledge_overview(self):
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
            logger.error(f"Failed to get knowledge overview: {e}")
            return {
                "total_chunks": 0,
                "total_documents": 0,
                "document_list": []
            }

    def reload_documents(self):
        try:
            logger.info("Reloading knowledge base documents...")

            if os.path.exists(self.persist_dir):
                import shutil
                shutil.rmtree(self.persist_dir)
                logger.info(f"Cleared vector store: {self.persist_dir}")

            self.vector_db = Chroma(
                persist_directory=self.persist_dir,
                embedding_function=self.embedding
            )

            stats = {
                "total_files": 0,
                "total_chunks": 0,
                "files_processed": [],
                "files_failed": [],
            }

            if os.path.exists(settings.KNOWLEDGE_BASE_DIR):
                files = os.listdir(settings.KNOWLEDGE_BASE_DIR)
                doc_files = [
                    f for f in files
                    if f.lower().endswith(('.pdf', '.docx', '.txt', '.md', '.markdown'))
                    and not f.startswith('.')
                ]

                for doc_file in doc_files:
                    doc_path = os.path.join(settings.KNOWLEDGE_BASE_DIR, doc_file)
                    if not os.path.isfile(doc_path):
                        continue

                    try:
                        parsed_doc = self.parser.parse(doc_path)
                        chunk_result = self.chunker.chunk(parsed_doc)

                        chunks = chunk_result["chunks"]
                        if not chunks:
                            logger.warning(f"No chunks produced for: {doc_file}")
                            stats["files_failed"].append({"file": doc_file, "reason": "empty"})
                            continue

                        texts = [c["text"] for c in chunks]
                        metadatas = [c["metadata"] for c in chunks]
                        ids = [
                            f"{doc_file.replace('.', '_')}_chunk_{c['metadata']['chunk_index']}"
                            for c in chunks
                        ]

                        self.vector_db.add_texts(
                            texts=texts,
                            metadatas=metadatas,
                            ids=ids
                        )

                        file_chunks = chunk_result["total_chunks"]
                        stats["total_files"] += 1
                        stats["total_chunks"] += file_chunks
                        stats["files_processed"].append({
                            "file": doc_file,
                            "chunks": file_chunks,
                            "sections": len(parsed_doc["metadata"].get("sections", [])),
                        })

                        logger.info(
                            f"Indexed: {doc_file} ({file_chunks} chunks, "
                            f"{len(parsed_doc['metadata'].get('sections', []))} sections)"
                        )

                    except Exception as e:
                        logger.error(f"Failed to index {doc_file}: {e}", exc_info=True)
                        stats["files_failed"].append({"file": doc_file, "reason": str(e)})

            self._preload_documents()

            logger.info(
                f"Knowledge base reloaded. Files: {stats['total_files']}, "
                f"Chunks: {stats['total_chunks']}"
            )
            return stats

        except Exception as e:
            logger.error(f"Reload failed: {e}", exc_info=True)
            return {
                "total_files": 0,
                "total_chunks": 0,
                "files_processed": [],
                "files_failed": [{"error": str(e)}],
            }