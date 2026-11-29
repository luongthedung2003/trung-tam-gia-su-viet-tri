# =============================================================================
# DAO: LỚP HỌC - SERVER/DAO/LOP_HOC_DAO.PY
# =============================================================================

import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from server.utils.ket_noi_csdl import lay_ket_noi
from server.models.lop_hoc import LopHoc


_DA_KT_COT_LOP = False


def _dam_bao_cot_ke_hoach_lop(con_tro):
    """Đảm bảo bảng lop_hoc có đủ cột kế hoạch buổi học, hinh_thuc_hoc và dia_diem_hoc ở CSDL cũ."""
    global _DA_KT_COT_LOP
    if _DA_KT_COT_LOP:
        return
    try:
        con_tro.execute("SHOW COLUMNS FROM lop_hoc LIKE 'tong_so_buoi_du_kien'")
        if not con_tro.fetchone():
            con_tro.execute("ALTER TABLE lop_hoc ADD COLUMN tong_so_buoi_du_kien INT DEFAULT 24 AFTER si_so_toi_da")
        con_tro.execute("SHOW COLUMNS FROM lop_hoc LIKE 'hinh_thuc_hoc'")
        if not con_tro.fetchone():
            con_tro.execute(
                "ALTER TABLE lop_hoc ADD COLUMN hinh_thuc_hoc "
                "ENUM('tai_trung_tam', 'online', '1_kem_1') DEFAULT 'tai_trung_tam' AFTER tong_so_buoi_du_kien"
            )
        else:
            con_tro.execute("UPDATE lop_hoc SET hinh_thuc_hoc='tai_trung_tam' WHERE hinh_thuc_hoc='nhom_nho'")
        con_tro.execute("SHOW COLUMNS FROM lop_hoc LIKE 'dia_diem_hoc'")
        if not con_tro.fetchone():
            con_tro.execute("ALTER TABLE lop_hoc ADD COLUMN dia_diem_hoc NVARCHAR(255) NULL AFTER hinh_thuc_hoc")
        _DA_KT_COT_LOP = True
    except Exception:
        pass


def lay_tat_ca(trang_thai: str = None) -> list[LopHoc]:
    """Lấy danh sách lớp học."""
    ket_noi = lay_ket_noi()
    if not ket_noi:
        return []
    con_tro = None
    try:
        con_tro = ket_noi.cursor(dictionary=True)
        _dam_bao_cot_ke_hoach_lop(con_tro)
        if trang_thai:
            con_tro.execute(
                "SELECT * FROM lop_hoc WHERE trang_thai = %s ORDER BY ngay_tao DESC",
                (trang_thai,)
            )
        else:
            con_tro.execute("SELECT * FROM lop_hoc ORDER BY ngay_tao DESC")
        return [LopHoc.tu_dong_du_lieu(d) for d in con_tro.fetchall()]
    except Exception as loi:
        print(f"[DAO-LopHoc] Lỗi lay_tat_ca: {loi}")
        return []
    finally:
        if con_tro:
            con_tro.close()
        ket_noi.close()


def lay_theo_ma(ma_lop: str) -> LopHoc | None:
    """Lấy 1 lớp học theo mã."""
    ket_noi = lay_ket_noi()
    if not ket_noi:
        return None
    con_tro = None
    try:
        con_tro = ket_noi.cursor(dictionary=True)
        _dam_bao_cot_ke_hoach_lop(con_tro)
        con_tro.execute("SELECT * FROM lop_hoc WHERE ma_lop = %s", (ma_lop,))
        dong = con_tro.fetchone()
        return LopHoc.tu_dong_du_lieu(dong) if dong else None
    except Exception as loi:
        print(f"[DAO-LopHoc] Lỗi lay_theo_ma: {loi}")
        return None
    finally:
        if con_tro:
            con_tro.close()
        ket_noi.close()


def them_moi(lop_hoc: LopHoc) -> bool:
    """Thêm mới 1 lớp học."""
    ket_noi = lay_ket_noi()
    if not ket_noi:
        return False
    con_tro = None
    try:
        con_tro = ket_noi.cursor()
        _dam_bao_cot_ke_hoach_lop(con_tro)
        sql = """
            INSERT INTO lop_hoc
                (ma_lop, ten_lop, ma_mon, ma_khoi, si_so_toi_da, tong_so_buoi_du_kien,
                 hinh_thuc_hoc, dia_diem_hoc, don_gia_buoi, don_gia_thu_lao_gs,
                 ngay_khai_giang, ngay_ket_thuc_du_kien, trang_thai, ma_nhan_vien_tao)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """
        gia_tri = (
            lop_hoc.ma_lop, lop_hoc.ten_lop, lop_hoc.ma_mon, lop_hoc.ma_khoi,
            lop_hoc.si_so_toi_da, int(getattr(lop_hoc, "tong_so_buoi_du_kien", 24) or 24),
            getattr(lop_hoc, "hinh_thuc_hoc", "tai_trung_tam") or "tai_trung_tam",
            getattr(lop_hoc, "dia_diem_hoc", None) or None,
            lop_hoc.don_gia_buoi, lop_hoc.don_gia_thu_lao_gs,
            lop_hoc.ngay_khai_giang, lop_hoc.ngay_ket_thuc_du_kien,
            lop_hoc.trang_thai, lop_hoc.ma_nhan_vien_tao
        )
        con_tro.execute(sql, gia_tri)
        ket_noi.commit()
        return True
    except Exception as loi:
        ket_noi.rollback()
        print(f"[DAO-LopHoc] Lỗi them_moi: {loi}")
        return False
    finally:
        if con_tro:
            con_tro.close()
        ket_noi.close()


def lay_danh_sach_hoc_vien_trong_lop(ma_lop: str) -> list[dict]:
    """Lấy danh sách học viên đang học trong 1 lớp."""
    ket_noi = lay_ket_noi()
    if not ket_noi:
        return []
    try:
        con_tro = ket_noi.cursor(dictionary=True)
        sql = """
            SELECT hv.ma_hoc_vien, hv.ho_ten_hoc_vien, hv.ngay_sinh,
                   hv.truong_hoc, hvl.ngay_tham_gia, hvl.trang_thai_hoc
            FROM hoc_vien_trong_lop hvl
            JOIN hoc_vien hv ON hvl.ma_hoc_vien = hv.ma_hoc_vien
            WHERE hvl.ma_lop = %s
            ORDER BY hv.ho_ten_hoc_vien
        """
        con_tro.execute(sql, (ma_lop,))
        ket_qua = con_tro.fetchall()
        for d in ket_qua:
            if d.get("ngay_sinh"):
                d["ngay_sinh"] = str(d["ngay_sinh"])
            if d.get("ngay_tham_gia"):
                d["ngay_tham_gia"] = str(d["ngay_tham_gia"])
        return ket_qua
    except Exception as loi:
        print(f"[DAO-LopHoc] Lỗi lay_danh_sach_hoc_vien: {loi}")
        return []
    finally:
        con_tro.close()
        ket_noi.close()


def cap_nhat_trang_thai(ma_lop: str, trang_thai_moi: str) -> tuple[bool, str]:
    """Cập nhật trạng thái lớp học (kiểm tra điều kiện mở lớp/chặn mở lại lớp kết thúc) và đồng bộ liên quan."""
    if trang_thai_moi not in ("cho_mo_lop", "dang_hoc", "tam_dung", "ket_thuc"):
        return False, f"Trạng thái lớp '{trang_thai_moi}' không hợp lệ."
    ket_noi = lay_ket_noi()
    if not ket_noi:
        return False, "Không kết nối được CSDL."
    con_tro = None
    try:
        con_tro = ket_noi.cursor(dictionary=True)
        _dam_bao_cot_ke_hoach_lop(con_tro)
        con_tro.execute(
            "SELECT ten_lop, trang_thai, ngay_khai_giang, tong_so_buoi_du_kien FROM lop_hoc WHERE ma_lop=%s",
            (ma_lop,),
        )
        lop = con_tro.fetchone()
        if not lop:
            return False, f"Không tìm thấy lớp {ma_lop}."

        trang_thai_cu = lop["trang_thai"]
        if trang_thai_cu == trang_thai_moi:
            return False, f"Lớp {ma_lop} hiện đang ở trạng thái '{trang_thai_moi}'."
        if trang_thai_cu == "ket_thuc":
            return False, f"Lớp {ma_lop} đã kết thúc, không thể chuyển sang trạng thái khác. Vui lòng tạo lớp mới."
        if trang_thai_cu == "cho_mo_lop" and trang_thai_moi == "tam_dung":
            return False, f"Lớp {ma_lop} đang chờ mở (chưa khai giảng), không thể chuyển sang Tạm dừng."

        so_buoi_hien_co = 0
        if trang_thai_moi == "dang_hoc":
            thieu = []
            con_tro.execute("SELECT COUNT(*) AS cnt FROM lich_lop_hoc WHERE ma_lop=%s", (ma_lop,))
            if int((con_tro.fetchone() or {}).get("cnt") or 0) == 0:
                thieu.append("lịch học cố định")
            con_tro.execute(
                "SELECT COUNT(*) AS cnt FROM phan_cong_gia_su WHERE ma_lop=%s AND trang_thai='dang_phu_trach'",
                (ma_lop,),
            )
            if int((con_tro.fetchone() or {}).get("cnt") or 0) == 0:
                thieu.append("gia sư đã xác nhận phụ trách")
            con_tro.execute(
                "SELECT COUNT(*) AS cnt FROM hoc_vien_trong_lop WHERE ma_lop=%s AND trang_thai_hoc='dang_hoc'",
                (ma_lop,),
            )
            if int((con_tro.fetchone() or {}).get("cnt") or 0) == 0:
                thieu.append("ít nhất 1 học viên đang theo học")
            if thieu:
                return False, f"Chưa đủ điều kiện mở lớp {ma_lop}: còn thiếu {', '.join(thieu)}."
            con_tro.execute("SELECT COUNT(*) AS cnt FROM buoi_hoc WHERE ma_lop=%s AND trang_thai <> 'da_huy'", (ma_lop,))
            so_buoi_hien_co = int((con_tro.fetchone() or {}).get("cnt") or 0)

        con_tro.execute("UPDATE lop_hoc SET trang_thai = %s WHERE ma_lop = %s", (trang_thai_moi, ma_lop))

        if trang_thai_moi == "ket_thuc":
            con_tro.execute(
                """
                UPDATE phan_cong_gia_su
                SET trang_thai='da_ket_thuc', ngay_ket_thuc=CURDATE()
                WHERE ma_lop=%s AND trang_thai IN ('dang_phu_trach', 'de_xuat_cho_xac_nhan')
                """,
                (ma_lop,)
            )
            con_tro.execute(
                """
                UPDATE buoi_hoc
                SET trang_thai='da_huy',
                    nhan_xet_chung=COALESCE(NULLIF(nhan_xet_chung, ''), 'Lớp học đã kết thúc')
                WHERE ma_lop=%s AND trang_thai IN ('sap_toi', 'da_len_lich')
                """,
                (ma_lop,)
            )

        if trang_thai_moi in ("tam_dung", "ket_thuc", "dang_hoc"):
            con_tro.execute(
                """
                SELECT gs.ma_nguoi_dung AS tk_gs
                FROM phan_cong_gia_su pc
                JOIN ho_so_gia_su gs ON pc.ma_gia_su = gs.ma_gia_su
                WHERE pc.ma_lop=%s AND pc.trang_thai='dang_phu_trach'
                """,
                (ma_lop,)
            )
            ds_tk = [r["tk_gs"] for r in con_tro.fetchall()]
            con_tro.execute(
                """
                SELECT hv.ma_tai_khoan AS tk_hv, ph.ma_nguoi_dung AS tk_ph
                FROM hoc_vien_trong_lop hvl
                JOIN hoc_vien hv ON hvl.ma_hoc_vien = hv.ma_hoc_vien
                JOIN phu_huynh ph ON hv.ma_phu_huynh = ph.ma_phu_huynh
                WHERE hvl.ma_lop=%s AND hvl.trang_thai_hoc='dang_hoc'
                """,
                (ma_lop,)
            )
            for row in con_tro.fetchall():
                ds_tk.extend([row.get("tk_hv"), row.get("tk_ph")])

            nhan_map = {
                "tam_dung": ("Tạm dừng lớp học", "đã tạm dừng giảng dạy. Các buổi học sắp tới được tạm hoãn cho đến khi mở lại."),
                "ket_thuc": ("Kết thúc lớp học", "đã kết thúc. Các buổi học chưa diễn ra đã được hủy."),
                "dang_hoc": ("Mở lại / Kích hoạt lớp học", "đang hoạt động trở lại. Vui lòng theo dõi lịch học/lịch dạy."),
            }
            td_prefix, nd_suffix = nhan_map[trang_thai_moi]
            _gui_thong_bao_nhanh(
                con_tro,
                None,
                ds_tk,
                f"{td_prefix} — {lop['ten_lop']} ({ma_lop})",
                f"Phòng Đào tạo thông báo: Lớp {lop['ten_lop']} ({ma_lop}) {nd_suffix}"
            )

        ket_noi.commit()
    except Exception as loi:
        ket_noi.rollback()
        print(f"[DAO-LopHoc] Lỗi cap_nhat_trang_thai: {loi}")
        return False, f"Lỗi cập nhật trạng thái lớp: {loi}"
    finally:
        if con_tro:
            con_tro.close()
        ket_noi.close()

    if trang_thai_moi == "dang_hoc" and so_buoi_hien_co == 0:
        from datetime import date
        tu_ngay = str(lop.get("ngay_khai_giang") or date.today().isoformat())
        so_buoi = int(lop.get("tong_so_buoi_du_kien") or 24)
        ok_sinh, tb_sinh = sinh_buoi_hoc_theo_lich(ma_lop, tu_ngay=tu_ngay, so_buoi_can_tao=so_buoi)
        if ok_sinh:
            return True, f"Đã mở lớp {ma_lop}. {tb_sinh}"
        return True, f"Đã mở lớp {ma_lop} (chưa sinh tự động buổi học: {tb_sinh})."
    return True, f"Đã cập nhật trạng thái lớp {ma_lop} thành '{trang_thai_moi}'."


def xep_hoc_vien_vao_lop(ma_lop: str, ma_dang_ky: str) -> tuple[bool, str]:
    """
    Transaction xếp học viên từ hợp đồng (cho_xep_lop) vào lớp học:
    1. Kiểm tra trạng thái, môn/khối khớp hợp đồng và sĩ số tối đa của lớp.
    2. Kiểm tra xung đột lịch học cố định của học viên.
    3. Thêm hoặc kích hoạt lại trong hoc_vien_trong_lop, cập nhật hợp đồng -> da_vao_lop và thông báo PH/HV.
    """
    from datetime import date
    ket_noi = lay_ket_noi()
    if not ket_noi:
        return False, "Không kết nối được CSDL."
    con_tro = None
    try:
        con_tro = ket_noi.cursor(dictionary=True)
        _dam_bao_cot_ke_hoach_lop(con_tro)
        con_tro.execute(
            "SELECT ten_lop, ma_mon, ma_khoi, si_so_toi_da, "
            "COALESCE(hinh_thuc_hoc, 'tai_trung_tam') AS hinh_thuc_hoc, trang_thai "
            "FROM lop_hoc WHERE ma_lop = %s",
            (ma_lop,),
        )
        lop = con_tro.fetchone()
        if not lop:
            return False, f"Không tìm thấy lớp {ma_lop}."
        if lop["trang_thai"] in ("tam_dung", "ket_thuc"):
            return False, f"Lớp {ma_lop} đang ở trạng thái '{lop['trang_thai']}', không thể xếp thêm học viên."

        con_tro.execute(
            "SELECT COUNT(*) AS si_so FROM hoc_vien_trong_lop WHERE ma_lop = %s AND trang_thai_hoc = 'dang_hoc'",
            (ma_lop,)
        )
        si_so_hien_tai = con_tro.fetchone()["si_so"]
        if si_so_hien_tai >= lop["si_so_toi_da"]:
            return False, f"Lớp {ma_lop} đã đủ sĩ số tối đa ({lop['si_so_toi_da']} học viên)."

        con_tro.execute(
            """
            SELECT dk.ma_hoc_vien, dk.ma_mon, dk.ma_khoi,
                   COALESCE(dk.hinh_thuc_hoc, 'tai_trung_tam') AS hinh_thuc_hoc,
                   dk.trang_thai_hop_dong,
                   hv.ho_ten_hoc_vien, hv.ma_tai_khoan AS tk_hv, ph.ma_nguoi_dung AS tk_ph
            FROM dang_ky_nhap_hoc dk
            JOIN hoc_vien hv ON dk.ma_hoc_vien = hv.ma_hoc_vien
            LEFT JOIN phu_huynh ph ON hv.ma_phu_huynh = ph.ma_phu_huynh
            WHERE dk.ma_dang_ky = %s
            """,
            (ma_dang_ky,)
        )
        dk = con_tro.fetchone()
        if not dk:
            return False, f"Không tìm thấy hợp đồng {ma_dang_ky}."
        if dk["trang_thai_hop_dong"] != "cho_xep_lop":
            return False, f"Hợp đồng {ma_dang_ky} không ở trạng thái chờ xếp lớp."
        if dk["ma_mon"] != lop["ma_mon"] or dk["ma_khoi"] != lop["ma_khoi"]:
            return False, (
                f"Hợp đồng {ma_dang_ky} đăng ký môn {dk['ma_mon']} ({dk['ma_khoi']}), "
                f"không khớp với lớp {ma_lop} ({lop['ma_mon']} · {lop['ma_khoi']})."
            )
        ht_dk = "tai_trung_tam" if dk["hinh_thuc_hoc"] in (None, "", "nhom_nho") else dk["hinh_thuc_hoc"]
        ht_lop = "tai_trung_tam" if lop["hinh_thuc_hoc"] in (None, "", "nhom_nho") else lop["hinh_thuc_hoc"]
        if ht_dk != ht_lop:
            return False, (
                f"Hợp đồng {ma_dang_ky} đăng ký hình thức '{LopHoc.HINH_THUC.get(ht_dk, ht_dk)}', "
                f"không khớp với lớp {ma_lop} ('{LopHoc.HINH_THUC.get(ht_lop, ht_lop)}')."
            )

        # Kiểm tra xung đột lịch học cố định với các lớp khác mà học viên đang theo học
        con_tro.execute(
            """
            SELECT l_khac.ma_lop, l_khac.ten_lop, ll_moi.thu_trong_tuan, ll_moi.ma_ca
            FROM lich_lop_hoc ll_moi
            JOIN lich_lop_hoc ll_cu ON ll_moi.thu_trong_tuan = ll_cu.thu_trong_tuan AND ll_moi.ma_ca = ll_cu.ma_ca
            JOIN hoc_vien_trong_lop hvl ON hvl.ma_lop = ll_cu.ma_lop AND hvl.trang_thai_hoc = 'dang_hoc'
            JOIN lop_hoc l_khac ON ll_cu.ma_lop = l_khac.ma_lop AND l_khac.trang_thai IN ('cho_mo_lop', 'dang_hoc')
            WHERE ll_moi.ma_lop = %s AND hvl.ma_hoc_vien = %s AND ll_cu.ma_lop <> %s
            LIMIT 1
            """,
            (ma_lop, dk["ma_hoc_vien"], ma_lop),
        )
        trung_lich = con_tro.fetchone()
        if trung_lich:
            return False, (
                f"Học viên {dk['ho_ten_hoc_vien']} đang học lớp {trung_lich['ten_lop']} ({trung_lich['ma_lop']}) "
                f"bị trùng lịch {trung_lich['thu_trong_tuan']} ({trung_lich['ma_ca']})."
            )

        con_tro.execute(
            "SELECT ma_chi_tiet, trang_thai_hoc FROM hoc_vien_trong_lop WHERE ma_lop = %s AND ma_hoc_vien = %s",
            (ma_lop, dk["ma_hoc_vien"])
        )
        da_co = con_tro.fetchone()
        if da_co:
            if da_co["trang_thai_hoc"] == "dang_hoc":
                return False, f"Học viên {dk['ma_hoc_vien']} đã đang học trong lớp {ma_lop}."
            con_tro.execute(
                """
                UPDATE hoc_vien_trong_lop
                SET ma_dang_ky = %s, ngay_tham_gia = %s, trang_thai_hoc = 'dang_hoc', ghi_chu = %s
                WHERE ma_chi_tiet = %s
                """,
                (ma_dang_ky, date.today().isoformat(), "Xếp lại vào lớp", da_co["ma_chi_tiet"])
            )
        else:
            con_tro.execute(
                """
                INSERT INTO hoc_vien_trong_lop (ma_lop, ma_hoc_vien, ma_dang_ky, ngay_tham_gia, trang_thai_hoc)
                VALUES (%s, %s, %s, %s, 'dang_hoc')
                """,
                (ma_lop, dk["ma_hoc_vien"], ma_dang_ky, date.today().isoformat())
            )
        con_tro.execute(
            "UPDATE dang_ky_nhap_hoc SET trang_thai_hop_dong = 'da_vao_lop' WHERE ma_dang_ky = %s",
            (ma_dang_ky,)
        )
        _gui_thong_bao_nhanh(
            con_tro,
            None,
            [dk.get("tk_ph"), dk.get("tk_hv")],
            f"Đã xếp lớp học — {lop['ten_lop']} ({ma_lop})",
            f"Học viên {dk['ho_ten_hoc_vien']} ({dk['ma_hoc_vien']}) đã được xếp vào lớp {lop['ten_lop']} ({ma_lop}).",
            loai="chung",
        )
        ket_noi.commit()
        return True, f"Đã xếp học viên {dk['ma_hoc_vien']} (hợp đồng {ma_dang_ky}) vào lớp {ma_lop}."
    except Exception as loi:
        ket_noi.rollback()
        print(f"[DAO-LopHoc] Lỗi xep_hoc_vien_vao_lop: {loi}")
        return False, f"Lỗi xếp lớp: {loi}"
    finally:
        if con_tro:
            con_tro.close()
        ket_noi.close()


def lay_lich_lop_hoc(ma_lop: str = None) -> list[dict]:
    """Lấy thời khóa biểu cố định của lớp (hoặc toàn bộ lớp)."""
    ket_noi = lay_ket_noi()
    if not ket_noi:
        return []
    con_tro = None
    try:
        con_tro = ket_noi.cursor(dictionary=True)
        sql = """
            SELECT ll.ma_lich_lop, ll.ma_lop, lh.ten_lop, lh.trang_thai AS trang_thai_lop,
                   ll.thu_trong_tuan, ll.ma_ca, ch.ten_ca, ll.ma_phong, ph.ten_phong
            FROM lich_lop_hoc ll
            JOIN lop_hoc lh ON ll.ma_lop = lh.ma_lop
            JOIN ca_hoc ch ON ll.ma_ca = ch.ma_ca
            JOIN phong_hoc ph ON ll.ma_phong = ph.ma_phong
        """
        gia_tri = []
        if ma_lop:
            sql += " WHERE ll.ma_lop = %s"
            gia_tri.append(ma_lop)
        sql += " ORDER BY ll.ma_lop, FIELD(ll.thu_trong_tuan,'thu_2','thu_3','thu_4','thu_5','thu_6','thu_7','chu_nhat'), ll.ma_ca"
        con_tro.execute(sql, gia_tri)
        return con_tro.fetchall()
    except Exception as loi:
        print(f"[DAO-LopHoc] Lỗi lay_lich_lop_hoc: {loi}")
        return []
    finally:
        if con_tro:
            con_tro.close()
        ket_noi.close()


def _kiem_tra_xung_dot_mot_slot(con_tro, ma_lop: str, thu_trong_tuan: str, ma_ca: str, ma_phong: str) -> str | None:
    """Kiểm tra trùng phòng, trùng ca của lớp và trùng lịch gia sư cho 1 slot cố định."""
    con_tro.execute(
        "SELECT ma_lop FROM lich_lop_hoc WHERE thu_trong_tuan=%s AND ma_ca=%s AND ma_phong=%s",
        (thu_trong_tuan, ma_ca, ma_phong)
    )
    trung_phong = con_tro.fetchone()
    if trung_phong:
        return f"Phòng {ma_phong} đã có lớp {trung_phong['ma_lop']} học vào {thu_trong_tuan} ({ma_ca})."

    con_tro.execute(
        "SELECT ma_phong FROM lich_lop_hoc WHERE ma_lop=%s AND thu_trong_tuan=%s AND ma_ca=%s",
        (ma_lop, thu_trong_tuan, ma_ca)
    )
    if con_tro.fetchone():
        return f"Lớp {ma_lop} đã có lịch vào {thu_trong_tuan} ({ma_ca})."

    con_tro.execute(
        """
        SELECT pc.ma_gia_su, lh_khac.ma_lop AS lop_trung
        FROM phan_cong_gia_su pc
        JOIN phan_cong_gia_su pc2 ON pc.ma_gia_su = pc2.ma_gia_su AND pc2.trang_thai = 'dang_phu_trach' AND pc2.ma_lop <> %s
        JOIN lop_hoc lh_khac ON pc2.ma_lop = lh_khac.ma_lop AND lh_khac.trang_thai IN ('cho_mo_lop', 'dang_hoc')
        JOIN lich_lop_hoc ll_khac ON lh_khac.ma_lop = ll_khac.ma_lop
        WHERE pc.ma_lop = %s AND pc.trang_thai = 'dang_phu_trach'
          AND ll_khac.thu_trong_tuan = %s AND ll_khac.ma_ca = %s
        LIMIT 1
        """,
        (ma_lop, ma_lop, thu_trong_tuan, ma_ca),
    )
    trung_gs = con_tro.fetchone()
    if trung_gs:
        return (
            f"Xung đột gia sư: Gia sư {trung_gs['ma_gia_su']} đang dạy lớp {trung_gs['lop_trung']} "
            f"vào {thu_trong_tuan} ({ma_ca})."
        )
    return None


def xep_nhieu_lich_lop(ma_lop: str, ds_thu: list[str], ma_ca: str, ma_phong: str, ma_nv: str = None) -> tuple[bool, str]:
    """Xếp nhiều buổi cố định trong tuần cùng lúc cho 1 lớp (kiểm tra xung đột toàn bộ trước khi lưu)."""
    ds_sach = []
    for t in (ds_thu or []):
        t_s = str(t).strip()
        if t_s and t_s not in ds_sach:
            ds_sach.append(t_s)
    if not ds_sach:
        return False, "Vui lòng chọn ít nhất 1 thứ trong tuần."

    ket_noi = lay_ket_noi()
    if not ket_noi:
        return False, "Không kết nối được CSDL."
    con_tro = None
    try:
        con_tro = ket_noi.cursor(dictionary=True)
        con_tro.execute("SELECT trang_thai FROM lop_hoc WHERE ma_lop=%s", (ma_lop,))
        lop = con_tro.fetchone()
        if not lop:
            return False, f"Không tìm thấy lớp {ma_lop}."
        if lop["trang_thai"] == "ket_thuc":
            return False, f"Lớp {ma_lop} đã kết thúc, không thể xếp thêm lịch."

        loi_xung_dot = []
        for thu in ds_sach:
            tb_loi = _kiem_tra_xung_dot_mot_slot(con_tro, ma_lop, thu, ma_ca, ma_phong)
            if tb_loi:
                loi_xung_dot.append(tb_loi)
        if loi_xung_dot:
            return False, "\n".join(loi_xung_dot)

        for thu in ds_sach:
            con_tro.execute(
                """
                INSERT INTO lich_lop_hoc (ma_lop, thu_trong_tuan, ma_ca, ma_phong, ma_nhan_vien_xep_lich)
                VALUES (%s, %s, %s, %s, %s)
                """,
                (ma_lop, thu, ma_ca, ma_phong, ma_nv)
            )
        ket_noi.commit()
        return True, f"Đã xếp {len(ds_sach)} lịch cố định ({', '.join(ds_sach)} · {ma_ca} · Phòng {ma_phong}) cho lớp {ma_lop}."
    except Exception as loi:
        ket_noi.rollback()
        print(f"[DAO-LopHoc] Lỗi xep_nhieu_lich_lop: {loi}")
        return False, f"Lỗi xếp lịch: {loi}"
    finally:
        if con_tro:
            con_tro.close()
        ket_noi.close()


def xep_lich_lop(ma_lop: str, thu_trong_tuan: str, ma_ca: str, ma_phong: str, ma_nv: str = None) -> tuple[bool, str]:
    """Xếp 1 buổi cố định trong tuần cho lớp, kiểm tra trạng thái lớp, trùng phòng và trùng lịch gia sư."""
    return xep_nhieu_lich_lop(ma_lop, [thu_trong_tuan], ma_ca, ma_phong, ma_nv)


def xoa_lich_lop(ma_lich_lop: int) -> bool:
    """Xóa 1 lịch cố định trong tuần."""
    ket_noi = lay_ket_noi()
    if not ket_noi:
        return False
    con_tro = None
    try:
        con_tro = ket_noi.cursor()
        con_tro.execute("DELETE FROM lich_lop_hoc WHERE ma_lich_lop = %s", (ma_lich_lop,))
        ket_noi.commit()
        return con_tro.rowcount > 0
    except Exception as loi:
        ket_noi.rollback()
        print(f"[DAO-LopHoc] Lỗi xoa_lich_lop: {loi}")
        return False
    finally:
        if con_tro:
            con_tro.close()
        ket_noi.close()


def lay_danh_sach_phan_cong(ma_lop: str = None) -> list[dict]:
    """Lấy danh sách phân công gia sư kèm tên lớp và tên gia sư."""
    ket_noi = lay_ket_noi()
    if not ket_noi:
        return []
    con_tro = None
    try:
        con_tro = ket_noi.cursor(dictionary=True)
        sql = """
            SELECT pc.ma_phan_cong, pc.ma_lop, lh.ten_lop, pc.ma_gia_su,
                   gs.ho_ten_gia_su, pc.muc_thu_lao_thoa_thuan,
                   pc.ngay_de_xuat, pc.ngay_phan_cong_chinh_thuc, pc.trang_thai
            FROM phan_cong_gia_su pc
            JOIN lop_hoc lh ON pc.ma_lop = lh.ma_lop
            JOIN ho_so_gia_su gs ON pc.ma_gia_su = gs.ma_gia_su
        """
        gia_tri = []
        if ma_lop:
            sql += " WHERE pc.ma_lop = %s"
            gia_tri.append(ma_lop)
        sql += " ORDER BY pc.ngay_de_xuat DESC"
        con_tro.execute(sql, gia_tri)
        ket_qua = con_tro.fetchall()
        for d in ket_qua:
            d["muc_thu_lao_thoa_thuan"] = float(d["muc_thu_lao_thoa_thuan"] or 0)
            if d.get("ngay_de_xuat"):
                d["ngay_de_xuat"] = str(d["ngay_de_xuat"])
            if d.get("ngay_phan_cong_chinh_thuc"):
                d["ngay_phan_cong_chinh_thuc"] = str(d["ngay_phan_cong_chinh_thuc"])
        return ket_qua
    except Exception as loi:
        print(f"[DAO-LopHoc] Lỗi lay_danh_sach_phan_cong: {loi}")
        return []
    finally:
        if con_tro:
            con_tro.close()
        ket_noi.close()


def tao_phan_cong_gia_su(ma_lop: str, ma_gia_su: str, ma_nv: str, muc_thu_lao: float, trang_thai: str = "de_xuat_cho_xac_nhan") -> tuple[bool, str]:
    """Đề xuất (hoặc phân công) gia sư phụ trách lớp — kiểm tra chuyên môn đã xác minh, trần số lớp và trùng lịch."""
    from datetime import date
    if trang_thai not in ("de_xuat_cho_xac_nhan", "dang_phu_trach"):
        return False, "Trạng thái phân công không hợp lệ."
    if muc_thu_lao is None or float(muc_thu_lao) <= 0:
        return False, "Mức thù lao thỏa thuận phải lớn hơn 0."
    ket_noi = lay_ket_noi()
    if not ket_noi:
        return False, "Không kết nối được CSDL."
    con_tro = None
    try:
        con_tro = ket_noi.cursor(dictionary=True)
        con_tro.execute("SELECT ten_lop, ma_mon, ma_khoi, trang_thai FROM lop_hoc WHERE ma_lop=%s", (ma_lop,))
        lop = con_tro.fetchone()
        if not lop:
            return False, f"Không tìm thấy lớp {ma_lop}."
        if lop["trang_thai"] in ("tam_dung", "ket_thuc"):
            return False, f"Lớp {ma_lop} đang ở trạng thái '{lop['trang_thai']}', không thể phân công mới."

        con_tro.execute(
            """
            SELECT ma_phan_cong, ma_gia_su FROM phan_cong_gia_su
            WHERE ma_lop=%s AND trang_thai='dang_phu_trach'
            LIMIT 1
            """,
            (ma_lop,)
        )
        lop_da_co_gs = con_tro.fetchone()
        if lop_da_co_gs:
            return False, f"Lớp {ma_lop} đã có gia sư {lop_da_co_gs['ma_gia_su']} đang phụ trách (PC#{lop_da_co_gs['ma_phan_cong']}). Hãy kết thúc phân công cũ trước nếu muốn đổi gia sư."

        con_tro.execute(
            "SELECT ho_ten_gia_su, ma_nguoi_dung, trang_thai FROM ho_so_gia_su WHERE ma_gia_su=%s",
            (ma_gia_su,)
        )
        gs = con_tro.fetchone()
        if not gs:
            return False, f"Không tìm thấy gia sư {ma_gia_su}."
        if gs["trang_thai"] != "chinh_thuc":
            return False, f"Gia sư {ma_gia_su} chưa ở trạng thái chính thức."

        con_tro.execute(
            """
            SELECT 1 FROM gia_su_mon_hoc
            WHERE ma_gia_su=%s AND ma_mon=%s AND ma_khoi=%s AND trang_thai_xac_minh='da_xac_minh'
            LIMIT 1
            """,
            (ma_gia_su, lop["ma_mon"], lop["ma_khoi"]),
        )
        if not con_tro.fetchone():
            return False, (
                f"Gia sư {gs['ho_ten_gia_su']} ({ma_gia_su}) chưa có chuyên môn "
                f"{lop['ma_mon']} · {lop['ma_khoi']} ở trạng thái Đã xác minh."
            )

        # Kiểm tra giới hạn số lớp tối đa & xung đột lịch cố định của gia sư
        from server.dao.admin_dao import lay_cau_hinh_he_thong
        toi_da_lop = int((lay_cau_hinh_he_thong() or {}).get("so_lop_toi_da_moi_gia_su") or 5)
        con_tro.execute(
            """
            SELECT COUNT(*) AS cnt
            FROM phan_cong_gia_su pc
            JOIN lop_hoc lh ON pc.ma_lop = lh.ma_lop
            WHERE pc.ma_gia_su=%s AND pc.trang_thai='dang_phu_trach'
              AND lh.trang_thai IN ('cho_mo_lop', 'dang_hoc')
            """,
            (ma_gia_su,),
        )
        so_lop_ht = int((con_tro.fetchone() or {}).get("cnt") or 0)
        if so_lop_ht >= toi_da_lop:
            return False, f"Gia sư {ma_gia_su} đã đạt trần {so_lop_ht}/{toi_da_lop} lớp đang phụ trách."

        con_tro.execute(
            """
            SELECT lh_cu.ma_lop, ll_moi.thu_trong_tuan, ll_moi.ma_ca
            FROM lich_lop_hoc ll_moi
            JOIN lich_lop_hoc ll_cu ON ll_moi.thu_trong_tuan = ll_cu.thu_trong_tuan AND ll_moi.ma_ca = ll_cu.ma_ca
            JOIN phan_cong_gia_su pc_cu ON pc_cu.ma_lop = ll_cu.ma_lop AND pc_cu.trang_thai = 'dang_phu_trach'
            JOIN lop_hoc lh_cu ON pc_cu.ma_lop = lh_cu.ma_lop AND lh_cu.trang_thai IN ('cho_mo_lop', 'dang_hoc')
            WHERE ll_moi.ma_lop = %s AND pc_cu.ma_gia_su = %s AND ll_cu.ma_lop <> %s
            LIMIT 1
            """,
            (ma_lop, ma_gia_su, ma_lop),
        )
        trung_lich_gs = con_tro.fetchone()
        if trung_lich_gs:
            return False, (
                f"Xung đột lịch: Gia sư {ma_gia_su} đang dạy lớp {trung_lich_gs['ma_lop']} "
                f"vào {trung_lich_gs['thu_trong_tuan']} ({trung_lich_gs['ma_ca']})."
            )

        con_tro.execute(
            """
            SELECT ma_phan_cong, trang_thai FROM phan_cong_gia_su
            WHERE ma_lop=%s AND ma_gia_su=%s AND trang_thai IN ('de_xuat_cho_xac_nhan', 'dang_phu_trach')
            LIMIT 1
            """,
            (ma_lop, ma_gia_su)
        )
        da_co = con_tro.fetchone()
        if da_co:
            return False, f"Gia sư {ma_gia_su} đã có phân công #{da_co['ma_phan_cong']} ({da_co['trang_thai']}) cho lớp {ma_lop}."

        nv_phan_cong = ma_nv
        if not nv_phan_cong:
            con_tro.execute("SELECT ma_nhan_vien FROM nhan_vien LIMIT 1")
            r_nv = con_tro.fetchone()
            nv_phan_cong = r_nv["ma_nhan_vien"] if r_nv else None

        ngay_chinh_thuc = date.today().isoformat() if trang_thai == "dang_phu_trach" else None
        con_tro.execute(
            """
            INSERT INTO phan_cong_gia_su
                (ma_lop, ma_gia_su, ma_nhan_vien_phan_cong, muc_thu_lao_thoa_thuan, ngay_phan_cong_chinh_thuc, trang_thai)
            VALUES (%s, %s, %s, %s, %s, %s)
            """,
            (ma_lop, ma_gia_su, nv_phan_cong, muc_thu_lao, ngay_chinh_thuc, trang_thai)
        )
        if trang_thai == "de_xuat_cho_xac_nhan":
            tieu_de = f"Đề xuất nhận lớp mới — {lop['ten_lop']} ({ma_lop})"
            noi_dung = f"Phòng Đào tạo gửi đề xuất mời bạn phụ trách lớp {lop['ten_lop']} ({ma_lop}), thù lao {muc_thu_lao:,.0f} đ/ca. Vui lòng phản hồi trong mục Đề xuất nhận lớp."
            tb = f"Đã gửi đề xuất nhận lớp {ma_lop} tới gia sư {gs['ho_ten_gia_su']}."
        else:
            tieu_de = f"Phân công giảng dạy — {lop['ten_lop']} ({ma_lop})"
            noi_dung = f"Bạn đã được phân công chính thức phụ trách lớp {lop['ten_lop']} ({ma_lop}), thù lao {muc_thu_lao:,.0f} đ/ca."
            tb = f"Đã phân công gia sư {gs['ho_ten_gia_su']} ({ma_gia_su}) phụ trách lớp {ma_lop}."

        _gui_thong_bao_nhanh(con_tro, None, [gs.get("ma_nguoi_dung")], tieu_de, noi_dung)
        ket_noi.commit()
        return True, tb
    except Exception as loi:
        ket_noi.rollback()
        print(f"[DAO-LopHoc] Lỗi tao_phan_cong_gia_su: {loi}")
        return False, f"Lỗi phân công: {loi}"
    finally:
        if con_tro:
            con_tro.close()
        ket_noi.close()


def _dam_bao_bang_de_xuat_nghi_bu(con_tro):
    """Đảm bảo bảng de_xuat_nghi_day_bu đã tồn tại trong CSDL."""
    con_tro.execute(
        """
        CREATE TABLE IF NOT EXISTS `de_xuat_nghi_day_bu` (
            `ma_de_xuat` INT AUTO_INCREMENT PRIMARY KEY,
            `ma_buoi_goc` VARCHAR(25) NOT NULL,
            `ma_lop` VARCHAR(20) NOT NULL,
            `ma_gia_su` VARCHAR(20) NOT NULL,
            `ly_do_nghi` NVARCHAR(255) NOT NULL,
            `ngay_bu_de_xuat` DATE NOT NULL,
            `ma_ca_de_xuat` VARCHAR(10) NOT NULL,
            `ma_phong_de_xuat` VARCHAR(20),
            `trang_thai_duyet` ENUM('cho_duyet', 'da_duyet', 'tu_choi', 'da_huy') DEFAULT 'cho_duyet',
            `ma_buoi_bu_tao` VARCHAR(25),
            `ghi_chu_dao_tao` NVARCHAR(255),
            `nguoi_duyet` VARCHAR(20),
            `ngay_gui` DATETIME DEFAULT CURRENT_TIMESTAMP,
            `ngay_duyet` DATETIME,
            FOREIGN KEY (`ma_buoi_goc`) REFERENCES `buoi_hoc`(`ma_buoi_hoc`) ON DELETE CASCADE,
            FOREIGN KEY (`ma_lop`) REFERENCES `lop_hoc`(`ma_lop`) ON DELETE CASCADE,
            FOREIGN KEY (`ma_gia_su`) REFERENCES `ho_so_gia_su`(`ma_gia_su`) ON DELETE CASCADE
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
        """
    )


def _kiem_tra_xung_dot_buoi_bu(con_tro, ma_lop: str, ma_gia_su: str, ngay_bu: str, ma_ca: str, ma_phong: str | None) -> str | None:
    """Kiểm tra xung đột lịch dạy bù đối với gia sư, lớp học và phòng học."""
    con_tro.execute(
        """
        SELECT ma_buoi_hoc, ma_lop FROM buoi_hoc
        WHERE ma_gia_su_giang_day=%s AND ngay_hoc=%s AND ma_ca=%s
          AND trang_thai NOT IN ('nghi_co_phep', 'nghi_khong_phep', 'da_huy')
        LIMIT 1
        """,
        (ma_gia_su, ngay_bu, ma_ca)
    )
    trung_gs = con_tro.fetchone()
    if trung_gs:
        return f"Xung đột gia sư: Gia sư đang có buổi {trung_gs['ma_buoi_hoc']} (lớp {trung_gs['ma_lop']}) vào ngày {ngay_bu} ({ma_ca})."

    con_tro.execute(
        """
        SELECT ma_buoi_hoc FROM buoi_hoc
        WHERE ma_lop=%s AND ngay_hoc=%s AND ma_ca=%s
          AND trang_thai NOT IN ('nghi_co_phep', 'nghi_khong_phep', 'da_huy')
        LIMIT 1
        """,
        (ma_lop, ngay_bu, ma_ca)
    )
    trung_lop = con_tro.fetchone()
    if trung_lop:
        return f"Xung đột lớp học: Lớp {ma_lop} đã có buổi {trung_lop['ma_buoi_hoc']} vào ngày {ngay_bu} ({ma_ca})."

    if ma_phong:
        con_tro.execute(
            """
            SELECT ma_buoi_hoc, ma_lop FROM buoi_hoc
            WHERE ma_phong=%s AND ngay_hoc=%s AND ma_ca=%s
              AND trang_thai NOT IN ('nghi_co_phep', 'nghi_khong_phep', 'da_huy')
            LIMIT 1
            """,
            (ma_phong, ngay_bu, ma_ca)
        )
        trung_ph = con_tro.fetchone()
        if trung_ph:
            return f"Xung đột phòng học: Phòng {ma_phong} đã có lớp {trung_ph['ma_lop']} học ngày {ngay_bu} ({ma_ca})."
    return None


def _gui_thong_bao_nhanh(con_tro, ma_nguoi_gui: str | None, ds_nguoi_nhan: list[str], tieu_de: str, noi_dung: str, loai: str = "lich_hoc"):
    """Chèn thông báo cho danh sách tài khoản trong cùng transaction."""
    con_tro.execute(
        "SELECT COALESCE(MAX(CAST(SUBSTRING(ma_thong_bao, 3) AS UNSIGNED)), 0) AS max_so "
        "FROM thong_bao WHERE ma_thong_bao REGEXP '^TB[0-9]{1,5}$'"
    )
    row = con_tro.fetchone()
    so_tiep = int((row["max_so"] if isinstance(row, dict) else row[0]) or 0)

    seen = set()
    for tk_nhan in ds_nguoi_nhan:
        if not tk_nhan or tk_nhan in seen:
            continue
        seen.add(tk_nhan)
        so_tiep += 1
        ma_tb = f"TB{so_tiep:03d}"
        while True:
            con_tro.execute("SELECT 1 FROM thong_bao WHERE ma_thong_bao=%s", (ma_tb,))
            if not con_tro.fetchone():
                break
            so_tiep += 1
            ma_tb = f"TB{so_tiep:03d}"
        con_tro.execute(
            """
            INSERT INTO thong_bao (ma_thong_bao, ma_tai_khoan_nhan, ma_nguoi_gui, tieu_de, noi_dung, loai_thong_bao)
            VALUES (%s, %s, %s, %s, %s, %s)
            """,
            (ma_tb, tk_nhan, ma_nguoi_gui, tieu_de, noi_dung, loai or "lich_hoc")
        )


def lay_buoi_hoc(ma_lop: str = None) -> list[dict]:
    """Lấy danh sách buổi học (Sổ đầu bài) kèm liên kết nghỉ/dạy bù."""
    ket_noi = lay_ket_noi()
    if not ket_noi:
        return []
    con_tro = None
    try:
        con_tro = ket_noi.cursor(dictionary=True)
        _dam_bao_bang_de_xuat_nghi_bu(con_tro)
        sql = """
            SELECT bh.ma_buoi_hoc, bh.ma_lop, lh.ten_lop, lh.trang_thai AS trang_thai_lop,
                   bh.ma_gia_su_giang_day,
                   gs.ho_ten_gia_su, bh.ma_phong, bh.ma_ca, ch.ten_ca,
                   ch.gio_bat_dau, ch.gio_ket_thuc,
                   bh.ngay_hoc, bh.so_thu_tu_buoi, bh.noi_dung_bai_day,
                   bh.bai_tap_ve_nha, bh.nhan_xet_chung,
                   bh.la_buoi_day_bu, bh.ma_buoi_goc_can_bu, bh.trang_thai,
                   bg.ngay_hoc AS ngay_buoi_goc, bg.ma_ca AS ca_buoi_goc,
                   bu.ma_buoi_hoc AS ma_buoi_bu, bu.ngay_hoc AS ngay_buoi_bu,
                   bu.ma_ca AS ca_buoi_bu, bu.ma_phong AS phong_buoi_bu,
                   dx.ma_de_xuat AS ma_de_xuat_cho, dx.ly_do_nghi AS ly_do_cho
            FROM buoi_hoc bh
            JOIN lop_hoc lh ON bh.ma_lop = lh.ma_lop
            JOIN ho_so_gia_su gs ON bh.ma_gia_su_giang_day = gs.ma_gia_su
            LEFT JOIN ca_hoc ch ON bh.ma_ca = ch.ma_ca
            LEFT JOIN buoi_hoc bg ON bh.ma_buoi_goc_can_bu = bg.ma_buoi_hoc
            LEFT JOIN buoi_hoc bu ON bu.ma_buoi_goc_can_bu = bh.ma_buoi_hoc AND bu.trang_thai <> 'da_huy'
            LEFT JOIN de_xuat_nghi_day_bu dx ON dx.ma_buoi_goc = bh.ma_buoi_hoc AND dx.trang_thai_duyet = 'cho_duyet'
        """
        gia_tri = []
        if ma_lop:
            sql += " WHERE bh.ma_lop = %s"
            gia_tri.append(ma_lop)
        sql += " ORDER BY bh.ngay_hoc DESC, bh.so_thu_tu_buoi DESC"
        con_tro.execute(sql, gia_tri)
        ket_qua = con_tro.fetchall()
        for d in ket_qua:
            for k in ("ngay_hoc", "ngay_buoi_goc", "ngay_buoi_bu", "gio_bat_dau", "gio_ket_thuc"):
                if d.get(k) is not None:
                    d[k] = str(d[k])
        return ket_qua
    except Exception as loi:
        print(f"[DAO-LopHoc] Lỗi lay_buoi_hoc: {loi}")
        return []
    finally:
        if con_tro:
            con_tro.close()
        ket_noi.close()


def tao_buoi_hoc(du_lieu: dict) -> tuple[bool, str]:
    """Tạo mới 1 buổi học cho lớp (kiểm tra trạng thái lớp, gia sư chính thức & xung đột lịch)."""
    from server.dao.danh_muc_dao import sinh_ma_tu_dong
    ma_buoi = du_lieu.get("ma_buoi_hoc") or sinh_ma_tu_dong("buoi_hoc", "ma_buoi_hoc", "BH", 3)
    ket_noi = lay_ket_noi()
    if not ket_noi:
        return False, "Không kết nối được CSDL."
    con_tro = None
    try:
        con_tro = ket_noi.cursor(dictionary=True)
        con_tro.execute("SELECT trang_thai FROM lop_hoc WHERE ma_lop=%s", (du_lieu["ma_lop"],))
        lop = con_tro.fetchone()
        if not lop:
            return False, f"Không tìm thấy lớp {du_lieu['ma_lop']}."
        if lop["trang_thai"] in ("tam_dung", "ket_thuc"):
            return False, f"Lớp {du_lieu['ma_lop']} đang ở trạng thái '{lop['trang_thai']}', không thể tạo buổi học mới."

        con_tro.execute("SELECT trang_thai FROM ho_so_gia_su WHERE ma_gia_su=%s", (du_lieu["ma_gia_su_giang_day"],))
        gs = con_tro.fetchone()
        if not gs or gs["trang_thai"] != "chinh_thuc":
            return False, f"Gia sư {du_lieu['ma_gia_su_giang_day']} chưa ở trạng thái chính thức."

        loi_xung_dot = _kiem_tra_xung_dot_buoi_bu(
            con_tro,
            du_lieu["ma_lop"],
            du_lieu["ma_gia_su_giang_day"],
            du_lieu["ngay_hoc"],
            du_lieu["ma_ca"],
            du_lieu.get("ma_phong") or None,
        )
        if loi_xung_dot:
            return False, loi_xung_dot

        so_tt = du_lieu.get("so_thu_tu_buoi")
        if not so_tt:
            con_tro.execute("SELECT COALESCE(MAX(so_thu_tu_buoi), 0) + 1 AS tt FROM buoi_hoc WHERE ma_lop=%s", (du_lieu["ma_lop"],))
            so_tt = int(con_tro.fetchone()["tt"] or 1)

        con_tro.execute(
            """
            INSERT INTO buoi_hoc
                (ma_buoi_hoc, ma_lop, ma_gia_su_giang_day, ma_phong, ma_ca,
                 ngay_hoc, so_thu_tu_buoi, noi_dung_bai_day, trang_thai)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
            """,
            (
                ma_buoi,
                du_lieu["ma_lop"],
                du_lieu["ma_gia_su_giang_day"],
                du_lieu.get("ma_phong") or None,
                du_lieu["ma_ca"],
                du_lieu["ngay_hoc"],
                int(so_tt),
                du_lieu.get("noi_dung_bai_day") or "",
                du_lieu.get("trang_thai") or "sap_toi"
            )
        )
        ket_noi.commit()
        return True, f"Tạo buổi học {ma_buoi} (Buổi thứ {so_tt}) thành công."
    except Exception as loi:
        ket_noi.rollback()
        print(f"[DAO-LopHoc] Lỗi tao_buoi_hoc: {loi}")
        return False, f"Lỗi tạo buổi học: {loi}"
    finally:
        if con_tro:
            con_tro.close()
        ket_noi.close()


def sinh_buoi_hoc_theo_lich(
    ma_lop: str,
    tu_ngay: str | None = None,
    den_ngay: str | None = None,
    so_buoi_can_tao: int | None = None,
) -> tuple[bool, str]:
    """
    Sinh hàng loạt buổi học từ lịch cố định (lich_lop_hoc):
    - Nếu truyền `so_buoi_can_tao`: tự rải lịch kể từ `tu_ngay` (hoặc ngày khai giảng) cho tới khi đủ số buổi (tối đa 365 ngày) và tự cập nhật ngày kết thúc dự kiến cho lớp.
    - Nếu không truyền `so_buoi_can_tao`: sinh toàn bộ buổi trong khoảng `[tu_ngay, den_ngay]` (tối đa 365 ngày).
    """
    from datetime import date, timedelta
    MAP_WEEKDAY = {
        0: "thu_2", 1: "thu_3", 2: "thu_4", 3: "thu_5",
        4: "thu_6", 5: "thu_7", 6: "chu_nhat",
    }
    if so_buoi_can_tao is not None:
        try:
            so_buoi_can_tao = int(so_buoi_can_tao)
        except (TypeError, ValueError):
            return False, "Số buổi cần sinh phải là số nguyên."
        if so_buoi_can_tao <= 0 or so_buoi_can_tao > 300:
            return False, "Số buổi mỗi lần sinh phải từ 1 đến 300 buổi."

    ket_noi = lay_ket_noi()
    if not ket_noi:
        return False, "Không kết nối được CSDL."
    con_tro = None
    try:
        con_tro = ket_noi.cursor(dictionary=True)
        _dam_bao_cot_ke_hoach_lop(con_tro)
        con_tro.execute(
            "SELECT ten_lop, trang_thai, ngay_khai_giang, ngay_ket_thuc_du_kien, tong_so_buoi_du_kien "
            "FROM lop_hoc WHERE ma_lop=%s",
            (ma_lop,),
        )
        lop = con_tro.fetchone()
        if not lop:
            return False, f"Không tìm thấy lớp {ma_lop}."
        if lop["trang_thai"] in ("tam_dung", "ket_thuc"):
            return False, f"Lớp {ma_lop} đang ở trạng thái '{lop['trang_thai']}', không thể sinh lịch buổi học."

        tu_ngay_s = (tu_ngay or "").strip() or (str(lop.get("ngay_khai_giang") or "") or date.today().isoformat())
        try:
            d_tu = date.fromisoformat(tu_ngay_s)
        except ValueError:
            return False, "Định dạng ngày bắt đầu phải là YYYY-MM-DD."

        if so_buoi_can_tao is not None:
            d_den = d_tu + timedelta(days=365)
        else:
            den_ngay_s = (den_ngay or "").strip() or str(lop.get("ngay_ket_thuc_du_kien") or "")
            if not den_ngay_s:
                return False, "Vui lòng nhập Ngày kết thúc (YYYY-MM-DD) hoặc chọn chế độ sinh theo Tổng số buổi."
            try:
                d_den = date.fromisoformat(den_ngay_s)
            except ValueError:
                return False, "Định dạng ngày kết thúc phải là YYYY-MM-DD."
            if d_den < d_tu:
                return False, "Ngày kết thúc phải lớn hơn hoặc bằng ngày bắt đầu."
            if (d_den - d_tu).days > 365:
                return False, "Chỉ hỗ trợ sinh tối đa 365 ngày mỗi lần."

        con_tro.execute(
            "SELECT ma_gia_su FROM phan_cong_gia_su WHERE ma_lop=%s AND trang_thai='dang_phu_trach' LIMIT 1",
            (ma_lop,),
        )
        pc = con_tro.fetchone()
        if not pc:
            return False, f"Lớp {ma_lop} chưa có gia sư chính thức phụ trách."
        ma_gs = pc["ma_gia_su"]

        con_tro.execute("SELECT thu_trong_tuan, ma_ca, ma_phong FROM lich_lop_hoc WHERE ma_lop=%s", (ma_lop,))
        ds_lich = con_tro.fetchall()
        if not ds_lich:
            return False, f"Lớp {ma_lop} chưa có lịch học cố định nào."

        lich_theo_thu = {}
        for item in ds_lich:
            lich_theo_thu.setdefault(item["thu_trong_tuan"], []).append(item)

        con_tro.execute("SELECT COALESCE(MAX(so_thu_tu_buoi), 0) AS tt FROM buoi_hoc WHERE ma_lop=%s", (ma_lop,))
        so_tt = int((con_tro.fetchone() or {}).get("tt") or 0)
        con_tro.execute("SELECT COALESCE(MAX(CAST(SUBSTRING(ma_buoi_hoc, 3) AS UNSIGNED)), 0) AS max_so FROM buoi_hoc WHERE ma_buoi_hoc REGEXP '^BH[0-9]{1,5}$'")
        max_bh = int((con_tro.fetchone() or {}).get("max_so") or 0)

        da_tao = 0
        bo_qua = 0
        ngay_cuoi_tao = None
        cur = d_tu
        while cur <= d_den:
            if so_buoi_can_tao is not None and da_tao >= so_buoi_can_tao:
                break
            thu = MAP_WEEKDAY[cur.weekday()]
            for slot in lich_theo_thu.get(thu, []):
                if so_buoi_can_tao is not None and da_tao >= so_buoi_can_tao:
                    break
                ngay_s = cur.isoformat()
                if _kiem_tra_xung_dot_buoi_bu(con_tro, ma_lop, ma_gs, ngay_s, slot["ma_ca"], slot.get("ma_phong")):
                    bo_qua += 1
                    continue
                max_bh += 1
                so_tt += 1
                ma_bh = f"BH{max_bh:03d}"
                while True:
                    con_tro.execute("SELECT 1 FROM buoi_hoc WHERE ma_buoi_hoc=%s", (ma_bh,))
                    if not con_tro.fetchone():
                        break
                    max_bh += 1
                    ma_bh = f"BH{max_bh:03d}"
                con_tro.execute(
                    """
                    INSERT INTO buoi_hoc
                        (ma_buoi_hoc, ma_lop, ma_gia_su_giang_day, ma_phong, ma_ca,
                         ngay_hoc, so_thu_tu_buoi, trang_thai)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, 'sap_toi')
                    """,
                    (ma_bh, ma_lop, ma_gs, slot.get("ma_phong"), slot["ma_ca"], ngay_s, so_tt),
                )
                ngay_cuoi_tao = cur
                da_tao += 1
            cur += timedelta(days=1)

        if da_tao > 0 and ngay_cuoi_tao is not None:
            ngay_kt_cu = lop.get("ngay_ket_thuc_du_kien")
            if not ngay_kt_cu or so_buoi_can_tao is not None or ngay_cuoi_tao > ngay_kt_cu:
                con_tro.execute(
                    "UPDATE lop_hoc SET ngay_ket_thuc_du_kien=%s WHERE ma_lop=%s",
                    (ngay_cuoi_tao.isoformat(), ma_lop),
                )

        ket_noi.commit()
        if da_tao == 0:
            return False, f"Không sinh thêm được buổi mới (đã bỏ qua {bo_qua} ca trùng hoặc đã có lịch)."
        moc_den = ngay_cuoi_tao.isoformat() if ngay_cuoi_tao else d_den.isoformat()
        tb_bo_qua = f" (bỏ qua {bo_qua} ca trùng)" if bo_qua else ""
        if so_buoi_can_tao is not None:
            return True, f"Đã sinh {da_tao}/{so_buoi_can_tao} buổi học cho lớp {ma_lop} từ {d_tu.isoformat()} đến {moc_den}{tb_bo_qua}."
        return True, f"Đã sinh {da_tao} buổi học cho lớp {ma_lop} từ {d_tu.isoformat()} đến {d_den.isoformat()}{tb_bo_qua}."
    except Exception as loi:
        ket_noi.rollback()
        return False, f"Lỗi sinh buổi học tự động: {loi}"
    finally:
        if con_tro:
            con_tro.close()
        ket_noi.close()


def cap_nhat_thong_tin_lop(ma_lop: str, du_lieu: dict) -> tuple[bool, str]:
    """Cập nhật thông tin lớp học (tên lớp, sĩ số, tổng số buổi, học phí, thù lao, khai giảng, kết thúc dự kiến)."""
    from datetime import date
    ten_lop = (du_lieu.get("ten_lop") or "").strip()
    if not ten_lop:
        return False, "Tên lớp học không được để trống."
    try:
        si_so = int(du_lieu.get("si_so_toi_da") if du_lieu.get("si_so_toi_da") is not None else 10)
        tong_buoi = int(du_lieu.get("tong_so_buoi_du_kien") if du_lieu.get("tong_so_buoi_du_kien") is not None else 24)
        hoc_phi = float(du_lieu.get("don_gia_buoi") if du_lieu.get("don_gia_buoi") is not None else 160000)
        thu_lao = float(du_lieu.get("don_gia_thu_lao_gs") if du_lieu.get("don_gia_thu_lao_gs") is not None else 200000)
    except (TypeError, ValueError):
        return False, "Sĩ số, tổng số buổi, học phí và thù lao phải là số hợp lệ."
    if si_so <= 0 or tong_buoi <= 0 or hoc_phi <= 0 or thu_lao <= 0:
        return False, "Sĩ số, tổng số buổi, học phí/buổi và thù lao gia sư phải lớn hơn 0."
    ngay_kg = (du_lieu.get("ngay_khai_giang") or "").strip()
    ngay_kt = (du_lieu.get("ngay_ket_thuc_du_kien") or "").strip()
    d_kg = None
    d_kt = None
    if ngay_kg:
        try:
            d_kg = date.fromisoformat(ngay_kg)
        except ValueError:
            return False, "Ngày khai giảng phải theo định dạng YYYY-MM-DD."
    if ngay_kt:
        try:
            d_kt = date.fromisoformat(ngay_kt)
        except ValueError:
            return False, "Ngày kết thúc dự kiến phải theo định dạng YYYY-MM-DD."
    if d_kg and d_kt and d_kt < d_kg:
        return False, "Ngày kết thúc dự kiến phải lớn hơn hoặc bằng ngày khai giảng."

    hinh_thuc = du_lieu.get("hinh_thuc_hoc")
    if hinh_thuc is not None:
        hinh_thuc = str(hinh_thuc).strip()
        if hinh_thuc == "nhom_nho":
            hinh_thuc = "tai_trung_tam"
        if hinh_thuc not in ("tai_trung_tam", "online", "1_kem_1"):
            return False, f"Hình thức học '{hinh_thuc}' không hợp lệ."
        if hinh_thuc == "1_kem_1" and si_so > 1:
            return False, "Lớp 1 kèm 1 chỉ được phép có sĩ số tối đa bằng 1."

    ket_noi = lay_ket_noi()
    if not ket_noi:
        return False, "Không kết nối được CSDL."
    con_tro = None
    try:
        con_tro = ket_noi.cursor(dictionary=True)
        _dam_bao_cot_ke_hoach_lop(con_tro)
        con_tro.execute("SELECT trang_thai, COALESCE(hinh_thuc_hoc, 'tai_trung_tam') AS hinh_thuc_hoc, dia_diem_hoc FROM lop_hoc WHERE ma_lop=%s", (ma_lop,))
        lop = con_tro.fetchone()
        if not lop:
            return False, f"Không tìm thấy lớp {ma_lop}."
        if lop["trang_thai"] == "ket_thuc":
            return False, f"Lớp {ma_lop} đã kết thúc, không thể chỉnh sửa thông tin."
        ht_moi = hinh_thuc if hinh_thuc is not None else lop["hinh_thuc_hoc"]
        if ht_moi == "1_kem_1" and si_so > 1:
            return False, "Lớp 1 kèm 1 chỉ được phép có sĩ số tối đa bằng 1."
        dd_moi = (du_lieu.get("dia_diem_hoc") or "").strip() or None if "dia_diem_hoc" in du_lieu else lop.get("dia_diem_hoc")
        con_tro.execute(
            "SELECT COUNT(*) AS cnt FROM hoc_vien_trong_lop WHERE ma_lop=%s AND trang_thai_hoc='dang_hoc'",
            (ma_lop,),
        )
        si_so_ht = int((con_tro.fetchone() or {}).get("cnt") or 0)
        if si_so < si_so_ht:
            return False, f"Không thể giảm sĩ số tối đa xuống {si_so} vì lớp đã có {si_so_ht} học viên đang học."
        con_tro.execute(
            """
            UPDATE lop_hoc
            SET ten_lop=%s, si_so_toi_da=%s, tong_so_buoi_du_kien=%s,
                hinh_thuc_hoc=%s, dia_diem_hoc=%s,
                don_gia_buoi=%s, don_gia_thu_lao_gs=%s, ngay_khai_giang=%s, ngay_ket_thuc_du_kien=%s
            WHERE ma_lop=%s
            """,
            (ten_lop, si_so, tong_buoi, ht_moi, dd_moi, hoc_phi, thu_lao, ngay_kg or None, ngay_kt or None, ma_lop)
        )
        ket_noi.commit()
        return True, f"Cập nhật lớp {ma_lop} thành công."
    except Exception as loi:
        ket_noi.rollback()
        return False, f"Lỗi cập nhật lớp: {loi}"
    finally:
        if con_tro:
            con_tro.close()
        ket_noi.close()


def rut_hoc_vien_khoi_lop(ma_lop: str, ma_hoc_vien: str, ghi_chu: str = "Rút khỏi lớp") -> tuple[bool, str]:
    """Rút học viên khỏi lớp (chuyển trạng thái học viên trong lớp thành tam_dung; không làm tạm dừng lớp học)."""
    ket_noi = lay_ket_noi()
    if not ket_noi:
        return False, "Không kết nối được CSDL."
    con_tro = None
    try:
        con_tro = ket_noi.cursor(dictionary=True)
        con_tro.execute(
            "SELECT trang_thai_hoc FROM hoc_vien_trong_lop WHERE ma_lop=%s AND ma_hoc_vien=%s",
            (ma_lop, ma_hoc_vien)
        )
        dong = con_tro.fetchone()
        if not dong:
            return False, f"Không tìm thấy học viên {ma_hoc_vien} trong lớp {ma_lop}."
        if dong["trang_thai_hoc"] == "tam_dung":
            return False, f"Học viên {ma_hoc_vien} đã rút / tạm ngưng khỏi lớp {ma_lop} trước đó."
        con_tro.execute(
            "UPDATE hoc_vien_trong_lop SET trang_thai_hoc='tam_dung', ghi_chu=%s WHERE ma_lop=%s AND ma_hoc_vien=%s",
            (ghi_chu, ma_lop, ma_hoc_vien)
        )
        ket_noi.commit()
        return True, f"Đã rút học viên {ma_hoc_vien} khỏi lớp {ma_lop} (trạng thái lớp vẫn giữ nguyên)."
    except Exception as loi:
        ket_noi.rollback()
        return False, f"Lỗi rút học viên: {loi}"
    finally:
        if con_tro:
            con_tro.close()
        ket_noi.close()


def khoi_phuc_hoc_vien_lop(ma_lop: str, ma_hoc_vien: str, ghi_chu: str = "Khôi phục học lại") -> tuple[bool, str]:
    """Khôi phục học viên đã rút/tạm dừng trong lớp trở lại trạng thái đang học (kiểm tra sĩ số & trạng thái lớp)."""
    ket_noi = lay_ket_noi()
    if not ket_noi:
        return False, "Không kết nối được CSDL."
    con_tro = None
    try:
        con_tro = ket_noi.cursor(dictionary=True)
        con_tro.execute("SELECT si_so_toi_da, trang_thai FROM lop_hoc WHERE ma_lop=%s", (ma_lop,))
        lop = con_tro.fetchone()
        if not lop:
            return False, f"Không tìm thấy lớp {ma_lop}."
        if lop["trang_thai"] in ("tam_dung", "ket_thuc"):
            return False, f"Lớp {ma_lop} đang ở trạng thái '{lop['trang_thai']}', không thể khôi phục học viên."

        con_tro.execute(
            "SELECT trang_thai_hoc FROM hoc_vien_trong_lop WHERE ma_lop=%s AND ma_hoc_vien=%s",
            (ma_lop, ma_hoc_vien)
        )
        hv = con_tro.fetchone()
        if not hv:
            return False, f"Không tìm thấy học viên {ma_hoc_vien} trong lớp {ma_lop}."
        if hv["trang_thai_hoc"] == "dang_hoc":
            return False, f"Học viên {ma_hoc_vien} đang theo học trong lớp {ma_lop}."

        con_tro.execute(
            "SELECT COUNT(*) AS si_so FROM hoc_vien_trong_lop WHERE ma_lop=%s AND trang_thai_hoc='dang_hoc'",
            (ma_lop,)
        )
        if con_tro.fetchone()["si_so"] >= lop["si_so_toi_da"]:
            return False, f"Lớp {ma_lop} đã đủ sĩ số tối đa ({lop['si_so_toi_da']} học viên)."

        con_tro.execute(
            "UPDATE hoc_vien_trong_lop SET trang_thai_hoc='dang_hoc', ghi_chu=%s WHERE ma_lop=%s AND ma_hoc_vien=%s",
            (ghi_chu, ma_lop, ma_hoc_vien)
        )
        ket_noi.commit()
        return True, f"Đã khôi phục học viên {ma_hoc_vien} học lại trong lớp {ma_lop}."
    except Exception as loi:
        ket_noi.rollback()
        return False, f"Lỗi khôi phục học viên: {loi}"
    finally:
        if con_tro:
            con_tro.close()
        ket_noi.close()


def chuyen_lop_hoc_vien(ma_lop_cu: str, ma_lop_moi: str, ma_hoc_vien: str) -> tuple[bool, str]:
    """Transaction chuyển học viên từ lớp cũ sang lớp mới (kiểm tra môn/khối, lịch, sĩ số & đồng bộ học phí)."""
    from datetime import date
    if ma_lop_cu == ma_lop_moi:
        return False, "Lớp chuyển đến phải khác lớp hiện tại."
    ket_noi = lay_ket_noi()
    if not ket_noi:
        return False, "Không kết nối được CSDL."
    con_tro = None
    try:
        con_tro = ket_noi.cursor(dictionary=True)
        con_tro.execute(
            "SELECT ma_dang_ky, trang_thai_hoc FROM hoc_vien_trong_lop WHERE ma_lop=%s AND ma_hoc_vien=%s",
            (ma_lop_cu, ma_hoc_vien)
        )
        cu = con_tro.fetchone()
        if not cu:
            return False, f"Học viên {ma_hoc_vien} không có trong lớp {ma_lop_cu}."
        if cu["trang_thai_hoc"] != "dang_hoc":
            return False, f"Học viên {ma_hoc_vien} trong lớp {ma_lop_cu} đang ở trạng thái '{cu['trang_thai_hoc']}', không thể chuyển."

        _dam_bao_cot_ke_hoach_lop(con_tro)
        con_tro.execute(
            "SELECT ten_lop, ma_mon, ma_khoi, COALESCE(hinh_thuc_hoc, 'tai_trung_tam') AS hinh_thuc_hoc FROM lop_hoc WHERE ma_lop=%s",
            (ma_lop_cu,),
        )
        lop_cu = con_tro.fetchone()
        con_tro.execute(
            "SELECT ten_lop, ma_mon, ma_khoi, COALESCE(hinh_thuc_hoc, 'tai_trung_tam') AS hinh_thuc_hoc, si_so_toi_da, don_gia_buoi, trang_thai "
            "FROM lop_hoc WHERE ma_lop=%s",
            (ma_lop_moi,),
        )
        lop_moi = con_tro.fetchone()
        if not lop_moi:
            return False, f"Không tìm thấy lớp đích {ma_lop_moi}."
        if lop_moi["trang_thai"] in ("tam_dung", "ket_thuc"):
            return False, f"Lớp {ma_lop_moi} đang ở trạng thái '{lop_moi['trang_thai']}', không thể chuyển học viên vào."
        if lop_cu and (lop_moi["ma_mon"] != lop_cu["ma_mon"] or lop_moi["ma_khoi"] != lop_cu["ma_khoi"]):
            return False, (
                f"Chỉ được chuyển sang lớp cùng môn và khối ({lop_cu['ma_mon']} · {lop_cu['ma_khoi']}). "
                f"Lớp {ma_lop_moi} là {lop_moi['ma_mon']} · {lop_moi['ma_khoi']}."
            )
        if lop_cu:
            ht_cu = "tai_trung_tam" if lop_cu["hinh_thuc_hoc"] in (None, "", "nhom_nho") else lop_cu["hinh_thuc_hoc"]
            ht_moi = "tai_trung_tam" if lop_moi["hinh_thuc_hoc"] in (None, "", "nhom_nho") else lop_moi["hinh_thuc_hoc"]
            if ht_moi != ht_cu:
                return False, (
                    f"Chỉ được chuyển sang lớp cùng hình thức học ({LopHoc.HINH_THUC.get(ht_cu, ht_cu)})."
                )

        con_tro.execute(
            "SELECT COUNT(*) AS si_so FROM hoc_vien_trong_lop WHERE ma_lop=%s AND trang_thai_hoc='dang_hoc'",
            (ma_lop_moi,)
        )
        if con_tro.fetchone()["si_so"] >= lop_moi["si_so_toi_da"]:
            return False, f"Lớp {ma_lop_moi} đã đủ sĩ số tối đa ({lop_moi['si_so_toi_da']} học viên)."

        # Kiểm tra xung đột lịch cố định với các lớp khác (trừ lớp cũ)
        con_tro.execute(
            """
            SELECT l_khac.ma_lop, ll_moi.thu_trong_tuan, ll_moi.ma_ca
            FROM lich_lop_hoc ll_moi
            JOIN lich_lop_hoc ll_cu ON ll_moi.thu_trong_tuan = ll_cu.thu_trong_tuan AND ll_moi.ma_ca = ll_cu.ma_ca
            JOIN hoc_vien_trong_lop hvl ON hvl.ma_lop = ll_cu.ma_lop AND hvl.trang_thai_hoc = 'dang_hoc'
            JOIN lop_hoc l_khac ON ll_cu.ma_lop = l_khac.ma_lop AND l_khac.trang_thai IN ('cho_mo_lop', 'dang_hoc')
            WHERE ll_moi.ma_lop = %s AND hvl.ma_hoc_vien = %s AND ll_cu.ma_lop NOT IN (%s, %s)
            LIMIT 1
            """,
            (ma_lop_moi, ma_hoc_vien, ma_lop_cu, ma_lop_moi),
        )
        trung = con_tro.fetchone()
        if trung:
            return False, f"Học viên {ma_hoc_vien} bị trùng lịch với lớp {trung['ma_lop']} ({trung['thu_trong_tuan']} · {trung['ma_ca']})."

        con_tro.execute(
            "SELECT ma_chi_tiet, trang_thai_hoc FROM hoc_vien_trong_lop WHERE ma_lop=%s AND ma_hoc_vien=%s",
            (ma_lop_moi, ma_hoc_vien)
        )
        da_o_lop_moi = con_tro.fetchone()
        if da_o_lop_moi and da_o_lop_moi["trang_thai_hoc"] == "dang_hoc":
            return False, f"Học viên {ma_hoc_vien} đã đang học trong lớp {ma_lop_moi}."

        con_tro.execute(
            "UPDATE hoc_vien_trong_lop SET trang_thai_hoc='chuyen_lop', ghi_chu=%s WHERE ma_lop=%s AND ma_hoc_vien=%s",
            (f"Chuyển sang lớp {ma_lop_moi}", ma_lop_cu, ma_hoc_vien)
        )
        if da_o_lop_moi:
            con_tro.execute(
                """
                UPDATE hoc_vien_trong_lop
                SET ma_dang_ky=%s, ngay_tham_gia=%s, trang_thai_hoc='dang_hoc', ghi_chu=%s
                WHERE ma_chi_tiet=%s
                """,
                (cu["ma_dang_ky"], date.today().isoformat(), f"Chuyển từ lớp {ma_lop_cu}", da_o_lop_moi["ma_chi_tiet"])
            )
        else:
            con_tro.execute(
                """
                INSERT INTO hoc_vien_trong_lop (ma_lop, ma_hoc_vien, ma_dang_ky, ngay_tham_gia, trang_thai_hoc, ghi_chu)
                VALUES (%s, %s, %s, %s, 'dang_hoc', %s)
                """,
                (ma_lop_moi, ma_hoc_vien, cu["ma_dang_ky"], date.today().isoformat(), f"Chuyển từ lớp {ma_lop_cu}")
            )

        con_tro.execute(
            "SELECT hv.ho_ten_hoc_vien, hv.ma_tai_khoan AS tk_hv, ph.ma_nguoi_dung AS tk_ph "
            "FROM hoc_vien hv LEFT JOIN phu_huynh ph ON hv.ma_phu_huynh = ph.ma_phu_huynh WHERE hv.ma_hoc_vien=%s",
            (ma_hoc_vien,),
        )
        info_hv = con_tro.fetchone() or {}
        _gui_thong_bao_nhanh(
            con_tro,
            None,
            [info_hv.get("tk_ph"), info_hv.get("tk_hv")],
            f"Chuyển lớp học viên {info_hv.get('ho_ten_hoc_vien', ma_hoc_vien)}",
            f"Phòng Đào tạo đã chuyển học viên {ma_hoc_vien} từ lớp {ma_lop_cu} sang lớp {lop_moi['ten_lop']} ({ma_lop_moi}).",
            loai="chung",
        )
        ket_noi.commit()
        return True, f"Đã chuyển học viên {ma_hoc_vien} từ {ma_lop_cu} sang {ma_lop_moi}."
    except Exception as loi:
        ket_noi.rollback()
        return False, f"Lỗi chuyển lớp: {loi}"
    finally:
        if con_tro:
            con_tro.close()
        ket_noi.close()


def dieu_chinh_lich_lop(ma_lich_lop: int, thu: str, ma_ca: str, ma_phong: str) -> tuple[bool, str]:
    """Điều chỉnh thứ / ca / phòng của 1 lịch cố định (có kiểm tra xung đột)."""
    ket_noi = lay_ket_noi()
    if not ket_noi:
        return False, "Không kết nối được CSDL."
    con_tro = None
    try:
        con_tro = ket_noi.cursor(dictionary=True)
        con_tro.execute("SELECT ma_lop FROM lich_lop_hoc WHERE ma_lich_lop=%s", (ma_lich_lop,))
        lich_ht = con_tro.fetchone()
        if not lich_ht:
            return False, f"Không tìm thấy lịch học #{ma_lich_lop}."
        ma_lop_ht = lich_ht["ma_lop"]

        con_tro.execute(
            "SELECT ma_lop FROM lich_lop_hoc WHERE thu_trong_tuan=%s AND ma_ca=%s AND ma_phong=%s AND ma_lich_lop<>%s",
            (thu, ma_ca, ma_phong, ma_lich_lop)
        )
        trung = con_tro.fetchone()
        if trung:
            return False, f"Xung đột: Phòng {ma_phong} đã có lớp {trung['ma_lop']} học vào {thu} ({ma_ca})."

        con_tro.execute(
            """
            SELECT pc.ma_gia_su, lh_khac.ma_lop AS lop_trung
            FROM phan_cong_gia_su pc
            JOIN phan_cong_gia_su pc2 ON pc.ma_gia_su = pc2.ma_gia_su AND pc2.trang_thai = 'dang_phu_trach' AND pc2.ma_lop <> %s
            JOIN lop_hoc lh_khac ON pc2.ma_lop = lh_khac.ma_lop AND lh_khac.trang_thai IN ('cho_mo_lop', 'dang_hoc')
            JOIN lich_lop_hoc ll_khac ON lh_khac.ma_lop = ll_khac.ma_lop
            WHERE pc.ma_lop = %s AND pc.trang_thai = 'dang_phu_trach'
              AND ll_khac.thu_trong_tuan = %s AND ll_khac.ma_ca = %s
            LIMIT 1
            """,
            (ma_lop_ht, ma_lop_ht, thu, ma_ca),
        )
        trung_gs = con_tro.fetchone()
        if trung_gs:
            return False, f"Xung đột gia sư: Gia sư {trung_gs['ma_gia_su']} đang dạy lớp {trung_gs['lop_trung']} vào {thu} ({ma_ca})."
        con_tro.execute(
            "UPDATE lich_lop_hoc SET thu_trong_tuan=%s, ma_ca=%s, ma_phong=%s WHERE ma_lich_lop=%s",
            (thu, ma_ca, ma_phong, ma_lich_lop)
        )
        ket_noi.commit()
        return True, "Điều chỉnh lịch học cố định thành công."
    except Exception as loi:
        ket_noi.rollback()
        return False, f"Lỗi điều chỉnh lịch: {loi}"
    finally:
        if con_tro:
            con_tro.close()
        ket_noi.close()


_DA_KT_COT_BUOI_TL = False


def _dam_bao_cot_buoi_thu_lao(con_tro):
    """Đảm bảo bảng buoi_hoc có cột don_gia_thu_lao_buoi để chốt giá thù lao theo thời điểm hoàn thành."""
    global _DA_KT_COT_BUOI_TL
    if _DA_KT_COT_BUOI_TL:
        return
    try:
        con_tro.execute("SHOW COLUMNS FROM buoi_hoc LIKE 'don_gia_thu_lao_buoi'")
        if not con_tro.fetchone():
            con_tro.execute("ALTER TABLE buoi_hoc ADD COLUMN don_gia_thu_lao_buoi DECIMAL(12,2) NULL AFTER ma_buoi_goc_can_bu")
        _DA_KT_COT_BUOI_TL = True
    except Exception:
        pass


def xac_nhan_buoi_hoc(ma_buoi_hoc: str, trang_thai: str = "hoan_thanh") -> tuple[bool, str]:
    """Xác nhận trạng thái buổi học (không cho phép xác nhận hoàn thành buổi đã nghỉ hoặc hủy) và chốt đơn giá thù lao."""
    ket_noi = lay_ket_noi()
    if not ket_noi:
        return False, "Không kết nối được CSDL."
    con_tro = None
    try:
        con_tro = ket_noi.cursor(dictionary=True)
        _dam_bao_cot_buoi_thu_lao(con_tro)
        con_tro.execute("SELECT ma_lop, ma_gia_su_giang_day, trang_thai, don_gia_thu_lao_buoi FROM buoi_hoc WHERE ma_buoi_hoc=%s", (ma_buoi_hoc,))
        buoi = con_tro.fetchone()
        if not buoi:
            return False, f"Không tìm thấy buổi học {ma_buoi_hoc}."
        if trang_thai == "hoan_thanh" and buoi["trang_thai"] in ("nghi_co_phep", "nghi_khong_phep", "da_huy"):
            return False, f"Không thể xác nhận hoàn thành buổi {ma_buoi_hoc} vì đang ở trạng thái '{buoi['trang_thai']}'."

        don_gia_snapshot = buoi.get("don_gia_thu_lao_buoi")
        if trang_thai == "hoan_thanh" and don_gia_snapshot is None:
            con_tro.execute(
                """
                SELECT COALESCE(
                    (SELECT pc.muc_thu_lao_thoa_thuan
                     FROM phan_cong_gia_su pc
                     WHERE pc.ma_lop = %s AND pc.ma_gia_su = %s
                       AND pc.trang_thai IN ('dang_phu_trach', 'da_ket_thuc')
                     ORDER BY pc.ma_phan_cong DESC LIMIT 1),
                    (SELECT lh.don_gia_thu_lao_gs FROM lop_hoc lh WHERE lh.ma_lop = %s)
                ) AS dg
                """,
                (buoi["ma_lop"], buoi["ma_gia_su_giang_day"], buoi["ma_lop"]),
            )
            r_dg = con_tro.fetchone()
            don_gia_snapshot = float(r_dg["dg"]) if (r_dg and r_dg.get("dg") is not None) else None

        if trang_thai == "hoan_thanh" and don_gia_snapshot is not None:
            con_tro.execute(
                "UPDATE buoi_hoc SET trang_thai=%s, don_gia_thu_lao_buoi=COALESCE(don_gia_thu_lao_buoi, %s) WHERE ma_buoi_hoc=%s",
                (trang_thai, don_gia_snapshot, ma_buoi_hoc),
            )
        else:
            con_tro.execute("UPDATE buoi_hoc SET trang_thai=%s WHERE ma_buoi_hoc=%s", (trang_thai, ma_buoi_hoc))
        ket_noi.commit()
        return (con_tro.rowcount > 0), f"Đã cập nhật buổi {ma_buoi_hoc} → {trang_thai}."
    except Exception as loi:
        ket_noi.rollback()
        return False, f"Lỗi xác nhận buổi học: {loi}"
    finally:
        if con_tro:
            con_tro.close()
        ket_noi.close()


def _chuan_hoa_gio_time(gia_tri, mac_dinh=None):
    """Chuyển TIME/timedelta/str ('HH:MM[:SS]') từ MySQL về datetime.time."""
    from datetime import datetime, time, timedelta
    if isinstance(gia_tri, time):
        return gia_tri
    if isinstance(gia_tri, timedelta):
        tong_giay = int(gia_tri.total_seconds()) % 86400
        return time(tong_giay // 3600, (tong_giay % 3600) // 60, tong_giay % 60)
    if gia_tri:
        s = str(gia_tri).strip()
        for fmt in ("%H:%M:%S", "%H:%M"):
            try:
                return datetime.strptime(s, fmt).time()
            except ValueError:
                pass
    return mac_dinh if mac_dinh is not None else time(0, 0)


def _lay_thoi_diem_buoi(con_tro, ngay_val, ma_ca: str, gio_bat_dau=None):
    """Kết hợp ngày học và giờ bắt đầu ca học thành datetime để so sánh với thời điểm hiện tại."""
    from datetime import date, datetime
    if isinstance(ngay_val, datetime):
        ngay_d = ngay_val.date()
    elif isinstance(ngay_val, date):
        ngay_d = ngay_val
    else:
        ngay_d = datetime.strptime(str(ngay_val)[:10], "%Y-%m-%d").date()
    if gio_bat_dau is None and ma_ca and con_tro is not None:
        con_tro.execute("SELECT gio_bat_dau FROM ca_hoc WHERE ma_ca=%s LIMIT 1", (ma_ca,))
        r_ca = con_tro.fetchone()
        gio_bat_dau = r_ca.get("gio_bat_dau") if r_ca else None
    return datetime.combine(ngay_d, _chuan_hoa_gio_time(gio_bat_dau))


def xu_ly_nghi_day_bu(ma_buoi_goc: str, ngay_bu: str, ma_ca: str, ma_phong: str,
                      ly_do_nghi: str = "", ma_nguoi_thao_tac: str = None) -> tuple[bool, str]:
    """Đánh dấu buổi gốc nghỉ có phép, tạo buổi dạy bù mới (có kiểm tra xung đột & gửi thông báo)."""
    from datetime import datetime
    from server.dao.danh_muc_dao import sinh_ma_tu_dong

    ngay_bu_chuan = (ngay_bu or "").strip()
    try:
        datetime.strptime(ngay_bu_chuan, "%Y-%m-%d")
    except ValueError:
        return False, "Ngày dạy bù phải đúng định dạng YYYY-MM-DD."

    ma_buoi_bu = sinh_ma_tu_dong("buoi_hoc", "ma_buoi_hoc", "BH", 3)
    ket_noi = lay_ket_noi()
    if not ket_noi:
        return False, "Không kết nối được CSDL."
    con_tro = None
    try:
        con_tro = ket_noi.cursor(dictionary=True)
        _dam_bao_bang_de_xuat_nghi_bu(con_tro)
        con_tro.execute(
            """
            SELECT bh.*, lh.ten_lop, gs.ho_ten_gia_su, gs.ma_nguoi_dung AS ma_tk_gs
            FROM buoi_hoc bh
            JOIN lop_hoc lh ON bh.ma_lop = lh.ma_lop
            JOIN ho_so_gia_su gs ON bh.ma_gia_su_giang_day = gs.ma_gia_su
            WHERE bh.ma_buoi_hoc=%s
            """,
            (ma_buoi_goc,)
        )
        goc = con_tro.fetchone()
        if not goc:
            return False, f"Không tìm thấy buổi học {ma_buoi_goc}."
        if goc["trang_thai"] in ("hoan_thanh", "nghi_co_phep", "nghi_khong_phep", "da_huy"):
            return False, f"Buổi {ma_buoi_goc} đang ở trạng thái '{goc['trang_thai']}', không thể báo nghỉ/xếp bù."

        con_tro.execute(
            "SELECT ma_buoi_hoc FROM buoi_hoc WHERE ma_buoi_goc_can_bu=%s AND trang_thai<>'da_huy' LIMIT 1",
            (ma_buoi_goc,)
        )
        da_bu = con_tro.fetchone()
        if da_bu:
            return False, f"Buổi {ma_buoi_goc} đã được xếp buổi dạy bù ({da_bu['ma_buoi_hoc']}) trước đó."

        ca_moi = ma_ca or goc["ma_ca"]
        phong_moi = ma_phong or goc["ma_phong"]
        if ngay_bu_chuan == str(goc["ngay_hoc"]) and ca_moi == goc["ma_ca"]:
            return False, "Ngày & ca dạy bù phải khác thời điểm buổi gốc."
        if _lay_thoi_diem_buoi(con_tro, ngay_bu_chuan, ca_moi) <= datetime.now():
            return False, f"Thời gian dạy bù ({ngay_bu_chuan} - {ca_moi}) phải ở sau thời điểm hiện tại."

        loi_xung_dot = _kiem_tra_xung_dot_buoi_bu(
            con_tro, goc["ma_lop"], goc["ma_gia_su_giang_day"], ngay_bu_chuan, ca_moi, phong_moi
        )
        if loi_xung_dot:
            return False, loi_xung_dot

        ly_do_luu = (ly_do_nghi or "").strip() or "Gia sư/Đào tạo sắp xếp nghỉ có phép"
        con_tro.execute(
            "UPDATE buoi_hoc SET trang_thai='nghi_co_phep', nhan_xet_chung=%s WHERE ma_buoi_hoc=%s",
            (f"Nghỉ có phép: {ly_do_luu}", ma_buoi_goc)
        )
        con_tro.execute(
            """
            INSERT INTO buoi_hoc
                (ma_buoi_hoc, ma_lop, ma_gia_su_giang_day, ma_phong, ma_ca,
                 ngay_hoc, so_thu_tu_buoi, noi_dung_bai_day, nhan_xet_chung,
                 la_buoi_day_bu, ma_buoi_goc_can_bu, trang_thai)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, TRUE, %s, 'sap_toi')
            """,
            (
                ma_buoi_bu, goc["ma_lop"], goc["ma_gia_su_giang_day"],
                phong_moi, ca_moi, ngay_bu_chuan, goc["so_thu_tu_buoi"],
                f"Dạy bù cho buổi {ma_buoi_goc} (ngày {goc['ngay_hoc']}): {goc.get('noi_dung_bai_day') or ''}",
                f"Lý do nghỉ buổi gốc: {ly_do_luu}",
                ma_buoi_goc
            )
        )

        # Đồng bộ hoàn tất đề xuất đang chờ (nếu có)
        con_tro.execute(
            """
            UPDATE de_xuat_nghi_day_bu
            SET trang_thai_duyet='da_duyet', ma_buoi_bu_tao=%s, nguoi_duyet=%s, ngay_duyet=NOW()
            WHERE ma_buoi_goc=%s AND trang_thai_duyet='cho_duyet'
            """,
            (ma_buoi_bu, ma_nguoi_thao_tac, ma_buoi_goc)
        )

        # Gửi thông báo tự động cho Gia sư, Phụ huynh & Học viên của lớp
        con_tro.execute(
            """
            SELECT hv.ma_tai_khoan AS tk_hv, ph.ma_nguoi_dung AS tk_ph
            FROM hoc_vien_trong_lop hvl
            JOIN hoc_vien hv ON hvl.ma_hoc_vien = hv.ma_hoc_vien
            JOIN phu_huynh ph ON hv.ma_phu_huynh = ph.ma_phu_huynh
            WHERE hvl.ma_lop=%s AND hvl.trang_thai_hoc='dang_hoc'
            """,
            (goc["ma_lop"],)
        )
        ds_tk = [goc.get("ma_tk_gs")]
        for row in con_tro.fetchall():
            ds_tk.extend([row.get("tk_hv"), row.get("tk_ph")])

        _gui_thong_bao_nhanh(
            con_tro,
            ma_nguoi_thao_tac,
            ds_tk,
            f"Lịch nghỉ & dạy bù lớp {goc['ten_lop']}",
            f"Buổi {ma_buoi_goc} ngày {goc['ngay_hoc']} (Ca {goc['ma_ca']}) được chuyển sang nghỉ có phép "
            f"(Lý do: {ly_do_luu}). Lịch dạy bù mới ({ma_buoi_bu}): ngày {ngay_bu_chuan}, Ca {ca_moi}, Phòng {phong_moi or '-'}."
        )

        ket_noi.commit()
        return True, f"Đã đánh dấu nghỉ {ma_buoi_goc}, tạo buổi bù {ma_buoi_bu} ({ngay_bu_chuan} - {ca_moi}) và gửi thông báo tới Gia sư, Phụ huynh & Học viên."
    except Exception as loi:
        ket_noi.rollback()
        return False, f"Lỗi xử lý nghỉ/dạy bù: {loi}"
    finally:
        if con_tro:
            con_tro.close()
        ket_noi.close()


def tao_de_xuat_nghi_bu(ma_gia_su: str, ma_buoi_goc: str, ly_do_nghi: str,
                        ngay_bu_de_xuat: str, ma_ca_de_xuat: str, ma_phong_de_xuat: str = None,
                        ma_tk_gui: str = None) -> tuple[bool, str]:
    """Gia sư báo bận, ghi nhận lý do và gửi đề xuất dạy bù cho Phòng Đào tạo."""
    from datetime import datetime
    ly_do = (ly_do_nghi or "").strip()
    if not ly_do:
        return False, "Vui lòng nhập lý do báo bận."
    ngay_bu_chuan = (ngay_bu_de_xuat or "").strip()
    try:
        datetime.strptime(ngay_bu_chuan, "%Y-%m-%d")
    except ValueError:
        return False, "Ngày dạy bù đề xuất phải đúng định dạng YYYY-MM-DD."

    ket_noi = lay_ket_noi()
    if not ket_noi:
        return False, "Không kết nối được CSDL."
    con_tro = None
    try:
        con_tro = ket_noi.cursor(dictionary=True)
        _dam_bao_bang_de_xuat_nghi_bu(con_tro)
        con_tro.execute(
            """
            SELECT bh.*, lh.ten_lop, gs.ho_ten_gia_su, ch.gio_bat_dau
            FROM buoi_hoc bh
            JOIN lop_hoc lh ON bh.ma_lop = lh.ma_lop
            JOIN ho_so_gia_su gs ON bh.ma_gia_su_giang_day = gs.ma_gia_su
            LEFT JOIN ca_hoc ch ON bh.ma_ca = ch.ma_ca
            WHERE bh.ma_buoi_hoc=%s
            """,
            (ma_buoi_goc,)
        )
        goc = con_tro.fetchone()
        if not goc:
            return False, f"Không tìm thấy buổi học {ma_buoi_goc}."
        if ma_gia_su and goc["ma_gia_su_giang_day"] != ma_gia_su:
            return False, "Bạn chỉ được báo bận cho buổi dạy thuộc phụ trách của mình."
        if goc["trang_thai"] in ("hoan_thanh", "nghi_co_phep", "nghi_khong_phep", "da_huy"):
            return False, f"Buổi {ma_buoi_goc} đang ở trạng thái '{goc['trang_thai']}', không thể báo bận."

        hien_tai = datetime.now()
        thoi_diem_goc = _lay_thoi_diem_buoi(con_tro, goc["ngay_hoc"], goc["ma_ca"], goc.get("gio_bat_dau"))
        if thoi_diem_goc <= hien_tai:
            return False, (
                f"Buổi {ma_buoi_goc} ({goc['ngay_hoc']} - {goc['ma_ca']}) đã qua hoặc đã đến giờ dạy, "
                "chỉ có thể báo bận cho buổi học chưa diễn ra."
            )

        con_tro.execute(
            "SELECT ma_de_xuat FROM de_xuat_nghi_day_bu WHERE ma_buoi_goc=%s AND trang_thai_duyet='cho_duyet' LIMIT 1",
            (ma_buoi_goc,)
        )
        if con_tro.fetchone():
            return False, f"Buổi {ma_buoi_goc} đã có 1 đề xuất báo bận/dạy bù đang chờ Phòng Đào tạo duyệt."

        ca_moi = ma_ca_de_xuat or goc["ma_ca"]
        phong_moi = ma_phong_de_xuat or goc["ma_phong"]
        if ngay_bu_chuan == str(goc["ngay_hoc"]) and ca_moi == goc["ma_ca"]:
            return False, "Ngày & ca dạy bù đề xuất phải khác thời điểm buổi gốc."

        thoi_diem_bu = _lay_thoi_diem_buoi(con_tro, ngay_bu_chuan, ca_moi)
        if thoi_diem_bu <= hien_tai:
            return False, (
                f"Thời gian dạy bù đề xuất ({ngay_bu_chuan} - {ca_moi}) đã qua; "
                "chỉ được đề xuất dạy bù vào thời điểm sau thời gian hiện tại."
            )

        loi_xung_dot = _kiem_tra_xung_dot_buoi_bu(
            con_tro, goc["ma_lop"], goc["ma_gia_su_giang_day"], ngay_bu_chuan, ca_moi, phong_moi
        )
        if loi_xung_dot:
            return False, loi_xung_dot

        con_tro.execute(
            """
            INSERT INTO de_xuat_nghi_day_bu
                (ma_buoi_goc, ma_lop, ma_gia_su, ly_do_nghi, ngay_bu_de_xuat, ma_ca_de_xuat, ma_phong_de_xuat)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            """,
            (ma_buoi_goc, goc["ma_lop"], goc["ma_gia_su_giang_day"], ly_do, ngay_bu_chuan, ca_moi, phong_moi)
        )

        # Thông báo tới các tài khoản Phòng Đào tạo
        con_tro.execute("SELECT ma_nguoi_dung FROM tai_khoan_nguoi_dung WHERE vai_tro='dao_tao' AND trang_thai='hoat_dong'")
        ds_dt = [r["ma_nguoi_dung"] for r in con_tro.fetchall()]
        _gui_thong_bao_nhanh(
            con_tro,
            ma_tk_gui,
            ds_dt,
            f"Gia sư báo bận & đề xuất dạy bù — {goc['ma_lop']}",
            f"Gia sư {goc['ho_ten_gia_su']} xin nghỉ buổi {ma_buoi_goc} (Lớp {goc['ten_lop']}, ngày {goc['ngay_hoc']} - {goc['ma_ca']}). "
            f"Lý do: {ly_do}. Đề xuất dạy bù: ngày {ngay_bu_chuan} ({ca_moi}, Phòng {phong_moi or '-'})."
        )
        ket_noi.commit()
        return True, f"Đã ghi nhận lý do báo bận & gửi đề xuất dạy bù cho buổi {ma_buoi_goc} tới Phòng Đào tạo."
    except Exception as loi:
        ket_noi.rollback()
        return False, f"Lỗi gửi đề xuất nghỉ/dạy bù: {loi}"
    finally:
        if con_tro:
            con_tro.close()
        ket_noi.close()


def lay_de_xuat_nghi_bu(ma_gia_su: str = None, trang_thai_duyet: str = None) -> list[dict]:
    """Lấy danh sách đề xuất báo bận & dạy bù kèm thông tin buổi gốc."""
    ket_noi = lay_ket_noi()
    if not ket_noi:
        return []
    con_tro = None
    try:
        con_tro = ket_noi.cursor(dictionary=True)
        _dam_bao_bang_de_xuat_nghi_bu(con_tro)
        sql = """
            SELECT dx.*, lh.ten_lop, gs.ho_ten_gia_su,
                   bh.ngay_hoc AS ngay_goc, bh.ma_ca AS ca_goc, bh.ma_phong AS phong_goc,
                   bh.so_thu_tu_buoi, bh.trang_thai AS trang_thai_buoi_goc
            FROM de_xuat_nghi_day_bu dx
            JOIN lop_hoc lh ON dx.ma_lop = lh.ma_lop
            JOIN ho_so_gia_su gs ON dx.ma_gia_su = gs.ma_gia_su
            JOIN buoi_hoc bh ON dx.ma_buoi_goc = bh.ma_buoi_hoc
            WHERE 1=1
        """
        vals = []
        if ma_gia_su:
            sql += " AND dx.ma_gia_su = %s"
            vals.append(ma_gia_su)
        if trang_thai_duyet:
            sql += " AND dx.trang_thai_duyet = %s"
            vals.append(trang_thai_duyet)
        sql += " ORDER BY FIELD(dx.trang_thai_duyet,'cho_duyet','da_duyet','tu_choi','da_huy'), dx.ngay_gui DESC"
        con_tro.execute(sql, vals)
        ds = con_tro.fetchall()
        for d in ds:
            for k in ("ngay_bu_de_xuat", "ngay_goc", "ngay_gui", "ngay_duyet"):
                if d.get(k):
                    d[k] = str(d[k])
        return ds
    except Exception as loi:
        print(f"[DAO-LopHoc] Lỗi lay_de_xuat_nghi_bu: {loi}")
        return []
    finally:
        if con_tro:
            con_tro.close()
        ket_noi.close()


def duyet_de_xuat_nghi_bu(ma_de_xuat: int, chap_nhan: bool, ghi_chu: str = "",
                          nguoi_duyet: str = None, ngay_bu_sua: str = None,
                          ma_ca_sua: str = None, ma_phong_sua: str = None) -> tuple[bool, str]:
    """Phòng Đào tạo phê duyệt (tạo buổi bù + thông báo) hoặc từ chối đề xuất nghỉ/dạy bù của gia sư."""
    ket_noi = lay_ket_noi()
    if not ket_noi:
        return False, "Không kết nối được CSDL."
    con_tro = None
    try:
        con_tro = ket_noi.cursor(dictionary=True)
        _dam_bao_bang_de_xuat_nghi_bu(con_tro)
        con_tro.execute(
            """
            SELECT dx.*, lh.ten_lop, gs.ho_ten_gia_su, gs.ma_nguoi_dung AS ma_tk_gs
            FROM de_xuat_nghi_day_bu dx
            JOIN lop_hoc lh ON dx.ma_lop = lh.ma_lop
            JOIN ho_so_gia_su gs ON dx.ma_gia_su = gs.ma_gia_su
            WHERE dx.ma_de_xuat=%s
            """,
            (ma_de_xuat,)
        )
        dx = con_tro.fetchone()
        if not dx:
            return False, f"Không tìm thấy đề xuất #{ma_de_xuat}."
        if dx["trang_thai_duyet"] != "cho_duyet":
            return False, f"Đề xuất #{ma_de_xuat} đã ở trạng thái '{dx['trang_thai_duyet']}'."

        if not chap_nhan:
            ly_do_tc = (ghi_chu or "").strip() or "Khung giờ đề xuất chưa phù hợp"
            con_tro.execute(
                """
                UPDATE de_xuat_nghi_day_bu
                SET trang_thai_duyet='tu_choi', ghi_chu_dao_tao=%s, nguoi_duyet=%s, ngay_duyet=NOW()
                WHERE ma_de_xuat=%s
                """,
                (ly_do_tc, nguoi_duyet, ma_de_xuat)
            )
            _gui_thong_bao_nhanh(
                con_tro,
                nguoi_duyet,
                [dx.get("ma_tk_gs")],
                f"Đề xuất nghỉ/dạy bù #{ma_de_xuat} chưa được duyệt",
                f"Phòng Đào tạo chưa phê duyệt đề xuất dạy bù buổi {dx['ma_buoi_goc']} ({dx['ten_lop']}). Lý do: {ly_do_tc}. Vui lòng chọn khung giờ khác."
            )
            ket_noi.commit()
            return True, f"Đã từ chối đề xuất #{ma_de_xuat} và thông báo tới gia sư."

        ket_noi.close()
        ket_noi = None
        ok, tb = xu_ly_nghi_day_bu(
            dx["ma_buoi_goc"],
            ngay_bu_sua or str(dx["ngay_bu_de_xuat"]),
            ma_ca_sua or dx["ma_ca_de_xuat"],
            ma_phong_sua or dx["ma_phong_de_xuat"],
            ly_do_nghi=dx["ly_do_nghi"],
            ma_nguoi_thao_tac=nguoi_duyet,
        )
        if ok and ghi_chu:
            k2 = lay_ket_noi()
            if k2:
                try:
                    c2 = k2.cursor()
                    c2.execute("UPDATE de_xuat_nghi_day_bu SET ghi_chu_dao_tao=%s WHERE ma_de_xuat=%s", (ghi_chu.strip(), ma_de_xuat))
                    k2.commit()
                    c2.close()
                finally:
                    k2.close()
        return ok, tb
    except Exception as loi:
        if ket_noi:
            ket_noi.rollback()
        return False, f"Lỗi duyệt đề xuất: {loi}"
    finally:
        if con_tro:
            con_tro.close()
        if ket_noi:
            ket_noi.close()


def huy_de_xuat_nghi_bu(ma_de_xuat: int, ma_gia_su: str = None) -> tuple[bool, str]:
    """Gia sư hủy đề xuất báo bận đang chờ duyệt."""
    ket_noi = lay_ket_noi()
    if not ket_noi:
        return False, "Không kết nối được CSDL."
    con_tro = None
    try:
        con_tro = ket_noi.cursor(dictionary=True)
        _dam_bao_bang_de_xuat_nghi_bu(con_tro)
        con_tro.execute("SELECT ma_gia_su, trang_thai_duyet FROM de_xuat_nghi_day_bu WHERE ma_de_xuat=%s", (ma_de_xuat,))
        dx = con_tro.fetchone()
        if not dx:
            return False, f"Không tìm thấy đề xuất #{ma_de_xuat}."
        if ma_gia_su and dx["ma_gia_su"] != ma_gia_su:
            return False, "Không thể hủy đề xuất của gia sư khác."
        if dx["trang_thai_duyet"] != "cho_duyet":
            return False, "Chỉ có thể hủy đề xuất đang ở trạng thái chờ duyệt."
        con_tro.execute("UPDATE de_xuat_nghi_day_bu SET trang_thai_duyet='da_huy' WHERE ma_de_xuat=%s", (ma_de_xuat,))
        ket_noi.commit()
        return True, f"Đã hủy đề xuất #{ma_de_xuat}."
    except Exception as loi:
        ket_noi.rollback()
        return False, f"Lỗi hủy đề xuất: {loi}"
    finally:
        if con_tro:
            con_tro.close()
        ket_noi.close()


def lay_tien_do_hoc_vien(ma_lop: str = None) -> list[dict]:
    """Tổng hợp tiến độ & chuyên cần của học viên từ điểm danh buổi học."""
    ket_noi = lay_ket_noi()
    if not ket_noi:
        return []
    con_tro = None
    try:
        con_tro = ket_noi.cursor(dictionary=True)
        sql = """
            SELECT hv.ma_hoc_vien, hv.ho_ten_hoc_vien, lh.ma_lop, lh.ten_lop,
                   COUNT(dd.ma_diem_danh) AS so_buoi_diem_danh,
                   SUM(CASE WHEN dd.co_mat = 'co_mat' THEN 1 ELSE 0 END) AS so_buoi_co_mat,
                   ROUND(AVG(dd.diem_kiem_tra), 2) AS diem_tb
            FROM hoc_vien_trong_lop hvl
            JOIN hoc_vien hv ON hvl.ma_hoc_vien = hv.ma_hoc_vien
            JOIN lop_hoc lh ON hvl.ma_lop = lh.ma_lop
            LEFT JOIN buoi_hoc bh ON bh.ma_lop = lh.ma_lop
            LEFT JOIN diem_danh_buoi_hoc dd ON dd.ma_buoi_hoc = bh.ma_buoi_hoc AND dd.ma_hoc_vien = hv.ma_hoc_vien
        """
        gia_tri = []
        if ma_lop:
            sql += " WHERE lh.ma_lop = %s"
            gia_tri.append(ma_lop)
        sql += " GROUP BY hv.ma_hoc_vien, hv.ho_ten_hoc_vien, lh.ma_lop, lh.ten_lop ORDER BY lh.ma_lop, hv.ho_ten_hoc_vien"
        con_tro.execute(sql, gia_tri)
        ket_qua = con_tro.fetchall()
        for d in ket_qua:
            d["so_buoi_diem_danh"] = int(d["so_buoi_diem_danh"] or 0)
            d["so_buoi_co_mat"] = int(d["so_buoi_co_mat"] or 0)
            d["diem_tb"] = float(d["diem_tb"]) if d["diem_tb"] is not None else None
        return ket_qua
    except Exception as loi:
        print(f"[DAO-LopHoc] Lỗi lay_tien_do_hoc_vien: {loi}")
        return []
    finally:
        if con_tro:
            con_tro.close()
        ket_noi.close()


def lay_lich_ranh_gia_su(ma_gia_su: str = None) -> list[dict]:
    """Lấy lịch khả dụng của gia sư."""
    ket_noi = lay_ket_noi()
    if not ket_noi:
        return []
    con_tro = None
    try:
        con_tro = ket_noi.cursor(dictionary=True)
        sql = """
            SELECT lr.ma_lich_ranh, lr.ma_gia_su, gs.ho_ten_gia_su,
                   lr.thu_trong_tuan, lr.ma_ca, ch.ten_ca, lr.trang_thai
            FROM lich_ranh_gia_su lr
            JOIN ho_so_gia_su gs ON lr.ma_gia_su = gs.ma_gia_su
            JOIN ca_hoc ch ON lr.ma_ca = ch.ma_ca
        """
        gia_tri = []
        if ma_gia_su:
            sql += " WHERE lr.ma_gia_su = %s"
            gia_tri.append(ma_gia_su)
        sql += " ORDER BY gs.ho_ten_gia_su, FIELD(lr.thu_trong_tuan,'thu_2','thu_3','thu_4','thu_5','thu_6','thu_7','chu_nhat'), lr.ma_ca"
        con_tro.execute(sql, gia_tri)
        return con_tro.fetchall()
    except Exception as loi:
        print(f"[DAO-LopHoc] Lỗi lay_lich_ranh_gia_su: {loi}")
        return []
    finally:
        if con_tro:
            con_tro.close()
        ket_noi.close()


def xac_nhan_phan_cong_chinh_thuc(ma_phan_cong: int) -> tuple[bool, str]:
    """Chuyển đề xuất phân công sang trạng thái phân công chính thức (dang_phu_trach)."""
    from datetime import date
    ket_noi = lay_ket_noi()
    if not ket_noi:
        return False, "Không kết nối được CSDL."
    con_tro = None
    try:
        con_tro = ket_noi.cursor(dictionary=True)
        con_tro.execute(
            """
            SELECT pc.ma_lop, pc.ma_gia_su, pc.trang_thai, lh.ten_lop, gs.ma_nguoi_dung
            FROM phan_cong_gia_su pc
            JOIN lop_hoc lh ON pc.ma_lop = lh.ma_lop
            JOIN ho_so_gia_su gs ON pc.ma_gia_su = gs.ma_gia_su
            WHERE pc.ma_phan_cong=%s
            """,
            (ma_phan_cong,)
        )
        pc = con_tro.fetchone()
        if not pc:
            return False, f"Không tìm thấy phân công #{ma_phan_cong}."
        if pc["trang_thai"] == "dang_phu_trach":
            return False, f"Phân công #{ma_phan_cong} đã ở trạng thái chính thức."
        if pc["trang_thai"] in ("gia_su_tu_choi", "da_ket_thuc"):
            return False, f"Không thể xác nhận phân công #{ma_phan_cong} đang ở trạng thái '{pc['trang_thai']}'."

        con_tro.execute(
            "SELECT ma_phan_cong, ma_gia_su FROM phan_cong_gia_su WHERE ma_lop=%s AND trang_thai='dang_phu_trach' AND ma_phan_cong<>%s LIMIT 1",
            (pc["ma_lop"], ma_phan_cong)
        )
        khac = con_tro.fetchone()
        if khac:
            return False, f"Lớp {pc['ma_lop']} đã có gia sư {khac['ma_gia_su']} đang phụ trách (PC#{khac['ma_phan_cong']})."

        from server.dao.admin_dao import lay_cau_hinh_he_thong
        toi_da_lop = int((lay_cau_hinh_he_thong() or {}).get("so_lop_toi_da_moi_gia_su") or 5)
        con_tro.execute(
            """
            SELECT COUNT(*) AS cnt
            FROM phan_cong_gia_su pc2
            JOIN lop_hoc lh2 ON pc2.ma_lop = lh2.ma_lop
            WHERE pc2.ma_gia_su=%s AND pc2.trang_thai='dang_phu_trach'
              AND lh2.trang_thai IN ('cho_mo_lop', 'dang_hoc')
            """,
            (pc["ma_gia_su"],),
        )
        so_lop_ht = int((con_tro.fetchone() or {}).get("cnt") or 0)
        if so_lop_ht >= toi_da_lop:
            return False, f"Gia sư {pc['ma_gia_su']} đã đạt trần {so_lop_ht}/{toi_da_lop} lớp đang phụ trách."

        con_tro.execute(
            """
            SELECT lh_cu.ma_lop, ll_moi.thu_trong_tuan, ll_moi.ma_ca
            FROM lich_lop_hoc ll_moi
            JOIN lich_lop_hoc ll_cu ON ll_moi.thu_trong_tuan = ll_cu.thu_trong_tuan AND ll_moi.ma_ca = ll_cu.ma_ca
            JOIN phan_cong_gia_su pc_cu ON pc_cu.ma_lop = ll_cu.ma_lop AND pc_cu.trang_thai = 'dang_phu_trach'
            JOIN lop_hoc lh_cu ON pc_cu.ma_lop = lh_cu.ma_lop AND lh_cu.trang_thai IN ('cho_mo_lop', 'dang_hoc')
            WHERE ll_moi.ma_lop = %s AND pc_cu.ma_gia_su = %s AND ll_cu.ma_lop <> %s
            LIMIT 1
            """,
            (pc["ma_lop"], pc["ma_gia_su"], pc["ma_lop"]),
        )
        trung = con_tro.fetchone()
        if trung:
            return False, f"Xung đột lịch: Gia sư {pc['ma_gia_su']} đang dạy lớp {trung['ma_lop']} vào {trung['thu_trong_tuan']} ({trung['ma_ca']})."

        con_tro.execute(
            "UPDATE phan_cong_gia_su SET trang_thai='dang_phu_trach', ngay_phan_cong_chinh_thuc=%s WHERE ma_phan_cong=%s",
            (date.today().isoformat(), ma_phan_cong)
        )
        _gui_thong_bao_nhanh(
            con_tro,
            None,
            [pc.get("ma_nguoi_dung")],
            f"Xác nhận phân công chính thức — {pc['ma_lop']}",
            f"Phòng Đào tạo đã xác nhận phân công #{ma_phan_cong}: bạn chính thức phụ trách lớp {pc['ten_lop']} ({pc['ma_lop']})."
        )
        ket_noi.commit()
        return True, f"Đã xác nhận phân công chính thức #{ma_phan_cong}."
    except Exception as loi:
        ket_noi.rollback()
        return False, f"Lỗi xác nhận phân công: {loi}"
    finally:
        if con_tro:
            con_tro.close()
        ket_noi.close()


def ket_thuc_phan_cong(ma_phan_cong: int) -> tuple[bool, str]:
    """Kết thúc phân công hoặc hủy đề xuất nhận lớp đang chờ."""
    from datetime import date
    ket_noi = lay_ket_noi()
    if not ket_noi:
        return False, "Không kết nối được CSDL."
    con_tro = None
    try:
        con_tro = ket_noi.cursor(dictionary=True)
        con_tro.execute(
            """
            SELECT pc.ma_lop, pc.ma_gia_su, pc.trang_thai, lh.ten_lop, gs.ma_nguoi_dung
            FROM phan_cong_gia_su pc
            JOIN lop_hoc lh ON pc.ma_lop = lh.ma_lop
            JOIN ho_so_gia_su gs ON pc.ma_gia_su = gs.ma_gia_su
            WHERE pc.ma_phan_cong=%s
            """,
            (ma_phan_cong,)
        )
        pc = con_tro.fetchone()
        if not pc:
            return False, f"Không tìm thấy phân công #{ma_phan_cong}."
        if pc["trang_thai"] == "da_ket_thuc":
            return False, f"Phân công #{ma_phan_cong} đã kết thúc trước đó."

        con_tro.execute(
            "UPDATE phan_cong_gia_su SET trang_thai='da_ket_thuc', ngay_ket_thuc=%s WHERE ma_phan_cong=%s",
            (date.today().isoformat(), ma_phan_cong)
        )
        _gui_thong_bao_nhanh(
            con_tro,
            None,
            [pc.get("ma_nguoi_dung")],
            f"Cập nhật phân công lớp — {pc['ma_lop']}",
            f"Phân công #{ma_phan_cong} cho lớp {pc['ten_lop']} ({pc['ma_lop']}) đã được Phòng Đào tạo kết thúc / thu hồi."
        )
        ket_noi.commit()
        return True, f"Đã kết thúc phân công #{ma_phan_cong} của lớp {pc['ma_lop']}."
    except Exception as loi:
        ket_noi.rollback()
        return False, f"Lỗi kết thúc phân công: {loi}"
    finally:
        if con_tro:
            con_tro.close()
        ket_noi.close()


def gui_thong_bao(ma_nguoi_gui: str, ma_tai_khoan_nhan: str, tieu_de: str, noi_dung: str, loai: str = "lich_hoc") -> tuple[bool, str]:
    """Gửi thông báo học tập / hệ thống (hỗ trợ ALL, ROLE:<vai_tro> hoặc mã tài khoản cụ thể)."""
    from server.dao.danh_muc_dao import sinh_ma_tu_dong
    ket_noi = lay_ket_noi()
    if not ket_noi:
        return False, "Không kết nối được CSDL."
    con_tro = None
    try:
        con_tro = ket_noi.cursor(dictionary=True)
        dich = (ma_tai_khoan_nhan or "ALL").strip()
        if dich.upper().startswith("ROLE:"):
            vai_tro_dich = dich.split(":", 1)[1].strip()
            con_tro.execute(
                "SELECT ma_nguoi_dung FROM tai_khoan_nguoi_dung WHERE vai_tro=%s AND trang_thai='hoat_dong'",
                (vai_tro_dich,)
            )
            ds_nhan = [r["ma_nguoi_dung"] for r in con_tro.fetchall()]
            if not ds_nhan:
                return False, f"Không tìm thấy tài khoản hoạt động nào thuộc nhóm '{vai_tro_dich}'."
            _gui_thong_bao_nhanh(con_tro, ma_nguoi_gui, ds_nhan, tieu_de, noi_dung)
            ket_noi.commit()
            return True, f"Đã gửi thông báo tới {len(ds_nhan)} tài khoản nhóm '{vai_tro_dich}'."

        nhan = None if (not dich or dich.upper() == "ALL") else dich
        if nhan:
            con_tro.execute("SELECT 1 FROM tai_khoan_nguoi_dung WHERE ma_nguoi_dung=%s", (nhan,))
            if not con_tro.fetchone():
                return False, f"Không tồn tại mã tài khoản người nhận '{nhan}'."

        ma_tb = sinh_ma_tu_dong("thong_bao", "ma_thong_bao", "TB", 3)
        con_tro.execute(
            """
            INSERT INTO thong_bao (ma_thong_bao, ma_tai_khoan_nhan, ma_nguoi_gui, tieu_de, noi_dung, loai_thong_bao)
            VALUES (%s, %s, %s, %s, %s, %s)
            """,
            (ma_tb, nhan, ma_nguoi_gui, tieu_de, noi_dung, loai)
        )
        ket_noi.commit()
        return True, f"Đã gửi thông báo {ma_tb} thành công."
    except Exception as loi:
        ket_noi.rollback()
        return False, f"Lỗi gửi thông báo: {loi}"
    finally:
        if con_tro:
            con_tro.close()
        ket_noi.close()


def lay_thong_bao(ma_tai_khoan: str = None) -> list[dict]:
    """Lấy danh sách thông báo gửi cho tài khoản hoặc toàn hệ thống."""
    ket_noi = lay_ket_noi()
    if not ket_noi:
        return []
    con_tro = None
    try:
        con_tro = ket_noi.cursor(dictionary=True)
        if ma_tai_khoan:
            con_tro.execute(
                "SELECT * FROM thong_bao WHERE ma_tai_khoan_nhan = %s OR ma_tai_khoan_nhan IS NULL ORDER BY ngay_gui DESC",
                (ma_tai_khoan,)
            )
        else:
            con_tro.execute("SELECT * FROM thong_bao ORDER BY ngay_gui DESC")
        ds = con_tro.fetchall()
        for d in ds:
            if d.get("ngay_gui"):
                d["ngay_gui"] = str(d["ngay_gui"])
        return ds
    except Exception as loi:
        print(f"[DAO-LopHoc] Lỗi lay_thong_bao: {loi}")
        return []
    finally:
        if con_tro:
            con_tro.close()
        ket_noi.close()


def danh_dau_thong_bao_da_doc(ma_tai_khoan: str, ma_thong_bao: str | None = None) -> tuple[bool, str]:
    """Đánh dấu 1 thông báo (hoặc tất cả thông báo của tài khoản) là đã đọc."""
    ket_noi = lay_ket_noi()
    if not ket_noi:
        return False, "Không kết nối được CSDL."
    con_tro = None
    try:
        con_tro = ket_noi.cursor()
        if ma_thong_bao:
            con_tro.execute(
                "UPDATE thong_bao SET da_doc=1 WHERE ma_thong_bao=%s AND (ma_tai_khoan_nhan=%s OR ma_tai_khoan_nhan IS NULL)",
                (ma_thong_bao, ma_tai_khoan)
            )
        else:
            con_tro.execute(
                "UPDATE thong_bao SET da_doc=1 WHERE ma_tai_khoan_nhan=%s",
                (ma_tai_khoan,)
            )
        ket_noi.commit()
        return True, "Đã đánh dấu đã đọc."
    except Exception as loi:
        ket_noi.rollback()
        return False, f"Lỗi đánh dấu đã đọc: {loi}"
    finally:
        if con_tro:
            con_tro.close()
        ket_noi.close()

