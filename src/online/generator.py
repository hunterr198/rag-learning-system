"""
步骤 5：生成阶段

目的：基于检索结果生成最终答案

教学重点：
- Prompt 工程对生成质量的影响
- 如何减少幻觉
- 引用标注的实现
"""
from pathlib import Path
from typing import List, Optional, Generator
import re

import sys
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from config.settings import (
    LLM_PROVIDER,
    DASHSCOPE_API_KEY,
    DASHSCOPE_LLM_MODEL,
    OPENAI_API_KEY,
    OPENAI_BASE_URL,
    OPENAI_MODEL,
)
from src.models import RetrievedChunk, Answer


class AnswerGenerator:
    """
    答案生成器
    
    使用 LLM 基于检索结果生成答案
    
    功能：
    1. Prompt 构建：组织检索结果为上下文
    2. 引用标注：答案中标注信息来源
    3. 流式输出：支持 streaming
    4. 拒答处理：上下文不足时诚实说明
    """
    
    def __init__(
        self,
        provider: str = LLM_PROVIDER,
        model: Optional[str] = None,
    ):
        """
        初始化生成器
        
        Args:
            provider: LLM 提供者 ("dashscope" 或 "openai")
            model: 模型名称（可选，默认使用配置）
        """
        self.provider = provider
        
        if provider == "dashscope":
            self.model = model or DASHSCOPE_LLM_MODEL
        else:
            self.model = model or OPENAI_MODEL
        
        # 初始化客户端
        self._init_client()
    
    def _init_client(self):
        """初始化 LLM 客户端"""
        if self.provider == "dashscope":
            import dashscope
            dashscope.api_key = DASHSCOPE_API_KEY
        else:
            from openai import OpenAI
            self._client = OpenAI(
                api_key=OPENAI_API_KEY,
                base_url=OPENAI_BASE_URL,
            )
    
    def generate(
        self, 
        query: str, 
        chunks: List[RetrievedChunk],
        system_prompt: Optional[str] = None,
    ) -> Answer:
        """
        生成答案
        
        Args:
            query: 用户查询
            chunks: 检索到的文档块
            system_prompt: 系统提示（可选）
            
        Returns:
            Answer: 生成的答案
        """
        # 构建 Prompt
        prompt = self._build_prompt(query, chunks, system_prompt)
        
        # 调用 LLM
        if self.provider == "dashscope":
            answer_text = self._generate_dashscope(prompt)
        else:
            answer_text = self._generate_openai(prompt)
        
        # 提取引用
        answer_text, sources_used = self._extract_citations(answer_text, chunks)
        
        return Answer(
            query=query,
            answer=answer_text,
            sources=sources_used if sources_used else chunks,
            metadata={
                "provider": self.provider,
                "model": self.model,
                "num_chunks": len(chunks),
            },
        )
    
    def generate_stream(
        self, 
        query: str, 
        chunks: List[RetrievedChunk],
        system_prompt: Optional[str] = None,
    ) -> Generator[str, None, None]:
        """
        流式生成答案
        
        Args:
            query: 用户查询
            chunks: 检索到的文档块
            system_prompt: 系统提示
            
        Yields:
            str: 答案片段
        """
        prompt = self._build_prompt(query, chunks, system_prompt)
        
        if self.provider == "dashscope":
            yield from self._generate_dashscope_stream(prompt)
        else:
            yield from self._generate_openai_stream(prompt)
    
    def _build_prompt(
        self, 
        query: str, 
        chunks: List[RetrievedChunk],
        system_prompt: Optional[str] = None,
    ) -> str:
        """
        构建生成 Prompt
        
        Prompt 设计原则：
        1. 明确角色和任务
        2. 提供上下文格式
        3. 指导引用来源
        4. 处理无法回答的情况
        """
        # 默认系统提示
        if system_prompt is None:
            system_prompt = """你是一个专业的问答助手。请基于提供的参考资料回答用户问题。

回答要求：
1. 只使用参考资料中的信息回答，不要编造内容
2. 如果参考资料中没有相关信息，请诚实地说"根据提供的资料，我无法回答这个问题"
3. 回答要简洁准确，重点突出
4. 如果引用了特定资料，请在回答中标注来源编号，如 [1]、[2]"""
        
        # 构建上下文
        context_parts = []
        for i, chunk in enumerate(chunks, 1):
            source_info = chunk.metadata.get("source_file", "未知来源")
            context_parts.append(f"[{i}] 来源: {source_info}\n{chunk.text}")
        
        context = "\n\n".join(context_parts)
        
        # 组装完整 Prompt
        prompt = f"""{system_prompt}

参考资料：
{context}

用户问题：{query}

请回答："""
        
        return prompt
    
    def _generate_dashscope(self, prompt: str) -> str:
        """使用千问生成"""
        from dashscope import Generation
        
        response = Generation.call(
            model=self.model,
            prompt=prompt,
            result_format='message',
        )
        
        if response.status_code == 200:
            return response.output.choices[0].message.content
        else:
            raise RuntimeError(f"千问 API 错误: {response.code} - {response.message}")
    
    def _generate_dashscope_stream(self, prompt: str) -> Generator[str, None, None]:
        """使用千问流式生成"""
        from dashscope import Generation
        
        responses = Generation.call(
            model=self.model,
            prompt=prompt,
            result_format='message',
            stream=True,
            incremental_output=True,
        )
        
        for response in responses:
            if response.status_code == 200:
                content = response.output.choices[0].message.content
                if content:
                    yield content
    
    def _generate_openai(self, prompt: str) -> str:
        """使用 OpenAI 生成"""
        response = self._client.chat.completions.create(
            model=self.model,
            messages=[{"role": "user", "content": prompt}],
        )
        
        return response.choices[0].message.content
    
    def _generate_openai_stream(self, prompt: str) -> Generator[str, None, None]:
        """使用 OpenAI 流式生成"""
        stream = self._client.chat.completions.create(
            model=self.model,
            messages=[{"role": "user", "content": prompt}],
            stream=True,
        )
        
        for chunk in stream:
            if chunk.choices[0].delta.content:
                yield chunk.choices[0].delta.content
    
    def _extract_citations(
        self, 
        answer: str, 
        chunks: List[RetrievedChunk]
    ) -> tuple:
        """
        提取答案中的引用
        
        返回清理后的答案和实际引用的 chunks
        """
        # 查找引用标记 [1], [2] 等
        citation_pattern = r'\[(\d+)\]'
        citations = re.findall(citation_pattern, answer)
        
        # 获取引用的 chunks
        sources_used = []
        cited_indices = set()
        
        for citation in citations:
            idx = int(citation) - 1
            if 0 <= idx < len(chunks) and idx not in cited_indices:
                sources_used.append(chunks[idx])
                cited_indices.add(idx)
        
        return answer, sources_used


# 使用示例
if __name__ == "__main__":
    from src.models import RetrievedChunk
    
    # 测试数据
    chunks = [
        RetrievedChunk(
            chunk_id="1",
            text="RAG（Retrieval-Augmented Generation，检索增强生成）是一种结合检索和生成的AI技术。它通过先检索相关文档，再基于检索结果生成答案，从而提高回答的准确性。",
            score=0.9,
            source="vector",
            metadata={"source_file": "rag_intro.md"},
        ),
        RetrievedChunk(
            chunk_id="2",
            text="RAG的主要优势包括：1) 减少幻觉，答案有据可依；2) 可以访问最新信息；3) 可解释性强，可以追溯信息来源。",
            score=0.8,
            source="vector",
            metadata={"source_file": "rag_benefits.md"},
        ),
    ]
    
    generator = AnswerGenerator()
    
    query = "什么是RAG？它有什么优势？"
    answer = generator.generate(query, chunks)
    
    print(f"问题: {answer.query}")
    print(f"\n回答: {answer.answer}")
    print(f"\n引用来源: {len(answer.sources)} 个")
