import logging
from typing import Optional

logger = logging.getLogger(__name__)

DEFAULT_CHUNK_SIZE = 800
DEFAULT_CHUNK_OVERLAP = 100


class SemanticChunker:
    def __init__(self, chunk_size: int = DEFAULT_CHUNK_SIZE,
                 chunk_overlap: int = DEFAULT_CHUNK_OVERLAP):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

    def chunk(self, parsed_doc: dict) -> dict:
        from langchain_text_splitters import RecursiveCharacterTextSplitter

        metadata = parsed_doc["metadata"]
        sections = metadata.get("sections", [])
        source = metadata["source"]
        file_type = metadata["file_type"]

        splitter = RecursiveCharacterTextSplitter(
            chunk_size=self.chunk_size,
            chunk_overlap=self.chunk_overlap,
            separators=["\n\n", "\n", "。", "！", "？", "；", "，", " ", ""],
        )

        chunks = []
        chunk_index = 0

        if not sections:
            text = parsed_doc["content"]
            split_texts = splitter.split_text(text)
            for i, text_chunk in enumerate(split_texts):
                chunks.append({
                    "text": text_chunk,
                    "metadata": {
                        "source": source,
                        "file_type": file_type,
                        "page": 1,
                        "section": "全文",
                        "chunk_index": chunk_index,
                        "char_count": len(text_chunk),
                    },
                })
                chunk_index += 1
        else:
            for section in sections:
                section_title = section["title"]
                section_page = section.get("start_page", 1)
                section_content = section["content"]

                if not section_content.strip():
                    continue

                split_texts = splitter.split_text(section_content)

                for i, text_chunk in enumerate(split_texts):
                    chunks.append({
                        "text": text_chunk,
                        "metadata": {
                            "source": source,
                            "file_type": file_type,
                            "page": section_page,
                            "section": section_title,
                            "chunk_index": chunk_index,
                            "char_count": len(text_chunk),
                        },
                    })
                    chunk_index += 1

        logger.info(f"分块完成: {source}, 章节数={len(sections)}, 分块数={len(chunks)}, "
                     f"chunk_size={self.chunk_size}, overlap={self.chunk_overlap}")

        return {
            "chunks": chunks,
            "total_chunks": len(chunks),
        }
