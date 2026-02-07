"""
步骤 1：意图分类

目的：理解用户查询的意图

教学重点：
- 意图分类如何优化检索策略
- 闲聊过滤减少无效检索
- Few-shot 分类的实现
"""
from pathlib import Path
from typing import Optional

import sys
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from src.models import Intent


class IntentClassifier:
    """
    意图分类器
    
    意图类别：
    - FACTUAL: 事实查询（"XX 是什么？"）
    - COMPARISON: 比较查询（"A 和 B 有什么区别？"）
    - HOW_TO: 操作指南（"如何做 XX？"）
    - SUMMARY: 总结请求（"总结一下 XX"）
    - CHITCHAT: 闲聊（不需要检索）
    """
    
    def __init__(self, use_llm: bool = True):
        """
        初始化分类器
        
        Args:
            use_llm: 是否使用 LLM 分类，否则使用规则
        """
        self.use_llm = use_llm
        
        # 规则匹配关键词
        self._patterns = {
            Intent.FACTUAL: [
                "是什么", "什么是", "定义", "含义", "意思",
                "what is", "what's", "define", "meaning",
            ],
            Intent.COMPARISON: [
                "区别", "不同", "对比", "比较", "vs", "versus",
                "difference", "compare", "different",
            ],
            Intent.HOW_TO: [
                "如何", "怎么", "怎样", "步骤", "方法", "教程",
                "how to", "how do", "how can", "tutorial", "guide",
            ],
            Intent.SUMMARY: [
                "总结", "概括", "摘要", "归纳", "要点",
                "summarize", "summary", "overview", "brief",
            ],
            Intent.CHITCHAT: [
                "你好", "谢谢", "再见", "哈哈", "嗯",
                "hello", "hi", "thanks", "bye", "ok", "yes", "no",
            ],
        }
    
    def classify(self, query: str) -> Intent:
        """
        对查询进行意图分类
        
        Args:
            query: 用户查询
            
        Returns:
            Intent: 意图类型
        """
        if self.use_llm:
            return self._classify_with_llm(query)
        else:
            return self._classify_with_rules(query)
    
    def _classify_with_rules(self, query: str) -> Intent:
        """
        使用规则分类（简单但快速）
        """
        query_lower = query.lower()
        
        # 按优先级匹配
        for intent, patterns in self._patterns.items():
            for pattern in patterns:
                if pattern in query_lower:
                    return intent
        
        # 默认为事实查询
        return Intent.FACTUAL
    
    def _classify_with_llm(self, query: str) -> Intent:
        """
        使用 LLM 分类（准确但较慢）
        """
        from config.settings import LLM_PROVIDER
        
        try:
            if LLM_PROVIDER == "dashscope":
                return self._classify_with_dashscope(query)
            else:
                return self._classify_with_openai(query)
        except Exception as e:
            print(f"LLM 分类失败，回退到规则: {e}")
            return self._classify_with_rules(query)
    
    def _classify_with_dashscope(self, query: str) -> Intent:
        """使用千问分类"""
        import dashscope
        from dashscope import Generation
        from config.settings import DASHSCOPE_API_KEY, DASHSCOPE_LLM_MODEL
        
        dashscope.api_key = DASHSCOPE_API_KEY
        
        prompt = self._build_classification_prompt(query)
        
        response = Generation.call(
            model=DASHSCOPE_LLM_MODEL,
            prompt=prompt,
            max_tokens=50,
        )
        
        if response.status_code == 200:
            result = response.output.text.strip().upper()
            return self._parse_intent(result)
        
        return Intent.FACTUAL
    
    def _classify_with_openai(self, query: str) -> Intent:
        """使用 OpenAI 分类"""
        from openai import OpenAI
        from config.settings import OPENAI_API_KEY, OPENAI_BASE_URL, OPENAI_MODEL
        
        client = OpenAI(api_key=OPENAI_API_KEY, base_url=OPENAI_BASE_URL)
        
        prompt = self._build_classification_prompt(query)
        
        response = client.chat.completions.create(
            model=OPENAI_MODEL,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=50,
        )
        
        result = response.choices[0].message.content.strip().upper()
        return self._parse_intent(result)
    
    def _build_classification_prompt(self, query: str) -> str:
        """构建分类 Prompt"""
        return f"""对以下查询进行意图分类，只返回类别名称。

类别：
- FACTUAL: 事实查询（"XX 是什么？"）
- COMPARISON: 比较查询（"A 和 B 有什么区别？"）
- HOW_TO: 操作指南（"如何做 XX？"）
- SUMMARY: 总结请求（"总结一下 XX"）
- CHITCHAT: 闲聊（"你好"、"谢谢"）

示例：
- "什么是机器学习？" -> FACTUAL
- "RAG 和 Fine-tuning 有什么区别？" -> COMPARISON
- "如何训练一个模型？" -> HOW_TO
- "总结一下这篇文章" -> SUMMARY
- "你好" -> CHITCHAT

查询："{query}"
类别："""
    
    def _parse_intent(self, result: str) -> Intent:
        """解析 LLM 返回的意图"""
        result = result.strip().upper()
        
        intent_map = {
            "FACTUAL": Intent.FACTUAL,
            "COMPARISON": Intent.COMPARISON,
            "HOW_TO": Intent.HOW_TO,
            "HOWTO": Intent.HOW_TO,
            "HOW-TO": Intent.HOW_TO,
            "SUMMARY": Intent.SUMMARY,
            "CHITCHAT": Intent.CHITCHAT,
            "CHAT": Intent.CHITCHAT,
        }
        
        for key, intent in intent_map.items():
            if key in result:
                return intent
        
        return Intent.FACTUAL


# 使用示例
if __name__ == "__main__":
    classifier = IntentClassifier(use_llm=False)
    
    test_queries = [
        "RAG是什么？",
        "向量数据库和关系数据库有什么区别？",
        "如何搭建一个RAG系统？",
        "总结一下这篇文档",
        "你好",
    ]
    
    for query in test_queries:
        intent = classifier.classify(query)
        print(f"{intent.value:12} | {query}")
