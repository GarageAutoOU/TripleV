from datetime import datetime
from enum import Enum as PyEnum
from eapp import db
from flask_login import UserMixin
from sqlalchemy import Column, Integer, String, Boolean, ForeignKey, Text, Float, Enum, DateTime
from sqlalchemy.orm import relationship


class BaseModel(db.Model):
    __abstract__ = True
    id = Column(Integer, primary_key=True, autoincrement=True)


class VaiTro(PyEnum):
    NHAN_VIEN = "Nhân viên"
    QUAN_LY = "Quản lý"


class LoaiXe(PyEnum):
    O_TO = "Ô tô"
    XE_MAY = "Xe máy"


class PhuongThucThanhToan(PyEnum):
    TIEN_MAT = "Tiền mặt"
    CHUYEN_KHOAN = "Chuyển khoản"


class KyThongKe(PyEnum):
    NGAY = "Ngày"
    THANG = "Tháng"


class User(BaseModel, UserMixin):
    __tablename__ = 'user'
    maTK = Column(String(20), unique=True, nullable=False)
    username = Column(String(50), unique=True, nullable=False)
    password = Column(String(255), nullable=False)
    hoTen = Column(String(100), nullable=False)
    avatar = Column(String(500), nullable=True)
    soDienThoai = Column(String(20), nullable=True)
    isActive = Column(Boolean, default=True, nullable=False)
    vaiTro = Column(Enum(VaiTro), default=VaiTro.NHAN_VIEN, nullable=False)

    def layVaiTro(self):
        return self.vaiTro.value


class KhachHang(BaseModel):
    __tablename__ = 'khach_hang'
    maKhachHang = Column(String(20), unique=True, nullable=False)
    hoTen = Column(String(100), nullable=False)
    soDienThoai = Column(String(20), nullable=True)

    xe_list = relationship('Xe', backref='khach_hang', lazy=True)
    phieu_tiep_nhan = relationship('PhieuTiepNhan', backref='khach_hang', lazy=True)


class Xe(BaseModel):
    __tablename__ = 'xe'
    bienSoXe = Column(String(20), unique=True, nullable=False)
    tenXe = Column(String(100), nullable=False)
    loaiXe = Column(Enum(LoaiXe), default=LoaiXe.O_TO, nullable=False)
    khach_hang_id = Column(Integer, ForeignKey('khach_hang.id'), nullable=False)

    phieu_tiep_nhan = relationship('PhieuTiepNhan', backref='xe', lazy=True)


class PhieuTiepNhan(BaseModel):
    __tablename__ = 'phieu_tiep_nhan'
    maPhieu = Column(String(20), unique=True, nullable=False)
    ngayNhanXe = Column(DateTime, default=datetime.now, nullable=False)
    loiMoTa = Column(Text, nullable=False)
    trangThai = Column(String(50), default='Chờ sửa', nullable=False)

    khach_hang_id = Column(Integer, ForeignKey('khach_hang.id'), nullable=False)
    xe_id = Column(Integer, ForeignKey('xe.id'), nullable=False)
    phieu_sua = relationship('PhieuSuaChua', backref='phieu_tiep_nhan', uselist=False, lazy=True)


class HangMucSuaChua(BaseModel):
    __tablename__ = 'hang_muc_sua_chua'
    maHangMuc = Column(String(20), unique=True, nullable=False)
    tenHangMuc = Column(String(150), nullable=False)
    donGiaCong = Column(Float, default=0.0, nullable=False)


class ChiTietPhieuSua(BaseModel):
    __tablename__ = 'chi_tiet_phieu_sua'
    donGiaCong = Column(Float, default=0.0, nullable=False)
    phieu_sua_chua_id = Column(Integer, ForeignKey('phieu_sua_chua.id'), nullable=False)
    hang_muc_id = Column(Integer, ForeignKey('hang_muc_sua_chua.id'), nullable=False)
    hang_muc = relationship('HangMucSuaChua', lazy=True)

    def tinhChiPhi(self):
        return self.donGiaCong


class LinhKien(BaseModel):
    __tablename__ = 'linh_kien'
    maLinhKien = Column(String(20), unique=True, nullable=False)
    tenLinhKien = Column(String(150), nullable=False)
    danhMuc = Column(String(50), default='KHAC', nullable=False)
    donGia = Column(Float, default=0.0, nullable=False)
    soLuongTon = Column(Integer, default=0, nullable=False)


class ChiTietLinhKien(BaseModel):
    __tablename__ = 'chi_tiet_linh_kien'
    soLuong = Column(Integer, default=1, nullable=False)
    donGiaSuDung = Column(Float, default=0.0, nullable=False)
    phieu_sua_chua_id = Column(Integer, ForeignKey('phieu_sua_chua.id'), nullable=False)
    chi_tiet_phieu_sua_id = Column(Integer, ForeignKey('chi_tiet_phieu_sua.id'), nullable=True)
    linh_kien_id = Column(Integer, ForeignKey('linh_kien.id'), nullable=False)
    linh_kien = relationship('LinhKien', lazy=True)

    def tinhThanhTien(self):
        return self.soLuong * self.donGiaSuDung


class PhieuSuaChua(BaseModel):
    __tablename__ = 'phieu_sua_chua'
    maPhieuSua = Column(String(20), unique=True, nullable=False)
    ngayTao = Column(DateTime, default=datetime.now, nullable=False)
    trangThai = Column(String(50), default='Đang sửa', nullable=False)
    phieu_tiep_nhan_id = Column(Integer, ForeignKey('phieu_tiep_nhan.id'), nullable=False)

    chi_tiet_hang_muc = relationship('ChiTietPhieuSua', backref='phieu_sua_chua', lazy=True, cascade='all, delete-orphan')
    chi_tiet_linh_kien = relationship('ChiTietLinhKien', backref='phieu_sua_chua', lazy=True, cascade='all, delete-orphan')

    def tinhTienLinhKien(self):
        return sum(lk.tinhThanhTien() for lk in self.chi_tiet_linh_kien)

    def tinhTienCong(self):
        return sum(ct.donGiaCong for ct in self.chi_tiet_hang_muc)

    def tinhTongTien(self):
        return self.tinhTienLinhKien() + self.tinhTienCong()


class HoaDon(BaseModel):
    __tablename__ = 'hoa_don'
    maHoaDon = Column(String(20), unique=True, nullable=False)
    ngayThanhToan = Column(DateTime, default=datetime.now, nullable=False)
    tienCong = Column(Float, default=0.0, nullable=False)
    tienLinhKien = Column(Float, default=0.0, nullable=False)
    thueSuatVAT = Column(Float, default=5.0, nullable=False)
    tienThue = Column(Float, default=0.0, nullable=False)
    tongTien = Column(Float, default=0.0, nullable=False)
    phuongThuc = Column(Enum(PhuongThucThanhToan), default=PhuongThucThanhToan.TIEN_MAT, nullable=False)
    trangThai = Column(String(50), default='Chưa thanh toán', nullable=False)

    phieu_sua_chua_id = Column(Integer, ForeignKey('phieu_sua_chua.id'), unique=True, nullable=False)
    phieu_sua_chua = relationship('PhieuSuaChua', backref='hoa_don', lazy=True)
    thu_ngan_id = Column(Integer, ForeignKey('user.id'), nullable=True)
    thu_ngan = relationship('User', lazy=True)

    def tinhTienTam(self):
        return self.tienCong + self.tienLinhKien

    def tinhTienThue(self):
        return self.tinhTienTam() * (self.thueSuatVAT / 100.0)

    def tinhTongTien(self):
        return self.tinhTienTam() + self.tinhTienThue()


class QuyDinh(BaseModel):
    __tablename__ = 'quy_dinh'
    thueSuatVAT = Column(Float, default=5.0, nullable=False)
    soXeToiDaNgay = Column(Integer, default=30, nullable=False)



