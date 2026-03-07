# Câu hỏi 4 & 5: Chunk Strategy & Citation Tracking

## 1. Yêu cầu (Question)
- **Câu 4:** Cho phép tùy chỉnh và so sánh các chiến lược `chunk_size` và `chunk_overlap`.
- **Câu 5:** Hiển thị nguồn trích dẫn từ tài liệu (trang số, file nguồn).

## 2. Phân tích (Analysis)
- **Câu 4:** Không có cấu hình chunk nào là tối ưu cho mọi loại tài liệu. Do đó, cần cung cấp giao diện thực nghiệm.
- **Câu 5:** AI thường xuyên gặp lỗi "ảo tưởng" (hallucination). Việc trích dẫn nguồn giúp người dùng tự kiểm chứng tính chính xác của AI.

## 3. Kỹ thuật (Technical Details)
- **LangChain Splitter:** `RecursiveCharacterTextSplitter`.
- **Metadata:** Thuộc tính `metadata` trong đối tượng `Document` của LangChain.
- **UI:** `st.slider` (Câu 4) và `st.expander` (Câu 5).

## 4. Hướng giải quyết (Approach)
- **Câu 4:** Thêm các thanh trượt điều chỉnh thông số vào Sidebar. Thêm nút **"Áp dụng & Xử lý lại"** để nạp lại tài liệu với cấu hình mới. Báo cáo thống kê số lượng chunk sinh ra.
- **Câu 5:** Khi RAG Engine thực hiện truy vấn, nó sẽ trả về cả `answer` và danh sách `sources`. Sau đó, hiển thị nội dung `sources` dưới dạng Expandable box bên dưới mỗi câu trả lời.

## 5. Những gì đã thực hiện (Implementation)
- Triển khai chức năng xử lý lại (Re-processing) tài liệu mà không cần upload lại file.
- Hiển thị bảng **"Thông kê chiến lược"** (Info Box) trên UI.
- Nâng cấp `RAGEngine.query` để trích xuất và hiển thị thông tin trang (Page number) và nội dung đoạn văn trích dẫn gốc.
