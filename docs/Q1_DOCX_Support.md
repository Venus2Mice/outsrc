# Câu hỏi 1: Thêm hỗ trợ file DOCX

## 1. Yêu cầu (Question)
Mở rộng hệ thống RAG để không chỉ đọc file PDF mà còn hỗ trợ tải lên và xử lý nội dung từ file Microsoft Word (.docx).

## 2. Phân tích (Analysis)
Trong thực tế, nhiều tài liệu quan trọng như hợp đồng, báo cáo được lưu dưới dạng Word. Việc chỉ hỗ trợ PDF sẽ giới hạn nguồn dữ liệu của hệ thống. Thách thức là mỗi định dạng file có cấu trúc trích xuất văn bản khác nhau.

## 3. Kỹ thuật (Technical Details)
- **Thư viện:** `docx2txt` (xử lý file Word trong Python).
- **LangChain Loader:** `Docx2txtLoader`.
- **Mẫu thiết kế:** Factory/Proxy Pattern để tự động chọn Loader.

## 4. Hướng giải quyết (Approach)
Áp dụng nguyên tắc **SOLID (Open/Closed Principle)**:
- Không sửa code của `RAGEngine` mỗi khi thêm định dạng mới.
- Tạo một `UniversalLoader` chứa danh sách các Loader tương ứng với từng đuôi file.
- Khi một file mới được đưa vào, `UniversalLoader` sẽ tự động điều hướng (dispatch) đến class Loader phù hợp.

## 5. Những gì đã thực hiện (Implementation)
- Cài đặt `docx2txt` vào `requirements.txt`.
- Triển khai class `DocxLoader` thực thi interface `IDocumentLoader`.
- Triển khai class `UniversalLoader` để quản lý cả `PDFLoader` và `DocxLoader`.
- Cập nhật giao diện `st.file_uploader` trong `app.py` để chấp nhận cả file `.docx`.
