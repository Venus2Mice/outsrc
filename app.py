import streamlit as st
import os
import shutil
from src.core.config import Config
from src.infrastructure.services import (
    UniversalLoader, 
    LangChainSplitter, 
    FAISSVectorStore, 
    OllamaLLM, 
    EmbeddingManager,
    CrossEncoderReRanker
)
from src.services.rag_engine import RAGEngine

# --- Khởi tạo cấu hình ---
Config.ensure_dirs()
st.set_page_config(page_title="SmartDoc AI", layout="wide")

# --- CSS Custom ---
st.markdown("""
<style>
    /* Clean Light Theme */
    .stApp { background-color: #F9FAFB; }
    .stSidebar { background-color: #F3F4F6 !important; }
    
    .response-box { 
        background-color: #EFF6FF; 
        padding: 24px; 
        border-radius: 12px; 
        border-left: 4px solid #3B82F6; 
        margin-top: 10px; 
        margin-bottom: 20px;
        color: #1F2937;
        font-size: 15px;
        line-height: 1.6;
    }
    .response-title {
        color: #6B7280;
        font-size: 13px;
        font-weight: 600;
        margin-bottom: 12px;
    }
    .user-question {
        font-size: 16px;
        font-weight: 600;
        color: #111827;
        margin-top: 20px;
        margin-bottom: 10px;
    }
    .source-box { 
        background-color: #FFFFFF; 
        padding: 12px; 
        border: 1px solid #E5E7EB; 
        border-radius: 8px; 
        margin-top: 8px; 
        font-size: 0.85em; 
        color: #4B5563;
    }
    .log-entry { color: #9CA3AF; font-size: 0.8em; font-style: italic; margin-left: 10px; }
</style>
""", unsafe_allow_html=True)

# --- Khởi tạo các thành phần RAG ---
@st.cache_resource
def get_rag_engine():
    embeddings = EmbeddingManager.get_huggingface_embeddings()
    loader = UniversalLoader()
    splitter = LangChainSplitter()
    vector_store = FAISSVectorStore(embeddings)
    llm = OllamaLLM()
    reranker = CrossEncoderReRanker()
    return RAGEngine(loader, splitter, vector_store, llm, embeddings, reranker)

rag_engine = get_rag_engine()

# --- Quản lý Session State ---
if "messages" not in st.session_state:
    st.session_state.messages = []
if "processed_files" not in st.session_state:
    st.session_state.processed_files = []
if "chunk_info" not in st.session_state:
    st.session_state.chunk_info = {}

# --- Giao diện Sidebar ---
with st.sidebar:
    st.markdown("<h1 style='color: #3B82F6; font-size: 28px; margin-bottom: 30px;'>Settings</h1>", unsafe_allow_html=True)
    
    st.markdown("<div style='font-size: 14px; font-weight: 600; color: #374151; margin-bottom: 8px;'>Embedding Model:</div>", unsafe_allow_html=True)
    st.markdown("""
    <ul style='font-size: 13px; color: #6B7280; padding-left: 20px; margin-bottom: 24px;'>
        <li>Model: <code style='color:#EF4444; background:#FEE2E2; padding:2px 4px; border-radius:4px;'>paraphrase-multilingual-mpnet-base-v2</code></li>
        <li>Dimension: 768</li>
        <li>Languages: 50+<br>(Vietnamese, English, Chinese, etc.)</li>
    </ul>
    """, unsafe_allow_html=True)
    
    st.markdown("<div style='font-size: 14px; font-weight: 600; color: #374151; margin-bottom: 8px;'>Vector Database:</div>", unsafe_allow_html=True)
    st.markdown("""
    <ul style='font-size: 13px; color: #6B7280; padding-left: 20px; margin-bottom: 24px;'>
        <li>FAISS (Facebook AI<br>Similarity Search)</li>
        <li>Search Type: Similarity<br>Search (Top-3)</li>
    </ul>
    """, unsafe_allow_html=True)
    
    st.markdown("<div style='font-size: 14px; font-weight: 600; color: #374151; margin-bottom: 8px;'>LLM Model:</div>", unsafe_allow_html=True)
    st.markdown("""
    <ul style='font-size: 13px; color: #6B7280; padding-left: 20px; margin-bottom: 30px;'>
        <li>qwen3.5:397b-cloud (via Ollama)</li>
        <li>Optimized for<br>Vietnamese</li>
    </ul>
    """, unsafe_allow_html=True)

    with st.expander("Advanced Configuration", expanded=False):
        ollama_ok = False
        if hasattr(rag_engine.llm, 'is_available'):
            ollama_ok = rag_engine.llm.is_available()
        if not ollama_ok:
            st.error("⚠️ Ollama chưa chạy!")
        else:
            st.success("✅ Ollama OK")
            
        use_self_rag = st.toggle("Self-RAG (Correction)", value=True)
        use_rerank = st.toggle("Re-ranking", value=True)
        chunk_size = st.slider("Chunk Size", 500, 2000, Config.CHUNK_SIZE)
        chunk_overlap = st.slider("Chunk Overlap", 50, 500, Config.CHUNK_OVERLAP)
        
        if st.session_state.processed_files:
            if st.button("🔄 Reload Data", use_container_width=True):
                file_info_list = [{'path': os.path.join(Config.DATA_DIR, name), 'name': name} for name in st.session_state.processed_files]
                with st.spinner("Processing..."):
                    try:
                        result = rag_engine.ingest_documents(file_info_list, chunk_size, chunk_overlap)
                        st.session_state.chunk_info = {"total": result["total_chunks"]}
                        st.rerun()
                    except Exception as e:
                        st.error(f"Lỗi khi reload dữ liệu: {str(e)}")

        if st.button("🗑️ Clear Chat", use_container_width=True):
            st.session_state.messages = []
            st.rerun()
            
        if st.button("📁 Hard Reset", use_container_width=True):
            try:
                rag_engine.clear_all()
                st.session_state.processed_files = []
                st.session_state.chunk_info = {}
                if os.path.exists(Config.DATA_DIR):
                    shutil.rmtree(Config.DATA_DIR, ignore_errors=True)
                Config.ensure_dirs()
                st.rerun()
            except Exception as e:
                st.error(f"Đã có lỗi khi dọn dẹp hệ thống: {str(e)}")

# --- Giao diện chính ---
if not st.session_state.processed_files:
    st.markdown("<h2 style='color: #374151; font-weight: 600;'>Document Processing...</h2>", unsafe_allow_html=True)
    uploaded_files = st.file_uploader("Upload PDF/DOCX to create embeddings and vector database", type=["pdf", "docx"], accept_multiple_files=True)
    if uploaded_files:
        file_info_list = []
        has_error = False
        for uploaded_file in uploaded_files:
            file_path = os.path.join(Config.DATA_DIR, uploaded_file.name)
            try:
                with open(file_path, "wb") as f:
                    f.write(uploaded_file.getbuffer())
                file_info_list.append({'path': file_path, 'name': uploaded_file.name})
            except Exception as e:
                st.error(f"Lỗi khi lưu file {uploaded_file.name}: {str(e)}")
                has_error = True
        
        if file_info_list:
            with st.spinner(f"Creating embeddings and vector database..."):
                try:
                    result = rag_engine.ingest_documents(file_info_list, chunk_size, chunk_overlap)
                    st.session_state.processed_files = [f['name'] for f in file_info_list]
                    st.session_state.chunk_info = {"total": result["total_chunks"]}
                    if not has_error:
                        st.rerun()
                except Exception as e:
                    st.error(f"Lỗi khi tạo vector database: {str(e)}")
else:
    info = st.session_state.chunk_info
    st.info(f"**Creating embeddings and vector database...**\n\nVector database created with {info.get('total', 0)} embeddings!")
    
    st.markdown("<h3 style='color: #6B7280; margin-top: 30px; margin-bottom: 20px; font-weight: 600;'>Ask Your Question</h3>", unsafe_allow_html=True)

    with st.form(key="chat_form", clear_on_submit=True):
        user_query = st.text_input("Type your question here:", placeholder="q:xin chào người đẹp")
        submit_button = st.form_submit_button(label="Gửi")
        
        if submit_button and user_query:
            if not ollama_ok:
                st.error("Không thể xử lý câu hỏi vì Ollama chưa được khởi chạy.")
            else:
                st.session_state.messages.append({"role": "user", "content": user_query})
                with st.spinner("Processing query..."):
                    try:
                        result = rag_engine.query(user_query, st.session_state.messages[:-1], use_rerank=use_rerank, use_self_rag=use_self_rag)
                        st.session_state.messages.append({
                            "role": "assistant", 
                            "content": result["answer"],
                            "sources": result["sources"],
                            "confidence_score": result.get("confidence_score", 0.0),
                            "logs": result.get("logs", [])
                        })
                        st.rerun()
                    except Exception as e:
                        st.error(f"Đã xảy ra lỗi trong quá trình xử lý câu hỏi: {str(e)}")
                        st.session_state.messages.pop()

    # Hiển thị hội thoại
    history_pairs = []
    for i in range(0, len(st.session_state.messages), 2):
        u_msg = st.session_state.messages[i]
        a_msg = st.session_state.messages[i+1] if i+1 < len(st.session_state.messages) else None
        history_pairs.append((u_msg, a_msg))
        
    for user_msg, ai_msg in reversed(history_pairs):
        st.markdown(f'<div class="user-question">{user_msg["content"]}</div>', unsafe_allow_html=True)
        if ai_msg:
            # Source
            if "sources" in ai_msg and ai_msg["sources"]:
                with st.expander("> View Retrieved Context"):
                    for i, doc in enumerate(ai_msg["sources"]):
                        st.markdown(f"""
                        <div class="source-box">
                            <b>Source {i+1}: {doc.metadata.get('source_file')}</b> (Page: {doc.metadata.get('page')})<br>
                            <i>"{doc.page_content}"</i>
                        </div>
                        """, unsafe_allow_html=True)
            # Logs
            if "logs" in ai_msg and ai_msg["logs"]:
                with st.expander("> View AI Reasoning Logs"):
                    for log in ai_msg["logs"]:
                        st.markdown(f'<p class="log-entry">{log}</p>', unsafe_allow_html=True)
                        
            # Box Response (màu xanh rẽ)
            st.markdown(f"""
            <div class="response-box">
                <div class="response-title">Response</div>
                {ai_msg["content"]}
            </div>
            """, unsafe_allow_html=True)
