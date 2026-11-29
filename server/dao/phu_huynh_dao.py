# =============================================================================
# DAO: PHỤ HUYNH - SERVER/DAO/PHU_HUYNH_DAO.PY
# =============================================================================

import hashlib
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from server.utils.ket_noi_csdl import lay_ket_noi
from server.models.phu_huynh import PhuHuynh
from server.dao.danh_muc_dao import sinh_ma_tu_dong, dam_bao_cot_tai_khoan_nullable


def lay_tat_ca() -> list[PhuHuynh]:
    """Lấy danh sách tất cả phụ huynh."""
    ket_noi = lay_ket_noi()
    if not ket_noi:
        return []
    con_tro = None
    try:
        con_tro = ket_noi.cursor(dictionary=True)
        con_tro.execute(
            """
            SELECT ph.*, tk.ten_dang_nhap
            FROM phu_huynh ph
            LEFT JOIN tai_khoan_nguoi_dung tk ON ph.ma_nguoi_dung = tk.ma_nguoi_dung
            ORDER BY ph.ngay_tao DESC, ph.ho_ten_phu_huynh
            """
        )
        return [PhuHuynh.tu_dong_du_lieu(d) for d in con_tro.fetchall()]
    except Exception as loi:
        print(f"[DAO-PhuHuynh] Lỗi lay_tat_ca: {loi}")
        return []
    finally:
        if con_tro:
            con_tro.close()
        ket_noi.close()


def them_moi_kem_tai_khoan(ho_ten: str, so_dien_thoai: str, email: str = None,
                           dia_chi: str = None, nghe_nghiep: str = None) -> tuple[bool, str, PhuHuynh | None]:
    """Thêm hồ sơ phụ huynh để tiếp nhận nhu cầu (chưa tạo tài khoản cho tới khi chốt đăng ký)."""
    ma_ph = sinh_ma_tu_dong("phu_huynh", "ma_phu_huynh", "PH", 3)

    ket_noi = lay_ket_noi()
    if not ket_noi:
        return False, "Không kết nối được CSDL.", None
    con_tro = None
    try:
        con_tro = ket_noi.cursor()
        dam_bao_cot_tai_khoan_nullable(con_tro)
        con_tro.execute("SELECT ma_phu_huynh FROM phu_huynh WHERE so_dien_thoai = %s", (so_dien_thoai,))
        da_co = con_tro.fetchone()
        if da_co:
            return False, f"Số điện thoại {so_dien_thoai} đã có hồ sơ phụ huynh ({da_co[0]}).", None

        con_tro.execute(
            """
            INSERT INTO phu_huynh (ma_phu_huynh, ma_nguoi_dung, ho_ten_phu_huynh, so_dien_thoai, email, dia_chi, nghe_nghiep)
            VALUES (%s, NULL, %s, %s, %s, %s, %s)
            """,
            (ma_ph, ho_ten, so_dien_thoai, email or None, dia_chi or None, nghe_nghiep or None)
        )
        ket_noi.commit()
        ph = PhuHuynh(ma_ph, None, ho_ten, so_dien_thoai, email, dia_chi, nghe_nghiep)
        return True, f"Thêm phụ huynh {ho_ten} ({ma_ph}) thành công. Tài khoản sẽ được cấp khi chốt & hoàn tất đăng ký.", ph
    except Exception as loi:
        ket_noi.rollback()
        print(f"[DAO-PhuHuynh] Lỗi them_moi_kem_tai_khoan: {loi}")
        return False, f"Lỗi lưu phụ huynh: {loi}", None
    finally:
        if con_tro:
            con_tro.close()
        ket_noi.close()

