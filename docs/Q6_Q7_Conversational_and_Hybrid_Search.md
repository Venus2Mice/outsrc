# Câu hỏi 6 & 7: Conversational RAG & Hybrid Search

## 1. Yêu cầu (Question)
- **Câu 6:** Triển khai memory hội thoại để hiểu được các câu hỏi nối tiếp (multi-turn chat).
- **Câu 7:** Kết hợp tìm kiếm theo ý nghĩa (Vector) và tìm kiếm theo từ khóa (BM25).

## 2. Phân tích (Analysis)
- **Câu 6:** AI mặc định là phi trạng thái (stateless). Việc triển khai memory giúp nó hiểu các câu hỏi như "Ai là tác giả?" -> "Người đó bao nhiêu tuổi?".
- **Câu 7:** Vector search thỉnh thoảng bỏ lỡ các từ khóa chính xác như tên riêng hoặc mã sản phẩm. BM25 giải quyết được vấn đề này.

## 3. Kỹ thuật (Technical Details)
- **Kỹ thuật Condense Question:** Viết lại câu hỏi dựa trên lịch sử hội thoại.
- **BM25:** Thuật toán xếp hạng từ khóa.
- **EnsembleRetriever:** Thành phần của LangChain dùng để kết hợp kết quả từ nhiều bộ máy tìm kiếm.

## 4. Hướng giải quyết (Approach)
- **Câu 6:** Sử dụng một bước tiền xử lý: LLM đọc 3 câu gần nhất và viết lại thành một câu hỏi độc lập (Standalone Question). Sau đó, dùng câu hỏi mới này để tìm kiếm trong Vector DB.
- **Câu 7:** Tải thêm thư viện `rank_bm25`. Khi nạp tài liệu, khởi tạo đồng thời `FAISS` và `BM25Retriever`. Sử dụng `EnsembleRetriever` để tổng hợp kết quả với trọng số 0.5-0.5.

## 5. Những gì đã thực hiện (Implementation)
- Tích hợp Query Rewriting vào lớp `RAGEngine`.
- Triển khai `HybridVectorStore` trong Infrastructure.
- Cập nhật quy trình nạp tài liệu để hỗ trợ cả Vector và Keyword indexing.
- Cập nhật prompt linh hoạt để xử lý cả tài liệu và lịch sử chat.
