import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from backend.services.document_parser import DocumentParser
from backend.services.chunker import SemanticChunker

kb_dir = os.path.join(os.path.dirname(__file__), "..", "..", "knowledge_base")
os.makedirs(kb_dir, exist_ok=True)

txt_path = os.path.join(kb_dir, "test_employee_handbook.txt")
with open(txt_path, "w", encoding="utf-8") as f:
    f.write("# Chapter 1 总则\n\n")
    f.write("本公司致力于提供优质的产品和服务。\n")
    f.write("员工应遵守公司规章制度。\n\n")
    f.write("# Chapter 2 考勤制度\n\n")
    f.write("工作时间为周一至周五，上午9点至下午6点。\n")
    f.write("迟到早退将扣除相应薪资。\n\n")
    f.write("# Chapter 3 福利政策\n\n")
    f.write("公司为员工提供五险一金。\n")
    f.write("年度带薪休假15天。\n")

md_path = os.path.join(kb_dir, "test_guide.md")
with open(md_path, "w", encoding="utf-8") as f:
    f.write("# 新员工入职指引\n\n")
    f.write("## 入职流程\n\n")
    f.write("1. 填写入职登记表\n")
    f.write("2. 提交相关证件\n")
    f.write("3. 参加入职培训\n\n")
    f.write("## 行为规范\n\n")
    f.write("所有员工必须遵守公司行为准则。\n")
    f.write("保密义务：员工对公司商业秘密负有保密责任。\n\n")
    f.write("## 薪酬福利\n\n")
    f.write("薪资结构：基本工资 + 绩效奖金 + 年终分红。\n")

parser = DocumentParser()
chunker = SemanticChunker(chunk_size=200, chunk_overlap=30)

for path in [txt_path, md_path]:
    parsed = parser.parse(path)
    result = chunker.chunk(parsed)
    meta = parsed["metadata"]

    print(f"\nFile: {os.path.basename(path)}")
    print(f"  Sections: {len(meta['sections'])}")
    print(f"  Chunks: {result['total_chunks']}")
    for c in result["chunks"]:
        md = c["metadata"]
        print(f"    [{md['section']}] chunk_{md['chunk_index']} ({md['char_count']} chars)")
        print(f"      source={md['source']}, page={md['page']}, file_type={md['file_type']}")

os.unlink(txt_path)
os.unlink(md_path)
print("\nE2E pipeline test passed!")
