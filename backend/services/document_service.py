import os
import logging
from typing import Optional

from sqlalchemy.ext.asyncio import AsyncSession
from backend.db.repository import DocumentRepository
from backend.config.settings import settings

logger = logging.getLogger(__name__)


class DocumentService:
    def __init__(self, rag_engine):
        self.rag_engine = rag_engine

    async def upload(self, db: AsyncSession, file) -> dict:
        doc_record = None
        try:
            os.makedirs(settings.KNOWLEDGE_BASE_DIR, exist_ok=True)

            file_ext = os.path.splitext(file.filename)[1].lower()
            allowed_extensions = [".pdf", ".docx", ".txt", ".md", ".markdown"]

            if file_ext not in allowed_extensions:
                raise ValueError(f"不支持的文件类型: {file_ext}")

            file_path = os.path.join(settings.KNOWLEDGE_BASE_DIR, file.filename)
            contents = await file.read()

            if len(contents) > 50 * 1024 * 1024:
                raise ValueError("文件超过 50MB 限制")

            with open(file_path, "wb") as f:
                f.write(contents)

            file_size = len(contents)
            file_type = file_ext.lstrip(".")

            doc_record = await DocumentRepository.create(
                db=db,
                filename=file.filename,
                original_name=file.filename,
                file_type=file_type,
                file_size=file_size,
            )

            if not doc_record:
                raise RuntimeError("文档记录创建失败")

            await DocumentRepository.update_status(db=db, doc_id=doc_record.id, status="processing")

            chunk_count = self._index_file(file_path)

            if chunk_count > 0:
                await DocumentRepository.update_chunk_count(
                    db=db, doc_id=doc_record.id, chunk_count=chunk_count
                )
                return {
                    "status": "completed",
                    "message": f"文件上传成功，共 {chunk_count} 个分块",
                    "doc_id": doc_record.id,
                    "chunk_count": chunk_count,
                }
            else:
                await DocumentRepository.update_failed(
                    db=db, doc_id=doc_record.id, error_message="文档解析后无有效内容"
                )
                return {
                    "status": "failed",
                    "message": "文档解析后无有效内容",
                    "doc_id": doc_record.id,
                    "chunk_count": 0,
                }

        except Exception as e:
            logger.error(f"Upload failed: {e}", exc_info=True)
            if doc_record and doc_record.id:
                await DocumentRepository.update_failed(
                    db=db, doc_id=doc_record.id, error_message=str(e)
                )
            raise

    async def delete(self, db: AsyncSession, doc_id: int) -> dict:
        try:
            doc = await DocumentRepository.get_by_id(db=db, doc_id=doc_id)
            if not doc:
                raise ValueError("文档不存在")

            deleted_chunks = self._delete_by_source(doc.filename)

            file_path = os.path.join(settings.KNOWLEDGE_BASE_DIR, doc.filename)
            if os.path.exists(file_path):
                os.remove(file_path)

            await DocumentRepository.delete_by_id(db=db, doc_id=doc_id)

            return {
                "status": "success",
                "message": f"文档已删除，已清理 {deleted_chunks} 个向量分块",
            }

        except Exception as e:
            logger.error(f"Delete failed: {e}", exc_info=True)
            raise

    async def reindex(self, db: AsyncSession, doc_id: int) -> dict:
        try:
            doc = await DocumentRepository.get_by_id(db=db, doc_id=doc_id)
            if not doc:
                raise ValueError("文档不存在")

            await DocumentRepository.update_status(db=db, doc_id=doc_id, status="processing")

            self._delete_by_source(doc.filename)

            file_path = os.path.join(settings.KNOWLEDGE_BASE_DIR, doc.filename)
            if not os.path.exists(file_path):
                await DocumentRepository.update_failed(
                    db=db, doc_id=doc_id, error_message="源文件不存在"
                )
                raise FileNotFoundError(f"源文件不存在: {doc.filename}")

            chunk_count = self._index_file(file_path)

            if chunk_count > 0:
                await DocumentRepository.update_chunk_count(
                    db=db, doc_id=doc_id, chunk_count=chunk_count
                )
                return {
                    "status": "completed",
                    "message": f"重新索引成功，共 {chunk_count} 个分块",
                    "chunk_count": chunk_count,
                }
            else:
                await DocumentRepository.update_failed(
                    db=db, doc_id=doc_id, error_message="解析后无有效内容"
                )
                return {
                    "status": "failed",
                    "message": "解析后无有效内容",
                    "chunk_count": 0,
                }

        except Exception as e:
            logger.error(f"Reindex failed: {e}", exc_info=True)
            if "文档不存在" not in str(e) and "源文件不存在" not in str(e):
                await DocumentRepository.update_failed(
                    db=db, doc_id=doc_id, error_message=str(e)
                )
            raise

    async def get_list(self, db: AsyncSession, page: int = 1, page_size: int = 20,
                       keyword: str = "", status: str = "", file_type: str = "") -> dict:
        result = await DocumentRepository.get_list(
            db=db, page=page, page_size=page_size,
            keyword=keyword, status=status, file_type=file_type
        )
        result["items"] = [self._to_dict(doc) for doc in result["items"]]
        return result

    async def get_by_id(self, db: AsyncSession, doc_id: int) -> Optional[dict]:
        doc = await DocumentRepository.get_by_id(db=db, doc_id=doc_id)
        if not doc:
            return None
        return self._to_dict(doc)

    def _index_file(self, file_path: str) -> int:
        parsed_doc = self.rag_engine.parser.parse(file_path)
        chunk_result = self.rag_engine.chunker.chunk(parsed_doc)

        chunks = chunk_result["chunks"]
        if not chunks:
            logger.warning(f"No chunks produced for: {file_path}")
            return 0

        texts = [c["text"] for c in chunks]
        metadatas = [c["metadata"] for c in chunks]
        filename = os.path.basename(file_path)
        ids = [
            f"{filename.replace('.', '_')}_chunk_{c['metadata']['chunk_index']}"
            for c in chunks
        ]

        self.rag_engine.vector_db.add_texts(
            texts=texts, metadatas=metadatas, ids=ids
        )

        self.rag_engine._preload_documents()

        logger.info(f"Indexed: {filename} ({len(chunks)} chunks)")
        return len(chunks)

    def _delete_by_source(self, filename: str) -> int:
        try:
            results = self.rag_engine.vector_db.get(
                where={"source": filename}
            )
            ids_to_delete = results.get("ids", [])
            if ids_to_delete:
                self.rag_engine.vector_db.delete(ids=ids_to_delete)
                self.rag_engine._preload_documents()
            logger.info(f"Deleted {len(ids_to_delete)} chunks for source: {filename}")
            return len(ids_to_delete)
        except Exception as e:
            logger.warning(f"Delete by source failed: {e}")
            return 0

    @staticmethod
    def _to_dict(doc) -> dict:
        return {
            "id": doc.id,
            "filename": doc.filename,
            "original_name": doc.original_name,
            "file_type": doc.file_type,
            "file_size": doc.file_size,
            "status": doc.status,
            "is_indexed": doc.is_indexed,
            "chunk_count": doc.chunk_count,
            "error_message": doc.error_message,
            "upload_time": doc.upload_time.isoformat() if doc.upload_time else None,
        }