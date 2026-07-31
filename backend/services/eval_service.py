import time
import json
import logging
from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession
from backend.core.rag_engine import RAGEngine
from backend.db.repository import EvalRepository

logger = logging.getLogger(__name__)


class EvalService:
    def __init__(self, rag_engine: RAGEngine):
        self.rag_engine = rag_engine

    def _parse_sources(self, sources_str: str) -> list:
        if not sources_str:
            return []
        try:
            return json.loads(sources_str)
        except (json.JSONDecodeError, TypeError):
            return [s.strip() for s in sources_str.split(",") if s.strip()]

    def _compute_hit(self, result: dict, expected_sources_str: str) -> dict:
        expected = self._parse_sources(expected_sources_str)
        if not expected:
            return {"hit_rate": 0, "hit_sources": []}

        actual_sources = set()
        for src in result.get("sources", []):
            source_name = src.get("source", "")
            if source_name:
                actual_sources.add(source_name)

        hit_sources = [exp for exp in expected if exp in actual_sources]
        hit_count = len(hit_sources)
        total = len(expected)
        hit_rate = hit_count / total if total > 0 else 0

        return {
            "hit_rate": round(hit_rate, 4),
            "hit_sources": hit_sources
        }

    async def run_single(self, db: AsyncSession, eval_id: int) -> Optional[dict]:
        question = await EvalRepository.get_question_by_id(db, eval_id)
        if not question:
            logger.error(f"Eval question {eval_id} not found")
            return None

        start_time = time.time()
        try:
            result = self.rag_engine.query(question.question)
        except Exception as e:
            logger.error(f"Eval query error for {eval_id}: {e}")
            result = {"answer": "", "sources": [], "status": "error"}
        duration_ms = int((time.time() - start_time) * 1000)

        hit_info = self._compute_hit(result, question.expected_sources)
        sources_list = [s.get("source", "") for s in result.get("sources", [])]

        run_record = await EvalRepository.create_run(
            db=db,
            eval_id=eval_id,
            question=question.question,
            answer=result.get("answer", ""),
            hit_sources=json.dumps(sources_list, ensure_ascii=False),
            hit_rate=hit_info["hit_rate"],
            duration_ms=duration_ms,
            prompt_version=None,
            reranker_enabled=False
        )

        return {
            "question_id": eval_id,
            "question": question.question,
            "answer": result.get("answer", ""),
            "hit_rate": hit_info["hit_rate"],
            "duration_ms": duration_ms,
            "hit_sources": hit_info["hit_sources"],
            "expected_sources": self._parse_sources(question.expected_sources)
        }

    async def run_batch(self, db: AsyncSession, eval_ids: list) -> list:
        results = []
        for eid in eval_ids:
            r = await self.run_single(db, eid)
            if r:
                results.append(r)
        return results

    async def run_all_questions(self, db: AsyncSession) -> list:
        questions = await EvalRepository.get_question_list(db, page=1, page_size=1000)
        all_ids = [q.id for q in questions.get("list", [])]
        return await self.run_batch(db, all_ids)