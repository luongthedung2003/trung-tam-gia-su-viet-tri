# =============================================================================
# DAO: NHU CẦU TUYỂN SINH - SERVER/DAO/NHU_CAU_DAO.PY
# =============================================================================

import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from server.utils.ket_noi_csdl import lay_ket_noi
from server.models.nhu_cau import NhuCauTuyenSinh


def _dam_bao_cot_ghi_chu_tu_van(con_tro):
    """Đảm bảo bảng nhu_cau_tuyen_sinh có cột ghi_chu_tu_van lưu lịch sử chăm sóc CSKH."""
    con_tro.execute("SHOW COLUMNS FROM `nhu_cau_tuyen_sinh` LIKE 'ghi_chu_tu_van'")
    if not con_tro.fetchone():
        con_tro.execute(
            "ALTER TABLE `nhu_cau_tuyen_sinh` ADD COLUMN `ghi_chu_tu_van` TEXT NULL AFTER `muc_tieu_hoc_tap`"
        )


def lay_tat_ca(trang_thai: str = None, ma_nhan_vien_cskh: str = None) -> list[NhuCauTuyenSinh]:
    """
    Lấy danh sách nhu cầu tuyển sinh kèm thông tin Phụ huynh (họ tên, SĐT, email, địa chỉ) và CSKH phụ trách.
    """
    ket_noi = lay_ket_noi()
    if not ket_noi:
        return []
    con_tro = None
    try:
        con_tro = ket_noi.cursor(dictionary=True)
        _dam_bao_cot_ghi_chu_tu_van(con_tro)
        dieu_kien = []
        gia_tri = []
        if trang_thai:
            dieu_kien.append("nc.trang_thai = %s")
            gia_tri.append(trang_thai)
        if ma_nhan_vien_cskh:
            dieu_kien.append("nc.ma_nhan_vien_cskh = %s")
            gia_tri.append(ma_nhan_vien_cskh)

        sql = """
            SELECT nc.*,
                   ph.ho_ten_phu_huynh, ph.so_dien_thoai AS sdt_phu_huynh,
                   ph.email AS email_phu_huynh, ph.dia_chi AS dia_chi_phu_huynh,
                   nv.ho_ten AS ten_nhan_vien_cskh
            FROM nhu_cau_tuyen_sinh nc
            LEFT JOIN phu_huynh ph ON nc.ma_phu_huynh = ph.ma_phu_huynh
            LEFT JOIN nhan_vien nv ON nc.ma_nhan_vien_cskh = nv.ma_nhan_vien
        """
        if dieu_kien:
            sql += " WHERE " + " AND ".join(dieu_kien)
        sql += " ORDER BY nc.ngay_tao DESC"

        con_tro.execute(sql, gia_tri)
        return [NhuCauTuyenSinh.tu_dong_du_lieu(d) for d in con_tro.fetchall()]
    except Exception as loi:
        print(f"[DAO-NhuCau] Lỗi lay_tat_ca: {loi}")
        return []
    finally:
        if con_tro:
            con_tro.close()
        ket_noi.close()


def lay_theo_ma(ma_nhu_cau: str) -> NhuCauTuyenSinh | None:
    """Lấy 1 nhu cầu theo mã kèm thông tin Phụ huynh & CSKH phụ trách."""
    ket_noi = lay_ket_noi()
    if not ket_noi:
        return None
    con_tro = None
    try:
        con_tro = ket_noi.cursor(dictionary=True)
        _dam_bao_cot_ghi_chu_tu_van(con_tro)
        con_tro.execute(
            """
            SELECT nc.*,
                   ph.ho_ten_phu_huynh, ph.so_dien_thoai AS sdt_phu_huynh,
                   ph.email AS email_phu_huynh, ph.dia_chi AS dia_chi_phu_huynh,
                   nv.ho_ten AS ten_nhan_vien_cskh
            FROM nhu_cau_tuyen_sinh nc
            LEFT JOIN phu_huynh ph ON nc.ma_phu_huynh = ph.ma_phu_huynh
            LEFT JOIN nhan_vien nv ON nc.ma_nhan_vien_cskh = nv.ma_nhan_vien
            WHERE nc.ma_nhu_cau = %s
            """,
            (ma_nhu_cau,),
        )
        dong = con_tro.fetchone()
        return NhuCauTuyenSinh.tu_dong_du_lieu(dong) if dong else None
    except Exception as loi:
        print(f"[DAO-NhuCau] Lỗi lay_theo_ma: {loi}")
        return None
    finally:
        if con_tro:
            con_tro.close()
        ket_noi.close()


def them_moi(nhu_cau: NhuCauTuyenSinh) -> bool:
    """Thêm mới 1 nhu cầu tuyển sinh."""
    ket_noi = lay_ket_noi()
    if not ket_noi:
        return False
    con_tro = None
    try:
        con_tro = ket_noi.cursor()
        sql = """
            INSERT INTO nhu_cau_tuyen_sinh
                (ma_nhu_cau, ma_phu_huynh, ten_hoc_vien_du_tuyen, ma_khoi, ma_mon,
                 muc_tieu_hoc_tap, hinh_thuc_hoc, so_buoi_tuan, khung_gio_mong_muon,
                 hoc_phi_du_kien, kenh_tiep_nhan, ma_nhan_vien_cskh, trang_thai)
            VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
        """
        gia_tri = (
            nhu_cau.ma_nhu_cau, nhu_cau.ma_phu_huynh, nhu_cau.ten_hoc_vien_du_tuyen,
            nhu_cau.ma_khoi, nhu_cau.ma_mon, nhu_cau.muc_tieu_hoc_tap,
            nhu_cau.hinh_thuc_hoc, nhu_cau.so_buoi_tuan, nhu_cau.khung_gio_mong_muon,
            nhu_cau.hoc_phi_du_kien, nhu_cau.kenh_tiep_nhan,
            nhu_cau.ma_nhan_vien_cskh, nhu_cau.trang_thai
        )
        con_tro.execute(sql, gia_tri)
        ket_noi.commit()
        return True
    except Exception as loi:
        ket_noi.rollback()
        print(f"[DAO-NhuCau] Lỗi them_moi: {loi}")
        return False
    finally:
        if con_tro:
            con_tro.close()
        ket_noi.close()


def cap_nhat_thong_tin(ma_nhu_cau: str, du_lieu: dict) -> bool:
    """Cập nhật thông tin chi tiết nhu cầu tuyển sinh."""
    ket_noi = lay_ket_noi()
    if not ket_noi:
        return False
    con_tro = None
    try:
        con_tro = ket_noi.cursor()
        con_tro.execute("SELECT 1 FROM nhu_cau_tuyen_sinh WHERE ma_nhu_cau = %s", (ma_nhu_cau,))
        if not con_tro.fetchone():
            return False
        con_tro.execute(
            """
            UPDATE nhu_cau_tuyen_sinh
            SET ten_hoc_vien_du_tuyen = %s, ma_khoi = %s, ma_mon = %s,
                hinh_thuc_hoc = %s, so_buoi_tuan = %s, khung_gio_mong_muon = %s,
                hoc_phi_du_kien = %s, muc_tieu_hoc_tap = %s
            WHERE ma_nhu_cau = %s
            """,
            (
                du_lieu.get("ten_hoc_vien_du_tuyen"),
                du_lieu.get("ma_khoi"),
                du_lieu.get("ma_mon"),
                du_lieu.get("hinh_thuc_hoc", "tai_trung_tam"),
                int(du_lieu.get("so_buoi_tuan") or 2),
                du_lieu.get("khung_gio_mong_muon") or None,
                float(du_lieu.get("hoc_phi_du_kien") or 0),
                du_lieu.get("muc_tieu_hoc_tap") or None,
                ma_nhu_cau
            )
        )
        ket_noi.commit()
        return True
    except Exception as loi:
        ket_noi.rollback()
        print(f"[DAO-NhuCau] Lỗi cap_nhat_thong_tin: {loi}")
        return False
    finally:
        if con_tro:
            con_tro.close()
        ket_noi.close()


def cap_nhat_trang_thai(
    ma_nhu_cau: str,
    trang_thai_moi: str,
    ma_nhan_vien: str = None,
    ghi_chu_tu_van: str = None,
) -> bool:
    """Cập nhật trạng thái xử lý nhu cầu, gán nhân viên CSKH và lưu ghi chú tư vấn."""
    from datetime import datetime
    ket_noi = lay_ket_noi()
    if not ket_noi:
        return False
    con_tro = None
    try:
        con_tro = ket_noi.cursor(dictionary=True)
        _dam_bao_cot_ghi_chu_tu_van(con_tro)
        con_tro.execute(
            "SELECT trang_thai, ma_nhan_vien_cskh, ghi_chu_tu_van FROM nhu_cau_tuyen_sinh WHERE ma_nhu_cau=%s",
            (ma_nhu_cau,),
        )
        dong = con_tro.fetchone()
        if not dong:
            return False
        if dong["trang_thai"] == "da_chot" and trang_thai_moi != "da_chot":
            return False

        ghi_chu_moi = (ghi_chu_tu_van or "").strip()
        ghi_chu_luu = dong.get("ghi_chu_tu_van")
        if ghi_chu_moi:
            dau_tg = datetime.now().strftime("%d/%m %H:%M")
            dong_moi = f"[{dau_tg}] {ghi_chu_moi}"
            ghi_chu_luu = f"{ghi_chu_luu}\n{dong_moi}" if ghi_chu_luu else dong_moi

        nv_gan = dong.get("ma_nhan_vien_cskh") or ma_nhan_vien
        if ma_nhan_vien and not dong.get("ma_nhan_vien_cskh"):
            nv_gan = ma_nhan_vien

        con_tro.execute(
            """
            UPDATE nhu_cau_tuyen_sinh
            SET trang_thai = %s,
                ma_nhan_vien_cskh = %s,
                ghi_chu_tu_van = %s
            WHERE ma_nhu_cau = %s
            """,
            (trang_thai_moi, nv_gan, ghi_chu_luu, ma_nhu_cau),
        )
        ket_noi.commit()
        return True
    except Exception as loi:
        ket_noi.rollback()
        print(f"[DAO-NhuCau] Lỗi cap_nhat_trang_thai: {loi}")
        return False
    finally:
        if con_tro:
            con_tro.close()
        ket_noi.close()
