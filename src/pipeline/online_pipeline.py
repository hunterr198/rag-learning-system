"""
在线流水线

将在线阶段的所有步骤串联起来：
1. 意图分类
2. Query 预处理
3. 检索环节
4. 重排序
5. 生成阶段
"""
from pathlib import Path
from typing import List, Optional, Dict, Any, Generator

import sys
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from config.settings import RETRIEVAL_TOP_K, RERANK_TOP_N
from src.models import Intent, ProcessedQuery, RetrievedChunk, Answer
from src.online.intent_classifier import IntentClassifier
from src.online.query_processor import QueryProcessor
from src.online.retriever import HybridRetriever
from src.online.reranker import Reranker
from src.online.generator import AnswerGenerator
from src.offline.embedding import EmbeddingService
from src.offline.indexer import VectorIndexer


class OnlinePipeline:
    """
    在线查询流水线
    
    将查询处理的所有步骤封装为一个流水线
    """
    
    def __init__(
        self,
        indexer: Optional[VectorIndexer] = None,
        embedding_service: Optional[EmbeddingService] = None,
        use_llm_intent: bool = False,
        use_llm_query: bool = False,
        use_reranker: bool = True,
        retrieval_strategy: str = "hybrid",
    ):
        """
        初始化流水线
        
        Args:
            indexer: 向量索引器（可选，会自动加载）
            embedding_service: Embedding 服务（可选，会自动创建）
            use_llm_intent: 是否使用 LLM 进行意图分类
            use_llm_query: 是否使用 LLM 进行查询处理
            use_reranker: 是否使用重排序
            retrieval_strategy: 检索策略 (vector/bm25/hybrid)
        """
        self.use_reranker = use_reranker
        self.retrieval_strategy = retrieval_strategy
        
        # 初始化或加载索引
        if indexer is not None:
            self.indexer = indexer
        else:
            self.indexer = VectorIndexer()
            self.indexer.load()
        
        # 初始化 Embedding 服务
        self.embedding_service = embedding_service or EmbeddingService()
        
        # 初始化各组件
        self.intent_classifier = IntentClassifier(use_llm=use_llm_intent)
        self.query_processor = QueryProcessor(use_llm=use_llm_query)
        self.retriever = HybridRetriever(self.indexer, self.embedding_service)
        self.reranker = Reranker() if use_reranker else None
        self.generator = AnswerGenerator()
        
        # 处理统计
        self.stats: Dict[str, Any] = {}
    
    def query(
        self,
        query: str,
        top_k: int = RETRIEVAL_TOP_K,
        top_n: int = RERANK_TOP_N,
        skip_intent: bool = False,
        skip_query_processing: bool = False,
        verbose: bool = False,
    ) -> Answer:
        """
        处理查询并生成答案
        
        Args:
            query: 用户查询
            top_k: 检索返回数量
            top_n: 重排后保留数量
            skip_intent: 跳过意图分类
            skip_query_processing: 跳过查询预处理
            verbose: 是否打印详细信息
            
        Returns:
            Answer: 生成的答案
        """
        self.stats = {
            "query": query,
            "steps": {},
        }
        
        # 步骤 1: 意图分类
        if verbose:
            print("\n=== 步骤 1: 意图分类 ===")
        
        if skip_intent:
            intent = Intent.FACTUAL
        else:
            intent = self.intent_classifier.classify(query)
        
        self.stats["steps"]["intent"] = intent.value
        
        if verbose:
            print(f"  意图: {intent.value}")
        
        # 闲聊直接返回
        if intent == Intent.CHITCHAT:
            return Answer(
                query=query,
                answer="您好！我是一个问答助手，请问有什么可以帮您的？",
                sources=[],
                metadata={"intent": intent.value, "skipped_retrieval": True},
            )
        
        # 步骤 2: Query 预处理
        if verbose:
            print("\n=== 步骤 2: Query 预处理 ===")
        
        if skip_query_processing:
            processed_query = ProcessedQuery(
                original_query=query,
                intent=intent,
            )
        else:
            processed_query = self.query_processor.process(
                query, intent,
                expand=False,  # 默认不扩展，提高速度
                rewrite=False,  # 默认不改写，提高速度
            )
        
        self.stats["steps"]["query_processing"] = {
            "keywords": processed_query.keywords,
            "rewritten": processed_query.rewritten_query,
            "expanded": processed_query.expanded_queries,
        }
        
        if verbose:
            print(f"  关键词: {processed_query.keywords}")
            if processed_query.rewritten_query:
                print(f"  改写: {processed_query.rewritten_query}")
        
        # 步骤 3: 检索
        if verbose:
            print("\n=== 步骤 3: 检索 ===")
        
        chunks = self.retriever.retrieve(
            processed_query,
            top_k=top_k,
            strategy=self.retrieval_strategy,
        )
        
        self.stats["steps"]["retrieval"] = {
            "strategy": self.retrieval_strategy,
            "retrieved": len(chunks),
        }
        
        if verbose:
            print(f"  策略: {self.retrieval_strategy}")
            print(f"  召回: {len(chunks)} 个文档")
        
        # 步骤 4: 重排序
        if verbose:
            print("\n=== 步骤 4: 重排序 ===")
        
        if self.use_reranker and self.reranker is not None and chunks:
            reranked_chunks = self.reranker.rerank(query, chunks, top_n=top_n)
        else:
            reranked_chunks = chunks[:top_n]
        
        self.stats["steps"]["rerank"] = {
            "enabled": self.use_reranker,
            "after_rerank": len(reranked_chunks),
        }
        
        if verbose:
            print(f"  重排: {'启用' if self.use_reranker else '跳过'}")
            print(f"  保留: {len(reranked_chunks)} 个文档")
        
        # 步骤 5: 生成
        if verbose:
            print("\n=== 步骤 5: 生成 ===")
        
        answer = self.generator.generate(query, reranked_chunks)
        
        # 添加统计信息
        answer.metadata.update(self.stats)
        
        if verbose:
            print(f"  答案长度: {len(answer.answer)} 字符")
            print(f"  引用来源: {len(answer.sources)} 个")
        
        return answer
    
    def query_stream(
        self,
        query: str,
        top_k: int = RETRIEVAL_TOP_K,
        top_n: int = RERANK_TOP_N,
    ) -> Generator[str, None, None]:
        """
        流式查询
        
        Args:
            query: 用户查询
            top_k: 检索返回数量
            top_n: 重排后保留数量
            
        Yields:
            str: 答案片段
        """
        # 前置处理（不流式）
        intent = self.intent_classifier.classify(query)
        
        if intent == Intent.CHITCHAT:
            yield "您好！我是一个问答助手，请问有什么可以帮您的？"
            return
        
        processed_query = self.query_processor.process(
            query, intent,
            expand=False,
            rewrite=False,
        )
        
        chunks = self.retriever.retrieve(
            processed_query,
            top_k=top_k,
            strategy=self.retrieval_strategy,
        )
        
        if self.use_reranker and self.reranker is not None and chunks:
            reranked_chunks = self.reranker.rerank(query, chunks, top_n=top_n)
        else:
            reranked_chunks = chunks[:top_n]
        
        # 流式生成
        yield from self.generator.generate_stream(query, reranked_chunks)
    
    def get_retrieval_results(
        self,
        query: str,
        top_k: int = RETRIEVAL_TOP_K,
    ) -> List[RetrievedChunk]:
        """
        仅检索，不生成（用于调试）
        
        Args:
            query: 用户查询
            top_k: 返回数量
            
        Returns:
            List[RetrievedChunk]: 检索结果
        """
        intent = self.intent_classifier.classify(query)
        processed_query = self.query_processor.process(query, intent, expand=False, rewrite=False)
        
        return self.retriever.retrieve(
            processed_query,
            top_k=top_k,
            strategy=self.retrieval_strategy,
        )


# 使用示例
if __name__ == "__main__":
    # 创建流水线
    pipeline = OnlinePipeline(
        use_llm_intent=False,  # 使用规则分类更快
        use_llm_query=False,   # 不使用查询预处理
        use_reranker=True,     # 使用重排序
        retrieval_strategy="hybrid",
    )
    
    # 测试查询
    test_queries = [
        "什么是RAG？",
        "如何构建向量索引？",
        "你好",
    ]
    
    for query in test_queries:
        print(f"\n{'='*50}")
        print(f"查询: {query}")
        print("="*50)
        
        answer = pipeline.query(query, verbose=True)
        
        print(f"\n回答: {answer.answer}")
