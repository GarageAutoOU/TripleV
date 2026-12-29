from eapp import app, db
from eapp.models import HangMucSuaChua, LinhKien, QuyDinh, User, VaiTro
from sqlalchemy import inspect, text


def avatar():
    inspector = inspect(db.engine)
    if not inspector.has_table(User.__tablename__):
        return

    cot_hien_co = {cot["name"].lower() for cot in inspector.get_columns(User.__tablename__)}
    if "avatar" not in cot_hien_co:
        db.session.execute(text("ALTER TABLE `user` ADD COLUMN `avatar` VARCHAR(500) NULL"))
        db.session.commit()


def khoi_tao_du_lieu():
    import hashlib

    with app.app_context():
        # Chỉ tạo bảng còn thiếu, không xóa dữ liệu đang có.
        db.create_all()
        avatar()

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
        linh_kien = {lk.maLinhKien for lk in LinhKien.query.all()}
        for ma, ten, danh_muc, don_gia, so_luong in linh_kien_mau:
            if ma not in linh_kien:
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
        print("Đã tạo các bảng  dữ liệu mẫu thành công!")


if __name__ == "__main__":
    khoi_tao_du_lieu()
