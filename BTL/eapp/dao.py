import hashlib
from datetime import date, datetime, timedelta
from sqlalchemy import or_, func
import cloudinary.uploader
from eapp import db
from eapp.models import (
    User, PhieuTiepNhan, QuyDinh, KhachHang, Xe, LoaiXe,
    PhieuSuaChua, ChiTietPhieuSua, HangMucSuaChua, ChiTietLinhKien, LinhKien,
    HoaDon, PhuongThucThanhToan, VaiTro
)
from eapp.utils import tao_ma

THU_VI = ["T2", "T3", "T4", "T5", "T6", "T7", "CN"]


def authentication(username, password, vai_tro_str):
    username = (username or '').strip()
    password = (password or '').strip()
    if not username or not password:
        return None

    try:
        vai_tro = VaiTro[vai_tro_str]
    except (KeyError, TypeError):
        return None

    pwd_hash = hashlib.md5(password.encode('utf-8')).hexdigest()
    return User.query.filter(
        User.username == username,
        User.password == pwd_hash,
        User.vaiTro == vai_tro,
        User.isActive == True
    ).first()


def get_user_by_id(user_id):
    return User.query.get(user_id)


def tao_tai_khoan(username, password, vai_tro_str="NHAN_VIEN", avatar=None):
    username = (username or "").strip()
    password = (password or "").strip()

    if not (username and password):
        return False, "Vui lòng nhập đầy đủ tên đăng nhập và mật khẩu!"

    if len(username) < 3 or " " in username:
        return False, "Tên đăng nhập phải từ 3 ký tự trở lên và không chứa khoảng trắng!"

    if len(password) < 6:
        return False, "Mật khẩu phải có ít nhất 6 ký tự!"

    if User.query.filter_by(username=username).first():
        return False, f"Tên đăng nhập '{username}' đã tồn tại!"

    avatar_url = None
    if avatar and avatar.filename:
        if avatar.mimetype not in {"image/jpeg", "image/png", "image/webp"}:
            return False, "Ảnh đại diện chỉ nhận JPG, PNG hoặc WEBP!"
        try:
            upload_result = cloudinary.uploader.upload(
                avatar,
                folder="triple-v/avatars",
                resource_type="image",
            )
            avatar_url = upload_result.get("secure_url")
            if not avatar_url:
                return False, "Cloudinary không trả về đường dẫn ảnh đại diện!"
        except Exception:
            return False, "Tải ảnh đại diện lên Cloudinary thất bại. Vui lòng thử lại!"

    user_cuoi = User.query.order_by(User.id.desc()).first()
    so_tt = (user_cuoi.id + 1) if user_cuoi else 1
    ma_tk = tao_ma("TK", so_tt)

    vai_tro = VaiTro.QUAN_LY if vai_tro_str == "QUAN_LY" else VaiTro.NHAN_VIEN
    pwd_hash = hashlib.md5(password.encode('utf-8')).hexdigest()

    u = User(
        maTK=ma_tk,
        username=username,
        password=pwd_hash,
        hoTen=username,
        avatar=avatar_url,
        isActive=True,
        vaiTro=vai_tro
    )
    db.session.add(u)
    db.session.commit()
    return True, f"Tạo tài khoản {ma_tk} ({username}) - {vai_tro.value} thành công!"

def lay_tong_quan_dashboard():
    hom_nay = date.today()
    bat_dau = datetime(hom_nay.year, hom_nay.month, hom_nay.day, 0, 0, 0)
    ket_thuc = datetime(hom_nay.year, hom_nay.month, hom_nay.day, 23, 59, 59)

    so_xe_trong_ngay = dem_so_xe_hom_nay()
    xe_cho_sua = PhieuTiepNhan.query.filter_by(trangThai='Chờ sửa').count()
    dang_sua = PhieuSuaChua.query.filter_by(trangThai='Đang sửa').count()
    hoan_tat = PhieuSuaChua.query.filter_by(trangThai='Hoàn tất').count()
    da_thanh_toan = HoaDon.query.count()
    cho_thanh_toan = PhieuSuaChua.query.filter_by(trangThai='Hoàn tất').count()

    doanh_thu_hom_nay = (
        db.session.query(func.coalesce(func.sum(HoaDon.tongTien), 0.0))
        .filter(HoaDon.ngayThanhToan >= bat_dau, HoaDon.ngayThanhToan <= ket_thuc)
        .scalar()
    )

    phieu_moi = (
        db.session.query(PhieuTiepNhan)
        .join(KhachHang)
        .join(Xe)
        .order_by(PhieuTiepNhan.id.desc())
        .limit(5)
        .all()
    )

    labels, values = [], []
    for offset in range(-6, 1):
        d = hom_nay + timedelta(days=offset)
        d_start = datetime(d.year, d.month, d.day, 0, 0, 0)
        d_end = datetime(d.year, d.month, d.day, 23, 59, 59)
        tong_ngay = (
            db.session.query(func.coalesce(func.sum(HoaDon.tongTien), 0.0))
            .filter(HoaDon.ngayThanhToan >= d_start, HoaDon.ngayThanhToan <= d_end)
            .scalar()
        )
        labels.append(THU_VI[d.weekday()])
        values.append(float(tong_ngay or 0.0))

    return {
        "so_xe_trong_ngay": so_xe_trong_ngay,
        "xe_cho_sua": xe_cho_sua,
        "dang_sua": dang_sua,
        "cho_thanh_toan": cho_thanh_toan,
        "hoan_tat": hoan_tat,
        "da_thanh_toan": da_thanh_toan,
        "doanh_thu_hom_nay": float(doanh_thu_hom_nay or 0.0),
        "phieu_moi": phieu_moi,
        "labels": labels,
        "values": values,
    }


def get_quy_dinh():
    qd = QuyDinh.query.first()
    if not qd:
        qd = QuyDinh(soXeToiDaNgay=30, thueSuatVAT=5.0)
        db.session.add(qd)
        db.session.commit()
    return qd


def cap_nhat_quy_dinh(so_xe_toi_da, thue_vat):
    qd = get_quy_dinh()
    qd.soXeToiDaNgay = int(so_xe_toi_da)
    qd.thueSuatVAT = float(thue_vat)
    db.session.commit()
    return True, "Cập nhật quy định hệ thống thành công!"


def dem_so_xe_hom_nay():
    hom_nay = date.today()
    bat_dau = datetime(hom_nay.year, hom_nay.month, hom_nay.day, 0, 0, 0)
    ket_thuc = datetime(hom_nay.year, hom_nay.month, hom_nay.day, 23, 59, 59)
    return PhieuTiepNhan.query.filter(
        PhieuTiepNhan.ngayNhanXe >= bat_dau,
        PhieuTiepNhan.ngayNhanXe <= ket_thuc
    ).count()


def load_phieu_tiep_nhan(kw=None):
    query = db.session.query(PhieuTiepNhan).join(KhachHang).join(Xe)
    if kw:
        kw = kw.strip()
        query = query.filter(
            or_(
                PhieuTiepNhan.maPhieu.ilike(f"%{kw}%"),
                KhachHang.hoTen.ilike(f"%{kw}%"),
                Xe.bienSoXe.ilike(f"%{kw}%"),
                Xe.tenXe.ilike(f"%{kw}%")
            )
        )
    return query.order_by(PhieuTiepNhan.id.desc()).all()


def lap_phieu_tiep_nhan(ten_khach_hang, so_dt, bien_so, loai_xe_str, ten_xe, loi_mo_ta):
    qd = get_quy_dinh()
    if dem_so_xe_hom_nay() >= qd.soXeToiDaNgay:
        return False, f"Đã đạt giới hạn tiếp nhận hôm nay ({qd.soXeToiDaNgay} xe)!"

    bien_so = bien_so.strip().upper()
    sdt = so_dt.strip() if so_dt else ""

    kh = KhachHang.query.filter_by(soDienThoai=sdt).first() if sdt else None
    if not kh:
        count_kh = KhachHang.query.count() + 1
        kh = KhachHang(
            maKhachHang=tao_ma("KH", count_kh),
            hoTen=ten_khach_hang.strip(),
            soDienThoai=sdt
        )
        db.session.add(kh)
        db.session.flush()

    xe = Xe.query.filter_by(bienSoXe=bien_so).first()
    l_xe = LoaiXe.XE_MAY if loai_xe_str == "XE_MAY" else LoaiXe.O_TO
    if not xe:
        xe = Xe(bienSoXe=bien_so, tenXe=ten_xe.strip(), loaiXe=l_xe, khach_hang_id=kh.id)
        db.session.add(xe)
        db.session.flush()

    phieu_cuoi = PhieuTiepNhan.query.order_by(PhieuTiepNhan.id.desc()).first()
    so_tt = (phieu_cuoi.id + 1) if phieu_cuoi else 1
    ma_phieu = tao_ma("PTN", so_tt)

    phieu = PhieuTiepNhan(
        maPhieu=ma_phieu,
        loiMoTa=loi_mo_ta.strip(),
        trangThai='Chờ sửa',
        khach_hang_id=kh.id,
        xe_id=xe.id
    )
    db.session.add(phieu)
    db.session.commit()
    return True, f"Lập phiếu tiếp nhận {ma_phieu} thành công!"


def load_tiep_nhan_cho():
    return PhieuTiepNhan.query.filter_by(trangThai='Chờ sửa').order_by(PhieuTiepNhan.id.desc()).all()


def load_phieu_sua_chua():
    return PhieuSuaChua.query.order_by(PhieuSuaChua.id.desc()).all()


def load_phieu_sua_cho_thanh_toan():
    return (
        PhieuSuaChua.query
        .filter_by(trangThai='Hoàn tất')
        .order_by(PhieuSuaChua.id.desc())
        .all()
    )


def get_phieu_sua_chua_by_ma(ma_psc):
    return PhieuSuaChua.query.filter_by(maPhieuSua=ma_psc).first()


def load_hang_muc_sua_chua():
    return HangMucSuaChua.query.order_by(HangMucSuaChua.tenHangMuc.asc()).all()


def lap_phieu_sua_chua(ma_ptn):
    ptn = PhieuTiepNhan.query.filter_by(maPhieu=ma_ptn).first()
    if not ptn:
        return False, "Không tìm thấy phiếu tiếp nhận!", None
    if ptn.trangThai != 'Chờ sửa':
        return False, "Phiếu tiếp nhận này đã hoặc đang được sửa!", None

    psc_cuoi = PhieuSuaChua.query.order_by(PhieuSuaChua.id.desc()).first()
    so_tt = (psc_cuoi.id + 1) if psc_cuoi else 1
    ma_psc = tao_ma("PSC", so_tt)

    psc = PhieuSuaChua(maPhieuSua=ma_psc, phieu_tiep_nhan_id=ptn.id, trangThai='Đang sửa')
    ptn.trangThai = 'Đang sửa'
    db.session.add(psc)
    db.session.commit()
    return True, f"Lập phiếu sửa {ma_psc} thành công!", ma_psc


def hoan_tat_phieu_sua_chua(ma_psc):
    psc = PhieuSuaChua.query.filter_by(maPhieuSua=ma_psc).first()
    if not psc:
        return False, "Không tìm thấy phiếu sửa chữa!"
    if psc.trangThai == 'Đã thanh toán':
        return False, "Phiếu này đã thanh toán!"

    psc.trangThai = 'Hoàn tất'
    if psc.phieu_tiep_nhan:
        psc.phieu_tiep_nhan.trangThai = 'Hoàn tất'
    db.session.commit()
    return True, f"Đã tạo và hoàn tất phiếu sửa {psc.maPhieuSua}! Thu ngân đã có thể thanh toán."


def them_dong_sua_chua(ma_psc, hm_id, ma_lk, so_luong):
    psc = PhieuSuaChua.query.filter_by(maPhieuSua=ma_psc).first()
    hm = HangMucSuaChua.query.get(hm_id) if hm_id else None
    lk = LinhKien.query.filter_by(maLinhKien=ma_lk).first() if ma_lk else None
    so_luong = int(so_luong)

    if not psc or not hm or not lk or so_luong <= 0:
        return False, "Thông tin hạng mục hoặc linh kiện không hợp lệ!"
    if psc.trangThai != 'Đang sửa':
        return False, "Phiếu đã hoàn tất hoặc đã thanh toán, không thể chỉnh sửa!"
    if lk.soLuongTon < so_luong:
        return False, f"Không đủ tồn kho cho {lk.tenLinhKien} (còn {lk.soLuongTon})!"

    ct_hm = ChiTietPhieuSua(
        donGiaCong=hm.donGiaCong,
        phieu_sua_chua_id=psc.id,
        hang_muc_id=hm.id
    )
    db.session.add(ct_hm)
    db.session.flush()

    ct_lk = ChiTietLinhKien(
        phieu_sua_chua_id=psc.id,
        chi_tiet_phieu_sua_id=ct_hm.id,
        linh_kien_id=lk.id,
        soLuong=so_luong,
        donGiaSuDung=lk.donGia
    )
    lk.soLuongTon -= so_luong
    db.session.add(ct_lk)
    db.session.commit()
    return True, "Đã thêm hạng mục và linh kiện đồng bộ!"


def xoa_dong_sua_chua(ct_hm_id):
    ct_hm = ChiTietPhieuSua.query.get(ct_hm_id)
    if not ct_hm:
        return False, "Không tìm thấy dòng sửa chữa!", None

    psc = ct_hm.phieu_sua_chua
    ma_psc = psc.maPhieuSua
    if psc.trangThai != 'Đang sửa':
        return False, "Phiếu đã hoàn tất hoặc đã thanh toán, không thể xóa!", ma_psc

    lk_lien_quan = ChiTietLinhKien.query.filter_by(chi_tiet_phieu_sua_id=ct_hm.id).all()
    for ct_lk in lk_lien_quan:
        if ct_lk.linh_kien:
            ct_lk.linh_kien.soLuongTon += ct_lk.soLuong
        db.session.delete(ct_lk)

    db.session.delete(ct_hm)
    db.session.commit()
    return True, "Đã xóa dòng sửa chữa và hoàn tồn kho!", ma_psc



def load_linh_kien(kw=None, danh_muc=None):
    query = LinhKien.query
    if kw:
        kw = kw.strip()
        query = query.filter(
            or_(
                LinhKien.maLinhKien.ilike(f"%{kw}%"),
                LinhKien.tenLinhKien.ilike(f"%{kw}%")
            )
        )
    if danh_muc:
        query = query.filter(LinhKien.danhMuc == danh_muc)
    return query.order_by(LinhKien.tenLinhKien.asc()).all()


def them_linh_kien(ma_lk, ten_lk, danh_muc, don_gia, so_luong_ton):
    ma_lk = ma_lk.strip().upper()
    if LinhKien.query.filter_by(maLinhKien=ma_lk).first():
        return False, f"Mã linh kiện {ma_lk} đã tồn tại!"
    lk = LinhKien(
        maLinhKien=ma_lk,
        tenLinhKien=ten_lk.strip(),
        danhMuc=danh_muc,
        donGia=float(don_gia),
        soLuongTon=int(so_luong_ton)
    )
    db.session.add(lk)
    db.session.commit()
    return True, "Thêm linh kiện thành công!"


def sua_linh_kien(ma_lk, ten_lk, danh_muc, don_gia, so_luong_ton):
    lk = LinhKien.query.filter_by(maLinhKien=ma_lk).first()
    if not lk:
        return False, "Không tìm thấy linh kiện!"
    lk.tenLinhKien = ten_lk.strip()
    lk.danhMuc = danh_muc
    lk.donGia = float(don_gia)
    lk.soLuongTon = int(so_luong_ton)
    db.session.commit()
    return True, "Cập nhật linh kiện thành công!"


def xoa_linh_kien(ma_lk):
    lk = LinhKien.query.filter_by(maLinhKien=ma_lk).first()
    if not lk:
        return False, "Không tìm thấy linh kiện!"
    db.session.delete(lk)
    db.session.commit()
    return True, "Đã xóa linh kiện!"


# ==================== THU NGÂN & HÓA ĐƠN ====================
def load_hoa_don():
    return HoaDon.query.order_by(HoaDon.id.desc()).all()


def load_hoa_don_da_thanh_toan():
    return (
        HoaDon.query
        .filter_by(trangThai='Đã thanh toán')
        .order_by(HoaDon.ngayThanhToan.desc())
        .all()
    )


def get_hoa_don_by_ma(ma_hd):
    return HoaDon.query.filter_by(maHoaDon=ma_hd).first()


def lap_hoa_don_thanh_toan(ma_psc, phuong_thuc_str, thu_ngan_id=None):
    psc = PhieuSuaChua.query.filter_by(maPhieuSua=ma_psc).first()
    if not psc or psc.trangThai == 'Đã thanh toán':
        return False, "Phiếu không hợp lệ hoặc đã thanh toán!", None
    if psc.trangThai != 'Hoàn tất':
        return False, "Phiếu sửa chữa chưa hoàn tất, chưa thể thanh toán!", None

    qd = get_quy_dinh()
    hd_cuoi = HoaDon.query.order_by(HoaDon.id.desc()).first()
    so_tt = (hd_cuoi.id + 1) if hd_cuoi else 1
    ma_hd = tao_ma("HD", so_tt)

    pt = PhuongThucThanhToan.CHUYEN_KHOAN if phuong_thuc_str == "CHUYEN_KHOAN" else PhuongThucThanhToan.TIEN_MAT

    tien_cong = psc.tinhTienCong()
    tien_lk = psc.tinhTienLinhKien()
    tam_tinh = tien_cong + tien_lk
    thue_vat = tam_tinh * (qd.thueSuatVAT / 100.0)

    hd = HoaDon(
        maHoaDon=ma_hd,
        tienCong=tien_cong,
        tienLinhKien=tien_lk,
        thueSuatVAT=qd.thueSuatVAT,
        tienThue=thue_vat,
        tongTien=tam_tinh + thue_vat,
        phuongThuc=pt,
        trangThai='Đã thanh toán',
        phieu_sua_chua_id=psc.id,
        thu_ngan_id=thu_ngan_id
    )
    psc.trangThai = 'Đã thanh toán'
    psc.phieu_tiep_nhan.trangThai = 'Đã thanh toán'
    db.session.add(hd)
    db.session.commit()
    return True, f"Thanh toán thành công hóa đơn {ma_hd}!", ma_hd


# ==================== BÁO CÁO ====================
def thong_ke_bao_cao(tu_ngay=None, den_ngay=None, ky_thong_ke='NGAY'):
    query_hd = HoaDon.query
    query_ptn = PhieuTiepNhan.query

    if tu_ngay:
        dt_tu = datetime.strptime(tu_ngay, '%Y-%m-%d')
        query_hd = query_hd.filter(HoaDon.ngayThanhToan >= dt_tu)
        query_ptn = query_ptn.filter(PhieuTiepNhan.ngayNhanXe >= dt_tu)
    if den_ngay:
        dt_den = datetime.strptime(den_ngay, '%Y-%m-%d').replace(hour=23, minute=59, second=59)
        query_hd = query_hd.filter(HoaDon.ngayThanhToan <= dt_den)
        query_ptn = query_ptn.filter(PhieuTiepNhan.ngayNhanXe <= dt_den)

    hoa_dons = query_hd.order_by(HoaDon.ngayThanhToan.asc()).all()
    tong_doanh_thu = sum(hd.tongTien for hd in hoa_dons)
    tong_luot_xe = len(hoa_dons)

    doanh_thu_map = {}
    for hd in hoa_dons:
        key = hd.ngayThanhToan.strftime('%m/%Y') if ky_thong_ke == 'THANG' else hd.ngayThanhToan.strftime('%d/%m/%Y')
        doanh_thu_map[key] = doanh_thu_map.get(key, 0) + hd.tongTien

    loi_counts = {}
    for p in query_ptn.all():
        loi = p.loiMoTa.strip()
        loi_counts[loi] = loi_counts.get(loi, 0) + 1
    loi_pho_bien = max(loi_counts, key=loi_counts.get) if loi_counts else None

    return {
        "tong_doanh_thu": tong_doanh_thu,
        "tong_luot_xe": tong_luot_xe,
        "loi_pho_bien": loi_pho_bien,
        "labels": list(doanh_thu_map.keys()),
        "values": list(doanh_thu_map.values())
    }
