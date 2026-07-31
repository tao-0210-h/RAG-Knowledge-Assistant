from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, insert, update, delete, desc, func
from sqlalchemy.orm import selectinload
from backend.db.models import QueryLog, Document, AdminUser, HotTopic, SystemConfig, User, QueryFeedback, QueryFavorite, RagEvalQuestion, RagEvalRun
from typing import Optional, List, Dict, Any
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)


class QueryLogRepository:
    @staticmethod
    async def create(db: AsyncSession, question: str, answer: str, confidence: float, client_ip: str = None, user_id: int = None):
        try:
            log = QueryLog(
                question=question,
                answer=answer,
                confidence=confidence,
                status="success",
                client_ip=client_ip,
                user_id=user_id
            )
            db.add(log)
            await db.commit()
            await db.refresh(log)
            return log
        except Exception as e:
            logger.error(f"Create query log error: {e}")
            await db.rollback()
            return None

    @staticmethod
    async def get_by_id(db: AsyncSession, log_id: int):
        result = await db.execute(select(QueryLog).where(QueryLog.id == log_id))
        return result.scalar_one_or_none()

    @staticmethod
    async def get_list(db: AsyncSession, page: int = 1, page_size: int = 20):
        offset = (page - 1) * page_size

        count_result = await db.execute(select(func.count(QueryLog.id)))
        total = count_result.scalar() or 0

        result = await db.execute(
            select(QueryLog)
            .order_by(desc(QueryLog.timestamp))
            .offset(offset)
            .limit(page_size)
        )
        logs = result.scalars().all()

        return {
            "total": total,
            "page": page,
            "page_size": page_size,
            "list": logs
        }

    @staticmethod
    async def get_today_count(db: AsyncSession) -> int:
        today_start = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
        result = await db.execute(
            select(func.count(QueryLog.id)).where(QueryLog.timestamp >= today_start)
        )
        return result.scalar() or 0

    @staticmethod
    async def get_total_count(db: AsyncSession) -> int:
        result = await db.execute(select(func.count(QueryLog.id)))
        return result.scalar() or 0

    @staticmethod
    async def get_recent(db: AsyncSession, limit: int = 10):
        result = await db.execute(
            select(QueryLog)
            .order_by(desc(QueryLog.timestamp))
            .limit(limit)
        )
        return result.scalars().all()

    @staticmethod
    async def delete_by_id(db: AsyncSession, log_id: int):
        try:
            await db.execute(delete(QueryLog).where(QueryLog.id == log_id))
            await db.commit()
            return True
        except Exception as e:
            logger.error(f"Delete query log error: {e}")
            await db.rollback()
            return False

    @staticmethod
    async def clear_all(db: AsyncSession):
        try:
            await db.execute(delete(QueryLog))
            await db.commit()
            return True
        except Exception as e:
            logger.error(f"Clear query logs error: {e}")
            await db.rollback()
            return False

    @staticmethod
    async def get_list_by_user(db: AsyncSession, user_id: int, page: int = 1, page_size: int = 20):
        offset = (page - 1) * page_size

        count_result = await db.execute(
            select(func.count(QueryLog.id)).where(QueryLog.user_id == user_id)
        )
        total = count_result.scalar() or 0

        result = await db.execute(
            select(QueryLog)
            .where(QueryLog.user_id == user_id)
            .order_by(desc(QueryLog.timestamp))
            .offset(offset)
            .limit(page_size)
        )
        logs = result.scalars().all()

        return {
            "total": total,
            "page": page,
            "page_size": page_size,
            "list": logs
        }


class DocumentRepository:
    @staticmethod
    async def create(db: AsyncSession, filename: str, original_name: str, file_type: str, file_size: int):
        try:
            doc = Document(
                filename=filename,
                original_name=original_name,
                file_type=file_type,
                file_size=file_size,
                status="uploading",
                is_indexed=False
            )
            db.add(doc)
            await db.commit()
            await db.refresh(doc)
            return doc
        except Exception as e:
            logger.error(f"Create document error: {e}")
            await db.rollback()
            return None

    @staticmethod
    async def get_list(db: AsyncSession, page: int = 1, page_size: int = 20,
                       keyword: str = "", status: str = "", file_type: str = ""):
        query = select(Document)
        count_query = select(func.count(Document.id))

        if keyword:
            like_pattern = f"%{keyword}%"
            query = query.where(Document.filename.ilike(like_pattern))
            count_query = count_query.where(Document.filename.ilike(like_pattern))
        if status:
            query = query.where(Document.status == status)
            count_query = count_query.where(Document.status == status)
        if file_type:
            query = query.where(Document.file_type == file_type)
            count_query = count_query.where(Document.file_type == file_type)

        total_result = await db.execute(count_query)
        total = total_result.scalar() or 0

        offset = (page - 1) * page_size
        query = query.order_by(desc(Document.upload_time)).offset(offset).limit(page_size)
        result = await db.execute(query)
        items = result.scalars().all()

        return {
            "total": total,
            "page": page,
            "page_size": page_size,
            "items": items
        }

    @staticmethod
    async def get_all(db: AsyncSession):
        result = await db.execute(
            select(Document).order_by(desc(Document.upload_time))
        )
        return result.scalars().all()

    @staticmethod
    async def get_by_id(db: AsyncSession, doc_id: int):
        result = await db.execute(select(Document).where(Document.id == doc_id))
        return result.scalar_one_or_none()

    @staticmethod
    async def get_by_filename(db: AsyncSession, filename: str):
        result = await db.execute(
            select(Document).where(Document.filename == filename)
        )
        return result.scalar_one_or_none()

    @staticmethod
    async def update_status(db: AsyncSession, doc_id: int, status: str):
        try:
            await db.execute(
                update(Document)
                .where(Document.id == doc_id)
                .values(status=status)
            )
            await db.commit()
            return True
        except Exception as e:
            logger.error(f"Update document status error: {e}")
            await db.rollback()
            return False

    @staticmethod
    async def update_chunk_count(db: AsyncSession, doc_id: int, chunk_count: int):
        try:
            await db.execute(
                update(Document)
                .where(Document.id == doc_id)
                .values(
                    chunk_count=chunk_count,
                    is_indexed=True,
                    status="completed",
                    error_message=None
                )
            )
            await db.commit()
            return True
        except Exception as e:
            logger.error(f"Update chunk count error: {e}")
            await db.rollback()
            return False

    @staticmethod
    async def update_failed(db: AsyncSession, doc_id: int, error_message: str):
        try:
            await db.execute(
                update(Document)
                .where(Document.id == doc_id)
                .values(
                    status="failed",
                    error_message=error_message,
                    is_indexed=False
                )
            )
            await db.commit()
            return True
        except Exception as e:
            logger.error(f"Update document failed error: {e}")
            await db.rollback()
            return False

    @staticmethod
    async def update_indexed(db: AsyncSession, doc_id: int, chunk_count: int = 0):
        try:
            await db.execute(
                update(Document)
                .where(Document.id == doc_id)
                .values(is_indexed=True, chunk_count=chunk_count)
            )
            await db.commit()
            return True
        except Exception as e:
            logger.error(f"Update document error: {e}")
            await db.rollback()
            return False

    @staticmethod
    async def delete_by_id(db: AsyncSession, doc_id: int):
        try:
            await db.execute(delete(Document).where(Document.id == doc_id))
            await db.commit()
            return True
        except Exception as e:
            logger.error(f"Delete document error: {e}")
            await db.rollback()
            return False


class AdminUserRepository:
    @staticmethod
    async def get_by_username(db: AsyncSession, username: str):
        result = await db.execute(select(AdminUser).where(AdminUser.username == username))
        return result.scalar_one_or_none()

    @staticmethod
    async def update_last_login(db: AsyncSession, user_id: int):
        try:
            await db.execute(
                update(AdminUser)
                .where(AdminUser.id == user_id)
                .values(last_login=datetime.now())
            )
            await db.commit()
            return True
        except Exception as e:
            logger.error(f"Update login time error: {e}")
            return False


class HotTopicRepository:
    @staticmethod
    async def get_active(db: AsyncSession, limit: int = 6):
        result = await db.execute(
            select(HotTopic)
            .where(HotTopic.is_active == True)
            .order_by(HotTopic.sort_order)
            .limit(limit)
        )
        return result.scalars().all()

    @staticmethod
    async def increment_click(db: AsyncSession, topic_id: int):
        try:
            await db.execute(
                update(HotTopic)
                .where(HotTopic.id == topic_id)
                .values(click_count=HotTopic.click_count + 1)
            )
            await db.commit()
            return True
        except Exception as e:
            logger.error(f"Increment click error: {e}")
            return False


class SystemConfigRepository:
    @staticmethod
    async def get_by_key(db: AsyncSession, config_key: str):
        result = await db.execute(select(SystemConfig).where(SystemConfig.config_key == config_key))
        return result.scalar_one_or_none()

    @staticmethod
    async def set_config(db: AsyncSession, config_key: str, config_value: str, description: str = ""):
        try:
            existing = await SystemConfigRepository.get_by_key(db, config_key)
            if existing:
                existing.config_value = config_value
                existing.description = description
                existing.update_time = datetime.now()
            else:
                config = SystemConfig(
                    config_key=config_key,
                    config_value=config_value,
                    description=description
                )
                db.add(config)
            await db.commit()
            return True
        except Exception as e:
            logger.error(f"Set config error: {e}")
            await db.rollback()
            return False


class UserRepository:
    @staticmethod
    async def create(db: AsyncSession, username: str, password_hash: str,
                     display_name: str = None, email: str = None,
                     department: str = None):
        try:
            user = User(
                username=username,
                password_hash=password_hash,
                display_name=display_name,
                email=email,
                department=department
            )
            db.add(user)
            await db.commit()
            await db.refresh(user)
            return user
        except Exception as e:
            logger.error(f"Create user error: {e}")
            await db.rollback()
            return None

    @staticmethod
    async def get_by_id(db: AsyncSession, user_id: int):
        result = await db.execute(select(User).where(User.id == user_id))
        return result.scalar_one_or_none()

    @staticmethod
    async def get_by_username(db: AsyncSession, username: str):
        result = await db.execute(select(User).where(User.username == username))
        return result.scalar_one_or_none()

    @staticmethod
    async def get_by_email(db: AsyncSession, email: str):
        result = await db.execute(select(User).where(User.email == email))
        return result.scalar_one_or_none()

    @staticmethod
    async def update_last_login(db: AsyncSession, user_id: int):
        try:
            await db.execute(
                update(User)
                .where(User.id == user_id)
                .values(last_login=datetime.now())
            )
            await db.commit()
            return True
        except Exception as e:
            logger.error(f"Update user login time error: {e}")
            return False

    @staticmethod
    async def update_profile(db: AsyncSession, user_id: int, **kwargs):
        try:
            values = {}
            for key in ("display_name", "email", "department", "avatar"):
                if key in kwargs:
                    values[key] = kwargs[key]
            if values:
                await db.execute(
                    update(User)
                    .where(User.id == user_id)
                    .values(**values)
                )
                await db.commit()
            return True
        except Exception as e:
            logger.error(f"Update user profile error: {e}")
            await db.rollback()
            return False

    @staticmethod
    async def update_avatar(db: AsyncSession, user_id: int, avatar_url: str):
        try:
            await db.execute(
                update(User)
                .where(User.id == user_id)
                .values(avatar=avatar_url)
            )
            await db.commit()
            return True
        except Exception as e:
            logger.error(f"Update user avatar error: {e}")
            await db.rollback()
            return False


class FeedbackRepository:
    @staticmethod
    async def upsert(db: AsyncSession, query_log_id: int, user_id: int,
                     rating: str, comment: str = None):
        try:
            existing = await FeedbackRepository.get_by_query_and_user(
                db, query_log_id=query_log_id, user_id=user_id
            )
            if existing:
                existing.rating = rating
                existing.comment = comment
                existing.update_time = datetime.now()
                await db.commit()
                await db.refresh(existing)
                return existing
            else:
                fb = QueryFeedback(
                    query_log_id=query_log_id,
                    user_id=user_id,
                    rating=rating,
                    comment=comment
                )
                db.add(fb)
                await db.commit()
                await db.refresh(fb)
                return fb
        except Exception as e:
            logger.error(f"Upsert feedback error: {e}")
            await db.rollback()
            return None

    @staticmethod
    async def get_by_query_and_user(db: AsyncSession, query_log_id: int, user_id: int):
        result = await db.execute(
            select(QueryFeedback).where(
                QueryFeedback.query_log_id == query_log_id,
                QueryFeedback.user_id == user_id
            )
        )
        return result.scalar_one_or_none()

    @staticmethod
    async def get_by_query(db: AsyncSession, query_log_id: int):
        result = await db.execute(
            select(QueryFeedback)
            .where(QueryFeedback.query_log_id == query_log_id)
            .order_by(desc(QueryFeedback.create_time))
        )
        return result.scalars().all()

    @staticmethod
    async def get_stats(db: AsyncSession, query_log_id: int):
        result = await db.execute(
            select(QueryFeedback.rating, func.count(QueryFeedback.id))
            .where(QueryFeedback.query_log_id == query_log_id)
            .group_by(QueryFeedback.rating)
        )
        stats = {"up": 0, "down": 0}
        for rating, count in result:
            if rating in stats:
                stats[rating] = count
        return stats

    @staticmethod
    async def delete(db: AsyncSession, query_log_id: int, user_id: int):
        try:
            await db.execute(
                delete(QueryFeedback).where(
                    QueryFeedback.query_log_id == query_log_id,
                    QueryFeedback.user_id == user_id
                )
            )
            await db.commit()
            return True
        except Exception as e:
            logger.error(f"Delete feedback error: {e}")
            await db.rollback()
            return False


class EvalRepository:
    @staticmethod
    async def create_question(db: AsyncSession, question: str,
                              expected_sources: str = None,
                              category: str = None, difficulty: str = "medium"):
        try:
            q = RagEvalQuestion(
                question=question,
                expected_sources=expected_sources,
                difficulty=difficulty,
                category=category
            )
            db.add(q)
            await db.commit()
            await db.refresh(q)
            return q
        except Exception as e:
            logger.error(f"Create eval question error: {e}")
            await db.rollback()
            return None

    @staticmethod
    async def get_question_by_id(db: AsyncSession, q_id: int):
        result = await db.execute(
            select(RagEvalQuestion).where(RagEvalQuestion.id == q_id)
        )
        return result.scalar_one_or_none()

    @staticmethod
    async def get_question_list(db: AsyncSession, page: int = 1, page_size: int = 20,
                                category: str = None):
        offset = (page - 1) * page_size
        query = select(RagEvalQuestion)
        count_query = select(func.count(RagEvalQuestion.id))

        if category:
            query = query.where(RagEvalQuestion.category == category)
            count_query = count_query.where(RagEvalQuestion.category == category)

        count_result = await db.execute(count_query)
        total = count_result.scalar() or 0

        result = await db.execute(
            query.order_by(desc(RagEvalQuestion.create_time))
            .offset(offset).limit(page_size)
        )
        items = result.scalars().all()

        return {
            "total": total,
            "page": page,
            "page_size": page_size,
            "list": items
        }

    @staticmethod
    async def update_question(db: AsyncSession, q_id: int, **kwargs):
        try:
            await db.execute(
                update(RagEvalQuestion)
                .where(RagEvalQuestion.id == q_id)
                .values(**kwargs)
            )
            await db.commit()
            return True
        except Exception as e:
            logger.error(f"Update eval question error: {e}")
            await db.rollback()
            return False

    @staticmethod
    async def delete_question(db: AsyncSession, q_id: int):
        try:
            await db.execute(delete(RagEvalQuestion).where(RagEvalQuestion.id == q_id))
            await db.commit()
            return True
        except Exception as e:
            logger.error(f"Delete eval question error: {e}")
            await db.rollback()
            return False

    @staticmethod
    async def create_run(db: AsyncSession, eval_id: int, question: str,
                         answer: str = None, hit_sources: str = None,
                         hit_rate: float = 0, duration_ms: int = 0,
                         prompt_version: str = None,
                         reranker_enabled: bool = False):
        try:
            r = RagEvalRun(
                eval_id=eval_id,
                question=question,
                answer=answer,
                hit_sources=hit_sources,
                hit_rate=hit_rate,
                duration_ms=duration_ms,
                prompt_version=prompt_version,
                reranker_enabled=reranker_enabled
            )
            db.add(r)
            await db.commit()
            await db.refresh(r)
            return r
        except Exception as e:
            logger.error(f"Create eval run error: {e}")
            await db.rollback()
            return None

    @staticmethod
    async def get_run_list(db: AsyncSession, page: int = 1, page_size: int = 20,
                           eval_id: int = None):
        offset = (page - 1) * page_size
        query = select(RagEvalRun)
        count_query = select(func.count(RagEvalRun.id))

        if eval_id:
            query = query.where(RagEvalRun.eval_id == eval_id)
            count_query = count_query.where(RagEvalRun.eval_id == eval_id)

        count_result = await db.execute(count_query)
        total = count_result.scalar() or 0

        result = await db.execute(
            query.order_by(desc(RagEvalRun.create_time))
            .offset(offset).limit(page_size)
        )
        items = result.scalars().all()

        return {
            "total": total,
            "page": page,
            "page_size": page_size,
            "list": items
        }

    @staticmethod
    async def get_run_stats(db: AsyncSession, eval_id: int = None):
        query = select(
            func.count(RagEvalRun.id),
            func.avg(RagEvalRun.hit_rate),
            func.avg(RagEvalRun.duration_ms)
        )
        if eval_id:
            query = query.where(RagEvalRun.eval_id == eval_id)

        result = await db.execute(query)
        row = result.one()
        return {
            "total_runs": row[0] or 0,
            "avg_hit_rate": round(row[1] or 0, 4),
            "avg_duration_ms": round(row[2] or 0, 0)
        }


class FavoriteRepository:
    @staticmethod
    async def add(db: AsyncSession, user_id: int, query_log_id: int):
        try:
            existing = await db.execute(
                select(QueryFavorite).where(
                    QueryFavorite.user_id == user_id,
                    QueryFavorite.query_log_id == query_log_id
                )
            )
            if existing.scalar_one_or_none():
                return None

            fav = QueryFavorite(user_id=user_id, query_log_id=query_log_id)
            db.add(fav)
            await db.commit()
            await db.refresh(fav)
            return fav
        except Exception as e:
            logger.error(f"Add favorite error: {e}")
            await db.rollback()
            return None

    @staticmethod
    async def remove(db: AsyncSession, user_id: int, query_log_id: int):
        try:
            await db.execute(
                delete(QueryFavorite).where(
                    QueryFavorite.user_id == user_id,
                    QueryFavorite.query_log_id == query_log_id
                )
            )
            await db.commit()
            return True
        except Exception as e:
            logger.error(f"Remove favorite error: {e}")
            await db.rollback()
            return False

    @staticmethod
    async def is_favorited(db: AsyncSession, user_id: int, query_log_id: int):
        result = await db.execute(
            select(QueryFavorite).where(
                QueryFavorite.user_id == user_id,
                QueryFavorite.query_log_id == query_log_id
            )
        )
        return result.scalar_one_or_none() is not None

    @staticmethod
    async def get_user_favorites(db: AsyncSession, user_id: int, page: int = 1, page_size: int = 20):
        query = select(QueryFavorite).where(QueryFavorite.user_id == user_id)
        count_query = select(func.count(QueryFavorite.id)).where(QueryFavorite.user_id == user_id)

        total = (await db.execute(count_query)).scalar() or 0

        result = await db.execute(
            query.order_by(desc(QueryFavorite.create_time))
            .offset((page - 1) * page_size)
            .limit(page_size)
        )
        items = result.scalars().all()

        return {
            "total": total,
            "items": items
        }

    @staticmethod
    async def get_favorite_count(db: AsyncSession, user_id: int):
        result = await db.execute(
            select(func.count(QueryFavorite.id)).where(QueryFavorite.user_id == user_id)
        )
        return result.scalar() or 0