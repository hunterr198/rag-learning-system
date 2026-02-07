"""
步骤 2：文档解析

目的：将不同格式文档转换为统一的纯文本

教学重点：
- 解析质量直接影响 RAG 效果
- 不同格式需要不同的解析策略
- 表格、图片需要特殊处理
"""
import uuid
from pathlib import Path
from typing import Optional

import sys
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from src.models import Document, ParsedDocument


class DocumentParser:
    """
    多格式文档解析器
    
    支持格式：
    - PDF: 使用 pdfplumber（保留布局）
    - Markdown: 使用 markdown-it 解析
    - TXT: 直接读取
    - Word: 使用 python-docx
    """
    
    def __init__(self):
        """初始化解析器"""
        self._parsers = {
            ".pdf": self._parse_pdf,
            ".md": self._parse_markdown,
            ".txt": self._parse_txt,
            ".docx": self._parse_docx,
        }
    
    def parse(self, document: Document) -> ParsedDocument:
        """
        解析文档
        
        Args:
            document: 原始文档对象
            
        Returns:
            ParsedDocument: 解析后的文档
        """
        file_type = document.file_type.lower()
        
        if file_type not in self._parsers:
            raise ValueError(f"不支持的文件类型: {file_type}")
        
        # 调用对应的解析器
        text = self._parsers[file_type](document)
        
        return ParsedDocument(
            id=str(uuid.uuid4()),
            source_doc_id=document.id,
            text=text,
            file_name=document.file_name,
            file_type=document.file_type,
            metadata={
                **document.metadata,
                "original_size": document.file_size,
                "parsed_length": len(text),
            },
        )
    
    def _parse_pdf(self, document: Document) -> str:
        """
        解析 PDF 文件
        
        使用 pdfplumber 提取文本，保留基本布局
        """
        try:
            import pdfplumber
            import io
            
            text_parts = []
            
            with pdfplumber.open(io.BytesIO(document.content)) as pdf:
                for page_num, page in enumerate(pdf.pages, 1):
                    page_text = page.extract_text()
                    if page_text:
                        text_parts.append(f"[第 {page_num} 页]\n{page_text}")
                    
                    # 提取表格（可选）
                    tables = page.extract_tables()
                    for table in tables:
                        if table:
                            table_text = self._format_table(table)
                            text_parts.append(f"[表格]\n{table_text}")
            
            return "\n\n".join(text_parts)
            
        except ImportError:
            # 回退到 PyMuPDF
            return self._parse_pdf_pymupdf(document)
    
    def _parse_pdf_pymupdf(self, document: Document) -> str:
        """使用 PyMuPDF 解析 PDF（备选方案）"""
        try:
            import fitz  # PyMuPDF
            import io
            
            text_parts = []
            doc = fitz.open(stream=document.content, filetype="pdf")
            
            for page_num, page in enumerate(doc, 1):
                text = page.get_text()
                if text.strip():
                    text_parts.append(f"[第 {page_num} 页]\n{text}")
            
            doc.close()
            return "\n\n".join(text_parts)
            
        except ImportError:
            raise ImportError("请安装 pdfplumber 或 PyMuPDF: pip install pdfplumber pymupdf")
    
    def _format_table(self, table: list) -> str:
        """将表格格式化为文本"""
        if not table:
            return ""
        
        rows = []
        for row in table:
            cells = [str(cell) if cell else "" for cell in row]
            rows.append(" | ".join(cells))
        
        return "\n".join(rows)
    
    def _parse_markdown(self, document: Document) -> str:
        """
        解析 Markdown 文件
        
        保留文本结构，移除格式标记
        """
        try:
            from markdown_it import MarkdownIt
            
            text = document.content.decode("utf-8")
            md = MarkdownIt()
            
            # 解析并提取纯文本
            tokens = md.parse(text)
            plain_text = self._extract_text_from_tokens(tokens)
            
            return plain_text
            
        except ImportError:
            # 简单回退：直接返回原文
            return document.content.decode("utf-8")
    
    def _extract_text_from_tokens(self, tokens) -> str:
        """从 markdown-it tokens 提取文本"""
        text_parts = []
        
        for token in tokens:
            if token.type == "inline" and token.content:
                text_parts.append(token.content)
            elif token.type in ["fence", "code_block"]:
                # 保留代码块
                text_parts.append(f"```\n{token.content}\n```")
            elif hasattr(token, "children") and token.children:
                text_parts.append(self._extract_text_from_tokens(token.children))
        
        return "\n".join(text_parts)
    
    def _parse_txt(self, document: Document) -> str:
        """
        解析 TXT 文件
        
        直接解码文本内容
        """
        # 尝试多种编码
        encodings = ["utf-8", "gbk", "gb2312", "latin-1"]
        
        for encoding in encodings:
            try:
                return document.content.decode(encoding)
            except UnicodeDecodeError:
                continue
        
        # 最后尝试忽略错误
        return document.content.decode("utf-8", errors="ignore")
    
    def _parse_docx(self, document: Document) -> str:
        """
        解析 Word 文档
        
        提取段落和表格内容
        """
        try:
            from docx import Document as DocxDocument
            import io
            
            doc = DocxDocument(io.BytesIO(document.content))
            text_parts = []
            
            # 提取段落
            for para in doc.paragraphs:
                if para.text.strip():
                    text_parts.append(para.text)
            
            # 提取表格
            for table in doc.tables:
                table_rows = []
                for row in table.rows:
                    cells = [cell.text for cell in row.cells]
                    table_rows.append(" | ".join(cells))
                if table_rows:
                    text_parts.append("[表格]\n" + "\n".join(table_rows))
            
            return "\n\n".join(text_parts)
            
        except ImportError:
            raise ImportError("请安装 python-docx: pip install python-docx")


# 使用示例
if __name__ == "__main__":
    parser = DocumentParser()
    # 需要先通过 uploader 获取 Document 对象
    # parsed = parser.parse(document)
    # print(f"解析结果: {parsed.text[:500]}...")
