"""
步骤 1：文档上传

目的：统一管理文档输入，支持多种文件格式

教学重点：
- 文件类型验证确保只处理支持的格式
- 元数据提取为后续处理提供上下文
- 批量上传提高处理效率
"""
import os
import uuid
from pathlib import Path
from datetime import datetime
from typing import List, Optional

import sys
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from config.settings import SUPPORTED_FILE_TYPES, DOCUMENTS_DIR
from src.models import Document


class DocumentUploader:
    """
    文档上传器
    
    支持：
    - 单文件上传
    - 目录批量上传
    - 文件类型验证
    - 元数据提取（文件名、大小、类型、上传时间）
    """
    
    def __init__(self, supported_types: Optional[List[str]] = None):
        """
        初始化上传器
        
        Args:
            supported_types: 支持的文件类型列表，默认使用配置
        """
        self.supported_types = supported_types or SUPPORTED_FILE_TYPES
    
    def _validate_file(self, file_path: str) -> bool:
        """
        验证文件是否支持
        
        Args:
            file_path: 文件路径
            
        Returns:
            bool: 是否支持该文件类型
        """
        path = Path(file_path)
        if not path.exists():
            raise FileNotFoundError(f"文件不存在: {file_path}")
        if not path.is_file():
            raise ValueError(f"不是文件: {file_path}")
        if path.suffix.lower() not in self.supported_types:
            raise ValueError(
                f"不支持的文件类型: {path.suffix}，"
                f"支持的类型: {self.supported_types}"
            )
        return True
    
    def _extract_metadata(self, file_path: Path) -> dict:
        """
        提取文件元数据
        
        Args:
            file_path: 文件路径
            
        Returns:
            dict: 文件元数据
        """
        stat = file_path.stat()
        return {
            "created_time": datetime.fromtimestamp(stat.st_ctime).isoformat(),
            "modified_time": datetime.fromtimestamp(stat.st_mtime).isoformat(),
            "permissions": oct(stat.st_mode),
        }
    
    def upload_file(self, file_path: str) -> Document:
        """
        上传单个文件
        
        Args:
            file_path: 文件路径
            
        Returns:
            Document: 文档对象
        """
        self._validate_file(file_path)
        path = Path(file_path)
        
        # 读取文件内容
        with open(path, "rb") as f:
            content = f.read()
        
        # 创建文档对象
        doc = Document(
            id=str(uuid.uuid4()),
            file_path=str(path.absolute()),
            file_name=path.name,
            file_type=path.suffix.lower(),
            file_size=len(content),
            upload_time=datetime.now(),
            content=content,
            metadata=self._extract_metadata(path),
        )
        
        return doc
    
    def upload_directory(
        self, 
        dir_path: str, 
        recursive: bool = True
    ) -> List[Document]:
        """
        批量上传目录中的文档
        
        Args:
            dir_path: 目录路径
            recursive: 是否递归处理子目录
            
        Returns:
            List[Document]: 文档列表
        """
        path = Path(dir_path)
        if not path.exists():
            raise FileNotFoundError(f"目录不存在: {dir_path}")
        if not path.is_dir():
            raise ValueError(f"不是目录: {dir_path}")
        
        documents = []
        
        # 获取文件列表
        if recursive:
            files = path.rglob("*")
        else:
            files = path.glob("*")
        
        for file_path in files:
            if file_path.is_file() and file_path.suffix.lower() in self.supported_types:
                try:
                    doc = self.upload_file(str(file_path))
                    documents.append(doc)
                except Exception as e:
                    print(f"警告：跳过文件 {file_path}: {e}")
        
        return documents


# 使用示例
if __name__ == "__main__":
    uploader = DocumentUploader()
    
    # 测试单文件上传
    # doc = uploader.upload_file("path/to/file.pdf")
    # print(f"上传成功: {doc.file_name}, 大小: {doc.file_size} bytes")
    
    # 测试目录上传
    # docs = uploader.upload_directory("path/to/docs")
    # print(f"共上传 {len(docs)} 个文档")
