"""
离线流水线

将离线阶段的所有步骤串联起来：
1. 文档上传
2. 文档解析
3. 文档切片
4. 增强处理
5. 向量化
6. 索引构建
"""
from pathlib import Path
from typing import List, Optional, Dict, Any
import json

import sys
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from config.settings import (
    DOCUMENTS_DIR,
    INDEX_DIR,
    CHUNK_SIZE,
    CHUNK_OVERLAP,
)
from src.models import Document, ParsedDocument, Chunk, EnhancedChunk
from src.offline.uploader import DocumentUploader
from src.offline.parser import DocumentParser
from src.offline.chunker import DocumentChunker
from src.offline.enhancer import ChunkEnhancer
from src.offline.embedding import EmbeddingService
from src.offline.indexer import VectorIndexer


class OfflinePipeline:
    """
    离线处理流水线
    
    将文档处理的所有步骤封装为一个流水线
    """
    
    def __init__(
        self,
        chunk_size: int = CHUNK_SIZE,
        chunk_overlap: int = CHUNK_OVERLAP,
        chunk_strategy: str = "recursive",
        use_llm_enhancement: bool = False,
    ):
        """
        初始化流水线
        
        Args:
            chunk_size: 切片大小
            chunk_overlap: 切片重叠
            chunk_strategy: 切片策略
            use_llm_enhancement: 是否使用 LLM 增强
        """
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.chunk_strategy = chunk_strategy
        
        # 初始化各组件
        self.uploader = DocumentUploader()
        self.parser = DocumentParser()
        self.chunker = DocumentChunker(chunk_size, chunk_overlap)
        self.enhancer = ChunkEnhancer(use_llm=use_llm_enhancement)
        self.embedding_service = EmbeddingService()
        self.indexer = VectorIndexer()
        
        # 处理统计
        self.stats: Dict[str, Any] = {}
    
    def process_file(self, file_path: str) -> Dict[str, Any]:
        """
        处理单个文件
        
        Args:
            file_path: 文件路径
            
        Returns:
            dict: 处理结果统计
        """
        return self.process_files([file_path])
    
    def process_directory(self, dir_path: str) -> Dict[str, Any]:
        """
        处理目录中的所有文件
        
        Args:
            dir_path: 目录路径
            
        Returns:
            dict: 处理结果统计
        """
        documents = self.uploader.upload_directory(dir_path)
        file_paths = [doc.file_path for doc in documents]
        return self.process_files(file_paths, documents=documents)
    
    def process_files(
        self, 
        file_paths: List[str],
        documents: Optional[List[Document]] = None,
    ) -> Dict[str, Any]:
        """
        处理多个文件
        
        Args:
            file_paths: 文件路径列表
            documents: 已上传的文档列表（可选）
            
        Returns:
            dict: 处理结果统计
        """
        self.stats = {
            "total_files": len(file_paths),
            "processed_files": 0,
            "total_chunks": 0,
            "total_vectors": 0,
            "errors": [],
        }
        
        all_chunks: List[EnhancedChunk] = []
        
        # 步骤 1 & 2: 上传和解析
        print("\n=== 步骤 1 & 2: 文档上传和解析 ===")
        parsed_docs: List[ParsedDocument] = []
        
        for file_path in file_paths:
            try:
                # 上传
                if documents:
                    doc = next((d for d in documents if d.file_path == file_path), None)
                    if doc is None:
                        doc = self.uploader.upload_file(file_path)
                else:
                    doc = self.uploader.upload_file(file_path)
                
                # 解析
                parsed = self.parser.parse(doc)
                parsed_docs.append(parsed)
                
                print(f"  ✓ {doc.file_name} ({len(parsed.text)} 字符)")
                self.stats["processed_files"] += 1
                
            except Exception as e:
                print(f"  ✗ {file_path}: {e}")
                self.stats["errors"].append({"file": file_path, "error": str(e)})
        
        # 步骤 3: 切片
        print("\n=== 步骤 3: 文档切片 ===")
        all_raw_chunks: List[Chunk] = []
        
        for parsed_doc in parsed_docs:
            chunks = self.chunker.chunk(parsed_doc, strategy=self.chunk_strategy)
            all_raw_chunks.extend(chunks)
            print(f"  {parsed_doc.file_name}: {len(chunks)} 个切片")
        
        self.stats["total_chunks"] = len(all_raw_chunks)
        print(f"  共 {len(all_raw_chunks)} 个切片")
        
        # 步骤 4: 增强
        print("\n=== 步骤 4: 增强处理 ===")
        for parsed_doc in parsed_docs:
            doc_chunks = [c for c in all_raw_chunks if c.doc_id == parsed_doc.id]
            enhanced = self.enhancer.enhance(
                doc_chunks,
                doc_title=parsed_doc.file_name,
            )
            all_chunks.extend(enhanced)
        
        print(f"  增强完成，共 {len(all_chunks)} 个切片")
        
        # 步骤 5: 向量化
        print("\n=== 步骤 5: 向量化 ===")
        texts = [chunk.enhanced_text for chunk in all_chunks]
        embeddings = self.embedding_service.embed_texts(texts)
        
        self.stats["total_vectors"] = len(embeddings)
        print(f"  生成 {len(embeddings)} 个向量")
        
        # 步骤 6: 索引构建
        print("\n=== 步骤 6: 索引构建 ===")
        self.indexer.build_index(embeddings, all_chunks)
        self.indexer.save()
        
        print(f"  索引已保存: {INDEX_DIR}")
        
        # 保存统计信息
        stats_path = INDEX_DIR / "pipeline_stats.json"
        with open(stats_path, "w", encoding="utf-8") as f:
            json.dump(self.stats, f, ensure_ascii=False, indent=2)
        
        print("\n=== 离线处理完成 ===")
        print(f"  处理文件: {self.stats['processed_files']}/{self.stats['total_files']}")
        print(f"  生成切片: {self.stats['total_chunks']}")
        print(f"  向量数量: {self.stats['total_vectors']}")
        
        return self.stats
    
    def get_indexer(self) -> VectorIndexer:
        """获取索引器（用于在线检索）"""
        return self.indexer
    
    def get_embedding_service(self) -> EmbeddingService:
        """获取 Embedding 服务（用于在线检索）"""
        return self.embedding_service


# 使用示例
if __name__ == "__main__":
    # 创建流水线
    pipeline = OfflinePipeline(
        chunk_size=500,
        chunk_overlap=100,
        chunk_strategy="recursive",
    )
    
    # 检查是否有测试文档
    test_docs = list(DOCUMENTS_DIR.glob("*"))
    
    if test_docs:
        print(f"发现 {len(test_docs)} 个文档，开始处理...")
        stats = pipeline.process_directory(str(DOCUMENTS_DIR))
    else:
        print(f"请在 {DOCUMENTS_DIR} 目录放入文档后再运行")
        print("支持的格式: PDF, Markdown, TXT, DOCX")
