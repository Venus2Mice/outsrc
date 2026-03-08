# SmartDoc AI - Intelligent Document Q&A System

Hệ thống RAG (Retrieval-Augmented Generation) thông minh giúp hỏi đáp nội dung tài liệu PDF bằng tiếng Việt và tiếng Anh, sử dụng mô hình LLM Qwen2.5 chạy hoàn toàn local.

## 🚀 Tính năng
- Hỗ trợ tải và xử lý file PDF đa ngôn ngữ.
- Sử dụng mô hình Embedding `paraphrase-multilingual-mpnet-base-v2`.
- Vector Database FAISS để tìm kiếm thông tin nhanh chóng.
- LLM Qwen2.5:7b qua Ollama cho câu trả lời chính xác, bảo mật.
- Giao diện người dùng thân thiện với Streamlit.

## 🛠 Cài đặt

### 1. Cài đặt Ollama và Model
- Tải Ollama tại: [https://ollama.ai](https://ollama.ai)
- Pull mô hình gpt-oss:120b-cloud:
```bash
ollama pull gpt-oss:120b-cloud
```

### 2. Cài đặt môi trường Python
```bash
# Tạo môi trường ảo
python -m venv venv
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate     # Windows

# Cài đặt thư viện
pip install -r requirements.txt
```

## 💻 Khởi chạy ứng dụng
```bash
streamlit run app.py
```

## 📂 Cấu trúc dự án
- `app.py`: Mã nguồn chính của ứng dụng.
- `data/`: Thư mục lưu trữ tài liệu PDF tạm thời.
- `documentation/`: Tài liệu hướng dẫn và báo cáo.
- `requirements.txt`: Danh sách các thư viện cần thiết.
