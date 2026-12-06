# =============================================================================
# DAO: QUẢN TRỊ HỆ THỐNG (ADMIN) - SERVER/DAO/ADMIN_DAO.PY
# Mô tả: Truy vấn MySQL cho Tài khoản, Vai trò, Nhật ký hệ thống và Cấu hình.
# =============================================================================

import copy
import hashlib
import json
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from common.cau_hinh import DS_VAI_TRO_MA_TRAN, MA_TRAN_PHAN_QUYEN_MAC_DINH, tom_tat_pham_vi_tu_ma_tran
from server.utils.ket_noi_csdl import lay_ket_noi
from server.dao.danh_muc_dao import sinh_ma_tu_dong

_DUONG_DAN_CAU_HINH = os.path.join(os.path.dirname(__file__), "..", "cau_hinh_he_thong.json")
_CAU_HINH_MAC_DINH = {
    "ten_trung_tam": "Trung Tâm Gia Sư Việt Trì",
    "thoi_luong_buoi_chuan_phut": 90,
    "han_dong_hoc_phi_ngay": 10,
    "so_lop_toi_da_moi_gia_su": 5,
    "trong_so_diem_danh_gia": 60,
    "trong_so_kinh_nghiem": 40,
    "phan_quyen_vai_tro": {
        "admin": "Toàn quyền quản trị hệ thống, tài khoản, phân quyền, nhật ký, cấu hình",
        "giam_doc": "Dashboard điều hành, thống kê 8 biểu đồ, phê duyệt bảng lương",
        "cskh": "Tiếp nhận nhu cầu học, tư vấn, xác nhận đăng ký nhập học",
        "dao_tao": "Quản lý học viên, khối/môn, lớp học, lịch học, buổi học, phân công GS",
        "qlgs": "Tuyển dụng ứng viên, quản lý hồ sơ, chuyên môn và hiệu suất gia sư",
        "ke_toan": "Quản lý mức học phí, thu tiền/phiếu thu, công nợ, tính và chi trả thù lao GS",
        "gia_su": "Hồ sơ & lịch khả dụng, phản hồi đề xuất lớp, điểm danh & sổ đầu bài, xem thù lao",
        "phu_huynh": "Theo dõi lớp học, thời khóa biểu, điểm danh, học phí/công nợ và thông báo",
        "hoc_vien": "Xem lớp học, thời khóa biểu, kết quả điểm danh và thông báo"
    },
    "ma_tran_phan_quyen": MA_TRAN_PHAN_QUYEN_MAC_DINH,
}


def lay_danh_sach_tai_khoan() -> list[dict]:
    """Lấy danh sách tất cả tài khoản người dùng."""
    ket_noi = lay_ket_noi()
    if not ket_noi:
        return []
    con_tro = None
    try:
        con_tro = ket_noi.cursor(dictionary=True)
        con_tro.execute(
            "SELECT ma_nguoi_dung, ten_dang_nhap, vai_tro, trang_thai, ngay_tao "
            "FROM tai_khoan_nguoi_dung ORDER BY ngay_tao DESC"
        )
        ds = con_tro.fetchall()
        for d in ds:
            if d.get("ngay_tao"):
                d["ngay_tao"] = str(d["ngay_tao"])
        return ds
    except Exception as loi:
        print(f"[DAO-Admin] Lỗi lay_danh_sach_tai_khoan: {loi}")
        return []
    finally:
        if con_tro:
            con_tro.close()
        ket_noi.close()


NHAN_VIEN_ROLE_MAP = {
    "admin": ("ADM", "quan_tri_he_thong", "Quản trị hệ thống"),
    "giam_doc": ("GD", "ban_giam_doc", "Giám đốc điều hành"),
    "cskh": ("NV", "tuyen_sinh_cskh", "Chuyên viên CSKH"),
    "dao_tao": ("NV", "phong_dao_tao", "Cán bộ Phòng Đào tạo"),
    "qlgs": ("NV", "tuyen_dung_qlgs", "Chuyên viên QLGS"),
    "ke_toan": ("NV", "ke_toan_tai_chinh", "Kế toán - Tài chính"),
}


def tao_tai_khoan(ten_dn: str, mat_khau_ro: str, vai_tro: str, trang_thai: str = "hoat_dong",
                  ho_ten: str = "", so_dien_thoai: str = "") -> tuple[bool, str]:
    """Tạo tài khoản người dùng mới (tự sinh hồ sơ nhan_vien nếu thuộc vai trò nhân sự nội bộ)."""
    from datetime import date
    ma_tk = sinh_ma_tu_dong("tai_khoan_nguoi_dung", "ma_nguoi_dung", "USR", 3)
    mk_hash = hashlib.sha256(mat_khau_ro.encode("utf-8")).hexdigest()
    ket_noi = lay_ket_noi()
    if not ket_noi:
        return False, "Không kết nối được CSDL."
    con_tro = None
    try:
        con_tro = ket_noi.cursor()
        con_tro.execute("SELECT 1 FROM tai_khoan_nguoi_dung WHERE ten_dang_nhap=%s", (ten_dn,))
        if con_tro.fetchone():
            return False, f"Tên đăng nhập '{ten_dn}' đã tồn tại."
        con_tro.execute(
            "INSERT INTO tai_khoan_nguoi_dung (ma_nguoi_dung, ten_dang_nhap, mat_khau_hash, vai_tro, trang_thai) VALUES (%s,%s,%s,%s,%s)",
            (ma_tk, ten_dn, mk_hash, vai_tro, trang_thai)
        )
        bo_sung = ""
        if vai_tro in NHAN_VIEN_ROLE_MAP:
            tien_to, phong_ban, chuc_vu = NHAN_VIEN_ROLE_MAP[vai_tro]
            con_tro.execute(
                "SELECT ma_nhan_vien FROM nhan_vien WHERE ma_nhan_vien LIKE %s",
                (f"{tien_to}%",),
            )
            max_nv = 0
            for (ma_cur,) in con_tro.fetchall():
                so = str(ma_cur or "")[len(tien_to):]
                if so.isdigit():
                    max_nv = max(max_nv, int(so))
            so_nv = max_nv + 1
            ma_nv = f"{tien_to}{so_nv:03d}"
            while True:
                con_tro.execute("SELECT 1 FROM nhan_vien WHERE ma_nhan_vien=%s", (ma_nv,))
                if not con_tro.fetchone():
                    break
                so_nv += 1
                ma_nv = f"{tien_to}{so_nv:03d}"
            ten_nv = (ho_ten or "").strip() or ten_dn
            sdt_nv = (so_dien_thoai or "").strip() or "0900000000"
            cccd_nv = f"0250{ma_tk[-8:]}"[:12]
            con_tro.execute(
                """
                INSERT INTO nhan_vien
                    (ma_nhan_vien, ma_tai_khoan, ho_ten, phong_ban, chuc_vu, so_dien_thoai, cccd, ngay_vao_lam, trang_thai)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, 'dang_lam_viec')
                """,
                (ma_nv, ma_tk, ten_nv, phong_ban, chuc_vu, sdt_nv, cccd_nv, date.today().isoformat()),
            )
            bo_sung = f" (kèm hồ sơ nhân viên {ma_nv})"
        ket_noi.commit()
        return True, f"Tạo tài khoản '{ten_dn}' ({ma_tk}){bo_sung} thành công."
    except Exception as loi:
        ket_noi.rollback()
        return False, f"Lỗi tạo tài khoản: {loi}"
    finally:
        if con_tro:
            con_tro.close()
        ket_noi.close()


def cap_nhat_tai_khoan(ma_nguoi_dung: str, vai_tro: str = None, trang_thai: str = None) -> tuple[bool, str]:
    """Cập nhật vai trò hoặc khóa/mở khóa tài khoản."""
    ket_noi = lay_ket_noi()
    if not ket_noi:
        return False, "Không kết nối được CSDL."
    con_tro = None
    try:
        con_tro = ket_noi.cursor()
        if vai_tro and trang_thai:
            con_tro.execute(
                "UPDATE tai_khoan_nguoi_dung SET vai_tro=%s, trang_thai=%s WHERE ma_nguoi_dung=%s",
                (vai_tro, trang_thai, ma_nguoi_dung)
            )
        elif trang_thai:
            con_tro.execute(
                "UPDATE tai_khoan_nguoi_dung SET trang_thai=%s WHERE ma_nguoi_dung=%s",
                (trang_thai, ma_nguoi_dung)
            )
        ket_noi.commit()
        return (con_tro.rowcount > 0), f"Cập nhật tài khoản {ma_nguoi_dung} thành công."
    except Exception as loi:
        ket_noi.rollback()
        return False, f"Lỗi cập nhật tài khoản: {loi}"
    finally:
        if con_tro:
            con_tro.close()
        ket_noi.close()


def dat_lai_mat_khau(ma_nguoi_dung: str, mat_khau_moi: str) -> tuple[bool, str]:
    """Đặt lại mật khẩu mới cho tài khoản."""
    mk_hash = hashlib.sha256(mat_khau_moi.encode("utf-8")).hexdigest()
    ket_noi = lay_ket_noi()
    if not ket_noi:
        return False, "Không kết nối được CSDL."
    con_tro = None
    try:
        con_tro = ket_noi.cursor()
        con_tro.execute(
            "UPDATE tai_khoan_nguoi_dung SET mat_khau_hash=%s WHERE ma_nguoi_dung=%s",
            (mk_hash, ma_nguoi_dung)
        )
        ket_noi.commit()
        return (con_tro.rowcount > 0), f"Đã đặt lại mật khẩu cho {ma_nguoi_dung}."
    except Exception as loi:
        ket_noi.rollback()
        return False, f"Lỗi đặt lại mật khẩu: {loi}"
    finally:
        if con_tro:
            con_tro.close()
        ket_noi.close()


def lay_thong_ke_vai_tro() -> list[dict]:
    """Thống kê số lượng tài khoản theo từng vai trò."""
    ket_noi = lay_ket_noi()
    if not ket_noi:
        return []
    con_tro = None
    try:
        con_tro = ket_noi.cursor(dictionary=True)
        con_tro.execute("SELECT vai_tro, COUNT(*) AS so_luong FROM tai_khoan_nguoi_dung GROUP BY vai_tro")
        dem = {r["vai_tro"]: int(r["so_luong"]) for r in con_tro.fetchall()}
        cau_hinh = lay_cau_hinh_he_thong()
        ma_tran = cau_hinh.get("ma_tran_phan_quyen") or {}
        return [
            {
                "vai_tro": vt,
                "so_tai_khoan": dem.get(vt, 0),
                "quyen_han": tom_tat_pham_vi_tu_ma_tran(ma_tran, vt),
            }
            for vt, _ten in DS_VAI_TRO_MA_TRAN
        ]
    except Exception as loi:
        print(f"[DAO-Admin] Lỗi lay_thong_ke_vai_tro: {loi}")
        return []
    finally:
        if con_tro:
            con_tro.close()
        ket_noi.close()


def lay_nhat_ky_he_thong(gioi_han: int = 100) -> list[dict]:
    """Lấy danh sách nhật ký thao tác hệ thống."""
    ket_noi = lay_ket_noi()
    if not ket_noi:
        return []
    con_tro = None
    try:
        con_tro = ket_noi.cursor(dictionary=True)
        con_tro.execute("SELECT * FROM nhat_ky_he_thong ORDER BY thoi_gian DESC LIMIT %s", (gioi_han,))
        ds = con_tro.fetchall()
        for d in ds:
            if d.get("thoi_gian"):
                d["thoi_gian"] = str(d["thoi_gian"])
        return ds
    except Exception as loi:
        print(f"[DAO-Admin] Lỗi lay_nhat_ky_he_thong: {loi}")
        return []
    finally:
        if con_tro:
            con_tro.close()
        ket_noi.close()


def ghi_nhat_ky(ma_tai_khoan: str, dia_chi_ip: str, hanh_dong: str, ma_trang_thai: int, noi_dung: str):
    """Ghi 1 dòng audit log vào bảng nhat_ky_he_thong."""
    ket_noi = lay_ket_noi()
    if not ket_noi:
        return
    con_tro = None
    try:
        con_tro = ket_noi.cursor()
        con_tro.execute(
            """
            INSERT INTO nhat_ky_he_thong (ma_tai_khoan, dia_chi_ip, giao_thuc, hanh_dong, ung_dung_client, ma_phan_hoi, noi_dung_thao_tac)
            VALUES (%s, %s, 'TCP/JSON', %s, 'Desktop Client Tkinter TCP/IP', %s, %s)
            """,
            (ma_tai_khoan or None, dia_chi_ip, hanh_dong, ma_trang_thai, noi_dung[:250])
        )
        ket_noi.commit()
    except Exception:
        pass
    finally:
        if con_tro:
            con_tro.close()
        ket_noi.close()


def lay_cau_hinh_he_thong() -> dict:
    """Đọc cấu hình tham số chung & hỗ trợ phân công (luôn bổ sung khóa mặc định nếu thiếu)."""
    ket_qua = copy.deepcopy(_CAU_HINH_MAC_DINH)
    if os.path.exists(_DUONG_DAN_CAU_HINH):
        try:
            with open(_DUONG_DAN_CAU_HINH, "r", encoding="utf-8") as f:
                du_lieu_tep = json.load(f) or {}
            for k, v in du_lieu_tep.items():
                if k in ("phan_quyen_vai_tro", "ma_tran_phan_quyen") and isinstance(v, dict):
                    ket_qua[k].update(v)
                else:
                    ket_qua[k] = v
        except Exception:
            pass
    return ket_qua


def luu_cau_hinh_he_thong(du_lieu: dict) -> tuple[bool, str]:
    """Lưu cấu hình hệ thống."""
    hien_tai = lay_cau_hinh_he_thong()
    hien_tai.update(du_lieu)
    if "ma_tran_phan_quyen" in du_lieu and isinstance(hien_tai.get("ma_tran_phan_quyen"), dict):
        mt = hien_tai["ma_tran_phan_quyen"]
        hien_tai["phan_quyen_vai_tro"] = {
            vt: tom_tat_pham_vi_tu_ma_tran(mt, vt)
            for vt, _ten in DS_VAI_TRO_MA_TRAN
        }
    try:
        with open(_DUONG_DAN_CAU_HINH, "w", encoding="utf-8") as f:
            json.dump(hien_tai, f, ensure_ascii=False, indent=2)
        return True, "Lưu cấu hình hệ thống thành công."
    except Exception as loi:
        return False, f"Lỗi lưu cấu hình: {loi}"

