"""
RAG 学习系统 - 交互式教学平台

这是一个教学系统，帮助你一步步理解 RAG 的工作原理。
"""
import streamlit as st
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

# 页面配置
st.set_page_config(
    page_title="RAG 学习系统",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded",
)

# 自定义样式
st.markdown("""
<style>
.step-box {
    background-color: #1e1e1e;
    border-radius: 10px;
    padding: 20px;
    margin: 10px 0;
    border-left: 4px solid #4CAF50;
}
.concept-box {
    background-color: #2d2d2d;
    border-radius: 8px;
    padding: 15px;
    margin: 10px 0;
}
.log-box {
    background-color: #0d1117;
    border-radius: 5px;
    padding: 10px;
    font-family: monospace;
    font-size: 12px;
    overflow-x: auto;
}
.highlight {
    background-color: #ffd700;
    color: black;
    padding: 2px 6px;
    border-radius: 3px;
}
</style>
""", unsafe_allow_html=True)


def main():
    # 侧边栏 - 学习导航
    with st.sidebar:
        st.title("📚 RAG 学习系统")
        st.markdown("---")
        
        st.subheader("📖 学习路径")
        
        page = st.radio(
            "选择学习内容",
            [
                "🏠 课程大纲",
                "📥 离线阶段",
                "🔍 在线阶段", 
                "🎯 完整演示",
            ],
            label_visibility="collapsed",
        )
        
        st.markdown("---")
        st.markdown("""
        **学习建议**:
        1. 先看课程大纲了解全貌
        2. 按顺序学习离线阶段
        3. 再学习在线阶段
        4. 最后看完整演示
        """)
    
    # 主内容区
    if page == "🏠 课程大纲":
        show_overview()
    elif page == "📥 离线阶段":
        show_offline_stage()
    elif page == "🔍 在线阶段":
        show_online_stage()
    elif page == "🎯 完整演示":
        show_full_demo()


def show_overview():
    """课程大纲页面"""
    st.title("🎓 RAG 学习系统 - 课程大纲")
    
    st.markdown("""
    欢迎来到 RAG 学习系统！本课程将带你**从零开始**，一步步理解 RAG（检索增强生成）的工作原理。
    
    ---
    
    ## 🤔 什么是 RAG？
    
    **RAG (Retrieval-Augmented Generation)** = 检索 + 生成
    
    简单说：先从知识库中**找到相关资料**，再让 AI **基于资料回答问题**。
    
    ```
    用户问题 → 检索相关文档 → AI 基于文档生成答案
    ```
    
    ### 为什么需要 RAG？
    
    | 问题 | RAG 如何解决 |
    |------|-------------|
    | AI 会"胡说八道"（幻觉） | 答案基于真实文档，有据可依 |
    | AI 知识有截止日期 | 知识库可以随时更新 |
    | AI 不了解私有数据 | 可以导入企业内部文档 |
    | 不知道答案来源 | 可以标注引用来源 |
    
    ---
    
    ## 📊 RAG 系统架构
    """)
    
    # 架构图
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("""
        ### 📥 离线阶段（建立知识库）
        
        把文档变成可检索的向量索引：
        
        ```
        ┌─────────────────────────────────┐
        │  1. 文档上传                      │
        │     ↓ 读取 PDF/MD/TXT 文件        │
        │  2. 文档解析                      │
        │     ↓ 提取纯文本内容              │
        │  3. 文档切片                      │
        │     ↓ 切成小块（500字左右）        │
        │  4. 增强处理                      │
        │     ↓ 添加标题、提取关键词         │
        │  5. 向量化                        │
        │     ↓ 文本 → 1024维向量           │
        │  6. 索引构建                      │
        │     ↓ 存入 FAISS 向量数据库       │
        └─────────────────────────────────┘
        ```
        """)
    
    with col2:
        st.markdown("""
        ### 🔍 在线阶段（回答问题）
        
        用户提问时实时处理：
        
        ```
        ┌─────────────────────────────────┐
        │  1. 意图分类                      │
        │     ↓ 判断：事实/比较/操作/闲聊    │
        │  2. 查询预处理                    │
        │     ↓ 提取关键词、优化查询         │
        │  3. 检索召回                      │
        │     ↓ 向量检索 + 关键词检索        │
        │  4. 重排序                        │
        │     ↓ 精排 top-k 结果             │
        │  5. 生成答案                      │
        │     ↓ LLM 基于上下文生成          │
        └─────────────────────────────────┘
        ```
        """)
    
    st.markdown("---")
    
    st.markdown("""
    ## 📚 学习路线
    
    | 阶段 | 内容 | 你将学到 |
    |------|------|----------|
    | **离线阶段** | 6个步骤 | 如何把文档变成可检索的向量 |
    | **在线阶段** | 5个步骤 | 如何根据问题找到答案 |
    | **完整演示** | 端到端 | 整个流程如何协同工作 |
    
    ---
    
    ## 🚀 开始学习
    
    👈 点击左侧 **"📥 离线阶段"** 开始第一课！
    """)


def show_offline_stage():
    """离线阶段教学"""
    st.title("📥 离线阶段 - 构建知识库")
    
    st.markdown("""
    离线阶段的目标：**把文档变成可检索的向量索引**
    
    这个阶段只需要运行一次（或文档更新时重新运行）。
    """)
    
    # 步骤选择
    step = st.selectbox(
        "选择学习步骤",
        [
            "第1步：文档上传",
            "第2步：文档解析", 
            "第3步：文档切片",
            "第4步：增强处理",
            "第5步：向量化",
            "第6步：索引构建",
            "🔄 运行完整离线流程",
        ]
    )
    
    st.markdown("---")
    
    if step == "第1步：文档上传":
        teach_step1_upload()
    elif step == "第2步：文档解析":
        teach_step2_parse()
    elif step == "第3步：文档切片":
        teach_step3_chunk()
    elif step == "第4步：增强处理":
        teach_step4_enhance()
    elif step == "第5步：向量化":
        teach_step5_embedding()
    elif step == "第6步：索引构建":
        teach_step6_index()
    elif step == "🔄 运行完整离线流程":
        run_offline_pipeline()


def teach_step1_upload():
    """第1步：文档上传教学"""
    st.header("📤 第1步：文档上传")
    
    # 概念讲解
    with st.expander("📚 概念讲解", expanded=True):
        st.markdown("""
        ### 这一步做什么？
        
        读取文档文件，提取基本信息（文件名、大小、类型等）。
        
        ### 为什么重要？
        
        - 统一管理不同来源的文档
        - 验证文件格式是否支持
        - 提取元数据供后续使用
        
        ### 支持的格式
        
        | 格式 | 说明 |
        |------|------|
        | `.pdf` | PDF 文档 |
        | `.md` | Markdown 文件 |
        | `.txt` | 纯文本文件 |
        | `.docx` | Word 文档 |
        """)
    
    # 交互演示
    with st.expander("🎯 交互演示", expanded=True):
        st.markdown("### 上传一个文档试试")
        
        uploaded_file = st.file_uploader(
            "选择文件",
            type=["pdf", "md", "txt", "docx"],
        )
        
        if uploaded_file:
            st.success(f"✅ 文件已上传: {uploaded_file.name}")
            
            # 显示文件信息
            st.markdown("### 📋 提取的元数据")
            
            col1, col2, col3 = st.columns(3)
            col1.metric("文件名", uploaded_file.name)
            col2.metric("文件大小", f"{uploaded_file.size} bytes")
            col3.metric("文件类型", uploaded_file.type or "未知")
            
            # 保存文件
            from config.settings import DOCUMENTS_DIR
            save_path = DOCUMENTS_DIR / uploaded_file.name
            with open(save_path, "wb") as f:
                f.write(uploaded_file.getvalue())
            
            st.info(f"💾 文件已保存到: `{save_path}`")
            
            # 显示代码
            st.markdown("### 💻 关键代码")
            st.code('''
from src.offline.uploader import DocumentUploader

uploader = DocumentUploader()
doc = uploader.upload_file("path/to/file.pdf")

print(f"文件名: {doc.file_name}")
print(f"大小: {doc.file_size} bytes")
print(f"类型: {doc.file_type}")
            ''', language="python")
    
    # 思考题
    with st.expander("💡 思考题与答案"):
        st.markdown("""
        **1. 为什么要限制支持的文件类型？**

        > **答案**:
        > - 不同文件格式需要不同的解析方法，限制类型可以保证解析质量
        > - 避免处理不支持的格式（如视频、音频）导致错误
        > - 减少安全风险（如可执行文件）

        **2. 元数据在后续步骤中有什么用？**

        > **答案**:
        > - **文件名**：用于增强切片（添加来源信息），帮助用户溯源
        > - **文件类型**：决定使用哪种解析器
        > - **上传时间**：可用于版本管理、增量更新
        > - **文件大小**：监控处理进度，预估资源消耗

        **3. 如果文件很大（比如 100MB），应该怎么处理？**

        > **答案**:
        > - **流式读取**：不要一次性加载到内存，分块处理
        > - **异步处理**：后台处理，不阻塞用户操作
        > - **分片上传**：支持断点续传
        > - **进度显示**：让用户知道处理进度
        > - **限制大小**：设置合理的文件大小上限
        """)


def teach_step2_parse():
    """第2步：文档解析教学"""
    st.header("📄 第2步：文档解析")
    
    with st.expander("📚 概念讲解", expanded=True):
        st.markdown("""
        ### 这一步做什么？
        
        把不同格式的文档（PDF、Word等）转换成**纯文本**。
        
        ### 为什么重要？
        
        - 后续处理都基于文本
        - 不同格式需要不同的解析方法
        - **解析质量直接影响 RAG 效果！**
        
        ### 解析挑战
        
        | 问题 | 影响 |
        |------|------|
        | PDF 布局复杂 | 文字顺序可能错乱 |
        | 表格难提取 | 结构信息丢失 |
        | 图片中的文字 | 无法直接提取（需要 OCR） |
        | 编码问题 | 中文可能乱码 |
        """)
    
    with st.expander("🎯 交互演示", expanded=True):
        from config.settings import DOCUMENTS_DIR
        
        # 列出可用文档
        docs = list(DOCUMENTS_DIR.glob("*"))
        docs = [d for d in docs if d.suffix in [".pdf", ".md", ".txt", ".docx"]]
        
        if not docs:
            st.warning("没有找到文档，请先上传文档")
            return
        
        selected = st.selectbox("选择要解析的文档", [d.name for d in docs])
        
        if st.button("🔍 解析文档"):
            from src.offline.uploader import DocumentUploader
            from src.offline.parser import DocumentParser
            
            with st.spinner("解析中..."):
                uploader = DocumentUploader()
                parser = DocumentParser()
                
                doc = uploader.upload_file(str(DOCUMENTS_DIR / selected))
                parsed = parser.parse(doc)
            
            st.success("✅ 解析完成！")
            
            # 显示结果
            col1, col2 = st.columns(2)
            col1.metric("原始大小", f"{doc.file_size} bytes")
            col2.metric("解析后文本长度", f"{len(parsed.text)} 字符")
            
            st.markdown("### 📝 解析结果预览")
            st.text_area(
                "文本内容（前 2000 字符）",
                parsed.text[:2000],
                height=300,
            )
            
            # 保存到 session
            st.session_state["parsed_doc"] = parsed
            st.session_state["parsed_text"] = parsed.text
    
    with st.expander("💡 思考题与答案"):
        st.markdown("""
        **1. 如果 PDF 是扫描件（图片），该怎么办？**

        > **答案**:
        > - 使用 **OCR（光学字符识别）** 技术，如 Tesseract、PaddleOCR
        > - 云服务：阿里云 OCR、百度 OCR、Azure Document Intelligence
        > - 先判断 PDF 类型（文字型 vs 扫描型），再选择处理方式
        > - 注意：OCR 会引入识别错误，需要做后处理清洗

        **2. 表格数据应该怎么转成文本？**

        > **答案**:
        > - **保留结构**：用 `|` 分隔列，换行分隔行（Markdown 表格格式）
        > - **转为描述**：把每行转成自然语言，如"产品A的价格是100元"
        > - **保留原始格式**：用 `[表格]` 标记，保持可读性
        > - 选择取决于下游任务：检索用描述，展示用原始格式

        **3. 如何判断解析质量好不好？**

        > **答案**:
        > - **人工抽检**：随机查看解析结果，对比原文
        > - **完整性检查**：字符数是否合理，是否丢失大段内容
        > - **格式检查**：是否有乱码、多余空白、顺序错乱
        > - **关键信息检查**：标题、章节、关键词是否正确提取
        """)


def teach_step3_chunk():
    """第3步：文档切片教学"""
    st.header("✂️ 第3步：文档切片")
    
    with st.expander("📚 概念讲解", expanded=True):
        st.markdown("""
        ### 这一步做什么？
        
        把长文档切分成小块（chunk），每块通常 500-1000 字符。
        
        ### 为什么要切片？
        
        1. **LLM 上下文有限**：不能把整本书都塞给 AI
        2. **检索更精准**：小块更容易精确匹配问题
        3. **向量质量更好**：短文本的向量表示更准确
        
        ### 关键参数
        
        | 参数 | 说明 | 推荐值 |
        |------|------|--------|
        | `chunk_size` | 每块的大小 | 500-1000 字符 |
        | `chunk_overlap` | 块之间重叠 | 50-200 字符 |
        
        ### 为什么需要重叠？
        
        ```
        没有重叠：  [块1：...句子A的前半] [块2：句子A的后半...]
                        ↑ 语义断裂！
        
        有重叠：    [块1：...句子A完整...] 
                         [块2：...句子A完整...新内容]
                              ↑ 语义保持完整
        ```
        
        ### 切片策略
        
        | 策略 | 特点 | 适用场景 |
        |------|------|----------|
        | 固定大小 | 简单粗暴 | 格式统一的文档 |
        | 递归切片 | 按段落→句子→词 | **通用推荐** |
        | 语义切片 | 按句子边界 | 对语义完整性要求高 |
        """)
    
    with st.expander("🎯 交互演示", expanded=True):
        st.markdown("### 调整参数，观察切片效果")
        
        col1, col2, col3 = st.columns(3)
        chunk_size = col1.slider("chunk_size（块大小）", 100, 1000, 300, 50)
        chunk_overlap = col2.slider("chunk_overlap（重叠）", 0, 200, 50, 10)
        strategy = col3.selectbox("切片策略", ["recursive", "fixed", "semantic"])
        
        # 使用示例文本或已解析的文档
        sample_text = st.session_state.get("parsed_text", """
RAG（Retrieval-Augmented Generation，检索增强生成）是一种结合信息检索和文本生成的人工智能技术。它通过先从知识库中检索相关信息，再基于检索结果生成回答，从而提高大语言模型回答的准确性和可靠性。

RAG 的工作流程包括：文档索引、查询处理、相似度检索、上下文增强、答案生成。

RAG 的优势包括：减少幻觉、知识可更新、可解释性强、成本效益高。
        """.strip())
        
        if st.button("✂️ 执行切片"):
            from src.offline.chunker import DocumentChunker
            from src.models import ParsedDocument
            
            chunker = DocumentChunker(chunk_size=chunk_size, chunk_overlap=chunk_overlap)
            
            # 创建临时文档对象
            temp_doc = ParsedDocument(
                id="temp",
                source_doc_id="temp",
                text=sample_text,
                file_name="demo.txt",
                file_type=".txt",
            )
            
            chunks = chunker.chunk(temp_doc, strategy=strategy)
            
            st.success(f"✅ 切片完成！共 {len(chunks)} 个切片")
            
            # 显示每个切片
            st.markdown("### 📋 切片结果")
            
            for i, chunk in enumerate(chunks):
                with st.container():
                    st.markdown(f"""
                    **切片 {i+1}** | 长度: {len(chunk.text)} 字符 | 位置: {chunk.start_char}-{chunk.end_char}
                    """)
                    st.code(chunk.text, language=None)
            
            # 保存到 session
            st.session_state["chunks"] = chunks
            
            # 可视化重叠
            st.markdown("### 📊 切片重叠可视化")
            if len(chunks) >= 2:
                st.markdown(f"""
                ```
                切片1: [{chunks[0].start_char}...{chunks[0].end_char}]
                切片2:     [{chunks[1].start_char}...{chunks[1].end_char}]
                         重叠区域 ↑
                ```
                重叠字符数: {max(0, chunks[0].end_char - chunks[1].start_char)}
                """)
    
    with st.expander("💡 思考题与答案"):
        st.markdown("""
        **1. chunk_size 设太小会怎样？设太大呢？**

        > **答案**:
        >
        > **太小（如 100 字符）**：
        > - ❌ 语义不完整，一句话可能被切断
        > - ❌ 检索时缺乏上下文，难以理解
        > - ❌ 切片数量爆炸，索引变大
        > - ✅ 检索精度可能高（但召回低）
        >
        > **太大（如 5000 字符）**：
        > - ❌ 包含太多不相关内容，检索精度低
        > - ❌ 向量表示质量下降（长文本压缩信息损失）
        > - ❌ 可能超出 LLM 上下文限制
        > - ✅ 语义完整，上下文丰富

        **2. 为什么递归切片通常比固定切片效果好？**

        > **答案**:
        > - **尊重自然边界**：优先在段落、句子边界切分
        > - **语义完整**：不会把句子切成两半
        > - **灵活适应**：长段落会进一步切分，短段落保持完整
        > - 固定切片可能在词语中间切断："机器|学习" 变成两个切片

        **3. 如果文档有明确的章节结构，应该怎么切片？**

        > **答案**:
        > - **按章节切片**：每个章节作为一个切片（如果不太长）
        > - **层级切片**：先按章，再按节，保留层级关系
        > - **添加元数据**：记录每个切片属于哪个章节
        > - **保留标题**：切片中包含所属章节的标题
        > - 这样检索时可以利用结构信息，提高准确性
        """)


def teach_step4_enhance():
    """第4步：增强处理教学"""
    st.header("⚡ 第4步：增强处理")

    with st.expander("📚 概念讲解", expanded=True):
        st.markdown("""
        ### 这一步做什么？

        对切片进行增强，提升后续检索效果。增强方法越多，检索质量通常越好。

        ### 8种增强方法

        | 方法 | 做法 | 作用 | 需要LLM |
        |------|------|------|---------|
        | **1. 添加标题** | 在切片前加上文档标题 | 提供上下文 | ❌ |
        | **2. TF-IDF关键词** | 基于词频统计提取 | 辅助关键词匹配 | ❌ |
        | **3. TextRank关键词** | 基于图算法提取 | 捕捉词间关系 | ❌ |
        | **4. 同义词扩展** | 添加关键词的同义词 | 扩展检索覆盖 | ❌ |
        | **5. 实体提取** | 识别技术术语、产品名 | 精准匹配实体 | ❌ |
        | **6. 主题分类** | 判断文本所属类别 | 分面检索/过滤 | ❌ |
        | **7. 上下文窗口** | 添加前后切片的内容 | 保留连贯性 | ❌ |
        | **8. HyDE问题生成** | 生成可能被问的问题 | 提升问答匹配 | ✅ |
        | **9. 摘要生成** | 生成核心内容摘要 | 额外检索信号 | ✅ |
        """)

    # 选择演示哪个方法
    demo_method = st.selectbox(
        "选择要演示的增强方法",
        [
            "方法对比总览",
            "1. TF-IDF 关键词提取",
            "2. TextRank 关键词提取",
            "3. 同义词扩展",
            "4. 实体提取",
            "5. 主题分类",
            "6. 上下文窗口",
            "7. 段落结构分析",
            "8. 完整增强流程",
        ]
    )

    st.markdown("---")

    # 准备测试文本
    test_text = st.text_area(
        "测试文本（可修改）",
        """RAG（Retrieval-Augmented Generation，检索增强生成）是一种结合检索和生成的AI技术。

它通过先从知识库中检索相关文档，再让大语言模型（如GPT-4、Claude）基于这些文档生成回答。

RAG 的核心优势：
1. 减少幻觉：有据可查
2. 知识可更新：无需重新训练
3. 可解释性：可追溯来源

常用的向量数据库包括 FAISS、Milvus、Pinecone 等。OpenAI 和 Anthropic 都在推广 RAG 技术。""",
        height=200,
    )

    from src.offline.enhancer import ChunkEnhancer
    from src.models import Chunk

    # 创建测试 chunk
    test_chunk = Chunk(
        id="test-chunk",
        doc_id="test-doc",
        text=test_text,
        index=0,
        start_char=0,
        end_char=len(test_text),
        metadata={"source_file": "test.md"},
    )

    enhancer = ChunkEnhancer(use_llm=False)
    enhancer._compute_document_frequencies([test_chunk])

    if demo_method == "方法对比总览":
        st.subheader("📊 所有方法效果对比")

        if st.button("🔍 运行所有增强方法"):
            from src.offline.enhancer import compare_enhancement_methods

            results = compare_enhancement_methods(test_chunk)

            for method_name, method_data in results["methods"].items():
                st.markdown(f"### {method_name}")
                st.info(method_data["description"])

                result = method_data["result"]
                if isinstance(result, list):
                    if result and isinstance(result[0], dict):
                        st.json(result)
                    else:
                        st.write(", ".join(str(r) for r in result) if result else "无结果")
                elif isinstance(result, dict):
                    st.json(result)
                else:
                    st.write(result)

                st.markdown("---")

    elif demo_method == "1. TF-IDF 关键词提取":
        st.subheader("📈 TF-IDF 关键词提取")

        st.markdown("""
        **TF-IDF 原理**:
        ```
        TF-IDF = TF × IDF

        TF (词频) = 词在文档中出现的次数 / 文档总词数
        IDF (逆文档频率) = log(总文档数 / 包含该词的文档数)

        效果：常见词得分低，特征词得分高
        ```
        """)

        top_k = st.slider("提取关键词数量", 3, 15, 5)

        if st.button("🔍 提取 TF-IDF 关键词"):
            keywords = enhancer._extract_keywords_tfidf(test_text, top_k=top_k)

            st.success("提取完成！")
            st.markdown("### 提取的关键词")

            # 显示为标签
            keyword_html = " ".join([f'<span style="background-color: #e1f5fe; padding: 5px 10px; margin: 2px; border-radius: 15px; display: inline-block;">{kw}</span>' for kw in keywords])
            st.markdown(keyword_html, unsafe_allow_html=True)

            st.markdown("### 💡 解读")
            st.markdown("""
            - 这些词在本文档中频繁出现，且在其他文档中较少出现
            - 它们代表了文档的核心主题
            - 添加到索引可以提升关键词检索的效果
            """)

    elif demo_method == "2. TextRank 关键词提取":
        st.subheader("🕸️ TextRank 关键词提取")

        st.markdown("""
        **TextRank 原理**:
        ```
        1. 构建词共现图：在滑动窗口内共现的词相连
        2. 运行 PageRank：越多词"投票"给它，得分越高
        3. 选取得分最高的词作为关键词

        与 TF-IDF 的区别：
        - TF-IDF：只看词频统计
        - TextRank：考虑词与词的关系（共现）
        ```
        """)

        col1, col2 = st.columns(2)
        top_k = col1.slider("提取关键词数量", 3, 15, 5, key="textrank_k")
        window_size = col2.slider("窗口大小", 2, 6, 3)

        if st.button("🔍 提取 TextRank 关键词"):
            keywords = enhancer.extract_keywords_textrank(test_text, top_k=top_k, window_size=window_size)

            st.success("提取完成！")
            st.markdown("### 提取的关键词")

            keyword_html = " ".join([f'<span style="background-color: #f3e5f5; padding: 5px 10px; margin: 2px; border-radius: 15px; display: inline-block;">{kw}</span>' for kw in keywords])
            st.markdown(keyword_html, unsafe_allow_html=True)

            # 对比 TF-IDF
            tfidf_keywords = enhancer._extract_keywords_tfidf(test_text, top_k=top_k)

            st.markdown("### 📊 对比 TF-IDF")
            col1, col2 = st.columns(2)
            col1.markdown("**TF-IDF**")
            col1.write(", ".join(tfidf_keywords))
            col2.markdown("**TextRank**")
            col2.write(", ".join(keywords))

            # 找出差异
            only_tfidf = set(tfidf_keywords) - set(keywords)
            only_textrank = set(keywords) - set(tfidf_keywords)

            if only_tfidf or only_textrank:
                st.markdown("### 差异分析")
                if only_tfidf:
                    st.markdown(f"只在 TF-IDF 中: `{', '.join(only_tfidf)}`")
                if only_textrank:
                    st.markdown(f"只在 TextRank 中: `{', '.join(only_textrank)}`")

    elif demo_method == "3. 同义词扩展":
        st.subheader("🔄 同义词扩展")

        st.markdown("""
        **为什么需要同义词扩展？**

        用户搜索 "AI" 时，文档中可能写的是 "人工智能"。
        通过同义词扩展，可以建立这种映射关系。

        **本系统内置的同义词表**:
        """)

        # 显示同义词表
        st.json(enhancer._synonym_dict)

        # 提取关键词
        keywords = enhancer._extract_keywords_tfidf(test_text, top_k=8)

        st.markdown(f"### 文本关键词: `{', '.join(keywords)}`")

        if st.button("🔍 扩展同义词"):
            synonyms = enhancer._expand_synonyms(keywords)

            if synonyms:
                st.success(f"找到 {len(synonyms)} 个同义词！")

                synonym_html = " ".join([f'<span style="background-color: #e8f5e9; padding: 5px 10px; margin: 2px; border-radius: 15px; display: inline-block;">{s}</span>' for s in synonyms])
                st.markdown(synonym_html, unsafe_allow_html=True)

                st.markdown("### 💡 效果")
                st.markdown("""
                将这些同义词添加到索引后：
                - 用户搜索 "AI" 可以匹配到包含 "人工智能" 的文档
                - 用户搜索 "向量" 可以匹配到包含 "embedding" 的文档
                """)
            else:
                st.warning("没有找到匹配的同义词。可以尝试添加自定义同义词。")

        st.markdown("---")
        st.markdown("### ➕ 添加自定义同义词")

        col1, col2 = st.columns(2)
        new_word = col1.text_input("词语", "机器学习")
        new_synonyms = col2.text_input("同义词（逗号分隔）", "ML, machine learning, 深度学习")

        if st.button("添加同义词"):
            synonym_list = [s.strip() for s in new_synonyms.split(",")]
            enhancer.add_custom_synonym(new_word, synonym_list)
            st.success(f"已添加: {new_word} -> {synonym_list}")

    elif demo_method == "4. 实体提取":
        st.subheader("🏷️ 实体提取")

        st.markdown("""
        **什么是命名实体？**

        文本中具有特定意义的词，如：
        - **TECH**: 技术术语（RAG, LLM, FAISS）
        - **PRODUCT**: 产品名称（ChatGPT, Claude）
        - **ORG**: 组织机构（OpenAI, Google）

        **为什么要提取实体？**
        - 实体通常是检索的重点
        - 精确匹配实体比模糊匹配更准确
        """)

        if st.button("🔍 提取实体"):
            entities = enhancer._extract_entities(test_text)

            if entities:
                st.success(f"找到 {len(entities)} 个实体！")

                # 按类型分组显示
                by_type = {}
                for e in entities:
                    t = e["type"]
                    if t not in by_type:
                        by_type[t] = []
                    by_type[t].append(e["text"])

                for entity_type, entity_list in by_type.items():
                    type_colors = {"TECH": "#e3f2fd", "PRODUCT": "#fff3e0", "ORG": "#fce4ec"}
                    color = type_colors.get(entity_type, "#f5f5f5")

                    st.markdown(f"**{entity_type}**")
                    entity_html = " ".join([f'<span style="background-color: {color}; padding: 5px 10px; margin: 2px; border-radius: 15px; display: inline-block;">{e}</span>' for e in entity_list])
                    st.markdown(entity_html, unsafe_allow_html=True)

                st.markdown("### 📋 完整实体列表")
                st.json(entities)
            else:
                st.warning("没有识别到实体。")

    elif demo_method == "5. 主题分类":
        st.subheader("📂 主题分类")

        st.markdown("""
        **什么是主题分类？**

        判断文本属于哪个主题类别，可用于：
        - **分面检索**：只搜索某个类别
        - **结果过滤**：排除不相关的类别
        - **相关性提升**：同类别优先

        **本系统支持的主题**:
        - RAG概述、向量数据库、大语言模型
        - 检索技术、文档处理、实践应用
        """)

        if st.button("🔍 进行主题分类"):
            topic, confidence = enhancer.classify_topic(test_text)

            st.success(f"分类完成！")

            col1, col2 = st.columns(2)
            col1.metric("主题", topic)
            col2.metric("置信度", f"{confidence:.0%}")

            # 显示进度条
            st.progress(confidence)

            st.markdown("### 💡 应用场景")
            st.markdown(f"""
            - 这个切片被标记为 **{topic}** 类别
            - 用户搜索 "{topic}" 相关问题时，这个切片会被优先召回
            - 也可以用于过滤：只显示某个类别的结果
            """)

    elif demo_method == "6. 上下文窗口":
        st.subheader("📖 上下文窗口")

        st.markdown("""
        **为什么需要上下文窗口？**

        切片后，每个片段可能丢失上下文信息：
        - "它的优势是..." —— "它"指的是什么？
        - "如上所述..." —— 上面说了什么？

        **上下文窗口**：把前后切片的部分内容也加进来
        """)

        # 模拟多个切片
        chunks = st.session_state.get("chunks", [])

        if len(chunks) >= 2:
            st.markdown(f"### 当前有 {len(chunks)} 个切片")

            chunk_idx = st.slider("选择切片", 0, len(chunks)-1, min(1, len(chunks)-1))

            if st.button("🔍 查看上下文窗口"):
                context_before = ""
                context_after = ""

                if chunk_idx > 0:
                    context_before = chunks[chunk_idx-1].text[-150:]
                if chunk_idx < len(chunks) - 1:
                    context_after = chunks[chunk_idx+1].text[:150]

                st.markdown("### 上下文窗口效果")

                if context_before:
                    st.markdown("**[前文上下文]**")
                    st.code(context_before, language=None)

                st.markdown("**[当前切片]**")
                st.code(chunks[chunk_idx].text[:300], language=None)

                if context_after:
                    st.markdown("**[后文上下文]**")
                    st.code(context_after, language=None)

                st.markdown("### 💡 增强后的向量化文本")
                enhanced_text = f"[前文] {context_before}\n\n{chunks[chunk_idx].text}\n\n[后文] {context_after}"
                st.code(enhanced_text[:500], language=None)
        else:
            st.warning("需要先完成文档切片（至少2个切片）才能演示上下文窗口")
            st.info("提示：先去「第3步：文档切片」生成切片")

    elif demo_method == "7. 段落结构分析":
        st.subheader("📝 段落结构分析")

        st.markdown("""
        **识别文本中的段落结构**

        不同类型的段落可能需要不同的处理：
        - **标题(heading)**: 可以作为切片的元数据
        - **列表(list)**: 可能需要保持完整
        - **表格(table)**: 需要特殊处理
        - **代码(code)**: 可能需要语法高亮
        """)

        if st.button("🔍 分析段落结构"):
            paragraphs = enhancer.split_into_paragraphs(test_text)

            st.success(f"识别到 {len(paragraphs)} 个段落！")

            for p in paragraphs:
                type_emoji = {
                    "heading": "📌",
                    "list": "📋",
                    "table": "📊",
                    "code": "💻",
                    "text": "📝",
                }

                emoji = type_emoji.get(p["type"], "📄")

                with st.expander(f"{emoji} 段落 {p['index']+1} ({p['type']}) - {p['length']}字"):
                    st.code(p["text"], language=None)

    elif demo_method == "8. 完整增强流程":
        st.subheader("🔄 完整增强流程")

        chunks = st.session_state.get("chunks", [])

        if not chunks:
            st.warning("请先完成第3步（文档切片）")
            st.info("这里将使用测试文本创建临时切片进行演示")
            chunks = [test_chunk]

        st.markdown(f"### 当前有 {len(chunks)} 个切片待增强")

        st.markdown("### 选择增强方法")

        col1, col2 = st.columns(2)

        with col1:
            add_keywords = st.checkbox("TF-IDF 关键词", value=True)
            add_synonyms = st.checkbox("同义词扩展", value=True)
            extract_entities = st.checkbox("实体提取", value=True)

        with col2:
            add_context = st.checkbox("上下文窗口", value=True)
            doc_title = st.text_input("文档标题", "RAG 技术文档")

        if st.button("⚡ 执行完整增强", type="primary"):
            with st.spinner("增强处理中..."):
                enhanced = enhancer.enhance(
                    chunks,
                    doc_title=doc_title,
                    add_keywords=add_keywords,
                    add_synonyms=add_synonyms,
                    extract_entities=extract_entities,
                    add_context_window=add_context,
                )

            st.success(f"✅ 增强完成！处理了 {len(enhanced)} 个切片")

            # 显示增强结果
            for i, ec in enumerate(enhanced[:2]):
                st.markdown(f"---\n### 切片 {i+1} 增强结果")

                col1, col2 = st.columns(2)

                with col1:
                    st.markdown("**原始文本**")
                    st.code(ec.original_text[:200] + "...", language=None)

                with col2:
                    st.markdown("**增强后文本**")
                    st.code(ec.enhanced_text[:300] + "...", language=None)

                st.markdown("**增强信息**")
                info_col1, info_col2, info_col3 = st.columns(3)
                info_col1.markdown(f"**关键词**: {', '.join(ec.keywords[:5])}")

                synonyms = ec.metadata.get("synonyms", [])
                info_col2.markdown(f"**同义词**: {', '.join(synonyms[:5]) if synonyms else '无'}")

                entities = ec.metadata.get("entities", [])
                entity_texts = [e["text"] for e in entities[:5]] if entities else []
                info_col3.markdown(f"**实体**: {', '.join(entity_texts) if entity_texts else '无'}")

            st.session_state["enhanced_chunks"] = enhanced
            st.info("✅ 增强结果已保存，可以继续下一步「向量化」")

    with st.expander("💡 思考题与答案"):
        st.markdown("""
        **1. 为什么添加标题能提升检索效果？**

        > **答案**:
        > - **提供上下文**：切片可能脱离原文语境，标题帮助理解
        > - **增加匹配信号**：用户搜索"RAG介绍"，标题中的"RAG"可以匹配
        > - **消除歧义**：同样的内容在不同文档中含义可能不同
        > - 例如：切片"它的优势是..."，加上标题"RAG技术"后，语义更清晰

        **2. TF-IDF 和 TextRank 有什么区别？哪个更好？**

        > **答案**:
        >
        > | 对比 | TF-IDF | TextRank |
        > |------|--------|----------|
        > | 原理 | 统计词频 | 图算法（PageRank）|
        > | 考虑因素 | 词的稀有度 | 词与词的共现关系 |
        > | 优点 | 计算快、稳定 | 能捕捉词间关系 |
        > | 缺点 | 忽略词序 | 计算慢、需要调参 |
        >
        > - **没有绝对的更好**，取决于场景
        > - 实践中可以两者结合使用

        **3. 同义词扩展有什么风险？**

        > **答案**:
        > - **语义漂移**：同义词不一定在所有场景都同义
        >   - 例如："苹果"的同义词是"Apple"？可能指公司也可能指水果
        > - **召回增加但精度下降**：匹配更多但不一定都相关
        > - **词典维护成本**：需要人工维护同义词表
        > - 建议：领域专用同义词表 > 通用同义词表

        **4. 为什么实体提取对 RAG 有帮助？**

        > **答案**:
        > - 实体（如产品名、技术术语）通常是用户查询的重点
        > - 例如：用户问"FAISS怎么用"，"FAISS"是核心实体
        > - 提取实体后可以：
        >   - 精确匹配：只匹配包含该实体的文档
        >   - 加权：实体匹配权重更高
        >   - 过滤：只返回包含特定实体的结果

        **5. 增强方法越多越好吗？**

        > **答案**:
        > - **不一定！** 增强有成本和风险：
        >   - 增加向量化的文本长度 → 增加存储和计算成本
        >   - 增加噪音 → 可能降低精度
        >   - LLM增强慢且贵
        > - **建议**：
        >   - 先用简单方法（标题、关键词）
        >   - 效果不好再逐步添加
        >   - 做 A/B 测试比较效果
        """)


def teach_step5_embedding():
    """第5步：向量化教学"""
    st.header("🔢 第5步：向量化 (Embedding)")
    
    with st.expander("📚 概念讲解", expanded=True):
        st.markdown("""
        ### 这一步做什么？
        
        把文本转换成**向量**（一串数字），使得语义相似的文本向量也相似。
        
        ### 什么是 Embedding？
        
        ```
        "猫"    → [0.2, 0.8, 0.1, ..., 0.3]  (1024维)
        "狗"    → [0.3, 0.7, 0.2, ..., 0.4]  (相似！)
        "汽车"  → [0.9, 0.1, 0.8, ..., 0.2]  (很不同)
        ```
        
        ### 为什么用向量？
        
        - **语义检索**：不只匹配关键词，还能理解意思
        - **同义词匹配**："AI" 和 "人工智能" 向量接近
        - **高效计算**：向量运算比文本比较快得多
        
        ### 相似度计算
        
        | 方法 | 公式 | 特点 |
        |------|------|------|
        | 余弦相似度 | cos(A,B) = A·B / (|A|×|B|) | 最常用 |
        | 欧氏距离 | √Σ(Ai-Bi)² | FAISS 默认 |
        | 内积 | A·B | 归一化后等于余弦 |
        
        ### 本系统使用的模型
        
        - **模型**: 千问 text-embedding-v4
        - **维度**: 1024
        - **特点**: 中文效果好，支持长文本
        """)
    
    with st.expander("🎯 交互演示", expanded=True):
        st.markdown("### 体验向量化和相似度计算")
        
        text1 = st.text_input("文本1", "RAG是检索增强生成技术")
        text2 = st.text_input("文本2", "检索增强生成是一种AI方法")
        text3 = st.text_input("文本3", "今天天气真好")
        
        if st.button("🔢 计算向量和相似度"):
            from src.offline.embedding import EmbeddingService
            import numpy as np
            
            with st.spinner("向量化中..."):
                service = EmbeddingService()
                
                texts = [text1, text2, text3]
                vectors = service.embed_texts(texts, show_progress=False)
            
            st.success("✅ 向量化完成！")
            
            # 显示向量信息
            st.markdown(f"### 向量维度: {vectors.shape[1]}")
            
            # 显示向量片段
            for i, (text, vec) in enumerate(zip(texts, vectors)):
                st.markdown(f"**文本{i+1}**: {text}")
                st.code(f"向量前10维: [{', '.join([f'{v:.4f}' for v in vec[:10]])}...]")
            
            # 计算相似度
            st.markdown("### 📊 相似度矩阵")
            
            def cosine_sim(a, b):
                return np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b))
            
            sim_matrix = []
            for i in range(3):
                row = []
                for j in range(3):
                    sim = cosine_sim(vectors[i], vectors[j])
                    row.append(f"{sim:.4f}")
                sim_matrix.append(row)
            
            import pandas as pd
            df = pd.DataFrame(
                sim_matrix,
                columns=[f"文本{i+1}" for i in range(3)],
                index=[f"文本{i+1}" for i in range(3)],
            )
            st.dataframe(df)
            
            st.markdown("""
            **解读**:
            - 对角线是1.0（自己和自己完全相似）
            - 文本1和文本2相似度高（都在说RAG）
            - 文本3和其他文本相似度低（说的是天气）
            """)
    
    with st.expander("💡 思考题与答案"):
        st.markdown("""
        **1. 为什么向量维度是1024？能不能用128维？**

        > **答案**:
        >
        > **1024维的好处**：
        > - 表达能力强，可以编码更丰富的语义信息
        > - 区分度高，相似文本不容易"撞车"
        >
        > **128维可以用，但**：
        > - 信息压缩更多，可能丢失细节
        > - 相似度计算更快，索引更小
        > - 适合对精度要求不高的场景
        >
        > **选择原则**：精度优先选高维，速度/成本优先选低维

        **2. 中文和英文的 Embedding 模型有什么区别？**

        > **答案**:
        > - **训练数据**：中文模型在中文语料上训练，理解中文更好
        > - **分词方式**：中文没有空格，需要特殊处理
        > - **语义理解**：成语、歇后语等中文特有表达
        > - **跨语言能力**：多语言模型可以让中英文向量在同一空间
        >
        > 推荐：中文场景用中文模型（如千问），多语言场景用多语言模型（如 BGE-M3）

        **3. 如果两段文本说的是相反的意思，向量会怎样？**

        > **答案**:
        > - **可能很相似！** 这是 Embedding 的一个缺陷
        > - 例如："我喜欢苹果" 和 "我不喜欢苹果" 向量可能接近
        > - 原因：两句话的主题、用词都很相似，只差一个"不"
        > - 解决方案：
        >   - 使用专门训练的模型（如 NLI 模型）
        >   - 重排序阶段用 Cross-Encoder 进一步判断
        >   - Prompt 中明确要求 LLM 注意否定词
        """)


def teach_step6_index():
    """第6步：索引构建教学"""
    st.header("🗄️ 第6步：索引构建")
    
    with st.expander("📚 概念讲解", expanded=True):
        st.markdown("""
        ### 这一步做什么？
        
        把向量存入**向量数据库**，使得后续可以快速检索。
        
        ### 为什么需要索引？
        
        ```
        暴力搜索：对比每个向量，O(n) 复杂度
        - 1万个向量：0.01秒
        - 100万个向量：1秒
        - 1亿个向量：100秒 ❌
        
        使用索引：O(log n) 或 O(1) 复杂度
        - 1亿个向量：0.001秒 ✓
        ```
        
        ### FAISS 索引类型
        
        | 类型 | 原理 | 适用规模 | 精度 |
        |------|------|----------|------|
        | IndexFlatL2 | 暴力搜索 | <10万 | 100% |
        | IndexIVFFlat | 倒排索引 | 10-100万 | ~95% |
        | IndexHNSW | 图索引 | >100万 | ~95% |
        
        ### 本系统还构建了 BM25 索引
        
        ```
        向量索引：语义检索，"AI" 能匹配 "人工智能"
        BM25索引：关键词检索，精确匹配 "API_KEY"
        
        两者结合 = 混合检索（效果更好）
        ```
        """)
    
    with st.expander("🎯 交互演示", expanded=True):
        enhanced_chunks = st.session_state.get("enhanced_chunks", [])
        
        if not enhanced_chunks:
            st.warning("请先完成第4步（增强处理）")
            return
        
        st.markdown(f"### 当前有 {len(enhanced_chunks)} 个增强切片待索引")
        
        index_type = st.selectbox("选择索引类型", ["flat", "ivf", "hnsw"])
        
        if st.button("🗄️ 构建索引"):
            from src.offline.embedding import EmbeddingService
            from src.offline.indexer import VectorIndexer
            
            with st.spinner("向量化中..."):
                service = EmbeddingService()
                texts = [c.enhanced_text for c in enhanced_chunks]
                embeddings = service.embed_texts(texts, show_progress=False)
            
            st.info(f"✓ 向量化完成: {len(embeddings)} 个向量，维度 {embeddings.shape[1]}")
            
            with st.spinner("构建索引中..."):
                indexer = VectorIndexer(index_type=index_type)
                indexer.build_index(embeddings, enhanced_chunks)
                indexer.save()
            
            st.success("✅ 索引构建完成！")
            
            # 显示索引信息
            col1, col2, col3 = st.columns(3)
            col1.metric("向量数量", indexer.size)
            col2.metric("索引类型", index_type)
            col3.metric("BM25", "已构建" if indexer.bm25_index else "未构建")
            
            st.markdown("### 📁 索引文件")
            from config.settings import INDEX_DIR
            for f in INDEX_DIR.glob("*"):
                st.code(f"  {f.name} ({f.stat().st_size} bytes)")
    
    with st.expander("💡 思考题与答案"):
        st.markdown("""
        **1. 为什么大规模数据不能用暴力搜索？**

        > **答案**:
        > - **时间复杂度 O(n)**：每次查询都要和所有向量计算距离
        > - 1亿向量，每秒只能处理几次查询
        > - 用户无法接受秒级延迟
        >
        > **ANN（近似最近邻）索引**：
        > - 牺牲少量精度（如 95%），换取巨大的速度提升
        > - 查询时间从 O(n) 降到 O(log n) 或 O(1)
        > - 1亿向量也能毫秒级响应

        **2. IVF 索引的"倒排"是什么意思？**

        > **答案**:
        > - **IVF = Inverted File（倒排文件）**
        > - 原理：先用 K-Means 把向量聚成 k 个簇
        > - 每个簇有一个中心点（centroid）
        > - **建索引时**：每个向量分配到最近的簇
        > - **查询时**：先找最近的几个簇中心，只在这些簇内搜索
        >
        > ```
        > 传统：查询 → 对比所有 100 万向量
        > IVF：  查询 → 找最近的 10 个簇 → 只对比 1 万向量
        > ```

        **3. 为什么要同时构建向量索引和 BM25 索引？**

        > **答案**:
        > - **向量检索**：理解语义，"AI" 能匹配 "人工智能"
        > - **BM25 检索**：精确匹配，"API_KEY" 必须完全一致
        >
        > | 场景 | 向量检索 | BM25 |
        > |------|---------|------|
        > | "机器学习原理" | ✅ 能匹配"深度学习" | ❌ 匹配不到 |
        > | "error code 404" | ❌ 可能匹配无关内容 | ✅ 精确匹配 |
        >
        > **混合检索**：取长补短，效果通常比单一方法好 10-30%
        """)


def run_offline_pipeline():
    """运行完整离线流程"""
    st.header("🔄 运行完整离线流程")
    
    st.markdown("""
    一键运行所有离线步骤：上传 → 解析 → 切片 → 增强 → 向量化 → 索引
    """)
    
    from config.settings import DOCUMENTS_DIR
    
    docs = list(DOCUMENTS_DIR.glob("*"))
    docs = [d for d in docs if d.suffix in [".pdf", ".md", ".txt", ".docx"]]
    
    if not docs:
        st.warning("没有找到文档，请先上传文档到 data/documents/ 目录")
        return
    
    st.markdown(f"### 📁 发现 {len(docs)} 个文档")
    for d in docs:
        st.markdown(f"- {d.name}")
    
    if st.button("🚀 开始构建索引", type="primary"):
        from src.pipeline.offline_pipeline import OfflinePipeline
        
        # 创建日志区域
        log_area = st.empty()
        logs = []
        
        def log(msg):
            logs.append(msg)
            log_area.code("\n".join(logs), language=None)
        
        log("=== 开始离线处理 ===\n")
        
        pipeline = OfflinePipeline()
        
        # 步骤1&2
        log("📤 步骤 1&2: 文档上传和解析")
        from src.offline.uploader import DocumentUploader
        from src.offline.parser import DocumentParser
        
        uploader = DocumentUploader()
        parser = DocumentParser()
        parsed_docs = []
        
        for doc_path in docs:
            doc = uploader.upload_file(str(doc_path))
            parsed = parser.parse(doc)
            parsed_docs.append(parsed)
            log(f"  ✓ {doc.file_name}: {len(parsed.text)} 字符")
        
        # 步骤3
        log("\n✂️ 步骤 3: 文档切片")
        from src.offline.chunker import DocumentChunker
        
        chunker = DocumentChunker()
        all_chunks = []
        for parsed in parsed_docs:
            chunks = chunker.chunk(parsed, strategy="recursive")
            all_chunks.extend(chunks)
            log(f"  ✓ {parsed.file_name}: {len(chunks)} 个切片")
        log(f"  共 {len(all_chunks)} 个切片")
        
        # 步骤4
        log("\n⚡ 步骤 4: 增强处理")
        from src.offline.enhancer import ChunkEnhancer
        
        enhancer = ChunkEnhancer()
        enhanced_chunks = []
        for parsed in parsed_docs:
            doc_chunks = [c for c in all_chunks if c.doc_id == parsed.id]
            enhanced = enhancer.enhance(doc_chunks, doc_title=parsed.file_name)
            enhanced_chunks.extend(enhanced)
        log(f"  ✓ 增强完成: {len(enhanced_chunks)} 个切片")
        
        # 步骤5
        log("\n🔢 步骤 5: 向量化")
        from src.offline.embedding import EmbeddingService
        
        service = EmbeddingService()
        texts = [c.enhanced_text for c in enhanced_chunks]
        embeddings = service.embed_texts(texts, show_progress=False)
        log(f"  ✓ 生成 {len(embeddings)} 个向量，维度 {embeddings.shape[1]}")
        
        # 步骤6
        log("\n🗄️ 步骤 6: 索引构建")
        from src.offline.indexer import VectorIndexer
        
        indexer = VectorIndexer()
        indexer.build_index(embeddings, enhanced_chunks)
        indexer.save()
        log(f"  ✓ 索引已保存")
        
        log("\n=== 离线处理完成！===")
        
        st.success("✅ 索引构建成功！可以去「在线阶段」测试检索了")


def show_online_stage():
    """在线阶段教学"""
    st.title("🔍 在线阶段 - 检索与生成")
    
    st.markdown("""
    在线阶段的目标：**根据用户问题，找到相关文档并生成答案**
    
    每次用户提问都会实时执行这个流程。
    """)
    
    # 检查索引
    from config.settings import FAISS_INDEX_PATH
    if not FAISS_INDEX_PATH.exists():
        st.warning("⚠️ 索引未构建，请先完成「离线阶段」")
        return
    
    step = st.selectbox(
        "选择学习步骤",
        [
            "第1步：意图分类",
            "第2步：查询预处理",
            "第3步：检索召回",
            "第4步：重排序",
            "第5步：答案生成",
        ]
    )
    
    st.markdown("---")
    
    if step == "第1步：意图分类":
        teach_online_step1()
    elif step == "第2步：查询预处理":
        teach_online_step2()
    elif step == "第3步：检索召回":
        teach_online_step3()
    elif step == "第4步：重排序":
        teach_online_step4()
    elif step == "第5步：答案生成":
        teach_online_step5()


def teach_online_step1():
    """在线第1步：意图分类"""
    st.header("🎯 第1步：意图分类")

    with st.expander("📚 概念讲解", expanded=True):
        st.markdown("""
        ### 这一步做什么？

        判断用户问题的**意图类型**，决定后续如何处理。

        ### 意图类型

        | 意图 | 示例 | 处理方式 |
        |------|------|----------|
        | FACTUAL | "什么是RAG？" | 正常检索 |
        | COMPARISON | "RAG和微调有什么区别？" | 可能需要多次检索 |
        | HOW_TO | "如何搭建RAG系统？" | 检索操作指南 |
        | SUMMARY | "总结一下这篇文章" | 需要更多上下文 |
        | CHITCHAT | "你好" | **跳过检索**，直接回复 |

        ### 分类方法

        | 方法 | 原理 | 优点 | 缺点 |
        |------|------|------|------|
        | **规则匹配** | 关键词匹配 | 快速、稳定 | 覆盖有限 |
        | **LLM分类** | Few-shot 提示 | 准确、灵活 | 慢、有成本 |
        """)

    # 选择演示方法
    demo_method = st.selectbox(
        "选择演示内容",
        [
            "1. 规则分类演示",
            "2. LLM分类演示",
            "3. 两种方法对比",
            "4. 批量测试",
            "5. 查看分类规则",
        ]
    )

    st.markdown("---")

    from src.online.intent_classifier import IntentClassifier
    from src.models import Intent

    if demo_method == "1. 规则分类演示":
        st.subheader("📏 规则分类演示")

        query = st.text_input("输入问题", "什么是RAG？")

        if st.button("🎯 规则分类"):
            classifier = IntentClassifier(use_llm=False)
            intent = classifier.classify(query)

            intent_info = {
                "factual": ("📖 事实查询", "正常检索知识库", "#e3f2fd"),
                "comparison": ("⚖️ 比较查询", "检索多个主题", "#fff3e0"),
                "how_to": ("🔧 操作指南", "检索教程内容", "#e8f5e9"),
                "summary": ("📝 总结请求", "提供更多上下文", "#fce4ec"),
                "chitchat": ("💬 闲聊", "跳过检索", "#f5f5f5"),
            }

            info = intent_info.get(intent.value, ("❓ 未知", "默认处理", "#ffffff"))

            col1, col2 = st.columns(2)
            col1.metric("分类结果", info[0])
            col2.metric("处理策略", info[1])

            # 显示匹配过程
            st.markdown("### 🔍 规则匹配过程")

            patterns = classifier._patterns
            matched = "无匹配"
            matched_pattern = ""

            for intent_type, pattern_list in patterns.items():
                for pattern in pattern_list:
                    if pattern in query.lower():
                        matched = intent_type.value
                        matched_pattern = pattern
                        break
                if matched != "无匹配":
                    break

            st.code(f"""
输入查询: "{query}"
查询小写: "{query.lower()}"

检查规则:
- FACTUAL 规则: 是什么, 什么是, 定义, 含义...
- COMPARISON 规则: 区别, 不同, 对比, 比较, vs...
- HOW_TO 规则: 如何, 怎么, 怎样, 步骤...
- SUMMARY 规则: 总结, 概括, 摘要...
- CHITCHAT 规则: 你好, 谢谢, 再见...

匹配结果: {matched}
触发关键词: "{matched_pattern if matched_pattern else '默认'}"
            """)

    elif demo_method == "2. LLM分类演示":
        st.subheader("🤖 LLM 分类演示")

        query = st.text_input("输入问题", "RAG这个技术到底行不行啊？")

        st.markdown("### 📝 分类 Prompt")

        classifier = IntentClassifier(use_llm=True)
        prompt = classifier._build_classification_prompt(query)

        st.code(prompt, language=None)

        if st.button("🤖 调用 LLM 分类"):
            with st.spinner("LLM 分类中..."):
                intent = classifier.classify(query)

            st.success(f"分类结果: **{intent.value}**")

            st.markdown("### 💡 LLM 分类优势")
            st.markdown("""
            - 理解复杂语境："RAG行不行" → 既问事实也问评价
            - 处理口语化表达："这玩意儿" → 理解指代
            - Few-shot 学习：通过示例理解分类标准
            """)

    elif demo_method == "3. 两种方法对比":
        st.subheader("📊 规则 vs LLM 对比")

        test_queries = [
            "什么是向量数据库？",
            "RAG和Fine-tuning哪个好？",
            "这个东西怎么部署啊",
            "帮我总结一下刚才的内容",
            "你好呀",
            "RAG到底靠不靠谱啊",
        ]

        query = st.selectbox("选择测试问题", test_queries)
        custom_query = st.text_input("或输入自定义问题", "")
        if custom_query:
            query = custom_query

        if st.button("📊 对比分类"):
            rule_classifier = IntentClassifier(use_llm=False)
            llm_classifier = IntentClassifier(use_llm=True)

            col1, col2 = st.columns(2)

            with col1:
                st.markdown("### 规则分类")
                rule_intent = rule_classifier.classify(query)
                st.info(f"结果: **{rule_intent.value}**")
                st.caption("速度: ~0.001秒")
                st.caption("成本: 0")

            with col2:
                st.markdown("### LLM 分类")
                with st.spinner("调用中..."):
                    llm_intent = llm_classifier.classify(query)
                st.info(f"结果: **{llm_intent.value}**")
                st.caption("速度: ~0.5-2秒")
                st.caption("成本: ~0.001元")

            if rule_intent == llm_intent:
                st.success("✅ 两种方法结果一致")
            else:
                st.warning("⚠️ 两种方法结果不同！这说明规则可能需要扩展")

    elif demo_method == "4. 批量测试":
        st.subheader("📋 批量分类测试")

        default_queries = """什么是RAG？
RAG和微调有什么区别？
如何搭建一个RAG系统？
总结一下这篇文档的要点
你好
这个技术好用吗
帮我解释一下向量检索
FAISS和Milvus选哪个"""

        queries_text = st.text_area("输入多个问题（每行一个）", default_queries, height=200)

        use_llm = st.checkbox("使用 LLM 分类（较慢但更准确）", value=False)

        if st.button("📋 批量分类"):
            queries = [q.strip() for q in queries_text.split("\n") if q.strip()]
            classifier = IntentClassifier(use_llm=use_llm)

            results = []
            progress = st.progress(0)

            for i, q in enumerate(queries):
                intent = classifier.classify(q)
                results.append({"问题": q, "意图": intent.value})
                progress.progress((i + 1) / len(queries))

            st.markdown("### 📊 分类结果")

            import pandas as pd
            df = pd.DataFrame(results)
            st.dataframe(df, use_container_width=True)

            # 统计
            st.markdown("### 📈 意图分布")
            intent_counts = df["意图"].value_counts()
            st.bar_chart(intent_counts)

    elif demo_method == "5. 查看分类规则":
        st.subheader("📖 内置分类规则")

        classifier = IntentClassifier(use_llm=False)

        for intent, patterns in classifier._patterns.items():
            st.markdown(f"### {intent.value}")
            pattern_html = " ".join([f'<span style="background-color: #e1f5fe; padding: 3px 8px; margin: 2px; border-radius: 10px; display: inline-block;">{p}</span>' for p in patterns])
            st.markdown(pattern_html, unsafe_allow_html=True)

        st.markdown("---")
        st.markdown("### ➕ 规则扩展建议")
        st.markdown("""
        如果发现某些问题分类不准确，可以在 `intent_classifier.py` 中添加规则：

        ```python
        Intent.FACTUAL: [
            "是什么", "什么是", "定义", "含义", "意思",
            # 添加更多...
            "介绍", "解释", "概念",
        ],
        ```
        """)

    with st.expander("💡 思考题与答案"):
        st.markdown("""
        **1. 为什么要单独做意图分类，而不是直接检索？**

        > **答案**:
        > - **节省资源**：闲聊类问题不需要检索，直接回复更快
        > - **优化检索策略**：比较类问题可能需要检索多个主题
        > - **改善用户体验**：不同意图可以有不同的回答风格
        > - **减少噪音**：避免无关问题污染检索结果

        **2. 规则分类和 LLM 分类各有什么优缺点？**

        > **答案**:
        >
        > | 方法 | 优点 | 缺点 |
        > |------|------|------|
        > | 规则分类 | 快速、稳定、无成本 | 覆盖有限、不够灵活 |
        > | LLM 分类 | 准确、理解上下文 | 慢、有成本、可能不稳定 |
        >
        > 实践建议：先用规则快速过滤，边界情况再用 LLM

        **3. 如果用户问"RAG 是什么？好不好用？"，算什么意图？**

        > **答案**:
        > - 这是一个**复合意图**：既有 FACTUAL（是什么）也有评价
        > - 简单处理：归类为主要意图（FACTUAL）
        > - 复杂处理：拆分成多个子问题分别处理
        > - 更好的方式：检索时考虑多个方面的内容
        """)


def teach_online_step2():
    """在线第2步：查询预处理"""
    st.header("🔧 第2步：查询预处理")

    with st.expander("📚 概念讲解", expanded=True):
        st.markdown("""
        ### 这一步做什么？

        优化用户的原始查询，提升检索效果。

        ### 预处理方法

        | 方法 | 做法 | 示例 | 需要LLM |
        |------|------|------|---------|
        | **关键词提取** | 去除停用词 | "什么是RAG" → ["RAG"] | ❌ |
        | **查询改写** | 口语→书面 | "RAG咋用" → "如何使用RAG" | ✅ |
        | **查询扩展** | 生成变体 | 1个问题→3个问题 | ✅ |

        ### 为什么需要预处理？

        ```
        用户问: "RAG这玩意儿到底咋回事"

        直接检索：可能匹配不到（口语化表达）

        预处理后:
        - 关键词: ["RAG"]
        - 改写: "RAG是什么，它的工作原理是什么"
        - 扩展: ["RAG技术介绍", "RAG的定义", "检索增强生成"]

        检索效果：大大提升！
        ```
        """)

    # 选择演示方法
    demo_method = st.selectbox(
        "选择演示内容",
        [
            "1. 关键词提取",
            "2. 查询改写",
            "3. 查询扩展 (Multi-Query)",
            "4. 完整预处理流程",
            "5. 停用词列表",
        ]
    )

    st.markdown("---")

    from src.online.query_processor import QueryProcessor
    from src.models import Intent

    if demo_method == "1. 关键词提取":
        st.subheader("🔑 关键词提取")

        st.markdown("""
        **原理**: 去除停用词，保留有意义的关键词

        停用词示例：的、了、是、什么、如何、请问...
        """)

        query = st.text_input("输入问题", "请问什么是RAG技术，它有什么优势？")

        if st.button("🔑 提取关键词"):
            processor = QueryProcessor(use_llm=False)
            keywords = processor._extract_keywords(query)

            st.markdown("### 处理过程")

            # 分词展示
            import re
            tokens = re.findall(r'[\u4e00-\u9fff]+|[a-zA-Z]+', query)

            st.markdown("**1. 分词结果**")
            token_html = " ".join([f'<span style="background-color: #e3f2fd; padding: 3px 8px; margin: 2px; border-radius: 5px;">{t}</span>' for t in tokens])
            st.markdown(token_html, unsafe_allow_html=True)

            st.markdown("**2. 过滤停用词**")
            filtered = [t for t in tokens if t.lower() not in processor._stop_words and len(t) > 1]
            filter_html = " ".join([
                f'<span style="background-color: {"#c8e6c9" if t in filtered else "#ffcdd2"}; padding: 3px 8px; margin: 2px; border-radius: 5px; {"" if t in filtered else "text-decoration: line-through;"}">{t}</span>'
                for t in tokens
            ])
            st.markdown(filter_html, unsafe_allow_html=True)

            st.markdown("**3. 最终关键词**")
            keyword_html = " ".join([f'<span style="background-color: #a5d6a7; padding: 5px 12px; margin: 3px; border-radius: 15px; font-weight: bold;">{k}</span>' for k in keywords])
            st.markdown(keyword_html, unsafe_allow_html=True)

            st.info(f"提取了 {len(keywords)} 个关键词，将用于 BM25 检索")

    elif demo_method == "2. 查询改写":
        st.subheader("✏️ 查询改写")

        st.markdown("""
        **原理**: 用 LLM 把口语化、模糊的查询改写为更精确的形式

        改写目标：
        - 口语 → 书面语
        - 模糊 → 具体
        - 错别字修正
        """)

        query = st.text_input("输入口语化问题", "RAG这玩意儿咋用啊，好使不")

        intent = st.selectbox("选择意图类型", ["factual", "comparison", "how_to", "summary"])
        intent_map = {
            "factual": Intent.FACTUAL,
            "comparison": Intent.COMPARISON,
            "how_to": Intent.HOW_TO,
            "summary": Intent.SUMMARY,
        }

        # 显示 Prompt
        processor = QueryProcessor(use_llm=True)
        prompt = processor._build_rewrite_prompt(query, intent_map[intent])

        with st.expander("查看改写 Prompt"):
            st.code(prompt, language=None)

        if st.button("✏️ 改写查询"):
            with st.spinner("LLM 改写中..."):
                rewritten = processor._rewrite_query(query, intent_map[intent])

            col1, col2 = st.columns(2)

            with col1:
                st.markdown("### 原始查询")
                st.warning(query)

            with col2:
                st.markdown("### 改写后")
                st.success(rewritten if rewritten else "改写失败")

            st.markdown("### 💡 改写效果分析")
            st.markdown(f"""
            - 原查询长度: {len(query)} 字
            - 改写后长度: {len(rewritten) if rewritten else 0} 字
            - 改写方向: 更加书面化、具体化
            """)

    elif demo_method == "3. 查询扩展 (Multi-Query)":
        st.subheader("📝 查询扩展 (Multi-Query)")

        st.markdown("""
        **原理**: 生成多个语义相似但表述不同的查询变体

        为什么要扩展？
        - 用户表述和文档表述可能不同
        - 多个查询覆盖更多可能的匹配
        - 提高召回率（但可能引入噪音）
        """)

        query = st.text_input("输入原始问题", "什么是RAG")

        # 显示 Prompt
        processor = QueryProcessor(use_llm=True)
        prompt = processor._build_expansion_prompt(query)

        with st.expander("查看扩展 Prompt"):
            st.code(prompt, language=None)

        if st.button("📝 生成扩展查询"):
            with st.spinner("LLM 生成中..."):
                expanded = processor._expand_query(query, Intent.FACTUAL)

            st.markdown("### 原始查询")
            st.info(query)

            st.markdown("### 扩展查询")
            for i, eq in enumerate(expanded, 1):
                st.success(f"{i}. {eq}")

            if expanded:
                st.markdown("### 💡 Multi-Query 检索策略")
                st.markdown(f"""
                接下来会用 **{len(expanded) + 1}** 个查询分别检索：
                1. 原始查询（权重 1.0）
                2-{len(expanded)+1}. 扩展查询（权重 0.5）

                然后融合结果，取并集并重新排序
                """)

    elif demo_method == "4. 完整预处理流程":
        st.subheader("🔄 完整预处理流程")

        query = st.text_input("输入问题", "RAG到底是个什么东西，好用不")

        col1, col2 = st.columns(2)
        with col1:
            use_rewrite = st.checkbox("启用查询改写", value=True)
        with col2:
            use_expand = st.checkbox("启用查询扩展", value=True)

        if st.button("🔄 执行完整预处理", type="primary"):
            processor = QueryProcessor(use_llm=True)

            with st.spinner("处理中..."):
                result = processor.process(
                    query,
                    Intent.FACTUAL,
                    expand=use_expand,
                    rewrite=use_rewrite,
                )

            st.markdown("### 📋 预处理结果")

            st.markdown("**原始查询**")
            st.code(result.original_query)

            st.markdown("**提取的关键词**")
            if result.keywords:
                keyword_html = " ".join([f'<span style="background-color: #e1f5fe; padding: 3px 8px; margin: 2px; border-radius: 10px;">{k}</span>' for k in result.keywords])
                st.markdown(keyword_html, unsafe_allow_html=True)
            else:
                st.write("无")

            if use_rewrite:
                st.markdown("**改写后的查询**")
                st.success(result.rewritten_query if result.rewritten_query else "未改写")

            if use_expand:
                st.markdown("**扩展查询**")
                if result.expanded_queries:
                    for i, eq in enumerate(result.expanded_queries, 1):
                        st.info(f"{i}. {eq}")
                else:
                    st.write("无扩展")

            # 保存到 session
            st.session_state["processed_query"] = result
            st.session_state["current_query"] = query

    elif demo_method == "5. 停用词列表":
        st.subheader("📖 停用词列表")

        processor = QueryProcessor(use_llm=False)

        st.markdown("### 中文停用词")
        cn_stops = [w for w in processor._stop_words if '\u4e00' <= w[0] <= '\u9fff']
        cn_html = " ".join([f'<span style="background-color: #ffcdd2; padding: 3px 8px; margin: 2px; border-radius: 10px;">{w}</span>' for w in cn_stops])
        st.markdown(cn_html, unsafe_allow_html=True)

        st.markdown("### 英文停用词")
        en_stops = [w for w in processor._stop_words if w[0].isalpha() and not ('\u4e00' <= w[0] <= '\u9fff')]
        en_html = " ".join([f'<span style="background-color: #ffcdd2; padding: 3px 8px; margin: 2px; border-radius: 10px;">{w}</span>' for w in en_stops])
        st.markdown(en_html, unsafe_allow_html=True)

        st.markdown("---")
        st.markdown("### 💡 停用词的作用")
        st.markdown("""
        - 这些词出现频率高但信息量低
        - 保留它们会干扰检索结果
        - 去除后能更精准匹配核心内容
        """)

    with st.expander("💡 思考题与答案"):
        st.markdown("""
        **1. 查询扩展（Multi-Query）有什么好处和风险？**

        > **答案**:
        >
        > **好处**:
        > - 提高召回率：一个问题的多种表述都能匹配
        > - 覆盖更全面："RAG是什么" + "RAG的定义" + "RAG的原理"
        >
        > **风险**:
        > - 引入噪音：扩展的查询可能偏离原意
        > - 增加延迟：需要多次检索和融合
        > - 成本增加：需要调用 LLM 生成扩展查询

        **2. 为什么要提取关键词？直接用原始查询不行吗？**

        > **答案**:
        > - **去除噪音**：停用词（的、了、是）对检索无帮助
        > - **聚焦核心**：关键词才是用户真正关心的内容
        > - **用于 BM25**：关键词检索需要精确的词匹配
        > - **调试友好**：知道系统在搜什么，方便排查问题

        **3. 查询改写可能会出什么问题？**

        > **答案**:
        > - **丢失信息**：改写可能丢掉用户的特定需求
        > - **偏离原意**："便宜的手机" 改成 "手机推荐" 就丢了"便宜"
        > - **引入错误**：LLM 理解错误导致改写偏差
        > - 解决方案：同时使用原始查询和改写后的查询
        """)


def teach_online_step3():
    """在线第3步：检索召回"""
    st.header("🔎 第3步：检索召回")

    with st.expander("📚 概念讲解", expanded=True):
        st.markdown("""
        ### 这一步做什么？

        从索引中找出与问题最相关的文档块。

        ### 检索策略

        | 策略 | 原理 | 优点 | 缺点 |
        |------|------|------|------|
        | **向量检索** | 语义相似度 | 理解同义词 | 专业术语可能不准 |
        | **BM25检索** | 关键词匹配 | 精确匹配 | 不理解语义 |
        | **混合检索** | 两者结合 | 效果最好 | 需要融合策略 |

        ### 混合检索 - RRF 融合

        ```
        RRF分数 = Σ 1/(k + rank)

        例：文档A 在向量检索排第1，BM25排第3
            RRF = 1/(60+1) + 1/(60+3) = 0.0164 + 0.0159 = 0.0323

        k=60 是经验值，平衡两种检索的贡献
        ```
        """)

    # 选择演示方法
    demo_method = st.selectbox(
        "选择演示内容",
        [
            "1. 向量检索演示",
            "2. BM25检索演示",
            "3. 混合检索演示",
            "4. 三种策略对比",
            "5. RRF融合可视化",
            "6. 调整检索权重",
        ]
    )

    st.markdown("---")

    # 检查索引
    from config.settings import FAISS_INDEX_PATH
    if not FAISS_INDEX_PATH.exists():
        st.warning("⚠️ 索引未构建，请先完成「离线阶段」")
        return

    from src.offline.embedding import EmbeddingService
    from src.offline.indexer import VectorIndexer
    from src.online.retriever import HybridRetriever
    from src.models import ProcessedQuery, Intent

    # 加载索引
    @st.cache_resource
    def load_retriever():
        indexer = VectorIndexer()
        indexer.load()
        embedding_service = EmbeddingService()
        return HybridRetriever(indexer, embedding_service)

    retriever = load_retriever()

    if demo_method == "1. 向量检索演示":
        st.subheader("🧮 向量检索演示")

        st.markdown("""
        **原理**: 把查询转为向量，在向量空间中找最近的文档

        优点：理解语义，"AI"能匹配"人工智能"
        缺点：专业术语可能匹配不准
        """)

        query = st.text_input("输入查询", "人工智能技术的优势")
        top_k = st.slider("召回数量", 1, 10, 5)

        if st.button("🧮 向量检索"):
            processed_query = ProcessedQuery(original_query=query, intent=Intent.FACTUAL)

            with st.spinner("向量化并检索中..."):
                results = retriever._vector_retrieve(processed_query, top_k)

            st.success(f"召回 {len(results)} 个文档")

            st.markdown("### 检索过程")
            st.code(f"""
1. 查询文本: "{query}"
2. 调用 Embedding API 转为 1024 维向量
3. 在 FAISS 索引中搜索最近的 {top_k} 个向量
4. 返回对应的文档块
            """)

            st.markdown("### 📋 检索结果")
            for i, chunk in enumerate(results):
                with st.expander(f"结果 {i+1} | 相似度: {chunk.score:.4f}"):
                    st.code(chunk.text[:500] if len(chunk.text) > 500 else chunk.text)

            st.session_state["vector_results"] = results

    elif demo_method == "2. BM25检索演示":
        st.subheader("📝 BM25 检索演示")

        st.markdown("""
        **原理**: 基于词频的关键词匹配算法

        ```
        BM25 分数 = Σ IDF(q) × (f(q,D) × (k1+1)) / (f(q,D) + k1 × (1-b+b×|D|/avgdl))

        - IDF: 逆文档频率（词的稀有度）
        - f(q,D): 词在文档中的频率
        - k1, b: 调节参数
        ```

        优点：精确匹配专业术语
        缺点：不理解语义同义词
        """)

        query = st.text_input("输入查询", "FAISS 向量数据库")
        top_k = st.slider("召回数量", 1, 10, 5, key="bm25_k")

        if st.button("📝 BM25 检索"):
            processed_query = ProcessedQuery(original_query=query, intent=Intent.FACTUAL)

            with st.spinner("BM25 检索中..."):
                results = retriever._bm25_retrieve(processed_query, top_k)

            st.success(f"召回 {len(results)} 个文档")

            st.markdown("### 检索过程")
            st.code(f"""
1. 查询文本: "{query}"
2. 分词: {query.split()}
3. 计算每个词的 BM25 分数
4. 汇总得分，返回 top-{top_k}
            """)

            st.markdown("### 📋 检索结果")
            for i, chunk in enumerate(results):
                with st.expander(f"结果 {i+1} | BM25分数: {chunk.score:.4f}"):
                    st.code(chunk.text[:500] if len(chunk.text) > 500 else chunk.text)

            st.session_state["bm25_results"] = results

    elif demo_method == "3. 混合检索演示":
        st.subheader("🔀 混合检索演示")

        st.markdown("""
        **原理**: 结合向量检索和BM25，用RRF融合分数

        流程：
        1. 分别执行向量检索和BM25检索
        2. 用 RRF 公式融合两个排名
        3. 返回综合排名最高的结果
        """)

        query = st.text_input("输入查询", "RAG的优势是什么")
        top_k = st.slider("召回数量", 1, 10, 5, key="hybrid_k")

        if st.button("🔀 混合检索"):
            processed_query = ProcessedQuery(original_query=query, intent=Intent.FACTUAL)

            with st.spinner("混合检索中..."):
                results = retriever._hybrid_retrieve(processed_query, top_k)

            st.success(f"召回 {len(results)} 个文档")

            st.markdown("### 📋 检索结果")
            for i, chunk in enumerate(results):
                with st.expander(f"结果 {i+1} | RRF分数: {chunk.score:.4f}"):
                    st.code(chunk.text[:500] if len(chunk.text) > 500 else chunk.text)

            st.session_state["retrieved_chunks"] = results
            st.session_state["current_query"] = query

    elif demo_method == "4. 三种策略对比":
        st.subheader("📊 三种检索策略对比")

        query = st.text_input("输入查询", "检索增强生成的工作原理")
        top_k = st.slider("召回数量", 1, 10, 5, key="compare_k")

        if st.button("📊 对比三种策略"):
            processed_query = ProcessedQuery(original_query=query, intent=Intent.FACTUAL)

            col1, col2, col3 = st.columns(3)

            with col1:
                st.markdown("### 向量检索")
                with st.spinner("检索中..."):
                    vector_results = retriever._vector_retrieve(processed_query, top_k)
                for i, r in enumerate(vector_results[:3]):
                    st.markdown(f"**{i+1}.** 分数: {r.score:.4f}")
                    st.code(r.text[:100] + "...")

            with col2:
                st.markdown("### BM25检索")
                with st.spinner("检索中..."):
                    bm25_results = retriever._bm25_retrieve(processed_query, top_k)
                for i, r in enumerate(bm25_results[:3]):
                    st.markdown(f"**{i+1}.** 分数: {r.score:.4f}")
                    st.code(r.text[:100] + "...")

            with col3:
                st.markdown("### 混合检索")
                with st.spinner("检索中..."):
                    hybrid_results = retriever._hybrid_retrieve(processed_query, top_k)
                for i, r in enumerate(hybrid_results[:3]):
                    st.markdown(f"**{i+1}.** 分数: {r.score:.4f}")
                    st.code(r.text[:100] + "...")

            # 分析重叠
            st.markdown("---")
            st.markdown("### 📈 结果重叠分析")

            vector_ids = {r.chunk_id for r in vector_results}
            bm25_ids = {r.chunk_id for r in bm25_results}
            hybrid_ids = {r.chunk_id for r in hybrid_results}

            overlap_vb = len(vector_ids & bm25_ids)
            overlap_vh = len(vector_ids & hybrid_ids)
            overlap_bh = len(bm25_ids & hybrid_ids)

            st.markdown(f"""
            - 向量 ∩ BM25: **{overlap_vb}** 个文档
            - 向量 ∩ 混合: **{overlap_vh}** 个文档
            - BM25 ∩ 混合: **{overlap_bh}** 个文档
            """)

            st.session_state["retrieved_chunks"] = hybrid_results
            st.session_state["current_query"] = query

    elif demo_method == "5. RRF融合可视化":
        st.subheader("🔢 RRF 融合可视化")

        st.markdown("""
        **RRF (Reciprocal Rank Fusion) 公式**:

        ```
        RRF_score = Σ weight_i / (k + rank_i)
        ```

        - k=60 是平滑参数
        - 排名越靠前，贡献越大
        - 多个来源的分数累加
        """)

        query = st.text_input("输入查询", "RAG技术")

        if st.button("🔢 查看RRF融合过程"):
            processed_query = ProcessedQuery(original_query=query, intent=Intent.FACTUAL)

            with st.spinner("检索中..."):
                vector_results = retriever._vector_retrieve(processed_query, 5)
                bm25_results = retriever._bm25_retrieve(processed_query, 5)

            st.markdown("### 向量检索排名")
            for i, r in enumerate(vector_results, 1):
                rrf = 0.7 / (60 + i)
                st.markdown(f"排名 {i}: RRF贡献 = 0.7 / (60 + {i}) = **{rrf:.6f}**")

            st.markdown("### BM25检索排名")
            for i, r in enumerate(bm25_results, 1):
                rrf = 0.3 / (60 + i)
                st.markdown(f"排名 {i}: RRF贡献 = 0.3 / (60 + {i}) = **{rrf:.6f}**")

            st.markdown("### 融合计算示例")
            st.code("""
假设文档A:
- 向量检索排名: 1 → RRF = 0.7/(60+1) = 0.01148
- BM25排名: 3 → RRF = 0.3/(60+3) = 0.00476
- 总分 = 0.01148 + 0.00476 = 0.01624

假设文档B:
- 向量检索排名: 5 → RRF = 0.7/(60+5) = 0.01077
- BM25排名: 1 → RRF = 0.3/(60+1) = 0.00492
- 总分 = 0.01077 + 0.00492 = 0.01569

结论: 文档A综合排名更高
            """)

    elif demo_method == "6. 调整检索权重":
        st.subheader("⚖️ 调整检索权重")

        st.markdown("""
        混合检索中，向量和BM25的权重可以调整：
        - 向量权重高：更重视语义匹配
        - BM25权重高：更重视关键词匹配
        """)

        query = st.text_input("输入查询", "什么是向量数据库")

        col1, col2 = st.columns(2)
        with col1:
            vector_weight = st.slider("向量检索权重", 0.0, 1.0, 0.7, 0.1)
        with col2:
            bm25_weight = st.slider("BM25权重", 0.0, 1.0, 0.3, 0.1)

        top_k = st.slider("召回数量", 1, 10, 5, key="weight_k")

        if st.button("⚖️ 使用自定义权重检索"):
            # 创建自定义权重的检索器
            indexer = VectorIndexer()
            indexer.load()
            embedding_service = EmbeddingService()
            custom_retriever = HybridRetriever(
                indexer, embedding_service,
                vector_weight=vector_weight,
                bm25_weight=bm25_weight
            )

            processed_query = ProcessedQuery(original_query=query, intent=Intent.FACTUAL)

            with st.spinner("检索中..."):
                results = custom_retriever._hybrid_retrieve(processed_query, top_k)

            st.success(f"使用权重 向量:{vector_weight} / BM25:{bm25_weight} 召回 {len(results)} 个文档")

            for i, r in enumerate(results):
                with st.expander(f"结果 {i+1} | RRF分数: {r.score:.4f}"):
                    st.code(r.text[:500] if len(r.text) > 500 else r.text)

            st.session_state["retrieved_chunks"] = results
            st.session_state["current_query"] = query

    with st.expander("💡 思考题与答案"):
        st.markdown("""
        **1. top_k 应该设多大？设太大或太小有什么影响？**

        > **答案**:
        >
        > | top_k | 优点 | 缺点 |
        > |-------|------|------|
        > | 太小 (如 3) | 精度高、速度快 | 可能漏掉相关内容 |
        > | 太大 (如 100) | 召回更全面 | 噪音多、重排慢 |
        >
        > **推荐**：召回 10-20 个，重排后保留 3-5 个
        > 原则：宁可多召回一些，让重排序来筛选

        **2. 向量检索和 BM25 各自擅长什么场景？**

        > **答案**:
        >
        > **向量检索擅长**:
        > - 同义词匹配："计算机" 匹配 "电脑"
        > - 语义理解："如何学习编程" 匹配 "编程入门教程"
        > - 模糊表达：用户不知道准确术语时
        >
        > **BM25 擅长**:
        > - 专业术语："CUDA" 必须精确匹配
        > - 代码/命令：`pip install` 需要完全一致
        > - 名称/ID：产品型号、错误代码

        **3. RRF 融合中，k=60 是怎么来的？可以改吗？**

        > **答案**:
        > - k=60 是**经验值**，来自论文实验
        > - 作用：平滑排名差异，避免第1名权重过大
        > - **可以调整**：
        >   - k 越大：排名差异影响越小
        >   - k 越小：排名靠前的权重越大
        > - 实际应用中，40-60 通常都可以
        """)


def teach_online_step4():
    """在线第4步：重排序"""
    st.header("📊 第4步：重排序")

    with st.expander("📚 概念讲解", expanded=True):
        st.markdown("""
        ### 这一步做什么？

        对召回的结果进行**精排**，把最相关的排在最前面。

        ### 为什么需要两阶段？

        ```
        阶段1 - 召回（粗排）：
        - 用 Bi-Encoder：Query 和 Doc 分别编码
        - 速度快：可以处理百万级文档
        - 精度一般：只看向量相似度

        阶段2 - 重排（精排）：
        - 用 Cross-Encoder：Query 和 Doc 一起输入
        - 速度慢：只能处理几十个文档
        - 精度高：深度理解 Query-Doc 关系
        ```

        ### Bi-Encoder vs Cross-Encoder

        | 对比 | Bi-Encoder | Cross-Encoder |
        |------|------------|---------------|
        | 输入 | 分别编码 | 拼接输入 |
        | 速度 | 快 | 慢10-100倍 |
        | 精度 | 一般 | 高 |
        | 用途 | 召回 | 重排 |
        """)

    # 选择演示方法
    demo_method = st.selectbox(
        "选择演示内容",
        [
            "1. 重排序基础演示",
            "2. 重排前后对比分析",
            "3. Cross-Encoder 原理",
            "4. 不同 top_n 效果对比",
            "5. 单对文档相关性打分",
        ]
    )

    st.markdown("---")

    chunks = st.session_state.get("retrieved_chunks", [])
    query = st.session_state.get("current_query", "什么是RAG")

    if not chunks and demo_method != "5. 单对文档相关性打分":
        st.warning("请先完成第3步（检索召回）获取候选文档")
        st.info("或者去「检索召回」步骤执行一次检索")
        return

    from src.online.reranker import Reranker

    if demo_method == "1. 重排序基础演示":
        st.subheader("📊 重排序基础演示")

        st.markdown(f"### 当前查询: `{query}`")
        st.markdown(f"### 召回了 {len(chunks)} 个文档")

        top_n = st.slider("重排后保留数量", 1, len(chunks), min(3, len(chunks)))

        if st.button("📊 执行重排序", type="primary"):
            with st.spinner("重排序中（首次加载模型可能较慢）..."):
                reranker = Reranker()
                reranked = reranker.rerank(query, chunks, top_n=top_n)

            st.success("✅ 重排序完成！")

            st.markdown("### 重排后结果")
            for i, chunk in enumerate(reranked):
                with st.expander(f"排名 {i+1} | Cross-Encoder分数: {chunk.score:.4f}"):
                    st.code(chunk.text[:500] if len(chunk.text) > 500 else chunk.text)

            st.session_state["reranked_chunks"] = reranked

    elif demo_method == "2. 重排前后对比分析":
        st.subheader("📈 重排前后对比分析")

        st.markdown(f"查询: **{query}**")

        top_n = st.slider("对比数量", 1, min(5, len(chunks)), min(3, len(chunks)))

        if st.button("📈 执行对比"):
            with st.spinner("重排序中..."):
                reranker = Reranker()
                reranked = reranker.rerank(query, chunks, top_n=top_n)

            col1, col2 = st.columns(2)

            with col1:
                st.markdown("### 🔵 重排前（召回顺序）")
                for i, chunk in enumerate(chunks[:top_n]):
                    st.markdown(f"**{i+1}.** 召回分数: `{chunk.score:.4f}`")
                    st.code(chunk.text[:150] + "...")

            with col2:
                st.markdown("### 🟢 重排后（精排顺序）")
                for i, chunk in enumerate(reranked):
                    st.markdown(f"**{i+1}.** 重排分数: `{chunk.score:.4f}`")
                    st.code(chunk.text[:150] + "...")

            # 分析排名变化
            st.markdown("---")
            st.markdown("### 📊 排名变化分析")

            before_ids = [c.chunk_id for c in chunks[:top_n]]
            after_ids = [c.chunk_id for c in reranked]

            changes = []
            for i, chunk_id in enumerate(after_ids):
                if chunk_id in before_ids:
                    before_rank = before_ids.index(chunk_id) + 1
                    after_rank = i + 1
                    change = before_rank - after_rank
                    changes.append(f"文档{after_rank}: {before_rank}→{after_rank} ({'+' if change > 0 else ''}{change})")

            for c in changes:
                st.markdown(f"- {c}")

            st.session_state["reranked_chunks"] = reranked

    elif demo_method == "3. Cross-Encoder 原理":
        st.subheader("🧠 Cross-Encoder 工作原理")

        st.markdown("""
        ### Bi-Encoder vs Cross-Encoder

        ```
        Bi-Encoder (召回阶段):
        ┌─────────┐      ┌─────────┐
        │  Query  │      │   Doc   │
        └────┬────┘      └────┬────┘
             │                 │
             ▼                 ▼
        ┌─────────┐      ┌─────────┐
        │ Encoder │      │ Encoder │  (分别编码)
        └────┬────┘      └────┬────┘
             │                 │
             ▼                 ▼
          向量A              向量B
             │                 │
             └──────┬──────────┘
                    ▼
              相似度计算 (余弦/内积)

        Cross-Encoder (重排阶段):
        ┌─────────────────────────┐
        │   [CLS] Query [SEP] Doc │  (拼接输入)
        └───────────┬─────────────┘
                    │
                    ▼
        ┌─────────────────────────┐
        │    Transformer 模型     │
        └───────────┬─────────────┘
                    │
                    ▼
              相关性分数 (直接输出)
        ```
        """)

        st.markdown("### 为什么 Cross-Encoder 更准确？")
        st.markdown("""
        - **Bi-Encoder**: Query 和 Doc 独立编码，无法捕捉交互信息
        - **Cross-Encoder**: Query 和 Doc 在模型内部交互，能捕捉细微的语义关联

        举例:
        - Query: "苹果多少钱"
        - Doc1: "iPhone 15 售价 5999 元" (关于苹果公司)
        - Doc2: "红富士苹果每斤 5 元" (关于水果)

        Bi-Encoder 可能都给高分（都有"苹果"）
        Cross-Encoder 能理解上下文，给 Doc2 更高分
        """)

    elif demo_method == "4. 不同 top_n 效果对比":
        st.subheader("🔢 不同 top_n 效果对比")

        st.markdown(f"查询: **{query}**")

        if st.button("🔢 对比不同 top_n"):
            with st.spinner("重排序中..."):
                reranker = Reranker()

                results = {}
                for n in [1, 3, 5]:
                    if n <= len(chunks):
                        reranked = reranker.rerank(query, chunks, top_n=n)
                        results[n] = reranked

            for n, reranked in results.items():
                st.markdown(f"### top_n = {n}")
                cols = st.columns(n)
                for i, (col, chunk) in enumerate(zip(cols, reranked)):
                    with col:
                        st.markdown(f"**#{i+1}**")
                        st.caption(f"分数: {chunk.score:.3f}")
                        st.code(chunk.text[:80] + "...")
                st.markdown("---")

    elif demo_method == "5. 单对文档相关性打分":
        st.subheader("🎯 Query-Document 相关性打分")

        st.markdown("测试 Cross-Encoder 对单个 Query-Doc 对的打分")

        test_query = st.text_input("输入查询", "什么是向量数据库")

        test_doc = st.text_area("输入文档内容", """向量数据库是专门用于存储和检索高维向量的数据库系统。
它可以高效地进行相似性搜索，是 RAG 系统的核心组件之一。
常见的向量数据库包括 FAISS、Milvus、Pinecone 等。""", height=150)

        if st.button("🎯 计算相关性分数"):
            from src.models import RetrievedChunk

            test_chunk = RetrievedChunk(
                chunk_id="test",
                text=test_doc,
                score=0,
                source="manual",
                metadata={},
            )

            with st.spinner("计算中..."):
                reranker = Reranker()
                reranked = reranker.rerank(test_query, [test_chunk], top_n=1)

            score = reranked[0].score if reranked else 0

            st.markdown("### 相关性分数")
            st.metric("Cross-Encoder 分数", f"{score:.4f}")

            # 解释分数
            if score > 0.8:
                st.success("高度相关 ✓")
            elif score > 0.5:
                st.info("中度相关")
            elif score > 0.2:
                st.warning("低度相关")
            else:
                st.error("几乎不相关")

            st.markdown("### 💡 分数解读")
            st.markdown("""
            - **> 0.8**: 非常相关，应该作为主要参考
            - **0.5-0.8**: 有一定相关性，可以作为补充
            - **0.2-0.5**: 相关性较低，可能引入噪音
            - **< 0.2**: 几乎不相关，应该过滤掉
            """)

    with st.expander("💡 思考题与答案"):
        st.markdown("""
        **1. 为什么要两阶段检索（召回+重排），而不是直接用 Cross-Encoder？**

        > **答案**:
        > - **速度问题**：Cross-Encoder 需要把 Query 和每个 Doc 拼接后输入模型
        > - 100万文档 × 每次推理 0.01秒 = 10000秒 = 2.7小时 ❌
        > - **两阶段策略**：
        >   - 召回：快速筛选 top-100（毫秒级）
        >   - 重排：精排 top-100 → top-5（秒级）
        > - 总耗时从小时级降到秒级，精度几乎不损失

        **2. 重排序模型是怎么训练的？**

        > **答案**:
        > - **训练数据**：(Query, Doc, 相关性标签) 三元组
        > - **正样本**：用户点击过的搜索结果
        > - **负样本**：用户没有点击的结果，或随机采样
        > - **训练目标**：让相关的 Query-Doc 对得分高，不相关的得分低
        > - BGE-Reranker 在中文语料上微调，所以中文效果好

        **3. 如果召回阶段漏掉了最相关的文档，重排序能救回来吗？**

        > **答案**:
        > - **不能！** 这是两阶段检索的核心缺陷
        > - 重排序只能对召回的结果重新排序，不能凭空创造
        > - 所以召回阶段很重要：**宁可多召回，不能漏召回**
        > - 解决方案：
        >   - 增大 top_k
        >   - 使用混合检索提高召回率
        >   - 使用 Multi-Query 增加匹配机会
        """)


def teach_online_step5():
    """在线第5步：答案生成"""
    st.header("✨ 第5步：答案生成")

    with st.expander("📚 概念讲解", expanded=True):
        st.markdown("""
        ### 这一步做什么？

        把检索到的文档作为上下文，让 LLM 生成答案。

        ### Prompt 设计原则

        1. **明确角色**: "你是一个专业的问答助手"
        2. **提供上下文**: 把检索结果放进去
        3. **设定约束**: "只根据资料回答，不要编造"
        4. **要求引用**: "请标注信息来源 [1][2]"

        ### 关键参数

        | 参数 | 作用 | RAG推荐值 |
        |------|------|-----------|
        | temperature | 控制随机性 | 0.1-0.3 |
        | max_tokens | 最大输出长度 | 500-2000 |
        | top_p | 核采样 | 0.9 |
        """)

    # 选择演示方法
    demo_method = st.selectbox(
        "选择演示内容",
        [
            "1. 基础答案生成",
            "2. 查看完整 Prompt",
            "3. Temperature 效果对比",
            "4. 不同 Prompt 模板",
            "5. 无上下文 vs 有上下文",
            "6. 自定义 Prompt 测试",
        ]
    )

    st.markdown("---")

    chunks = st.session_state.get("reranked_chunks", st.session_state.get("retrieved_chunks", []))
    query = st.session_state.get("current_query", "什么是RAG")

    from src.online.generator import AnswerGenerator

    if demo_method == "1. 基础答案生成":
        st.subheader("✨ 基础答案生成")

        if not chunks:
            st.warning("请先完成检索步骤获取上下文文档")
            return

        st.markdown(f"### 问题: `{query}`")
        st.markdown(f"### 上下文: {len(chunks)} 个文档")

        with st.expander("查看上下文文档"):
            for i, chunk in enumerate(chunks):
                st.markdown(f"**[{i+1}]** {chunk.metadata.get('source_file', '未知')}")
                st.code(chunk.text[:300] + "...")

        if st.button("✨ 生成答案", type="primary"):
            with st.spinner("生成中..."):
                generator = AnswerGenerator()
                answer = generator.generate(query, chunks)

            st.success("✅ 生成完成！")

            st.markdown("### 📝 生成的答案")
            st.markdown(answer.answer)

            st.markdown("### 📖 引用来源")
            for i, source in enumerate(answer.sources):
                st.markdown(f"**[{i+1}]** {source.metadata.get('source_file', '未知')}")

    elif demo_method == "2. 查看完整 Prompt":
        st.subheader("📜 查看完整 Prompt")

        if not chunks:
            st.warning("请先完成检索步骤")
            return

        st.markdown("### 系统会发送以下 Prompt 给 LLM")

        generator = AnswerGenerator()
        prompt = generator._build_prompt(query, chunks)

        st.code(prompt, language=None)

        st.markdown("### 💡 Prompt 结构分析")
        st.markdown("""
        1. **角色设定**: 告诉 LLM 它是问答助手
        2. **约束条件**: 只用参考资料，不编造
        3. **输出要求**: 标注引用来源
        4. **参考资料**: 按 [1][2][3] 编号
        5. **用户问题**: 最后放问题
        """)

    elif demo_method == "3. Temperature 效果对比":
        st.subheader("🌡️ Temperature 效果对比")

        st.markdown("""
        **Temperature 控制输出的随机性**:
        - **0.0**: 最确定性，每次输出几乎相同
        - **0.5**: 平衡
        - **1.0+**: 高随机性，输出多样
        """)

        test_query = st.text_input("测试问题", query if query else "什么是RAG")

        if not chunks:
            st.warning("没有检索到的文档，将使用模拟上下文")
            from src.models import RetrievedChunk
            chunks = [RetrievedChunk(
                chunk_id="demo",
                text="RAG（检索增强生成）是一种结合检索和生成的AI技术。它先检索相关文档，再让LLM基于文档生成回答。",
                score=1.0,
                source="demo",
                metadata={"source_file": "demo.md"},
            )]

        if st.button("🌡️ 对比不同 Temperature"):
            import dashscope
            from dashscope import Generation
            from config.settings import DASHSCOPE_API_KEY, DASHSCOPE_LLM_MODEL

            dashscope.api_key = DASHSCOPE_API_KEY

            generator = AnswerGenerator()
            prompt = generator._build_prompt(test_query, chunks)

            results = {}
            temps = [0.0, 0.5, 1.0]

            progress = st.progress(0)
            for i, temp in enumerate(temps):
                with st.spinner(f"Temperature={temp} 生成中..."):
                    response = Generation.call(
                        model=DASHSCOPE_LLM_MODEL,
                        prompt=prompt,
                        temperature=temp,
                        max_tokens=300,
                    )
                    if response.status_code == 200:
                        results[temp] = response.output.text
                    else:
                        results[temp] = "生成失败"
                progress.progress((i + 1) / len(temps))

            for temp, answer in results.items():
                st.markdown(f"### Temperature = {temp}")
                st.info(answer)

            st.markdown("### 💡 观察")
            st.markdown("""
            - **temp=0.0**: 输出稳定，适合事实性问答
            - **temp=0.5**: 稍有变化，更自然
            - **temp=1.0**: 可能偏离主题或添加额外内容
            """)

    elif demo_method == "4. 不同 Prompt 模板":
        st.subheader("📝 不同 Prompt 模板")

        if not chunks:
            st.warning("请先完成检索步骤")
            return

        template = st.selectbox("选择 Prompt 模板", [
            "标准模板（推荐）",
            "简洁模板",
            "严格模板",
            "引用强调模板",
        ])

        templates = {
            "标准模板（推荐）": """你是一个专业的问答助手。请基于提供的参考资料回答问题。

回答要求：
1. 只使用参考资料中的信息，不要编造
2. 如果资料中没有相关信息，请说"根据提供的资料无法回答"
3. 请标注引用来源，如 [1]、[2]

参考资料：
{context}

用户问题：{question}

请回答：""",

            "简洁模板": """根据以下资料回答问题。

资料：
{context}

问题：{question}

回答：""",

            "严格模板": """【重要提示】你必须严格遵守以下规则：
1. 只能使用下方"参考资料"中的信息
2. 不得添加任何资料中没有的信息
3. 如果资料不足以回答，必须说"无法回答"
4. 每个观点都必须标注来源 [1][2]

参考资料：
{context}

用户问题：{question}

你的回答（必须基于资料）：""",

            "引用强调模板": """请根据参考资料回答问题，并在每句话后面标注信息来源。

格式示例：
RAG是一种AI技术[1]。它结合了检索和生成[2]。

参考资料：
{context}

问题：{question}

回答（每句都要标注来源）：""",
        }

        # 显示模板
        selected_template = templates[template]

        context = "\n".join([f"[{i+1}] {c.text[:200]}..." for i, c in enumerate(chunks[:3])])
        filled = selected_template.format(context=context, question=query)

        st.markdown("### 完整 Prompt")
        st.code(filled, language=None)

        if st.button("📝 使用此模板生成"):
            import dashscope
            from dashscope import Generation
            from config.settings import DASHSCOPE_API_KEY, DASHSCOPE_LLM_MODEL

            dashscope.api_key = DASHSCOPE_API_KEY

            # 构建完整 context
            full_context = "\n".join([f"[{i+1}] {c.text}" for i, c in enumerate(chunks)])
            full_prompt = selected_template.format(context=full_context, question=query)

            with st.spinner("生成中..."):
                response = Generation.call(
                    model=DASHSCOPE_LLM_MODEL,
                    prompt=full_prompt,
                    temperature=0.1,
                    max_tokens=500,
                )

            if response.status_code == 200:
                st.markdown("### 生成结果")
                st.success(response.output.text)
            else:
                st.error(f"生成失败: {response.message}")

    elif demo_method == "5. 无上下文 vs 有上下文":
        st.subheader("📊 无上下文 vs 有上下文")

        st.markdown("对比 RAG 和直接问 LLM 的效果")

        test_query = st.text_input("测试问题", "RAG系统有哪些核心组件？")

        if st.button("📊 对比生成"):
            import dashscope
            from dashscope import Generation
            from config.settings import DASHSCOPE_API_KEY, DASHSCOPE_LLM_MODEL

            dashscope.api_key = DASHSCOPE_API_KEY

            col1, col2 = st.columns(2)

            with col1:
                st.markdown("### 直接问 LLM（无上下文）")
                with st.spinner("生成中..."):
                    response1 = Generation.call(
                        model=DASHSCOPE_LLM_MODEL,
                        prompt=f"请回答：{test_query}",
                        temperature=0.1,
                        max_tokens=500,
                    )
                if response1.status_code == 200:
                    st.info(response1.output.text)
                else:
                    st.error("生成失败")

            with col2:
                st.markdown("### RAG（有上下文）")
                if chunks:
                    generator = AnswerGenerator()
                    with st.spinner("生成中..."):
                        answer = generator.generate(test_query, chunks)
                    st.success(answer.answer)
                else:
                    st.warning("没有上下文，请先完成检索")

            st.markdown("---")
            st.markdown("### 💡 对比分析")
            st.markdown("""
            - **无上下文**: LLM 使用预训练知识，可能过时或不准确
            - **有上下文 (RAG)**: LLM 基于检索的文档回答，更准确、可追溯
            - **区别**: RAG 的回答通常更具体，且可以标注来源
            """)

    elif demo_method == "6. 自定义 Prompt 测试":
        st.subheader("🔧 自定义 Prompt 测试")

        st.markdown("编写你自己的 Prompt 模板测试效果")

        custom_prompt = st.text_area(
            "Prompt 模板（用 {context} 和 {question} 作为占位符）",
            """你是RAG领域的专家。请用通俗易懂的语言回答问题。

参考资料：
{context}

问题：{question}

请用3-5句话简洁回答：""",
            height=200,
        )

        test_query = st.text_input("问题", query if query else "什么是RAG")

        if chunks:
            context = "\n".join([f"[{i+1}] {c.text[:300]}" for i, c in enumerate(chunks[:3])])
        else:
            context = "[1] RAG是检索增强生成技术，结合检索和LLM生成。"

        if st.button("🔧 测试 Prompt"):
            try:
                filled = custom_prompt.format(context=context, question=test_query)

                st.markdown("### 完整 Prompt")
                with st.expander("查看"):
                    st.code(filled, language=None)

                import dashscope
                from dashscope import Generation
                from config.settings import DASHSCOPE_API_KEY, DASHSCOPE_LLM_MODEL

                dashscope.api_key = DASHSCOPE_API_KEY

                with st.spinner("生成中..."):
                    response = Generation.call(
                        model=DASHSCOPE_LLM_MODEL,
                        prompt=filled,
                        temperature=0.1,
                        max_tokens=500,
                    )

                if response.status_code == 200:
                    st.markdown("### 生成结果")
                    st.success(response.output.text)
                else:
                    st.error(f"生成失败: {response.message}")

            except KeyError as e:
                st.error(f"Prompt 模板格式错误: {e}")

    with st.expander("💡 思考题与答案"):
        st.markdown("""
        **1. 为什么 RAG 的 Prompt 要强调"只根据资料回答"？**

        > **答案**:
        > - LLM 本身有海量预训练知识，可能会"脱离资料自由发挥"
        > - 这会导致**幻觉**：答案看起来合理但实际是错误的
        > - 强调"只根据资料回答"是在约束 LLM 的行为边界
        > - 配合"如果资料不足请说不知道"，可以大幅减少幻觉

        **2. Temperature 参数对 RAG 有什么影响？**

        > **答案**:
        > - Temperature 控制输出的随机性：
        >   - **0.0**: 最确定性，每次输出相同
        >   - **0.7**: 平衡创造性和稳定性
        >   - **1.0+**: 高随机性，输出多样
        > - RAG 场景建议：
        >   - 事实问答：**0.0-0.3**（需要准确）
        >   - 总结生成：**0.3-0.5**（需要一定组织）
        >   - 创意写作：**0.7+**（需要多样性）
        > - Temperature 过高会导致 LLM 忽略上下文，自由发挥

        **3. 引用标注 [1][2] 是怎么实现的？**

        > **答案**:
        > - **方法1：Prompt 要求**（简单但不可靠）
        >   - 在 Prompt 中要求"请标注引用来源 [1][2]"
        >   - LLM 可能不按要求标注，或标注错误
        > - **方法2：后处理匹配**（更可靠）
        >   - LLM 生成答案后，检查答案中的句子
        >   - 用文本匹配找到最相似的来源文档
        >   - 自动添加引用标注
        > - **方法3：结构化输出**（最可靠）
        >   - 要求 LLM 输出 JSON 格式
        >   - 每个句子带上来源 ID
        >   - 解析 JSON 后渲染

        **4. 如果检索的文档不包含答案，LLM 会怎样？**

        > **答案**:
        > - **没有约束时**：LLM 会用自己的知识回答（可能错误）
        > - **有约束时**：LLM 会说"资料中没有相关信息"
        > - 这就是为什么 Prompt 要包含：
        >   - "如果资料中没有相关信息，请明确说明"
        >   - "不要编造信息"
        > - 诚实说"不知道"比胡说八道更有价值

        **5. 为什么有时候 RAG 的答案不如直接问 LLM？**

        > **答案**:
        > - 可能的原因：
        >   - **检索失败**：召回的文档不相关
        >   - **文档质量差**：知识库本身有错误
        >   - **Prompt 设计问题**：约束过强，LLM 无法发挥
        >   - **上下文过长**：太多文档干扰 LLM
        > - 解决方案：
        >   - 提高检索质量（混合检索、重排序）
        >   - 清洗知识库
        >   - 调整 Prompt，平衡约束和灵活性
        >   - 控制上下文长度（通常 3-5 个文档最佳）
        """)


def show_full_demo():
    """完整演示"""
    st.title("🎯 完整 RAG 演示")
    
    st.markdown("""
    在这里，你可以体验完整的 RAG 流程，观察每一步的输入输出。
    """)
    
    # 检查索引
    from config.settings import FAISS_INDEX_PATH
    if not FAISS_INDEX_PATH.exists():
        st.warning("⚠️ 索引未构建，请先完成「离线阶段」")
        return
    
    query = st.text_input("💬 输入你的问题", "什么是RAG？它有什么优势？")
    
    show_details = st.checkbox("显示详细过程", value=True)
    
    if st.button("🚀 运行完整 RAG 流程", type="primary"):
        from src.pipeline.online_pipeline import OnlinePipeline
        
        pipeline = OnlinePipeline(
            use_llm_intent=False,
            use_llm_query=False,
            use_reranker=True,
        )
        
        if show_details:
            # 详细模式
            st.markdown("---")
            
            # 步骤1
            st.markdown("### 1️⃣ 意图分类")
            intent = pipeline.intent_classifier.classify(query)
            st.info(f"意图: **{intent.value}**")
            
            # 步骤2
            st.markdown("### 2️⃣ 查询预处理")
            processed = pipeline.query_processor.process(query, intent, expand=False, rewrite=False)
            st.info(f"关键词: **{processed.keywords}**")
            
            # 步骤3
            st.markdown("### 3️⃣ 检索召回")
            with st.spinner("检索中..."):
                chunks = pipeline.retriever.retrieve(processed, top_k=10, strategy="hybrid")
            st.info(f"召回: **{len(chunks)} 个文档**")
            
            with st.expander("查看召回结果"):
                for i, c in enumerate(chunks[:5]):
                    st.markdown(f"**{i+1}.** [分数: {c.score:.4f}] {c.text[:100]}...")
            
            # 步骤4
            st.markdown("### 4️⃣ 重排序")
            with st.spinner("重排序中..."):
                reranked = pipeline.reranker.rerank(query, chunks, top_n=3)
            st.info(f"重排后保留: **{len(reranked)} 个文档**")
            
            # 步骤5
            st.markdown("### 5️⃣ 生成答案")
            with st.spinner("生成中..."):
                answer = pipeline.generator.generate(query, reranked)
            
            st.markdown("---")
            st.markdown("## 📝 最终答案")
            st.markdown(answer.answer)
            
            with st.expander("📖 参考来源"):
                for i, source in enumerate(answer.sources):
                    st.markdown(f"**[{i+1}]** {source.metadata.get('source_file', '未知')}")
                    st.code(source.text[:200] + "...")
        
        else:
            # 简洁模式
            with st.spinner("处理中..."):
                answer = pipeline.query(query)
            
            st.markdown("## 📝 答案")
            st.markdown(answer.answer)


if __name__ == "__main__":
    main()
