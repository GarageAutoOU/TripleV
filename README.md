# TripleV

Ứng dụng quản lý gara xây dựng bằng Flask.

## Cấu trúc

- `eapp/__init__.py`: khởi tạo Flask và các phần mở rộng.
- `eapp/index.py`: định nghĩa route.
- `eapp/admin.py`: quyền truy cập phân hệ Quản lý. Vai trò này dùng `QUAN_LY` hiện có, không tạo entity hay vai trò Admin riêng.
- `eapp/models.py`: các entity của cơ sở dữ liệu.
- `eapp/dao.py`: hàm truy vấn và cập nhật dữ liệu.
- `eapp/utils.py`: tiện ích dùng chung.
- `eapp/seed.py`: tạo bảng còn thiếu và nạp dữ liệu mẫu ban đầu.
- `eapp/static/js/main.js`: kiểm tra khoảng ngày, vẽ biểu đồ báo cáo và xử lý nút in.
- `eapp/templates/`, `eapp/static/`: giao diện và tài nguyên tĩnh.
- `Sơ đồ và báo cáo/`: tài liệu báo cáo, sơ đồ cơ sở dữ liệu và UML.
- `requirements.txt`: thư viện Python cần cài đặt.

## Chạy ứng dụng

1. Tạo và kích hoạt môi trường Python ảo.
2. Cài thư viện bằng `python -m pip install -r requirements.txt`.
3. Cấu hình kết nối MySQL và dịch vụ Cloudinary trong `eapp/__init__.py`.
4. Tạo các bảng còn thiếu và nạp dữ liệu mẫu bằng `python -m eapp.seed`.
5. Chạy web từ thư mục gốc bằng `python -m eapp.index`.

Giá trong danh sách là giá tham khảo để demo, tính bằng đồng Việt Nam; hãy chỉnh lại theo bảng giá gara trước khi dùng thực tế. Lệnh khởi tạo không xóa dữ liệu hiện có: chỉ thêm mã chưa tồn tại và chỉ bổ sung giá công cho sáu hạng mục mẫu đang có giá 0.
