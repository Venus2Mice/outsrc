Tôi sẽ phân tích yêu cầu của dự án **SmartDoc AI - Intelligent Document Q&A System** từ tài liệu này.

---

## Tổng quan dự án

Đây là bài tập lớn môn **Open Source Software Development** (Spring 2026) tại Trường Đại học Sài Gòn, yêu cầu xây dựng hệ thống RAG (Retrieval-Augmented Generation) để hỏi đáp tài liệu thông minh.

---

## Kiến trúc & Công nghệ cốt lõi

**Stack chính:**
- **Frontend:** Streamlit 1.41.1
- **AI Framework:** LangChain 0.3.16
- **Vector DB:** FAISS 1.9.0
- **Embedding:** `paraphrase-multilingual-mpnet-base-v2` (768 chiều, hỗ trợ 50+ ngôn ngữ kể cả tiếng Việt)
- **LLM:** qwen3.5:397b-cloud qua Ollama (chạy local)
- **Document Loader:** PDFPlumberLoader

**Pipeline hoạt động:**

```
PDF Upload → Text Extraction → Chunking (1000 chars, overlap 100) 
→ Embedding → FAISS Index → Query → Similarity Search → Prompt → LLM → Answer
```

---

## 10 Yêu cầu phát triển (theo độ khó tăng dần)

| # | Yêu cầu | Mức độ |
|---|---------|--------|
| 1 | Thêm hỗ trợ file **DOCX** | Cơ bản |
| 2 | **Lưu lịch sử hội thoại** trong session | Cơ bản |
| 3 | **Nút xóa** lịch sử & vector store | Cơ bản |
| 4 | **Tối ưu chunk strategy** (thử nghiệm size/overlap) | Trung bình |
| 5 | **Citation tracking** – hiển thị nguồn trang PDF | Trung bình |
| 6 | **Conversational RAG** – memory ngữ cảnh multi-turn | Trung bình |
| 7 | **Hybrid Search** – kết hợp vector + BM25 | Khó |
| 8 | **Multi-document RAG** + metadata filtering | Khó |
| 9 | **Re-ranking** với Cross-Encoder | Khó |
| 10 | **Self-RAG** – query rewriting, confidence scoring | Nâng cao |

---

## Tiêu chí đánh giá mỗi câu

- **Functionality** 40% – chạy đúng
- **Code Quality** 20% – sạch, có comment
- **Documentation** 20% – README, docs
- **Testing** 10% – có test cases
- **UI/UX** 10% – thân thiện

**Điểm thưởng:** +10% performance optimization, +5% error handling, +5% creative solutions, +10% comprehensive tests

---

## Điểm cần lưu ý khi làm

1. Hệ thống **chạy hoàn toàn local** – không gọi API ngoài (trừ HuggingFace download model lần đầu)
2. Cần cài **Ollama** và pull model `qwen2.5:7b` trước
3. Câu 6 (Conversational RAG) là nền tảng quan trọng, ảnh hưởng đến câu 8, 10
4. Câu 7–10 đòi hỏi hiểu sâu về kiến trúc RAG, nên làm tuần tự

---

Bạn muốn tôi hỗ trợ implement cụ thể câu nào không?