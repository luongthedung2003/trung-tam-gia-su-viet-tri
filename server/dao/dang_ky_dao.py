# =============================================================================
# DAO: ĐĂNG KÝ NHẬP HỌC - SERVER/DAO/DANG_KY_DAO.PY
# =============================================================================

from datetime import date
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from server.utils.ket_noi_csdl import lay_ket_noi
from server.models.dang_ky import DangKyNhapHoc
from server.dao.danh_muc_dao import (
    sinh_ma_tu_dong,
    dam_bao_cot_tai_khoan_nullable,
    cap_tai_khoan_trong_tx,
)
from server.dao.lop_hoc_dao import _gui_thong_bao_nhanh


def _cap_tai_khoan_sau_chot_dk(con_tro, ma_phu_huynh: str, ma_hoc_vien: str) -> dict:
    """Cấp tài khoản Phụ huynh và Học viên khi hoàn tất xác nhận đăng ký nhập học."""
    dam_bao_cot_tai_khoan_nullable(con_tro)
    ket_qua = {"ph": None, "hv": None, "ph_moi": False, "hv_moi": False}

    # 1. Cấp hoặc kích hoạt tài khoản Phụ huynh nếu chưa có
    con_tro.execute(
        "SELECT ma_phu_huynh, ma_nguoi_dung, ho_ten_phu_huynh, so_dien_thoai FROM phu_huynh WHERE ma_phu_huynh=%s",
        (ma_phu_huynh,),
    )
    ph = con_tro.fetchone()
    sdt_ph = ((ph.get("so_dien_thoai") if ph else "") or "").strip()
    if ph:
        ma_tk_ph = ph.get("ma_nguoi_dung")
        if not ma_tk_ph:
            ten_goc_ph = f"ph_{sdt_ph}" if sdt_ph else f"ph_{ma_phu_huynh.lower()}"
            mk_ph = sdt_ph or ma_phu_huynh.lower()
            ma_tk_ph, ten_dn_ph = cap_tai_khoan_trong_tx(con_tro, "USR_PH", ten_goc_ph, mk_ph, "phu_huynh", 2)
            con_tro.execute("UPDATE phu_huynh SET ma_nguoi_dung=%s WHERE ma_phu_huynh=%s", (ma_tk_ph, ma_phu_huynh))
            ket_qua["ph"] = {"ten_dang_nhap": ten_dn_ph, "mat_khau": mk_ph}
            ket_qua["ph_moi"] = True
            _gui_thong_bao_nhanh(
                con_tro, None, [ma_tk_ph],
                f"Cấp tài khoản Phụ huynh — {ma_phu_huynh}",
                f"Chào mừng Phụ huynh {ph.get('ho_ten_phu_huynh')}. Tài khoản đăng nhập của bạn: {ten_dn_ph}.",
                loai="chung",
            )
        else:
            con_tro.execute("SELECT ten_dang_nhap FROM tai_khoan_nguoi_dung WHERE ma_nguoi_dung=%s", (ma_tk_ph,))
            r_tk_ph = con_tro.fetchone()
            if r_tk_ph:
                ket_qua["ph"] = {"ten_dang_nhap": r_tk_ph["ten_dang_nhap"], "mat_khau": None}

    # 2. Cấp tài khoản Học viên nếu chưa có
    con_tro.execute(
        "SELECT ma_hoc_vien, ma_tai_khoan, ho_ten_hoc_vien FROM hoc_vien WHERE ma_hoc_vien=%s",
        (ma_hoc_vien,),
    )
    hv = con_tro.fetchone()
    if hv:
        ma_tk_hv = hv.get("ma_tai_khoan")
        if not ma_tk_hv:
            ten_goc_hv = f"hv_{ma_hoc_vien.lower()}"
            mk_hv = sdt_ph or ma_hoc_vien.lower()
            ma_tk_hv, ten_dn_hv = cap_tai_khoan_trong_tx(con_tro, "USR_HV", ten_goc_hv, mk_hv, "hoc_vien", 2)
            con_tro.execute("UPDATE hoc_vien SET ma_tai_khoan=%s WHERE ma_hoc_vien=%s", (ma_tk_hv, ma_hoc_vien))
            ket_qua["hv"] = {"ten_dang_nhap": ten_dn_hv, "mat_khau": mk_hv}
            ket_qua["hv_moi"] = True
            _gui_thong_bao_nhanh(
                con_tro, None, [ma_tk_hv],
                f"Cấp tài khoản Học viên — {ma_hoc_vien}",
                f"Chào mừng học viên {hv.get('ho_ten_hoc_vien')} đến với Trung tâm Gia sư Việt Trì. Tài khoản: {ten_dn_hv}.",
                loai="chung",
            )
        else:
            con_tro.execute("SELECT ten_dang_nhap FROM tai_khoan_nguoi_dung WHERE ma_nguoi_dung=%s", (ma_tk_hv,))
            r_tk_hv = con_tro.fetchone()
            if r_tk_hv:
                ket_qua["hv"] = {"ten_dang_nhap": r_tk_hv["ten_dang_nhap"], "mat_khau": None}

    return ket_qua


def _mo_ta_tai_khoan_cap(ket_qua_tk: dict) -> str:
    dong = []
    ph = ket_qua_tk.get("ph")
    hv = ket_qua_tk.get("hv")
    if ph:
        if ket_qua_tk.get("ph_moi"):
            dong.append(f"• Tài khoản Phụ huynh mới: {ph['ten_dang_nhap']} (MK: {ph['mat_khau']})")
        else:
            dong.append(f"• Tài khoản Phụ huynh đã có: {ph['ten_dang_nhap']}")
    if hv:
        if ket_qua_tk.get("hv_moi"):
            dong.append(f"• Tài khoản Học viên mới: {hv['ten_dang_nhap']} (MK: {hv['mat_khau']})")
        else:
            dong.append(f"• Tài khoản Học viên đã có: {hv['ten_dang_nhap']}")
    return ("\n" + "\n".join(dong)) if dong else ""


def _thong_bao_dao_tao_cho_xep_lop(
    con_tro,
    ma_dk: str,
    ma_hoc_vien: str,
    ten_hv: str,
    ma_mon: str,
    ma_khoi: str,
    hinh_thuc: str,
    so_buoi,
    khung_gio: str | None = None,
    ma_nhu_cau: str | None = None,
):
    """Gửi thông báo tới các tài khoản Phòng Đào tạo khi có hợp đồng mới chờ xếp lớp."""
    con_tro.execute(
        "SELECT ma_nguoi_dung FROM tai_khoan_nguoi_dung WHERE vai_tro='dao_tao' AND trang_thai='hoat_dong'"
    )
    ds_dt = [r["ma_nguoi_dung"] for r in con_tro.fetchall()]
    if not ds_dt:
        return
    ten_ht = DangKyNhapHoc.HINH_THUC.get(hinh_thuc, hinh_thuc)
    nguon = f"CSKH đã chốt nhu cầu {ma_nhu_cau}" if ma_nhu_cau else f"CSKH đã xác nhận hợp đồng {ma_dk}"
    _gui_thong_bao_nhanh(
        con_tro,
        None,
        ds_dt,
        f"Hợp đồng mới chờ xếp lớp — {ma_dk} ({ma_mon} · {ma_khoi} · {ten_ht})",
        f"{nguon}: HV {ten_hv} ({ma_hoc_vien}), "
        f"Môn {ma_mon} · Khối {ma_khoi} · Hình thức: {ten_ht} ({so_buoi}b/tuần), "
        f"Khung giờ mong muốn: {khung_gio or 'Linh hoạt'}. Vào mục 'Học viên chờ xếp lớp' để tổ chức lớp.",
    )


_DA_KT_COT_DK = False


def _dam_bao_cot_dang_ky(con_tro):
    """Chuẩn hóa hình thức cũ ('nhom_nho' -> 'tai_trung_tam') nếu tồn tại trong CSDL."""
    global _DA_KT_COT_DK
    if _DA_KT_COT_DK:
        return
    try:
        con_tro.execute("UPDATE dang_ky_nhap_hoc SET hinh_thuc_hoc='tai_trung_tam' WHERE hinh_thuc_hoc='nhom_nho'")
        con_tro.execute("UPDATE nhu_cau_tuyen_sinh SET hinh_thuc_hoc='tai_trung_tam' WHERE hinh_thuc_hoc='nhom_nho'")
        _DA_KT_COT_DK = True
    except Exception:
        pass


def lay_tat_ca(trang_thai_hop_dong: str = None) -> list[DangKyNhapHoc]:
    """Lấy danh sách hợp đồng đăng ký nhập học kèm thông tin nhu cầu (khung giờ mong muốn, mục tiêu) & học viên."""
    ket_noi = lay_ket_noi()
    if not ket_noi:
        return []
    con_tro = None
    try:
        con_tro = ket_noi.cursor(dictionary=True)
        _dam_bao_cot_dang_ky(con_tro)
        sql = """
            SELECT dk.*, hv.ho_ten_hoc_vien,
                   nc.khung_gio_mong_muon, nc.muc_tieu_hoc_tap,
                   ph.ho_ten_phu_huynh, ph.so_dien_thoai AS so_dien_thoai_ph,
                   tk_ph.ten_dang_nhap AS ten_dang_nhap_ph,
                   tk_hv.ten_dang_nhap AS ten_dang_nhap_hv
            FROM dang_ky_nhap_hoc dk
            JOIN hoc_vien hv ON dk.ma_hoc_vien = hv.ma_hoc_vien
            LEFT JOIN nhu_cau_tuyen_sinh nc ON dk.ma_nhu_cau = nc.ma_nhu_cau
            LEFT JOIN phu_huynh ph ON hv.ma_phu_huynh = ph.ma_phu_huynh
            LEFT JOIN tai_khoan_nguoi_dung tk_ph ON ph.ma_nguoi_dung = tk_ph.ma_nguoi_dung
            LEFT JOIN tai_khoan_nguoi_dung tk_hv ON hv.ma_tai_khoan = tk_hv.ma_nguoi_dung
        """
        gia_tri = []
        if trang_thai_hop_dong:
            sql += " WHERE dk.trang_thai_hop_dong = %s"
            gia_tri.append(trang_thai_hop_dong)
        sql += " ORDER BY dk.ngay_tao DESC"
        con_tro.execute(sql, gia_tri)
        return [DangKyNhapHoc.tu_dong_du_lieu(d) for d in con_tro.fetchall()]
    except Exception as loi:
        print(f"[DAO-DangKy] Lỗi lay_tat_ca: {loi}")
        return []
    finally:
        if con_tro:
            con_tro.close()
        ket_noi.close()


def tao_hop_dong_tu_nhu_cau(du_lieu: dict, ma_nhan_vien: str = None) -> tuple[bool, str, DangKyNhapHoc | None]:
    """
    Transaction chốt nhu cầu và tạo hợp đồng đăng ký nhập học:
    1. Kiểm tra nhu cầu tồn tại và chưa chốt hợp đồng.
    2. Nếu chưa có ma_hoc_vien thì tự tạo bản ghi hoc_vien mới từ thông tin nhu cầu.
    3. Thêm bản ghi dang_ky_nhap_hoc (trạng thái cho_xep_lop).
    4. Cập nhật nhu_cau_tuyen_sinh.trang_thai = 'da_chot'.
    """
    ma_nhu_cau = du_lieu.get("ma_nhu_cau")
    if not ma_nhu_cau:
        return False, "Thiếu mã nhu cầu cần chốt.", None

    ma_dk = sinh_ma_tu_dong("dang_ky_nhap_hoc", "ma_dang_ky", "DK", 3)
    ma_hv_moi = sinh_ma_tu_dong("hoc_vien", "ma_hoc_vien", "HV", 3)

    ket_noi = lay_ket_noi()
    if not ket_noi:
        return False, "Không kết nối được CSDL.", None
    con_tro = None
    try:
        con_tro = ket_noi.cursor(dictionary=True)
        _dam_bao_cot_dang_ky(con_tro)

        # 1. Lấy thông tin nhu cầu
        con_tro.execute("SELECT * FROM nhu_cau_tuyen_sinh WHERE ma_nhu_cau = %s", (ma_nhu_cau,))
        nc = con_tro.fetchone()
        if not nc:
            return False, f"Không tìm thấy nhu cầu {ma_nhu_cau}.", None
        if nc["trang_thai"] == "khong_thanh_cong":
            return False, f"Nhu cầu {ma_nhu_cau} đã hủy, không thể chốt hợp đồng.", None

        # Kiểm tra đã có hợp đồng cho nhu cầu này chưa
        con_tro.execute("SELECT ma_dang_ky FROM dang_ky_nhap_hoc WHERE ma_nhu_cau = %s", (ma_nhu_cau,))
        da_co = con_tro.fetchone()
        if da_co:
            return False, f"Nhu cầu {ma_nhu_cau} đã có hợp đồng {da_co['ma_dang_ky']}.", None

        # 2. Xác định học viên
        ma_hoc_vien = du_lieu.get("ma_hoc_vien")
        if not ma_hoc_vien:
            ma_hoc_vien = ma_hv_moi
            con_tro.execute(
                """
                INSERT INTO hoc_vien (ma_hoc_vien, ma_phu_huynh, ho_ten_hoc_vien, ma_khoi, truong_hoc, ngay_nhap_hoc, trang_thai)
                VALUES (%s, %s, %s, %s, %s, %s, 'dang_hoc')
                """,
                (
                    ma_hoc_vien,
                    nc["ma_phu_huynh"],
                    nc["ten_hoc_vien_du_tuyen"],
                    du_lieu.get("ma_khoi") or nc["ma_khoi"],
                    du_lieu.get("truong_hoc") or None,
                    date.today().isoformat()
                )
            )

        # 3. Tạo hợp đồng đăng ký nhập học
        ngay_dk = du_lieu.get("ngay_dang_ky") or date.today().isoformat()
        ngay_bd = du_lieu.get("ngay_du_kien_bat_dau") or ngay_dk
        muc_phi = float(du_lieu.get("muc_phi_thoa_thuan") or nc.get("hoc_phi_du_kien") or 150000)
        so_buoi = int(du_lieu.get("so_buoi_tuan") or nc.get("so_buoi_tuan") or 2)
        thoi_luong = int(du_lieu.get("thoi_luong_moi_buoi") or 90)
        hinh_thuc = du_lieu.get("hinh_thuc_hoc") or nc.get("hinh_thuc_hoc") or "tai_trung_tam"
        if hinh_thuc == "nhom_nho" or hinh_thuc not in ("tai_trung_tam", "online", "1_kem_1"):
            hinh_thuc = "tai_trung_tam"

        con_tro.execute(
            """
            INSERT INTO dang_ky_nhap_hoc
                (ma_dang_ky, ma_nhu_cau, ma_hoc_vien, ma_khoi, ma_mon, ma_nhan_vien_tu_van,
                 ngay_dang_ky, ngay_du_kien_bat_dau, muc_phi_thoa_thuan, so_buoi_tuan,
                 thoi_luong_moi_buoi, hinh_thuc_hoc, dia_diem_hoc, dieu_khoan_cam_ket, trang_thai_hop_dong)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, 'cho_xep_lop')
            """,
            (
                ma_dk, ma_nhu_cau, ma_hoc_vien,
                du_lieu.get("ma_khoi") or nc["ma_khoi"],
                du_lieu.get("ma_mon") or nc["ma_mon"],
                ma_nhan_vien or nc.get("ma_nhan_vien_cskh"),
                ngay_dk, ngay_bd, muc_phi, so_buoi, thoi_luong,
                hinh_thuc, du_lieu.get("dia_diem_hoc") or None,
                du_lieu.get("dieu_khoan_cam_ket") or "Cam kết lộ trình học tập theo đúng giáo trình trung tâm"
            )
        )

        # 4. Cập nhật trạng thái nhu cầu -> da_chot, cấp TK Phụ huynh + Học viên & thông báo Đào tạo
        con_tro.execute(
            "UPDATE nhu_cau_tuyen_sinh SET trang_thai = 'da_chot' WHERE ma_nhu_cau = %s",
            (ma_nhu_cau,)
        )
        kq_tk = _cap_tai_khoan_sau_chot_dk(con_tro, nc["ma_phu_huynh"], ma_hoc_vien)
        _thong_bao_dao_tao_cho_xep_lop(
            con_tro,
            ma_dk=ma_dk,
            ma_hoc_vien=ma_hoc_vien,
            ten_hv=nc["ten_hoc_vien_du_tuyen"],
            ma_mon=du_lieu.get("ma_mon") or nc["ma_mon"],
            ma_khoi=du_lieu.get("ma_khoi") or nc["ma_khoi"],
            hinh_thuc=hinh_thuc,
            so_buoi=so_buoi,
            khung_gio=nc.get("khung_gio_mong_muon"),
            ma_nhu_cau=ma_nhu_cau,
        )

        ket_noi.commit()
        dk = DangKyNhapHoc(
            ma_dang_ky=ma_dk, ma_nhu_cau=ma_nhu_cau, ma_hoc_vien=ma_hoc_vien,
            ma_khoi=du_lieu.get("ma_khoi") or nc["ma_khoi"],
            ma_mon=du_lieu.get("ma_mon") or nc["ma_mon"],
            muc_phi_thoa_thuan=muc_phi, so_buoi_tuan=so_buoi,
            hinh_thuc_hoc=hinh_thuc, trang_thai_hop_dong="cho_xep_lop",
            ho_ten_hoc_vien=nc["ten_hoc_vien_du_tuyen"]
        )
        return True, (
            f"Đã chốt nhu cầu {ma_nhu_cau} và lập hợp đồng {ma_dk} (chờ Phòng Đào Tạo xếp lớp)."
            + _mo_ta_tai_khoan_cap(kq_tk)
        ), dk
    except Exception as loi:
        ket_noi.rollback()
        print(f"[DAO-DangKy] Lỗi tao_hop_dong_tu_nhu_cau: {loi}")
        return False, f"Lỗi lập hợp đồng: {loi}", None
    finally:
        if con_tro:
            con_tro.close()
        ket_noi.close()


def cap_nhat_dang_ky(ma_dang_ky: str, muc_phi: float, so_buoi: int,
                     thoi_luong: int, hinh_thuc: str, dia_diem: str, cam_ket: str) -> tuple[bool, str]:
    """Cập nhật thông tin hợp đồng đăng ký nhập học."""
    if muc_phi <= 0 or so_buoi <= 0 or thoi_luong <= 0:
        return False, "Học phí, số buổi/tuần và thời lượng buổi học phải lớn hơn 0."
    if hinh_thuc == "nhom_nho":
        hinh_thuc = "tai_trung_tam"
    ket_noi = lay_ket_noi()
    if not ket_noi:
        return False, "Không kết nối được CSDL."
    con_tro = None
    try:
        con_tro = ket_noi.cursor(dictionary=True)
        con_tro.execute("SELECT trang_thai_hop_dong FROM dang_ky_nhap_hoc WHERE ma_dang_ky = %s", (ma_dang_ky,))
        dong = con_tro.fetchone()
        if not dong:
            return False, f"Không tìm thấy hợp đồng {ma_dang_ky}."
        if dong["trang_thai_hop_dong"] == "da_huy":
            return False, f"Hợp đồng {ma_dang_ky} đã hủy, cần mở lại trước khi chỉnh sửa."

        con_tro.execute(
            """
            UPDATE dang_ky_nhap_hoc
            SET muc_phi_thoa_thuan = %s, so_buoi_tuan = %s, thoi_luong_moi_buoi = %s,
                hinh_thuc_hoc = %s, dia_diem_hoc = %s, dieu_khoan_cam_ket = %s
            WHERE ma_dang_ky = %s
            """,
            (muc_phi, so_buoi, thoi_luong, hinh_thuc, dia_diem or None, cam_ket or None, ma_dang_ky)
        )
        ket_noi.commit()
        return True, f"Cập nhật hợp đồng {ma_dang_ky} thành công."
    except Exception as loi:
        ket_noi.rollback()
        print(f"[DAO-DangKy] Lỗi cap_nhat_dang_ky: {loi}")
        return False, f"Lỗi cập nhật hợp đồng: {loi}"
    finally:
        if con_tro:
            con_tro.close()
        ket_noi.close()


def cap_nhat_trang_thai_dang_ky(ma_dang_ky: str, trang_thai_moi: str) -> tuple[bool, str]:
    """Chuyển trạng thái hợp đồng (cho_xep_lop / da_huy) có kiểm tra hợp lệ."""
    ket_noi = lay_ket_noi()
    if not ket_noi:
        return False, "Không kết nối được CSDL."
    con_tro = None
    try:
        con_tro = ket_noi.cursor(dictionary=True)
        con_tro.execute(
            "SELECT dk.trang_thai_hop_dong, dk.ma_hoc_vien, dk.ma_mon, dk.ma_khoi, "
            "dk.hinh_thuc_hoc, dk.so_buoi_tuan, dk.khung_gio_mong_muon, dk.ma_nhu_cau, "
            "hv.ma_phu_huynh, hv.ho_ten_hoc_vien "
            "FROM dang_ky_nhap_hoc dk JOIN hoc_vien hv ON dk.ma_hoc_vien = hv.ma_hoc_vien "
            "WHERE dk.ma_dang_ky = %s",
            (ma_dang_ky,),
        )
        dong = con_tro.fetchone()
        if not dong:
            return False, f"Không tìm thấy đăng ký {ma_dang_ky}."
        ht = dong["trang_thai_hop_dong"]
        if ht == "da_vao_lop" and trang_thai_moi in ("da_huy", "cho_xep_lop"):
            return False, f"Hợp đồng {ma_dang_ky} đã xếp học viên vào lớp, không thể chuyển về '{trang_thai_moi}'."
        if ht == trang_thai_moi:
            if trang_thai_moi == "cho_xep_lop":
                kq_tk = _cap_tai_khoan_sau_chot_dk(con_tro, dong["ma_phu_huynh"], dong["ma_hoc_vien"])
                if kq_tk.get("ph_moi") or kq_tk.get("hv_moi"):
                    ket_noi.commit()
                    return True, f"Đã cấp tài khoản cho đăng ký {ma_dang_ky}.{_mo_ta_tai_khoan_cap(kq_tk)}"
            return True, f"Đăng ký {ma_dang_ky} đã ở trạng thái '{trang_thai_moi}'.{_mo_ta_tai_khoan_cap(_cap_tai_khoan_sau_chot_dk(con_tro, dong['ma_phu_huynh'], dong['ma_hoc_vien']))}"

        con_tro.execute(
            "UPDATE dang_ky_nhap_hoc SET trang_thai_hop_dong = %s WHERE ma_dang_ky = %s",
            (trang_thai_moi, ma_dang_ky)
        )
        bo_sung = ""
        if trang_thai_moi == "cho_xep_lop":
            con_tro.execute("UPDATE hoc_vien SET trang_thai='dang_hoc' WHERE ma_hoc_vien=%s", (dong["ma_hoc_vien"],))
            con_tro.execute("SELECT ma_tai_khoan FROM hoc_vien WHERE ma_hoc_vien=%s", (dong["ma_hoc_vien"],))
            r_tk_hv = con_tro.fetchone()
            if r_tk_hv and r_tk_hv.get("ma_tai_khoan"):
                con_tro.execute(
                    "UPDATE tai_khoan_nguoi_dung SET trang_thai='hoat_dong' WHERE ma_nguoi_dung=%s",
                    (r_tk_hv["ma_tai_khoan"],),
                )
            kq_tk = _cap_tai_khoan_sau_chot_dk(con_tro, dong["ma_phu_huynh"], dong["ma_hoc_vien"])
            bo_sung = _mo_ta_tai_khoan_cap(kq_tk)
            _thong_bao_dao_tao_cho_xep_lop(
                con_tro,
                ma_dk=ma_dang_ky,
                ma_hoc_vien=dong["ma_hoc_vien"],
                ten_hv=dong.get("ho_ten_hoc_vien") or dong["ma_hoc_vien"],
                ma_mon=dong.get("ma_mon") or "",
                ma_khoi=dong.get("ma_khoi") or "",
                hinh_thuc=dong.get("hinh_thuc_hoc") or "",
                so_buoi=dong.get("so_buoi_tuan") or 2,
                khung_gio=dong.get("khung_gio_mong_muon"),
                ma_nhu_cau=dong.get("ma_nhu_cau"),
            )
        elif trang_thai_moi == "da_huy":
            # Nếu học viên không còn hợp đồng hiệu lực hay lớp đang học nào khác -> tạm dừng hồ sơ & khóa TK HV
            con_tro.execute(
                "SELECT COUNT(*) AS cnt FROM dang_ky_nhap_hoc WHERE ma_hoc_vien=%s AND trang_thai_hop_dong IN ('cho_xep_lop','da_vao_lop') AND ma_dang_ky<>%s",
                (dong["ma_hoc_vien"], ma_dang_ky),
            )
            con_hd = int((con_tro.fetchone() or {}).get("cnt") or 0)
            con_tro.execute(
                "SELECT COUNT(*) AS cnt FROM hoc_vien_trong_lop WHERE ma_hoc_vien=%s AND trang_thai_hoc='dang_hoc'",
                (dong["ma_hoc_vien"],),
            )
            con_lop = int((con_tro.fetchone() or {}).get("cnt") or 0)
            if con_hd == 0 and con_lop == 0:
                con_tro.execute("UPDATE hoc_vien SET trang_thai='tam_dung' WHERE ma_hoc_vien=%s", (dong["ma_hoc_vien"],))
                con_tro.execute("SELECT ma_tai_khoan FROM hoc_vien WHERE ma_hoc_vien=%s", (dong["ma_hoc_vien"],))
                r_hv_tk = con_tro.fetchone()
                if r_hv_tk and r_hv_tk.get("ma_tai_khoan"):
                    con_tro.execute(
                        "UPDATE tai_khoan_nguoi_dung SET trang_thai='tam_khoa' WHERE ma_nguoi_dung=%s",
                        (r_hv_tk["ma_tai_khoan"],),
                    )
        ket_noi.commit()
        return True, f"Đã chuyển trạng thái đăng ký {ma_dang_ky} sang '{trang_thai_moi}'.{bo_sung}"
    except Exception as loi:
        ket_noi.rollback()
        print(f"[DAO-DangKy] Lỗi cap_nhat_trang_thai_dang_ky: {loi}")
        return False, f"Lỗi cập nhật trạng thái: {loi}"
    finally:
        if con_tro:
            con_tro.close()
        ket_noi.close()

