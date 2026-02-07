"""
步骤 4：重排序

目的：对召回结果进行精排

教学重点：
- Bi-Encoder vs Cross-Encoder
- 为什么两阶段检索（召回+精排）
- 重排序模型的选择
"""
from pathlib import Path
from typing import List, Optional
import numpy as np

import sys
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from config.settings import RERANKER_MODEL, RERANK_TOP_N
from src.models import RetrievedChunk


class Reranker:
    """
    重排序器
    
    使用 Cross-Encoder 模型对召回结果重新打分
    
    原理：
    - 召回阶段使用 Bi-Encoder（快但粗糙）
      - Query 和 Document 分别编码，计算向量相似度
      - 速度快，适合大规模检索
    
    - 重排阶段使用 Cross-Encoder（慢但精准）
      - Query 和 Document 一起输入模型
      - 精度高，但计算成本大
      - 只对 top-k 结果重排
    """
    
    def __init__(
        self, 
        model_name: str = RERANKER_MODEL,
        device: Optional[str] = None,
    ):
        """
        初始化重排序器
        
        Args:
            model_name: 重排序模型名称
            device: 运行设备（cpu/cuda）
        """
        self.model_name = model_name
        self.device = device
        self._model = None
        self._initialized = False
    
    def _initialize(self):
        """延迟初始化模型"""
        if self._initialized:
            return
        
        try:
            from sentence_transformers import CrossEncoder
            
            self._model = CrossEncoder(
                self.model_name,
                device=self.device,
            )
            self._initialized = True
            print(f"重排序模型已加载: {self.model_name}")
            
        except Exception as e:
            print(f"重排序模型加载失败: {e}")
            print("将使用原始分数排序")
            self._initialized = True
    
    def rerank(
        self, 
        query: str, 
        chunks: List[RetrievedChunk], 
        top_n: int = RERANK_TOP_N
    ) -> List[RetrievedChunk]:
        """
        对检索结果重排序
        
        Args:
            query: 查询文本
            chunks: 召回的文档块
            top_n: 返回数量
            
        Returns:
            List[RetrievedChunk]: 重排后的结果
        """
        if not chunks:
            return []
        
        # 初始化模型
        self._initialize()
        
        # 如果模型不可用，直接返回原始排序
        if self._model is None:
            return chunks[:top_n]
        
        # 准备输入
        pairs = [(query, chunk.text) for chunk in chunks]
        
        # 获取重排分数
        scores = self._model.predict(pairs, show_progress_bar=False)
        
        # 更新分数并排序
        for chunk, score in zip(chunks, scores):
            chunk.score = float(score)
            chunk.metadata["rerank_score"] = float(score)
        
        # 按新分数排序
        sorted_chunks = sorted(chunks, key=lambda x: x.score, reverse=True)
        
        return sorted_chunks[:top_n]
    
    def rerank_with_diversity(
        self, 
        query: str, 
        chunks: List[RetrievedChunk], 
        top_n: int = RERANK_TOP_N,
        diversity_weight: float = 0.3,
    ) -> List[RetrievedChunk]:
        """
        带多样性的重排序
        
        在保证相关性的同时，增加结果的多样性
        避免返回过于相似的内容
        
        Args:
            query: 查询文本
            chunks: 召回的文档块
            top_n: 返回数量
            diversity_weight: 多样性权重
            
        Returns:
            List[RetrievedChunk]: 重排后的结果
        """
        if not chunks:
            return []
        
        # 先按相关性排序
        reranked = self.rerank(query, chunks, top_n * 2)
        
        if len(reranked) <= top_n:
            return reranked
        
        # 使用 MMR (Maximal Marginal Relevance) 增加多样性
        selected = [reranked[0]]
        candidates = reranked[1:]
        
        while len(selected) < top_n and candidates:
            best_idx = -1
            best_mmr = float("-inf")
            
            for i, candidate in enumerate(candidates):
                # 相关性分数
                relevance = candidate.score
                
                # 与已选结果的最大相似度
                max_similarity = max(
                    self._text_similarity(candidate.text, s.text)
                    for s in selected
                )
                
                # MMR 分数
                mmr = (1 - diversity_weight) * relevance - diversity_weight * max_similarity
                
                if mmr > best_mmr:
                    best_mmr = mmr
                    best_idx = i
            
            if best_idx >= 0:
                selected.append(candidates.pop(best_idx))
        
        return selected
    
    def _text_similarity(self, text1: str, text2: str) -> float:
        """
        计算两段文本的相似度（简单实现）
        
        使用 Jaccard 相似度
        """
        import re
        
        # 分词
        tokens1 = set(re.findall(r'[\u4e00-\u9fff]+|[a-zA-Z]+', text1.lower()))
        tokens2 = set(re.findall(r'[\u4e00-\u9fff]+|[a-zA-Z]+', text2.lower()))
        
        if not tokens1 or not tokens2:
            return 0.0
        
        intersection = len(tokens1 & tokens2)
        union = len(tokens1 | tokens2)
        
        return intersection / union if union > 0 else 0.0


# 使用示例
if __name__ == "__main__":
    from src.models import RetrievedChunk
    
    # 测试数据
    chunks = [
        RetrievedChunk(
            chunk_id="1",
            text="RAG（检索增强生成）是一种AI技术，结合了检索和生成的优点。",
            score=0.8,
            source="vector",
        ),
        RetrievedChunk(
            chunk_id="2",
            text="向量数据库用于存储和检索高维向量，是RAG系统的核心组件。",
            score=0.7,
            source="vector",
        ),
        RetrievedChunk(
            chunk_id="3",
            text="今天天气很好，适合户外活动。",
            score=0.6,
            source="vector",
        ),
    ]
    
    reranker = Reranker()
    
    query = "什么是RAG？"
    results = reranker.rerank(query, chunks, top_n=2)
    
    print(f"查询: {query}")
    print("\n重排结果:")
    for i, chunk in enumerate(results, 1):
        print(f"{i}. [分数: {chunk.score:.4f}] {chunk.text[:50]}...")
