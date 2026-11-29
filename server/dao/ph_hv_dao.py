# =============================================================================
# DAO: PHỤ HUYNH & HỌC VIÊN - SERVER/DAO/PH_HV_DAO.PY
# Mô tả: Truy vấn lớp học, thời khóa biểu, kết quả điểm danh, học phí/công nợ/
#        lịch sử thanh toán cho Phụ huynh & Học viên đang đăng nhập.
# =============================================================================

import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from server.utils.ket_noi_csdl import lay_ket_noi
from server.dao.danh_muc_dao import sinh_ma_tu_dong


def _lay_danh_sach_ma_hv(ma_nguoi_dung: str, vai_tro: str) -> list[str]:
    """Tìm danh sách ma_hoc_vien thuộc quyền xem của tài khoản Phụ huynh hoặc Học viên."""
    ket_noi = lay_ket_noi()
    if not ket_noi:
        return []
    con_tro = None
    try:
        con_tro = ket_noi.cursor()
        if vai_tro == "hoc_vien":
            con_tro.execute("SELECT ma_hoc_vien FROM hoc_vien WHERE ma_tai_khoan=%s", (ma_nguoi_dung,))
        elif vai_tro == "phu_huynh":
            con_tro.execute(
                """
                SELECT hv.ma_hoc_vien
                FROM hoc_vien hv
                JOIN phu_huynh ph ON hv.ma_phu_huynh = ph.ma_phu_huynh
                WHERE ph.ma_nguoi_dung = %s
                """,
                (ma_nguoi_dung,)
            )
        else:
            con_tro.execute("SELECT ma_hoc_vien FROM hoc_vien")
        return [r[0] for r in con_tro.fetchall()]
    except Exception as loi:
        print(f"[DAO-PhHv] Lỗi _lay_danh_sach_ma_hv: {loi}")
        return []
    finally:
        if con_tro:
            con_tro.close()
        ket_noi.close()


def lay_lop_cua_hv(ma_nguoi_dung: str, vai_tro: str) -> list[dict]:
    """Lấy danh sách lớp học của học viên / con em phụ huynh kèm tên gia sư."""
    ds_hv = _lay_danh_sach_ma_hv(ma_nguoi_dung, vai_tro)
    if not ds_hv:
        return []
    ket_noi = lay_ket_noi()
    if not ket_noi:
        return []
    con_tro = None
    try:
        con_tro = ket_noi.cursor(dictionary=True)
        placeholders = ",".join(["%s"] * len(ds_hv))
        sql = f"""
            SELECT hv.ma_hoc_vien, hv.ho_ten_hoc_vien, lh.ma_lop, lh.ten_lop,
                   lh.ma_mon, mh.ten_mon, lh.ma_khoi, kc.ten_khoi,
                   lh.si_so_toi_da, lh.don_gia_buoi,
                   lh.ngay_khai_giang, lh.ngay_ket_thuc_du_kien, lh.trang_thai,
                   hvl.ngay_tham_gia, hvl.trang_thai_hoc,
                   gs.ma_gia_su, gs.ho_ten_gia_su, gs.so_dien_thoai AS sdt_gia_su,
                   gs.email AS email_gia_su, gs.trinh_do,
                   (SELECT COUNT(*) FROM hoc_vien_trong_lop h2
                    WHERE h2.ma_lop = lh.ma_lop AND h2.trang_thai_hoc = 'dang_hoc') AS si_so_hien_tai,
                   (SELECT GROUP_CONCAT(
                        CONCAT(ll.thu_trong_tuan, ' · ', ll.ma_ca, ' (', COALESCE(ll.ma_phong, '-'), ')')
                        ORDER BY ll.ma_lich_lop SEPARATOR ' | ')
                    FROM lich_lop_hoc ll WHERE ll.ma_lop = lh.ma_lop) AS lich_hoc_co_dinh
            FROM hoc_vien_trong_lop hvl
            JOIN hoc_vien hv ON hvl.ma_hoc_vien = hv.ma_hoc_vien
            JOIN lop_hoc lh ON hvl.ma_lop = lh.ma_lop
            LEFT JOIN mon_hoc mh ON lh.ma_mon = mh.ma_mon
            LEFT JOIN khoi_cap_do kc ON lh.ma_khoi = kc.ma_khoi
            LEFT JOIN phan_cong_gia_su pc ON pc.ma_lop = lh.ma_lop AND pc.trang_thai='dang_phu_trach'
            LEFT JOIN ho_so_gia_su gs ON pc.ma_gia_su = gs.ma_gia_su
            WHERE hv.ma_hoc_vien IN ({placeholders})
            ORDER BY lh.ngay_khai_giang DESC
        """
        con_tro.execute(sql, ds_hv)
        ds = con_tro.fetchall()
        for d in ds:
            for k in ("ngay_khai_giang", "ngay_ket_thuc_du_kien", "ngay_tham_gia"):
                if d.get(k):
                    d[k] = str(d[k])
            if d.get("don_gia_buoi") is not None:
                d["don_gia_buoi"] = float(d["don_gia_buoi"])
        return ds
    except Exception as loi:
        print(f"[DAO-PhHv] Lỗi lay_lop_cua_hv: {loi}")
        return []
    finally:
        if con_tro:
            con_tro.close()
        ket_noi.close()


def lay_thoi_khoa_bieu_hv(ma_nguoi_dung: str, vai_tro: str) -> list[dict]:
    """Lấy thời khóa biểu các buổi học (kèm lịch nghỉ/dạy bù) của học viên."""
    ds_hv = _lay_danh_sach_ma_hv(ma_nguoi_dung, vai_tro)
    if not ds_hv:
        return []
    ket_noi = lay_ket_noi()
    if not ket_noi:
        return []
    con_tro = None
    try:
        con_tro = ket_noi.cursor(dictionary=True)
        placeholders = ",".join(["%s"] * len(ds_hv))
        sql = f"""
            SELECT bh.ma_buoi_hoc, hv.ho_ten_hoc_vien, lh.ma_lop, lh.ten_lop, lh.ma_mon,
                   lh.trang_thai AS trang_thai_lop,
                   gs.ho_ten_gia_su, bh.ma_phong, bh.ma_ca, ch.ten_ca, ch.gio_bat_dau, ch.gio_ket_thuc,
                   bh.ngay_hoc, bh.so_thu_tu_buoi, bh.noi_dung_bai_day, bh.bai_tap_ve_nha,
                   bh.nhan_xet_chung, bh.la_buoi_day_bu, bh.ma_buoi_goc_can_bu, bh.trang_thai,
                   dd.co_mat, dd.diem_kiem_tra,
                   bg.ngay_hoc AS ngay_buoi_goc, bg.ma_ca AS ca_buoi_goc,
                   bu.ma_buoi_hoc AS ma_buoi_bu, bu.ngay_hoc AS ngay_buoi_bu,
                   bu.ma_ca AS ca_buoi_bu, bu.ma_phong AS phong_buoi_bu,
                   dx.ly_do_nghi AS ly_do_de_xuat, dx.ngay_bu_de_xuat, dx.ma_ca_de_xuat
            FROM hoc_vien_trong_lop hvl
            JOIN hoc_vien hv ON hvl.ma_hoc_vien = hv.ma_hoc_vien
            JOIN lop_hoc lh ON hvl.ma_lop = lh.ma_lop
            JOIN buoi_hoc bh ON bh.ma_lop = lh.ma_lop
            JOIN ho_so_gia_su gs ON bh.ma_gia_su_giang_day = gs.ma_gia_su
            JOIN ca_hoc ch ON bh.ma_ca = ch.ma_ca
            LEFT JOIN diem_danh_buoi_hoc dd ON dd.ma_buoi_hoc = bh.ma_buoi_hoc AND dd.ma_hoc_vien = hv.ma_hoc_vien
            LEFT JOIN buoi_hoc bg ON bh.ma_buoi_goc_can_bu = bg.ma_buoi_hoc
            LEFT JOIN buoi_hoc bu ON bu.ma_buoi_goc_can_bu = bh.ma_buoi_hoc AND bu.trang_thai <> 'da_huy'
            LEFT JOIN de_xuat_nghi_day_bu dx ON dx.ma_buoi_goc = bh.ma_buoi_hoc AND dx.trang_thai_duyet = 'cho_duyet'
            WHERE hv.ma_hoc_vien IN ({placeholders})
              AND hvl.trang_thai_hoc = 'dang_hoc'
              AND (lh.trang_thai NOT IN ('tam_dung', 'ket_thuc') OR bh.trang_thai = 'hoan_thanh')
            ORDER BY bh.ngay_hoc DESC, ch.gio_bat_dau
        """
        from server.dao.lop_hoc_dao import _dam_bao_bang_de_xuat_nghi_bu
        _dam_bao_bang_de_xuat_nghi_bu(con_tro)
        con_tro.execute(sql, ds_hv)
        ds = con_tro.fetchall()
        for d in ds:
            for k in ("ngay_hoc", "gio_bat_dau", "gio_ket_thuc", "ngay_buoi_goc", "ngay_buoi_bu", "ngay_bu_de_xuat"):
                if d.get(k):
                    d[k] = str(d[k])
            d["diem_kiem_tra"] = float(d["diem_kiem_tra"]) if d["diem_kiem_tra"] is not None else "-"
        return ds
    except Exception as loi:
        print(f"[DAO-PhHv] Lỗi lay_thoi_khoa_bieu_hv: {loi}")
        return []
    finally:
        if con_tro:
            con_tro.close()
        ket_noi.close()


def lay_ket_qua_hoc_tap_hv(ma_nguoi_dung: str, vai_tro: str) -> list[dict]:
    """Lấy lịch sử điểm danh, điểm kiểm tra và thái độ học tập."""
    ds_hv = _lay_danh_sach_ma_hv(ma_nguoi_dung, vai_tro)
    if not ds_hv:
        return []
    ket_noi = lay_ket_noi()
    if not ket_noi:
        return []
    con_tro = None
    try:
        con_tro = ket_noi.cursor(dictionary=True)
        placeholders = ",".join(["%s"] * len(ds_hv))
        sql = f"""
            SELECT dd.ma_diem_danh, hv.ma_hoc_vien, hv.ho_ten_hoc_vien,
                   lh.ma_lop, lh.ten_lop, lh.ma_mon, mh.ten_mon, lh.ma_khoi,
                   bh.ma_buoi_hoc, bh.ngay_hoc, bh.so_thu_tu_buoi,
                   dd.co_mat, dd.diem_kiem_tra, dd.thai_do_hoc_tap, dd.ghi_chu
            FROM diem_danh_buoi_hoc dd
            JOIN hoc_vien hv ON dd.ma_hoc_vien = hv.ma_hoc_vien
            JOIN buoi_hoc bh ON dd.ma_buoi_hoc = bh.ma_buoi_hoc
            JOIN lop_hoc lh ON bh.ma_lop = lh.ma_lop
            LEFT JOIN mon_hoc mh ON lh.ma_mon = mh.ma_mon
            WHERE hv.ma_hoc_vien IN ({placeholders})
            ORDER BY bh.ngay_hoc DESC, lh.ma_mon, bh.so_thu_tu_buoi DESC
        """
        con_tro.execute(sql, ds_hv)
        ds = con_tro.fetchall()
        for d in ds:
            if d.get("ngay_hoc"):
                d["ngay_hoc"] = str(d["ngay_hoc"])
            d["diem_kiem_tra"] = float(d["diem_kiem_tra"]) if d["diem_kiem_tra"] is not None else "-"
        return ds
    except Exception as loi:
        print(f"[DAO-PhHv] Lỗi lay_ket_qua_hoc_tap_hv: {loi}")
        return []
    finally:
        if con_tro:
            con_tro.close()
        ket_noi.close()


def lay_hoc_phi_phu_huynh(ma_nguoi_dung: str, vai_tro: str) -> dict:
    """Lấy toàn bộ hóa đơn, công nợ và lịch sử phiếu thu của Phụ huynh."""
    ds_hv = _lay_danh_sach_ma_hv(ma_nguoi_dung, vai_tro)
    if not ds_hv:
        return {"hoa_don": [], "phieu_thu": []}
    ket_noi = lay_ket_noi()
    if not ket_noi:
        return {"hoa_don": [], "phieu_thu": []}
    con_tro = None
    try:
        con_tro = ket_noi.cursor(dictionary=True)
        placeholders = ",".join(["%s"] * len(ds_hv))
        con_tro.execute(
            f"""
            SELECT hd.*, hv.ho_ten_hoc_vien
            FROM hoa_don_hoc_phi hd
            JOIN dang_ky_nhap_hoc dk ON hd.ma_dang_ky = dk.ma_dang_ky
            JOIN hoc_vien hv ON dk.ma_hoc_vien = hv.ma_hoc_vien
            WHERE dk.ma_hoc_vien IN ({placeholders})
            ORDER BY hd.ngay_phat_hanh DESC
            """,
            ds_hv
        )
        ds_hd = con_tro.fetchall()
        for d in ds_hd:
            for k in ("tong_tien_hoc_phi", "so_tien_da_dong", "so_tien_con_no"):
                d[k] = float(d[k] or 0)
            for k in ("han_dong_tien", "ngay_phat_hanh"):
                if d.get(k):
                    d[k] = str(d[k])

        con_tro.execute(
            f"""
            SELECT pt.*, hv.ho_ten_hoc_vien
            FROM phieu_thu_tien pt
            JOIN hoa_don_hoc_phi hd ON pt.ma_hoa_don = hd.ma_hoa_don
            JOIN dang_ky_nhap_hoc dk ON hd.ma_dang_ky = dk.ma_dang_ky
            JOIN hoc_vien hv ON dk.ma_hoc_vien = hv.ma_hoc_vien
            WHERE dk.ma_hoc_vien IN ({placeholders})
            ORDER BY pt.ngay_thu DESC
            """,
            ds_hv
        )
        ds_pt = con_tro.fetchall()
        for d in ds_pt:
            d["so_tien_thu"] = float(d["so_tien_thu"] or 0)
            if d.get("ngay_thu"):
                d["ngay_thu"] = str(d["ngay_thu"])

        return {"hoa_don": ds_hd, "phieu_thu": ds_pt}
    except Exception as loi:
        print(f"[DAO-PhHv] Lỗi lay_hoc_phi_phu_huynh: {loi}")
        return {"hoa_don": [], "phieu_thu": []}
    finally:
        if con_tro:
            con_tro.close()
        ket_noi.close()


def lay_phan_hoi_danh_gia(ma_nguoi_dung: str, vai_tro: str) -> list[dict]:
    """Lấy danh sách đánh giá / phản hồi mà người dùng đã gửi (hoặc toàn bộ cho CSKH/QLGS/Admin)."""
    ket_noi = lay_ket_noi()
    if not ket_noi:
        return []
    con_tro = None
    try:
        con_tro = ket_noi.cursor(dictionary=True)
        sql = """
            SELECT dg.ma_phan_hoi, dg.ma_lop, lh.ten_lop, dg.ma_gia_su,
                   gs.ho_ten_gia_su, dg.ma_nguoi_gui, dg.loai_phan_hoi,
                   dg.so_sao, dg.noi_dung, dg.trang_thai_xu_ly,
                   dg.bien_phap_xu_ly, dg.ngay_tao
            FROM danh_gia_phan_hoi dg
            LEFT JOIN lop_hoc lh ON dg.ma_lop = lh.ma_lop
            LEFT JOIN ho_so_gia_su gs ON dg.ma_gia_su = gs.ma_gia_su
        """
        if vai_tro in ("admin", "giam_doc", "cskh", "qlgs", "dao_tao"):
            con_tro.execute(sql + " ORDER BY dg.ngay_tao DESC")
        else:
            con_tro.execute(sql + " WHERE dg.ma_nguoi_gui = %s ORDER BY dg.ngay_tao DESC", (ma_nguoi_dung,))
        ds = con_tro.fetchall()
        for d in ds:
            if d.get("ngay_tao"):
                d["ngay_tao"] = str(d["ngay_tao"])
        return ds
    except Exception as loi:
        print(f"[DAO-PhHv] Lỗi lay_phan_hoi_danh_gia: {loi}")
        return []
    finally:
        if con_tro:
            con_tro.close()
        ket_noi.close()


def gui_phan_hoi_danh_gia(ma_nguoi_dung: str, vai_tro: str, du_lieu: dict) -> tuple[bool, str]:
    """Ghi nhận đánh giá gia sư / phản hồi dịch vụ từ Phụ huynh hoặc Học viên và cập nhật điểm TB gia sư."""
    ma_lop = (du_lieu.get("ma_lop") or "").strip()
    noi_dung = (du_lieu.get("noi_dung") or "").strip()
    loai_phan_hoi = (du_lieu.get("loai_phan_hoi") or "danh_gia_sao").strip()
    if loai_phan_hoi not in ("danh_gia_sao", "khieu_nai_chat_luong", "gop_y_dich_vu"):
        return False, "Loại phản hồi không hợp lệ."
    if not ma_lop or not noi_dung:
        return False, "Vui lòng chọn lớp học và nhập nội dung đánh giá / phản hồi."

    try:
        so_sao = int(du_lieu.get("so_sao")) if du_lieu.get("so_sao") is not None else None
    except (TypeError, ValueError):
        so_sao = None
    if loai_phan_hoi == "danh_gia_sao" and (so_sao is None or so_sao < 1 or so_sao > 5):
        return False, "Số sao đánh giá phải từ 1 đến 5."
    if so_sao is not None and (so_sao < 1 or so_sao > 5):
        return False, "Số sao phải nằm trong khoảng 1 đến 5."

    if vai_tro in ("phu_huynh", "hoc_vien"):
        ds_hv = _lay_danh_sach_ma_hv(ma_nguoi_dung, vai_tro)
        if not ds_hv:
            return False, "Không tìm thấy hồ sơ học viên liên kết để gửi đánh giá."
    else:
        ds_hv = None

    ma_phan_hoi = sinh_ma_tu_dong("danh_gia_phan_hoi", "ma_phan_hoi", "DG", 3)
    ket_noi = lay_ket_noi()
    if not ket_noi:
        return False, "Không kết nối được CSDL."
    con_tro = None
    try:
        con_tro = ket_noi.cursor(dictionary=True)
        if ds_hv is not None:
            placeholders = ",".join(["%s"] * len(ds_hv))
            con_tro.execute(
                f"SELECT 1 FROM hoc_vien_trong_lop WHERE ma_lop=%s AND ma_hoc_vien IN ({placeholders}) LIMIT 1",
                [ma_lop] + ds_hv,
            )
            if not con_tro.fetchone():
                return False, "Bạn chỉ được gửi đánh giá cho lớp học mà học viên đang hoặc đã tham gia."

        ma_gia_su = (du_lieu.get("ma_gia_su") or "").strip() or None
        if not ma_gia_su:
            con_tro.execute(
                "SELECT ma_gia_su FROM phan_cong_gia_su WHERE ma_lop=%s AND trang_thai='dang_phu_trach' LIMIT 1",
                (ma_lop,),
            )
            pc = con_tro.fetchone()
            ma_gia_su = pc["ma_gia_su"] if pc else None

        con_tro.execute(
            """
            INSERT INTO danh_gia_phan_hoi
                (ma_phan_hoi, ma_lop, ma_gia_su, ma_nguoi_gui, loai_phan_hoi, so_sao, noi_dung, trang_thai_xu_ly)
            VALUES (%s, %s, %s, %s, %s, %s, %s, 'moi_tiep_nhan')
            """,
            (ma_phan_hoi, ma_lop, ma_gia_su, ma_nguoi_dung, loai_phan_hoi, so_sao, noi_dung),
        )

        if ma_gia_su and so_sao is not None:
            con_tro.execute(
                """
                UPDATE ho_so_gia_su
                SET diem_danh_gia_tb = COALESCE(
                    (SELECT ROUND(AVG(so_sao), 2) FROM danh_gia_phan_hoi
                     WHERE ma_gia_su = %s AND so_sao IS NOT NULL),
                    diem_danh_gia_tb
                )
                WHERE ma_gia_su = %s
                """,
                (ma_gia_su, ma_gia_su),
            )

        ket_noi.commit()
        return True, f"Đã ghi nhận đánh giá / phản hồi ({ma_phan_hoi}). Cảm ơn sự đồng hành của Quý phụ huynh và học viên!"
    except Exception as loi:
        ket_noi.rollback()
        print(f"[DAO-PhHv] Lỗi gui_phan_hoi_danh_gia: {loi}")
        return False, f"Lỗi khi lưu đánh giá: {loi}"
    finally:
        if con_tro:
            con_tro.close()
        ket_noi.close()

