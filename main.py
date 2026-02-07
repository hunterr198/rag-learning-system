#!/usr/bin/env python3
"""
RAG 学习系统 CLI 入口

使用方法:
    # 索引文档
    python main.py index --path ./data/documents
    
    # 查询
    python main.py query "什么是RAG？"
    
    # 交互模式
    python main.py chat
    
    # 启动 Web UI
    python main.py web
"""
import argparse
import sys
from pathlib import Path

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent))

from config.settings import DOCUMENTS_DIR, INDEX_DIR


def cmd_index(args):
    """索引文档命令"""
    from src.pipeline.offline_pipeline import OfflinePipeline
    
    path = Path(args.path)
    
    if not path.exists():
        print(f"错误: 路径不存在: {path}")
        return 1
    
    pipeline = OfflinePipeline(
        chunk_size=args.chunk_size,
        chunk_overlap=args.chunk_overlap,
        chunk_strategy=args.strategy,
    )
    
    if path.is_file():
        stats = pipeline.process_file(str(path))
    else:
        stats = pipeline.process_directory(str(path))
    
    return 0 if not stats.get("errors") else 1


def cmd_query(args):
    """单次查询命令"""
    from src.pipeline.online_pipeline import OnlinePipeline
    
    # 检查索引是否存在
    from config.settings import FAISS_INDEX_PATH
    if not FAISS_INDEX_PATH.exists():
        print("错误: 索引不存在，请先运行 `python main.py index` 构建索引")
        return 1
    
    pipeline = OnlinePipeline(
        use_reranker=not args.no_rerank,
        retrieval_strategy=args.strategy,
    )
    
    answer = pipeline.query(
        args.query,
        verbose=args.verbose,
    )
    
    print(f"\n{'='*50}")
    print(f"问题: {args.query}")
    print(f"{'='*50}")
    print(f"\n{answer.answer}")
    
    if args.show_sources and answer.sources:
        print(f"\n{'='*50}")
        print("参考来源:")
        for i, source in enumerate(answer.sources, 1):
            print(f"\n[{i}] {source.metadata.get('source_file', '未知')}")
            print(f"    {source.text[:100]}...")
    
    return 0


def cmd_chat(args):
    """交互聊天命令"""
    from src.pipeline.online_pipeline import OnlinePipeline
    
    # 检查索引是否存在
    from config.settings import FAISS_INDEX_PATH
    if not FAISS_INDEX_PATH.exists():
        print("错误: 索引不存在，请先运行 `python main.py index` 构建索引")
        return 1
    
    pipeline = OnlinePipeline(
        use_reranker=not args.no_rerank,
        retrieval_strategy=args.strategy,
    )
    
    print("="*50)
    print("RAG 学习系统 - 交互模式")
    print("输入问题进行查询，输入 'quit' 或 'exit' 退出")
    print("="*50)
    
    while True:
        try:
            query = input("\n> ").strip()
            
            if not query:
                continue
            
            if query.lower() in ["quit", "exit", "q"]:
                print("再见！")
                break
            
            if args.stream:
                # 流式输出
                print("\n回答: ", end="", flush=True)
                for chunk in pipeline.query_stream(query):
                    print(chunk, end="", flush=True)
                print()
            else:
                answer = pipeline.query(query, verbose=args.verbose)
                print(f"\n回答: {answer.answer}")
                
        except KeyboardInterrupt:
            print("\n再见！")
            break
        except Exception as e:
            print(f"错误: {e}")
    
    return 0


def cmd_web(args):
    """启动 Web UI"""
    import subprocess
    
    app_path = Path(__file__).parent / "app.py"
    
    if not app_path.exists():
        print(f"错误: Web UI 文件不存在: {app_path}")
        return 1
    
    print(f"启动 Web UI on port {args.port}...")
    subprocess.run([
        sys.executable, "-m", "streamlit", "run",
        str(app_path),
        "--server.port", str(args.port),
    ])
    
    return 0


def main():
    parser = argparse.ArgumentParser(
        description="RAG 学习系统 CLI",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    
    subparsers = parser.add_subparsers(dest="command", help="可用命令")
    
    # index 命令
    index_parser = subparsers.add_parser("index", help="索引文档")
    index_parser.add_argument(
        "--path", "-p",
        default=str(DOCUMENTS_DIR),
        help=f"文档路径或目录 (默认: {DOCUMENTS_DIR})",
    )
    index_parser.add_argument(
        "--chunk-size",
        type=int,
        default=500,
        help="切片大小 (默认: 500)",
    )
    index_parser.add_argument(
        "--chunk-overlap",
        type=int,
        default=100,
        help="切片重叠 (默认: 100)",
    )
    index_parser.add_argument(
        "--strategy",
        choices=["fixed", "recursive", "semantic"],
        default="recursive",
        help="切片策略 (默认: recursive)",
    )
    
    # query 命令
    query_parser = subparsers.add_parser("query", help="单次查询")
    query_parser.add_argument("query", help="查询问题")
    query_parser.add_argument(
        "--strategy",
        choices=["vector", "bm25", "hybrid"],
        default="hybrid",
        help="检索策略 (默认: hybrid)",
    )
    query_parser.add_argument(
        "--no-rerank",
        action="store_true",
        help="禁用重排序",
    )
    query_parser.add_argument(
        "--show-sources", "-s",
        action="store_true",
        help="显示引用来源",
    )
    query_parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        help="显示详细处理过程",
    )
    
    # chat 命令
    chat_parser = subparsers.add_parser("chat", help="交互聊天")
    chat_parser.add_argument(
        "--strategy",
        choices=["vector", "bm25", "hybrid"],
        default="hybrid",
        help="检索策略 (默认: hybrid)",
    )
    chat_parser.add_argument(
        "--no-rerank",
        action="store_true",
        help="禁用重排序",
    )
    chat_parser.add_argument(
        "--stream",
        action="store_true",
        help="启用流式输出",
    )
    chat_parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        help="显示详细处理过程",
    )
    
    # web 命令
    web_parser = subparsers.add_parser("web", help="启动 Web UI")
    web_parser.add_argument(
        "--port",
        type=int,
        default=8501,
        help="端口号 (默认: 8501)",
    )
    
    args = parser.parse_args()
    
    if args.command is None:
        parser.print_help()
        return 0
    
    # 执行命令
    commands = {
        "index": cmd_index,
        "query": cmd_query,
        "chat": cmd_chat,
        "web": cmd_web,
    }
    
    return commands[args.command](args)


if __name__ == "__main__":
    sys.exit(main())
