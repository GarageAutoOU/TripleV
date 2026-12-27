from datetime import datetime

from eapp import db, app
from flask_login import UserMixin
from sqlalchemy import Column, Integer, String, Boolean, ForeignKey, Text, Float, Enum, DateTime
from enum import Enum as RoleEnum
from sqlalchemy.orm import relationship


class BaseModel(db.Model):
    # Khong muon tao bang BaseModel ma chi muon ke thua thi them abstract
    __abstract__ = True
    id = Column(Integer, primary_key=True, autoincrement=True)


class UserRoleEnum(RoleEnum):
    ADMIN = 1
    USER = 2

class PhuongThucThanhToanEnum(RoleEnum):
    TIEN_MAT = "Tiền mặt"
    NGAN_HANG = "Ngân hàng (Vietcombank)"

class User(BaseModel, UserMixin):
    username = db.Column(db.String(50), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    # avatar= db.Column(String(100), default="https://res.cloudinary.com/dxxwcby8l/image/upload/v1647056401/ipmsmnxjydrhpo21xrd8.jpg")
    user_role = db.Column(db.String(20), default=UserRoleEnum.USER)

    def __str__(self):
        return self.name



# Code phần tiếp nhận
class KhachHang(BaseModel):
    hoTen = Column(String(100), nullable=False)
    soDienThoai = Column(String(20), nullable=True)  # Dự phòng sau này mở rộng

    # Quan hệ 1 - n với Xe và PhieuTiepNhan
    xe_list = relationship('Xe', backref='khach_hang', lazy=True)
    phieu_tiep_nhan = relationship('PhieuTiepNhan', backref='khach_hang', lazy=True)

    def __str__(self):
        return self.hoTen


class Xe(BaseModel):
    bienSo = Column(String(20), unique=True, nullable=False)
    tenXe = Column(String(100), nullable=False)
    loaiXe = Column(String(50), nullable=False)
    khach_hang_id = Column(Integer, ForeignKey('khach_hang.id'), nullable=False)

    # Quan hệ 1 - n với PhieuTiepNhan
    phieu_tiep_nhan = relationship('PhieuTiepNhan', backref='xe', lazy=True)

    def __str__(self):
        return f"{self.tenXe} ({self.bienSo})"


class PhieuTiepNhan(BaseModel):
    maPhieuTN = Column(String(20), unique=True, nullable=False)
    ngayTiepNhan = Column(DateTime, default= datetime.now(), nullable=False)
    loiMoTa = Column(Text, nullable=False)
    trangThai = Column(String(50), default='Chờ sửa', nullable=False)

    khach_hang_id = Column(Integer, ForeignKey('khach_hang.id'), nullable=False)
    xe_id = Column(Integer, ForeignKey('xe.id'), nullable=False)


class QuyDinh(BaseModel):
    soXeNhanToiDa = Column(Integer, default=30, nullable=False)
    tyLeVAT = Column(Float, default=5.0, nullable=False)

# Sửa chữa
# --- CÁC LỚP MỚI CHO NGHIỆP VỤ SỬA CHỮA & LINH KIỆN ---

class LinhKien(BaseModel):
    maLinhKien = Column(String(20), unique=True, nullable=False)
    tenLinhKien = Column(String(150), nullable=False)
    danhMuc = Column(String(50), default='KHAC', nullable=False)
    donGia = Column(Float, default=0.0, nullable=False)
    soLuongTon = Column(Integer, default=0, nullable=False)

    chi_tiet_su_dung = relationship('ChiTietLinhKien', backref='linh_kien', lazy=True)

    def __str__(self):
        return self.tenLinhKien


class PhieuSuaChua(BaseModel):
    maPhieuSua = Column(String(20), unique=True, nullable=False)
    ngayLap = Column(DateTime, default=datetime.now, nullable=False)
    trangThai = Column(String(50), default='Đang sửa', nullable=False)
    tongTienCong = Column(Float, default=0.0, nullable=False)
    tongTienLinhKien = Column(Float, default=0.0, nullable=False)
    tongTien = Column(Float, default=0.0, nullable=False)

    phieu_tiep_nhan_id = Column(Integer, ForeignKey('phieu_tiep_nhan.id'), nullable=False)

    # Quan hệ 1 - n với chi tiết hạng mục và chi tiết linh kiện
    hang_muc_list = relationship('ChiTietHangMuc', backref='phieu_sua_chua', lazy=True, cascade='all, delete-orphan')
    linh_kien_list = relationship('ChiTietLinhKien', backref='phieu_sua_chua', lazy=True, cascade='all, delete-orphan')


class ChiTietHangMuc(BaseModel):
    tenHangMuc = Column(String(200), nullable=False)
    tienCong = Column(Float, default=0.0, nullable=False)

    phieu_sua_chua_id = Column(Integer, ForeignKey('phieu_sua_chua.id'), nullable=False)


class ChiTietLinhKien(BaseModel):
    soLuong = Column(Integer, default=1, nullable=False)
    donGia = Column(Float, default=0.0, nullable=False)
    thanhTien = Column(Float, default=0.0, nullable=False)

    phieu_sua_chua_id = Column(Integer, ForeignKey('phieu_sua_chua.id'), nullable=False)
    linh_kien_id = Column(Integer, ForeignKey('linh_kien.id'), nullable=False)


#Thu ngan
class HoaDon(BaseModel):
    maHoaDon = Column(String(20), unique=True, nullable=False)
    ngayThanhToan = Column(DateTime, default=datetime.now, nullable=False)
    phuongThuc = Column(String(50), default=PhuongThucThanhToanEnum.TIEN_MAT.value, nullable=False)
    tienCong = Column(Float, default=0.0, nullable=False)
    tienLinhKien = Column(Float, default=0.0, nullable=False)
    tyLeVAT = Column(Float, default=5.0, nullable=False)
    thueVAT = Column(Float, default=0.0, nullable=False)
    tongTien = Column(Float, default=0.0, nullable=False)

    # Khóa ngoại liên kết 1-1 với Phiếu sửa chữa
    phieu_sua_chua_id = Column(Integer, ForeignKey('phieu_sua_chua.id'), unique=True, nullable=False)
    phieu_sua_chua = relationship('PhieuSuaChua', backref='hoa_don', lazy=True)

    # Nếu bạn muốn lưu ai là thu ngân lập hóa đơn (khớp actor Thu Ngân)
    thu_ngan_id = Column(Integer, ForeignKey('user.id'), nullable=True)
    thu_ngan = relationship('User', lazy=True)


if __name__ == '__main__':
    with app.app_context():
        db.create_all()

        # import hashlib
        #
        # u = User(name='admin', username='admin',
        #          password=str(hashlib.md5('123456'.encode('utf-8')).hexdigest()),
        #          user_role = UserRoleEnum.ADMIN)
        #
        # db.session.add(u)
        # db.session.commit()
        
        # Nếu không có bản Quy Định đầu tiên
        # if not QuyDinh.query.first():
        #     qd = QuyDinh(soXeNhanToiDa=30, tyLeVAT=5.0)
        #     db.session.add(qd)

        # if not LinhKien.query.first():
        #     mau_lk = [
        #         LinhKien(maLinhKien='LK001', tenLinhKien='Nhớt Castrol Edge 5W-30', danhMuc='NHOT', donGia=850000,
        #                  soLuongTon=42),
        #         LinhKien(maLinhKien='LK002', tenLinhKien='Lọc nhớt chính hãng', danhMuc='NHOT', donGia=250000,
        #                  soLuongTon=30),
        #         LinhKien(maLinhKien='LK003', tenLinhKien='Má phanh trước Toyota', danhMuc='PHANH', donGia=650000,
        #                  soLuongTon=15),
        #         LinhKien(maLinhKien='LK004', tenLinhKien='Bugi Iridium NGK', danhMuc='DIEN', donGia=180000,
        #                  soLuongTon=50),
        #     ]
        #     db.session.add_all(mau_lk)
        # db.session.commit()


        print("Tao database thanh cong")