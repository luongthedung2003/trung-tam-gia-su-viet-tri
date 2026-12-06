# =============================================================================
# DAO: GIA SƯ - SERVER/DAO/GIA_SU_DAO.PY
# =============================================================================

import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from server.utils.ket_noi_csdl import lay_ket_noi
from server.models.gia_su import GiaSu


def _dam_bao_cau_truc_minh_chung(con_tro):
    """Đảm bảo bảng ho_so_gia_su_minh_chung và cột theo dõi bổ sung tồn tại."""
    con_tro.execute(
        """
        CREATE TABLE IF NOT EXISTS ho_so_gia_su_minh_chung (
            ma_minh_chung INT AUTO_INCREMENT PRIMARY KEY,
            ma_gia_su VARCHAR(20) NOT NULL,
            loai_minh_chung ENUM('bo_sung_ho_so', 'bang_cap', 'cccd', 'chung_chi_chuyen_mon', 'khac') DEFAULT 'bo_sung_ho_so',
            ten_tep VARCHAR(255) NOT NULL,
            dinh_dang VARCHAR(20),
            kich_thuoc_bytes INT DEFAULT 0,
            du_lieu_base64 LONGTEXT NOT NULL,
            ghi_chu NVARCHAR(255),
            trang_thai_duyet ENUM('cho_xac_minh', 'da_xac_minh', 'tu_choi') DEFAULT 'cho_xac_minh',
            ly_do_tu_choi NVARCHAR(255),
            ngay_tai DATETIME DEFAULT CURRENT_TIMESTAMP,
            ngay_duyet DATETIME,
            FOREIGN KEY (ma_gia_su) REFERENCES ho_so_gia_su(ma_gia_su) ON DELETE CASCADE
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci
        """
    )
    con_tro.execute("SHOW COLUMNS FROM ho_so_gia_su LIKE 'trang_thai_bo_sung'")
    if not con_tro.fetchone():
        con_tro.execute(
            "ALTER TABLE ho_so_gia_su ADD COLUMN trang_thai_bo_sung ENUM('binh_thuong','cho_xac_minh','da_xac_minh','can_bo_sung') DEFAULT 'binh_thuong'"
        )
    con_tro.execute("SHOW COLUMNS FROM ho_so_gia_su LIKE 'ghi_chu_bo_sung'")
    if not con_tro.fetchone():
        con_tro.execute("ALTER TABLE ho_so_gia_su ADD COLUMN ghi_chu_bo_sung NVARCHAR(255) NULL")


def lay_tat_ca(trang_thai: str = None) -> list[GiaSu]:
    """Lấy danh sách gia sư kèm số minh chứng đính kèm, tùy chọn lọc theo trạng thái."""
    ket_noi = lay_ket_noi()
    if not ket_noi:
        return []
    con_tro = None
    try:
        con_tro = ket_noi.cursor(dictionary=True)
        _dam_bao_cau_truc_minh_chung(con_tro)
        sql = """
            SELECT gs.*,
                   tk.ten_dang_nhap,
                   COALESCE(mc.so_minh_chung, 0) AS so_minh_chung,
                   COALESCE(mc.so_minh_chung_cho, 0) AS so_minh_chung_cho
            FROM ho_so_gia_su gs
            LEFT JOIN tai_khoan_nguoi_dung tk ON gs.ma_nguoi_dung = tk.ma_nguoi_dung
            LEFT JOIN (
                SELECT ma_gia_su,
                       COUNT(*) AS so_minh_chung,
                       SUM(CASE WHEN trang_thai_duyet = 'cho_xac_minh' THEN 1 ELSE 0 END) AS so_minh_chung_cho
                FROM ho_so_gia_su_minh_chung
                GROUP BY ma_gia_su
            ) mc ON gs.ma_gia_su = mc.ma_gia_su
        """
        gia_tri = []
        if trang_thai:
            sql += " WHERE gs.trang_thai = %s"
            gia_tri.append(trang_thai)
        sql += " ORDER BY gs.ho_ten_gia_su"
        con_tro.execute(sql, gia_tri)
        return [GiaSu.tu_dong_du_lieu(d) for d in con_tro.fetchall()]
    except Exception as loi:
        print(f"[DAO-GiaSu] Lỗi lay_tat_ca: {loi}")
        return []
    finally:
        if con_tro:
            con_tro.close()
        ket_noi.close()


def lay_theo_ma(ma_gia_su: str) -> GiaSu | None:
    """Lấy 1 gia sư theo mã."""
    ket_noi = lay_ket_noi()
    if not ket_noi:
        return None
    try:
        con_tro = ket_noi.cursor(dictionary=True)
        con_tro.execute("SELECT * FROM ho_so_gia_su WHERE ma_gia_su = %s", (ma_gia_su,))
        dong = con_tro.fetchone()
        return GiaSu.tu_dong_du_lieu(dong) if dong else None
    except Exception as loi:
        print(f"[DAO-GiaSu] Lỗi lay_theo_ma: {loi}")
        return None
    finally:
        con_tro.close()
        ket_noi.close()


def lay_phu_hop_voi_lop(ma_mon: str, ma_khoi: str, ma_lop: str = None) -> list[dict]:
    """
    Tìm gia sư phù hợp để phân công dạy lớp:
    - Trạng thái 'chinh_thuc' & chuyên môn môn/khối 'da_xac_minh'
    - Không trùng lịch cố định với lớp đang dạy khác (nếu truyền ma_lop)
    - Ưu tiên số buổi khớp lịch rảnh (lich_ranh_gia_su) và CSAT cao
    """
    ket_noi = lay_ket_noi()
    if not ket_noi:
        return []
    con_tro = None
    try:
        con_tro = ket_noi.cursor(dictionary=True)
        sql = """
            SELECT gs.ma_gia_su, gs.ho_ten_gia_su, gs.trinh_do,
                   gs.kinh_nghiem_nam, gs.diem_danh_gia_tb, gs.so_dien_thoai,
                   (SELECT COUNT(*)
                    FROM phan_cong_gia_su pc
                    JOIN lop_hoc lh ON pc.ma_lop = lh.ma_lop
                    WHERE pc.ma_gia_su = gs.ma_gia_su
                      AND pc.trang_thai = 'dang_phu_trach'
                      AND lh.trang_thai IN ('cho_mo_lop', 'dang_hoc')) AS so_lop_dang_day
            FROM ho_so_gia_su gs
            JOIN gia_su_mon_hoc gm ON gs.ma_gia_su = gm.ma_gia_su
            WHERE gs.trang_thai = 'chinh_thuc'
              AND gm.ma_mon = %s
              AND (gm.ma_khoi = %s OR gm.ma_khoi IS NULL)
              AND gm.trang_thai_xac_minh = 'da_xac_minh'
        """
        params = [ma_mon, ma_khoi]
        if ma_lop:
            sql += """
              AND NOT EXISTS (
                  SELECT 1
                  FROM lich_lop_hoc ll_moi
                  JOIN lich_lop_hoc ll_cu ON ll_moi.thu_trong_tuan = ll_cu.thu_trong_tuan AND ll_moi.ma_ca = ll_cu.ma_ca
                  JOIN phan_cong_gia_su pc_cu ON pc_cu.ma_lop = ll_cu.ma_lop AND pc_cu.trang_thai = 'dang_phu_trach'
                  JOIN lop_hoc lh_cu ON pc_cu.ma_lop = lh_cu.ma_lop AND lh_cu.trang_thai IN ('cho_mo_lop', 'dang_hoc')
                  WHERE ll_moi.ma_lop = %s AND pc_cu.ma_gia_su = gs.ma_gia_su AND ll_cu.ma_lop <> %s
              )
            """
            params.extend([ma_lop, ma_lop])
        sql += " GROUP BY gs.ma_gia_su ORDER BY gs.diem_danh_gia_tb DESC, gs.kinh_nghiem_nam DESC"
        con_tro.execute(sql, params)
        return con_tro.fetchall()
    except Exception as loi:
        print(f"[DAO-GiaSu] Lỗi lay_phu_hop_voi_lop: {loi}")
        return []
    finally:
        if con_tro:
            con_tro.close()
        ket_noi.close()


def cap_nhat_trang_thai(ma_gia_su: str, trang_thai_moi: str) -> tuple[bool, str]:
    """Cập nhật trạng thái gia sư, kiểm tra lớp đang phụ trách và đồng bộ khóa/mở tài khoản."""
    ket_noi = lay_ket_noi()
    if not ket_noi:
        return False, "Không kết nối được CSDL."
    con_tro = None
    try:
        con_tro = ket_noi.cursor(dictionary=True)
        con_tro.execute("SELECT ma_nguoi_dung, ho_ten_gia_su, trang_thai FROM ho_so_gia_su WHERE ma_gia_su=%s", (ma_gia_su,))
        gs = con_tro.fetchone()
        if not gs:
            return False, f"Không tìm thấy gia sư {ma_gia_su}."

        if trang_thai_moi in ("tam_khoa", "khong_dat"):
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
            so_lop = int((con_tro.fetchone() or {}).get("cnt") or 0)
            if so_lop > 0:
                return False, f"Gia sư {ma_gia_su} đang phụ trách {so_lop} lớp hoạt động. Hãy kết thúc/bàn giao phân công trước khi khóa."

        con_tro.execute("UPDATE ho_so_gia_su SET trang_thai=%s WHERE ma_gia_su=%s", (trang_thai_moi, ma_gia_su))
        if gs.get("ma_nguoi_dung"):
            tt_tk = "tam_khoa" if trang_thai_moi in ("tam_khoa", "khong_dat") else ("hoat_dong" if trang_thai_moi == "chinh_thuc" else None)
            if tt_tk:
                con_tro.execute(
                    "UPDATE tai_khoan_nguoi_dung SET trang_thai=%s WHERE ma_nguoi_dung=%s",
                    (tt_tk, gs["ma_nguoi_dung"]),
                )
        ket_noi.commit()
        return True, f"Đã cập nhật trạng thái gia sư {gs['ho_ten_gia_su']} ({ma_gia_su}) → {trang_thai_moi}."
    except Exception as loi:
        ket_noi.rollback()
        print(f"[DAO-GiaSu] Lỗi cap_nhat_trang_thai: {loi}")
        return False, f"Lỗi cập nhật trạng thái: {loi}"
    finally:
        if con_tro:
            con_tro.close()
        ket_noi.close()


def lay_theo_tai_khoan(ma_nguoi_dung: str) -> GiaSu | None:
    """Lấy hồ sơ gia sư theo ma_nguoi_dung."""
    ket_noi = lay_ket_noi()
    if not ket_noi:
        return None
    con_tro = None
    try:
        con_tro = ket_noi.cursor(dictionary=True)
        _dam_bao_cau_truc_minh_chung(con_tro)
        con_tro.execute(
            """
            SELECT gs.*,
                   COALESCE(mc.so_minh_chung, 0) AS so_minh_chung,
                   COALESCE(mc.so_minh_chung_cho, 0) AS so_minh_chung_cho
            FROM ho_so_gia_su gs
            LEFT JOIN (
                SELECT ma_gia_su,
                       COUNT(*) AS so_minh_chung,
                       SUM(CASE WHEN trang_thai_duyet = 'cho_xac_minh' THEN 1 ELSE 0 END) AS so_minh_chung_cho
                FROM ho_so_gia_su_minh_chung
                GROUP BY ma_gia_su
            ) mc ON gs.ma_gia_su = mc.ma_gia_su
            WHERE gs.ma_nguoi_dung = %s
            """,
            (ma_nguoi_dung,)
        )
        dong = con_tro.fetchone()
        return GiaSu.tu_dong_du_lieu(dong) if dong else None
    except Exception as loi:
        print(f"[DAO-GiaSu] Lỗi lay_theo_tai_khoan: {loi}")
        return None
    finally:
        if con_tro:
            con_tro.close()
        ket_noi.close()


def them_ung_vien_gia_su(du_lieu: dict) -> tuple[bool, str]:
    """Tiếp nhận hồ sơ ứng viên gia sư mới (chưa tạo tài khoản cho tới khi QLGS duyệt chính thức)."""
    from server.dao.danh_muc_dao import sinh_ma_tu_dong, dam_bao_cot_tai_khoan_nullable
    ma_gs = sinh_ma_tu_dong("ho_so_gia_su", "ma_gia_su", "GS", 3)
    sdt = (du_lieu.get("so_dien_thoai") or "").strip()
    cccd = (du_lieu.get("cccd") or "").strip() or f"999{sdt[-9:]}"[:12]

    ket_noi = lay_ket_noi()
    if not ket_noi:
        return False, "Không kết nối được CSDL."
    con_tro = None
    try:
        con_tro = ket_noi.cursor()
        dam_bao_cot_tai_khoan_nullable(con_tro)
        con_tro.execute("SELECT ma_gia_su FROM ho_so_gia_su WHERE so_dien_thoai=%s", (sdt,))
        da_co = con_tro.fetchone()
        if da_co:
            return False, f"SĐT {sdt} đã có trong hồ sơ gia sư ({da_co[0]})."
        con_tro.execute(
            """
            INSERT INTO ho_so_gia_su
                (ma_gia_su, ma_nguoi_dung, ho_ten_gia_su, so_dien_thoai, email, cccd,
                 trinh_do, truong_dao_tao, chuyen_nganh, kinh_nghiem_nam, diem_day_thu_15p, trang_thai)
            VALUES (%s,NULL,%s,%s,%s,%s,%s,%s,%s,%s,%s,'ung_vien_moi')
            """,
            (
                ma_gs, du_lieu["ho_ten_gia_su"], sdt,
                du_lieu.get("email") or None, cccd,
                du_lieu.get("trinh_do", "sinh_vien"), du_lieu.get("truong_dao_tao") or None,
                du_lieu.get("chuyen_nganh") or None, int(du_lieu.get("kinh_nghiem_nam") or 1),
                float(du_lieu["diem_day_thu_15p"]) if du_lieu.get("diem_day_thu_15p") else None
            )
        )
        ket_noi.commit()
        return True, f"Tiếp nhận ứng viên {du_lieu['ho_ten_gia_su']} ({ma_gs}) thành công. Tài khoản sẽ được cấp khi duyệt chính thức."
    except Exception as loi:
        ket_noi.rollback()
        return False, f"Lỗi thêm ứng viên: {loi}"
    finally:
        if con_tro:
            con_tro.close()
        ket_noi.close()


def duyet_ung_vien(ma_gia_su: str, trang_thai_moi: str, diem_day_thu: float = None,
                   tra_du_lieu: bool = False, ghi_chu: str = ""):
    """Duyệt / từ chối ứng viên theo quy trình 2 bước (ung_vien_moi -> cho_phong_van -> chinh_thuc)."""
    from datetime import date
    from server.dao.danh_muc_dao import cap_tai_khoan_trong_tx, dam_bao_cot_tai_khoan_nullable
    from server.dao.lop_hoc_dao import _gui_thong_bao_nhanh

    ket_noi = lay_ket_noi()
    if not ket_noi:
        return (False, "Không kết nối được CSDL.", None) if tra_du_lieu else (False, "Không kết nối được CSDL.")
    con_tro = None
    try:
        con_tro = ket_noi.cursor(dictionary=True)
        _dam_bao_cau_truc_minh_chung(con_tro)
        dam_bao_cot_tai_khoan_nullable(con_tro)

        con_tro.execute(
            "SELECT ma_gia_su, ma_nguoi_dung, ho_ten_gia_su, so_dien_thoai, trang_thai, diem_day_thu_15p "
            "FROM ho_so_gia_su WHERE ma_gia_su=%s",
            (ma_gia_su,),
        )
        gs = con_tro.fetchone()
        if not gs:
            msg = f"Không tìm thấy hồ sơ gia sư {ma_gia_su}."
            return (False, msg, None) if tra_du_lieu else (False, msg)

        tt_hien_tai = gs.get("trang_thai")
        if tt_hien_tai == "ung_vien_moi" and trang_thai_moi == "chinh_thuc":
            msg = (
                f"Ứng viên {ma_gia_su} đang ở trạng thái 'Ứng viên mới'. "
                "Cần duyệt qua vòng Phỏng vấn / Dạy thử ('cho_phong_van') trước khi duyệt Chính thức."
            )
            return (False, msg, None) if tra_du_lieu else (False, msg)

        diem_xet = diem_day_thu if diem_day_thu is not None else gs.get("diem_day_thu_15p")
        if trang_thai_moi == "chinh_thuc":
            if diem_xet is None:
                msg = "Vui lòng chấm Điểm dạy thử 15 phút trước khi duyệt lên Gia sư chính thức."
                return (False, msg, None) if tra_du_lieu else (False, msg)
            if float(diem_xet) < 7.0:
                msg = f"Điểm dạy thử 15 phút ({float(diem_xet):.1f}/10) chưa đạt mức tối thiểu 7.0 để duyệt Chính thức."
                return (False, msg, None) if tra_du_lieu else (False, msg)

        ngay_hd = date.today().isoformat() if trang_thai_moi == "chinh_thuc" else None
        tt_bs = "da_xac_minh" if trang_thai_moi == "chinh_thuc" else "binh_thuong"
        ma_tk = gs.get("ma_nguoi_dung")
        ten_dn = None
        mat_khau_moi = None

        if trang_thai_moi == "chinh_thuc":
            sdt = (gs.get("so_dien_thoai") or "").strip()
            if not ma_tk:
                ten_goc = f"gs_{sdt}" if sdt else f"gs_{ma_gia_su.lower()}"
                mk_ro = sdt or ma_gia_su.lower()
                ma_tk, ten_dn = cap_tai_khoan_trong_tx(con_tro, "USR_GS", ten_goc, mk_ro, "gia_su", 2)
                mat_khau_moi = mk_ro
            else:
                con_tro.execute("UPDATE tai_khoan_nguoi_dung SET trang_thai='hoat_dong' WHERE ma_nguoi_dung=%s", (ma_tk,))
                con_tro.execute("SELECT ten_dang_nhap FROM tai_khoan_nguoi_dung WHERE ma_nguoi_dung=%s", (ma_tk,))
                r_tk = con_tro.fetchone()
                ten_dn = r_tk.get("ten_dang_nhap") if r_tk else None

            # Tự xác minh chuyên môn & CV đính kèm khi duyệt gia sư chính thức để Đào tạo phân công được ngay
            con_tro.execute(
                "UPDATE gia_su_mon_hoc SET trang_thai_xac_minh='da_xac_minh' "
                "WHERE ma_gia_su=%s AND trang_thai_xac_minh='cho_xac_minh'",
                (ma_gia_su,),
            )
            con_tro.execute(
                "UPDATE ho_so_gia_su_minh_chung SET trang_thai_duyet='da_xac_minh', ngay_duyet=NOW() "
                "WHERE ma_gia_su=%s AND trang_thai_duyet='cho_xac_minh'",
                (ma_gia_su,),
            )

            _gui_thong_bao_nhanh(
                con_tro,
                None,
                [ma_tk],
                f"Chúc mừng trở thành Gia sư chính thức — {ma_gia_su}",
                f"Hồ sơ của {gs['ho_ten_gia_su']} ({ma_gia_su}) đã được QLGS duyệt chính thức. Tài khoản đăng nhập: {ten_dn}.",
                loai="chung",
            )

        ghi_chu_sach = (ghi_chu or "").strip() or None
        if diem_day_thu is not None:
            con_tro.execute(
                "UPDATE ho_so_gia_su SET ma_nguoi_dung=%s, trang_thai=%s, diem_day_thu_15p=%s, trang_thai_bo_sung=%s, "
                "ghi_chu_bo_sung=COALESCE(%s, ghi_chu_bo_sung), ngay_ky_hop_dong=COALESCE(%s, ngay_ky_hop_dong) WHERE ma_gia_su=%s",
                (ma_tk, trang_thai_moi, diem_day_thu, tt_bs, ghi_chu_sach, ngay_hd, ma_gia_su)
            )
        else:
            con_tro.execute(
                "UPDATE ho_so_gia_su SET ma_nguoi_dung=%s, trang_thai=%s, trang_thai_bo_sung=%s, "
                "ghi_chu_bo_sung=COALESCE(%s, ghi_chu_bo_sung), ngay_ky_hop_dong=COALESCE(%s, ngay_ky_hop_dong) WHERE ma_gia_su=%s",
                (ma_tk, trang_thai_moi, tt_bs, ghi_chu_sach, ngay_hd, ma_gia_su)
            )
        ket_noi.commit()

        thong_bao = f"Đã chuyển trạng thái gia sư {ma_gia_su} → {trang_thai_moi}."
        if trang_thai_moi == "chinh_thuc" and ten_dn:
            if mat_khau_moi:
                thong_bao += f"\n• Tài khoản gia sư được cấp: {ten_dn} (mật khẩu mặc định: {mat_khau_moi})"
            else:
                thong_bao += f"\n• Tài khoản gia sư đã kích hoạt: {ten_dn}"
        dl = {"ma_gia_su": ma_gia_su, "ma_nguoi_dung": ma_tk, "ten_dang_nhap": ten_dn, "mat_khau_mac_dinh": mat_khau_moi}
        return (True, thong_bao, dl) if tra_du_lieu else (True, thong_bao)
    except Exception as loi:
        ket_noi.rollback()
        msg = f"Lỗi duyệt ứng viên: {loi}"
        return (False, msg, None) if tra_du_lieu else (False, msg)
    finally:
        if con_tro:
            con_tro.close()
        ket_noi.close()


def cap_nhat_ho_so(ma_gia_su: str, du_lieu: dict, danh_dau_cho_xac_minh: bool = False,
                   ma_tk_gui: str | None = None) -> tuple[bool, str]:
    """Cập nhật thông tin hồ sơ gia sư; nếu gia sư tự cập nhật thì chuyển cờ chờ QLGS xác minh."""
    ket_noi = lay_ket_noi()
    if not ket_noi:
        return False, "Không kết nối được CSDL."
    con_tro = None
    try:
        con_tro = ket_noi.cursor(dictionary=True)
        _dam_bao_cau_truc_minh_chung(con_tro)
        tt_bs = "cho_xac_minh" if danh_dau_cho_xac_minh else None
        if danh_dau_cho_xac_minh:
            con_tro.execute(
                """
                UPDATE ho_so_gia_su
                SET ho_ten_gia_su=%s, so_dien_thoai=%s, email=%s, trinh_do=%s,
                    truong_dao_tao=%s, chuyen_nganh=%s, kinh_nghiem_nam=%s,
                    trang_thai_bo_sung=%s, ghi_chu_bo_sung=NULL
                WHERE ma_gia_su=%s
                """,
                (
                    du_lieu["ho_ten_gia_su"], du_lieu["so_dien_thoai"], du_lieu.get("email") or None,
                    du_lieu.get("trinh_do", "sinh_vien"), du_lieu.get("truong_dao_tao") or None,
                    du_lieu.get("chuyen_nganh") or None, int(du_lieu.get("kinh_nghiem_nam") or 1),
                    tt_bs, ma_gia_su,
                )
            )
            con_tro.execute("SELECT ma_nguoi_dung FROM tai_khoan_nguoi_dung WHERE vai_tro='qlgs' AND trang_thai='hoat_dong'")
            ds_qlgs = [r["ma_nguoi_dung"] for r in con_tro.fetchall()]
            from server.dao.lop_hoc_dao import _gui_thong_bao_nhanh
            _gui_thong_bao_nhanh(
                con_tro, ma_tk_gui, ds_qlgs,
                f"Gia sư cập nhật / bổ sung hồ sơ — {ma_gia_su}",
                f"Gia sư {du_lieu['ho_ten_gia_su']} ({ma_gia_su}) vừa cập nhật thông tin hồ sơ, vui lòng kiểm tra & xác nhận trong mục Hồ sơ gia sư."
            )
        else:
            con_tro.execute(
                """
                UPDATE ho_so_gia_su
                SET ho_ten_gia_su=%s, so_dien_thoai=%s, email=%s, trinh_do=%s,
                    truong_dao_tao=%s, chuyen_nganh=%s, kinh_nghiem_nam=%s
                WHERE ma_gia_su=%s
                """,
                (
                    du_lieu["ho_ten_gia_su"], du_lieu["so_dien_thoai"], du_lieu.get("email") or None,
                    du_lieu.get("trinh_do", "sinh_vien"), du_lieu.get("truong_dao_tao") or None,
                    du_lieu.get("chuyen_nganh") or None, int(du_lieu.get("kinh_nghiem_nam") or 1),
                    ma_gia_su,
                )
            )
        ket_noi.commit()
        if danh_dau_cho_xac_minh:
            return True, f"Đã lưu cập nhật hồ sơ {ma_gia_su} và gửi bộ phận QLGS kiểm tra xác nhận."
        return True, f"Cập nhật hồ sơ gia sư {ma_gia_su} thành công."
    except Exception as loi:
        ket_noi.rollback()
        return False, f"Lỗi cập nhật hồ sơ: {loi}"
    finally:
        if con_tro:
            con_tro.close()
        ket_noi.close()


def lay_chuyen_mon(ma_gia_su: str = None) -> list[dict]:
    """Lấy danh sách chuyên môn môn dạy của gia sư."""
    ket_noi = lay_ket_noi()
    if not ket_noi:
        return []
    con_tro = None
    try:
        con_tro = ket_noi.cursor(dictionary=True)
        sql = """
            SELECT cm.ma_chuyen_mon, cm.ma_gia_su, gs.ho_ten_gia_su,
                   cm.ma_mon, mh.ten_mon, cm.ma_khoi, cm.trang_thai_xac_minh
            FROM gia_su_mon_hoc cm
            JOIN ho_so_gia_su gs ON cm.ma_gia_su = gs.ma_gia_su
            JOIN mon_hoc mh ON cm.ma_mon = mh.ma_mon
        """
        gia_tri = []
        if ma_gia_su:
            sql += " WHERE cm.ma_gia_su = %s"
            gia_tri.append(ma_gia_su)
        sql += " ORDER BY gs.ho_ten_gia_su, cm.ma_mon"
        con_tro.execute(sql, gia_tri)
        return con_tro.fetchall()
    except Exception as loi:
        print(f"[DAO-GiaSu] Lỗi lay_chuyen_mon: {loi}")
        return []
    finally:
        if con_tro:
            con_tro.close()
        ket_noi.close()


def xac_nhan_chuyen_mon(ma_chuyen_mon: int, trang_thai: str) -> tuple[bool, str]:
    ket_noi = lay_ket_noi()
    if not ket_noi:
        return False, "Không kết nối được CSDL."
    con_tro = None
    try:
        con_tro = ket_noi.cursor()
        con_tro.execute("UPDATE gia_su_mon_hoc SET trang_thai_xac_minh=%s WHERE ma_chuyen_mon=%s", (trang_thai, ma_chuyen_mon))
        ket_noi.commit()
        return (con_tro.rowcount > 0), f"Đã cập nhật chuyên môn #{ma_chuyen_mon} → {trang_thai}."
    except Exception as loi:
        ket_noi.rollback()
        return False, f"Lỗi xác nhận chuyên môn: {loi}"
    finally:
        if con_tro:
            con_tro.close()
        ket_noi.close()


def lay_hieu_suat_gia_su(ma_gia_su: str = None) -> list[dict]:
    """Tổng hợp hiệu suất giảng dạy (số lớp, số buổi hoàn thành/sắp tới/nghỉ, điểm CSAT TB)."""
    ket_noi = lay_ket_noi()
    if not ket_noi:
        return []
    con_tro = None
    try:
        con_tro = ket_noi.cursor(dictionary=True)
        sql = """
            SELECT gs.ma_gia_su, gs.ho_ten_gia_su, gs.trang_thai,
                   gs.diem_day_thu_15p, gs.diem_danh_gia_tb, gs.ngay_ky_hop_dong,
                   COUNT(DISTINCT pc.ma_lop) AS so_lop_phu_trach,
                   COUNT(DISTINCT CASE WHEN bh.trang_thai='hoan_thanh' THEN bh.ma_buoi_hoc END) AS so_buoi_hoan_thanh,
                   COUNT(DISTINCT CASE WHEN bh.trang_thai='sap_toi' THEN bh.ma_buoi_hoc END) AS so_buoi_sap_toi,
                   COUNT(DISTINCT CASE WHEN bh.trang_thai IN ('nghi_co_phep','nghi_khong_phep') THEN bh.ma_buoi_hoc END) AS so_buoi_nghi,
                   COUNT(DISTINCT fb.ma_phan_hoi) AS so_luot_danh_gia
            FROM ho_so_gia_su gs
            LEFT JOIN phan_cong_gia_su pc ON gs.ma_gia_su = pc.ma_gia_su AND pc.trang_thai='dang_phu_trach'
            LEFT JOIN buoi_hoc bh ON gs.ma_gia_su = bh.ma_gia_su_giang_day
            LEFT JOIN danh_gia_phan_hoi fb ON gs.ma_gia_su = fb.ma_gia_su
        """
        gia_tri = []
        if ma_gia_su:
            sql += " WHERE gs.ma_gia_su = %s"
            gia_tri.append(ma_gia_su)
        else:
            sql += " WHERE gs.trang_thai IN ('chinh_thuc', 'tam_khoa')"
        sql += " GROUP BY gs.ma_gia_su, gs.ho_ten_gia_su, gs.trang_thai, gs.diem_day_thu_15p, gs.diem_danh_gia_tb, gs.ngay_ky_hop_dong ORDER BY gs.diem_danh_gia_tb DESC"
        con_tro.execute(sql, gia_tri)
        ds = con_tro.fetchall()
        for d in ds:
            d["diem_day_thu_15p"] = float(d["diem_day_thu_15p"]) if d["diem_day_thu_15p"] is not None else None
            d["diem_danh_gia_tb"] = float(d["diem_danh_gia_tb"] or 5.0)
            if d.get("ngay_ky_hop_dong"):
                d["ngay_ky_hop_dong"] = str(d["ngay_ky_hop_dong"])
        return ds
    except Exception as loi:
        print(f"[DAO-GiaSu] Lỗi lay_hieu_suat_gia_su: {loi}")
        return []
    finally:
        if con_tro:
            con_tro.close()
        ket_noi.close()


def cap_nhat_lich_ranh(ma_gia_su: str, thu: str, ma_ca: str, trang_thai: str = "san_sang") -> tuple[bool, str]:
    """Thêm hoặc cập nhật lịch khả dụng của gia sư."""
    ket_noi = lay_ket_noi()
    if not ket_noi:
        return False, "Không kết nối được CSDL."
    con_tro = None
    try:
        con_tro = ket_noi.cursor()
        con_tro.execute(
            """
            INSERT INTO lich_ranh_gia_su (ma_gia_su, thu_trong_tuan, ma_ca, trang_thai)
            VALUES (%s, %s, %s, %s)
            ON DUPLICATE KEY UPDATE trang_thai = VALUES(trang_thai)
            """,
            (ma_gia_su, thu, ma_ca, trang_thai)
        )
        ket_noi.commit()
        return True, f"Đã cập nhật lịch khả dụng: {thu} - {ma_ca} ({trang_thai})."
    except Exception as loi:
        ket_noi.rollback()
        return False, f"Lỗi cập nhật lịch rảnh: {loi}"
    finally:
        if con_tro:
            con_tro.close()
        ket_noi.close()


def phan_hoi_de_xuat_lop(ma_phan_cong: int, chap_nhan: bool, ly_do: str = "") -> tuple[bool, str]:
    """Gia sư đồng ý nhận lớp hoặc từ chối đề xuất (kiểm tra lớp, trùng phân công, trần số lớp, trùng lịch & thông báo Đào tạo)."""
    from datetime import date
    from server.dao.lop_hoc_dao import _gui_thong_bao_nhanh
    from server.dao.admin_dao import lay_cau_hinh_he_thong

    ket_noi = lay_ket_noi()
    if not ket_noi:
        return False, "Không kết nối được CSDL."
    con_tro = None
    try:
        con_tro = ket_noi.cursor(dictionary=True)
        con_tro.execute(
            """
            SELECT pc.ma_phan_cong, pc.ma_lop, pc.ma_gia_su, pc.trang_thai,
                   lh.ten_lop, lh.trang_thai AS trang_thai_lop,
                   gs.ho_ten_gia_su, gs.ma_nguoi_dung AS tk_gs
            FROM phan_cong_gia_su pc
            JOIN lop_hoc lh ON pc.ma_lop = lh.ma_lop
            JOIN ho_so_gia_su gs ON pc.ma_gia_su = gs.ma_gia_su
            WHERE pc.ma_phan_cong=%s
            """,
            (ma_phan_cong,),
        )
        pc = con_tro.fetchone()
        if not pc:
            return False, f"Không tìm thấy đề xuất #{ma_phan_cong}."
        if pc["trang_thai"] != "de_xuat_cho_xac_nhan":
            return False, f"Đề xuất #{ma_phan_cong} không còn ở trạng thái chờ xác nhận ({pc['trang_thai']})."

        if chap_nhan:
            if pc["trang_thai_lop"] in ("tam_dung", "ket_thuc"):
                return False, f"Lớp {pc['ma_lop']} đang '{pc['trang_thai_lop']}', không thể nhận lớp."

            con_tro.execute(
                "SELECT ma_gia_su FROM phan_cong_gia_su WHERE ma_lop=%s AND trang_thai='dang_phu_trach' AND ma_phan_cong<>%s LIMIT 1",
                (pc["ma_lop"], ma_phan_cong),
            )
            khac = con_tro.fetchone()
            if khac:
                return False, f"Lớp {pc['ma_lop']} đã có gia sư {khac['ma_gia_su']} nhận phụ trách trước."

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
                return False, f"Bạn đã nhận đủ giới hạn {so_lop_ht}/{toi_da_lop} lớp đang hoạt động."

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
                return False, f"Trùng lịch cố định với lớp {trung['ma_lop']} ({trung['thu_trong_tuan']} · {trung['ma_ca']})."

            con_tro.execute(
                "UPDATE phan_cong_gia_su SET trang_thai='dang_phu_trach', ngay_phan_cong_chinh_thuc=%s WHERE ma_phan_cong=%s",
                (date.today().isoformat(), ma_phan_cong)
            )
            tb = f"Bạn đã xác nhận nhận lớp {pc['ten_lop']} ({pc['ma_lop']}) — Đề xuất #{ma_phan_cong}."
            tieu_de_tb = f"Gia sư đồng ý nhận lớp — {pc['ma_lop']}"
            noi_dung_tb = f"Gia sư {pc['ho_ten_gia_su']} ({pc['ma_gia_su']}) đã đồng ý nhận phụ trách lớp {pc['ten_lop']} ({pc['ma_lop']})."
        else:
            ly_do_tu_choi = (ly_do or "Không phù hợp lịch").strip()
            con_tro.execute(
                "UPDATE phan_cong_gia_su SET trang_thai='gia_su_tu_choi', ly_do_tu_choi=%s WHERE ma_phan_cong=%s",
                (ly_do_tu_choi, ma_phan_cong)
            )
            tb = f"Đã từ chối đề xuất #{ma_phan_cong}."
            tieu_de_tb = f"Gia sư từ chối đề xuất lớp — {pc['ma_lop']}"
            noi_dung_tb = f"Gia sư {pc['ho_ten_gia_su']} ({pc['ma_gia_su']}) đã từ chối đề xuất lớp {pc['ten_lop']} ({pc['ma_lop']}). Lý do: {ly_do_tu_choi}."

        con_tro.execute("SELECT ma_nguoi_dung FROM tai_khoan_nguoi_dung WHERE vai_tro='dao_tao' AND trang_thai='hoat_dong'")
        ds_dt = [r["ma_nguoi_dung"] for r in con_tro.fetchall()]
        if ds_dt:
            _gui_thong_bao_nhanh(con_tro, pc.get("tk_gs"), ds_dt, tieu_de_tb, noi_dung_tb, loai="phan_cong")

        ket_noi.commit()
        return True, tb
    except Exception as loi:
        ket_noi.rollback()
        return False, f"Lỗi phản hồi đề xuất: {loi}"
    finally:
        if con_tro:
            con_tro.close()
        ket_noi.close()


def lay_diem_danh_buoi(ma_buoi_hoc: str) -> list[dict]:
    """Lấy danh sách học viên thuộc lớp của buổi học kèm trạng thái điểm danh (nếu đã điểm danh)."""
    ket_noi = lay_ket_noi()
    if not ket_noi:
        return []
    con_tro = None
    try:
        con_tro = ket_noi.cursor(dictionary=True)
        sql = """
            SELECT hv.ma_hoc_vien, hv.ho_ten_hoc_vien,
                   COALESCE(dd.co_mat, 'co_mat') AS co_mat,
                   dd.diem_kiem_tra, dd.thai_do_hoc_tap, dd.ghi_chu
            FROM buoi_hoc bh
            JOIN hoc_vien_trong_lop hvl ON bh.ma_lop = hvl.ma_lop AND hvl.trang_thai_hoc = 'dang_hoc'
            JOIN hoc_vien hv ON hvl.ma_hoc_vien = hv.ma_hoc_vien
            LEFT JOIN diem_danh_buoi_hoc dd ON dd.ma_buoi_hoc = bh.ma_buoi_hoc AND dd.ma_hoc_vien = hv.ma_hoc_vien
            WHERE bh.ma_buoi_hoc = %s
            ORDER BY hv.ho_ten_hoc_vien
        """
        con_tro.execute(sql, (ma_buoi_hoc,))
        ds = con_tro.fetchall()
        for d in ds:
            d["diem_kiem_tra"] = float(d["diem_kiem_tra"]) if d["diem_kiem_tra"] is not None else ""
        return ds
    except Exception as loi:
        print(f"[DAO-GiaSu] Lỗi lay_diem_danh_buoi: {loi}")
        return []
    finally:
        if con_tro:
            con_tro.close()
        ket_noi.close()


def luu_diem_danh_va_noi_dung(ma_buoi_hoc: str, noi_dung: str, btvn: str, ds_diem_danh: list[dict]) -> tuple[bool, str]:
    """Lưu nội dung bài dạy + bài tập về nhà và điểm danh từng học viên trong 1 Transaction."""
    ket_noi = lay_ket_noi()
    if not ket_noi:
        return False, "Không kết nối được CSDL."
    con_tro = None
    try:
        con_tro = ket_noi.cursor(dictionary=True)
        con_tro.execute(
            """
            SELECT bh.trang_thai, lh.ma_lop, lh.trang_thai AS trang_thai_lop
            FROM buoi_hoc bh
            JOIN lop_hoc lh ON bh.ma_lop = lh.ma_lop
            WHERE bh.ma_buoi_hoc = %s
            """,
            (ma_buoi_hoc,),
        )
        dong_tt = con_tro.fetchone()
        if not dong_tt:
            return False, f"Không tìm thấy buổi học {ma_buoi_hoc}."
        if dong_tt.get("trang_thai_lop") in ("tam_dung", "ket_thuc"):
            return False, f"Lớp {dong_tt['ma_lop']} đang ở trạng thái '{dong_tt['trang_thai_lop']}', không thể điểm danh hoàn thành."
        tt_ht = dong_tt.get("trang_thai")
        if tt_ht in ("nghi_co_phep", "nghi_khong_phep", "da_huy"):
            return False, f"Buổi {ma_buoi_hoc} đang ở trạng thái '{tt_ht}', không thể điểm danh hoàn thành. Hãy thao tác trên buổi dạy bù thay thế."
        con_tro.execute(
            "SELECT COUNT(*) AS cnt FROM hoc_vien_trong_lop WHERE ma_lop=%s AND trang_thai_hoc='dang_hoc'",
            (dong_tt["ma_lop"],),
        )
        if int((con_tro.fetchone() or {}).get("cnt") or 0) == 0 or not ds_diem_danh:
            return False, f"Lớp {dong_tt['ma_lop']} hiện chưa có học viên đang học để điểm danh hoàn thành buổi dạy."
        con_tro.execute(
            "UPDATE buoi_hoc SET noi_dung_bai_day=%s, bai_tap_ve_nha=%s, trang_thai='hoan_thanh' WHERE ma_buoi_hoc=%s",
            (noi_dung, btvn, ma_buoi_hoc)
        )
        for item in ds_diem_danh:
            diem = float(item["diem_kiem_tra"]) if item.get("diem_kiem_tra") not in (None, "") else None
            con_tro.execute(
                """
                INSERT INTO diem_danh_buoi_hoc (ma_buoi_hoc, ma_hoc_vien, co_mat, diem_kiem_tra, thai_do_hoc_tap, ghi_chu)
                VALUES (%s, %s, %s, %s, %s, %s)
                ON DUPLICATE KEY UPDATE
                    co_mat=VALUES(co_mat), diem_kiem_tra=VALUES(diem_kiem_tra),
                    thai_do_hoc_tap=VALUES(thai_do_hoc_tap), ghi_chu=VALUES(ghi_chu)
                """,
                (
                    ma_buoi_hoc, item["ma_hoc_vien"], item.get("co_mat", "co_mat"),
                    diem, item.get("thai_do_hoc_tap") or None, item.get("ghi_chu") or None
                )
            )
        ket_noi.commit()
        return True, f"Đã lưu sổ đầu bài & điểm danh buổi {ma_buoi_hoc}."
    except Exception as loi:
        ket_noi.rollback()
        return False, f"Lỗi lưu điểm danh: {loi}"
    finally:
        if con_tro:
            con_tro.close()
        ket_noi.close()


def lay_thu_lao_gia_su(ma_gia_su: str = None) -> list[dict]:
    """Lấy bảng lương & thù lao chi trả của gia sư."""
    ket_noi = lay_ket_noi()
    if not ket_noi:
        return []
    con_tro = None
    try:
        con_tro = ket_noi.cursor(dictionary=True)
        sql = """
            SELECT bl.*, gs.ho_ten_gia_su
            FROM bang_luong_gia_su bl
            JOIN ho_so_gia_su gs ON bl.ma_gia_su = gs.ma_gia_su
        """
        gia_tri = []
        if ma_gia_su:
            sql += " WHERE bl.ma_gia_su = %s"
            gia_tri.append(ma_gia_su)
        sql += " ORDER BY bl.thang_nam DESC"
        con_tro.execute(sql, gia_tri)
        ds = con_tro.fetchall()
        for d in ds:
            for k in ("tong_thu_lao", "tien_thuong", "tien_phat", "thuc_linh"):
                d[k] = float(d[k] or 0)
            for k in ("ngay_duyet", "ngay_thanh_toan"):
                if d.get(k):
                    d[k] = str(d[k])
        return ds
    except Exception as loi:
        print(f"[DAO-GiaSu] Lỗi lay_thu_lao_gia_su: {loi}")
        return []
    finally:
        if con_tro:
            con_tro.close()
        ket_noi.close()


def de_xuat_chuyen_mon(ma_gia_su: str, ma_mon: str, ma_khoi: str | None = None,
                       ma_tk_gui: str | None = None) -> tuple[bool, str]:
    """Gia sư đăng ký bổ sung môn/khối giảng dạy ở trạng thái chờ QLGS xác minh."""
    ma_mon = (ma_mon or "").strip()
    ma_khoi = (ma_khoi or "").strip() or None
    if not ma_mon:
        return False, "Vui lòng chọn môn học."
    ket_noi = lay_ket_noi()
    if not ket_noi:
        return False, "Không kết nối được CSDL."
    con_tro = None
    try:
        con_tro = ket_noi.cursor(dictionary=True)
        if ma_khoi:
            con_tro.execute(
                "SELECT ma_chuyen_mon, trang_thai_xac_minh FROM gia_su_mon_hoc WHERE ma_gia_su=%s AND ma_mon=%s AND ma_khoi=%s",
                (ma_gia_su, ma_mon, ma_khoi)
            )
        else:
            con_tro.execute(
                "SELECT ma_chuyen_mon, trang_thai_xac_minh FROM gia_su_mon_hoc WHERE ma_gia_su=%s AND ma_mon=%s AND ma_khoi IS NULL",
                (ma_gia_su, ma_mon)
            )
        ton_tai = con_tro.fetchone()
        if ton_tai:
            if ton_tai["trang_thai_xac_minh"] == "tu_choi":
                con_tro.execute(
                    "UPDATE gia_su_mon_hoc SET trang_thai_xac_minh='cho_xac_minh' WHERE ma_chuyen_mon=%s",
                    (ton_tai["ma_chuyen_mon"],)
                )
            else:
                return False, f"Chuyên môn {ma_mon} ({ma_khoi or 'Toàn cấp'}) đã tồn tại ({ton_tai['trang_thai_xac_minh']})."
        else:
            con_tro.execute(
                "INSERT INTO gia_su_mon_hoc (ma_gia_su, ma_mon, ma_khoi, trang_thai_xac_minh) VALUES (%s, %s, %s, 'cho_xac_minh')",
                (ma_gia_su, ma_mon, ma_khoi)
            )
        con_tro.execute("SELECT ma_nguoi_dung FROM tai_khoan_nguoi_dung WHERE vai_tro='qlgs' AND trang_thai='hoat_dong'")
        ds_qlgs = [r["ma_nguoi_dung"] for r in con_tro.fetchall()]
        from server.dao.lop_hoc_dao import _gui_thong_bao_nhanh
        _gui_thong_bao_nhanh(
            con_tro, ma_tk_gui, ds_qlgs,
            f"Gia sư đề xuất bổ sung chuyên môn — {ma_gia_su}",
            f"Gia sư {ma_gia_su} vừa gửi đề xuất bổ sung chuyên môn {ma_mon} ({ma_khoi or 'Toàn cấp'}) chờ QLGS xác minh."
        )
        ket_noi.commit()
        return True, f"Đã gửi đề xuất chuyên môn {ma_mon} ({ma_khoi or 'Toàn cấp'}) chờ QLGS xác minh."
    except Exception as loi:
        ket_noi.rollback()
        return False, f"Lỗi đề xuất chuyên môn: {loi}"
    finally:
        if con_tro:
            con_tro.close()
        ket_noi.close()


def _thu_muc_minh_chung() -> str:
    thu_muc = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "uploads", "minh_chung")
    os.makedirs(thu_muc, exist_ok=True)
    return thu_muc


def dang_tai_minh_chung(ma_gia_su: str, loai_minh_chung: str, ten_tep: str,
                        du_lieu_base64: str, ghi_chu: str = "",
                        ma_tk_gui: str | None = None,
                        gui_thong_bao: bool = True) -> tuple[bool, str]:
    """Lưu tệp / hình ảnh minh chứng (lưu tệp đĩa nếu lớn để tránh tràn gói MySQL 1MB) và gắn cờ chờ QLGS xác minh."""
    import base64
    import uuid
    ten_tep = os.path.basename((ten_tep or "").strip())
    if not ten_tep or not (du_lieu_base64 or "").strip():
        return False, "Vui lòng chọn tệp hoặc hình ảnh hợp lệ."
    try:
        raw = base64.b64decode(du_lieu_base64, validate=True)
    except Exception:
        return False, "Dữ liệu tệp tải lên không đúng định dạng base64."
    if len(raw) > 5_200_000:
        return False, "Kích thước tệp vượt quá giới hạn 5 MB."
    ext = os.path.splitext(ten_tep)[1].lower()
    if ext not in (".png", ".jpg", ".jpeg", ".bmp", ".webp", ".pdf", ".doc", ".docx", ".txt"):
        return False, f"Định dạng '{ext}' chưa hỗ trợ. Chỉ nhận ảnh (.png/.jpg/.webp/.bmp) hoặc tài liệu (.pdf/.doc/.docx/.txt)."
    if loai_minh_chung not in ("bo_sung_ho_so", "bang_cap", "cccd", "chung_chi_chuyen_mon", "khac"):
        loai_minh_chung = "bo_sung_ho_so"

    ket_noi = lay_ket_noi()
    if not ket_noi:
        return False, "Không kết nối được CSDL."
    con_tro = None
    ten_file_luu = None
    try:
        con_tro = ket_noi.cursor(dictionary=True)
        _dam_bao_cau_truc_minh_chung(con_tro)
        # Nếu base64 lớn (> 300 KB), lưu file vật lý trên Server để không bao giờ vướng max_allowed_packet (1 MB) của MySQL
        gia_tri_luu = du_lieu_base64
        if len(du_lieu_base64) > 300_000:
            ten_file_luu = f"{ma_gia_su}_{uuid.uuid4().hex[:10]}{ext}"
            duong_dan_luu = os.path.join(_thu_muc_minh_chung(), ten_file_luu)
            with open(duong_dan_luu, "wb") as f:
                f.write(raw)
            gia_tri_luu = f"FILE:{ten_file_luu}"

        con_tro.execute("SELECT trang_thai FROM ho_so_gia_su WHERE ma_gia_su=%s", (ma_gia_su,))
        dong_gs = con_tro.fetchone()
        la_chinh_thuc = bool(dong_gs and dong_gs.get("trang_thai") == "chinh_thuc")

        con_tro.execute(
            """
            INSERT INTO ho_so_gia_su_minh_chung
                (ma_gia_su, loai_minh_chung, ten_tep, dinh_dang, kich_thuoc_bytes, du_lieu_base64, ghi_chu, trang_thai_duyet)
            VALUES (%s, %s, %s, %s, %s, %s, %s, 'cho_xac_minh')
            """,
            (ma_gia_su, loai_minh_chung, ten_tep, ext, len(raw), gia_tri_luu, (ghi_chu or "").strip() or None)
        )
        # Chỉ đánh dấu 'chờ xác minh bổ sung' và bắn thông báo 'Minh chứng hồ sơ mới' cho Gia sư chính thức.
        # Ứng viên mới nộp CV/ảnh lúc ứng tuyển đã có thông báo ở mục 'Ứng viên gia sư'.
        if la_chinh_thuc:
            con_tro.execute(
                "UPDATE ho_so_gia_su SET trang_thai_bo_sung='cho_xac_minh', ghi_chu_bo_sung=NULL WHERE ma_gia_su=%s",
                (ma_gia_su,)
            )
            if gui_thong_bao:
                con_tro.execute("SELECT ma_nguoi_dung FROM tai_khoan_nguoi_dung WHERE vai_tro='qlgs' AND trang_thai='hoat_dong'")
                ds_qlgs = [r["ma_nguoi_dung"] for r in con_tro.fetchall()]
                from server.dao.lop_hoc_dao import _gui_thong_bao_nhanh
                _gui_thong_bao_nhanh(
                    con_tro, ma_tk_gui, ds_qlgs,
                    f"Minh chứng hồ sơ mới — {ma_gia_su}",
                    f"Gia sư {ma_gia_su} vừa tải lên tệp '{ten_tep}' ({loai_minh_chung}) chờ QLGS kiểm tra & xác nhận."
                )
        ket_noi.commit()
        return True, f"Đã tải lên minh chứng '{ten_tep}' thành công. Hồ sơ đã chuyển sang chờ QLGS xác nhận."
    except Exception as loi:
        try:
            ket_noi.rollback()
        except Exception:
            pass
        if ten_file_luu:
            try:
                os.remove(os.path.join(_thu_muc_minh_chung(), ten_file_luu))
            except OSError:
                pass
        return False, f"Lỗi tải lên minh chứng: {loi}"
    finally:
        try:
            if con_tro:
                con_tro.close()
        except Exception:
            pass
        try:
            ket_noi.close()
        except Exception:
            pass


def lay_minh_chung_gs(ma_gia_su: str = None, trang_thai_duyet: str = None) -> list[dict]:
    """Lấy danh sách metadata minh chứng đính kèm của gia sư (không tải nặng base64)."""
    ket_noi = lay_ket_noi()
    if not ket_noi:
        return []
    con_tro = None
    try:
        con_tro = ket_noi.cursor(dictionary=True)
        _dam_bao_cau_truc_minh_chung(con_tro)
        sql = """
            SELECT ma_minh_chung, ma_gia_su, loai_minh_chung, ten_tep, dinh_dang,
                   kich_thuoc_bytes, ghi_chu, trang_thai_duyet, ly_do_tu_choi, ngay_tai, ngay_duyet
            FROM ho_so_gia_su_minh_chung
            WHERE 1=1
        """
        gia_tri = []
        if ma_gia_su:
            sql += " AND ma_gia_su = %s"
            gia_tri.append(ma_gia_su)
        if trang_thai_duyet:
            sql += " AND trang_thai_duyet = %s"
            gia_tri.append(trang_thai_duyet)
        sql += " ORDER BY ma_minh_chung DESC"
        con_tro.execute(sql, gia_tri)
        ds = con_tro.fetchall()
        for d in ds:
            for k in ("ngay_tai", "ngay_duyet"):
                if d.get(k):
                    d[k] = str(d[k])
        return ds
    except Exception as loi:
        print(f"[DAO-GiaSu] Lỗi lay_minh_chung_gs: {loi}")
        return []
    finally:
        if con_tro:
            con_tro.close()
        ket_noi.close()


def lay_noi_dung_minh_chung(ma_minh_chung: int) -> dict | None:
    """Lấy toàn bộ nội dung base64 của 1 tệp minh chứng để client xem ảnh hoặc mở tệp."""
    import base64
    ket_noi = lay_ket_noi()
    if not ket_noi:
        return None
    con_tro = None
    try:
        con_tro = ket_noi.cursor(dictionary=True)
        _dam_bao_cau_truc_minh_chung(con_tro)
        con_tro.execute("SELECT * FROM ho_so_gia_su_minh_chung WHERE ma_minh_chung = %s", (ma_minh_chung,))
        d = con_tro.fetchone()
        if d:
            val = d.get("du_lieu_base64") or ""
            if val.startswith("FILE:"):
                ten_file = os.path.basename(val[5:].strip())
                duong_dan = os.path.join(_thu_muc_minh_chung(), ten_file)
                if os.path.isfile(duong_dan):
                    with open(duong_dan, "rb") as f:
                        d["du_lieu_base64"] = base64.b64encode(f.read()).decode("ascii")
                else:
                    d["tep_bi_thieu"] = True
                    d["du_lieu_base64"] = ""
                    d["loi_tep"] = (
                        f"Không tìm thấy tệp đính kèm '{ten_file}' trong thư mục lưu trữ của Server "
                        f"(hồ sơ ứng tuyển/minh chứng cũ bị thiếu tệp vật lý)."
                    )
            for k in ("ngay_tai", "ngay_duyet"):
                if d.get(k):
                    d[k] = str(d[k])
        return d
    except Exception as loi:
        print(f"[DAO-GiaSu] Lỗi lay_noi_dung_minh_chung: {loi}")
        return None
    finally:
        if con_tro:
            con_tro.close()
        ket_noi.close()


def xac_nhan_bo_sung_gs(ma_gia_su: str, chap_nhan: bool, ghi_chu: str = "",
                        ma_tk_gui: str | None = None) -> tuple[bool, str]:
    """QLGS xác nhận hoặc yêu cầu bổ sung lại đối với hồ sơ & minh chứng gia sư mới gửi."""
    ket_noi = lay_ket_noi()
    if not ket_noi:
        return False, "Không kết nối được CSDL."
    con_tro = None
    try:
        con_tro = ket_noi.cursor(dictionary=True)
        _dam_bao_cau_truc_minh_chung(con_tro)
        con_tro.execute("SELECT ma_nguoi_dung, ho_ten_gia_su, trang_thai FROM ho_so_gia_su WHERE ma_gia_su=%s", (ma_gia_su,))
        gs = con_tro.fetchone()
        if not gs:
            return False, f"Không tìm thấy gia sư {ma_gia_su}."
        gc = (ghi_chu or "").strip()
        if chap_nhan:
            tt_gs = "chinh_thuc" if gs["trang_thai"] == "tam_khoa" else gs["trang_thai"]
            con_tro.execute(
                "UPDATE ho_so_gia_su SET trang_thai=%s, trang_thai_bo_sung='da_xac_minh', ghi_chu_bo_sung=NULL WHERE ma_gia_su=%s",
                (tt_gs, ma_gia_su)
            )
            con_tro.execute(
                "UPDATE ho_so_gia_su_minh_chung SET trang_thai_duyet='da_xac_minh', ngay_duyet=NOW() "
                "WHERE ma_gia_su=%s AND trang_thai_duyet='cho_xac_minh'",
                (ma_gia_su,)
            )
            tb_noi_dung = f"Bộ phận QLGS đã kiểm tra & xác nhận hồ sơ bổ sung cùng minh chứng của bạn ({ma_gia_su})."
            if gc:
                tb_noi_dung += f" Ghi chú: {gc}"
            msg_ok = f"Đã xác nhận hồ sơ bổ sung & các tệp minh chứng của gia sư {gs['ho_ten_gia_su']} ({ma_gia_su})."
        else:
            if not gc:
                return False, "Vui lòng nhập lý do chưa đạt để gia sư bổ sung lại chính xác."
            con_tro.execute(
                "UPDATE ho_so_gia_su SET trang_thai_bo_sung='can_bo_sung', ghi_chu_bo_sung=%s WHERE ma_gia_su=%s",
                (gc, ma_gia_su)
            )
            con_tro.execute(
                "UPDATE ho_so_gia_su_minh_chung SET trang_thai_duyet='tu_choi', ly_do_tu_choi=%s, ngay_duyet=NOW() "
                "WHERE ma_gia_su=%s AND trang_thai_duyet='cho_xac_minh'",
                (gc, ma_gia_su)
            )
            tb_noi_dung = f"Bộ phận QLGS đề nghị bạn bổ sung lại hồ sơ/minh chứng ({ma_gia_su}). Lý do: {gc}"
            msg_ok = f"Đã gửi yêu cầu bổ sung lại cho gia sư {gs['ho_ten_gia_su']} ({ma_gia_su})."

        from server.dao.lop_hoc_dao import _gui_thong_bao_nhanh
        _gui_thong_bao_nhanh(
            con_tro, ma_tk_gui, [gs["ma_nguoi_dung"]],
            f"Kết quả kiểm tra hồ sơ bổ sung — {ma_gia_su}",
            tb_noi_dung
        )
        ket_noi.commit()
        return True, msg_ok
    except Exception as loi:
        ket_noi.rollback()
        return False, f"Lỗi xác nhận bổ sung: {loi}"
    finally:
        if con_tro:
            con_tro.close()
        ket_noi.close()


