# TripleV

Ứng dụng quản lý gara xây dựng bằng Flask.

## Cấu trúc

- `eapp/`: mã nguồn Flask, gồm xử lý tuyến, dữ liệu, mẫu HTML và tài nguyên tĩnh.
- `Sơ đồ và báo cáo/`: tài liệu báo cáo, sơ đồ cơ sở dữ liệu và UML.
- `eapp/model.py`: khai báo model và dữ liệu mẫu cho linh kiện, hạng mục sửa chữa.
- `requirements.txt`: thư viện Python cần cài đặt.

## Chạy ứng dụng

1. Tạo và kích hoạt môi trường Python ảo.
2. Cài thư viện bằng `python -m pip install -r requirements.txt`.
3. Cấu hình kết nối MySQL và dịch vụ Cloudinary trong `eapp/__init__.py`.
4. Tạo các bảng còn thiếu và nạp dữ liệu mẫu bằng `python -m eapp.model`.
5. Chạy web từ thư mục gốc bằng `python -m eapp.index`.

Giá trong danh sách là giá tham khảo để demo, tính bằng đồng Việt Nam; hãy chỉnh lại theo bảng giá gara trước khi dùng thực tế. Lệnh khởi tạo không xóa dữ liệu hiện có: chỉ thêm mã chưa tồn tại và chỉ bổ sung giá công cho sáu hạng mục mẫu đang có giá 0.
