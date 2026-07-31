# 测试文档解析器

import os
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from backend.services.document_parser import DocumentParser


def test_txt_parser():
    parser = DocumentParser()

    with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False, encoding="utf-8") as f:
        f.write("# 第一章 总则\n")
        f.write("\n")
        f.write("本公司致力于提供优质的产品和服务。\n")
        f.write("员工应遵守公司规章制度。\n")
        f.write("\n")
        f.write("# 第二章 考勤制度\n")
        f.write("\n")
        f.write("工作时间为周一至周五，上午9点至下午6点。\n")
        f.write("迟到早退将扣除相应薪资。\n")
        f.write("\n")
        f.write("# 第三章 福利政策\n")
        f.write("\n")
        f.write("公司为员工提供五险一金。\n")
        f.write("年度带薪休假15天。\n")
        txt_path = f.name

    try:
        result = parser.parse(txt_path)
        meta = result["metadata"]

        assert meta["file_type"] == "txt", f"Expected txt, got {meta['file_type']}"
        assert meta["source"].endswith(".txt"), f"Source mismatch: {meta['source']}"
        assert len(meta["sections"]) == 3, f"Expected 3 sections, got {len(meta['sections'])}"

        titles = [s["title"] for s in meta["sections"]]
        assert "第一章 总则" in titles, f"Missing section: {titles}"
        assert "第二章 考勤制度" in titles, f"Missing section: {titles}"
        assert "第三章 福利政策" in titles, f"Missing section: {titles}"

        assert len(result["content"]) > 0, "Content should not be empty"

        print("✅ TXT 解析测试通过")
        print(f"   源文件: {meta['source']}")
        print(f"   总字符: {len(result['content'])}")
        print(f"   分章节数: {len(meta['sections'])}")
        for s in meta["sections"]:
            print(f"   [{s['title']}] 字数={s['char_count']}")
    finally:
        os.unlink(txt_path)


def test_markdown_parser():
    parser = DocumentParser()

    with tempfile.NamedTemporaryFile(mode="w", suffix=".md", delete=False, encoding="utf-8") as f:
        f.write("# 员工手册\n\n")
        f.write("## 入职指引\n\n")
        f.write("新员工入职流程包括以下步骤：\n\n")
        f.write("1. 填写入职登记表\n")
        f.write("2. 提交相关证件\n")
        f.write("3. 参加入职培训\n\n")
        f.write("## 行为规范\n\n")
        f.write("所有员工必须遵守公司行为准则。\n")
        f.write("保密义务：员工对公司商业秘密负有保密责任。\n\n")
        f.write("## 薪酬福利\n\n")
        f.write("薪资结构：基本工资 + 绩效奖金 + 年终分红。\n")
        md_path = f.name

    try:
        result = parser.parse(md_path)
        meta = result["metadata"]

        assert meta["file_type"] == "md", f"Expected md, got {meta['file_type']}"
        assert len(meta["sections"]) >= 2, f"Expected >=2 sections, got {len(meta['sections'])}"

        section_titles = [s["title"] for s in meta["sections"]]
        print("✅ Markdown 解析测试通过")
        print(f"   源文件: {meta['source']}")
        print(f"   总字符: {len(result['content'])}")
        print(f"   分章节数: {len(meta['sections'])}")
        for s in meta["sections"]:
            print(f"   [{s['title']}] 字数={s['char_count']}")
    finally:
        os.unlink(md_path)


def test_docx_parser():
    try:
        from docx import Document
    except ImportError:
        print("⚠️  python-docx 未安装，跳过 DOCX 测试")
        return

    parser = DocumentParser()

    doc = Document()
    doc.add_heading("员工行为准则", level=0)
    doc.add_paragraph("本准则适用于公司全体员工。")

    doc.add_heading("考勤要求", level=1)
    doc.add_paragraph("标准工作时间为每天8小时。")
    doc.add_paragraph("请事假需提前申请。")

    doc.add_heading("保密规定", level=1)
    doc.add_paragraph("员工需签署保密协议。")
    doc.add_paragraph("离职后仍需遵守保密义务。")

    with tempfile.NamedTemporaryFile(suffix=".docx", delete=False) as f:
        docx_path = f.name
        doc.save(docx_path)

    try:
        result = parser.parse(docx_path)
        meta = result["metadata"]

        assert meta["file_type"] == "docx", f"Expected docx, got {meta['file_type']}"
        assert len(meta["sections"]) >= 2, f"Expected >=2 sections, got {len(meta['sections'])}"

        print("✅ DOCX 解析测试通过")
        print(f"   源文件: {meta['source']}")
        print(f"   总字符: {len(result['content'])}")
        print(f"   分章节数: {len(meta['sections'])}")
        for s in meta["sections"]:
            print(f"   [{s['title']}] 字数={s['char_count']}")
    finally:
        os.unlink(docx_path)


def test_unsupported_format():
    parser = DocumentParser()

    try:
        parser.parse("test.xlsx")
        print("❌ 应抛出 ValueError")
    except ValueError as e:
        print(f"✅ 正确拒绝不支持的格式: {e}")


if __name__ == "__main__":
    test_txt_parser()
    test_markdown_parser()
    test_docx_parser()
    test_unsupported_format()
    print("\n🎉 所有解析器测试通过！")
