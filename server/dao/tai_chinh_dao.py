# =============================================================================
# DAO: TÀI CHÍNH & THỐNG KÊ ĐIỀU HÀNH - SERVER/DAO/TAI_CHINH_DAO.PY
# Mô tả: Toàn bộ truy vấn MySQL & Transaction cho Kế Toán và Giám Đốc:
#        hoa_don_hoc_phi, phieu_thu_tien, bang_luong_gia_su, thống kê 8 biểu đồ.
# =============================================================================

from datetime import date
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from server.utils.ket_noi_csdl import lay_ket_noi
from server.dao.danh_muc_dao import sinh_ma_tu_dong
from server.dao.lop_hoc_dao import _gui_thong_bao_nhanh, _dam_bao_cot_buoi_thu_lao


_DA_KT_COT_BL = False


def _dam_bao_cot_bang_luong(con_tro):
    """Đảm bảo bảng bang_luong_gia_su có cột ghi_chu_duyet và buoi_hoc có cột don_gia_thu_lao_buoi."""
    global _DA_KT_COT_BL
    _dam_bao_cot_buoi_thu_lao(con_tro)
    if _DA_KT_COT_BL:
        return
    try:
        con_tro.execute("SHOW COLUMNS FROM bang_luong_gia_su LIKE 'ghi_chu_duyet'")
        if not con_tro.fetchone():
            con_tro.execute("ALTER TABLE bang_luong_gia_su ADD COLUMN ghi_chu_duyet NVARCHAR(255) AFTER ngay_duyet")
        _DA_KT_COT_BL = True
    except Exception:
        pass


def _kiem_tra_thang_nam(thang_nam: str) -> tuple[int, int] | None:
    try:
        parts = (thang_nam or "").strip().split("-")
        thang, nam = int(parts[0]), int(parts[1])
        if len(parts) != 2 or not (1 <= thang <= 12) or nam < 2000:
            return None
        return thang, nam
    except Exception:
        return None


def _dem_so_buoi_thuc_te_hd(con_tro, ma_dang_ky: str, thang: int, nam: int, so_buoi_tuan: int) -> tuple[int, str]:
    """Đếm buổi học thực tế của học viên từ ngày tham gia lớp trong tháng (trừ buổi hủy & nghỉ có phép); nếu chưa có lịch thì ước tính."""
    con_tro.execute(
        """
        SELECT COUNT(*) AS cnt
        FROM buoi_hoc bh
        JOIN hoc_vien_trong_lop hvl ON bh.ma_lop = hvl.ma_lop AND hvl.trang_thai_hoc = 'dang_hoc'
        JOIN dang_ky_nhap_hoc dk ON dk.ma_dang_ky = hvl.ma_dang_ky
        WHERE hvl.ma_dang_ky = %s
          AND MONTH(bh.ngay_hoc) = %s AND YEAR(bh.ngay_hoc) = %s
          AND bh.ngay_hoc >= COALESCE(hvl.ngay_tham_gia, dk.ngay_du_kien_bat_dau, '1900-01-01')
          AND bh.trang_thai <> 'da_huy'
          AND NOT EXISTS (
              SELECT 1 FROM diem_danh_buoi_hoc dd
              WHERE dd.ma_buoi_hoc = bh.ma_buoi_hoc
                AND dd.ma_hoc_vien = hvl.ma_hoc_vien
                AND dd.co_mat = 'vang_co_phep'
          )
        """,
        (ma_dang_ky, thang, nam),
    )
    cnt = int((con_tro.fetchone() or {}).get("cnt") or 0)
    if cnt > 0:
        return cnt, "thực tế"
    return max(1, int(so_buoi_tuan or 2)) * 4, "ước tính"


def lay_danh_sach_hoa_don(chi_con_no: bool = False) -> list[dict]:
    """Lấy danh sách hóa đơn học phí kèm tên học viên, phụ huynh, tài khoản PH và cờ quá hạn."""
    ket_noi = lay_ket_noi()
    if not ket_noi:
        return []
    con_tro = None
    try:
        con_tro = ket_noi.cursor(dictionary=True)
        sql = """
            SELECT hd.*, dk.ma_hoc_vien, hv.ho_ten_hoc_vien,
                   ph.ma_phu_huynh, ph.ho_ten_phu_huynh, ph.so_dien_thoai, ph.ma_nguoi_dung AS ma_tk_phu_huynh
            FROM hoa_don_hoc_phi hd
            JOIN dang_ky_nhap_hoc dk ON hd.ma_dang_ky = dk.ma_dang_ky
            JOIN hoc_vien hv ON dk.ma_hoc_vien = hv.ma_hoc_vien
            JOIN phu_huynh ph ON hv.ma_phu_huynh = ph.ma_phu_huynh
        """
        if chi_con_no:
            sql += " WHERE hd.so_tien_con_no > 0"
        sql += " ORDER BY hd.ngay_phat_hanh DESC"
        con_tro.execute(sql)
        ds = con_tro.fetchall()
        hom_nay = date.today().isoformat()
        for d in ds:
            for k in ("tong_tien_hoc_phi", "so_tien_da_dong", "so_tien_con_no"):
                d[k] = float(d[k] or 0)
            for k in ("han_dong_tien", "ngay_phat_hanh"):
                if d.get(k):
                    d[k] = str(d[k])
            d["qua_han"] = bool(
                d["so_tien_con_no"] > 0
                and d.get("han_dong_tien")
                and str(d["han_dong_tien"])[:10] < hom_nay
            )
        return ds
    except Exception as loi:
        print(f"[DAO-TaiChinh] Lỗi lay_danh_sach_hoa_don: {loi}")
        return []
    finally:
        if con_tro:
            con_tro.close()
        ket_noi.close()


def tao_hoa_don_hoc_phi(ma_dang_ky: str, thang_nam: str, so_buoi: int | None, han_dong: str) -> tuple[bool, str]:
    """Xác định khoản phải thu & phát hành hóa đơn học phí (hỗ trợ tự đếm buổi thực tế nếu so_buoi=None)."""
    thang_nam = (thang_nam or "").strip()
    tn = _kiem_tra_thang_nam(thang_nam)
    if not tn:
        return False, "Tháng/năm phải đúng định dạng MM-YYYY (ví dụ: 12-2026)."
    thang, nam = tn

    han_dong_s = (han_dong or "").strip()
    if han_dong_s:
        try:
            date.fromisoformat(han_dong_s)
        except ValueError:
            return False, "Hạn đóng tiền phải theo định dạng YYYY-MM-DD."

    if so_buoi is not None and int(so_buoi) <= 0:
        return False, "Số buổi học tính phí phải lớn hơn 0."

    ma_hd = sinh_ma_tu_dong("hoa_don_hoc_phi", "ma_hoa_don", f"HD{thang_nam.replace('-','')}_", 2)
    ket_noi = lay_ket_noi()
    if not ket_noi:
        return False, "Không kết nối được CSDL."
    con_tro = None
    try:
        con_tro = ket_noi.cursor(dictionary=True)
        con_tro.execute(
            """
            SELECT dk.muc_phi_thoa_thuan, dk.so_buoi_tuan, dk.trang_thai_hop_dong,
                   hv.ho_ten_hoc_vien, ph.ma_nguoi_dung AS ma_tk_ph
            FROM dang_ky_nhap_hoc dk
            JOIN hoc_vien hv ON dk.ma_hoc_vien = hv.ma_hoc_vien
            JOIN phu_huynh ph ON hv.ma_phu_huynh = ph.ma_phu_huynh
            WHERE dk.ma_dang_ky=%s
            """,
            (ma_dang_ky,)
        )
        dk = con_tro.fetchone()
        if not dk:
            return False, f"Không tìm thấy hợp đồng đăng ký {ma_dang_ky}."
        if dk["trang_thai_hop_dong"] == "da_huy":
            return False, f"Hợp đồng {ma_dang_ky} đã hủy, không thể phát hành hóa đơn."
        if dk["trang_thai_hop_dong"] == "cho_xep_lop":
            return False, f"Hợp đồng {ma_dang_ky} chưa xếp học viên vào lớp (Chờ xếp lớp). Vui lòng xếp lớp trước khi phát hành hóa đơn."

        con_tro.execute(
            "SELECT ma_hoa_don FROM hoa_don_hoc_phi WHERE ma_dang_ky=%s AND thang_nam=%s LIMIT 1",
            (ma_dang_ky, thang_nam)
        )
        da_co = con_tro.fetchone()
        if da_co:
            return False, f"Hợp đồng {ma_dang_ky} đã có hóa đơn tháng {thang_nam} ({da_co['ma_hoa_don']})."

        so_buoi_tinh = int(so_buoi) if so_buoi is not None else _dem_so_buoi_thuc_te_hd(
            con_tro, ma_dang_ky, thang, nam, dk.get("so_buoi_tuan")
        )[0]
        tong_tien = float(dk["muc_phi_thoa_thuan"]) * so_buoi_tinh
        ma_vietqr = f"VIETQR|GSVT|{ma_hd}|{int(tong_tien)}|{ma_dang_ky}"
        con_tro.execute(
            """
            INSERT INTO hoa_don_hoc_phi
                (ma_hoa_don, ma_dang_ky, thang_nam, tong_so_buoi_hoc,
                 tong_tien_hoc_phi, so_tien_da_dong, so_tien_con_no, han_dong_tien, ma_vietqr, trang_thai)
            VALUES (%s, %s, %s, %s, %s, 0.00, %s, %s, %s, 'chua_dong')
            """,
            (ma_hd, ma_dang_ky, thang_nam, so_buoi_tinh, tong_tien, tong_tien, han_dong_s or None, ma_vietqr)
        )
        if dk.get("ma_tk_ph"):
            _gui_thong_bao_nhanh(
                con_tro,
                None,
                [dk["ma_tk_ph"]],
                f"Thông báo học phí tháng {thang_nam} — {ma_hd}",
                f"Hóa đơn học phí {ma_hd} cho học viên {dk['ho_ten_hoc_vien']} tháng {thang_nam} "
                f"({so_buoi_tinh} buổi): {tong_tien:,.0f} đ. Hạn đóng: {han_dong_s or 'theo quy định'}.",
                loai="hoc_phi",
            )
        ket_noi.commit()
        return True, f"Phát hành hóa đơn {ma_hd} ({so_buoi_tinh} buổi · {tong_tien:,.0f}đ) thành công."
    except Exception as loi:
        ket_noi.rollback()
        return False, f"Lỗi phát hành hóa đơn: {loi}"
    finally:
        if con_tro:
            con_tro.close()
        ket_noi.close()


def tao_hoa_don_hang_loat(thang_nam: str, han_dong: str = "") -> tuple[bool, str]:
    """Phát hành hàng loạt hóa đơn tháng cho tất cả hợp đồng 'da_vao_lop' chưa có hóa đơn tháng đó."""
    thang_nam = (thang_nam or "").strip()
    tn = _kiem_tra_thang_nam(thang_nam)
    if not tn:
        return False, "Tháng/năm phải đúng định dạng MM-YYYY (ví dụ: 12-2026)."
    thang, nam = tn

    han_dong_s = (han_dong or "").strip()
    if han_dong_s:
        try:
            date.fromisoformat(han_dong_s)
        except ValueError:
            return False, "Hạn đóng tiền phải theo định dạng YYYY-MM-DD."

    ket_noi = lay_ket_noi()
    if not ket_noi:
        return False, "Không kết nối được CSDL."
    con_tro = None
    try:
        con_tro = ket_noi.cursor(dictionary=True)
        con_tro.execute(
            """
            SELECT dk.ma_dang_ky, dk.muc_phi_thoa_thuan, dk.so_buoi_tuan,
                   hv.ho_ten_hoc_vien, ph.ma_nguoi_dung AS ma_tk_ph
            FROM dang_ky_nhap_hoc dk
            JOIN hoc_vien hv ON dk.ma_hoc_vien = hv.ma_hoc_vien
            JOIN phu_huynh ph ON hv.ma_phu_huynh = ph.ma_phu_huynh
            LEFT JOIN hoa_don_hoc_phi hd ON hd.ma_dang_ky = dk.ma_dang_ky AND hd.thang_nam = %s
            WHERE dk.trang_thai_hop_dong = 'da_vao_lop' AND hd.ma_hoa_don IS NULL
            ORDER BY dk.ma_dang_ky
            """,
            (thang_nam,),
        )
        ds_can_tao = con_tro.fetchall()
        if not ds_can_tao:
            return False, f"Tất cả hợp đồng đang học đều đã có hóa đơn tháng {thang_nam} (hoặc chưa có hợp đồng 'da_vao_lop')."

        prefix = f"HD{thang_nam.replace('-', '')}_"
        con_tro.execute(
            "SELECT COALESCE(MAX(CAST(SUBSTRING(ma_hoa_don, %s) AS UNSIGNED)), 0) AS max_so "
            "FROM hoa_don_hoc_phi WHERE ma_hoa_don LIKE %s",
            (len(prefix) + 1, f"{prefix}%"),
        )
        so_tt = int((con_tro.fetchone() or {}).get("max_so") or 0)

        tong_cong = 0.0
        for dk in ds_can_tao:
            so_tt += 1
            ma_hd = f"{prefix}{so_tt:02d}"
            while True:
                con_tro.execute("SELECT 1 FROM hoa_don_hoc_phi WHERE ma_hoa_don=%s", (ma_hd,))
                if not con_tro.fetchone():
                    break
                so_tt += 1
                ma_hd = f"{prefix}{so_tt:02d}"
            so_buoi_tinh, _nguon = _dem_so_buoi_thuc_te_hd(con_tro, dk["ma_dang_ky"], thang, nam, dk.get("so_buoi_tuan"))
            tong_tien = float(dk["muc_phi_thoa_thuan"]) * so_buoi_tinh
            ma_vietqr = f"VIETQR|GSVT|{ma_hd}|{int(tong_tien)}|{dk['ma_dang_ky']}"
            con_tro.execute(
                """
                INSERT INTO hoa_don_hoc_phi
                    (ma_hoa_don, ma_dang_ky, thang_nam, tong_so_buoi_hoc,
                     tong_tien_hoc_phi, so_tien_da_dong, so_tien_con_no, han_dong_tien, ma_vietqr, trang_thai)
                VALUES (%s, %s, %s, %s, %s, 0.00, %s, %s, %s, 'chua_dong')
                """,
                (ma_hd, dk["ma_dang_ky"], thang_nam, so_buoi_tinh, tong_tien, tong_tien, han_dong_s or None, ma_vietqr),
            )
            if dk.get("ma_tk_ph"):
                _gui_thong_bao_nhanh(
                    con_tro,
                    None,
                    [dk["ma_tk_ph"]],
                    f"Thông báo học phí tháng {thang_nam} — {ma_hd}",
                    f"Hóa đơn học phí {ma_hd} cho học viên {dk['ho_ten_hoc_vien']} tháng {thang_nam} "
                    f"({so_buoi_tinh} buổi): {tong_tien:,.0f} đ. Hạn đóng: {han_dong_s or 'theo quy định'}.",
                    loai="hoc_phi",
                )
            tong_cong += tong_tien

        ket_noi.commit()
        return True, f"Đã phát hành hàng loạt {len(ds_can_tao)} hóa đơn tháng {thang_nam} (Tổng phải thu: {tong_cong:,.0f}đ)."
    except Exception as loi:
        ket_noi.rollback()
        return False, f"Lỗi phát hành hóa đơn hàng loạt: {loi}"
    finally:
        if con_tro:
            con_tro.close()
        ket_noi.close()


def ghi_nhan_thanh_toan(ma_hoa_don: str, so_tien_thu: float, hinh_thuc: str, ma_gd: str, ma_nv: str, ghi_chu: str = "") -> tuple[bool, str]:
    """Transaction ghi nhận thanh toán & lập phiếu thu tiền, tự gạch nợ hóa đơn."""
    if hinh_thuc not in ("chuyen_khoan_vietqr", "tien_mat_tai_quay"):
        return False, "Hình thức nộp chỉ nhận 'chuyen_khoan_vietqr' hoặc 'tien_mat_tai_quay'."
    ma_pt = sinh_ma_tu_dong("phieu_thu_tien", "ma_phieu_thu", "PT", 4)
    ket_noi = lay_ket_noi()
    if not ket_noi:
        return False, "Không kết nối được CSDL."
    con_tro = None
    try:
        con_tro = ket_noi.cursor(dictionary=True)
        con_tro.execute(
            """
            SELECT hd.tong_tien_hoc_phi, hd.so_tien_da_dong, hd.so_tien_con_no, hd.thang_nam,
                   hv.ho_ten_hoc_vien, ph.ma_nguoi_dung AS ma_tk_ph
            FROM hoa_don_hoc_phi hd
            JOIN dang_ky_nhap_hoc dk ON hd.ma_dang_ky = dk.ma_dang_ky
            JOIN hoc_vien hv ON dk.ma_hoc_vien = hv.ma_hoc_vien
            JOIN phu_huynh ph ON hv.ma_phu_huynh = ph.ma_phu_huynh
            WHERE hd.ma_hoa_don=%s
            """,
            (ma_hoa_don,)
        )
        hd = con_tro.fetchone()
        if not hd:
            return False, f"Không tìm thấy hóa đơn {ma_hoa_don}."
        con_no_cu = float(hd["so_tien_con_no"])
        if con_no_cu <= 0:
            return False, f"Hóa đơn {ma_hoa_don} đã thanh toán đủ."
        if so_tien_thu <= 0 or so_tien_thu > con_no_cu:
            return False, f"Số tiền thu phải > 0 và ≤ số tiền còn nợ ({con_no_cu:,.0f}đ)."

        con_tro.execute(
            """
            INSERT INTO phieu_thu_tien
                (ma_phieu_thu, ma_hoa_don, ma_nhan_vien_thu, so_tien_thu, hinh_thuc_nop, ma_giao_dich_ngan_hang, ghi_chu)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            """,
            (ma_pt, ma_hoa_don, ma_nv, so_tien_thu, hinh_thuc, ma_gd or None, ghi_chu or None)
        )

        da_dong_moi = float(hd["so_tien_da_dong"]) + so_tien_thu
        con_no_moi = max(0.0, float(hd["tong_tien_hoc_phi"]) - da_dong_moi)
        tt_moi = "da_thanh_toan" if con_no_moi <= 0 else "con_no"
        con_tro.execute(
            "UPDATE hoa_don_hoc_phi SET so_tien_da_dong=%s, so_tien_con_no=%s, trang_thai=%s WHERE ma_hoa_don=%s",
            (da_dong_moi, con_no_moi, tt_moi, ma_hoa_don)
        )
        _gui_thong_bao_nhanh(
            con_tro,
            None,
            [hd.get("ma_tk_ph")],
            f"Xác nhận thu học phí {ma_pt} ({ma_hoa_don})",
            f"Trung tâm đã ghi nhận phiếu thu {ma_pt} cho học viên {hd['ho_ten_hoc_vien']} "
            f"(HĐ {ma_hoa_don}, tháng {hd['thang_nam']}): {so_tien_thu:,.0f} đ. Còn nợ: {con_no_moi:,.0f} đ.",
            loai="hoc_phi",
        )
        ket_noi.commit()
        return True, f"Lập phiếu thu {ma_pt} ({so_tien_thu:,.0f}đ) thành công. Còn nợ: {con_no_moi:,.0f}đ."
    except Exception as loi:
        ket_noi.rollback()
        return False, f"Lỗi lập phiếu thu: {loi}"
    finally:
        if con_tro:
            con_tro.close()
        ket_noi.close()


def lay_lich_su_phieu_thu() -> list[dict]:
    """Lấy lịch sử phiếu thu tiền học phí."""
    ket_noi = lay_ket_noi()
    if not ket_noi:
        return []
    con_tro = None
    try:
        con_tro = ket_noi.cursor(dictionary=True)
        sql = """
            SELECT pt.*, hd.ma_dang_ky, hd.thang_nam, hv.ho_ten_hoc_vien,
                   ph.ho_ten_phu_huynh, nv.ho_ten AS ten_nhan_vien_thu
            FROM phieu_thu_tien pt
            JOIN hoa_don_hoc_phi hd ON pt.ma_hoa_don = hd.ma_hoa_don
            JOIN dang_ky_nhap_hoc dk ON hd.ma_dang_ky = dk.ma_dang_ky
            JOIN hoc_vien hv ON dk.ma_hoc_vien = hv.ma_hoc_vien
            JOIN phu_huynh ph ON hv.ma_phu_huynh = ph.ma_phu_huynh
            LEFT JOIN nhan_vien nv ON pt.ma_nhan_vien_thu = nv.ma_nhan_vien
            ORDER BY pt.ngay_thu DESC
        """
        con_tro.execute(sql)
        ds = con_tro.fetchall()
        for d in ds:
            d["so_tien_thu"] = float(d["so_tien_thu"] or 0)
            if d.get("ngay_thu"):
                d["ngay_thu"] = str(d["ngay_thu"])
        return ds
    except Exception as loi:
        print(f"[DAO-TaiChinh] Lỗi lay_lich_su_phieu_thu: {loi}")
        return []
    finally:
        if con_tro:
            con_tro.close()
        ket_noi.close()


def tong_hop_buoi_day_thang(thang_nam: str) -> list[dict]:
    """Tổng hợp số buổi dạy đã hoàn thành theo tháng (định dạng MM-YYYY) của từng gia sư (kèm thưởng/phạt đã lưu nếu có)."""
    ket_noi = lay_ket_noi()
    if not ket_noi:
        return []
    con_tro = None
    tn = _kiem_tra_thang_nam(thang_nam)
    if not tn:
        return []
    thang, nam = tn
    try:
        con_tro = ket_noi.cursor(dictionary=True)
        _dam_bao_cot_bang_luong(con_tro)
        sql = """
            SELECT gs.ma_gia_su, gs.ho_ten_gia_su,
                   COUNT(bh.ma_buoi_hoc) AS tong_so_buoi_day,
                   COALESCE(SUM(COALESCE(
                       bh.don_gia_thu_lao_buoi,
                       (SELECT pc.muc_thu_lao_thoa_thuan
                        FROM phan_cong_gia_su pc
                        WHERE pc.ma_lop = bh.ma_lop
                          AND pc.ma_gia_su = gs.ma_gia_su
                          AND pc.trang_thai IN ('dang_phu_trach', 'da_ket_thuc')
                        ORDER BY pc.ma_phan_cong DESC
                        LIMIT 1),
                       lh.don_gia_thu_lao_gs
                   )), 0) AS tong_thu_lao,
                   bl.ma_bang_luong,
                   bl.trang_thai AS trang_thai_bang_luong,
                   COALESCE(bl.tien_thuong, 0) AS tien_thuong,
                   COALESCE(bl.tien_phat, 0) AS tien_phat,
                   bl.ghi_chu_duyet
            FROM buoi_hoc bh
            JOIN ho_so_gia_su gs ON bh.ma_gia_su_giang_day = gs.ma_gia_su
            JOIN lop_hoc lh ON bh.ma_lop = lh.ma_lop
            LEFT JOIN bang_luong_gia_su bl ON bl.ma_gia_su = gs.ma_gia_su AND bl.thang_nam = %s
            WHERE bh.trang_thai = 'hoan_thanh'
              AND MONTH(bh.ngay_hoc) = %s AND YEAR(bh.ngay_hoc) = %s
            GROUP BY gs.ma_gia_su, gs.ho_ten_gia_su, bl.ma_bang_luong, bl.trang_thai,
                     bl.tien_thuong, bl.tien_phat, bl.ghi_chu_duyet
            ORDER BY gs.ho_ten_gia_su
        """
        con_tro.execute(sql, (thang_nam.strip(), thang, nam))
        ds = con_tro.fetchall()
        for d in ds:
            d["tong_so_buoi_day"] = int(d["tong_so_buoi_day"] or 0)
            d["tong_thu_lao"] = float(d["tong_thu_lao"] or 0)
            d["tien_thuong"] = float(d.get("tien_thuong") or 0)
            d["tien_phat"] = float(d.get("tien_phat") or 0)
        return ds
    except Exception as loi:
        print(f"[DAO-TaiChinh] Lỗi tong_hop_buoi_day_thang: {loi}")
        return []
    finally:
        if con_tro:
            con_tro.close()
        ket_noi.close()


def _upsert_bang_luong_tx(
    con_tro, ma_gia_su: str, thang_nam: str, so_buoi_chuan: int,
    thu_lao_chuan: float, thuong: float = 0, phat: float = 0,
) -> tuple[bool, str, float]:
    ma_bl = f"BL{thang_nam.replace('-', '')}_{ma_gia_su}"
    thuc_linh = max(0.0, float(thu_lao_chuan) + float(thuong) - float(phat))
    con_tro.execute("SELECT trang_thai FROM bang_luong_gia_su WHERE ma_bang_luong=%s", (ma_bl,))
    cu = con_tro.fetchone()
    if cu and cu["trang_thai"] in ("da_duyet", "da_thanh_toan"):
        return False, ma_bl, thuc_linh
    con_tro.execute(
        """
        INSERT INTO bang_luong_gia_su
            (ma_bang_luong, ma_gia_su, thang_nam, tong_so_buoi_day, tong_thu_lao,
             tien_thuong, tien_phat, thuc_linh, trang_thai, ghi_chu_duyet)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, 'cho_giam_doc_duyet', NULL)
        ON DUPLICATE KEY UPDATE
            tong_so_buoi_day=VALUES(tong_so_buoi_day), tong_thu_lao=VALUES(tong_thu_lao),
            tien_thuong=VALUES(tien_thuong), tien_phat=VALUES(tien_phat),
            thuc_linh=VALUES(thuc_linh), trang_thai='cho_giam_doc_duyet', ghi_chu_duyet=NULL
        """,
        (ma_bl, ma_gia_su, thang_nam, so_buoi_chuan, thu_lao_chuan, float(thuong), float(phat), thuc_linh),
    )
    return True, ma_bl, thuc_linh


def tinh_va_luu_bang_luong(
    ma_gia_su: str, thang_nam: str,
    so_buoi: int | None = None, tong_thu_lao: float | None = None,
    thuong: float = 0, phat: float = 0,
) -> tuple[bool, str]:
    """Đối soát trực tiếp số buổi hoàn thành & thù lao từ CSDL, lưu bảng lương gửi Giám đốc duyệt."""
    thang_nam = (thang_nam or "").strip()
    tn = _kiem_tra_thang_nam(thang_nam)
    if not tn:
        return False, "Tháng/năm phải đúng định dạng MM-YYYY."
    if thuong < 0 or phat < 0:
        return False, "Tiền thưởng và tiền phạt phải ≥ 0."

    ds_th = tong_hop_buoi_day_thang(thang_nam)
    th_gs = next((x for x in ds_th if x["ma_gia_su"] == ma_gia_su), None)
    if not th_gs or int(th_gs["tong_so_buoi_day"]) <= 0:
        return False, f"Gia sư {ma_gia_su} chưa có buổi dạy 'hoan_thanh' nào trong tháng {thang_nam}."

    so_buoi_chuan = int(th_gs["tong_so_buoi_day"])
    thu_lao_chuan = float(th_gs["tong_thu_lao"])
    ket_noi = lay_ket_noi()
    if not ket_noi:
        return False, "Không kết nối được CSDL."
    con_tro = None
    try:
        con_tro = ket_noi.cursor(dictionary=True)
        _dam_bao_cot_bang_luong(con_tro)
        ok_luu, ma_bl, thuc_linh = _upsert_bang_luong_tx(
            con_tro, ma_gia_su, thang_nam, so_buoi_chuan, thu_lao_chuan, thuong, phat
        )
        if not ok_luu:
            return False, f"Bảng lương {ma_bl} đã duyệt hoặc chi trả, không thể tính đè."

        con_tro.execute("SELECT ma_nguoi_dung FROM tai_khoan_nguoi_dung WHERE vai_tro='giam_doc' AND trang_thai='hoat_dong'")
        ds_gd = [r["ma_nguoi_dung"] for r in con_tro.fetchall()]
        _gui_thong_bao_nhanh(
            con_tro,
            None,
            ds_gd,
            f"Bảng lương chờ duyệt — {ma_bl}",
            f"Kế toán vừa đối soát bảng lương {ma_bl} (Gia sư {ma_gia_su}, tháng {thang_nam}): "
            f"{so_buoi_chuan} buổi, thực lĩnh {thuc_linh:,.0f} đ. Vui lòng xem xét phê duyệt.",
            loai="chung",
        )
        ket_noi.commit()
        return True, f"Đã lập & đối soát bảng lương {ma_bl} ({so_buoi_chuan} buổi · Thực lĩnh: {thuc_linh:,.0f}đ) — Chờ Giám đốc duyệt."
    except Exception as loi:
        ket_noi.rollback()
        return False, f"Lỗi lưu bảng lương: {loi}"
    finally:
        if con_tro:
            con_tro.close()
        ket_noi.close()


def tinh_bang_luong_hang_loat(thang_nam: str) -> tuple[bool, str]:
    """Lập/cập nhật hàng loạt bảng lương cho tất cả gia sư có buổi hoàn thành trong tháng (bỏ qua BL đã duyệt/đã trả)."""
    thang_nam = (thang_nam or "").strip()
    tn = _kiem_tra_thang_nam(thang_nam)
    if not tn:
        return False, "Tháng/năm phải đúng định dạng MM-YYYY."

    ds_th = tong_hop_buoi_day_thang(thang_nam)
    ds_can_lap = [
        x for x in ds_th
        if int(x.get("tong_so_buoi_day") or 0) > 0
        and x.get("trang_thai_bang_luong") not in ("da_duyet", "da_thanh_toan")
    ]
    if not ds_can_lap:
        return False, f"Không có gia sư nào cần lập/cập nhật bảng lương cho tháng {thang_nam}."

    ket_noi = lay_ket_noi()
    if not ket_noi:
        return False, "Không kết nối được CSDL."
    con_tro = None
    try:
        con_tro = ket_noi.cursor(dictionary=True)
        _dam_bao_cot_bang_luong(con_tro)
        so_luu = 0
        tong_quy = 0.0
        for x in ds_can_lap:
            ok_luu, _ma, thuc_linh = _upsert_bang_luong_tx(
                con_tro,
                x["ma_gia_su"],
                thang_nam,
                int(x["tong_so_buoi_day"]),
                float(x["tong_thu_lao"]),
                float(x.get("tien_thuong") or 0),
                float(x.get("tien_phat") or 0),
            )
            if ok_luu:
                so_luu += 1
                tong_quy += thuc_linh
        if so_luu == 0:
            return False, f"Các bảng lương tháng {thang_nam} đều đã duyệt hoặc chi trả."

        con_tro.execute("SELECT ma_nguoi_dung FROM tai_khoan_nguoi_dung WHERE vai_tro='giam_doc' AND trang_thai='hoat_dong'")
        ds_gd = [r["ma_nguoi_dung"] for r in con_tro.fetchall()]
        _gui_thong_bao_nhanh(
            con_tro,
            None,
            ds_gd,
            f"Lập hàng loạt {so_luu} bảng lương tháng {thang_nam}",
            f"Kế toán vừa đối soát và gửi {so_luu} bảng lương tháng {thang_nam} (Tổng thực lĩnh: {tong_quy:,.0f} đ). Vui lòng xem xét duyệt.",
            loai="chung",
        )
        ket_noi.commit()
        return True, f"Đã lập/gửi duyệt {so_luu} bảng lương tháng {thang_nam} (Tổng thực lĩnh: {tong_quy:,.0f}đ)."
    except Exception as loi:
        ket_noi.rollback()
        return False, f"Lỗi lập bảng lương hàng loạt: {loi}"
    finally:
        if con_tro:
            con_tro.close()
        ket_noi.close()


def duyet_bang_luong(ma_bang_luong: str, ma_giam_doc: str, chap_nhan: bool = True, ghi_chu: str = "") -> tuple[bool, str]:
    """Giám đốc phê duyệt hoặc trả lại bảng lương cho Kế toán đối soát lại."""
    ket_noi = lay_ket_noi()
    if not ket_noi:
        return False, "Không kết nối được CSDL."
    con_tro = None
    try:
        con_tro = ket_noi.cursor(dictionary=True)
        _dam_bao_cot_bang_luong(con_tro)
        con_tro.execute("SELECT trang_thai, ma_gia_su, thang_nam, thuc_linh FROM bang_luong_gia_su WHERE ma_bang_luong=%s", (ma_bang_luong,))
        bl = con_tro.fetchone()
        if not bl:
            return False, f"Không tìm thấy bảng lương {ma_bang_luong}."
        if bl["trang_thai"] == "da_thanh_toan":
            return False, f"Bảng lương {ma_bang_luong} đã chi trả hoàn tất."
        if chap_nhan and bl["trang_thai"] == "da_duyet":
            return False, f"Bảng lương {ma_bang_luong} đã được duyệt trước đó."
        if bl["trang_thai"] != "cho_giam_doc_duyet":
            return False, f"Bảng lương {ma_bang_luong} đang ở trạng thái '{bl['trang_thai']}', chưa ở bước chờ Giám đốc duyệt."

        con_tro.execute("SELECT ma_nguoi_dung FROM tai_khoan_nguoi_dung WHERE vai_tro='ke_toan' AND trang_thai='hoat_dong'")
        ds_kt = [r["ma_nguoi_dung"] for r in con_tro.fetchall()]
        if chap_nhan:
            con_tro.execute(
                "UPDATE bang_luong_gia_su SET trang_thai='da_duyet', ma_giam_doc_duyet=%s, ngay_duyet=%s, ghi_chu_duyet=%s WHERE ma_bang_luong=%s",
                (ma_giam_doc, date.today().isoformat(), (ghi_chu or "").strip() or None, ma_bang_luong)
            )
            _gui_thong_bao_nhanh(
                con_tro,
                None,
                ds_kt,
                f"Giám đốc đã duyệt bảng lương {ma_bang_luong}",
                f"Bảng lương {ma_bang_luong} ({bl['ma_gia_su']}, tháng {bl['thang_nam']}, "
                f"{float(bl['thuc_linh']):,.0f} đ) đã được phê duyệt. Kế toán có thể xác nhận chi trả.",
                loai="chung",
            )
            tb = f"Giám đốc đã duyệt bảng lương {ma_bang_luong}."
        else:
            ly_do = (ghi_chu or "").strip()
            if not ly_do:
                return False, "Vui lòng nhập lý do khi trả lại bảng lương cho Kế toán."
            con_tro.execute(
                "UPDATE bang_luong_gia_su SET trang_thai='cho_ke_toan_lap', ma_giam_doc_duyet=%s, ngay_duyet=%s, ghi_chu_duyet=%s WHERE ma_bang_luong=%s",
                (ma_giam_doc, date.today().isoformat(), ly_do, ma_bang_luong)
            )
            _gui_thong_bao_nhanh(
                con_tro,
                None,
                ds_kt,
                f"Trả lại bảng lương {ma_bang_luong} để tính lại",
                f"Giám đốc đã trả lại bảng lương {ma_bang_luong} ({bl['ma_gia_su']}, tháng {bl['thang_nam']}). Lý do: {ly_do}",
                loai="canh_bao",
            )
            tb = f"Đã trả lại bảng lương {ma_bang_luong} cho Kế toán kiểm tra lại."
        ket_noi.commit()
        return True, tb
    except Exception as loi:
        ket_noi.rollback()
        return False, f"Lỗi duyệt bảng lương: {loi}"
    finally:
        if con_tro:
            con_tro.close()
        ket_noi.close()


def xac_nhan_chi_tra_luong(ma_bang_luong: str, hinh_thuc: str = "chuyen_khoan_ngan_hang") -> tuple[bool, str]:
    """Kế toán xác nhận đã chi trả lương cho gia sư (bắt buộc đã được Giám đốc duyệt)."""
    ket_noi = lay_ket_noi()
    if not ket_noi:
        return False, "Không kết nối được CSDL."
    con_tro = None
    try:
        con_tro = ket_noi.cursor(dictionary=True)
        con_tro.execute(
            """
            SELECT bl.trang_thai, bl.thang_nam, bl.thuc_linh, gs.ma_nguoi_dung, gs.ho_ten_gia_su
            FROM bang_luong_gia_su bl
            JOIN ho_so_gia_su gs ON bl.ma_gia_su = gs.ma_gia_su
            WHERE bl.ma_bang_luong=%s
            """,
            (ma_bang_luong,)
        )
        bl = con_tro.fetchone()
        if not bl:
            return False, f"Không tìm thấy bảng lương {ma_bang_luong}."
        if bl["trang_thai"] == "da_thanh_toan":
            return False, f"Bảng lương {ma_bang_luong} đã được chi trả trước đó."
        if bl["trang_thai"] != "da_duyet":
            return False, f"Bảng lương {ma_bang_luong} đang ở trạng thái '{bl['trang_thai']}', cần Giám đốc duyệt ('da_duyet') trước khi chi trả."

        con_tro.execute(
            "UPDATE bang_luong_gia_su SET trang_thai='da_thanh_toan', ngay_thanh_toan=%s, hinh_thuc_thanh_toan=%s WHERE ma_bang_luong=%s",
            (date.today().isoformat(), hinh_thuc, ma_bang_luong)
        )
        _gui_thong_bao_nhanh(
            con_tro,
            None,
            [bl.get("ma_nguoi_dung")],
            f"Đã chi trả thù lao tháng {bl['thang_nam']} ({ma_bang_luong})",
            f"Kế toán đã xác nhận chi trả thù lao tháng {bl['thang_nam']} ({ma_bang_luong}): "
            f"{float(bl['thuc_linh']):,.0f} đ ({hinh_thuc}).",
            loai="chung",
        )
        ket_noi.commit()
        return True, f"Đã xác nhận chi trả bảng lương {ma_bang_luong} ({float(bl['thuc_linh']):,.0f}đ)."
    except Exception as loi:
        ket_noi.rollback()
        return False, f"Lỗi chi trả lương: {loi}"
    finally:
        if con_tro:
            con_tro.close()
        ket_noi.close()


def cap_nhat_don_gia_thu_lao(ma_lop: str, don_gia_moi: float) -> tuple[bool, str]:
    """Cập nhật đơn giá thù lao cho các buổi sắp tới (chốt nguyên giá cũ cho các buổi đã hoàn thành trước đó)."""
    if float(don_gia_moi or 0) <= 0:
        return False, "Đơn giá thù lao phải lớn hơn 0."
    ket_noi = lay_ket_noi()
    if not ket_noi:
        return False, "Không kết nối được CSDL."
    con_tro = None
    try:
        con_tro = ket_noi.cursor(dictionary=True)
        _dam_bao_cot_bang_luong(con_tro)
        con_tro.execute("SELECT ten_lop, don_gia_thu_lao_gs FROM lop_hoc WHERE ma_lop=%s", (ma_lop,))
        lop = con_tro.fetchone()
        if not lop:
            return False, f"Không tìm thấy lớp {ma_lop}."

        # Chốt giữ nguyên đơn giá cũ trên các buổi ĐÃ hoàn thành trước khi thay đổi giá mới
        con_tro.execute(
            """
            UPDATE buoi_hoc bh
            SET bh.don_gia_thu_lao_buoi = COALESCE(
                (SELECT pc.muc_thu_lao_thoa_thuan
                 FROM phan_cong_gia_su pc
                 WHERE pc.ma_lop = bh.ma_lop AND pc.ma_gia_su = bh.ma_gia_su_giang_day
                   AND pc.trang_thai IN ('dang_phu_trach', 'da_ket_thuc')
                 ORDER BY pc.ma_phan_cong DESC LIMIT 1),
                %s
            )
            WHERE bh.ma_lop = %s AND bh.trang_thai = 'hoan_thanh' AND bh.don_gia_thu_lao_buoi IS NULL
            """,
            (float(lop["don_gia_thu_lao_gs"] or 0), ma_lop),
        )
        so_buoi_giu_gia = con_tro.rowcount

        con_tro.execute("UPDATE lop_hoc SET don_gia_thu_lao_gs=%s WHERE ma_lop=%s", (don_gia_moi, ma_lop))
        con_tro.execute(
            """
            SELECT gs.ma_nguoi_dung
            FROM phan_cong_gia_su pc
            JOIN ho_so_gia_su gs ON pc.ma_gia_su = gs.ma_gia_su
            WHERE pc.ma_lop=%s AND pc.trang_thai IN ('dang_phu_trach', 'de_xuat_cho_xac_nhan')
            """,
            (ma_lop,),
        )
        ds_tk = [r["ma_nguoi_dung"] for r in con_tro.fetchall() if r.get("ma_nguoi_dung")]
        con_tro.execute(
            """
            UPDATE phan_cong_gia_su
            SET muc_thu_lao_thoa_thuan=%s
            WHERE ma_lop=%s AND trang_thai IN ('dang_phu_trach', 'de_xuat_cho_xac_nhan')
            """,
            (don_gia_moi, ma_lop),
        )
        so_pc = con_tro.rowcount
        if ds_tk:
            _gui_thong_bao_nhanh(
                con_tro, None, ds_tk,
                f"Cập nhật thù lao lớp {ma_lop}",
                f"Kế toán đã cập nhật đơn giá thù lao lớp {lop['ten_lop']} ({ma_lop}) thành {don_gia_moi:,.0f}đ/ca cho các buổi dạy mới.",
                loai="chung",
            )
        ket_noi.commit()
        bo_sung = f" (giữ nguyên giá cũ cho {so_buoi_giu_gia} buổi đã dạy)" if so_buoi_giu_gia else ""
        return True, f"Đã cập nhật đơn giá thù lao lớp {ma_lop} → {don_gia_moi:,.0f}đ/ca (đồng bộ {so_pc} phân công){bo_sung}."
    except Exception as loi:
        ket_noi.rollback()
        return False, f"Lỗi cập nhật đơn giá: {loi}"
    finally:
        if con_tro:
            con_tro.close()
        ket_noi.close()


def lay_bao_cao_thu_chi_thang(thang_nam: str) -> dict:
    """Tổng hợp đối soát Thu – Chi tháng MM-YYYY phục vụ Kế toán."""
    tn = _kiem_tra_thang_nam(thang_nam)
    if not tn:
        return {}
    thang, nam = tn
    thang_nam = f"{thang:02d}-{nam}"
    ket_noi = lay_ket_noi()
    if not ket_noi:
        return {}
    con_tro = None
    try:
        con_tro = ket_noi.cursor(dictionary=True)
        con_tro.execute(
            """
            SELECT COUNT(*) AS so_hd,
                   COALESCE(SUM(tong_tien_hoc_phi), 0) AS tong_phai_thu,
                   COALESCE(SUM(so_tien_da_dong), 0) AS da_thu_hd,
                   COALESCE(SUM(so_tien_con_no), 0) AS con_no_thang
            FROM hoa_don_hoc_phi WHERE thang_nam=%s
            """,
            (thang_nam,),
        )
        hd = con_tro.fetchone() or {}

        con_tro.execute(
            """
            SELECT COUNT(*) AS so_pt, COALESCE(SUM(so_tien_thu), 0) AS thuc_thu_pt
            FROM phieu_thu_tien
            WHERE MONTH(ngay_thu)=%s AND YEAR(ngay_thu)=%s
            """,
            (thang, nam),
        )
        pt = con_tro.fetchone() or {}

        con_tro.execute(
            """
            SELECT COUNT(*) AS so_qua_han, COALESCE(SUM(so_tien_con_no), 0) AS tong_qua_han
            FROM hoa_don_hoc_phi
            WHERE so_tien_con_no > 0 AND han_dong_tien IS NOT NULL AND han_dong_tien < CURDATE()
            """
        )
        qh = con_tro.fetchone() or {}

        con_tro.execute(
            """
            SELECT COUNT(*) AS so_bl,
                   COALESCE(SUM(thuc_linh), 0) AS tong_quy_luong,
                   COALESCE(SUM(CASE WHEN trang_thai='da_thanh_toan' THEN thuc_linh ELSE 0 END), 0) AS da_chi_tra,
                   COALESCE(SUM(CASE WHEN trang_thai IN ('cho_ke_toan_lap','cho_giam_doc_duyet','da_duyet') THEN thuc_linh ELSE 0 END), 0) AS cho_chi_tra
            FROM bang_luong_gia_su WHERE thang_nam=%s
            """,
            (thang_nam,),
        )
        bl = con_tro.fetchone() or {}

        thuc_thu = float(pt.get("thuc_thu_pt") or 0)
        da_chi = float(bl.get("da_chi_tra") or 0)
        return {
            "thang_nam": thang_nam,
            "so_hoa_don": int(hd.get("so_hd") or 0),
            "tong_phai_thu_thang": float(hd.get("tong_phai_thu") or 0),
            "con_no_thang": float(hd.get("con_no_thang") or 0),
            "so_phieu_thu": int(pt.get("so_pt") or 0),
            "thuc_thu_thang": thuc_thu,
            "so_hd_qua_han": int(qh.get("so_qua_han") or 0),
            "tong_no_qua_han": float(qh.get("tong_qua_han") or 0),
            "so_bang_luong": int(bl.get("so_bl") or 0),
            "tong_quy_luong_thang": float(bl.get("tong_quy_luong") or 0),
            "luong_da_chi_tra_thang": da_chi,
            "luong_cho_chi_tra_thang": float(bl.get("cho_chi_tra") or 0),
            "chenh_lech_thuc_thu_chi": thuc_thu - da_chi,
        }
    except Exception as loi:
        print(f"[DAO-TaiChinh] Lỗi lay_bao_cao_thu_chi_thang: {loi}")
        return {}
    finally:
        if con_tro:
            con_tro.close()
        ket_noi.close()


def lay_thong_ke_dieu_hanh() -> dict:
    """Tổng hợp số liệu Dashboard & 8 biểu đồ quản trị cho Giám đốc."""
    ket_noi = lay_ket_noi()
    if not ket_noi:
        return {}
    con_tro = None
    try:
        con_tro = ket_noi.cursor(dictionary=True)

        def _dem_nhom(sql: str) -> list[dict]:
            con_tro.execute(sql)
            rows = con_tro.fetchall()
            for r in rows:
                r["gia_tri"] = float(r["gia_tri"] or 0)
            return rows

        con_tro.execute("SELECT COUNT(*) AS c FROM hoc_vien WHERE trang_thai='dang_hoc'")
        tong_hv = con_tro.fetchone()["c"]
        con_tro.execute("SELECT COUNT(*) AS c FROM ho_so_gia_su WHERE trang_thai='chinh_thuc'")
        tong_gs = con_tro.fetchone()["c"]
        con_tro.execute("SELECT COUNT(*) AS c FROM lop_hoc WHERE trang_thai='dang_hoc'")
        tong_lop = con_tro.fetchone()["c"]
        con_tro.execute("SELECT COALESCE(SUM(so_tien_da_dong),0) AS thu, COALESCE(SUM(so_tien_con_no),0) AS no FROM hoa_don_hoc_phi")
        tc = con_tro.fetchone()
        con_tro.execute("SELECT COALESCE(SUM(thuc_linh),0) AS luong FROM bang_luong_gia_su")
        tong_luong = float(con_tro.fetchone()["luong"] or 0)

        return {
            "tong_quan": {
                "tong_hv": int(tong_hv),
                "tong_gs": int(tong_gs),
                "tong_lop": int(tong_lop),
                "doanh_thu_da_thu": float(tc["thu"] or 0),
                "cong_no_phai_thu": float(tc["no"] or 0),
                "quy_luong_gs": tong_luong
            },
            "bieu_do_hoc_vien": _dem_nhom("SELECT ma_khoi AS nhan, COUNT(*) AS gia_tri FROM hoc_vien GROUP BY ma_khoi"),
            "bieu_do_gia_su": _dem_nhom("SELECT trinh_do AS nhan, COUNT(*) AS gia_tri FROM ho_so_gia_su GROUP BY trinh_do"),
            "bieu_do_lop_hoc": _dem_nhom("SELECT ma_mon AS nhan, COUNT(*) AS gia_tri FROM lop_hoc GROUP BY ma_mon"),
            "bieu_do_giang_day": _dem_nhom("SELECT trang_thai AS nhan, COUNT(*) AS gia_tri FROM buoi_hoc GROUP BY trang_thai"),
            "bieu_do_hoc_phi": _dem_nhom("SELECT trang_thai AS nhan, COALESCE(SUM(tong_tien_hoc_phi),0) AS gia_tri FROM hoa_don_hoc_phi GROUP BY trang_thai"),
            "bieu_do_thu_lao": _dem_nhom("SELECT trang_thai AS nhan, COALESCE(SUM(thuc_linh),0) AS gia_tri FROM bang_luong_gia_su GROUP BY trang_thai"),
            "bieu_do_hieu_suat_gs": _dem_nhom("SELECT ho_ten_gia_su AS nhan, diem_danh_gia_tb AS gia_tri FROM ho_so_gia_su ORDER BY diem_danh_gia_tb DESC LIMIT 6"),
            "bieu_do_phan_cong": _dem_nhom("SELECT trang_thai AS nhan, COUNT(*) AS gia_tri FROM phan_cong_gia_su GROUP BY trang_thai")
        }
    except Exception as loi:
        print(f"[DAO-TaiChinh] Lỗi lay_thong_ke_dieu_hanh: {loi}")
        return {}
    finally:
        if con_tro:
            con_tro.close()
        ket_noi.close()
