"""
步骤 5：向量化

目的：将文本转换为向量表示

教学重点：
- Embedding 的原理（语义空间）
- 向量维度与性能的权衡
- 批量处理和速率限制
"""
import time
from pathlib import Path
from typing import List, Optional
import numpy as np

import sys
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from config.settings import (
    DASHSCOPE_API_KEY, 
    EMBEDDING_MODEL, 
    EMBEDDING_DIMENSION
)


class EmbeddingService:
    """
    向量化服务
    
    使用千问 text-embedding-v4 进行向量化
    
    功能：
    - 单文本向量化
    - 批量向量化（带速率限制）
    - 缓存机制
    """
    
    def __init__(
        self,
        model: str = EMBEDDING_MODEL,
        dimension: int = EMBEDDING_DIMENSION,
        batch_size: int = 10,  # 千问 text-embedding-v4 API 单次最多 10 条
        rate_limit_delay: float = 0.1,  # 请求间隔
    ):
        """
        初始化 Embedding 服务
        
        Args:
            model: 模型名称
            dimension: 向量维度
            batch_size: 批处理大小
            rate_limit_delay: 速率限制延迟（秒）
        """
        self.model = model
        self.dimension = dimension
        self.batch_size = batch_size
        self.rate_limit_delay = rate_limit_delay
        
        # 简单缓存
        self._cache = {}
        
        # 初始化 dashscope
        import dashscope
        dashscope.api_key = DASHSCOPE_API_KEY
    
    def embed_text(self, text: str) -> np.ndarray:
        """
        单文本向量化
        
        Args:
            text: 输入文本
            
        Returns:
            np.ndarray: 向量表示
        """
        # 检查缓存
        cache_key = hash(text)
        if cache_key in self._cache:
            return self._cache[cache_key]
        
        # 调用 API
        embedding = self._call_embedding_api([text])[0]
        
        # 缓存结果
        self._cache[cache_key] = embedding
        
        return embedding
    
    def embed_texts(self, texts: List[str], show_progress: bool = True) -> np.ndarray:
        """
        批量文本向量化
        
        Args:
            texts: 文本列表
            show_progress: 是否显示进度
            
        Returns:
            np.ndarray: 向量矩阵 (n_texts, dimension)
        """
        if not texts:
            return np.array([])
        
        all_embeddings = []
        
        # 分批处理
        total_batches = (len(texts) + self.batch_size - 1) // self.batch_size
        
        for i in range(0, len(texts), self.batch_size):
            batch = texts[i:i + self.batch_size]
            batch_num = i // self.batch_size + 1
            
            if show_progress:
                print(f"Embedding batch {batch_num}/{total_batches}...")
            
            # 检查缓存
            uncached_texts = []
            uncached_indices = []
            cached_embeddings = {}
            
            for j, text in enumerate(batch):
                cache_key = hash(text)
                if cache_key in self._cache:
                    cached_embeddings[j] = self._cache[cache_key]
                else:
                    uncached_texts.append(text)
                    uncached_indices.append(j)
            
            # 调用 API 获取未缓存的
            if uncached_texts:
                new_embeddings = self._call_embedding_api(uncached_texts)
                
                # 更新缓存
                for idx, text, emb in zip(uncached_indices, uncached_texts, new_embeddings):
                    cache_key = hash(text)
                    self._cache[cache_key] = emb
                    cached_embeddings[idx] = emb
            
            # 按顺序组装结果
            batch_embeddings = [cached_embeddings[j] for j in range(len(batch))]
            all_embeddings.extend(batch_embeddings)
            
            # 速率限制
            if i + self.batch_size < len(texts):
                time.sleep(self.rate_limit_delay)
        
        return np.array(all_embeddings)
    
    def embed_query(self, query: str) -> np.ndarray:
        """
        查询向量化
        
        与 embed_text 相同，但语义上区分文档和查询
        某些模型对查询有不同的处理
        
        Args:
            query: 查询文本
            
        Returns:
            np.ndarray: 查询向量
        """
        return self.embed_text(query)
    
    def _call_embedding_api(self, texts: List[str]) -> List[np.ndarray]:
        """
        调用千问 Embedding API
        
        Args:
            texts: 文本列表
            
        Returns:
            List[np.ndarray]: 向量列表
        """
        from dashscope import TextEmbedding
        
        # 处理空文本
        texts = [t if t.strip() else "空" for t in texts]
        
        response = TextEmbedding.call(
            model=self.model,
            input=texts,
            dimension=self.dimension,
        )
        
        if response.status_code != 200:
            raise RuntimeError(
                f"Embedding API 调用失败: {response.code} - {response.message}"
            )
        
        # 提取向量
        embeddings = []
        for item in response.output["embeddings"]:
            embeddings.append(np.array(item["embedding"], dtype=np.float32))
        
        return embeddings
    
    def clear_cache(self):
        """清除缓存"""
        self._cache.clear()
    
    @property
    def cache_size(self) -> int:
        """获取缓存大小"""
        return len(self._cache)


# 使用示例
if __name__ == "__main__":
    # 初始化服务
    embedding_service = EmbeddingService()
    
    # 测试单文本
    text = "RAG（检索增强生成）是一种AI技术"
    vec = embedding_service.embed_text(text)
    print(f"单文本向量维度: {vec.shape}")
    
    # 测试批量
    texts = [
        "RAG 是检索增强生成",
        "向量数据库用于存储向量",
        "FAISS 是一个向量检索库",
    ]
    vecs = embedding_service.embed_texts(texts)
    print(f"批量向量形状: {vecs.shape}")
    
    # 测试相似度
    query = "什么是 RAG?"
    query_vec = embedding_service.embed_query(query)
    
    # 计算余弦相似度
    similarities = np.dot(vecs, query_vec) / (
        np.linalg.norm(vecs, axis=1) * np.linalg.norm(query_vec)
    )
    print(f"\n查询: {query}")
    for text, sim in zip(texts, similarities):
        print(f"  {sim:.4f}: {text}")
