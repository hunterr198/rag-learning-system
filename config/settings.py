"""
RAG 学习系统配置文件
"""
import os
from pathlib import Path
from dotenv import load_dotenv

# 获取项目根目录
PROJECT_ROOT = Path(__file__).parent.parent
ENV_PATH = PROJECT_ROOT / ".env"

# 加载环境变量（指定 .env 文件路径）
load_dotenv(ENV_PATH)

# ===== API 配置 =====
# 千问 API
DASHSCOPE_API_KEY = os.getenv("DASHSCOPE_API_KEY", "")

# OpenAI API
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
OPENAI_BASE_URL = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1")

# ===== LLM 配置 =====
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "dashscope")  # "dashscope" 或 "openai"
DASHSCOPE_LLM_MODEL = os.getenv("DASHSCOPE_LLM_MODEL", "qwen-turbo")  # 千问 LLM 模型
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-3.5-turbo")  # OpenAI 模型

# ===== Embedding 配置 =====
EMBEDDING_MODEL = "text-embedding-v4"  # 千问 embedding 模型
EMBEDDING_DIMENSION = 1024  # text-embedding-v4 维度

# ===== 重排序配置 =====
RERANKER_MODEL = "BAAI/bge-reranker-base"

# ===== 文档处理配置 =====
# 支持的文件类型
SUPPORTED_FILE_TYPES = [".pdf", ".md", ".txt", ".docx"]

# 切片配置
CHUNK_SIZE = 500  # 字符数
CHUNK_OVERLAP = 100  # 重叠字符数

# ===== 检索配置 =====
RETRIEVAL_TOP_K = 20  # 初始召回数量
RERANK_TOP_N = 5  # 重排后保留数量

# ===== 路径配置 =====
DATA_DIR = PROJECT_ROOT / "data"
DOCUMENTS_DIR = DATA_DIR / "documents"
INDEX_DIR = DATA_DIR / "index"

# 确保目录存在
DOCUMENTS_DIR.mkdir(parents=True, exist_ok=True)
INDEX_DIR.mkdir(parents=True, exist_ok=True)

# ===== 索引文件 =====
FAISS_INDEX_PATH = INDEX_DIR / "faiss.index"
CHUNKS_METADATA_PATH = INDEX_DIR / "chunks_metadata.json"
BM25_INDEX_PATH = INDEX_DIR / "bm25.pkl"
