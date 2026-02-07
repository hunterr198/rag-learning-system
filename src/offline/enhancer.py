"""
步骤 4：增强处理

目的：提升检索效果的预处理

教学重点：
- 增强如何提升语义匹配
- 多种增强方法对比
- HyDE (Hypothetical Document Embeddings) 原理
- 关键词提取增强检索
"""
import uuid
import json
from pathlib import Path
from typing import List, Optional, Dict, Any, Tuple
from collections import Counter
import re
import math

import sys
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from src.models import Chunk, EnhancedChunk


class ChunkEnhancer:
    """
    切片增强器

    增强方法：
    1. 标题添加：为每个 chunk 添加文档标题作为上下文
    2. 关键词提取：使用 TF-IDF 或 TextRank 提取关键词
    3. 问题生成：为 chunk 生成可能的问题（HyDE 思想）
    4. 摘要生成：用 LLM 生成简短摘要
    5. 实体提取：提取人名、地名、专业术语
    6. 上下文窗口：添加前后切片的上下文
    7. 同义词扩展：为关键词添加同义词
    8. 分层标签：添加主题分类标签
    """

    def __init__(self, use_llm: bool = False):
        """
        初始化增强器

        Args:
            use_llm: 是否使用 LLM 进行增强（问题生成等）
        """
        self.use_llm = use_llm
        self._stop_words = self._load_stop_words()
        self._synonym_dict = self._load_synonyms()

    def _load_stop_words(self) -> set:
        """加载停用词"""
        # 基本中英文停用词
        return {
            # 中文
            "的", "了", "是", "在", "我", "有", "和", "就", "不", "人", "都", "一",
            "一个", "上", "也", "很", "到", "说", "要", "去", "你", "会", "着", "没有",
            "看", "好", "自己", "这", "那", "他", "她", "它", "这个", "那个", "什么",
            "为", "以", "及", "等", "与", "或", "而", "但", "如", "因", "从", "被",
            "可以", "可能", "应该", "需要", "使用", "通过", "进行", "其", "用于",
            # 英文
            "the", "a", "an", "is", "are", "was", "were", "be", "been", "being",
            "have", "has", "had", "do", "does", "did", "will", "would", "could",
            "should", "may", "might", "must", "shall", "can", "need", "dare",
            "to", "of", "in", "for", "on", "with", "at", "by", "from", "as",
            "into", "through", "during", "before", "after", "above", "below",
            "and", "but", "if", "or", "because", "until", "while", "although",
            "this", "that", "these", "those", "it", "its",
        }

    def _load_synonyms(self) -> Dict[str, List[str]]:
        """加载同义词词典"""
        # 基础同义词词典（可以扩展为文件加载）
        return {
            # 技术术语
            "rag": ["检索增强生成", "retrieval augmented generation"],
            "llm": ["大语言模型", "large language model", "大模型"],
            "embedding": ["向量化", "嵌入", "向量嵌入"],
            "ai": ["人工智能", "artificial intelligence"],
            "ml": ["机器学习", "machine learning"],
            "向量": ["vector", "embedding"],
            "检索": ["retrieval", "搜索", "查询"],
            "生成": ["generation", "产生", "创建"],
            "模型": ["model", "算法"],
            "数据库": ["database", "存储"],
            "索引": ["index", "索引结构"],
            # 可以继续扩展
        }

    # ==================== 核心增强方法 ====================

    def enhance(
        self,
        chunks: List[Chunk],
        doc_title: Optional[str] = None,
        add_keywords: bool = True,
        generate_questions: bool = False,
        add_context_window: bool = False,
        add_synonyms: bool = False,
        extract_entities: bool = False,
        generate_summary: bool = False,
    ) -> List[EnhancedChunk]:
        """
        增强切片（主入口）

        Args:
            chunks: 原始切片列表
            doc_title: 文档标题（用于上下文增强）
            add_keywords: 是否提取关键词（TF-IDF）
            generate_questions: 是否生成假设问题（HyDE）
            add_context_window: 是否添加上下文窗口
            add_synonyms: 是否添加同义词扩展
            extract_entities: 是否提取实体
            generate_summary: 是否生成摘要

        Returns:
            List[EnhancedChunk]: 增强后的切片列表
        """
        # 如果需要 TF-IDF，先计算文档频率
        if add_keywords:
            self._compute_document_frequencies(chunks)

        enhanced_chunks = []

        for i, chunk in enumerate(chunks):
            # 1. 构建增强文本
            enhanced_text = self._build_enhanced_text(chunk, doc_title)

            # 2. 提取关键词
            keywords = []
            if add_keywords:
                keywords = self._extract_keywords_tfidf(chunk.text)

            # 3. 生成假设问题（HyDE）
            questions = []
            if generate_questions and self.use_llm:
                questions = self._generate_questions(chunk.text)

            # 4. 添加上下文窗口
            context_before = ""
            context_after = ""
            if add_context_window:
                if i > 0:
                    context_before = chunks[i-1].text[-100:]  # 前一个切片最后100字
                if i < len(chunks) - 1:
                    context_after = chunks[i+1].text[:100]    # 后一个切片前100字

            # 5. 同义词扩展
            synonyms = []
            if add_synonyms:
                synonyms = self._expand_synonyms(keywords)

            # 6. 实体提取
            entities = []
            if extract_entities:
                entities = self._extract_entities(chunk.text)

            # 7. 生成摘要
            summary = ""
            if generate_summary and self.use_llm:
                summary = self._generate_summary(chunk.text)

            # 构建最终的增强文本（可选择不同策略）
            final_enhanced_text = self._build_final_enhanced_text(
                base_text=enhanced_text,
                keywords=keywords,
                synonyms=synonyms,
                entities=entities,
                summary=summary,
                context_before=context_before,
                context_after=context_after,
                questions=questions,
            )

            # 创建增强切片
            enhanced = EnhancedChunk(
                id=str(uuid.uuid4()),
                doc_id=chunk.doc_id,
                original_text=chunk.text,
                enhanced_text=final_enhanced_text,
                index=chunk.index,
                keywords=keywords,
                hypothetical_questions=questions,
                metadata={
                    **chunk.metadata,
                    "original_chunk_id": chunk.id,
                    "enhancement_methods": {
                        "title_added": doc_title is not None,
                        "keywords_extracted": add_keywords,
                        "questions_generated": generate_questions,
                        "context_window_added": add_context_window,
                        "synonyms_expanded": add_synonyms,
                        "entities_extracted": extract_entities,
                        "summary_generated": generate_summary,
                    },
                    "synonyms": synonyms,
                    "entities": entities,
                    "summary": summary,
                    "context_before": context_before,
                    "context_after": context_after,
                },
            )
            enhanced_chunks.append(enhanced)

        return enhanced_chunks

    def _build_enhanced_text(
        self,
        chunk: Chunk,
        doc_title: Optional[str]
    ) -> str:
        """
        构建基础增强文本
        """
        parts = []

        # 添加文档标题
        if doc_title:
            parts.append(f"标题：{doc_title}")

        # 添加来源文件
        source_file = chunk.metadata.get("source_file", "")
        if source_file:
            parts.append(f"来源：{source_file}")

        # 添加原始内容
        parts.append(chunk.text)

        return "\n".join(parts)

    def _build_final_enhanced_text(
        self,
        base_text: str,
        keywords: List[str],
        synonyms: List[str],
        entities: List[Dict],
        summary: str,
        context_before: str,
        context_after: str,
        questions: List[str],
    ) -> str:
        """
        构建最终的增强文本（用于向量化）

        可以根据需要调整组合策略
        """
        parts = [base_text]

        # 添加关键词（提升关键词匹配）
        if keywords:
            parts.append(f"关键词：{' '.join(keywords)}")

        # 添加同义词
        if synonyms:
            parts.append(f"相关词：{' '.join(synonyms)}")

        # 添加实体
        if entities:
            entity_strs = [f"{e['text']}({e['type']})" for e in entities]
            parts.append(f"实体：{' '.join(entity_strs)}")

        # 添加上下文
        if context_before:
            parts.insert(0, f"[前文] {context_before}")
        if context_after:
            parts.append(f"[后文] {context_after}")

        # 添加假设问题（HyDE）
        if questions:
            parts.append(f"可能被问到：{' | '.join(questions)}")

        # 添加摘要
        if summary:
            parts.append(f"摘要：{summary}")

        return "\n".join(parts)

    # ==================== 方法1：TF-IDF 关键词提取 ====================

    def _compute_document_frequencies(self, chunks: List[Chunk]):
        """计算文档频率（用于 TF-IDF）"""
        self._doc_freq = Counter()
        self._total_docs = len(chunks)

        for chunk in chunks:
            words = set(self._tokenize(chunk.text))
            for word in words:
                self._doc_freq[word] += 1

    def _tokenize(self, text: str) -> List[str]:
        """简单分词"""
        text = re.sub(r'[^\w\s\u4e00-\u9fff]', ' ', text)

        tokens = []
        # 英文词
        english_words = re.findall(r'[a-zA-Z]+', text)
        tokens.extend([w.lower() for w in english_words if len(w) > 1])

        # 中文词（简单按2-4字切分）
        chinese_text = re.sub(r'[a-zA-Z0-9\s]', '', text)
        for i in range(len(chinese_text)):
            for n in [2, 3, 4]:
                if i + n <= len(chinese_text):
                    tokens.append(chinese_text[i:i+n])

        # 过滤停用词
        tokens = [t for t in tokens if t not in self._stop_words]

        return tokens

    def _extract_keywords_tfidf(self, text: str, top_k: int = 5) -> List[str]:
        """
        使用 TF-IDF 提取关键词

        TF-IDF = TF * IDF
        - TF (词频): 词在文档中出现的次数
        - IDF (逆文档频率): log(总文档数 / 包含该词的文档数)
        """
        tokens = self._tokenize(text)

        if not tokens:
            return []

        tf = Counter(tokens)
        max_tf = max(tf.values()) if tf else 1

        scores = {}
        for word, count in tf.items():
            normalized_tf = count / max_tf
            doc_freq = self._doc_freq.get(word, 1)
            idf = math.log(self._total_docs / doc_freq) + 1
            scores[word] = normalized_tf * idf

        sorted_words = sorted(scores.items(), key=lambda x: x[1], reverse=True)
        return [word for word, score in sorted_words[:top_k]]

    # ==================== 方法2：TextRank 关键词提取 ====================

    def extract_keywords_textrank(self, text: str, top_k: int = 5, window_size: int = 3) -> List[str]:
        """
        使用 TextRank 算法提取关键词

        TextRank 原理：
        1. 构建词共现图（在滑动窗口内共现的词相连）
        2. 运行 PageRank 算法计算词的重要性
        3. 选取得分最高的词作为关键词

        与 TF-IDF 的区别：
        - TF-IDF 基于统计，考虑词频和文档频率
        - TextRank 基于图算法，考虑词与词的关系
        """
        tokens = self._tokenize(text)

        if len(tokens) < 2:
            return tokens

        # 构建共现图
        cooccurrence = {}
        for i in range(len(tokens)):
            for j in range(i + 1, min(i + window_size, len(tokens))):
                word1, word2 = tokens[i], tokens[j]
                if word1 != word2:
                    key = tuple(sorted([word1, word2]))
                    cooccurrence[key] = cooccurrence.get(key, 0) + 1

        # 构建邻接表
        graph = {}
        for (w1, w2), weight in cooccurrence.items():
            if w1 not in graph:
                graph[w1] = {}
            if w2 not in graph:
                graph[w2] = {}
            graph[w1][w2] = weight
            graph[w2][w1] = weight

        # PageRank 迭代
        damping = 0.85
        max_iter = 100
        min_diff = 1e-5

        scores = {word: 1.0 for word in graph}

        for _ in range(max_iter):
            new_scores = {}
            max_diff = 0

            for word in graph:
                # 计算入链贡献
                rank = 1 - damping
                for neighbor, weight in graph[word].items():
                    neighbor_out_sum = sum(graph[neighbor].values())
                    if neighbor_out_sum > 0:
                        rank += damping * scores[neighbor] * weight / neighbor_out_sum

                new_scores[word] = rank
                max_diff = max(max_diff, abs(rank - scores[word]))

            scores = new_scores
            if max_diff < min_diff:
                break

        # 排序返回
        sorted_words = sorted(scores.items(), key=lambda x: x[1], reverse=True)
        return [word for word, score in sorted_words[:top_k]]

    # ==================== 方法3：同义词扩展 ====================

    def _expand_synonyms(self, keywords: List[str]) -> List[str]:
        """
        为关键词添加同义词

        扩展检索覆盖面：
        - 用户搜索 "AI" 能匹配到 "人工智能"
        - 用户搜索 "向量" 能匹配到 "embedding"
        """
        synonyms = []
        for keyword in keywords:
            keyword_lower = keyword.lower()
            if keyword_lower in self._synonym_dict:
                synonyms.extend(self._synonym_dict[keyword_lower])

        # 去重
        return list(set(synonyms))

    def add_custom_synonym(self, word: str, synonyms: List[str]):
        """添加自定义同义词"""
        word_lower = word.lower()
        if word_lower in self._synonym_dict:
            self._synonym_dict[word_lower].extend(synonyms)
        else:
            self._synonym_dict[word_lower] = synonyms

    # ==================== 方法4：实体提取 ====================

    def _extract_entities(self, text: str) -> List[Dict[str, str]]:
        """
        提取命名实体

        实体类型：
        - TECH: 技术术语
        - PRODUCT: 产品名称
        - ORG: 组织机构
        - CONCEPT: 概念术语

        注：这是基于规则的简化版本，生产环境建议用 NER 模型
        """
        entities = []

        # 技术术语模式
        tech_patterns = [
            (r'\b(RAG|LLM|GPT|BERT|Transformer|FAISS|Embedding|BM25|TF-IDF|HNSW|IVF)\b', 'TECH'),
            (r'\b(Python|Java|JavaScript|API|SDK|HTTP|JSON|SQL|NoSQL)\b', 'TECH'),
            (r'(向量数据库|大语言模型|检索增强生成|知识图谱|自然语言处理|机器学习|深度学习)', 'TECH'),
        ]

        # 产品名称模式
        product_patterns = [
            (r'\b(OpenAI|Claude|Anthropic|ChatGPT|Qwen|千问|Llama|Mistral)\b', 'PRODUCT'),
            (r'\b(Milvus|Pinecone|Chroma|Weaviate|Qdrant)\b', 'PRODUCT'),
        ]

        # 组织机构模式
        org_patterns = [
            (r'\b(Google|Microsoft|Meta|Facebook|阿里|腾讯|百度|字节)\b', 'ORG'),
        ]

        all_patterns = tech_patterns + product_patterns + org_patterns

        for pattern, entity_type in all_patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                entities.append({
                    "text": match.group(),
                    "type": entity_type,
                    "start": match.start(),
                    "end": match.end(),
                })

        # 去重
        seen = set()
        unique_entities = []
        for e in entities:
            key = (e["text"].lower(), e["type"])
            if key not in seen:
                seen.add(key)
                unique_entities.append(e)

        return unique_entities

    def extract_entities_with_llm(self, text: str) -> List[Dict[str, str]]:
        """
        使用 LLM 提取实体（更准确但更慢）
        """
        if not self.use_llm:
            return []

        try:
            from config.settings import LLM_PROVIDER

            prompt = f"""从以下文本中提取命名实体，包括：
- 技术术语 (TECH)
- 产品名称 (PRODUCT)
- 组织机构 (ORG)
- 概念术语 (CONCEPT)

只输出 JSON 格式的列表，每个实体包含 text 和 type。

文本：
{text[:500]}

输出格式：
[{{"text": "RAG", "type": "TECH"}}, ...]"""

            if LLM_PROVIDER == "dashscope":
                return self._extract_entities_dashscope(prompt)
            else:
                return self._extract_entities_openai(prompt)

        except Exception as e:
            print(f"LLM 实体提取失败: {e}")
            return []

    def _extract_entities_dashscope(self, prompt: str) -> List[Dict]:
        import dashscope
        from dashscope import Generation
        from config.settings import DASHSCOPE_API_KEY, DASHSCOPE_LLM_MODEL

        dashscope.api_key = DASHSCOPE_API_KEY

        response = Generation.call(
            model=DASHSCOPE_LLM_MODEL,
            prompt=prompt,
            max_tokens=300,
        )

        if response.status_code == 200:
            try:
                # 提取 JSON 部分
                text = response.output.text
                json_match = re.search(r'\[.*\]', text, re.DOTALL)
                if json_match:
                    return json.loads(json_match.group())
            except:
                pass
        return []

    def _extract_entities_openai(self, prompt: str) -> List[Dict]:
        from openai import OpenAI
        from config.settings import OPENAI_API_KEY, OPENAI_BASE_URL, OPENAI_MODEL

        client = OpenAI(api_key=OPENAI_API_KEY, base_url=OPENAI_BASE_URL)

        response = client.chat.completions.create(
            model=OPENAI_MODEL,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=300,
        )

        try:
            text = response.choices[0].message.content
            json_match = re.search(r'\[.*\]', text, re.DOTALL)
            if json_match:
                return json.loads(json_match.group())
        except:
            pass
        return []

    # ==================== 方法5：HyDE 问题生成 ====================

    def _generate_questions(self, text: str) -> List[str]:
        """
        使用 LLM 生成假设问题（HyDE）

        HyDE 原理：
        - 为每个文档块生成可能被问到的问题
        - 查询时用问题向量匹配，提升召回率
        """
        if not self.use_llm:
            return []

        try:
            from config.settings import LLM_PROVIDER

            if LLM_PROVIDER == "dashscope":
                return self._generate_questions_dashscope(text)
            else:
                return self._generate_questions_openai(text)

        except Exception as e:
            print(f"问题生成失败: {e}")
            return []

    def _generate_questions_dashscope(self, text: str) -> List[str]:
        """使用千问生成问题"""
        import dashscope
        from dashscope import Generation
        from config.settings import DASHSCOPE_API_KEY, DASHSCOPE_LLM_MODEL

        dashscope.api_key = DASHSCOPE_API_KEY

        prompt = f"""基于以下文本，生成3个可能被问到的问题。只输出问题，每行一个。

文本：
{text[:500]}

问题："""

        response = Generation.call(
            model=DASHSCOPE_LLM_MODEL,
            prompt=prompt,
            max_tokens=200,
        )

        if response.status_code == 200:
            questions = response.output.text.strip().split("\n")
            return [q.strip().lstrip("0123456789.、").strip() for q in questions if q.strip()]

        return []

    def _generate_questions_openai(self, text: str) -> List[str]:
        """使用 OpenAI 生成问题"""
        from openai import OpenAI
        from config.settings import OPENAI_API_KEY, OPENAI_BASE_URL, OPENAI_MODEL

        client = OpenAI(api_key=OPENAI_API_KEY, base_url=OPENAI_BASE_URL)

        prompt = f"""基于以下文本，生成3个可能被问到的问题。只输出问题，每行一个。

文本：
{text[:500]}

问题："""

        response = client.chat.completions.create(
            model=OPENAI_MODEL,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=200,
        )

        questions = response.choices[0].message.content.strip().split("\n")
        return [q.strip().lstrip("0123456789.、").strip() for q in questions if q.strip()]

    # ==================== 方法6：摘要生成 ====================

    def _generate_summary(self, text: str, max_length: int = 50) -> str:
        """
        使用 LLM 生成摘要

        摘要可以：
        - 提供切片的核心信息
        - 帮助用户快速了解内容
        - 作为额外的检索信号
        """
        if not self.use_llm:
            return ""

        try:
            from config.settings import LLM_PROVIDER

            prompt = f"""用一句话（不超过{max_length}字）总结以下文本的核心内容：

{text[:500]}

摘要："""

            if LLM_PROVIDER == "dashscope":
                return self._call_llm_dashscope(prompt)
            else:
                return self._call_llm_openai(prompt)

        except Exception as e:
            print(f"摘要生成失败: {e}")
            return ""

    def _call_llm_dashscope(self, prompt: str) -> str:
        import dashscope
        from dashscope import Generation
        from config.settings import DASHSCOPE_API_KEY, DASHSCOPE_LLM_MODEL

        dashscope.api_key = DASHSCOPE_API_KEY

        response = Generation.call(
            model=DASHSCOPE_LLM_MODEL,
            prompt=prompt,
            max_tokens=100,
        )

        if response.status_code == 200:
            return response.output.text.strip()
        return ""

    def _call_llm_openai(self, prompt: str) -> str:
        from openai import OpenAI
        from config.settings import OPENAI_API_KEY, OPENAI_BASE_URL, OPENAI_MODEL

        client = OpenAI(api_key=OPENAI_API_KEY, base_url=OPENAI_BASE_URL)

        response = client.chat.completions.create(
            model=OPENAI_MODEL,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=100,
        )

        return response.choices[0].message.content.strip()

    # ==================== 方法7：分层标签 ====================

    def classify_topic(self, text: str) -> Tuple[str, float]:
        """
        对切片进行主题分类

        通过关键词匹配判断切片属于哪个主题类别
        可用于：
        - 分面检索（只搜索某个类别）
        - 提升相关性（同类别优先）
        """
        # 主题关键词定义
        topic_keywords = {
            "RAG概述": ["rag", "检索增强", "retrieval", "augmented", "generation"],
            "向量数据库": ["向量", "faiss", "milvus", "pinecone", "chroma", "vector", "embedding"],
            "大语言模型": ["llm", "gpt", "大模型", "语言模型", "claude", "qwen", "千问"],
            "检索技术": ["检索", "召回", "retrieval", "bm25", "相似度", "rerank"],
            "文档处理": ["解析", "切片", "chunk", "分块", "文档"],
            "实践应用": ["应用", "案例", "实践", "部署", "优化"],
        }

        text_lower = text.lower()
        scores = {}

        for topic, keywords in topic_keywords.items():
            score = sum(1 for kw in keywords if kw in text_lower)
            scores[topic] = score

        if not scores or max(scores.values()) == 0:
            return ("其他", 0.0)

        best_topic = max(scores, key=scores.get)
        confidence = scores[best_topic] / len(topic_keywords[best_topic])

        return (best_topic, min(confidence, 1.0))

    # ==================== 方法8：段落分割 ====================

    def split_into_paragraphs(self, text: str) -> List[Dict[str, Any]]:
        """
        将文本分割成语义段落

        识别文本中的不同段落，每段可能讨论不同的子主题
        """
        # 按换行符和段落标记分割
        paragraphs = re.split(r'\n\s*\n|\n(?=[#\-\*\d])', text)

        result = []
        for i, para in enumerate(paragraphs):
            para = para.strip()
            if len(para) < 10:  # 跳过太短的段落
                continue

            # 检测段落类型
            para_type = "text"
            if para.startswith('#'):
                para_type = "heading"
            elif re.match(r'^[\d\-\*]', para):
                para_type = "list"
            elif '|' in para and para.count('|') > 2:
                para_type = "table"
            elif '```' in para:
                para_type = "code"

            result.append({
                "index": i,
                "type": para_type,
                "text": para,
                "length": len(para),
            })

        return result


# ==================== 便捷函数 ====================

def enhance_with_all_methods(
    chunks: List[Chunk],
    doc_title: str = None,
    use_llm: bool = False,
) -> List[EnhancedChunk]:
    """
    使用所有可用方法进行增强（便捷函数）
    """
    enhancer = ChunkEnhancer(use_llm=use_llm)

    return enhancer.enhance(
        chunks,
        doc_title=doc_title,
        add_keywords=True,
        generate_questions=use_llm,
        add_context_window=True,
        add_synonyms=True,
        extract_entities=True,
        generate_summary=use_llm,
    )


def compare_enhancement_methods(chunk: Chunk) -> Dict[str, Any]:
    """
    对比不同增强方法的效果（用于教学演示）
    """
    enhancer = ChunkEnhancer(use_llm=False)

    # 初始化文档频率
    enhancer._compute_document_frequencies([chunk])

    results = {
        "original_text": chunk.text,
        "methods": {}
    }

    # 方法1：TF-IDF 关键词
    tfidf_keywords = enhancer._extract_keywords_tfidf(chunk.text, top_k=5)
    results["methods"]["TF-IDF关键词"] = {
        "result": tfidf_keywords,
        "description": "基于词频和逆文档频率提取关键词",
    }

    # 方法2：TextRank 关键词
    textrank_keywords = enhancer.extract_keywords_textrank(chunk.text, top_k=5)
    results["methods"]["TextRank关键词"] = {
        "result": textrank_keywords,
        "description": "基于词共现图和PageRank算法提取关键词",
    }

    # 方法3：实体提取
    entities = enhancer._extract_entities(chunk.text)
    results["methods"]["实体提取"] = {
        "result": entities,
        "description": "提取技术术语、产品名、组织名等命名实体",
    }

    # 方法4：同义词扩展
    synonyms = enhancer._expand_synonyms(tfidf_keywords)
    results["methods"]["同义词扩展"] = {
        "result": synonyms,
        "description": "为关键词添加同义词，扩展检索覆盖",
    }

    # 方法5：主题分类
    topic, confidence = enhancer.classify_topic(chunk.text)
    results["methods"]["主题分类"] = {
        "result": {"topic": topic, "confidence": f"{confidence:.2%}"},
        "description": "判断文本所属主题类别",
    }

    # 方法6：段落分割
    paragraphs = enhancer.split_into_paragraphs(chunk.text)
    results["methods"]["段落分割"] = {
        "result": [{"type": p["type"], "preview": p["text"][:50]+"..."} for p in paragraphs],
        "description": "识别文本中的不同语义段落",
    }

    return results


# 使用示例
if __name__ == "__main__":
    from src.models import Chunk

    # 测试切片
    test_chunk = Chunk(
        id="chunk-1",
        doc_id="doc-1",
        text="""RAG（Retrieval-Augmented Generation，检索增强生成）是一种结合检索和生成的AI技术。

它通过先从知识库中检索相关文档，再让大语言模型（如GPT-4、Claude）基于这些文档生成回答。

RAG 的核心优势：
1. 减少幻觉：有据可查
2. 知识可更新：无需重新训练
3. 可解释性：可追溯来源

常用的向量数据库包括 FAISS、Milvus、Pinecone 等。""",
        index=0,
        start_char=0,
        end_char=300,
        metadata={"source_file": "rag_intro.md"},
    )

    print("=== 增强方法对比演示 ===\n")

    results = compare_enhancement_methods(test_chunk)

    for method_name, method_data in results["methods"].items():
        print(f"\n【{method_name}】")
        print(f"  说明: {method_data['description']}")
        print(f"  结果: {method_data['result']}")
