import os
import sys
import logging

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, BASE_DIR)

from backend.config.settings import settings
from backend.config.logging_config import setup_logging

setup_logging()
logger = logging.getLogger(__name__)


def index_knowledge_base():
    print("=" * 60)
    print("NovaTech 知识库索引脚本")
    print("=" * 60)
    print()

    kb_dir = settings.KNOWLEDGE_BASE_DIR
    model_path = settings.MODEL_PATH
    persist_dir = settings.VECTOR_STORE_DIR

    print(f"知识库目录: {kb_dir}")
    print(f"模型路径: {model_path}")
    print(f"向量存储: {persist_dir}")
    print()

    if not os.path.exists(kb_dir):
        print(f"错误: 知识库目录不存在: {kb_dir}")
        sys.exit(1)

    files = os.listdir(kb_dir)
    doc_files = [f for f in files if f.endswith(('.pdf', '.txt', '.docx', '.xlsx'))]

    if not doc_files:
        print("警告: 知识库目录中没有找到可索引的文件")
        print("支持的格式: .pdf, .txt, .docx, .xlsx")
        sys.exit(0)

    print(f"找到 {len(doc_files)} 个文件:")
    for f in doc_files:
        print(f"  - {f}")
    print()

    try:
        from langchain_community.embeddings import HuggingFaceEmbeddings
        from langchain_community.vectorstores import Chroma

        print("正在加载Embedding模型...")
        embedding = HuggingFaceEmbeddings(
            model_name=model_path,
            model_kwargs={'device': settings.EMBEDDING_DEVICE},
            encode_kwargs={'normalize_embeddings': settings.EMBEDDING_NORMALIZE}
        )
        print("Embedding模型加载成功")

        if os.path.exists(persist_dir):
            import shutil
            print(f"清理旧的向量存储: {persist_dir}")
            shutil.rmtree(persist_dir)

        os.makedirs(persist_dir, exist_ok=True)

        vector_db = Chroma(
            persist_directory=persist_dir,
            embedding_function=embedding
        )

        total_chunks = 0
        for doc_file in doc_files:
            doc_path = os.path.join(kb_dir, doc_file)
            try:
                chunks = []
                metadatas = []
                ids = []

                if doc_file.endswith('.txt'):
                    print(f"  处理: {doc_file}")
                    with open(doc_path, 'r', encoding='utf-8') as f:
                        content = f.read()

                    chunk_size = 500
                    overlap = 50
                    for i in range(0, len(content), chunk_size - overlap):
                        chunk = content[i:i + chunk_size]
                        if len(chunk.strip()) > 50:
                            chunks.append(chunk)
                            chunk_idx = len(chunks) - 1
                            metadatas.append({
                                "source": doc_file,
                                "page": 0,
                                "chunk_id": chunk_idx
                            })
                            ids.append(f"{doc_file}_chunk_{chunk_idx}")

                elif doc_file.endswith('.pdf'):
                    print(f"  处理: {doc_file}")
                    try:
                        from pypdf import PdfReader
                        reader = PdfReader(doc_path)
                        for page_idx, page in enumerate(reader.pages):
                            text = page.extract_text()
                            if text and len(text.strip()) > 0:
                                chunk_size = 500
                                overlap = 50
                                for i in range(0, len(text), chunk_size - overlap):
                                    chunk = text[i:i + chunk_size]
                                    if len(chunk.strip()) > 30:
                                        chunks.append(chunk)
                                        chunk_idx = len(chunks) - 1
                                        metadatas.append({
                                            "source": doc_file,
                                            "page": page_idx + 1,
                                            "chunk_id": chunk_idx
                                        })
                                        ids.append(f"{doc_file}_p{page_idx + 1}_chunk_{chunk_idx}")
                    except ImportError:
                        print(f"    警告: pypdf未安装，跳过PDF文件")
                        continue

                if chunks:
                    vector_db.add_texts(
                        texts=chunks,
                        metadatas=metadatas,
                        ids=ids
                    )
                    total_chunks += len(chunks)
                    print(f"    索引 {len(chunks)} 个分块")

            except Exception as e:
                logger.error(f"索引文件 {doc_file} 失败: {e}")
                print(f"    错误: {e}")

        print()
        print(f"索引完成! 共索引 {total_chunks} 个分块")
        print(f"向量存储路径: {persist_dir}")

        try:
            count = vector_db._collection.count()
            print(f"Chroma文档数量: {count}")
        except Exception:
            pass

        print()
        print("完成! 现在可以启动系统了:")
        print("  python backend/run.py user    # 启动用户端")
        print("  python backend/run.py admin   # 启动管理端")
        print("  python backend/run.py all     # 双端启动")

    except ImportError as e:
        print(f"错误: 缺少必要的依赖包: {e}")
        print("请先安装依赖: pip install -r requirements.txt")
        sys.exit(1)
    except Exception as e:
        logger.error(f"索引失败: {e}", exc_info=True)
        print(f"错误: {e}")
        sys.exit(1)


if __name__ == "__main__":
    index_knowledge_base()