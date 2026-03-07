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
    .main { background-color: #F8F9FA; }
    .stSidebar { background-color: #2C2F33; color: white; }
    .user-msg { background-color: #E3F2FD; padding: 10px; border-radius: 10px; margin-bottom: 5px; }
    .ai-msg { background-color: #F1F1F1; padding: 10px; border-radius: 10px; margin-bottom: 5px; border-left: 5px solid #007BFF; }
    .source-box { background-color: #FFFFFF; padding: 10px; border: 1px dashed #007BFF; border-radius: 5px; margin-top: 5px; font-size: 0.9em; }
    .info-box { background-color: #E9ECEF; padding: 15px; border-radius: 10px; border: 1px solid #CED4DA; margin-bottom: 20px; }
    .file-tag { background-color: #007BFF; color: white; padding: 2px 8px; border-radius: 10px; font-size: 0.8em; margin-right: 5px; }
    .log-entry { color: #666; font-size: 0.85em; font-style: italic; margin-left: 10px; }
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
    st.title("⚙️ Cấu hình hệ thống")
    st.info("SmartDoc AI - Advanced RAG")
    
    # Kiểm tra Ollama (Mới)
    ollama_ok = False
    if hasattr(rag_engine.llm, 'is_available'):
        ollama_ok = rag_engine.llm.is_available()
    
    if not ollama_ok:
        st.error("⚠️ Ollama chưa chạy!")
        st.caption("Hãy mở Ollama và đảm bảo model `qwen3.5:4b` đã được tải về.")
    else:
        st.success("✅ Ollama đang hoạt động")
    
    # Advanced Options (Câu hỏi 10)
    st.subheader("🛡️ Quality Control")
    use_self_rag = st.toggle("Bật Self-RAG (Self-Correction)", value=True, help="AI tự đánh giá độ liên quan và kiểm tra hallucination")
    use_rerank = st.toggle("Bật Re-ranking", value=True)

    # Chunk Strategy
    st.subheader("✂️ Chunk Strategy")
    chunk_size = st.slider("Chunk Size", 500, 2000, Config.CHUNK_SIZE)
    chunk_overlap = st.slider("Chunk Overlap", 50, 500, Config.CHUNK_OVERLAP)
    
    if st.session_state.processed_files:
        if st.button("🔄 Xử lý lại toàn bộ", use_container_width=True):
            file_info_list = [{'path': os.path.join(Config.DATA_DIR, name), 'name': name} for name in st.session_state.processed_files]
            with st.spinner("Đang cập nhật..."):
                result = rag_engine.ingest_documents(file_info_list, chunk_size, chunk_overlap)
                st.session_state.chunk_info = {"total": result["total_chunks"]}
            st.rerun()

    st.divider()
    
    # Quản lý dữ liệu
    st.subheader("🧹 Quản lý dữ liệu")
    if st.button("🗑️ Xóa lịch sử chat", use_container_width=True):
        st.session_state.messages = []
        st.rerun()
        
    if st.button("📁 Reset hệ thống", use_container_width=True):
        if st.checkbox("Xác nhận reset"):
            rag_engine.clear_all()
            st.session_state.processed_files = []
            st.session_state.chunk_info = {}
            if os.path.exists(Config.DATA_DIR):
                shutil.rmtree(Config.DATA_DIR)
                Config.ensure_dirs()
            st.rerun()

# --- Giao diện chính ---
st.title("📄 SmartDoc AI - Advanced Q&A System")

if not st.session_state.processed_files:
    uploaded_files = st.file_uploader("Tải lên tài liệu", type=["pdf", "docx"], accept_multiple_files=True)
    if uploaded_files:
        file_info_list = []
        for uploaded_file in uploaded_files:
            file_path = os.path.join(Config.DATA_DIR, uploaded_file.name)
            with open(file_path, "wb") as f:
                f.write(uploaded_file.getbuffer())
            file_info_list.append({'path': file_path, 'name': uploaded_file.name})
        
        with st.spinner(f"Đang nạp {len(uploaded_files)} tài liệu..."):
            result = rag_engine.ingest_documents(file_info_list, chunk_size, chunk_overlap)
            st.session_state.processed_files = [f['name'] for f in file_info_list]
            st.session_state.chunk_info = {"total": result["total_chunks"]}
        st.rerun()
else:
    info = st.session_state.chunk_info
    files_str = " ".join([f'<span class="file-tag">📄 {f}</span>' for f in st.session_state.processed_files])
    st.markdown(f"""
    <div class="info-box">
        📚 <b>Thư viện:</b> {files_str}<br>
        📊 <b>Thống kê:</b> {info.get('total')} chunks | {len(st.session_state.processed_files)} files
    </div>
    """, unsafe_allow_html=True)
    
    st.divider()

    # Hiển thị hội thoại
    for msg in st.session_state.messages:
        if msg["role"] == "user":
            st.markdown(f'<div class="user-msg"><b>👤 Bạn:</b><br>{msg["content"]}</div>', unsafe_allow_html=True)
        else:
            # Hiển thị Answer + Confidence Score (Câu hỏi 10)
            score = msg.get("confidence_score", 0.0)
            score_color = "green" if score > 0.7 else "orange" if score > 0.4 else "red"
            
            st.markdown(f"""
            <div class="ai-msg">
                <b>🤖 AI:</b> <span style="color:{score_color}; font-size:0.8em;">(Độ tin cậy: {score*100:.0f}%)</span><br>
                {msg["content"]}
            </div>
            """, unsafe_allow_html=True)
            
            # Hiển thị Self-RAG Logs (Câu hỏi 10)
            if "logs" in msg and msg["logs"]:
                with st.expander("🛠️ Nhật ký tự đánh giá của AI"):
                    for log in msg["logs"]:
                        st.markdown(f'<p class="log-entry">{log}</p>', unsafe_allow_html=True)
            
            # Hiển thị trích dẫn
            if "sources" in msg and msg["sources"]:
                with st.expander("🔍 Xem nguồn trích dẫn"):
                    for i, doc in enumerate(msg["sources"]):
                        st.markdown(f"""
                        <div class="source-box">
                            <b>Nguồn {i+1}: {doc.metadata.get('source_file')}</b> (Trang: {doc.metadata.get('page')})<br>
                            <i>"{doc.page_content}"</i>
                        </div>
                        """, unsafe_allow_html=True)

    with st.form(key="chat_form", clear_on_submit=True):
        user_query = st.text_input("💬 Nhập câu hỏi:")
        submit_button = st.form_submit_button(label="Gửi")
        
        if submit_button and user_query:
            if not ollama_ok:
                st.error("Không thể xử lý câu hỏi vì Ollama chưa được khởi chạy.")
            else:
                current_history = st.session_state.messages.copy()
                st.session_state.messages.append({"role": "user", "content": user_query})
                with st.spinner("Đang thực hiện Self-RAG..."):
                    result = rag_engine.query(user_query, current_history, use_rerank=use_rerank, use_self_rag=use_self_rag)
                    st.session_state.messages.append({
                        "role": "assistant", 
                        "content": result["answer"],
                        "sources": result["sources"],
                        "confidence_score": result.get("confidence_score", 0.0),
                        "logs": result.get("logs", [])
                    })
                st.rerun()

if not st.session_state.processed_files:
    st.warning("Vui lòng tải lên tài liệu để bắt đầu.")
