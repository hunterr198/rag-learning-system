"""
步骤 6：索引构建

目的：构建可高效检索的向量索引

教学重点：
- FAISS 索引类型对比
- 近似最近邻 (ANN) 原理
- 元数据管理
"""
import json
import pickle
from pathlib import Path
from typing import List, Optional, Dict, Any, Tuple
import numpy as np

import sys
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from config.settings import (
    FAISS_INDEX_PATH,
    CHUNKS_METADATA_PATH,
    BM25_INDEX_PATH,
    EMBEDDING_DIMENSION,
)
from src.models import EnhancedChunk


class VectorIndexer:
    """
    向量索引器
    
    使用 FAISS 构建索引
    
    索引类型：
    - IndexFlatL2: 精确搜索（小规模）
    - IndexIVFFlat: 倒排索引（中等规模）
    - IndexHNSW: 图索引（大规模）
    """
    
    def __init__(
        self,
        dimension: int = EMBEDDING_DIMENSION,
        index_type: str = "flat",  # flat, ivf, hnsw
    ):
        """
        初始化索引器
        
        Args:
            dimension: 向量维度
            index_type: 索引类型
        """
        import faiss
        
        self.dimension = dimension
        self.index_type = index_type
        self.index = None
        self.chunks_metadata: List[Dict[str, Any]] = []
        
        # BM25 索引（关键词检索）
        self.bm25_index = None
        self.bm25_corpus = []
    
    def build_index(
        self, 
        embeddings: np.ndarray, 
        chunks: List[EnhancedChunk],
        build_bm25: bool = True,
    ):
        """
        构建索引
        
        Args:
            embeddings: 向量矩阵 (n_chunks, dimension)
            chunks: 增强切片列表
            build_bm25: 是否构建 BM25 索引
        """
        import faiss
        
        if len(embeddings) != len(chunks):
            raise ValueError("向量数量与切片数量不匹配")
        
        n_vectors = len(embeddings)
        
        # 1. 创建 FAISS 索引
        if self.index_type == "flat":
            # 精确搜索（L2 距离）
            # 适合小规模数据（<10万）
            self.index = faiss.IndexFlatL2(self.dimension)
            
        elif self.index_type == "ivf":
            # 倒排文件索引
            # 适合中等规模（10万-100万）
            nlist = min(100, max(1, n_vectors // 100))  # 聚类数
            quantizer = faiss.IndexFlatL2(self.dimension)
            self.index = faiss.IndexIVFFlat(quantizer, self.dimension, nlist)
            # IVF 需要训练
            if n_vectors > 0:
                self.index.train(embeddings.astype(np.float32))
                
        elif self.index_type == "hnsw":
            # 层级可导航小世界图
            # 适合大规模（>100万）
            M = 32  # 每个节点的连接数
            self.index = faiss.IndexHNSWFlat(self.dimension, M)
            
        else:
            raise ValueError(f"未知的索引类型: {self.index_type}")
        
        # 2. 添加向量
        if n_vectors > 0:
            self.index.add(embeddings.astype(np.float32))
        
        # 3. 存储元数据
        self.chunks_metadata = []
        for i, chunk in enumerate(chunks):
            self.chunks_metadata.append({
                "id": chunk.id,
                "doc_id": chunk.doc_id,
                "text": chunk.original_text,
                "enhanced_text": chunk.enhanced_text,
                "index": chunk.index,
                "keywords": chunk.keywords,
                "metadata": chunk.metadata,
            })
        
        # 4. 构建 BM25 索引
        if build_bm25:
            self._build_bm25_index(chunks)
        
        print(f"索引构建完成: {n_vectors} 个向量")
    
    def _build_bm25_index(self, chunks: List[EnhancedChunk]):
        """构建 BM25 关键词索引"""
        from rank_bm25 import BM25Okapi
        
        # 分词
        self.bm25_corpus = []
        for chunk in chunks:
            # 简单分词：按空格和标点切分
            import re
            tokens = re.findall(r'[\u4e00-\u9fff]+|[a-zA-Z]+', chunk.original_text.lower())
            self.bm25_corpus.append(tokens)
        
        if self.bm25_corpus:
            self.bm25_index = BM25Okapi(self.bm25_corpus)
    
    def search(
        self, 
        query_vector: np.ndarray, 
        top_k: int = 10
    ) -> List[Tuple[int, float, Dict]]:
        """
        向量检索
        
        Args:
            query_vector: 查询向量
            top_k: 返回数量
            
        Returns:
            List[Tuple[int, float, Dict]]: (索引, 距离, 元数据) 列表
        """
        if self.index is None:
            raise RuntimeError("索引未构建")
        
        # 确保查询向量形状正确
        if query_vector.ndim == 1:
            query_vector = query_vector.reshape(1, -1)
        
        # 搜索
        distances, indices = self.index.search(
            query_vector.astype(np.float32), 
            min(top_k, self.index.ntotal)
        )
        
        # 组装结果
        results = []
        for idx, dist in zip(indices[0], distances[0]):
            if idx >= 0 and idx < len(self.chunks_metadata):
                results.append((
                    int(idx),
                    float(dist),
                    self.chunks_metadata[idx]
                ))
        
        return results
    
    def search_bm25(self, query: str, top_k: int = 10) -> List[Tuple[int, float, Dict]]:
        """
        BM25 关键词检索
        
        Args:
            query: 查询文本
            top_k: 返回数量
            
        Returns:
            List[Tuple[int, float, Dict]]: (索引, 分数, 元数据) 列表
        """
        if self.bm25_index is None:
            return []
        
        # 分词
        import re
        query_tokens = re.findall(r'[\u4e00-\u9fff]+|[a-zA-Z]+', query.lower())
        
        # 获取分数
        scores = self.bm25_index.get_scores(query_tokens)
        
        # 排序并返回 top-k
        top_indices = np.argsort(scores)[::-1][:top_k]
        
        results = []
        for idx in top_indices:
            if scores[idx] > 0:
                results.append((
                    int(idx),
                    float(scores[idx]),
                    self.chunks_metadata[idx]
                ))
        
        return results
    
    def save(self, 
             faiss_path: Optional[Path] = None,
             metadata_path: Optional[Path] = None,
             bm25_path: Optional[Path] = None):
        """
        保存索引
        
        Args:
            faiss_path: FAISS 索引保存路径
            metadata_path: 元数据保存路径
            bm25_path: BM25 索引保存路径
        """
        import faiss
        
        faiss_path = faiss_path or FAISS_INDEX_PATH
        metadata_path = metadata_path or CHUNKS_METADATA_PATH
        bm25_path = bm25_path or BM25_INDEX_PATH
        
        # 保存 FAISS 索引
        if self.index is not None:
            faiss.write_index(self.index, str(faiss_path))
            print(f"FAISS 索引已保存: {faiss_path}")
        
        # 保存元数据
        with open(metadata_path, "w", encoding="utf-8") as f:
            json.dump(self.chunks_metadata, f, ensure_ascii=False, indent=2)
        print(f"元数据已保存: {metadata_path}")
        
        # 保存 BM25 索引
        if self.bm25_index is not None:
            with open(bm25_path, "wb") as f:
                pickle.dump({
                    "index": self.bm25_index,
                    "corpus": self.bm25_corpus,
                }, f)
            print(f"BM25 索引已保存: {bm25_path}")
    
    def load(self,
             faiss_path: Optional[Path] = None,
             metadata_path: Optional[Path] = None,
             bm25_path: Optional[Path] = None):
        """
        加载索引
        
        Args:
            faiss_path: FAISS 索引路径
            metadata_path: 元数据路径
            bm25_path: BM25 索引路径
        """
        import faiss
        
        faiss_path = faiss_path or FAISS_INDEX_PATH
        metadata_path = metadata_path or CHUNKS_METADATA_PATH
        bm25_path = bm25_path or BM25_INDEX_PATH
        
        # 加载 FAISS 索引
        if Path(faiss_path).exists():
            self.index = faiss.read_index(str(faiss_path))
            print(f"FAISS 索引已加载: {self.index.ntotal} 个向量")
        
        # 加载元数据
        if Path(metadata_path).exists():
            with open(metadata_path, "r", encoding="utf-8") as f:
                self.chunks_metadata = json.load(f)
            print(f"元数据已加载: {len(self.chunks_metadata)} 条")
        
        # 加载 BM25 索引
        if Path(bm25_path).exists():
            with open(bm25_path, "rb") as f:
                data = pickle.load(f)
                self.bm25_index = data["index"]
                self.bm25_corpus = data["corpus"]
            print(f"BM25 索引已加载")
    
    @property
    def size(self) -> int:
        """获取索引大小"""
        return self.index.ntotal if self.index else 0


# 使用示例
if __name__ == "__main__":
    # 模拟数据
    n_vectors = 100
    dimension = 1024
    
    # 随机向量
    embeddings = np.random.randn(n_vectors, dimension).astype(np.float32)
    
    # 模拟切片
    from src.models import EnhancedChunk
    chunks = [
        EnhancedChunk(
            id=f"chunk-{i}",
            doc_id="doc-1",
            original_text=f"这是第 {i} 个测试文本",
            enhanced_text=f"测试文档 - 这是第 {i} 个测试文本",
            index=i,
            keywords=[f"关键词{i}"],
            metadata={"source": "test"},
        )
        for i in range(n_vectors)
    ]
    
    # 构建索引
    indexer = VectorIndexer(dimension=dimension, index_type="flat")
    indexer.build_index(embeddings, chunks)
    
    # 搜索测试
    query_vec = np.random.randn(dimension).astype(np.float32)
    results = indexer.search(query_vec, top_k=5)
    
    print("\n向量检索结果:")
    for idx, dist, meta in results:
        print(f"  [{idx}] 距离={dist:.4f}: {meta['text']}")
    
    # BM25 检索
    bm25_results = indexer.search_bm25("测试文本", top_k=5)
    print("\nBM25 检索结果:")
    for idx, score, meta in bm25_results:
        print(f"  [{idx}] 分数={score:.4f}: {meta['text']}")
