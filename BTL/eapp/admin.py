from functools import wraps

from flask import flash, redirect
from flask_login import current_user, login_required

from eapp.models import VaiTro


DANH_MUC_LINH_KIEN = [
    {"maDanhMuc": "DONG_CO", "tenDanhMuc": "Động cơ"},
    {"maDanhMuc": "DIEN", "tenDanhMuc": "Hệ thống điện"},
    {"maDanhMuc": "PHANH", "tenDanhMuc": "Phanh / Lốp"},
    {"maDanhMuc": "KHAC", "tenDanhMuc": "Khác"},
]


def quan_ly_required(function):
    """Chỉ cho tài khoản có vai trò QUAN_LY mở route quản trị."""

    @wraps(function)
    @login_required
    def decorated_function(*args, **kwargs):
        if current_user.vaiTro != VaiTro.QUAN_LY:
            flash("Bạn không có quyền truy cập chức năng này (chỉ dành cho Quản lý).", "danger")
            return redirect("/")
        return function(*args, **kwargs)

    return decorated_function
