# RAG 学习系统

一个交互式 RAG（检索增强生成）教学系统，通过**可视化演示**和**动手实践**，帮助你深入理解 RAG 的每一个环节。

## 特色

- **交互式学习**: 每个步骤都有多种可实操的演示，边学边练
- **完整流程覆盖**: 离线索引 6 步 + 在线检索 5 步，共 11 个核心模块
- **可视化对比**: 不同方法、不同参数的效果对比
- **思考题答案**: 每个步骤配有思考题和详细解答
- **中文优化**: 使用千问模型，中文效果好

## 系统架构

```
┌────────────────────────────────────────────────────────────────────────────┐
│                           RAG 学习系统                                       │
├────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│   ╔═══════════════════════════════════════════════════════════════════╗    │
│   ║                     离线阶段 (Offline)                              ║    │
│   ╠═══════════════════════════════════════════════════════════════════╣    │
│   ║                                                                    ║    │
│   ║   ┌────────┐   ┌────────┐   ┌────────┐   ┌────────┐              ║    │
│   ║   │1.文档  │   │2.文档  │   │3.文档  │   │4.增强  │              ║    │
│   ║   │  上传  │ → │  解析  │ → │  切片  │ → │  处理  │              ║    │
│   ║   └────────┘   └────────┘   └────────┘   └────────┘              ║    │
│   ║                                               ↓                   ║    │
│   ║                              ┌────────┐   ┌────────┐              ║    │
│   ║                              │6.向量  │ ← │5.向量  │              ║    │
│   ║                              │  索引  │   │  化    │              ║    │
│   ║                              └────────┘   └────────┘              ║    │
│   ╚═══════════════════════════════════════════════════════════════════╝    │
│                                                                             │
│   ╔═══════════════════════════════════════════════════════════════════╗    │
│   ║                     在线阶段 (Online)                               ║    │
│   ╠═══════════════════════════════════════════════════════════════════╣    │
│   ║                                                                    ║    │
│   ║   ┌────────┐   ┌────────┐   ┌────────┐   ┌────────┐   ┌────────┐ ║    │
│   ║   │1.意图  │   │2.Query │   │3.检索  │   │4.重排  │   │5.生成  │ ║    │
│   ║   │  分类  │ → │  预处理│ → │  环节  │ → │  序    │ → │  阶段  │ ║    │
│   ║   └────────┘   └────────┘   └────────┘   └────────┘   └────────┘ ║    │
│   ╚═══════════════════════════════════════════════════════════════════╝    │
└────────────────────────────────────────────────────────────────────────────┘
```

## 技术选型

| 组件 | 选择 | 说明 |
|------|------|------|
| 向量数据库 | FAISS | 轻量级，适合学习 |
| Embedding | 千问 text-embedding-v4 | 1024维，中文效果好 |
| LLM | 千问 qwen-turbo | 生成答案、意图分类 |
| 重排序 | BGE-Reranker | Cross-Encoder 精排 |
| 关键词检索 | BM25 | 混合检索 |
| Web UI | Streamlit | 交互式界面 |

## 快速开始

### 1. 克隆项目

```bash
git clone https://github.com/your-username/rag-learning-system.git
cd rag-learning-system
```

### 2. 安装依赖

```bash
pip install -r requirements.txt
```

### 3. 配置 API Key

```bash
cp .env.example .env
# 编辑 .env 文件，填入 DASHSCOPE_API_KEY
```

获取千问 API Key: https://dashscope.console.aliyun.com/

### 4. 启动 Web UI

```bash
streamlit run app.py
```

访问 http://localhost:8501 开始学习！

## 学习路线

### 离线阶段（构建知识库）

| 步骤 | 内容 | 可交互演示 |
|------|------|-----------|
| 1. 文档上传 | 文件读取、元数据提取 | 上传文件查看信息 |
| 2. 文档解析 | PDF/MD/TXT/DOCX解析 | 选择文件解析 |
| 3. 文档切片 | 固定/递归/语义切片 | 3种策略对比 |
| 4. 增强处理 | TF-IDF/TextRank/实体/同义词 | **8种方法演示** |
| 5. 向量化 | Embedding + 相似度计算 | 向量可视化 |
| 6. 索引构建 | FAISS + BM25 索引 | 索引类型对比 |

### 在线阶段（检索与生成）

| 步骤 | 内容 | 可交互演示 |
|------|------|-----------|
| 1. 意图分类 | 规则/LLM 分类 | **5种演示**：规则、LLM、对比、批量、查看规则 |
| 2. 查询预处理 | 关键词/改写/扩展 | **5种演示**：关键词、改写、Multi-Query、完整流程 |
| 3. 检索召回 | 向量/BM25/混合 | **6种演示**：3种策略、对比、RRF可视化、权重调整 |
| 4. 重排序 | Cross-Encoder 精排 | **5种演示**：基础、对比、原理、top_n对比、手动打分 |
| 5. 答案生成 | Prompt + LLM | **6种演示**：基础、Prompt、Temperature、模板、对比 |

## CLI 命令

```bash
# 索引文档
python main.py index

# 查询
python main.py query "什么是RAG？"

# 交互模式
python main.py chat

# Web UI
python main.py web
```

## 项目结构

```
rag-learning-system/
├── config/
│   └── settings.py              # 配置文件
├── src/
│   ├── models.py                # 数据模型
│   ├── offline/                 # 离线阶段
│   │   ├── uploader.py          # 1. 文档上传
│   │   ├── parser.py            # 2. 文档解析
│   │   ├── chunker.py           # 3. 文档切片
│   │   ├── enhancer.py          # 4. 增强处理（8种方法）
│   │   ├── embedding.py         # 5. 向量化
│   │   └── indexer.py           # 6. 索引构建
│   ├── online/                  # 在线阶段
│   │   ├── intent_classifier.py # 1. 意图分类
│   │   ├── query_processor.py   # 2. Query 预处理
│   │   ├── retriever.py         # 3. 检索环节
│   │   ├── reranker.py          # 4. 重排序
│   │   └── generator.py         # 5. 生成阶段
│   └── pipeline/                # 流水线封装
│       ├── offline_pipeline.py
│       └── online_pipeline.py
├── data/
│   ├── documents/               # 原始文档
│   └── index/                   # 索引文件
├── app.py                       # Web UI（教学界面）
├── main.py                      # CLI 入口
└── requirements.txt
```

## 核心概念

### 什么是 RAG？

RAG（Retrieval-Augmented Generation，检索增强生成）是一种结合**信息检索**和**文本生成**的 AI 技术：

1. **检索**：从知识库中找到与问题相关的文档
2. **增强**：将检索到的文档作为上下文
3. **生成**：让 LLM 基于上下文生成答案

### RAG vs 直接问 LLM

| 对比 | 直接问 LLM | RAG |
|------|-----------|-----|
| 知识来源 | 预训练数据（可能过时） | 实时检索的文档 |
| 准确性 | 可能产生幻觉 | 基于真实文档，可追溯 |
| 可更新性 | 需要重新训练 | 更新知识库即可 |
| 成本 | 微调成本高 | 只需维护向量库 |

## 配置说明

编辑 `.env` 文件：

```bash
# 必填：千问 API Key
DASHSCOPE_API_KEY=sk-your-api-key

# 可选：OpenAI API（如果使用）
OPENAI_API_KEY=sk-xxx
OPENAI_BASE_URL=https://api.openai.com/v1
```

编辑 `config/settings.py` 调整参数：

```python
# LLM 提供者
LLM_PROVIDER = "dashscope"  # 或 "openai"

# 切片参数
CHUNK_SIZE = 500
CHUNK_OVERLAP = 100

# 检索参数
RETRIEVAL_TOP_K = 20
RERANK_TOP_N = 5
```

## 常见问题

### Q: 向量化时报错 batch size is invalid

检查 `src/offline/embedding.py`，确保 `batch_size=10`（千问 API 限制）

### Q: 首次运行很慢

首次运行会下载 BGE-Reranker 模型（约 1GB），请耐心等待

### Q: 如何使用自己的文档？

将文档放入 `data/documents/` 目录，然后：
1. 运行 `python main.py index` 构建索引
2. 或在 Web UI 中使用「离线阶段」→「运行完整离线流程」

## 学习资源

- [RAG 论文](https://arxiv.org/abs/2005.11401)
- [FAISS 文档](https://github.com/facebookresearch/faiss)
- [BGE 模型](https://huggingface.co/BAAI/bge-reranker-base)
- [千问 API](https://help.aliyun.com/zh/dashscope/)

## License

MIT

## 致谢

本项目使用了以下开源项目和服务：
- [FAISS](https://github.com/facebookresearch/faiss) - Meta 开源的向量检索库
- [Sentence Transformers](https://www.sbert.net/) - 文本向量化
- [BGE](https://github.com/FlagOpen/FlagEmbedding) - 北京智源的 Embedding 和 Reranker 模型
- [Streamlit](https://streamlit.io/) - Web UI 框架
- [阿里云 DashScope](https://dashscope.aliyun.com/) - 千问 API 服务
