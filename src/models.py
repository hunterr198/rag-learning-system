"""
RAG 系统数据模型定义
"""
from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional
from datetime import datetime
from enum import Enum


@dataclass
class Document:
    """原始文档"""
    id: str
    file_path: str
    file_name: str
    file_type: str
    file_size: int
    upload_time: datetime
    content: bytes = field(default=b"", repr=False)
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class ParsedDocument:
    """解析后的文档"""
    id: str
    source_doc_id: str
    text: str
    file_name: str
    file_type: str
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class Chunk:
    """文档切片"""
    id: str
    doc_id: str
    text: str
    index: int  # 在文档中的位置索引
    start_char: int  # 起始字符位置
    end_char: int  # 结束字符位置
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class EnhancedChunk:
    """增强后的切片"""
    id: str
    doc_id: str
    original_text: str
    enhanced_text: str  # 用于 embedding 的增强文本
    index: int
    keywords: List[str] = field(default_factory=list)
    hypothetical_questions: List[str] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class RetrievedChunk:
    """检索结果"""
    chunk_id: str
    text: str
    score: float
    source: str  # 来源（vector/bm25/hybrid）
    metadata: Dict[str, Any] = field(default_factory=dict)


class Intent(Enum):
    """查询意图类型"""
    FACTUAL = "factual"  # 事实查询
    COMPARISON = "comparison"  # 比较查询
    HOW_TO = "how_to"  # 操作指南
    SUMMARY = "summary"  # 总结请求
    CHITCHAT = "chitchat"  # 闲聊


@dataclass
class ProcessedQuery:
    """处理后的查询"""
    original_query: str
    intent: Intent
    rewritten_query: Optional[str] = None
    expanded_queries: List[str] = field(default_factory=list)
    keywords: List[str] = field(default_factory=list)


@dataclass
class Answer:
    """生成的答案"""
    query: str
    answer: str
    sources: List[RetrievedChunk] = field(default_factory=list)
    confidence: float = 0.0
    metadata: Dict[str, Any] = field(default_factory=dict)
