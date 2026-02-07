"""
步骤 3：检索环节

目的：从索引中召回相关文档

教学重点：
- 向量检索 vs 关键词检索的优劣
- 为什么混合检索通常更好
- RRF (Reciprocal Rank Fusion) 原理
"""
from pathlib import Path
from typing import List, Optional, Dict
import numpy as np

import sys
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from config.settings import RETRIEVAL_TOP_K
from src.models import ProcessedQuery, RetrievedChunk
from src.offline.embedding import EmbeddingService
from src.offline.indexer import VectorIndexer


class HybridRetriever:
    """
    混合检索器
    
    检索策略：
    1. 向量检索：语义相似度搜索
    2. 关键词检索：BM25 关键词匹配
    3. 混合检索：融合向量和关键词结果
    
    功能：
    - 多路召回
    - 结果去重
    - 分数融合（RRF）
    """
    
    def __init__(
        self, 
        indexer: VectorIndexer,
        embedding_service: EmbeddingService,
        vector_weight: float = 0.7,  # 向量检索权重
        bm25_weight: float = 0.3,    # BM25 权重
    ):
        """
        初始化检索器
        
        Args:
            indexer: 向量索引器
            embedding_service: Embedding 服务
            vector_weight: 向量检索权重
            bm25_weight: BM25 检索权重
        """
        self.indexer = indexer
        self.embedding_service = embedding_service
        self.vector_weight = vector_weight
        self.bm25_weight = bm25_weight
    
    def retrieve(
        self, 
        query: ProcessedQuery, 
        top_k: int = RETRIEVAL_TOP_K,
        strategy: str = "hybrid",  # vector, bm25, hybrid
    ) -> List[RetrievedChunk]:
        """
        检索相关文档
        
        Args:
            query: 处理后的查询
            top_k: 返回数量
            strategy: 检索策略
            
        Returns:
            List[RetrievedChunk]: 检索结果
        """
        if strategy == "vector":
            return self._vector_retrieve(query, top_k)
        elif strategy == "bm25":
            return self._bm25_retrieve(query, top_k)
        elif strategy == "hybrid":
            return self._hybrid_retrieve(query, top_k)
        else:
            raise ValueError(f"未知的检索策略: {strategy}")
    
    def _vector_retrieve(
        self, 
        query: ProcessedQuery, 
        top_k: int
    ) -> List[RetrievedChunk]:
        """
        向量检索
        
        基于语义相似度搜索
        优点：理解语义，同义词也能匹配
        缺点：专业术语可能匹配不准
        """
        # 获取查询向量
        query_text = query.rewritten_query or query.original_query
        query_vector = self.embedding_service.embed_query(query_text)
        
        # 搜索
        results = self.indexer.search(query_vector, top_k)
        
        # 转换为 RetrievedChunk
        chunks = []
        for idx, dist, meta in results:
            # L2 距离转相似度分数（距离越小越相似）
            score = 1 / (1 + dist)
            
            chunk = RetrievedChunk(
                chunk_id=meta["id"],
                text=meta["text"],
                score=score,
                source="vector",
                metadata=meta.get("metadata", {}),
            )
            chunks.append(chunk)
        
        return chunks
    
    def _bm25_retrieve(
        self, 
        query: ProcessedQuery, 
        top_k: int
    ) -> List[RetrievedChunk]:
        """
        BM25 关键词检索
        
        基于词频匹配
        优点：精确匹配专业术语
        缺点：不理解语义，同义词无法匹配
        """
        query_text = query.original_query
        
        # 搜索
        results = self.indexer.search_bm25(query_text, top_k)
        
        # 转换为 RetrievedChunk
        chunks = []
        for idx, score, meta in results:
            chunk = RetrievedChunk(
                chunk_id=meta["id"],
                text=meta["text"],
                score=score,
                source="bm25",
                metadata=meta.get("metadata", {}),
            )
            chunks.append(chunk)
        
        return chunks
    
    def _hybrid_retrieve(
        self, 
        query: ProcessedQuery, 
        top_k: int
    ) -> List[RetrievedChunk]:
        """
        混合检索
        
        结合向量检索和 BM25 的优点
        使用 RRF (Reciprocal Rank Fusion) 融合分数
        """
        # 分别检索
        vector_results = self._vector_retrieve(query, top_k * 2)
        bm25_results = self._bm25_retrieve(query, top_k * 2)
        
        # RRF 融合
        k = 60  # RRF 参数
        
        # 计算 RRF 分数
        rrf_scores: Dict[str, float] = {}
        chunk_map: Dict[str, RetrievedChunk] = {}
        
        # 向量检索结果
        for rank, chunk in enumerate(vector_results, 1):
            rrf_score = self.vector_weight * (1 / (k + rank))
            rrf_scores[chunk.chunk_id] = rrf_scores.get(chunk.chunk_id, 0) + rrf_score
            chunk_map[chunk.chunk_id] = chunk
        
        # BM25 检索结果
        for rank, chunk in enumerate(bm25_results, 1):
            rrf_score = self.bm25_weight * (1 / (k + rank))
            rrf_scores[chunk.chunk_id] = rrf_scores.get(chunk.chunk_id, 0) + rrf_score
            if chunk.chunk_id not in chunk_map:
                chunk_map[chunk.chunk_id] = chunk
        
        # 按 RRF 分数排序
        sorted_ids = sorted(rrf_scores.keys(), key=lambda x: rrf_scores[x], reverse=True)
        
        # 返回 top-k
        results = []
        for chunk_id in sorted_ids[:top_k]:
            chunk = chunk_map[chunk_id]
            chunk.score = rrf_scores[chunk_id]
            chunk.source = "hybrid"
            results.append(chunk)
        
        return results
    
    def retrieve_with_multi_query(
        self, 
        query: ProcessedQuery, 
        top_k: int = RETRIEVAL_TOP_K,
    ) -> List[RetrievedChunk]:
        """
        Multi-Query 检索
        
        使用原始查询和扩展查询分别检索，然后融合结果
        """
        all_results: Dict[str, RetrievedChunk] = {}
        all_scores: Dict[str, float] = {}
        
        # 原始查询
        queries = [query.original_query]
        
        # 添加改写查询
        if query.rewritten_query:
            queries.append(query.rewritten_query)
        
        # 添加扩展查询
        queries.extend(query.expanded_queries)
        
        # 对每个查询检索
        for i, q_text in enumerate(queries):
            # 创建临时查询对象
            temp_query = ProcessedQuery(
                original_query=q_text,
                intent=query.intent,
            )
            
            results = self._hybrid_retrieve(temp_query, top_k)
            
            # 权重：原始查询权重高
            weight = 1.0 if i == 0 else 0.5
            
            for rank, chunk in enumerate(results, 1):
                if chunk.chunk_id not in all_results:
                    all_results[chunk.chunk_id] = chunk
                    all_scores[chunk.chunk_id] = 0
                
                all_scores[chunk.chunk_id] += weight * chunk.score
        
        # 按总分排序
        sorted_ids = sorted(all_scores.keys(), key=lambda x: all_scores[x], reverse=True)
        
        results = []
        for chunk_id in sorted_ids[:top_k]:
            chunk = all_results[chunk_id]
            chunk.score = all_scores[chunk_id]
            results.append(chunk)
        
        return results


# 使用示例
if __name__ == "__main__":
    print("HybridRetriever 需要先构建索引才能使用")
    print("请参考 offline_pipeline.py 构建索引后再测试")
