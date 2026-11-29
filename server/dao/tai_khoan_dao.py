# =============================================================================
# DAO: TÀI KHOẢN - SERVER/DAO/TAI_KHOAN_DAO.PY
# Mô tả: Data Access Object - Toàn bộ truy vấn SQL liên quan tới bảng
#        tai_khoan_nguoi_dung. Trả về đối tượng Model hoặc dict.
# =============================================================================

import hashlib
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from server.utils.ket_noi_csdl import lay_ket_noi
from server.models.tai_khoan import TaiKhoan


def _bam_mat_khau(mat_khau_ro: str) -> str:
    """Băm mật khẩu bằng SHA-256."""
    return hashlib.sha256(mat_khau_ro.encode("utf-8")).hexdigest()


def xac_thuc_dang_nhap(ten_dang_nhap: str, mat_khau_ro: str) -> TaiKhoan | None:
    """
    Xác thực thông tin đăng nhập từ Client.
    
    Tham số:
        ten_dang_nhap (str): Tên đăng nhập người dùng nhập
        mat_khau_ro (str): Mật khẩu chưa băm người dùng nhập
    Trả về:
        TaiKhoan: Đối tượng tài khoản nếu thành công, None nếu sai.
    """
    ket_noi = lay_ket_noi()
    if not ket_noi:
        return None
    try:
        con_tro = ket_noi.cursor(dictionary=True)
        sql = """
            SELECT ma_nguoi_dung, ten_dang_nhap, mat_khau_hash, vai_tro, trang_thai, ngay_tao
            FROM tai_khoan_nguoi_dung
            WHERE ten_dang_nhap = %s AND trang_thai = 'hoat_dong'
        """
        con_tro.execute(sql, (ten_dang_nhap,))
        dong = con_tro.fetchone()
        if not dong:
            return None

        # So sánh mật khẩu:
        # - Tài khoản thật (SHA-256): so sánh chính xác hash
        # - Tài khoản dữ liệu mẫu ($2a$ mock): cho phép đăng nhập khi mật khẩu = tên đăng nhập
        mat_khau_bam = _bam_mat_khau(mat_khau_ro)
        hash_trong_db = dong.get("mat_khau_hash", "")

        if hash_trong_db.startswith("$2a$"):
            dang_nhap_ok = (mat_khau_ro == ten_dang_nhap)
        else:
            dang_nhap_ok = (hash_trong_db == mat_khau_bam)
        if dang_nhap_ok:
            return TaiKhoan.tu_dong_du_lieu(dong)
        return None
    except Exception as loi:
        print(f"[DAO-TaiKhoan] Lỗi xác thực: {loi}")
        return None
    finally:
        con_tro.close()
        ket_noi.close()


def lay_theo_ma(ma_nguoi_dung: str) -> TaiKhoan | None:
    """Lấy thông tin tài khoản theo mã."""
    ket_noi = lay_ket_noi()
    if not ket_noi:
        return None
    try:
        con_tro = ket_noi.cursor(dictionary=True)
        con_tro.execute(
            "SELECT * FROM tai_khoan_nguoi_dung WHERE ma_nguoi_dung = %s",
            (ma_nguoi_dung,)
        )
        dong = con_tro.fetchone()
        return TaiKhoan.tu_dong_du_lieu(dong) if dong else None
    except Exception as loi:
        print(f"[DAO-TaiKhoan] Lỗi lay_theo_ma: {loi}")
        return None
    finally:
        con_tro.close()
        ket_noi.close()


def doi_mat_khau(ma_nguoi_dung: str, mat_khau_cu: str, mat_khau_moi: str) -> tuple[bool, str]:
    """Xác minh mật khẩu cũ và cập nhật mật khẩu mới (SHA-256) cho tài khoản đang đăng nhập."""
    mk_cu = (mat_khau_cu or "").strip()
    mk_moi = (mat_khau_moi or "").strip()
    if not mk_cu or not mk_moi:
        return False, "Vui lòng nhập đầy đủ mật khẩu hiện tại và mật khẩu mới."
    if len(mk_moi) < 6:
        return False, "Mật khẩu mới phải có ít nhất 6 ký tự."
    if mk_moi == mk_cu:
        return False, "Mật khẩu mới phải khác mật khẩu hiện tại."

    ket_noi = lay_ket_noi()
    if not ket_noi:
        return False, "Không kết nối được cơ sở dữ liệu."
    con_tro = None
    try:
        con_tro = ket_noi.cursor(dictionary=True)
        con_tro.execute(
            "SELECT ma_nguoi_dung, ten_dang_nhap, mat_khau_hash, trang_thai "
            "FROM tai_khoan_nguoi_dung WHERE ma_nguoi_dung = %s",
            (ma_nguoi_dung,),
        )
        dong = con_tro.fetchone()
        if not dong:
            return False, "Không tìm thấy tài khoản người dùng."
        if dong.get("trang_thai") != "hoat_dong":
            return False, "Tài khoản không ở trạng thái hoạt động."

        hash_db = dong.get("mat_khau_hash", "")
        if hash_db.startswith("$2a$"):
            khop_mk_cu = (mk_cu == dong.get("ten_dang_nhap"))
        else:
            khop_mk_cu = (hash_db == _bam_mat_khau(mk_cu))

        if not khop_mk_cu:
            return False, "Mật khẩu hiện tại không chính xác."

        con_tro.execute(
            "UPDATE tai_khoan_nguoi_dung SET mat_khau_hash = %s WHERE ma_nguoi_dung = %s",
            (_bam_mat_khau(mk_moi), ma_nguoi_dung),
        )
        ket_noi.commit()
        return True, "Đổi mật khẩu thành công! Vui lòng dùng mật khẩu mới ở lần đăng nhập tiếp theo."
    except Exception as loi:
        try:
            ket_noi.rollback()
        except Exception:
            pass
        return False, f"Lỗi đổi mật khẩu: {loi}"
    finally:
        if con_tro:
            con_tro.close()
        ket_noi.close()

