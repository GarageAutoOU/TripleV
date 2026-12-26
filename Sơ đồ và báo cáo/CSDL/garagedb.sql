
CREATE DATABASE garagedb;

USE garagedb;

CREATE TABLE NhanVien (
  maNV VARCHAR(30) PRIMARY KEY,
  ho VARCHAR(50) NOT NULL,
  ten VARCHAR(50) NOT NULL
);

CREATE TABLE SoDienThoaiNV (
  maNV VARCHAR(30) NOT NULL,
  soDienThoai VARCHAR(20) NOT NULL,
  PRIMARY KEY (maNV, soDienThoai),
  FOREIGN KEY (maNV) REFERENCES NhanVien(maNV)
);

CREATE TABLE TaiKhoan (
  maTK VARCHAR(30) PRIMARY KEY,
  tenTK VARCHAR(100) NOT NULL UNIQUE,
  matKhauTK VARCHAR(255) NOT NULL,
  isActive BOOLEAN NOT NULL DEFAULT TRUE,
  maNV VARCHAR(30) NOT NULL UNIQUE,
  FOREIGN KEY (maNV) REFERENCES NhanVien(maNV)
);

CREATE TABLE NhanVienTiepNhanXe (
  maNV VARCHAR(30) PRIMARY KEY,
  FOREIGN KEY (maNV) REFERENCES NhanVien(maNV)
);
CREATE TABLE KyThuatVien (
  maNV VARCHAR(30) PRIMARY KEY,
  FOREIGN KEY (maNV) REFERENCES NhanVien(maNV)
);
CREATE TABLE ThuNgan (
  maNV VARCHAR(30) PRIMARY KEY,
  FOREIGN KEY (maNV) REFERENCES NhanVien(maNV)
);
CREATE TABLE QuanLyGarage (
  maNV VARCHAR(30) PRIMARY KEY,
  FOREIGN KEY (maNV) REFERENCES NhanVien(maNV)
);

CREATE TABLE VaiTro (
  maVaiTro VARCHAR(30) PRIMARY KEY,
  tenVaiTro VARCHAR(100) NOT NULL
);
CREATE TABLE ChucNang (
  maChucNang VARCHAR(30) PRIMARY KEY,
  tenChucNang VARCHAR(100) NOT NULL
);
CREATE TABLE NhanVienCoVaiTro (
  maNV VARCHAR(30) NOT NULL,
  maVaiTro VARCHAR(30) NOT NULL,
  PRIMARY KEY (maNV, maVaiTro),
  FOREIGN KEY (maNV) REFERENCES NhanVien(maNV),
  FOREIGN KEY (maVaiTro) REFERENCES VaiTro(maVaiTro)
);
CREATE TABLE ChinhSachQuyen (
  maVaiTro VARCHAR(30) NOT NULL,
  maChucNang VARCHAR(30) NOT NULL,
  PRIMARY KEY (maVaiTro, maChucNang),
  FOREIGN KEY (maVaiTro) REFERENCES VaiTro(maVaiTro),
  FOREIGN KEY (maChucNang) REFERENCES ChucNang(maChucNang)
);

CREATE TABLE KhachHang (
  maKhachHang VARCHAR(30) PRIMARY KEY,
  tenKhachHang VARCHAR(150) NOT NULL
);
CREATE TABLE SoDienThoai (
  maKhachHang VARCHAR(30) NOT NULL,
  soDienThoai VARCHAR(20) NOT NULL,
  PRIMARY KEY (maKhachHang, soDienThoai),
  FOREIGN KEY (maKhachHang) REFERENCES KhachHang(maKhachHang)
);
CREATE TABLE LoaiXe (
  maLoaiXe VARCHAR(30) PRIMARY KEY,
  tenLoaiXe VARCHAR(100) NOT NULL
);
CREATE TABLE Xe (
  bienSoXe VARCHAR(20) PRIMARY KEY,
  maKH VARCHAR(30) NOT NULL,
  maLoaiXe VARCHAR(30) NOT NULL,
  FOREIGN KEY (maKH) REFERENCES KhachHang(maKhachHang),
  FOREIGN KEY (maLoaiXe) REFERENCES LoaiXe(maLoaiXe)
);
CREATE TABLE PhieuTiepNhanXe (
  maPhieuNhan VARCHAR(30) PRIMARY KEY,
  maKhachHang VARCHAR(30) NOT NULL,
  bienSoXe VARCHAR(20) NOT NULL,
  maNVTiepNhan VARCHAR(30) NOT NULL,
  ngayNhan DATETIME NOT NULL,
  loiMoTa TEXT,
  trangThai VARCHAR(50) NOT NULL,
  FOREIGN KEY (maKhachHang) REFERENCES KhachHang(maKhachHang),
  FOREIGN KEY (bienSoXe) REFERENCES Xe(bienSoXe),
  FOREIGN KEY (maNVTiepNhan) REFERENCES NhanVienTiepNhanXe(maNV)
);

CREATE TABLE PhieuSuaChua (
  maPhieuSua VARCHAR(30) PRIMARY KEY,
  maPhieuNhan VARCHAR(30) NOT NULL,
  maKyThuatVien VARCHAR(30) NOT NULL,
  ngayTao DATETIME NOT NULL,
  trangThai VARCHAR(50) NOT NULL,
  FOREIGN KEY (maPhieuNhan) REFERENCES PhieuTiepNhanXe(maPhieuNhan),
  FOREIGN KEY (maKyThuatVien) REFERENCES KyThuatVien(maNV)
);
CREATE TABLE HangMucSuaChua (
  maHangMuc VARCHAR(30) PRIMARY KEY,
  tenHangMuc VARCHAR(150) NOT NULL,
  donGiaCong DECIMAL(18,2) NOT NULL CHECK (donGiaCong >= 0)
);
CREATE TABLE ChiTietPhieuSua (
  maChiTiet VARCHAR(30) PRIMARY KEY,
  maPhieuSua VARCHAR(30) NOT NULL,
  maHangMuc VARCHAR(30) NOT NULL,
  donGiaCong DECIMAL(18,2) NOT NULL CHECK (donGiaCong >= 0),
  FOREIGN KEY (maPhieuSua) REFERENCES PhieuSuaChua(maPhieuSua),
  FOREIGN KEY (maHangMuc) REFERENCES HangMucSuaChua(maHangMuc)
);
CREATE TABLE LinhKien (
  maLinhKien VARCHAR(30) PRIMARY KEY,
  tenLinhKien VARCHAR(150) NOT NULL,
  donGia DECIMAL(18,2) NOT NULL CHECK (donGia >= 0),
  soLuongTon INT NOT NULL CHECK (soLuongTon >= 0),
  trangThai VARCHAR(50) NOT NULL
);
CREATE TABLE HangMucLinhKien (
  maHangMuc VARCHAR(30) NOT NULL,
  maLinhKien VARCHAR(30) NOT NULL,
  PRIMARY KEY (maHangMuc, maLinhKien),
  FOREIGN KEY (maHangMuc) REFERENCES HangMucSuaChua(maHangMuc),
  FOREIGN KEY (maLinhKien) REFERENCES LinhKien(maLinhKien)
);
CREATE TABLE ChiTietLinhKien (
  maChiTiet VARCHAR(30) NOT NULL,
  maLinhKien VARCHAR(30) NOT NULL,
  soLuong INT NOT NULL CHECK (soLuong > 0),
  donGiaSuDung DECIMAL(18,2) NOT NULL CHECK (donGiaSuDung >= 0),
  PRIMARY KEY (maChiTiet, maLinhKien),
  FOREIGN KEY (maChiTiet) REFERENCES ChiTietPhieuSua(maChiTiet),
  FOREIGN KEY (maLinhKien) REFERENCES LinhKien(maLinhKien)
);

CREATE TABLE HoaDon (
  maHoaDon VARCHAR(30) PRIMARY KEY,
  maPhieuSua VARCHAR(30) NOT NULL,
  maThuNgan VARCHAR(30) NOT NULL,
  ngayLap DATETIME NOT NULL,
  tienCong DECIMAL(18,2) NOT NULL CHECK (tienCong >= 0),
  tienLinhKien DECIMAL(18,2) NOT NULL CHECK (tienLinhKien >= 0),
  thueSuatVAT DECIMAL(5,4) NOT NULL CHECK (thueSuatVAT BETWEEN 0 AND 1),
  tienThue DECIMAL(18,2) NOT NULL CHECK (tienThue >= 0),
  tongTien DECIMAL(18,2) NOT NULL CHECK (tongTien >= 0),
  trangThai VARCHAR(50) NOT NULL,
  FOREIGN KEY (maPhieuSua) REFERENCES PhieuSuaChua(maPhieuSua),
  FOREIGN KEY (maThuNgan) REFERENCES ThuNgan(maNV)
);
CREATE TABLE ThanhToan (
  maThanhToan VARCHAR(30) PRIMARY KEY,
  maHoaDon VARCHAR(30) NOT NULL,
  maThuNgan VARCHAR(30) NOT NULL,
  soTien DECIMAL(18,2) NOT NULL CHECK (soTien > 0),
  thoiGianThanhToan DATETIME NOT NULL,
  phuongThuc VARCHAR(50) NOT NULL,
  trangThai VARCHAR(50) NOT NULL,
  FOREIGN KEY (maHoaDon) REFERENCES HoaDon(maHoaDon),
  FOREIGN KEY (maThuNgan) REFERENCES ThuNgan(maNV)
);

CREATE TABLE QuyDinh (
  maQuyDinh VARCHAR(30) PRIMARY KEY,
  thueSuatVAT DECIMAL(5,4) NOT NULL CHECK (thueSuatVAT BETWEEN 0 AND 1),
  soXeTrongNgay INT NOT NULL CHECK (soXeTrongNgay >= 0)
);
CREATE TABLE BaoCao (
  maBaoCao VARCHAR(30) PRIMARY KEY,
  maQuanLy VARCHAR(30) NOT NULL,
  tuNgay DATE NOT NULL,
  denNgay DATE NOT NULL,
  ngayLap DATE NOT NULL,
  CHECK (denNgay >= tuNgay),
  FOREIGN KEY (maQuanLy) REFERENCES QuanLyGarage(maNV)
);
CREATE TABLE BaoCaoDoanhThu (
  maBaoCao VARCHAR(30) PRIMARY KEY,
  kyThongKe VARCHAR(50) NOT NULL,
  FOREIGN KEY (maBaoCao) REFERENCES BaoCao(maBaoCao)
);
CREATE TABLE BaoCaoTyLeLoaiXe (
  maBaoCao VARCHAR(30) PRIMARY KEY,
  FOREIGN KEY (maBaoCao) REFERENCES BaoCao(maBaoCao)
);
CREATE TABLE BaoCaoLoiThuongGap (
  maBaoCao VARCHAR(30) PRIMARY KEY,
  FOREIGN KEY (maBaoCao) REFERENCES BaoCao(maBaoCao)
);
