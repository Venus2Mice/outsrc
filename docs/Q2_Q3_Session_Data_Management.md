# Câu hỏi 2 & 3: Lưu trữ lịch sử hội thoại & Quản lý dữ liệu

## 1. Yêu cầu (Question)
- **Câu 2:** Lưu trữ toàn bộ câu hỏi và câu trả lời trong session để người dùng có thể xem lại.
- **Câu 3:** Thêm chức năng xóa lịch sử chat và reset Vector Store để làm việc với tài liệu mới.

## 2. Phân tích (Analysis)
Người dùng cần một trải nghiệm chat liên tục (chat history). Tuy nhiên, khi chuyển sang chủ đề hoặc tài liệu mới, họ cần khả năng dọn dẹp (clear) để tránh lẫn lộn ngữ cảnh hoặc quá tải bộ nhớ.

## 3. Kỹ thuật (Technical Details)
- **Streamlit Session State:** `st.session_state` để lưu trữ dữ liệu giữa các lần rerun.
- **Dữ liệu hội thoại:** Danh sách các `dict` chứa `role` và `content`.
- **Hệ thống file:** `shutil.rmtree` để xóa thư mục `data/` chứa các file tạm.

## 4. Hướng giải quyết (Approach)
- **Câu 2:** Khởi tạo danh sách `messages` trong session state. Sử dụng vòng lặp để hiển thị lịch sử ở Main Area và Sidebar.
- **Câu 3:** Áp dụng xác nhận (Confirmation checkbox) trước khi xóa tài liệu. Khi reset, phải đồng thời xóa cả danh sách `messages` và `vector_store` của RAG Engine.

## 5. Những gì đã thực hiện (Implementation)
- Tạo danh sách `st.session_state.messages`.
- Hiển thị danh sách câu hỏi đã hỏi ở thanh Sidebar.
- Thiết kế giao diện Chat Bubbles đẹp mắt với CSS.
- Thêm các nút **"Xóa lịch sử chat"** và **"Xóa tài liệu & Reset"** vào Sidebar.
- Triển khai phương thức `clear()` trong `IVectorStore` để giải phóng bộ nhớ.
