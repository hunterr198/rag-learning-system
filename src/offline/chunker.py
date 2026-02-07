"""
步骤 3：文档切片

目的：将长文档切分为适合检索的小块

教学重点：
- 为什么需要重叠？防止上下文断裂
- chunk_size 如何影响检索精度和召回
- 不同切片策略的适用场景
"""
import uuid
import re
from pathlib import Path
from typing import List, Literal

import sys
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from config.settings import CHUNK_SIZE, CHUNK_OVERLAP
from src.models import ParsedDocument, Chunk


class DocumentChunker:
    """
    文档切片器
    
    切片策略：
    - fixed: 固定大小切片
    - recursive: 递归字符切片（推荐）
    - semantic: 语义切片（基于句子边界）
    """
    
    def __init__(
        self, 
        chunk_size: int = CHUNK_SIZE, 
        chunk_overlap: int = CHUNK_OVERLAP
    ):
        """
        初始化切片器
        
        Args:
            chunk_size: 块大小（字符数）
            chunk_overlap: 重叠大小（字符数）
        """
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        
        # 递归切片使用的分隔符（按优先级）
        self.separators = [
            "\n\n",  # 段落
            "\n",    # 换行
            "。",    # 中文句号
            ".",     # 英文句号
            "！",    # 中文感叹号
            "!",     # 英文感叹号
            "？",    # 中文问号
            "?",     # 英文问号
            "；",    # 中文分号
            ";",     # 英文分号
            "，",    # 中文逗号
            ",",     # 英文逗号
            " ",     # 空格
        ]
    
    def chunk(
        self, 
        doc: ParsedDocument, 
        strategy: Literal["fixed", "recursive", "semantic"] = "recursive"
    ) -> List[Chunk]:
        """
        对文档进行切片
        
        Args:
            doc: 解析后的文档
            strategy: 切片策略
                - fixed: 固定大小切片
                - recursive: 递归字符切片
                - semantic: 语义切片
                
        Returns:
            List[Chunk]: 切片列表
        """
        text = doc.text
        
        if strategy == "fixed":
            text_chunks = self._fixed_chunk(text)
        elif strategy == "recursive":
            text_chunks = self._recursive_chunk(text)
        elif strategy == "semantic":
            text_chunks = self._semantic_chunk(text)
        else:
            raise ValueError(f"未知的切片策略: {strategy}")
        
        # 转换为 Chunk 对象
        chunks = []
        current_pos = 0
        
        for i, chunk_text in enumerate(text_chunks):
            # 查找 chunk 在原文中的位置
            start_pos = text.find(chunk_text, current_pos)
            if start_pos == -1:
                start_pos = current_pos
            end_pos = start_pos + len(chunk_text)
            
            chunk = Chunk(
                id=str(uuid.uuid4()),
                doc_id=doc.id,
                text=chunk_text,
                index=i,
                start_char=start_pos,
                end_char=end_pos,
                metadata={
                    "source_file": doc.file_name,
                    "strategy": strategy,
                    "chunk_size": self.chunk_size,
                    "chunk_overlap": self.chunk_overlap,
                },
            )
            chunks.append(chunk)
            
            # 更新搜索起始位置（考虑重叠）
            current_pos = max(start_pos + 1, end_pos - self.chunk_overlap)
        
        return chunks
    
    def _fixed_chunk(self, text: str) -> List[str]:
        """
        固定大小切片
        
        最简单的切片方法，直接按字符数切分
        优点：实现简单
        缺点：可能在词语/句子中间切断
        """
        chunks = []
        start = 0
        
        while start < len(text):
            end = start + self.chunk_size
            chunk = text[start:end]
            
            if chunk.strip():  # 跳过空白块
                chunks.append(chunk)
            
            start = end - self.chunk_overlap
        
        return chunks
    
    def _recursive_chunk(self, text: str) -> List[str]:
        """
        递归字符切片（推荐）
        
        按分隔符层级递归切分，尽量在自然边界切分
        优点：保持语义完整性
        缺点：实现较复杂
        """
        return self._split_text(text, self.separators)
    
    def _split_text(self, text: str, separators: List[str]) -> List[str]:
        """递归切分文本"""
        if not text:
            return []
        
        # 如果文本已经足够小
        if len(text) <= self.chunk_size:
            return [text] if text.strip() else []
        
        # 尝试使用当前分隔符切分
        chunks = []
        
        for sep in separators:
            if sep in text:
                splits = text.split(sep)
                
                # 合并小块
                current_chunk = ""
                for split in splits:
                    # 加上分隔符（除了最后一个）
                    split_with_sep = split + sep if split != splits[-1] else split
                    
                    if len(current_chunk) + len(split_with_sep) <= self.chunk_size:
                        current_chunk += split_with_sep
                    else:
                        if current_chunk.strip():
                            chunks.append(current_chunk.strip())
                        
                        # 如果单个分片仍然太大，递归处理
                        if len(split_with_sep) > self.chunk_size:
                            remaining_seps = separators[separators.index(sep) + 1:]
                            if remaining_seps:
                                chunks.extend(self._split_text(split_with_sep, remaining_seps))
                            else:
                                # 最后回退到固定切片
                                chunks.extend(self._fixed_chunk(split_with_sep))
                        else:
                            current_chunk = split_with_sep
                
                # 添加最后一个块
                if current_chunk.strip():
                    chunks.append(current_chunk.strip())
                
                return chunks
        
        # 没有找到任何分隔符，使用固定切片
        return self._fixed_chunk(text)
    
    def _semantic_chunk(self, text: str) -> List[str]:
        """
        语义切片
        
        基于句子边界切分，尽量保持句子完整
        优点：语义完整
        缺点：块大小不均匀
        """
        # 使用正则分割句子
        # 匹配中英文句子结束符
        sentence_pattern = r'(?<=[。！？.!?])\s*'
        sentences = re.split(sentence_pattern, text)
        
        chunks = []
        current_chunk = ""
        
        for sentence in sentences:
            if not sentence.strip():
                continue
            
            # 如果单句太长，需要进一步切分
            if len(sentence) > self.chunk_size:
                if current_chunk:
                    chunks.append(current_chunk.strip())
                    current_chunk = ""
                # 对长句使用递归切片
                chunks.extend(self._recursive_chunk(sentence))
                continue
            
            # 尝试添加到当前块
            if len(current_chunk) + len(sentence) <= self.chunk_size:
                current_chunk += sentence
            else:
                if current_chunk.strip():
                    chunks.append(current_chunk.strip())
                current_chunk = sentence
        
        # 添加最后一个块
        if current_chunk.strip():
            chunks.append(current_chunk.strip())
        
        # 处理重叠
        if self.chunk_overlap > 0:
            chunks = self._add_overlap(chunks)
        
        return chunks
    
    def _add_overlap(self, chunks: List[str]) -> List[str]:
        """为切片添加重叠"""
        if len(chunks) <= 1:
            return chunks
        
        overlapped_chunks = [chunks[0]]
        
        for i in range(1, len(chunks)):
            # 从前一个块末尾取一部分作为重叠
            prev_chunk = chunks[i - 1]
            overlap_text = prev_chunk[-self.chunk_overlap:] if len(prev_chunk) > self.chunk_overlap else prev_chunk
            
            # 尝试在词边界切分重叠
            if " " in overlap_text:
                overlap_text = overlap_text[overlap_text.find(" ") + 1:]
            
            overlapped_chunks.append(overlap_text + chunks[i])
        
        return overlapped_chunks


# 使用示例
if __name__ == "__main__":
    from src.models import ParsedDocument
    
    # 测试文本
    test_text = """
    人工智能（AI）是计算机科学的一个分支，旨在创建能够执行通常需要人类智能的任务的系统。
    这些任务包括学习、推理、问题解决、感知和语言理解。
    
    机器学习是AI的一个子领域，它使计算机能够从数据中学习，而无需显式编程。
    深度学习是机器学习的一个分支，使用神经网络来模拟人脑的工作方式。
    
    自然语言处理（NLP）是AI的另一个重要分支，专注于使计算机能够理解、解释和生成人类语言。
    """
    
    # 创建测试文档
    doc = ParsedDocument(
        id="test-doc",
        source_doc_id="test",
        text=test_text,
        file_name="test.txt",
        file_type=".txt",
    )
    
    # 测试不同策略
    chunker = DocumentChunker(chunk_size=200, chunk_overlap=50)
    
    for strategy in ["fixed", "recursive", "semantic"]:
        print(f"\n=== {strategy.upper()} 策略 ===")
        chunks = chunker.chunk(doc, strategy=strategy)
        for i, chunk in enumerate(chunks):
            print(f"\n[Chunk {i}] ({len(chunk.text)} chars)")
            print(chunk.text[:100] + "..." if len(chunk.text) > 100 else chunk.text)
