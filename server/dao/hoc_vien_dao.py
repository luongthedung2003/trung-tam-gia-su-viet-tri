# =============================================================================
# DAO: HỌC VIÊN - SERVER/DAO/HOC_VIEN_DAO.PY
# =============================================================================

import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from server.utils.ket_noi_csdl import lay_ket_noi
from server.models.hoc_vien import HocVien


def lay_tat_ca(trang_thai: str = None) -> list[HocVien]:
    """
    Lấy danh sách tất cả học viên, tùy chọn lọc theo trạng thái.
    
    Tham số:
        trang_thai (str): Lọc theo trạng thái (dang_hoc, tam_dung, da_thoi_hoc). None = lấy tất cả.
    Trả về:
        list[HocVien]: Danh sách đối tượng HocVien
    """
    ket_noi = lay_ket_noi()
    if not ket_noi:
        return []
    try:
        con_tro = ket_noi.cursor(dictionary=True)
        if trang_thai:
            con_tro.execute(
                """
                SELECT hv.*, tk.ten_dang_nhap, ph.so_dien_thoai AS sdt_phu_huynh
                FROM hoc_vien hv
                LEFT JOIN tai_khoan_nguoi_dung tk ON hv.ma_tai_khoan = tk.ma_nguoi_dung
                LEFT JOIN phu_huynh ph ON hv.ma_phu_huynh = ph.ma_phu_huynh
                WHERE hv.trang_thai = %s
                ORDER BY hv.ho_ten_hoc_vien
                """,
                (trang_thai,)
            )
        else:
            con_tro.execute(
                """
                SELECT hv.*, tk.ten_dang_nhap, ph.so_dien_thoai AS sdt_phu_huynh
                FROM hoc_vien hv
                LEFT JOIN tai_khoan_nguoi_dung tk ON hv.ma_tai_khoan = tk.ma_nguoi_dung
                LEFT JOIN phu_huynh ph ON hv.ma_phu_huynh = ph.ma_phu_huynh
                ORDER BY hv.ho_ten_hoc_vien
                """
            )
        danh_sach = con_tro.fetchall()
        return [HocVien.tu_dong_du_lieu(d) for d in danh_sach]
    except Exception as loi:
        print(f"[DAO-HocVien] Lỗi lay_tat_ca: {loi}")
        return []
    finally:
        con_tro.close()
        ket_noi.close()


def lay_theo_ma(ma_hoc_vien: str) -> HocVien | None:
    """Lấy 1 học viên theo mã."""
    ket_noi = lay_ket_noi()
    if not ket_noi:
        return None
    try:
        con_tro = ket_noi.cursor(dictionary=True)
        con_tro.execute("SELECT * FROM hoc_vien WHERE ma_hoc_vien = %s", (ma_hoc_vien,))
        dong = con_tro.fetchone()
        return HocVien.tu_dong_du_lieu(dong) if dong else None
    except Exception as loi:
        print(f"[DAO-HocVien] Lỗi lay_theo_ma: {loi}")
        return None
    finally:
        con_tro.close()
        ket_noi.close()


def lay_theo_phu_huynh(ma_phu_huynh: str) -> list[HocVien]:
    """Lấy danh sách học viên của 1 phụ huynh (dùng cho màn hình Phụ Huynh)."""
    ket_noi = lay_ket_noi()
    if not ket_noi:
        return []
    try:
        con_tro = ket_noi.cursor(dictionary=True)
        con_tro.execute(
            "SELECT * FROM hoc_vien WHERE ma_phu_huynh = %s ORDER BY ho_ten_hoc_vien",
            (ma_phu_huynh,)
        )
        danh_sach = con_tro.fetchall()
        return [HocVien.tu_dong_du_lieu(d) for d in danh_sach]
    except Exception as loi:
        print(f"[DAO-HocVien] Lỗi lay_theo_phu_huynh: {loi}")
        return []
    finally:
        con_tro.close()
        ket_noi.close()


def them_moi(hoc_vien: HocVien) -> bool:
    """
    Thêm mới 1 học viên vào CSDL.
    
    Tham số:
        hoc_vien (HocVien): Đối tượng học viên cần thêm
    Trả về:
        bool: True nếu thành công, False nếu thất bại.
    """
    ket_noi = lay_ket_noi()
    if not ket_noi:
        return False
    try:
        con_tro = ket_noi.cursor()
        sql = """
            INSERT INTO hoc_vien
                (ma_hoc_vien, ma_phu_huynh, ma_tai_khoan, ho_ten_hoc_vien,
                 ngay_sinh, gioi_tinh, truong_hoc, ma_khoi,
                 hoc_luc_hien_tai, ghi_chu_tinh_cach, ngay_nhap_hoc, trang_thai)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """
        gia_tri = (
            hoc_vien.ma_hoc_vien, hoc_vien.ma_phu_huynh, hoc_vien.ma_tai_khoan,
            hoc_vien.ho_ten_hoc_vien, hoc_vien.ngay_sinh, hoc_vien.gioi_tinh,
            hoc_vien.truong_hoc, hoc_vien.ma_khoi, hoc_vien.hoc_luc_hien_tai,
            hoc_vien.ghi_chu_tinh_cach, hoc_vien.ngay_nhap_hoc, hoc_vien.trang_thai
        )
        con_tro.execute(sql, gia_tri)
        ket_noi.commit()
        return True
    except Exception as loi:
        ket_noi.rollback()
        print(f"[DAO-HocVien] Lỗi them_moi: {loi}")
        return False
    finally:
        con_tro.close()
        ket_noi.close()


def cap_nhat_trang_thai(ma_hoc_vien: str, trang_thai_moi: str) -> bool:
    """Cập nhật trạng thái học viên."""
    ket_noi = lay_ket_noi()
    if not ket_noi:
        return False
    con_tro = None
    try:
        con_tro = ket_noi.cursor()
        con_tro.execute("SELECT 1 FROM hoc_vien WHERE ma_hoc_vien = %s", (ma_hoc_vien,))
        if not con_tro.fetchone():
            return False
        con_tro.execute(
            "UPDATE hoc_vien SET trang_thai = %s WHERE ma_hoc_vien = %s",
            (trang_thai_moi, ma_hoc_vien)
        )
        ket_noi.commit()
        return True
    except Exception as loi:
        ket_noi.rollback()
        print(f"[DAO-HocVien] Lỗi cap_nhat_trang_thai: {loi}")
        return False
    finally:
        if con_tro:
            con_tro.close()
        ket_noi.close()


def cap_nhat_ho_so(ma_hoc_vien: str, du_lieu: dict) -> bool:
    """Cập nhật thông tin hồ sơ học viên."""
    ket_noi = lay_ket_noi()
    if not ket_noi:
        return False
    con_tro = None
    try:
        con_tro = ket_noi.cursor()
        con_tro.execute("SELECT 1 FROM hoc_vien WHERE ma_hoc_vien = %s", (ma_hoc_vien,))
        if not con_tro.fetchone():
            return False
        con_tro.execute(
            """
            UPDATE hoc_vien
            SET ho_ten_hoc_vien = %s, truong_hoc = %s, ma_khoi = %s,
                hoc_luc_hien_tai = %s, ghi_chu_tinh_cach = %s
            WHERE ma_hoc_vien = %s
            """,
            (
                du_lieu.get("ho_ten_hoc_vien"),
                du_lieu.get("truong_hoc") or None,
                du_lieu.get("ma_khoi"),
                du_lieu.get("hoc_luc_hien_tai", "trung_binh"),
                du_lieu.get("ghi_chu_tinh_cach") or None,
                ma_hoc_vien
            )
        )
        ket_noi.commit()
        return True
    except Exception as loi:
        ket_noi.rollback()
        print(f"[DAO-HocVien] Lỗi cap_nhat_ho_so: {loi}")
        return False
    finally:
        if con_tro:
            con_tro.close()
        ket_noi.close()

