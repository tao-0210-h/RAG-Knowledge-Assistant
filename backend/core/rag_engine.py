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

    def _build_prompt(self, question, context_with_scores):
        context_parts = []
        for chunk_id, (doc, score) in enumerate(context_with_scores, 1):
            context_parts.append(
                f"[Chunk {chunk_id}] score={score:.4f}\n{doc.page_content}"
            )

        context_str = "\n\n".join(context_parts)

        return f"""
【系统规则】
你是企业知识库问答助手，必须严格基于提供的知识库内容回答问题。

【核心原则】
1. 仔细阅读知识库中的所有内容，寻找与问题相关的信息
2. 如果找到相关信息，提取关键内容并进行简洁回答
3. 如果知识库中确实没有相关内容，才回答："未在知识库中找到相关内容"
4. 允许对原文进行适当的改写和总结，但必须保持事实准确
5. 禁止使用任何知识库以外的外部知识

【输出JSON】
{{
  "conclusion": "基于知识库内容的回答，如果没有找到相关内容则输出'未在知识库中找到相关内容'",
  "basis": ["引用的原文片段1", "引用的原文片段2"],
  "confidence": 0-100,
  "used_chunks": [使用的chunk编号列表]
}}

【知识库内容】
{context_str}

【问题】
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
                        "content": "你是企业知识库问答助手。严格只基于提供的知识库内容回答，禁止使用任何外部知识。如果没有相关信息，输出'未在知识库中找到相关内容'。必须输出JSON格式。"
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

        logger.debug(f"Answer validation coverage: {coverage:.2f}")
        return coverage >= 0.2

    def _extract_answer_from_context(self, question, context_text):
        if not context_text or not question:
            return None

        phrases = self._extract_phrases(question)
        if not phrases:
            return None

        sentences = context_text.replace("。", "。\n").replace("！", "！\n").replace("？", "？\n").replace("；", "；\n").replace(";", ";\n").split("\n")

        matched_sentences = []
        for sentence in sentences:
            sentence = sentence.strip()
            if len(sentence) < 10:
                continue

            for phrase in phrases:
                if phrase in sentence:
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

        if results:
            logger.debug(f"Top1 score: {results[0][1]:.4f}, chunks: {len(results)}")

            logger.info("Triggering phrase fallback")
            phrase_results = self._phrase_search(question, top_k=settings.VECTOR_FALLBACK_TOP_K)

            if phrase_results:
                existing_contents = set(doc.page_content for doc, _ in results)
                for doc, score in phrase_results:
                    if doc.page_content not in existing_contents:
                        results.append((doc, score))
                logger.info(f"Fallback merged, total chunks: {len(results)}")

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
                result = {
                    "answer": extracted_answer,
                    "status": "success",
                    "confidence": 60,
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
                result = {
                    "answer": f"根据知识库相关内容：\n\n{context_summary}",
                    "status": "success",
                    "confidence": 50,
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
            source_documents.append({
                "chunk_id": i,
                "source": source_name,
                "content": doc.page_content,
                "page": doc.metadata.get("page", "未知"),
                "similarity_score": _norm_scores[i - 1],
                "full_path": src
            })

        avg_score = sum(_norm_scores) / len(_norm_scores) if _norm_scores else 60
        confidence = min(100, max(0, int(avg_score)))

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
        sample = [
            "公司福利有哪些",
            "年假制度",
            "报销流程",
            "工作时间",
            "社保公积金",
            "工资发放"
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