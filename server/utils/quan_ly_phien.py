# =============================================================================
# QUẢN LÝ PHIÊN ĐĂNG NHẬP - SERVER/UTILS/QUAN_LY_PHIEN.PY
# Mô tả: Tạo, lưu trữ, kiểm tra và hủy token phiên đăng nhập.
#        Lưu trong RAM (dict) - đủ cho demo học phần.
# =============================================================================

import secrets
import time
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from common.cau_hinh import DO_DAI_TOKEN, THOI_GIAN_SONG_TOKEN

# ─────────────────────────────────────────────────────
# KHO LƯU PHIÊN - Dictionary trong RAM
# key   = token (chuỗi hex 64 ký tự)
# value = dict thông tin phiên
# ─────────────────────────────────────────────────────
_kho_phien: dict = {}


def tao_phien(ma_nguoi_dung: str, vai_tro: str, dia_chi_ip: str) -> str:
    """
    Tạo token phiên mới khi người dùng đăng nhập thành công.
    
    Tham số:
        ma_nguoi_dung (str): Mã tài khoản (USR001, USR_ADMIN...)
        vai_tro (str): Vai trò hệ thống (admin, cskh, gia_su, phu_huynh...)
        dia_chi_ip (str): Địa chỉ IP Client đăng nhập
    Trả về:
        str: Token phiên duy nhất 64 ký tự hex
    """
    token = secrets.token_hex(DO_DAI_TOKEN // 2)
    _kho_phien[token] = {
        "ma_nguoi_dung": ma_nguoi_dung,
        "vai_tro": vai_tro,
        "dia_chi_ip": dia_chi_ip,
        "thoi_gian_tao": time.time(),
        "thoi_gian_het_han": time.time() + THOI_GIAN_SONG_TOKEN
    }
    return token


def kiem_tra_phien(token: str) -> dict | None:
    """
    Kiểm tra token phiên có hợp lệ và chưa hết hạn không.
    
    Tham số:
        token (str): Token phiên cần kiểm tra
    Trả về:
        dict: Thông tin phiên nếu hợp lệ, None nếu không hợp lệ hoặc hết hạn.
    """
    phien = _kho_phien.get(token)
    if phien is None:
        return None
    if time.time() > phien["thoi_gian_het_han"]:
        # Token hết hạn → xóa khỏi kho
        del _kho_phien[token]
        return None
    return phien


def huy_phien(token: str) -> bool:
    """
    Hủy token phiên khi người dùng đăng xuất.
    
    Tham số:
        token (str): Token cần hủy
    Trả về:
        bool: True nếu hủy thành công, False nếu token không tồn tại.
    """
    if token in _kho_phien:
        del _kho_phien[token]
        return True
    return False


def lay_so_phien_hien_tai() -> int:
    """Trả về số phiên đang hoạt động (dùng cho Server Dashboard)."""
    # Dọn dẹp phiên hết hạn trước khi đếm
    thoi_gian_hien_tai = time.time()
    het_han = [t for t, p in _kho_phien.items() if thoi_gian_hien_tai > p["thoi_gian_het_han"]]
    for t in het_han:
        del _kho_phien[t]
    return len(_kho_phien)


def lay_danh_sach_phien() -> list:
    """Trả về danh sách thông tin các phiên đang hoạt động (cho Dashboard)."""
    thoi_gian_hien_tai = time.time()
    return [
        {
            "ma_nguoi_dung": p["ma_nguoi_dung"],
            "vai_tro": p["vai_tro"],
            "dia_chi_ip": p["dia_chi_ip"],
            "thoi_gian_con_lai_giay": max(0, int(p["thoi_gian_het_han"] - thoi_gian_hien_tai))
        }
        for t, p in _kho_phien.items()
        if thoi_gian_hien_tai <= p["thoi_gian_het_han"]
    ]

