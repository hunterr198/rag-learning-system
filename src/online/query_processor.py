"""
步骤 2：Query 预处理

目的：优化查询以提升检索效果

教学重点：
- 为什么原始查询往往不够好
- Query Expansion vs Query Rewriting
- Multi-Query 策略
"""
import re
from pathlib import Path
from typing import List, Optional

import sys
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from src.models import Intent, ProcessedQuery


class QueryProcessor:
    """
    查询预处理器
    
    预处理方法：
    1. 查询扩展：使用 LLM 生成同义词/相关词
    2. 查询改写：将口语化查询改写为更精确的形式
    3. 关键词提取：提取查询核心关键词
    4. 多查询生成：生成多个变体查询（Multi-Query）
    """
    
    def __init__(self, use_llm: bool = True):
        """
        初始化处理器
        
        Args:
            use_llm: 是否使用 LLM 进行处理
        """
        self.use_llm = use_llm
        
        # 停用词
        self._stop_words = {
            "的", "了", "是", "在", "我", "有", "和", "就", "不", "人",
            "一个", "上", "也", "很", "到", "说", "要", "去", "你",
            "the", "a", "an", "is", "are", "was", "were", "be",
            "to", "of", "in", "for", "on", "with", "at", "by",
        }
    
    def process(
        self, 
        query: str, 
        intent: Intent,
        expand: bool = True,
        rewrite: bool = True,
    ) -> ProcessedQuery:
        """
        处理查询
        
        Args:
            query: 原始查询
            intent: 查询意图
            expand: 是否扩展查询
            rewrite: 是否改写查询
            
        Returns:
            ProcessedQuery: 处理后的查询
        """
        # 1. 提取关键词
        keywords = self._extract_keywords(query)
        
        # 2. 查询改写
        rewritten_query = None
        if rewrite and self.use_llm and intent != Intent.CHITCHAT:
            rewritten_query = self._rewrite_query(query, intent)
        
        # 3. 查询扩展（生成多个变体）
        expanded_queries = []
        if expand and self.use_llm and intent != Intent.CHITCHAT:
            expanded_queries = self._expand_query(query, intent)
        
        return ProcessedQuery(
            original_query=query,
            intent=intent,
            rewritten_query=rewritten_query,
            expanded_queries=expanded_queries,
            keywords=keywords,
        )
    
    def _extract_keywords(self, query: str) -> List[str]:
        """
        提取查询关键词
        
        简单实现：移除停用词
        """
        # 分词
        tokens = re.findall(r'[\u4e00-\u9fff]+|[a-zA-Z]+', query)
        
        # 过滤停用词
        keywords = [
            t for t in tokens 
            if t.lower() not in self._stop_words and len(t) > 1
        ]
        
        return keywords
    
    def _rewrite_query(self, query: str, intent: Intent) -> Optional[str]:
        """
        使用 LLM 改写查询
        
        将口语化、模糊的查询改写为更精确的形式
        """
        from config.settings import LLM_PROVIDER
        
        try:
            if LLM_PROVIDER == "dashscope":
                return self._rewrite_with_dashscope(query, intent)
            else:
                return self._rewrite_with_openai(query, intent)
        except Exception as e:
            print(f"查询改写失败: {e}")
            return None
    
    def _rewrite_with_dashscope(self, query: str, intent: Intent) -> str:
        """使用千问改写"""
        import dashscope
        from dashscope import Generation
        from config.settings import DASHSCOPE_API_KEY, DASHSCOPE_LLM_MODEL
        
        dashscope.api_key = DASHSCOPE_API_KEY
        
        prompt = self._build_rewrite_prompt(query, intent)
        
        response = Generation.call(
            model=DASHSCOPE_LLM_MODEL,
            prompt=prompt,
            max_tokens=100,
        )
        
        if response.status_code == 200:
            return response.output.text.strip()
        
        return query
    
    def _rewrite_with_openai(self, query: str, intent: Intent) -> str:
        """使用 OpenAI 改写"""
        from openai import OpenAI
        from config.settings import OPENAI_API_KEY, OPENAI_BASE_URL, OPENAI_MODEL
        
        client = OpenAI(api_key=OPENAI_API_KEY, base_url=OPENAI_BASE_URL)
        
        prompt = self._build_rewrite_prompt(query, intent)
        
        response = client.chat.completions.create(
            model=OPENAI_MODEL,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=100,
        )
        
        return response.choices[0].message.content.strip()
    
    def _build_rewrite_prompt(self, query: str, intent: Intent) -> str:
        """构建改写 Prompt"""
        intent_hints = {
            Intent.FACTUAL: "将问题改写为一个明确的事实性问题",
            Intent.COMPARISON: "将问题改写为一个清晰的比较问题",
            Intent.HOW_TO: "将问题改写为一个具体的操作指南问题",
            Intent.SUMMARY: "将问题改写为一个明确的总结请求",
            Intent.CHITCHAT: "保持原样",
        }
        
        hint = intent_hints.get(intent, "")
        
        return f"""请改写以下查询，使其更加清晰、精确、适合信息检索。
{hint}
只返回改写后的查询，不要解释。

原查询：{query}
改写后："""
    
    def _expand_query(self, query: str, intent: Intent) -> List[str]:
        """
        查询扩展（Multi-Query）
        
        生成多个查询变体，提高召回率
        """
        from config.settings import LLM_PROVIDER
        
        try:
            if LLM_PROVIDER == "dashscope":
                return self._expand_with_dashscope(query)
            else:
                return self._expand_with_openai(query)
        except Exception as e:
            print(f"查询扩展失败: {e}")
            return []
    
    def _expand_with_dashscope(self, query: str) -> List[str]:
        """使用千问扩展"""
        import dashscope
        from dashscope import Generation
        from config.settings import DASHSCOPE_API_KEY, DASHSCOPE_LLM_MODEL
        
        dashscope.api_key = DASHSCOPE_API_KEY
        
        prompt = self._build_expansion_prompt(query)
        
        response = Generation.call(
            model=DASHSCOPE_LLM_MODEL,
            prompt=prompt,
            max_tokens=200,
        )
        
        if response.status_code == 200:
            lines = response.output.text.strip().split("\n")
            return [line.strip() for line in lines if line.strip() and line.strip() != query]
        
        return []
    
    def _expand_with_openai(self, query: str) -> List[str]:
        """使用 OpenAI 扩展"""
        from openai import OpenAI
        from config.settings import OPENAI_API_KEY, OPENAI_BASE_URL, OPENAI_MODEL
        
        client = OpenAI(api_key=OPENAI_API_KEY, base_url=OPENAI_BASE_URL)
        
        prompt = self._build_expansion_prompt(query)
        
        response = client.chat.completions.create(
            model=OPENAI_MODEL,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=200,
        )
        
        lines = response.choices[0].message.content.strip().split("\n")
        return [line.strip() for line in lines if line.strip() and line.strip() != query]
    
    def _build_expansion_prompt(self, query: str) -> str:
        """构建扩展 Prompt"""
        return f"""为以下查询生成3个语义相似但表述不同的变体查询，用于提高信息检索的召回率。
每行一个查询，不要编号，不要解释。

原查询：{query}

变体查询："""


# 使用示例
if __name__ == "__main__":
    processor = QueryProcessor(use_llm=False)
    
    query = "RAG是什么东西啊"
    intent = Intent.FACTUAL
    
    result = processor.process(query, intent, expand=False, rewrite=False)
    
    print(f"原始查询: {result.original_query}")
    print(f"意图: {result.intent.value}")
    print(f"关键词: {result.keywords}")
    print(f"改写查询: {result.rewritten_query}")
    print(f"扩展查询: {result.expanded_queries}")
