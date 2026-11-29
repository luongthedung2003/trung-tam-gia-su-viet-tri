# =============================================================================
# DAO: DANH MỤC & TRA CỨU - SERVER/DAO/DANH_MUC_DAO.PY
# Mô tả: Truy vấn các bảng danh mục (mon_hoc, khoi_cap_do) và mã nhân viên.
# =============================================================================

import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from server.utils.ket_noi_csdl import lay_ket_noi


_DA_KT_COT_MON = False


def _dam_bao_cot_mon_hoc(con_tro):
    """Đảm bảo bảng mon_hoc có đủ cột so_buoi_chuan và so_buoi_tuan_chuan ở CSDL cũ."""
    global _DA_KT_COT_MON
    if _DA_KT_COT_MON:
        return
    try:
        con_tro.execute("SHOW COLUMNS FROM mon_hoc LIKE 'so_buoi_chuan'")
        if not con_tro.fetchone():
            con_tro.execute("ALTER TABLE mon_hoc ADD COLUMN so_buoi_chuan INT DEFAULT 24 AFTER mo_ta")
        con_tro.execute("SHOW COLUMNS FROM mon_hoc LIKE 'so_buoi_tuan_chuan'")
        if not con_tro.fetchone():
            con_tro.execute("ALTER TABLE mon_hoc ADD COLUMN so_buoi_tuan_chuan INT DEFAULT 2 AFTER so_buoi_chuan")
        _DA_KT_COT_MON = True
    except Exception:
        pass


def lay_danh_sach_mon(bao_gom_tam_ngung: bool = False) -> list[dict]:
    """Lấy danh sách môn học (kèm định mức số buổi chuẩn)."""
    ket_noi = lay_ket_noi()
    if not ket_noi:
        return []
    con_tro = None
    try:
        con_tro = ket_noi.cursor(dictionary=True)
        _dam_bao_cot_mon_hoc(con_tro)
        if bao_gom_tam_ngung:
            con_tro.execute(
                "SELECT ma_mon, ten_mon, mo_ta, so_buoi_chuan, so_buoi_tuan_chuan, trang_thai "
                "FROM mon_hoc ORDER BY ten_mon"
            )
        else:
            con_tro.execute(
                "SELECT ma_mon, ten_mon, mo_ta, so_buoi_chuan, so_buoi_tuan_chuan, trang_thai "
                "FROM mon_hoc WHERE trang_thai = 'dang_day' ORDER BY ten_mon"
            )
        ds = con_tro.fetchall()
        for r in ds:
            r["so_buoi_chuan"] = int(r.get("so_buoi_chuan") or 24)
            r["so_buoi_tuan_chuan"] = int(r.get("so_buoi_tuan_chuan") or 2)
        return ds
    except Exception as loi:
        print(f"[DAO-DanhMuc] Lỗi lay_danh_sach_mon: {loi}")
        return []
    finally:
        if con_tro:
            con_tro.close()
        ket_noi.close()


CAP_HOC_HOP_LE = ("tieu_hoc", "thcs", "thpt", "luyen_thi_dai_hoc")


def _kiem_tra_dang_su_dung(con_tro, cot_khoa: str, gia_tri: str, nhan: str) -> str | None:
    """Kiểm tra môn/khối có đang gắn với lớp học hoạt động hoặc hợp đồng chờ xếp lớp không."""
    con_tro.execute(
        f"SELECT COUNT(*) FROM lop_hoc WHERE {cot_khoa}=%s AND trang_thai IN ('cho_mo_lop', 'dang_hoc')",
        (gia_tri,),
    )
    so_lop = int((con_tro.fetchone() or [0])[0] or 0)
    if so_lop > 0:
        return f"Không thể tạm ngừng {nhan} {gia_tri}: còn {so_lop} lớp đang chờ mở hoặc đang học sử dụng."
    con_tro.execute(
        f"SELECT COUNT(*) FROM dang_ky_nhap_hoc WHERE {cot_khoa}=%s AND trang_thai_hop_dong='cho_xep_lop'",
        (gia_tri,),
    )
    so_hd = int((con_tro.fetchone() or [0])[0] or 0)
    if so_hd > 0:
        return f"Không thể tạm ngừng {nhan} {gia_tri}: còn {so_hd} hợp đồng đang chờ xếp lớp."
    return None


def them_mon(
    ma_mon: str, ten_mon: str, mo_ta: str = "", trang_thai: str = "dang_day",
    so_buoi_chuan: int = 24, so_buoi_tuan_chuan: int = 2,
) -> tuple[bool, str]:
    ma_mon = (ma_mon or "").strip().upper()
    ten_mon = (ten_mon or "").strip()
    if not ma_mon or not ten_mon:
        return False, "Mã môn và Tên môn học không được để trống."
    if trang_thai not in ("dang_day", "tam_ngung"):
        return False, "Trạng thái môn học không hợp lệ."
    try:
        so_buoi_chuan = int(24 if so_buoi_chuan is None else so_buoi_chuan)
        so_buoi_tuan_chuan = int(2 if so_buoi_tuan_chuan is None else so_buoi_tuan_chuan)
    except (TypeError, ValueError):
        return False, "Tổng số buổi chuẩn và số buổi/tuần phải là số nguyên."
    if so_buoi_chuan <= 0 or not (1 <= so_buoi_tuan_chuan <= 7):
        return False, "Tổng số buổi chuẩn phải > 0 và số buổi/tuần phải từ 1 đến 7."
    ket_noi = lay_ket_noi()
    if not ket_noi:
        return False, "Không kết nối được CSDL."
    con_tro = None
    try:
        con_tro = ket_noi.cursor()
        _dam_bao_cot_mon_hoc(con_tro)
        con_tro.execute(
            "INSERT INTO mon_hoc (ma_mon, ten_mon, mo_ta, so_buoi_chuan, so_buoi_tuan_chuan, trang_thai) "
            "VALUES (%s, %s, %s, %s, %s, %s)",
            (ma_mon, ten_mon, (mo_ta or "").strip() or None, so_buoi_chuan, so_buoi_tuan_chuan, trang_thai)
        )
        ket_noi.commit()
        return True, f"Thêm môn học {ten_mon} ({ma_mon}) thành công."
    except Exception as loi:
        ket_noi.rollback()
        return False, f"Lỗi thêm môn học: {loi}"
    finally:
        if con_tro:
            con_tro.close()
        ket_noi.close()


def cap_nhat_mon(
    ma_mon: str, ten_mon: str = None, mo_ta: str = None, trang_thai: str = None,
    so_buoi_chuan: int = None, so_buoi_tuan_chuan: int = None,
) -> tuple[bool, str]:
    ma_mon = (ma_mon or "").strip().upper()
    if not ma_mon:
        return False, "Thiếu mã môn học."
    if ten_mon is not None and not ten_mon.strip():
        return False, "Tên môn học không được để trống."
    if trang_thai is not None and trang_thai not in ("dang_day", "tam_ngung"):
        return False, "Trạng thái môn học không hợp lệ."
    if so_buoi_chuan is not None and int(so_buoi_chuan) <= 0:
        return False, "Tổng số buổi chuẩn của môn phải lớn hơn 0."
    if so_buoi_tuan_chuan is not None and not (1 <= int(so_buoi_tuan_chuan) <= 7):
        return False, "Số buổi / tuần mặc định phải từ 1 đến 7."
    ket_noi = lay_ket_noi()
    if not ket_noi:
        return False, "Không kết nối được CSDL."
    con_tro = None
    try:
        con_tro = ket_noi.cursor()
        _dam_bao_cot_mon_hoc(con_tro)
        con_tro.execute("SELECT trang_thai, so_buoi_chuan, so_buoi_tuan_chuan FROM mon_hoc WHERE ma_mon=%s", (ma_mon,))
        dong = con_tro.fetchone()
        if not dong:
            return False, f"Không tìm thấy môn học {ma_mon}."
        if trang_thai == "tam_ngung" and dong[0] != "tam_ngung":
            canh_bao = _kiem_tra_dang_su_dung(con_tro, "ma_mon", ma_mon, "môn học")
            if canh_bao:
                return False, canh_bao
        if ten_mon is not None:
            con_tro.execute(
                "UPDATE mon_hoc SET ten_mon=%s, mo_ta=%s, so_buoi_chuan=%s, so_buoi_tuan_chuan=%s, trang_thai=%s "
                "WHERE ma_mon=%s",
                (
                    ten_mon.strip(),
                    (mo_ta or "").strip() or None,
                    int(so_buoi_chuan) if so_buoi_chuan is not None else int(dong[1] or 24),
                    int(so_buoi_tuan_chuan) if so_buoi_tuan_chuan is not None else int(dong[2] or 2),
                    trang_thai or dong[0] or "dang_day",
                    ma_mon,
                )
            )
        elif trang_thai is not None:
            con_tro.execute("UPDATE mon_hoc SET trang_thai=%s WHERE ma_mon=%s", (trang_thai, ma_mon))
        else:
            return False, "Không có thông tin cần cập nhật."
        ket_noi.commit()
        return True, f"Cập nhật môn học {ma_mon} thành công."
    except Exception as loi:
        ket_noi.rollback()
        return False, f"Lỗi cập nhật môn: {loi}"
    finally:
        if con_tro:
            con_tro.close()
        ket_noi.close()


_DA_KT_COT_KHOI = False


def _dam_bao_cot_khoi(con_tro):
    """Đảm bảo bảng khoi_cap_do có don_gia_online và don_gia_1_kem_1 ở CSDL cũ."""
    global _DA_KT_COT_KHOI
    if _DA_KT_COT_KHOI:
        return
    try:
        con_tro.execute("SHOW COLUMNS FROM khoi_cap_do LIKE 'don_gia_online'")
        if not con_tro.fetchone():
            con_tro.execute("ALTER TABLE khoi_cap_do ADD COLUMN don_gia_online DECIMAL(12,2) NULL AFTER don_gia_chuan_buoi")
            con_tro.execute("UPDATE khoi_cap_do SET don_gia_online = don_gia_chuan_buoi WHERE don_gia_online IS NULL")
        con_tro.execute("SHOW COLUMNS FROM khoi_cap_do LIKE 'don_gia_1_kem_1'")
        if not con_tro.fetchone():
            con_tro.execute("ALTER TABLE khoi_cap_do ADD COLUMN don_gia_1_kem_1 DECIMAL(12,2) NULL AFTER don_gia_online")
            con_tro.execute("UPDATE khoi_cap_do SET don_gia_1_kem_1 = ROUND(don_gia_chuan_buoi * 1.5, -3) WHERE don_gia_1_kem_1 IS NULL")
        _DA_KT_COT_KHOI = True
    except Exception:
        pass


def lay_danh_sach_khoi(bao_gom_tam_ngung: bool = False) -> list[dict]:
    """Lấy danh sách khối/cấp độ (kèm đơn giá chuẩn theo hình thức Tại TT / Online / 1 kèm 1)."""
    ket_noi = lay_ket_noi()
    if not ket_noi:
        return []
    con_tro = None
    try:
        con_tro = ket_noi.cursor(dictionary=True)
        _dam_bao_cot_khoi(con_tro)
        if bao_gom_tam_ngung:
            con_tro.execute(
                "SELECT ma_khoi, ten_khoi, cap_hoc, don_gia_chuan_buoi, don_gia_online, don_gia_1_kem_1, trang_thai "
                "FROM khoi_cap_do ORDER BY ma_khoi"
            )
        else:
            con_tro.execute(
                "SELECT ma_khoi, ten_khoi, cap_hoc, don_gia_chuan_buoi, don_gia_online, don_gia_1_kem_1, trang_thai "
                "FROM khoi_cap_do WHERE trang_thai = 'dang_ap_dung' ORDER BY ma_khoi"
            )
        ket_qua = con_tro.fetchall()
        for dong in ket_qua:
            chuan = float(dong["don_gia_chuan_buoi"] or 0)
            dong["don_gia_chuan_buoi"] = chuan
            dong["don_gia_online"] = float(dong["don_gia_online"]) if dong.get("don_gia_online") is not None else chuan
            dong["don_gia_1_kem_1"] = float(dong["don_gia_1_kem_1"]) if dong.get("don_gia_1_kem_1") is not None else round(chuan * 1.5, -3)
        return ket_qua
    except Exception as loi:
        print(f"[DAO-DanhMuc] Lỗi lay_danh_sach_khoi: {loi}")
        return []
    finally:
        if con_tro:
            con_tro.close()
        ket_noi.close()


def them_khoi(
    ma_khoi: str, ten_khoi: str, cap_hoc: str, don_gia: float, trang_thai: str = "dang_ap_dung",
    don_gia_online: float = None, don_gia_1_kem_1: float = None,
) -> tuple[bool, str]:
    ma_khoi = (ma_khoi or "").strip().upper()
    ten_khoi = (ten_khoi or "").strip()
    if not ma_khoi or not ten_khoi:
        return False, "Mã khối và Tên khối không được để trống."
    if cap_hoc not in CAP_HOC_HOP_LE:
        return False, f"Cấp học '{cap_hoc}' không hợp lệ (chỉ nhận: {', '.join(CAP_HOC_HOP_LE)})."
    if don_gia is None or float(don_gia) <= 0:
        return False, "Đơn giá chuẩn / buổi phải lớn hơn 0."
    dg_ol = float(don_gia_online) if don_gia_online is not None else float(don_gia)
    dg_11 = float(don_gia_1_kem_1) if don_gia_1_kem_1 is not None else round(float(don_gia) * 1.5, -3)
    if dg_ol <= 0 or dg_11 <= 0:
        return False, "Đơn giá Online và 1 kèm 1 phải lớn hơn 0."
    if trang_thai not in ("dang_ap_dung", "tam_ngung"):
        return False, "Trạng thái khối không hợp lệ."
    ket_noi = lay_ket_noi()
    if not ket_noi:
        return False, "Không kết nối được CSDL."
    con_tro = None
    try:
        con_tro = ket_noi.cursor()
        _dam_bao_cot_khoi(con_tro)
        con_tro.execute(
            "INSERT INTO khoi_cap_do (ma_khoi, ten_khoi, cap_hoc, don_gia_chuan_buoi, don_gia_online, don_gia_1_kem_1, trang_thai) "
            "VALUES (%s,%s,%s,%s,%s,%s,%s)",
            (ma_khoi, ten_khoi, cap_hoc, float(don_gia), dg_ol, dg_11, trang_thai)
        )
        ket_noi.commit()
        return True, f"Thêm khối {ten_khoi} ({ma_khoi}) thành công."
    except Exception as loi:
        ket_noi.rollback()
        return False, f"Lỗi thêm khối: {loi}"
    finally:
        if con_tro:
            con_tro.close()
        ket_noi.close()


def cap_nhat_khoi(
    ma_khoi: str, ten_khoi: str = None, cap_hoc: str = None, don_gia: float = None,
    trang_thai: str = None, don_gia_online: float = None, don_gia_1_kem_1: float = None,
) -> tuple[bool, str]:
    ma_khoi = (ma_khoi or "").strip().upper()
    if not ma_khoi:
        return False, "Thiếu mã khối / cấp độ."
    if ten_khoi is not None and not ten_khoi.strip():
        return False, "Tên khối / cấp độ không được để trống."
    if cap_hoc is not None and cap_hoc not in CAP_HOC_HOP_LE:
        return False, f"Cấp học '{cap_hoc}' không hợp lệ (chỉ nhận: {', '.join(CAP_HOC_HOP_LE)})."
    if don_gia is not None and float(don_gia) <= 0:
        return False, "Đơn giá chuẩn / buổi phải lớn hơn 0."
    if don_gia_online is not None and float(don_gia_online) <= 0:
        return False, "Đơn giá Online / buổi phải lớn hơn 0."
    if don_gia_1_kem_1 is not None and float(don_gia_1_kem_1) <= 0:
        return False, "Đơn giá 1 kèm 1 / buổi phải lớn hơn 0."
    if trang_thai is not None and trang_thai not in ("dang_ap_dung", "tam_ngung"):
        return False, "Trạng thái khối không hợp lệ."
    ket_noi = lay_ket_noi()
    if not ket_noi:
        return False, "Không kết nối được CSDL."
    con_tro = None
    try:
        con_tro = ket_noi.cursor()
        _dam_bao_cot_khoi(con_tro)
        con_tro.execute(
            "SELECT cap_hoc, don_gia_chuan_buoi, don_gia_online, don_gia_1_kem_1, trang_thai FROM khoi_cap_do WHERE ma_khoi=%s",
            (ma_khoi,),
        )
        dong = con_tro.fetchone()
        if not dong:
            return False, f"Không tìm thấy khối {ma_khoi}."
        if trang_thai == "tam_ngung" and dong[4] != "tam_ngung":
            canh_bao = _kiem_tra_dang_su_dung(con_tro, "ma_khoi", ma_khoi, "khối/cấp độ")
            if canh_bao:
                return False, canh_bao
        chuan_moi = float(don_gia) if don_gia is not None else float(dong[1])
        ol_moi = float(don_gia_online) if don_gia_online is not None else (float(dong[2]) if dong[2] is not None else chuan_moi)
        m11_moi = float(don_gia_1_kem_1) if don_gia_1_kem_1 is not None else (float(dong[3]) if dong[3] is not None else round(chuan_moi * 1.5, -3))
        if ten_khoi is not None:
            con_tro.execute(
                "UPDATE khoi_cap_do SET ten_khoi=%s, cap_hoc=%s, don_gia_chuan_buoi=%s, "
                "don_gia_online=%s, don_gia_1_kem_1=%s, trang_thai=%s WHERE ma_khoi=%s",
                (
                    ten_khoi.strip(),
                    cap_hoc or dong[0],
                    chuan_moi,
                    ol_moi,
                    m11_moi,
                    trang_thai or dong[4] or "dang_ap_dung",
                    ma_khoi,
                )
            )
        elif any(v is not None for v in (don_gia, don_gia_online, don_gia_1_kem_1)) and cap_hoc is None and trang_thai is None:
            con_tro.execute(
                "UPDATE khoi_cap_do SET don_gia_chuan_buoi=%s, don_gia_online=%s, don_gia_1_kem_1=%s WHERE ma_khoi=%s",
                (chuan_moi, ol_moi, m11_moi, ma_khoi),
            )
        elif trang_thai is not None:
            con_tro.execute("UPDATE khoi_cap_do SET trang_thai=%s WHERE ma_khoi=%s", (trang_thai, ma_khoi))
        else:
            return False, "Không có thông tin cần cập nhật."
        ket_noi.commit()
        return True, f"Cập nhật khối {ma_khoi} thành công."
    except Exception as loi:
        ket_noi.rollback()
        return False, f"Lỗi cập nhật khối: {loi}"
    finally:
        if con_tro:
            con_tro.close()
        ket_noi.close()


def lay_ma_nhan_vien_theo_tai_khoan(ma_tai_khoan: str) -> str | None:
    """Tra cứu ma_nhan_vien từ ma_tai_khoan để đảm bảo đúng khóa ngoại khi lưu."""
    ket_noi = lay_ket_noi()
    if not ket_noi:
        return None
    con_tro = None
    try:
        con_tro = ket_noi.cursor()
        con_tro.execute(
            "SELECT ma_nhan_vien FROM nhan_vien WHERE ma_tai_khoan = %s",
            (ma_tai_khoan,)
        )
        dong = con_tro.fetchone()
        return dong[0] if dong else None
    except Exception as loi:
        print(f"[DAO-DanhMuc] Lỗi lay_ma_nhan_vien_theo_tai_khoan: {loi}")
        return None
    finally:
        if con_tro:
            con_tro.close()
        ket_noi.close()


def sinh_ma_tu_dong(ten_bang: str, ten_cot: str, tien_to: str, do_dai_so: int = 3) -> str:
    """Sinh mã mới dạng TIEN_TO + số thứ tự (ví dụ: NC002, PH002, HV002, DK002)."""
    ket_noi = lay_ket_noi()
    if not ket_noi:
        return f"{tien_to}001"
    con_tro = None
    try:
        con_tro = ket_noi.cursor()
        con_tro.execute(
            f"SELECT {ten_cot} FROM {ten_bang} WHERE {ten_cot} LIKE %s",
            (f"{tien_to}%",)
        )
        so_lon_nhat = 0
        for (ma,) in con_tro.fetchall():
            phan_so = str(ma)[len(tien_to):]
            if phan_so.isdigit():
                so_lon_nhat = max(so_lon_nhat, int(phan_so))
        return f"{tien_to}{so_lon_nhat + 1:0{do_dai_so}d}"
    except Exception as loi:
        print(f"[DAO-DanhMuc] Lỗi sinh_ma_tu_dong: {loi}")
        return f"{tien_to}999"
    finally:
        if con_tro:
            con_tro.close()
        ket_noi.close()


def lay_danh_sach_phong() -> list[dict]:
    """Lấy danh sách phòng học vật lý."""
    ket_noi = lay_ket_noi()
    if not ket_noi:
        return []
    con_tro = None
    try:
        con_tro = ket_noi.cursor(dictionary=True)
        con_tro.execute("SELECT ma_phong, ten_phong, tang, suc_chua_toi_da, trang_thai FROM phong_hoc ORDER BY ma_phong")
        return con_tro.fetchall()
    except Exception as loi:
        print(f"[DAO-DanhMuc] Lỗi lay_danh_sach_phong: {loi}")
        return []
    finally:
        if con_tro:
            con_tro.close()
        ket_noi.close()


def lay_danh_sach_ca_hoc() -> list[dict]:
    """Lấy danh sách ca học chuẩn trong ngày."""
    ket_noi = lay_ket_noi()
    if not ket_noi:
        return []
    con_tro = None
    try:
        con_tro = ket_noi.cursor(dictionary=True)
        con_tro.execute("SELECT ma_ca, ten_ca, gio_bat_dau, gio_ket_thuc, buoi_trong_ngay FROM ca_hoc ORDER BY ma_ca")
        ket_qua = con_tro.fetchall()
        for d in ket_qua:
            d["gio_bat_dau"] = str(d["gio_bat_dau"])
            d["gio_ket_thuc"] = str(d["gio_ket_thuc"])
        return ket_qua
    except Exception as loi:
        print(f"[DAO-DanhMuc] Lỗi lay_danh_sach_ca_hoc: {loi}")
        return []
    finally:
        if con_tro:
            con_tro.close()
        ket_noi.close()


def dam_bao_cot_tai_khoan_nullable(con_tro) -> None:
    """Đảm bảo ma_nguoi_dung ở phu_huynh và ho_so_gia_su cho phép NULL khi chưa kích hoạt."""
    for ten_bang in ("phu_huynh", "ho_so_gia_su"):
        con_tro.execute(f"SHOW COLUMNS FROM `{ten_bang}` LIKE 'ma_nguoi_dung'")
        col = con_tro.fetchone()
        if not col:
            continue
        is_null = col.get("Null") if isinstance(col, dict) else col[2]
        if str(is_null).upper() == "NO":
            con_tro.execute(f"ALTER TABLE `{ten_bang}` MODIFY COLUMN `ma_nguoi_dung` VARCHAR(20) NULL")


def cap_tai_khoan_trong_tx(
    con_tro,
    tien_to_ma: str,
    ten_dn_goc: str,
    mat_khau_ro: str,
    vai_tro: str,
    do_dai_so: int = 2,
) -> tuple[str, str]:
    """Tạo tài khoản mới trong transaction hiện tại, tự xử lý trùng mã/tên đăng nhập."""
    import hashlib

    con_tro.execute(
        f"SELECT ma_nguoi_dung FROM tai_khoan_nguoi_dung WHERE ma_nguoi_dung LIKE %s",
        (f"{tien_to_ma}%",),
    )
    so_max = 0
    for row in con_tro.fetchall():
        ma_val = row.get("ma_nguoi_dung") if isinstance(row, dict) else row[0]
        hau_to = str(ma_val or "")[len(tien_to_ma):]
        if hau_to.isdigit():
            so_max = max(so_max, int(hau_to))

    so_tiep = so_max + 1
    ma_tk = f"{tien_to_ma}{so_tiep:0{do_dai_so}d}"
    while True:
        con_tro.execute("SELECT 1 FROM tai_khoan_nguoi_dung WHERE ma_nguoi_dung=%s", (ma_tk,))
        if not con_tro.fetchone():
            break
        so_tiep += 1
        ma_tk = f"{tien_to_ma}{so_tiep:0{do_dai_so}d}"

    ten_dn = ten_dn_goc.strip().lower()
    idx = 1
    ten_thu = ten_dn
    while True:
        con_tro.execute("SELECT 1 FROM tai_khoan_nguoi_dung WHERE ten_dang_nhap=%s", (ten_thu,))
        if not con_tro.fetchone():
            break
        idx += 1
        ten_thu = f"{ten_dn}_{idx}"

    mk_hash = hashlib.sha256(mat_khau_ro.encode("utf-8")).hexdigest()
    con_tro.execute(
        """
        INSERT INTO tai_khoan_nguoi_dung
            (ma_nguoi_dung, ten_dang_nhap, mat_khau_hash, vai_tro, trang_thai)
        VALUES (%s, %s, %s, %s, 'hoat_dong')
        """,
        (ma_tk, ten_thu, mk_hash, vai_tro),
    )
    return ma_tk, ten_thu

