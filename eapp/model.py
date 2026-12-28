from datetime import datetime
from enum import Enum as PyEnum
from eapp import db, app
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


if __name__ == "__main__":
    import hashlib

    with app.app_context():
        # Chỉ tạo bảng còn thiếu, không xóa dữ liệu đang có.
        db.create_all()

        if not QuyDinh.query.first():
            db.session.add(QuyDinh(thueSuatVAT=5.0, soXeToiDaNgay=30))

        if not User.query.first():
            pw = hashlib.md5("123456".encode("utf-8")).hexdigest()
            db.session.add_all([
                User(
                    maTK="TK001", username="admin", password=pw,
                    hoTen="Quản lí", soDienThoai="0901234567",
                    vaiTro=VaiTro.QUAN_LY
                ),
                User(
                    maTK="TK002", username="nhanvien", password=pw,
                    hoTen="Nhân viên", soDienThoai="0907654321",
                    vaiTro=VaiTro.NHAN_VIEN
                ),
            ])

        hang_muc_mau = [
            ("HM001", "Thay nhớt động cơ", 60000),
            ("HM002", "Thay lọc gió", 70000),
            ("HM003", "Thay phanh / bố thắng", 150000),
            ("HM004", "Thay bình ắc quy", 80000),
            ("HM005", "Thay bugi", 120000),
            ("HM006", "Nồi và nhông sên dĩa", 180000),
            ("HM007", "Thay dầu động cơ ô tô", 180000),
            ("HM008", "Thay dầu động cơ xe máy", 60000),
            ("HM009", "Thay lọc dầu", 50000),
            ("HM010", "Thay lọc gió động cơ", 70000),
            ("HM011", "Thay lọc gió điều hòa", 90000),
            ("HM012", "Bảo dưỡng hệ thống phanh", 180000),
            ("HM013", "Thay má phanh trước ô tô", 180000),
            ("HM014", "Thay má phanh sau ô tô", 180000),
            ("HM015", "Thay bố thắng xe máy", 70000),
            ("HM016", "Thay dầu phanh và xả gió", 160000),
            ("HM017", "Thay bình ắc quy", 80000),
            ("HM018", "Thay bộ bugi xe máy", 120000),
            ("HM019", "Kiểm tra hệ thống sạc", 150000),
            ("HM020", "Thay lốp xe máy", 70000),
            ("HM021", "Thay lốp ô tô", 150000),
            ("HM022", "Cân bằng động bánh xe", 80000),
            ("HM023", "Thay dây curoa xe máy", 120000),
            ("HM024", "Thay dây curoa ô tô", 280000),
            ("HM025", "Thay nhông sên dĩa xe máy", 120000),
            ("HM026", "Vệ sinh kim phun và bướm ga", 220000),
            ("HM027", "Chẩn đoán lỗi điện tử", 250000),
            ("HM028", "Bảo dưỡng hệ thống làm mát", 180000),
            ("HM029", "Thay gạt mưa", 40000),
            ("HM030", "Cân chỉnh góc đặt bánh xe", 250000),
        ]
        hang_muc_da_co = {hm.maHangMuc: hm for hm in HangMucSuaChua.query.all()}
        for ma, ten, gia_cong in hang_muc_mau:
            hm = hang_muc_da_co.get(ma)
            if hm is None:
                db.session.add(
                    HangMucSuaChua(
                        maHangMuc=ma,
                        tenHangMuc=ten,
                        donGiaCong=gia_cong,
                    )
                )
            elif ma <= "HM006" and hm.donGiaCong == 0:
                hm.donGiaCong = gia_cong

        linh_kien_mau = [
            ("LK001", "Nhớt Castrol 5W-30", "DONG_CO", 350000, 20),
            ("LK002", "Nhớt Motul 7100 10W-40", "DONG_CO", 420000, 18),
            ("LK003", "Nhớt Shell Advance AX7", "DONG_CO", 180000, 30),
            ("LK004", "Lọc gió điều hòa", "KHAC", 180000, 12),
            ("LK005", "Lọc gió động cơ Honda", "KHAC", 150000, 22),
            ("LK006", "Lọc gió K&N", "KHAC", 650000, 10),
            ("LK007", "Má phanh trước", "PHANH", 450000, 15),
            ("LK008", "Bố thắng đĩa Elig", "PHANH", 260000, 20),
            ("LK009", "Bố thắng đùm sau", "PHANH", 140000, 25),
            ("LK010", "Bình ắc quy 12V", "DIEN", 1200000, 8),
            ("LK011", "Ắc quy GS GT5A", "DIEN", 320000, 16),
            ("LK012", "Ắc quy Globe 12V-7Ah", "DIEN", 580000, 12),
            ("LK013", "Bugi Denso Iridium", "DIEN", 240000, 25),
            ("LK014", "Bộ nhông sên dĩa DID", "DONG_CO", 520000, 14),
            ("LK015", "Vỏ xe Michelin City Grip 2", "PHANH", 850000, 12),
            ("LK016", "Vỏ xe Dunlop ScootSmart", "PHANH", 780000, 10),
            ("LK017", "Lốp ô tô Bridgestone 205/55R16", "PHANH", 2150000, 6),
            ("LK018", "Dầu động cơ Shell Helix HX8 5W-40", "DONG_CO", 700000, 18),
            ("LK019", "Dầu động cơ Motul 5100 10W-40", "DONG_CO", 280000, 22),
            ("LK020", "Dầu hộp số 80W-90 1L", "DONG_CO", 110000, 20),
            ("LK021", "Lọc dầu Toyota Vios", "KHAC", 130000, 15),
            ("LK022", "Lọc dầu Honda City", "KHAC", 145000, 12),
            ("LK023", "Lọc gió động cơ Toyota Vios", "KHAC", 180000, 14),
            ("LK024", "Lọc gió điều hòa Honda City", "KHAC", 210000, 12),
            ("LK025", "Lọc gió động cơ Honda Wave", "KHAC", 85000, 25),
            ("LK026", "Má phanh trước Toyota Vios", "PHANH", 550000, 10),
            ("LK027", "Má phanh trước Honda City", "PHANH", 650000, 8),
            ("LK028", "Bố thắng sau xe máy Wave", "PHANH", 170000, 18),
            ("LK029", "Đĩa phanh trước Honda Vision", "PHANH", 480000, 8),
            ("LK030", "Dầu phanh DOT 4 500ml", "PHANH", 120000, 20),
            ("LK031", "Ắc quy GS MF 55Ah", "DIEN", 1650000, 6),
            ("LK032", "Ắc quy GS 12V-5Ah", "DIEN", 380000, 12),
            ("LK033", "Bugi NGK CPR7EA-9 xe máy", "DIEN", 85000, 30),
            ("LK034", "Bộ 4 bugi NGK Iridium ô tô", "DIEN", 1080000, 12),
            ("LK035", "Bóng đèn pha H4", "DIEN", 180000, 10),
            ("LK036", "Bộ cầu chì ô tô mini", "DIEN", 55000, 15),
            ("LK037", "Nước làm mát động cơ 1L", "KHAC", 130000, 20),
            ("LK038", "Cần gạt mưa ô tô 24 inch", "KHAC", 190000, 8),
            ("LK039", "Lốp Bridgestone 195/65R15", "PHANH", 2100000, 8),
            ("LK040", "Lốp Michelin 205/55R16", "PHANH", 2600000, 6),
            ("LK041", "Lốp Michelin City Grip 2 90/90-14", "PHANH", 980000, 8),
            ("LK042", "Lốp IRC 80/90-14", "PHANH", 620000, 12),
            ("LK043", "Bộ nhông sên dĩa DID Wave Alpha", "DONG_CO", 620000, 10),
            ("LK044", "Dây curoa Honda Lead", "DONG_CO", 520000, 8),
            ("LK045", "Dây curoa máy phát Toyota Vios", "DONG_CO", 650000, 6),
            ("LK046", "Dung dịch vệ sinh kim phun", "KHAC", 150000, 12),
            ("LK047", "Bộ vòng bi bánh trước xe máy", "PHANH", 280000, 12),
            ("LK048", "Dung dịch vệ sinh phanh", "PHANH", 95000, 14),
            ("LK049", "Lọc gió điều hòa Toyota Vios", "KHAC", 160000, 12),
            ("LK050", "Dầu động cơ ô tô 0W-20 4L", "DONG_CO", 850000, 14),
            ("LK051", "Dầu động cơ xe máy 10W-40 1L", "DONG_CO", 240000, 20),
            ("LK052", "Ắc quy ô tô Delkor 60Ah", "DIEN", 1900000, 5),
            ("LK053", "Mô-tơ đề xe máy", "DIEN", 1100000, 4),
            ("LK054", "Bộ gioăng nắp máy", "DONG_CO", 180000, 8),
            ("LK055", "Dây curoa máy phát ô tô", "DONG_CO", 420000, 8),
            ("LK056", "Bóng đèn phanh sau", "DIEN", 45000, 20),
            ("LK057", "Gạt mưa kính sau ô tô", "KHAC", 160000, 8),
            ("LK058", "Lọc dầu xe máy", "KHAC", 55000, 30),
            ("LK059", "Ống nước làm mát động cơ", "DONG_CO", 180000, 8),
            ("LK060", "Mô-tơ gạt mưa ô tô", "DIEN", 850000, 4),
            ("LK061", "Cảm biến áp suất lốp", "DIEN", 320000, 12),
            ("LK062", "Bộ bi moay-ơ Toyota Vios", "PHANH", 450000, 6),
            ("LK063", "Má phanh sau Toyota Vios", "PHANH", 520000, 8),
        ]
        linh_kien_da_co = {lk.maLinhKien for lk in LinhKien.query.all()}
        for ma, ten, danh_muc, don_gia, so_luong in linh_kien_mau:
            if ma not in linh_kien_da_co:
                db.session.add(
                    LinhKien(
                        maLinhKien=ma,
                        tenLinhKien=ten,
                        danhMuc=danh_muc,
                        donGia=don_gia,
                        soLuongTon=so_luong,
                    )
                )

        db.session.commit()
        print("Đã tạo các bảng còn thiếu và nạp dữ liệu mẫu thành công!")
