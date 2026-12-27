from flask import Flask, render_template, request, redirect, flash
from eapp import app, dao, login
from flask_login import login_user, logout_user, current_user, login_required
import cloudinary.uploader



@login.user_loader
def load_user(user_id):
    return dao.get_user_by_id(user_id)


@app.route('/login')
def login_view():
    return render_template('login.html')


@app.route('/login', methods= ['post'])
def login_process():
    username = request.form['username']
    password = request.form['password']
    u = dao.authentication(username=username, password=password)
    if u:
        login_user(user=u)
        return redirect('/')
    else:
        flash('Thong tin dang nhap khong chinh xac!!!', 'danger')
        return redirect("/login")



@app.route("/logout")
def logout_view():
    logout_user()
    return redirect('/login')



@app.route("/")
@login_required
def tong_quan():
    return render_template(
        "tongquan.html",
        ngay_hom_nay="18/12/2026",
        so_xe_hom_nay=0,
        gioi_han_xe=30,
        phieu_dang_sua=0,
        doanh_thu=0,
        vat=5,
        linh_kien_sap_het=0,
        danh_sach_phieu=[],
        labels=[],
        values=[]
    )

@app.route("/tiepnhan")
def tiep_nhan_view():
    return render_template("tiepnhan.html")


@app.route("/tiep-nhan", methods = ['get', 'post'])
def tiep_nhan():
    if request.method == 'POST':
        ten_kh = request.form.get('ten_khach_hang', '')
        bien_so = request.form.get('bien_so', '')
        loai_xe = request.form.get('loai_xe', 'Ô tô')
        ten_xe = request.form.get('ten_xe', '')
        loi_mo_ta = request.form.get('loi_mo_ta', '')
        if not (ten_kh.strip() and bien_so.strip() and ten_xe.strip() and loi_mo_ta.strip()):
            flash('Vui lòng nhập đầy đủ các trường bắt buộc (*)!', 'danger')
        else:
            ok, msg = dao.lap_phieu_tiep_nhan(ten_kh, bien_so, loai_xe, ten_xe, loi_mo_ta)
            flash(msg, 'success' if ok else 'danger')
        return redirect('/tiep-nhan')

    kw = request.args.get('kw', '')
    qd = dao.get_quy_dinh()
    so_xe_hom_nay = dao.dem_so_xe_hom_nay()
    danh_sach_phieu = dao.load_phieu_tiep_nhan(kw=kw)

    return render_template(
        "tiepnhan.html",
        danh_sach_phieu=danh_sach_phieu,
        so_xe_hom_nay=so_xe_hom_nay,
        gioi_han_xe=qd.soXeNhanToiDa,
        kw=kw
    )

# @app.route("/thu-ngan")
# def thu_ngan():
#     return render_template(
#         "thungan.html",
#         vat=5,
#         danh_sach_cho=[],
#         lich_su_hoa_don=[],
#         phieu_dang_chon=None,
#         chi_tiet_linh_kien=[]
#     )

@app.route("/bao-cao")
def bao_cao():
    ky_bao_cao = request.args.get("ky_bao_cao", "tuan")
    tu_ngay = request.args.get("tu_ngay", "")
    den_ngay = request.args.get("den_ngay", "")

    return render_template(
        "baocao.html",
        ky_bao_cao=ky_bao_cao,
        tu_ngay=tu_ngay,
        den_ngay=den_ngay,
        tong_doanh_thu=0,
        tong_luot_xe=0,
        loi_pho_bien="",
        labels=[],
        values=[]
    )

@app.route("/linh-kien-quy-dinh")
def linh_kien_quy_dinh():
    kw = request.args.get("kw", "")
    danh_muc_chon = request.args.get("danh_muc", "")

    # Danh mục mẫu để hiển thị dropdown (sau này lấy từ DB)
    danh_muc_list = [
        {"maDanhMuc": "NHOT", "tenDanhMuc": "Dầu nhớt & Lọc"},
        {"maDanhMuc": "PHANH", "tenDanhMuc": "Phanh & Gầm"},
        {"maDanhMuc": "DIEN", "tenDanhMuc": "Điện & Đánh lửa"},
        {"maDanhMuc": "KHAC", "tenDanhMuc": "Làm mát & Khác"},
    ]

    return render_template(
        "linhkien_quydinh.html",
        kw=kw,
        danh_muc_chon=danh_muc_chon,
        danh_muc_list=danh_muc_list,
        danh_sach_linh_kien=[],
        quy_dinh={"soXeNhan": 30, "tyLeVAT": 5}
    )


#
# @app.route("/sua-chua")
# def sua_chua():
#     return render_template(
#         "suachua.html",
#         danh_sach_tiep_nhan_cho=[],
#         danh_sach_phieu_sua=[],
#         phieu_dang_chon=None,
#         chi_tiet_hang_muc=[],
#         chi_tiet_linh_kien=[],
#         danh_sach_linh_kien=[]
#     )


@app.route("/sua-chua")
@login_required
def sua_chua():
    ma_psc = request.args.get("ma_psc", "")
    danh_sach_tiep_nhan_cho = dao.load_tiep_nhan_cho()
    danh_sach_phieu_sua = dao.load_phieu_sua_chua()
    danh_sach_linh_kien = dao.load_linh_kien()

    phieu_dang_chon = None
    chi_tiet_hang_muc = []
    chi_tiet_linh_kien = []

    if ma_psc:
        row = dao.get_phieu_sua_chua_by_ma(ma_psc)
        if row:
            phieu_dang_chon = row  # Tuple (psc, ptn, kh, xe)
            chi_tiet_hang_muc = dao.load_chi_tiet_hang_muc(row[0].id)
            chi_tiet_linh_kien = dao.load_chi_tiet_linh_kien(row[0].id)

    return render_template(
        "suachua.html",
        danh_sach_tiep_nhan_cho=danh_sach_tiep_nhan_cho,
        danh_sach_phieu_sua=danh_sach_phieu_sua,
        phieu_dang_chon=phieu_dang_chon,
        chi_tiet_hang_muc=chi_tiet_hang_muc,
        chi_tiet_linh_kien=chi_tiet_linh_kien,
        danh_sach_linh_kien=danh_sach_linh_kien
    )


@app.route("/sua-chua/tao-tu-tiep-nhan", methods=['POST'])
@login_required
def tao_psc_tu_tiep_nhan():
    ma_ptn = request.form.get("ma_ptn", "")
    ok, msg, ma_psc = dao.lap_phieu_sua_chua(ma_ptn)
    flash(msg, 'success' if ok else 'danger')
    return redirect(f"/sua-chua?ma_psc={ma_psc}" if ma_psc else "/sua-chua")


@app.route("/sua-chua/lap-phieu/<ma_ptn>")
@login_required
def lap_psc_tu_link(ma_ptn):
    ok, msg, ma_psc = dao.lap_phieu_sua_chua(ma_ptn)
    flash(msg, 'success' if ok else 'danger')
    return redirect(f"/sua-chua?ma_psc={ma_psc}" if ma_psc else "/sua-chua")


@app.route("/sua-chua/them-hang-muc", methods=['POST'])
@login_required
def them_hang_muc():
    ma_psc = request.form.get("ma_psc", "")
    ten_hm = request.form.get("ten_hang_muc", "")
    tien_cong = request.form.get("tien_cong", 0)
    ok, msg = dao.them_hang_muc(ma_psc, ten_hm, tien_cong)
    flash(msg, 'success' if ok else 'danger')
    return redirect(f"/sua-chua?ma_psc={ma_psc}")


@app.route("/sua-chua/xoa-hang-muc/<int:hm_id>", methods=['POST'])
@login_required
def xoa_hang_muc(hm_id):
    ok, msg, ma_psc = dao.xoa_hang_muc(hm_id)
    flash(msg, 'success' if ok else 'danger')
    return redirect(f"/sua-chua?ma_psc={ma_psc}" if ma_psc else "/sua-chua")


@app.route("/sua-chua/them-linh-kien", methods=['POST'])
@login_required
def them_linh_kien():
    ma_psc = request.form.get("ma_psc", "")
    ma_lk = request.form.get("ma_linh_kien", "")
    so_luong = request.form.get("so_luong", 1)
    ok, msg = dao.them_linh_kien_psc(ma_psc, ma_lk, so_luong)
    flash(msg, 'success' if ok else 'danger')
    return redirect(f"/sua-chua?ma_psc={ma_psc}")


@app.route("/sua-chua/xoa-linh-kien/<int:ct_id>", methods=['POST'])
@login_required
def xoa_linh_kien(ct_id):
    ok, msg, ma_psc = dao.xoa_linh_kien_psc(ct_id)
    flash(msg, 'success' if ok else 'danger')
    return redirect(f"/sua-chua?ma_psc={ma_psc}" if ma_psc else "/sua-chua")

@app.route("/thu-ngan")
@login_required
def thu_ngan():
    qd = dao.get_quy_dinh()
    ma_psc = request.args.get("ma_psc", "").strip()

    danh_sach_cho = dao.load_phieu_cho_thanh_toan()
    lich_su_hoa_don = dao.load_lich_su_hoa_don()

    phieu_dang_chon = None
    chi_tiet_linh_kien = []
    if ma_psc:
        phieu_dang_chon, chi_tiet_linh_kien = dao.get_chi_tiet_lap_hoa_don(ma_psc)

    return render_template(
        "thungan.html",
        vat=qd.tyLeVAT,
        danh_sach_cho=danh_sach_cho,
        lich_su_hoa_don=lich_su_hoa_don,
        phieu_dang_chon=phieu_dang_chon,
        chi_tiet_linh_kien=chi_tiet_linh_kien
    )


@app.route("/thu-ngan/thanh-toan", methods=["POST"])
@login_required
def thu_ngan_thanh_toan():
    ma_psc = request.form.get("ma_psc", "").strip()
    phuong_thuc = request.form.get("phuong_thuc", "TIEN_MAT")

    if not ma_psc:
        flash("Vui lòng chọn phiếu sửa cần thanh toán!", "danger")
        return redirect("/thu-ngan")

    thu_ngan_id = current_user.id if current_user.is_authenticated else None
    ok, msg, ma_hd = dao.lap_hoa_don_thanh_toan(ma_psc, phuong_thuc, thu_ngan_id)
    flash(msg, "success" if ok else "danger")
    return redirect("/thu-ngan")

if __name__ == "__main__":

    with app.app_context():
        app.run(debug=True)
