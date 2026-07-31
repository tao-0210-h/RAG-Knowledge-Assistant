import os
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from backend.services.document_parser import DocumentParser
from backend.services.chunker import SemanticChunker


def test_chunker_with_sections():
    parser = DocumentParser()
    chunker = SemanticChunker(chunk_size=200, chunk_overlap=30)

    with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False, encoding="utf-8") as f:
        f.write("# 第一章 总则\n\n")
        f.write("本公司致力于提供优质的产品和服务，员工应遵守公司规章制度。\n")
        f.write("我们的使命是通过创新和卓越，为客户创造最大价值。\n")
        f.write("公司核心价值观：诚信、创新、协作、共赢。\n\n")
        f.write("# 第二章 考勤制度\n\n")
        f.write("工作时间为周一至周五，上午9点至下午6点，中午12点至1点为午休时间。\n")
        f.write("迟到早退将扣除相应薪资，连续旷工三天视为自动离职。\n")
        f.write("加班需提前申请，经部门经理批准后方可执行。\n\n")
        f.write("# 第三章 福利政策\n\n")
        f.write("公司为员工提供五险一金，包括养老、医疗、失业、工伤、生育保险和住房公积金。\n")
        f.write("年度带薪休假15天，工龄超过5年的员工可享受20天年假。\n")
        f.write("公司定期组织员工体检，并提供健身补贴。\n")
        txt_path = f.name

    try:
        parsed = parser.parse(txt_path)
        result = chunker.chunk(parsed)

        chunks = result["chunks"]
        total = result["total_chunks"]

        assert total > 0, "Chunks should not be empty"
        assert total >= 3, f"Expected >=3 chunks from 3 sections, got {total}"

        sources = set(c["metadata"]["source"] for c in chunks)
        assert len(sources) == 1 and txt_path.split("\\")[-1] in list(sources)[0], f"Source mismatch"

        sections_found = set(c["metadata"]["section"] for c in chunks)
        assert len(sections_found) >= 2, f"Should cover multiple sections, got: {sections_found}"

        for chunk in chunks:
            assert "text" in chunk
            assert "metadata" in chunk
            assert "source" in chunk["metadata"]
            assert "page" in chunk["metadata"]
            assert "section" in chunk["metadata"]
            assert "chunk_index" in chunk["metadata"]
            assert len(chunk["text"]) > 0, "Chunk text should not be empty"

        print(f"Chunker 测试通过")
        print(f"   总分块数: {total}")
        print(f"   覆盖章节: {sections_found}")
        for c in chunks:
            print(f"   [{c['metadata']['section']}] chunk_{c['metadata']['chunk_index']} "
                  f"({c['metadata']['char_count']}字)")
    finally:
        os.unlink(txt_path)


def test_chunker_no_sections():
    parser = DocumentParser()
    chunker = SemanticChunker(chunk_size=100, chunk_overlap=20)

    with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False, encoding="utf-8") as f:
        f.write("这是一段没有标题的文本。" * 20)
        txt_path = f.name

    try:
        parsed = parser.parse(txt_path)
        result = chunker.chunk(parsed)

        chunks = result["chunks"]
        total = result["total_chunks"]

        assert total > 0, "Should produce chunks even without sections"

        for chunk in chunks:
            assert chunk["metadata"]["section"] in ("第一部分", "全文", "前言")

        print(f"Chunker 无标题测试通过: {total} chunks")
    finally:
        os.unlink(txt_path)


def test_chunker_different_sizes():
    parser = DocumentParser()

    with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False, encoding="utf-8") as f:
        for i in range(10):
            f.write(f"这是第{i+1}段内容，用于测试不同大小的分块器效果。\n" * 5)
        txt_path = f.name

    try:
        parsed = parser.parse(txt_path)

        small_chunker = SemanticChunker(chunk_size=100, chunk_overlap=20)
        small_result = small_chunker.chunk(parsed)

        large_chunker = SemanticChunker(chunk_size=500, chunk_overlap=50)
        large_result = large_chunker.chunk(parsed)

        assert small_result["total_chunks"] > large_result["total_chunks"], \
            f"Smaller chunk_size should produce more chunks: {small_result['total_chunks']} vs {large_result['total_chunks']}"

        print(f"Chunker 大小对比测试通过")
        print(f"   chunk_size=100: {small_result['total_chunks']} chunks")
        print(f"   chunk_size=500: {large_result['total_chunks']} chunks")
    finally:
        os.unlink(txt_path)


if __name__ == "__main__":
    test_chunker_with_sections()
    test_chunker_no_sections()
    test_chunker_different_sizes()
    print("\n🎉 所有 Chunker 测试通过！")
