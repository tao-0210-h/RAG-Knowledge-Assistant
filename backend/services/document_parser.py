import os
import logging
from typing import Optional

logger = logging.getLogger(__name__)

SUPPORTED_EXTENSIONS = {".pdf", ".docx", ".txt", ".md", ".markdown"}


class DocumentParser:
    def parse(self, file_path: str) -> dict:
        ext = os.path.splitext(file_path)[1].lower()

        if ext not in SUPPORTED_EXTENSIONS:
            raise ValueError(f"不支持的文件格式: {ext}")

        parser_map = {
            ".pdf": self._parse_pdf,
            ".docx": self._parse_docx,
            ".txt": self._parse_txt,
            ".md": self._parse_markdown,
            ".markdown": self._parse_markdown,
        }

        parser_fn = parser_map[ext]
        result = parser_fn(file_path)

        logger.info(f"解析完成: {os.path.basename(file_path)}, "
                     f"类型={ext}, 字符数={len(result['content'])}, "
                     f"章节数={len(result['metadata'].get('sections', []))}")
        return result

    def _parse_pdf(self, file_path: str) -> dict:
        from pypdf import PdfReader

        reader = PdfReader(file_path)
        sections = []
        full_text_parts = []

        for page_num, page in enumerate(reader.pages, start=1):
            text = page.extract_text() or ""
            text = text.strip()
            if not text:
                continue

            full_text_parts.append(text)
            sections.append({
                "title": f"第{page_num}页",
                "content": text,
                "start_page": page_num,
                "char_count": len(text),
            })

        content = "\n\n".join(full_text_parts)

        return {
            "content": content,
            "metadata": {
                "source": os.path.basename(file_path),
                "file_type": "pdf",
                "total_pages": len(reader.pages),
                "sections": sections,
            },
        }

    def _parse_docx(self, file_path: str) -> dict:
        from docx import Document
        from docx.enum.style import WD_STYLE_TYPE

        doc = Document(file_path)
        sections = []
        current_section = {"title": "前言", "content": "", "start_page": 1}
        full_text_parts = []

        for paragraph in doc.paragraphs:
            text = paragraph.text.strip()
            if not text:
                continue

            style_name = paragraph.style.name if paragraph.style else "Normal"

            is_heading = False
            if paragraph.style and paragraph.style.type == WD_STYLE_TYPE.PARAGRAPH:
                if style_name.startswith("Heading") or style_name.startswith("标题"):
                    is_heading = True

            if is_heading:
                if current_section["content"]:
                    sections.append({
                        "title": current_section["title"],
                        "content": current_section["content"].strip(),
                        "start_page": current_section["start_page"],
                        "char_count": len(current_section["content"].strip()),
                    })
                current_section = {
                    "title": text,
                    "content": text + "\n",
                    "start_page": len(sections) + 1,
                }
            else:
                current_section["content"] += text + "\n"

            full_text_parts.append(text)

        if current_section["content"]:
            sections.append({
                "title": current_section["title"],
                "content": current_section["content"].strip(),
                "start_page": current_section["start_page"],
                "char_count": len(current_section["content"].strip()),
            })

        content = "\n\n".join(full_text_parts)

        return {
            "content": content,
            "metadata": {
                "source": os.path.basename(file_path),
                "file_type": "docx",
                "total_pages": len(doc.paragraphs),
                "sections": sections,
            },
        }

    def _parse_txt(self, file_path: str) -> dict:
        with open(file_path, "r", encoding="utf-8") as f:
            raw_text = f.read()

        lines = raw_text.split("\n")

        has_headings = any(
            line.strip().startswith("#") and len(line.strip()) < 100
            for line in lines
        )

        sections = []
        full_text_parts = []

        if has_headings:
            current_section = {"title": "前言", "content": "", "start_page": 1}
            for line in lines:
                stripped = line.strip()
                if not stripped:
                    continue

                if stripped.startswith("#") and len(stripped) < 100:
                    if current_section["content"]:
                        sections.append({
                            "title": current_section["title"],
                            "content": current_section["content"].strip(),
                            "start_page": current_section["start_page"],
                            "char_count": len(current_section["content"].strip()),
                        })
                    current_section = {
                        "title": stripped.lstrip("#").strip(),
                        "content": stripped + "\n",
                        "start_page": len(sections) + 1,
                    }
                else:
                    current_section["content"] += stripped + "\n"

                full_text_parts.append(stripped)

            if current_section["content"]:
                sections.append({
                    "title": current_section["title"],
                    "content": current_section["content"].strip(),
                    "start_page": current_section["start_page"],
                    "char_count": len(current_section["content"].strip()),
                })
        else:
            current_section = {"title": "第一部分", "content": "", "start_page": 1}
            for line in lines:
                stripped = line.strip()
                if not stripped:
                    if current_section["content"]:
                        sections.append({
                            "title": current_section["title"],
                            "content": current_section["content"].strip(),
                            "start_page": current_section["start_page"],
                            "char_count": len(current_section["content"].strip()),
                        })
                        current_section = {
                            "title": f"第{len(sections) + 1}部分",
                            "content": "",
                            "start_page": len(sections) + 1,
                        }
                    continue

                current_section["content"] += stripped + "\n"
                full_text_parts.append(stripped)

            if current_section["content"]:
                sections.append({
                    "title": current_section["title"],
                    "content": current_section["content"].strip(),
                    "start_page": current_section["start_page"],
                    "char_count": len(current_section["content"].strip()),
                })

        content = "\n".join(full_text_parts)

        return {
            "content": content,
            "metadata": {
                "source": os.path.basename(file_path),
                "file_type": "txt",
                "total_pages": len(sections),
                "sections": sections,
            },
        }

    def _parse_markdown(self, file_path: str) -> dict:
        with open(file_path, "r", encoding="utf-8") as f:
            raw_text = f.read()

        import markdown as md_lib

        html = md_lib.markdown(raw_text)

        sections = []
        current_section = {"title": "前言", "content": "", "start_page": 1}
        full_text_parts = []

        lines = raw_text.split("\n")
        for line in lines:
            stripped = line.strip()
            if not stripped:
                continue

            is_heading = False
            heading_level = 0
            if stripped.startswith("# "):
                is_heading = True
                heading_level = 1
            elif stripped.startswith("## "):
                is_heading = True
                heading_level = 2
            elif stripped.startswith("### "):
                is_heading = True
                heading_level = 3

            if is_heading:
                if current_section["content"]:
                    sections.append({
                        "title": current_section["title"],
                        "content": current_section["content"].strip(),
                        "start_page": current_section["start_page"],
                        "char_count": len(current_section["content"].strip()),
                    })
                current_section = {
                    "title": stripped.lstrip("#").strip(),
                    "content": stripped + "\n",
                    "start_page": len(sections) + 1,
                }
            else:
                current_section["content"] += stripped + "\n"

            full_text_parts.append(stripped)

        if current_section["content"]:
            sections.append({
                "title": current_section["title"],
                "content": current_section["content"].strip(),
                "start_page": current_section["start_page"],
                "char_count": len(current_section["content"].strip()),
            })

        content = "\n".join(full_text_parts)

        return {
            "content": content,
            "metadata": {
                "source": os.path.basename(file_path),
                "file_type": "md",
                "total_pages": len(sections),
                "sections": sections,
            },
        }
