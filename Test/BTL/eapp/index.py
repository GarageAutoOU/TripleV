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

@app.route("/thu-ngan")
def thu_ngan():
    return render_template(
        "thungan.html",
        vat=5,
        danh_sach_cho=[],
        lich_su_hoa_don=[],
        phieu_dang_chon=None,
        chi_tiet_linh_kien=[]
    )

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



@app.route("/sua-chua")
def sua_chua():
    return render_template(
        "suachua.html",
        danh_sach_tiep_nhan_cho=[],
        danh_sach_phieu_sua=[],
        phieu_dang_chon=None,
        chi_tiet_hang_muc=[],
        chi_tiet_linh_kien=[],
        danh_sach_linh_kien=[]
    )


if __name__ == "__main__":

    with app.app_context():
        app.run(debug=True)
