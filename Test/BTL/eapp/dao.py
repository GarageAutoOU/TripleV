from eapp import app, db
import hashlib
from eapp.model import User, PhieuTiepNhan, QuyDinh, KhachHang, Xe, PhieuSuaChua, ChiTietHangMuc, ChiTietLinhKien, LinhKien
import cloudinary.uploader
from datetime import date,datetime
from sqlalchemy import or_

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


# if __name__ =='__main__':
#     with app.app_context():
#         print(load_phieu_tiep_nhan(kw))


