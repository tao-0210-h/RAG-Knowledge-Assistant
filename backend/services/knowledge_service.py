import logging
import os
import json
import time
from backend.core.rag_engine import RAGEngine
from backend.config.settings import settings
from backend.db.repository import QueryLogRepository
from sqlalchemy.ext.asyncio import AsyncSession

logger = logging.getLogger(__name__)


class KnowledgeService:
    def __init__(self, rag_engine: RAGEngine):
        self.rag_engine = rag_engine

    def extract_question(self, data: dict) -> str:
        if not data:
            return ""

        question = data.get("question", "")
        if not question:
            return ""

        question = question.strip()
        if len(question) > 500:
            question = question[:500]

        return question

    def query(self, question: str) -> dict:
        return self.rag_engine.query(question)

    def log_query_to_file(self, question: str, result: dict):
        try:
            entry = {
                "timestamp": time.strftime('%Y-%m-%d %H:%M:%S'),
                "question": question,
                "confidence": result.get("confidence", 0),
                "length": len(result.get("answer", ""))
            }
            os.makedirs(os.path.dirname(settings.QUERY_LOG_FILE), exist_ok=True)
            with open(settings.QUERY_LOG_FILE, 'a', encoding='utf-8') as f:
                f.write(json.dumps(entry, ensure_ascii=False) + '\n')
        except Exception as e:
            logger.warning(f"Failed to log query to file: {e}")

    async def log_query_to_db(self, db: AsyncSession, question: str, result: dict, client_ip: str = None, user_id: int = None):
        try:
            log = await QueryLogRepository.create(
                db=db,
                question=question,
                answer=result.get("answer", ""),
                confidence=result.get("confidence", 0),
                client_ip=client_ip,
                user_id=user_id
            )
            return log
        except Exception as e:
            logger.warning(f"Failed to log query to database: {e}")
            return None

    async def log_query(self, question: str, result: dict, db: AsyncSession = None, client_ip: str = None, user_id: int = None):
        self.log_query_to_file(question, result)

        query_log_id = None
        if db:
            log = await self.log_query_to_db(db, question, result, client_ip, user_id)
            if log:
                query_log_id = log.id
        return query_log_id