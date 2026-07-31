import os
import sys
import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE_DIR)

from backend.config.settings import settings
from backend.config.logging_config import setup_logging
from backend.db.database import init_db, async_session
from backend.db.models import Document
from backend.db.repository import DocumentRepository
from backend.core.rag_engine import RAGEngine
from backend.api.routes.user_routes import router as user_api_router, user_router, init_rag_engine as user_init_rag
from backend.api.routes.admin_routes import router as admin_api_router, admin_router, init_rag_engine as admin_init_rag
import asyncio
from sqlalchemy import select

setup_logging()
logger = logging.getLogger(__name__)

_rag_engine_instance = None


def get_rag_engine() -> RAGEngine:
    global _rag_engine_instance
    if _rag_engine_instance is None:
        _rag_engine_instance = RAGEngine()
    return _rag_engine_instance


async def _sync_documents_to_db(rag: RAGEngine):
    try:
        async with async_session() as db:
            existing = await db.execute(select(Document))
            existing_filenames = {d.filename for d in existing.scalars().all()}

            kb_dir = settings.KNOWLEDGE_BASE_DIR
            if not os.path.isdir(kb_dir):
                return

            files_info = {}
            for fname in os.listdir(kb_dir):
                fpath = os.path.join(kb_dir, fname)
                if os.path.isfile(fpath):
                    ext = os.path.splitext(fname)[1].lower()
                    if ext in ('.pdf', '.docx', '.txt', '.md', '.markdown'):
                        files_info[fname] = {
                            'size': os.path.getsize(fpath),
                            'type': ext.lstrip('.')
                        }

            chroma_sources = set()
            try:
                result = rag.vector_db.get(include=['metadatas'])
                if result and 'metadatas' in result:
                    for meta in result['metadatas']:
                        src = meta.get('source', '')
                        if src:
                            chroma_sources.add(src)
            except Exception:
                pass

            for fname, info in files_info.items():
                if fname not in existing_filenames:
                    doc = Document(
                        filename=fname,
                        original_name=fname,
                        file_type=info['type'],
                        file_size=info['size'],
                        status='completed',
                        is_indexed=True,
                        chunk_count=0
                    )
                    db.add(doc)
                    logger.info(f"Synced document to DB: {fname}")

            if files_info:
                result = rag.vector_db.get(include=['metadatas'])
                if result and 'metadatas' in result:
                    source_chunks = {}
                    for meta in result['metadatas']:
                        src = meta.get('source', '')
                        if src:
                            source_chunks[src] = source_chunks.get(src, 0) + 1
                    for fname, count in source_chunks.items():
                        docs = await db.execute(
                            select(Document).where(Document.filename == fname)
                        )
                        doc = docs.scalar_one_or_none()
                        if doc and doc.chunk_count != count:
                            doc.chunk_count = count

            await db.commit()
            logger.info(f"Document sync complete: {len(files_info)} files registered")
    except Exception as e:
        logger.warning(f"Document sync failed: {e}")


@asynccontextmanager
async def lifespan(agent: FastAPI):
    logger.info("Starting NovaTech Knowledge Assistant...")

    try:
        await init_db()
        logger.info("Database initialized successfully")
    except Exception as e:
        logger.warning(f"Database initialization failed (will use file-based): {e}")

    rag = get_rag_engine()
    user_init_rag(rag)
    admin_init_rag(rag)
    logger.info("RAG engine initialized")

    await _sync_documents_to_db(rag)

    yield

    logger.info("Shutting down...")


def create_user_app() -> FastAPI:
    app = FastAPI(
        title=f"{settings.APP_NAME} - 用户端",
        version=settings.APP_VERSION,
        description="NovaTech 企业新员工智能知识助手 - 用户查询服务",
        lifespan=lifespan
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    upload_dir = settings.UPLOAD_DIR
    os.makedirs(upload_dir, exist_ok=True)
    os.makedirs(os.path.join(upload_dir, "avatars"), exist_ok=True)
    app.mount("/uploads", StaticFiles(directory=upload_dir), name="uploads")

    frontend_dist = settings.FRONTEND_DIST_DIR
    if os.path.exists(frontend_dist):
        app.mount("/assets", StaticFiles(directory=os.path.join(frontend_dist, "assets")), name="assets")

    app.include_router(user_api_router)
    app.include_router(admin_api_router)
    app.include_router(user_router)

    return app


def create_admin_app() -> FastAPI:
    app = FastAPI(
        title=f"{settings.APP_NAME} - 管理端",
        version=settings.APP_VERSION,
        description="NovaTech 企业新员工智能知识助手 - 管理员后台",
        lifespan=lifespan
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(admin_api_router)
    app.include_router(admin_router)

    frontend_dist = settings.FRONTEND_DIST_DIR
    if os.path.exists(frontend_dist):
        app.mount("/assets", StaticFiles(directory=os.path.join(frontend_dist, "assets")), name="assets")

    return app


user_app = create_user_app()
admin_app = create_admin_app()


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("backend.app:user_app", host="0.0.0.0", port=5000, reload=False)