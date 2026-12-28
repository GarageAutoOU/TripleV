from flask import render_template, request, redirect, flash, url_for
from eapp import app, dao, login
from eapp.admin import DANH_MUC_LINH_KIEN, quan_ly_required
from eapp.utils import doc_so_tien
from flask_login import current_user, login_required, login_user, logout_user

@login.user_loader
def load_user(user_id):
    return dao.get_user_by_id(user_id)


@app.route("/login", methods=['GET', 'POST'])
def login_view():
    if current_user.is_authenticated:
        return redirect('/')

    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        vai_tro = request.form.get('vai_tro', '')
        user = dao.authentication(username, password, vai_tro)
        if user:
            login_user(user)
            return redirect('/')
        else:
            flash("Tên đăng nhập, mật khẩu hoặc vai trò không đúng!", "danger")
    return render_template("login.html")

@app.route("/register", methods=['GET', 'POST'])
@quan_ly_required
def register_view():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()
        confirm_password = request.form.get('confirm_password', '').strip()
        vai_tro = request.form.get('vai_tro', 'NHAN_VIEN')

        if password != confirm_password:
            flash("Mật khẩu xác nhận không khớp!", "danger")
            return render_template("register.html", username=username, vai_tro=vai_tro)

        avatar = request.files.get('avatar')
        ok, msg = dao.tao_tai_khoan(username, password, vai_tro, avatar)
        flash(msg, "success" if ok else "danger")
        if ok:
            return redirect("/register")
        return render_template("register.html", username=username, vai_tro=vai_tro)

    return render_template("register.html")


@app.route("/logout")
@login_required
def logout_view():
    logout_user()
    return redirect('/login')


@app.route('/')
@login_required
def tong_quan():
    data = dao.lay_tong_quan_dashboard()
    return render_template("tongquan.html", **data)


# ==================== TIẾP NHẬN ====================
@app.route("/tiep-nhan", methods=['GET', 'POST'])
@login_required
def tiep_nhan():
    if request.method == 'POST':
        ok, msg = dao.lap_phieu_tiep_nhan(
            request.form.get('ten_khach_hang'),
            request.form.get('so_dien_thoai'),
            request.form.get('bien_so'),
            request.form.get('loai_xe', 'O_TO'),
            request.form.get('ten_xe'),
            request.form.get('loi_mo_ta')
        )
        flash(msg, 'success' if ok else 'danger')
        return redirect('/tiep-nhan')

    kw = request.args.get('kw', '')
    qd = dao.get_quy_dinh()
    return render_template(
        "tiepnhan.html",
        danh_sach_phieu=dao.load_phieu_tiep_nhan(kw=kw),
        kw=kw,
        so_xe_hom_nay=dao.dem_so_xe_hom_nay(),
        gioi_han_xe=qd.soXeToiDaNgay
    )


# ==================== SỬA CHỮA ====================
@app.route("/sua-chua", methods=['GET'])
@login_required
def sua_chua():
    ma_psc = request.args.get("ma_psc", "")
    phieu_dang_chon = dao.get_phieu_sua_chua_by_ma(ma_psc) if ma_psc else None

    return render_template(
        "suachua.html",
        danh_sach_tiep_nhan_cho=dao.load_tiep_nhan_cho(),
        danh_sach_phieu_sua=dao.load_phieu_sua_chua(),
        phieu_dang_chon=phieu_dang_chon,
        danh_sach_hang_muc=dao.load_hang_muc_sua_chua(),
        danh_sach_linh_kien=dao.load_linh_kien()
    )


@app.route("/sua-chua/tao-tu-tiep-nhan", methods=['POST'])
@login_required
def tao_psc():
    ok, msg, ma_psc = dao.lap_phieu_sua_chua(request.form.get("ma_ptn"))
    flash(msg, 'success' if ok else 'danger')
    return redirect(f"/sua-chua?ma_psc={ma_psc}" if ma_psc else "/sua-chua")


@app.route("/sua-chua/them-dong", methods=['POST'])
@login_required
def them_dong_psc_route():
    ma_psc = request.form.get("ma_psc")
    ok, msg = dao.them_dong_sua_chua(
        ma_psc,
        request.form.get("hang_muc_id"),
        request.form.get("ma_linh_kien"),
        request.form.get("so_luong", 1)
    )
    flash(msg, 'success' if ok else 'danger')
    return redirect(f"/sua-chua?ma_psc={ma_psc}")


@app.route("/sua-chua/xoa-dong/<int:ct_hm_id>", methods=['POST'])
@login_required
def xoa_dong_psc_route(ct_hm_id):
    ok, msg, ma_psc = dao.xoa_dong_sua_chua(ct_hm_id)
    flash(msg, 'success' if ok else 'danger')
    return redirect(f"/sua-chua?ma_psc={ma_psc}" if ma_psc else "/sua-chua")


@app.route("/sua-chua/hoan-tat/<ma_psc>", methods=['POST'])
@login_required
def hoan_tat_psc_route(ma_psc):
    ok, msg = dao.hoan_tat_phieu_sua_chua(ma_psc)
    flash(msg, 'success' if ok else 'danger')
    return redirect(f"/sua-chua?ma_psc={ma_psc}")


# ==================== THU NGÂN ====================
@app.route("/thu-ngan", methods=['GET'])
@login_required
def thu_ngan():
    ma_psc = request.args.get("ma_psc", "")
    ma_hd = request.args.get("ma_hd", "")

    hoa_don_dang_chon = dao.get_hoa_don_by_ma(ma_hd) if (ma_hd and hasattr(dao, "get_hoa_don_by_ma")) else None
    phieu_dang_chon = None

    if hoa_don_dang_chon:
        phieu_dang_chon = hoa_don_dang_chon.phieu_sua_chua
    elif ma_psc:
        psc = dao.get_phieu_sua_chua_by_ma(ma_psc)
        if psc and psc.trangThai == 'Hoàn tất':
            phieu_dang_chon = psc

    qd = dao.get_quy_dinh()
    return render_template(
        "thungan.html",
        danh_sach_cho=dao.load_phieu_sua_cho_thanh_toan(),
        lich_su_hoa_don=dao.load_hoa_don_da_thanh_toan(),
        phieu_dang_chon=phieu_dang_chon,
        hoa_don_dang_chon=hoa_don_dang_chon,
        tien_bang_chu=doc_so_tien(hoa_don_dang_chon.tongTien) if hoa_don_dang_chon else "",
        vat=qd.thueSuatVAT
    )


@app.route("/thu-ngan/thanh-toan", methods=["POST"])
@login_required
def thanh_toan():
    ma_psc = request.form.get("ma_psc")
    pt = request.form.get("phuong_thuc", "TIEN_MAT")
    ok, msg, ma_hd = dao.lap_hoa_don_thanh_toan(ma_psc, pt, current_user.id)
    flash(msg, "success" if ok else "danger")
    if ok and ma_hd:
        return redirect(f"/thu-ngan?ma_hd={ma_hd}")
    return redirect("/thu-ngan")


# ==================== LINH KIỆN & QUY ĐỊNH ====================
@app.route("/linh-kien-quy-dinh", methods=['GET'])
@quan_ly_required
def linh_kien_quy_dinh():
    kw = request.args.get('kw', '')
    danh_muc = request.args.get('danh_muc', '')
    return render_template(
        "linhkien_quydinh.html",
        quy_dinh=dao.get_quy_dinh(),
        danh_sach_linh_kien=dao.load_linh_kien(kw=kw, danh_muc=danh_muc or None),
        danh_muc_list=DANH_MUC_LINH_KIEN,
        danh_muc_chon=danh_muc,
        kw=kw
    )


@app.route("/linh-kien-quy-dinh/luu-quy-dinh", methods=['POST'])
@quan_ly_required
def luu_quy_dinh():
    ok, msg = dao.cap_nhat_quy_dinh(
        request.form.get('so_xe_toi_da'),
        request.form.get('thue_suat_vat')
    )
    flash(msg, 'success' if ok else 'danger')
    return redirect("/linh-kien-quy-dinh")


@app.route("/linh-kien/them", methods=['POST'])
@quan_ly_required
def them_lk():
    ok, msg = dao.them_linh_kien(
        request.form.get('ma_linh_kien'),
        request.form.get('ten_linh_kien'),
        request.form.get('danh_muc'),
        request.form.get('don_gia'),
        request.form.get('so_luong_ton')
    )
    flash(msg, 'success' if ok else 'danger')
    return redirect("/linh-kien-quy-dinh")


@app.route("/linh-kien/sua/<ma_lk>", methods=['POST'])
@quan_ly_required
def sua_lk(ma_lk):
    ok, msg = dao.sua_linh_kien(
        ma_lk,
        request.form.get('ten_linh_kien'),
        request.form.get('danh_muc'),
        request.form.get('don_gia'),
        request.form.get('so_luong_ton')
    )
    flash(msg, 'success' if ok else 'danger')
    return redirect("/linh-kien-quy-dinh")


@app.route("/linh-kien/xoa/<ma_lk>")
@quan_ly_required
def xoa_lk(ma_lk):
    ok, msg = dao.xoa_linh_kien(ma_lk)
    flash(msg, 'success' if ok else 'danger')
    return redirect("/linh-kien-quy-dinh")


# ==================== BÁO CÁO ====================
@app.route("/bao-cao", methods=['GET'])
@quan_ly_required
def bao_cao():
    ky_thong_ke = request.args.get('ky_thong_ke', 'NGAY')
    kieu_bieu_do = request.args.get('kieu_bieu_do', 'cot')
    if kieu_bieu_do not in ('cot', 'tron'):
        kieu_bieu_do = 'cot'
    tu_ngay = request.args.get('tu_ngay', '')
    den_ngay = request.args.get('den_ngay', '')

    if bool(tu_ngay) != bool(den_ngay):
        flash("Vui lòng chọn đủ ngày bắt đầu và ngày kết thúc, hoặc để trống cả hai.", "warning")
        return redirect(url_for(
            "bao_cao",
            ky_thong_ke=ky_thong_ke,
            kieu_bieu_do=kieu_bieu_do,
        ))
    if tu_ngay and den_ngay and tu_ngay > den_ngay:
        flash("Ngày kết thúc phải bằng hoặc sau ngày bắt đầu.", "warning")
        return redirect(url_for(
            "bao_cao",
            ky_thong_ke=ky_thong_ke,
            kieu_bieu_do=kieu_bieu_do,
        ))

    data = dao.thong_ke_bao_cao(tu_ngay or None, den_ngay or None, ky_thong_ke)
    return render_template(
        "baocao.html",
        ky_thong_ke=ky_thong_ke,
        kieu_bieu_do=kieu_bieu_do,
        tu_ngay=tu_ngay,
        den_ngay=den_ngay,
        **data
    )


if __name__ == "__main__":
    with app.app_context():
        app.run(debug=True)
