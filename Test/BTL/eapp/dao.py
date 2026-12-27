from eapp import app, db
import hashlib
from eapp.model import User, PhieuTiepNhan, QuyDinh, KhachHang, Xe, PhieuSuaChua, ChiTietHangMuc, ChiTietLinhKien, LinhKien, HoaDon, PhuongThucThanhToanEnum
import cloudinary.uploader
from datetime import date,datetime
from sqlalchemy import or_, func

def authentication(username, password):
    password = hashlib.md5(password.strip().encode('utf-8')).hexdigest()
    return User.query.filter(User.username.__eq__(username.strip())  & User.password.__eq__(password)).first()


def get_user_by_id(user_id):
    return User.query.get(user_id)



def get_quy_dinh():
    qd = QuyDinh.query.first()
    if not qd:
        qd = QuyDinh(soXeNhanToiDa=30, tyLeVAT=5.0)
        db.session.add(qd)
        db.session.commit()
    return qd


def dem_so_xe_hom_nay():
    hom_nay = date.today()
    bat_dau = datetime(hom_nay.year, hom_nay.month, hom_nay.day, 0, 0, 0)
    ket_thuc = datetime(hom_nay.year, hom_nay.month, hom_nay.day, 23, 59, 59)
    return PhieuTiepNhan.query.filter(
        PhieuTiepNhan.ngayTiepNhan >= bat_dau,
        PhieuTiepNhan.ngayTiepNhan <= ket_thuc
    ).count()



def load_phieu_tiep_nhan(kw=None):
    query = (
        db.session.query(PhieuTiepNhan)
        .join(KhachHang, PhieuTiepNhan.khach_hang_id == KhachHang.id)
        .join(Xe, PhieuTiepNhan.xe_id == Xe.id)
    )

    if kw:
        kw = kw.strip()
        query = query.filter(
            or_(
                PhieuTiepNhan.maPhieuTN.ilike(f"%{kw}%"),
                KhachHang.hoTen.ilike(f"%{kw}%"),
                Xe.bienSo.ilike(f"%{kw}%"),
                Xe.tenXe.ilike(f"%{kw}%")
            )
        )

    return query.order_by(PhieuTiepNhan.id.desc()).all()


def lap_phieu_tiep_nhan(ten_khach_hang, bien_so, loai_xe, ten_xe, loi_mo_ta):
    # 1. Kiểm tra giới hạn số xe trong ngày
    qd = get_quy_dinh()
    so_xe_hien_tai = dem_so_xe_hom_nay()
    if so_xe_hien_tai >= qd.soXeNhanToiDa:
        return False, f"Đã đạt giới hạn tiếp nhận hôm nay ({qd.soXeNhanToiDa} xe)!"

    bien_so = bien_so.strip().upper()
    ten_khach_hang = ten_khach_hang.strip()
    ten_xe = ten_xe.strip()
    loi_mo_ta = loi_mo_ta.strip()

    # 2. Tìm hoặc tạo mới Xe (theo biển số) và Khách hàng
    xe = Xe.query.filter_by(bienSo=bien_so).first()
    if xe:
        # Nếu xe đã từng vào gara -> cập nhật tên xe/loại xe nếu có thay đổi và dùng lại khách hàng
        kh = xe.khach_hang
        kh.hoTen = ten_khach_hang
        xe.tenXe = ten_xe
        xe.loaiXe = loai_xe
    else:
        kh = KhachHang(hoTen=ten_khach_hang)
        db.session.add(kh)
        db.session.flush()  # Lấy kh.id ngay lập tức

        xe = Xe(
            bienSo=bien_so,
            tenXe=ten_xe,
            loaiXe=loai_xe,
            khach_hang_id=kh.id
        )
        db.session.add(xe)
        db.session.flush()  # Lấy xe.id ngay lập tức

    # 3. Sinh mã phiếu tiếp nhận tự động: PTN001, PTN002,...
    phieu_cuoi = PhieuTiepNhan.query.order_by(PhieuTiepNhan.id.desc()).first()
    so_thu_tu = (phieu_cuoi.id + 1) if phieu_cuoi else 1
    ma_phieu = f"PTN{so_thu_tu:03d}"

    phieu = PhieuTiepNhan(
        maPhieuTN=ma_phieu,
        loiMoTa=loi_mo_ta,
        trangThai='Chờ sửa',
        khach_hang_id=kh.id,
        xe_id=xe.id
    )
    db.session.add(phieu)
    db.session.commit()

    return True, f"Lập phiếu tiếp nhận {ma_phieu} thành công!"


# sửa chữa
# --- NGHIỆP VỤ SỬA CHỮA & SỬ DỤNG LINH KIỆN ---

def load_tiep_nhan_cho():
    return (
        db.session.query(PhieuTiepNhan, KhachHang, Xe)
        .join(KhachHang, PhieuTiepNhan.khach_hang_id == KhachHang.id)
        .join(Xe, PhieuTiepNhan.xe_id == Xe.id)
        .filter(PhieuTiepNhan.trangThai == 'Chờ sửa').order_by(PhieuTiepNhan.id.desc()).all()
    )


def load_phieu_sua_chua():
    return (
        db.session.query(PhieuSuaChua, PhieuTiepNhan, KhachHang, Xe)
        .join(PhieuTiepNhan, PhieuSuaChua.phieu_tiep_nhan_id == PhieuTiepNhan.id)
        .join(KhachHang, PhieuTiepNhan.khach_hang_id == KhachHang.id)
        .join(Xe, PhieuTiepNhan.xe_id == Xe.id).order_by(PhieuSuaChua.id.desc()).all()
    )


def get_phieu_sua_chua_by_ma(ma_psc):
    return (
        db.session.query(PhieuSuaChua, PhieuTiepNhan, KhachHang, Xe)
        .join(PhieuTiepNhan, PhieuSuaChua.phieu_tiep_nhan_id == PhieuTiepNhan.id)
        .join(KhachHang, PhieuTiepNhan.khach_hang_id == KhachHang.id)
        .join(Xe, PhieuTiepNhan.xe_id == Xe.id).filter(PhieuSuaChua.maPhieuSua == ma_psc).first()
    )


def load_linh_kien():
    return LinhKien.query.order_by(LinhKien.tenLinhKien.asc()).all()


def load_chi_tiet_hang_muc(psc_id):
    return ChiTietHangMuc.query.filter_by(phieu_sua_chua_id=psc_id).all()


def load_chi_tiet_linh_kien(psc_id):
    return (
        db.session.query(ChiTietLinhKien, LinhKien)
        .join(LinhKien, ChiTietLinhKien.linh_kien_id == LinhKien.id)
        .filter(ChiTietLinhKien.phieu_sua_chua_id == psc_id).all()
    )


def load_chi_tiet_linh_kien(psc_id):
    return (
        db.session.query(ChiTietLinhKien, LinhKien)
        .join(LinhKien, ChiTietLinhKien.linh_kien_id == LinhKien.id)
        .filter(ChiTietLinhKien.phieu_sua_chua_id == psc_id).all()
    )


def _cap_nhat_tong_tien_psc(psc):
    tong_cong = sum(hm.tienCong for hm in ChiTietHangMuc.query.filter_by(phieu_sua_chua_id=psc.id).all())
    tong_lk = sum(lk.thanhTien for lk in ChiTietLinhKien.query.filter_by(phieu_sua_chua_id=psc.id).all())
    psc.tongTienCong = tong_cong
    psc.tongTienLinhKien = tong_lk
    psc.tongTien = tong_cong + tong_lk


def lap_phieu_sua_chua(ma_ptn):
    ptn = PhieuTiepNhan.query.filter_by(maPhieuTN=ma_ptn).first()
    if not ptn:
        return False, "Không tìm thấy phiếu tiếp nhận!", None
    if ptn.trangThai != 'Chờ sửa':
        psc_cu = PhieuSuaChua.query.filter_by(phieu_tiep_nhan_id=ptn.id).first()
        return False, "Phiếu tiếp nhận này đã được lập phiếu sửa chữa!", (psc_cu.maPhieuSua if psc_cu else None)

    psc_cuoi = PhieuSuaChua.query.order_by(PhieuSuaChua.id.desc()).first()
    if psc_cuoi:
        so_thu_tu = psc_cuoi.id + 1
    else:
        so_thu_tu = 1
    ma_psc = f"PSC{so_thu_tu:03d}"

    psc = PhieuSuaChua(
        maPhieuSua=ma_psc,
        phieu_tiep_nhan_id=ptn.id,
        trangThai='Đang sửa'
    )
    ptn.trangThai = 'Đang sửa'

    db.session.add(psc)
    db.session.commit()
    return True, f"Đã lập phiếu sửa chữa {ma_psc} thành công!", ma_psc


def them_hang_muc(ma_psc, ten_hang_muc, tien_cong):
    psc = PhieuSuaChua.query.filter_by(maPhieuSua=ma_psc).first()
    if not psc or psc.trangThai != 'Đang sửa':
        return False, "Không thể thêm hạng mục cho phiếu này!"

    hm = ChiTietHangMuc(
        tenHangMuc=ten_hang_muc.strip(),
        tienCong=float(tien_cong),
        phieu_sua_chua_id=psc.id
    )
    db.session.add(hm)
    db.session.flush()
    _cap_nhat_tong_tien_psc(psc)
    db.session.commit()
    return True, "Đã thêm hạng mục tiền công!"


def xoa_hang_muc(hm_id):
    hm = ChiTietHangMuc.query.get(hm_id)
    if not hm:
        return False, "Không tìm thấy hạng mục!", None
    psc = PhieuSuaChua.query.get(hm.phieu_sua_chua_id)
    db.session.delete(hm)
    db.session.flush()
    _cap_nhat_tong_tien_psc(psc)
    db.session.commit()
    return True, "Đã xóa hạng mục!", psc.maPhieuSua


def them_linh_kien_psc(ma_psc, ma_linh_kien, so_luong):
    psc = PhieuSuaChua.query.filter_by(maPhieuSua=ma_psc).first()
    if not psc or psc.trangThai != 'Đang sửa':
        return False, "Không thể thêm linh kiện cho phiếu này!"

    lk = LinhKien.query.filter_by(maLinhKien=ma_linh_kien).first()
    so_luong = int(so_luong)
    if not lk or so_luong <= 0:
        return False, "Linh kiện hoặc số lượng không hợp lệ!"
    if lk.soLuongTon < so_luong:
        return False, f"Không đủ tồn kho! {lk.tenLinhKien} chỉ còn {lk.soLuongTon}."

    ct_cu = ChiTietLinhKien.query.filter_by(phieu_sua_chua_id=psc.id, linh_kien_id=lk.id).first()
    if ct_cu:
        ct_cu.soLuong += so_luong
        ct_cu.thanhTien = ct_cu.soLuong * ct_cu.donGia
    else:
        ct = ChiTietLinhKien(
            phieu_sua_chua_id=psc.id,
            linh_kien_id=lk.id,
            soLuong=so_luong,
            donGia=lk.donGia,
            thanhTien=so_luong * lk.donGia
        )
        db.session.add(ct)

    lk.soLuongTon -= so_luong
    db.session.flush()
    _cap_nhat_tong_tien_psc(psc)
    db.session.commit()
    return True, f"Đã thêm {so_luong} {lk.tenLinhKien}!"


def xoa_linh_kien_psc(ct_id):
    ct = ChiTietLinhKien.query.get(ct_id)
    if not ct:
        return False, "Không tìm thấy chi tiết linh kiện!", None
    psc = PhieuSuaChua.query.get(ct.phieu_sua_chua_id)
    lk = LinhKien.query.get(ct.linh_kien_id)
    if lk:
        lk.soLuongTon += ct.soLuong
    db.session.delete(ct)
    db.session.flush()
    _cap_nhat_tong_tien_psc(psc)
    db.session.commit()
    return True, "Đã xóa linh kiện và hoàn trả tồn kho!", psc.maPhieuSua



# --- NGHIỆP VỤ THU NGÂN & HÓA ĐƠN ---

def load_phieu_cho_thanh_toan():
    """Lấy danh sách phiếu sửa đã 'Hoàn tất' nhưng chưa thanh toán"""
    rows = (
        db.session.query(PhieuSuaChua, PhieuTiepNhan, KhachHang, Xe)
        .join(PhieuTiepNhan, PhieuSuaChua.phieu_tiep_nhan_id == PhieuTiepNhan.id)
        .join(KhachHang, PhieuTiepNhan.khach_hang_id == KhachHang.id)
        .join(Xe, PhieuTiepNhan.xe_id == Xe.id)
        .filter(PhieuSuaChua.trangThai != 'Đã thanh toán')
        .order_by(PhieuSuaChua.id.desc())
        .all()
    )
    return [
        {
            "maPhieuSua": psc.maPhieuSua,
            "ten_xe": xe.tenXe,
            "ten_khach_hang": kh.hoTen,
            "bien_so": xe.bienSo,
            "tam_tinh": psc.tongTien
        }
        for psc, ptn, kh, xe in rows
    ]


def get_chi_tiet_lap_hoa_don(ma_psc):
    """Lấy thông tin phiếu sửa đang chọn + chi tiết công & linh kiện + tính thuế VAT"""
    row = (
        db.session.query(PhieuSuaChua, PhieuTiepNhan, KhachHang, Xe)
        .join(PhieuTiepNhan, PhieuSuaChua.phieu_tiep_nhan_id == PhieuTiepNhan.id)
        .join(KhachHang, PhieuTiepNhan.khach_hang_id == KhachHang.id)
        .join(Xe, PhieuTiepNhan.xe_id == Xe.id)
        .filter(PhieuSuaChua.maPhieuSua == ma_psc, PhieuSuaChua.trangThai != 'Đã thanh toán')
        .first()
    )
    if not row:
        return None, []

    psc, ptn, kh, xe = row
    qd = get_quy_dinh()
    vat = qd.tyLeVAT

    chi_tiet = []
    for hm in psc.hang_muc_list:
        chi_tiet.append({
            "ten": f"[Công] {hm.tenHangMuc}",
            "so_luong": 1,
            "don_gia": hm.tienCong
        })
    for ct in psc.linh_kien_list:
        chi_tiet.append({
            "ten": ct.linh_kien.tenLinhKien,
            "so_luong": ct.soLuong,
            "don_gia": ct.donGia
        })

    tien_cong = psc.tongTienCong
    tien_linh_kien = psc.tongTienLinhKien
    tam_tinh = tien_cong + tien_linh_kien
    thue_vat = tam_tinh * vat / 100.0
    tong_tien = tam_tinh + thue_vat

    phieu_info = {
        "maPhieuSua": psc.maPhieuSua,
        "ten_khach_hang": kh.hoTen,
        "ten_xe": xe.tenXe,
        "bien_so": xe.bienSo,
        "tien_cong": tien_cong,
        "tien_linh_kien": tien_linh_kien,
        "thue_vat": thue_vat,
        "tong_tien": tong_tien
    }
    return phieu_info, chi_tiet


def load_lich_su_hoa_don():
    """Lấy danh sách hóa đơn đã thu"""
    hoa_dons = HoaDon.query.order_by(HoaDon.id.desc()).all()
    return [
        {
            "maHoaDon": hd.maHoaDon,
            "ngayThanhToan": hd.ngayThanhToan.strftime("%Y-%m-%d %H:%M"),
            "phuongThuc": hd.phuongThuc,
            "tongTien": hd.tongTien
        }
        for hd in hoa_dons
    ]


def lap_hoa_don_thanh_toan(ma_psc, phuong_thuc, thu_ngan_id=None):
    """Xử lý thanh toán & lưu hóa đơn mới"""
    psc = PhieuSuaChua.query.filter_by(maPhieuSua=ma_psc).first()
    if not psc:
        return False, "Không tìm thấy phiếu sửa chữa!", None

    if psc.trangThai == 'Đã thanh toán':
        return False, f"Phiếu {ma_psc} đã được thanh toán trước đó!", None

    qd = get_quy_dinh()
    vat = qd.tyLeVAT
    tam_tinh = psc.tongTienCong + psc.tongTienLinhKien
    thue_vat = tam_tinh * vat / 100.0
    tong_tien = tam_tinh + thue_vat

    hd_cuoi = HoaDon.query.order_by(HoaDon.id.desc()).first()
    so_thu_tu = (hd_cuoi.id + 1) if hd_cuoi else 1
    ma_hd = f"HD{so_thu_tu:03d}"

    pt_text = (
        PhuongThucThanhToanEnum.TIEN_MAT.value
        if phuong_thuc == "TIEN_MAT"
        else PhuongThucThanhToanEnum.NGAN_HANG.value
    )

    hd = HoaDon(
        maHoaDon=ma_hd,
        phuongThuc=pt_text,
        tienCong=psc.tongTienCong,
        tienLinhKien=psc.tongTienLinhKien,
        tyLeVAT=vat,
        thueVAT=thue_vat,
        tongTien=tong_tien,
        phieu_sua_chua_id=psc.id,
        thu_ngan_id=thu_ngan_id
    )
    db.session.add(hd)

    # Cập nhật trạng thái hoàn tất chu trình nghiệp vụ
    psc.trangThai = 'Đã thanh toán'
    ptn = PhieuTiepNhan.query.get(psc.phieu_tiep_nhan_id)
    if ptn:
        ptn.trangThai = 'Đã thanh toán'

    db.session.commit()
    return True, f"Thanh toán thành công! Đã xuất hóa đơn {ma_hd}.", ma_hd

# --- NGHIỆP VỤ BÁO CÁO THỐNG KÊ ---

def _loc_theo_ngay(query, model_date_col, tu_ngay=None, den_ngay=None):
    """Hàm hỗ trợ lọc dữ liệu theo khoảng ngày (tu_ngay -> den_ngay)"""
    if tu_ngay:
        dt_tu = datetime.strptime(tu_ngay, "%Y-%m-%d")
        query = query.filter(model_date_col >= dt_tu)
    if den_ngay:
        dt_den = datetime.strptime(den_ngay, "%Y-%m-%d").replace(hour=23, minute=59, second=59)
        query = query.filter(model_date_col <= dt_den)
    return query


def bao_cao_tong_hop(tu_ngay=None, den_ngay=None):
    """Trả về: Tổng doanh thu, Tổng lượt xe sửa, Lỗi phổ biến nhất"""
    # 1. Tổng doanh thu từ bảng HoaDon
    q_doanh_thu = db.session.query(func.sum(HoaDon.tongTien))
    q_doanh_thu = _loc_theo_ngay(q_doanh_thu, HoaDon.ngayThanhToan, tu_ngay, den_ngay)
    tong_doanh_thu = q_doanh_thu.scalar() or 0

    # 2. Tổng lượt xe đã tiếp nhận / sửa chữa
    q_luot_xe = db.session.query(func.count(PhieuTiepNhan.id))
    q_luot_xe = _loc_theo_ngay(q_luot_xe, PhieuTiepNhan.ngayTiepNhan, tu_ngay, den_ngay)
    tong_luot_xe = q_luot_xe.scalar() or 0

    # 3. Lỗi phổ biến nhất (đếm số lần xuất hiện của loiMoTa)
    q_loi = db.session.query(PhieuTiepNhan.loiMoTa, func.count(PhieuTiepNhan.id).label('so_lan'))
    q_loi = _loc_theo_ngay(q_loi, PhieuTiepNhan.ngayTiepNhan, tu_ngay, den_ngay)
    top_loi = q_loi.group_by(PhieuTiepNhan.loiMoTa).order_by(func.count(PhieuTiepNhan.id).desc()).first()
    loi_pho_bien = top_loi[0] if top_loi else "Chưa có dữ liệu"

    return tong_doanh_thu, tong_luot_xe, loi_pho_bien


def stats_doanh_thu_theo_ky(ky_bao_cao='tuan', tu_ngay=None, den_ngay=None):
    """Thống kê doanh thu theo Tuần / Tháng / Quý dùng func.extract giống project mẫu"""
    if ky_bao_cao == 'tuan':
        # Gom nhóm theo tuần trong năm
        ky_col = func.extract('week', HoaDon.ngayThanhToan)
        prefix = "Tuần "
    elif ky_bao_cao == 'quy':
        # Gom nhóm theo quý trong năm
        ky_col = func.extract('quarter', HoaDon.ngayThanhToan)
        prefix = "Quý "
    else:
        # Mặc định: gom nhóm theo tháng
        ky_col = func.extract('month', HoaDon.ngayThanhToan)
        prefix = "Tháng "

    query = db.session.query(
        ky_col.label('ky'),
        func.sum(HoaDon.tongTien).label('doanh_thu')
    )
    query = _loc_theo_ngay(query, HoaDon.ngayThanhToan, tu_ngay, den_ngay)
    rows = query.group_by(ky_col).order_by(ky_col.asc()).all()

    labels = [f"{prefix}{int(r.ky)}" for r in rows]
    values = [float(r.doanh_thu) for r in rows]
    return labels, values


def stats_ty_le_loai_xe(tu_ngay=None, den_ngay=None):
    """Đếm số lượng xe theo từng loại xe (tương tự count_product_by_cate ở project mẫu)"""
    query = (
        db.session.query(Xe.loaiXe, func.count(PhieuTiepNhan.id))
        .join(PhieuTiepNhan, PhieuTiepNhan.xe_id == Xe.id)
    )
    query = _loc_theo_ngay(query, PhieuTiepNhan.ngayTiepNhan, tu_ngay, den_ngay)
    return query.group_by(Xe.loaiXe).all()

# --- NGHIỆP VỤ LINH KIỆN & QUY ĐỊNH ---

DANH_MUC_LINH_KIEN = [
    {"maDanhMuc": "NHOT", "tenDanhMuc": "Dầu nhớt & Lọc"},
    {"maDanhMuc": "PHANH", "tenDanhMuc": "Phanh & Gầm"},
    {"maDanhMuc": "DIEN", "tenDanhMuc": "Điện & Đánh lửa"},
    {"maDanhMuc": "KHAC", "tenDanhMuc": "Làm mát & Khác"},
]

DANH_MUC_MAP = {dm["maDanhMuc"]: dm["tenDanhMuc"] for dm in DANH_MUC_LINH_KIEN}


def cap_nhat_quy_dinh(so_xe_nhan, ty_le_vat):
    """Cập nhật quy định số xe nhận tối đa và tỷ lệ thuế VAT"""
    qd = get_quy_dinh()
    qd.soXeNhanToiDa = int(so_xe_nhan)
    qd.tyLeVAT = float(ty_le_vat)
    db.session.commit()
    return True, "Đã lưu quy định hệ thống thành công!"


def load_linh_kien_loc(kw=None, danh_muc=None):
    """Tìm kiếm và lọc linh kiện theo mã/tên và danh mục"""
    query = LinhKien.query

    if danh_muc:
        query = query.filter(LinhKien.danhMuc == danh_muc.strip())

    if kw:
        kw = kw.strip()
        query = query.filter(
            or_(
                LinhKien.maLinhKien.ilike(f"%{kw}%"),
                LinhKien.tenLinhKien.ilike(f"%{kw}%")
            )
        )

    rows = query.order_by(LinhKien.id.desc()).all()
    return [
        {
            "id": lk.id,
            "maLinhKien": lk.maLinhKien,
            "tenLinhKien": lk.tenLinhKien,
            "danhMuc": lk.danhMuc,
            "tenDanhMuc": DANH_MUC_MAP.get(lk.danhMuc, lk.danhMuc),
            "donGia": lk.donGia,
            "soLuongTon": lk.soLuongTon
        }
        for lk in rows
    ]


def them_linh_kien_moi(ma_lk, ten_lk, danh_muc, don_gia, so_luong_ton):
    """Thêm một linh kiện mới vào kho"""
    ma_lk = ma_lk.strip().upper()
    if LinhKien.query.filter_by(maLinhKien=ma_lk).first():
        return False, f"Mã linh kiện {ma_lk} đã tồn tại!"

    lk = LinhKien(
        maLinhKien=ma_lk,
        tenLinhKien=ten_lk.strip(),
        danhMuc=danh_muc.strip(),
        donGia=float(don_gia),
        soLuongTon=int(so_luong_ton)
    )
    db.session.add(lk)
    db.session.commit()
    return True, f"Đã thêm linh kiện {ma_lk} thành công!"


def cap_nhat_linh_kien(ma_lk, ten_lk, danh_muc, don_gia, so_luong_ton):
    """Cập nhật thông tin linh kiện"""
    lk = LinhKien.query.filter_by(maLinhKien=ma_lk).first()
    if not lk:
        return False, "Không tìm thấy linh kiện!"

    lk.tenLinhKien = ten_lk.strip()
    lk.danhMuc = danh_muc.strip()
    lk.donGia = float(don_gia)
    lk.soLuongTon = int(so_luong_ton)
    db.session.commit()
    return True, f"Đã cập nhật linh kiện {ma_lk} thành công!"


def xoa_linh_kien_theo_ma(ma_lk):
    """Xóa linh kiện (chỉ cho xóa nếu chưa từng dùng trong phiếu sửa chữa nào)"""
    lk = LinhKien.query.filter_by(maLinhKien=ma_lk).first()
    if not lk:
        return False, "Không tìm thấy linh kiện!"

    if ChiTietLinhKien.query.filter_by(linh_kien_id=lk.id).first():
        return False, f"Không thể xóa {ma_lk} vì đã được sử dụng trong phiếu sửa chữa!"

    db.session.delete(lk)
    db.session.commit()
    return True, f"Đã xóa linh kiện {ma_lk} thành công!"

# if __name__ =='__main__':
#     with app.app_context():
#         print(load_phieu_tiep_nhan(kw))


