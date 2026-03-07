# Câu hỏi 8, 9 & 10: Multi-doc, Re-ranking & Self-RAG

## 1. Yêu cầu (Question)
- **Câu 8:** Hỗ trợ tải nhiều file cùng lúc và trích xuất nguồn từ file cụ thể.
- **Câu 9:** Sử dụng Cross-Encoder để chấm điểm lại mức độ liên quan của tài liệu.
- **Câu 10:** Triển khai Self-RAG: AI tự đánh giá tài liệu, viết lại query và kiểm tra hallucination.

## 2. Phân tích (Analysis)
- **Câu 8:** Người dùng cần tra cứu thông tin trên một bộ tài liệu thay vì chỉ một file duy nhất. Metadata giúp hệ thống không bị "rối" nguồn.
- **Câu 9:** Bi-Encoder (Vector search) tuy nhanh nhưng độ chính xác chưa cao bằng Cross-Encoder (chấm điểm cặp câu hỏi - đoạn văn).
- **Câu 10:** Đây là cấp độ cao nhất của RAG, giúp hệ thống có khả năng tự sửa lỗi và tính toán mức độ tin cậy.

## 3. Kỹ thuật (Technical Details)
- **Multi-document ingestion:** Tự động gán metadata `source_file`.
- **Cross-Encoder:** `ms-marco-MiniLM-L-6-v2`.
- **Self-RAG logic:** Sử dụng LLM như một giam định viên (Grader).

## 4. Hướng giải quyết (Approach)
- **Câu 8:** Cập nhật `ingest_documents` để duyệt qua danh sách file. Sử dụng thẻ file (Tags) để quản lý trên UI.
- **Câu 9:** Triển khai bước **Re-ranking** sau bước **Retrieval**. Lấy Top 10 kết quả sơ bộ và dùng Cross-Encoder để lọc ra Top 3 thực sự xuất sắc.
- **Câu 10:** Thiết kế quy trình 3 giai đoạn: Đánh giá độ liên quan (Retrieval Grading) -> Sinh câu trả lời -> Kiểm tra độ xác thực (Hallucination Grading). Tính toán **Confidence Score** tổng hợp.

## 5. Những gì đã thực hiện (Implementation)
- Hỗ trợ tải lên danh sách nhiều file cùng lúc.
- Hiển thị bảng "Thư viện tài liệu" và nhật ký "AI Thinking Logs".
- Tích hợp mô hình Cross-Encoder để tối ưu thứ hạng tài liệu.
- Hiển thị thanh tiến trình độ tin cậy (%) cho người dùng.
