# =============================================================================
# HANDLER: CỔNG THÔNG TIN TRUNG TÂM - SERVER/CONTROLLERS/PHAN_HE/CONG_THONG_TIN_HANDLER.PY
# Mô tả: Xử lý các yêu cầu công khai trước đăng nhập (và cho Phụ huynh tra cứu):
#   1. Lấy thông tin Trung tâm, Môn học, Khối/học phí, Lớp đang tuyển sinh
#   2. Phụ huynh gửi nhu cầu học trực tuyến (tạo/tái sử dụng PH + Nhu cầu + TB CSKH)
#   3. Gia sư nộp hồ sơ ứng tuyển trực tuyến (tạo TK + Hồ sơ UV + CM + Minh chứng + TB QLGS)
# =============================================================================

import base64
import hashlib
import os
import re
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", ".."))
from common import giao_thuc as GT
from server.dao import danh_muc_dao, gia_su_dao, nhu_cau_dao, phu_huynh_dao
from server.dao.lop_hoc_dao import _gui_thong_bao_nhanh
from server.models.nhu_cau import NhuCauTuyenSinh
from server.models.phu_huynh import PhuHuynh
from server.utils.ket_noi_csdl import lay_ket_noi

TEN_THU_VIEN = {
    "2": "Thứ 2",
    "3": "Thứ 3",
    "4": "Thứ 4",
    "5": "Thứ 5",
    "6": "Thứ 6",
    "7": "Thứ 7",
    "CN": "Chủ nhật",
    "thu_2": "Thứ 2",
    "thu_3": "Thứ 3",
    "thu_4": "Thứ 4",
    "thu_5": "Thứ 5",
    "thu_6": "Thứ 6",
    "thu_7": "Thứ 7",
    "chu_nhat": "Chủ nhật",
}


def _dinh_dang_sdt(sdt_raw: str) -> str:
    return re.sub(r"\D+", "", (sdt_raw or "").strip())


def lay_cong_thong_tin_tt(du_lieu: dict = None) -> dict:
    """Trả về thông tin tổng hợp cho Cổng Trung tâm (Môn học, Khối & Học phí, Lớp tuyển sinh, Thống kê)."""
    ds_mon = danh_muc_dao.lay_danh_sach_mon(bao_gom_tam_ngung=False)
    ds_khoi = danh_muc_dao.lay_danh_sach_khoi(bao_gom_tam_ngung=False)
    ds_lop = []
    thong_ke = {
        "so_mon": len(ds_mon),
        "so_khoi": len(ds_khoi),
        "so_lop_tuyen_sinh": 0,
        "so_gia_su": 0,
        "so_hoc_vien": 0,
    }

    ket_noi = lay_ket_noi()
    if ket_noi:
        con_tro = None
        try:
            con_tro = ket_noi.cursor(dictionary=True)
            from server.dao.lop_hoc_dao import _dam_bao_cot_ke_hoach_lop
            from server.models.lop_hoc import LopHoc
            _dam_bao_cot_ke_hoach_lop(con_tro)
            con_tro.execute(
                """
                SELECT
                    lh.ma_lop, lh.ten_lop, lh.ma_mon, mh.ten_mon,
                    lh.ma_khoi, kc.ten_khoi, lh.si_so_toi_da,
                    COALESCE(lh.hinh_thuc_hoc, 'tai_trung_tam') AS hinh_thuc_hoc,
                    lh.don_gia_buoi, lh.ngay_khai_giang, lh.trang_thai,
                    COALESCE(hv.si_so_hien_tai, 0) AS si_so_hien_tai,
                    gs.ho_ten_gia_su AS ho_ten_gia_su
                FROM lop_hoc lh
                JOIN mon_hoc mh ON lh.ma_mon = mh.ma_mon
                JOIN khoi_cap_do kc ON lh.ma_khoi = kc.ma_khoi
                LEFT JOIN (
                    SELECT ma_lop, COUNT(*) AS si_so_hien_tai
                    FROM hoc_vien_trong_lop
                    WHERE trang_thai_hoc = 'dang_hoc'
                    GROUP BY ma_lop
                ) hv ON lh.ma_lop = hv.ma_lop
                LEFT JOIN phan_cong_gia_su pc
                    ON lh.ma_lop = pc.ma_lop AND pc.trang_thai = 'dang_phu_trach'
                LEFT JOIN ho_so_gia_su gs ON pc.ma_gia_su = gs.ma_gia_su
                WHERE lh.trang_thai IN ('cho_mo_lop', 'dang_hoc')
                  AND COALESCE(hv.si_so_hien_tai, 0) < lh.si_so_toi_da
                ORDER BY
                    CASE WHEN lh.trang_thai = 'cho_mo_lop' THEN 0 ELSE 1 END,
                    lh.ngay_tao DESC
                """
            )
            cac_lop = con_tro.fetchall()

            # Lấy lịch học cố định từng lớp
            con_tro.execute(
                """
                SELECT lc.ma_lop, lc.thu_trong_tuan, ch.ten_ca,
                       TIME_FORMAT(ch.gio_bat_dau, '%H:%i') AS gio_bd,
                       TIME_FORMAT(ch.gio_ket_thuc, '%H:%i') AS gio_kt,
                       ph.ten_phong
                FROM lich_lop_hoc lc
                LEFT JOIN ca_hoc ch ON lc.ma_ca = ch.ma_ca
                LEFT JOIN phong_hoc ph ON lc.ma_phong = ph.ma_phong
                ORDER BY FIELD(lc.thu_trong_tuan,'thu_2','thu_3','thu_4','thu_5','thu_6','thu_7','chu_nhat'), lc.ma_ca
                """
            )
            lich_theo_lop = {}
            for r in con_tro.fetchall():
                thu = TEN_THU_VIEN.get(str(r.get("thu_trong_tuan") or ""), f"Thứ {r.get('thu_trong_tuan')}")
                ca = r.get("ten_ca") or ""
                gio = f"{r.get('gio_bd')}-{r.get('gio_kt')}" if r.get("gio_bd") and r.get("gio_kt") else ""
                phong = f" • {r['ten_phong']}" if r.get("ten_phong") else ""
                mo_ta = f"{thu} ({gio or ca}{phong})"
                lich_theo_lop.setdefault(r["ma_lop"], []).append(mo_ta)

            for lop in cac_lop:
                lop["don_gia_buoi"] = float(lop.get("don_gia_buoi") or 0)
                lop["si_so_hien_tai"] = int(lop.get("si_so_hien_tai") or 0)
                lop["si_so_toi_da"] = int(lop.get("si_so_toi_da") or 0)
                lop["con_cho"] = max(0, lop["si_so_toi_da"] - lop["si_so_hien_tai"])
                lop["ten_hinh_thuc"] = LopHoc.HINH_THUC.get(lop.get("hinh_thuc_hoc"), lop.get("hinh_thuc_hoc") or "Tại Trung Tâm")
                lop["ngay_khai_giang"] = str(lop["ngay_khai_giang"]) if lop.get("ngay_khai_giang") else "Đang sắp lịch"
                lop["ten_trang_thai"] = "Sắp khai giảng" if lop.get("trang_thai") == "cho_mo_lop" else "Đang học (nhận thêm)"
                lop["lich_hoc"] = " | ".join(lich_theo_lop.get(lop["ma_lop"], [])) or "Linh hoạt theo sắp xếp"
                lop["ho_ten_gia_su"] = lop.get("ho_ten_gia_su") or "Đang phân công"
                ds_lop.append(lop)

            con_tro.execute("SELECT COUNT(*) AS cnt FROM ho_so_gia_su WHERE trang_thai = 'chinh_thuc'")
            thong_ke["so_gia_su"] = int((con_tro.fetchone() or {}).get("cnt") or 0)
            con_tro.execute("SELECT COUNT(*) AS cnt FROM hoc_vien WHERE trang_thai = 'dang_hoc'")
            thong_ke["so_hoc_vien"] = int((con_tro.fetchone() or {}).get("cnt") or 0)
            thong_ke["so_lop_tuyen_sinh"] = len(ds_lop)
        except Exception as loi:
            print(f"[CongThongTin] Lỗi truy vấn dữ liệu cổng công khai: {loi}")
        finally:
            if con_tro:
                con_tro.close()
            ket_noi.close()

    trung_tam = {
        "ten_trung_tam": "Trung Tâm Gia Sư Việt Trì",
        "khau_hieu": "Đồng hành tri thức — Khơi nguồn tư duy & bứt phá điểm số",
        "dia_chi": "Số 188 Đại lộ Hùng Vương, P. Tiên Cát, TP. Việt Trì, Phú Thọ",
        "hotline": "0210 388 8999 — 0988 686 888",
        "email": "tuyensinh@giasuvietri.vn",
        "gio_lam_viec": "Thứ 2 – Chủ nhật: 07:30 – 21:00",
        "mo_ta_tuyen_sinh": (
            "Tuyển sinh liên tục các lớp Tiểu học, THCS, THPT, Ôn thi vào lớp 10 và Luyện thi THPT Quốc Gia. "
            "Hỗ trợ 1 kèm 1 tại trung tâm, nhóm nhỏ tinh gọn tối đa 6-10 học viên hoặc học trực tuyến linh hoạt."
        ),
        "mo_ta_tuyen_gia_su": (
            "Chiêu mộ Sinh viên giỏi, Cử nhân Sư phạm, Thạc sĩ và Giáo viên đứng lớp tại khu vực Việt Trì — Phú Thọ. "
            "Mức thù lao hấp dẫn từ 120.000đ – 250.000đ/buổi (tùy khối & sĩ số), thanh toán minh bạch định kỳ hàng tháng."
        ),
    }

    return GT.tao_goi_phan_hoi(
        GT.MA_THANH_CONG,
        "Tải thông tin Cổng Trung tâm thành công.",
        du_lieu={
            "trung_tam": trung_tam,
            "thong_ke": thong_ke,
            "mon_hoc": ds_mon,
            "khoi_cap_do": ds_khoi,
            "lop_tuyen_sinh": ds_lop,
        },
    )


def cong_khai_gui_nhu_cau(du_lieu: dict) -> dict:
    """Phụ huynh gửi nhu cầu học trực tuyến từ Cổng Trung tâm."""
    ho_ten_ph = (du_lieu.get("ho_ten_phu_huynh") or "").strip()
    sdt = _dinh_dang_sdt(du_lieu.get("so_dien_thoai") or "")
    email = (du_lieu.get("email") or "").strip() or None
    dia_chi = (du_lieu.get("dia_chi") or "").strip() or None
    ten_hv = (du_lieu.get("ten_hoc_vien_du_tuyen") or "").strip()
    ma_khoi = (du_lieu.get("ma_khoi") or "").strip()
    ma_mon = (du_lieu.get("ma_mon") or "").strip()
    hinh_thuc = (du_lieu.get("hinh_thuc_hoc") or "tai_trung_tam").strip()
    khung_gio = (du_lieu.get("khung_gio_mong_muon") or "").strip() or None
    muc_tieu = (du_lieu.get("muc_tieu_hoc_tap") or "").strip()
    ma_lop_qt = (du_lieu.get("ma_lop_quan_tam") or "").strip()

    if not ho_ten_ph or not sdt or not ten_hv or not ma_khoi or not ma_mon:
        return GT.tao_goi_phan_hoi(
            GT.MA_LOI_YEU_CAU,
            "Vui lòng nhập đầy đủ: Họ tên phụ huynh, Số điện thoại, Tên học viên, Khối lớp và Môn học.",
        )
    if len(sdt) < 9 or len(sdt) > 12:
        return GT.tao_goi_phan_hoi(GT.MA_LOI_YEU_CAU, "Số điện thoại không hợp lệ (cần từ 9 đến 12 chữ số).")
    if hinh_thuc == "nhom_nho" or hinh_thuc not in ("1_kem_1", "online", "tai_trung_tam"):
        hinh_thuc = "tai_trung_tam"

    try:
        so_buoi = int(du_lieu.get("so_buoi_tuan") or 2)
        if so_buoi < 1 or so_buoi > 7:
            return GT.tao_goi_phan_hoi(GT.MA_LOI_YEU_CAU, "Số buổi/tuần phải từ 1 đến 7.")
    except (TypeError, ValueError):
        return GT.tao_goi_phan_hoi(GT.MA_LOI_YEU_CAU, "Số buổi/tuần không hợp lệ.")

    hoc_phi_raw = (str(du_lieu.get("hoc_phi_du_kien") or "").strip().replace(",", "").replace(".", ""))
    hoc_phi_du_kien = None
    if hoc_phi_raw:
        try:
            hoc_phi_du_kien = float(hoc_phi_raw)
        except ValueError:
            return GT.tao_goi_phan_hoi(GT.MA_LOI_YEU_CAU, "Học phí dự kiến phải là số hợp lệ.")

    if ma_lop_qt and f"[Quan tâm lớp {ma_lop_qt}]" not in muc_tieu:
        muc_tieu = f"[Quan tâm lớp {ma_lop_qt}] {muc_tieu}".strip()

    ket_noi = lay_ket_noi()
    if not ket_noi:
        return GT.tao_goi_phan_hoi(GT.MA_LOI_MAY_CHU, "Không kết nối được cơ sở dữ liệu.")

    con_tro = None
    try:
        con_tro = ket_noi.cursor(dictionary=True)
        danh_muc_dao.dam_bao_cot_tai_khoan_nullable(con_tro)

        # Kiểm tra khối & môn tồn tại
        con_tro.execute("SELECT don_gia_chuan_buoi FROM khoi_cap_do WHERE ma_khoi = %s", (ma_khoi,))
        row_khoi = con_tro.fetchone()
        if not row_khoi:
            return GT.tao_goi_phan_hoi(GT.MA_LOI_YEU_CAU, f"Khối lớp '{ma_khoi}' không tồn tại.")
        con_tro.execute("SELECT ten_mon FROM mon_hoc WHERE ma_mon = %s", (ma_mon,))
        row_mon = con_tro.fetchone()
        if not row_mon:
            return GT.tao_goi_phan_hoi(GT.MA_LOI_YEU_CAU, f"Môn học '{ma_mon}' không tồn tại.")

        if hoc_phi_du_kien is None:
            hoc_phi_du_kien = float(row_khoi.get("don_gia_chuan_buoi") or 0)

        # Tìm hoặc tạo hồ sơ liên hệ phụ huynh (KHÔNG tự tạo tài khoản lúc mới gửi nhu cầu)
        ma_ph = (du_lieu.get("ma_phu_huynh") or "").strip() or None
        ten_dn = None

        if ma_ph:
            con_tro.execute(
                "SELECT ph.ma_phu_huynh, tk.ten_dang_nhap FROM phu_huynh ph "
                "LEFT JOIN tai_khoan_nguoi_dung tk ON ph.ma_nguoi_dung = tk.ma_nguoi_dung "
                "WHERE ph.ma_phu_huynh = %s LIMIT 1",
                (ma_ph,),
            )
            r_ph = con_tro.fetchone()
            if r_ph:
                ten_dn = r_ph.get("ten_dang_nhap")
            else:
                ma_ph = None

        if not ma_ph:
            con_tro.execute(
                "SELECT ph.ma_phu_huynh, tk.ten_dang_nhap FROM phu_huynh ph "
                "LEFT JOIN tai_khoan_nguoi_dung tk ON ph.ma_nguoi_dung = tk.ma_nguoi_dung "
                "WHERE ph.so_dien_thoai = %s LIMIT 1",
                (sdt,),
            )
            r_ph = con_tro.fetchone()
            if r_ph:
                ma_ph = r_ph["ma_phu_huynh"]
                ten_dn = r_ph.get("ten_dang_nhap")

        if not ma_ph:
            ma_ph = danh_muc_dao.sinh_ma_tu_dong("phu_huynh", "ma_phu_huynh", "PH", 3)
            con_tro.execute(
                "INSERT INTO phu_huynh (ma_phu_huynh, ma_nguoi_dung, ho_ten_phu_huynh, so_dien_thoai, email, dia_chi) "
                "VALUES (%s, NULL, %s, %s, %s, %s)",
                (ma_ph, ho_ten_ph, sdt, email, dia_chi),
            )

        ma_nc = danh_muc_dao.sinh_ma_tu_dong("nhu_cau_tuyen_sinh", "ma_nhu_cau", "NC", 3)
        con_tro.execute(
            """
            INSERT INTO nhu_cau_tuyen_sinh
                (ma_nhu_cau, ma_phu_huynh, ten_hoc_vien_du_tuyen, ma_khoi, ma_mon,
                 muc_tieu_hoc_tap, hinh_thuc_hoc, so_buoi_tuan, khung_gio_mong_muon,
                 hoc_phi_du_kien, kenh_tiep_nhan, ma_nhan_vien_cskh, trang_thai)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, 'cong_online', NULL, 'moi_tiep_nhan')
            """,
            (
                ma_nc, ma_ph, ten_hv, ma_khoi, ma_mon,
                muc_tieu[:255] if muc_tieu else None,
                hinh_thuc, so_buoi, khung_gio, hoc_phi_du_kien,
            ),
        )

        # Thông báo tới tất cả CSKH đang hoạt động
        con_tro.execute(
            "SELECT ma_nguoi_dung FROM tai_khoan_nguoi_dung WHERE vai_tro = 'cskh' AND trang_thai = 'hoat_dong'"
        )
        ds_cskh = [r["ma_nguoi_dung"] for r in con_tro.fetchall()]
        if ds_cskh:
            _gui_thong_bao_nhanh(
                con_tro,
                None,
                ds_cskh,
                f"Nhu cầu học trực tuyến mới — {ma_nc}",
                (
                    f"Phụ huynh {ho_ten_ph} (SĐT: {sdt}) vừa gửi nhu cầu học cho học viên '{ten_hv}' "
                    f"môn {row_mon['ten_mon']} ({ma_khoi}, {so_buoi} buổi/tuần). CSKH vui lòng liên hệ tư vấn."
                ),
                loai="chung",
            )

        ket_noi.commit()
        return GT.tao_goi_phan_hoi(
            GT.MA_TAO_MOI,
            f"Gửi nhu cầu học thành công! Mã hồ sơ: {ma_nc}. Bộ phận CSKH sẽ liên hệ tư vấn qua số {sdt}.",
            du_lieu={
                "ma_nhu_cau": ma_nc,
                "ma_phu_huynh": ma_ph,
                "ten_dang_nhap": ten_dn,
                "da_co_tai_khoan": bool(ten_dn),
            },
        )
    except Exception as loi:
        try:
            ket_noi.rollback()
        except Exception:
            pass
        return GT.tao_goi_phan_hoi(GT.MA_LOI_MAY_CHU, f"Không thể gửi nhu cầu: {loi}")
    finally:
        if con_tro:
            con_tro.close()
        ket_noi.close()


def cong_khai_ung_tuyen_gs(du_lieu: dict) -> dict:
    """Gia sư nộp hồ sơ ứng tuyển trực tuyến từ Cổng Trung tâm (kèm chuyên môn & tệp CV/bằng cấp)."""
    ho_ten = (du_lieu.get("ho_ten_gia_su") or "").strip()
    sdt = _dinh_dang_sdt(du_lieu.get("so_dien_thoai") or "")
    email = (du_lieu.get("email") or "").strip() or None
    cccd = re.sub(r"\s+", "", (du_lieu.get("cccd") or "").strip())
    trinh_do = (du_lieu.get("trinh_do") or "cu_nhan_su_pham").strip()
    truong = (du_lieu.get("truong_dao_tao") or "").strip() or None
    chuyen_nganh = (du_lieu.get("chuyen_nganh") or "").strip() or None
    ma_mon = (du_lieu.get("ma_mon") or "").strip() or None
    ma_khoi = (du_lieu.get("ma_khoi") or "").strip() or None
    ten_tep = os.path.basename((du_lieu.get("minh_chung_ten_tep") or "").strip())
    b64 = (du_lieu.get("minh_chung_b64") or "").strip()
    loai_mc = (du_lieu.get("minh_chung_loai") or "bang_cap").strip()

    if not ho_ten or not sdt:
        return GT.tao_goi_phan_hoi(GT.MA_LOI_YEU_CAU, "Vui lòng nhập đầy đủ Họ tên và Số điện thoại ứng tuyển.")
    if len(sdt) < 9 or len(sdt) > 12:
        return GT.tao_goi_phan_hoi(GT.MA_LOI_YEU_CAU, "Số điện thoại không hợp lệ (cần từ 9 đến 12 chữ số).")
    if trinh_do not in ("sinh_vien", "cu_nhan_su_pham", "thac_si", "giao_vien_truong"):
        trinh_do = "cu_nhan_su_pham"

    try:
        kinh_nghiem = int(du_lieu.get("kinh_nghiem_nam") or 0)
        if kinh_nghiem < 0 or kinh_nghiem > 60:
            return GT.tao_goi_phan_hoi(GT.MA_LOI_YEU_CAU, "Số năm kinh nghiệm phải từ 0 đến 60.")
    except (TypeError, ValueError):
        return GT.tao_goi_phan_hoi(GT.MA_LOI_YEU_CAU, "Số năm kinh nghiệm không hợp lệ.")

    # Kiểm tra trước tệp đính kèm (nếu có) trước khi chèn CSDL
    if ten_tep or b64:
        if not ten_tep or not b64:
            return GT.tao_goi_phan_hoi(GT.MA_LOI_YEU_CAU, "Tệp hồ sơ đính kèm chưa hợp lệ.")
        try:
            raw = base64.b64decode(b64, validate=True)
        except Exception:
            return GT.tao_goi_phan_hoi(GT.MA_LOI_YEU_CAU, "Dữ liệu tệp đính kèm không đúng định dạng base64.")
        if len(raw) > 5_200_000:
            return GT.tao_goi_phan_hoi(GT.MA_LOI_YEU_CAU, "Kích thước tệp đính kèm vượt quá 5 MB.")
        ext = os.path.splitext(ten_tep)[1].lower()
        if ext not in (".png", ".jpg", ".jpeg", ".bmp", ".webp", ".pdf", ".doc", ".docx", ".txt"):
            return GT.tao_goi_phan_hoi(
                GT.MA_LOI_YEU_CAU,
                f"Định dạng '{ext}' chưa hỗ trợ. Chỉ nhận ảnh (.png/.jpg/.webp/.bmp) hoặc tài liệu (.pdf/.doc/.docx/.txt).",
            )

    ket_noi = lay_ket_noi()
    if not ket_noi:
        return GT.tao_goi_phan_hoi(GT.MA_LOI_MAY_CHU, "Không kết nối được cơ sở dữ liệu.")

    con_tro = None
    ma_gs = None
    try:
        con_tro = ket_noi.cursor(dictionary=True)
        gia_su_dao._dam_bao_cau_truc_minh_chung(con_tro)
        danh_muc_dao.dam_bao_cot_tai_khoan_nullable(con_tro)

        con_tro.execute("SELECT 1 FROM ho_so_gia_su WHERE so_dien_thoai = %s", (sdt,))
        if con_tro.fetchone():
            return GT.tao_goi_phan_hoi(GT.MA_LOI_YEU_CAU, f"Số điện thoại {sdt} đã tồn tại trong hồ sơ gia sư/ứng viên.")
        if cccd:
            con_tro.execute("SELECT 1 FROM ho_so_gia_su WHERE cccd = %s", (cccd,))
            if con_tro.fetchone():
                return GT.tao_goi_phan_hoi(GT.MA_LOI_YEU_CAU, f"Số CCCD '{cccd}' đã được sử dụng cho hồ sơ khác.")

        ma_gs = danh_muc_dao.sinh_ma_tu_dong("ho_so_gia_su", "ma_gia_su", "GS", 3)
        if not cccd:
            cccd = f"999{sdt[-9:]}"[:12]

        # Chưa cấp tài khoản khi mới nộp hồ sơ ứng tuyển (QLGS duyệt chính thức mới cấp)
        tt_bo_sung = "binh_thuong"
        con_tro.execute(
            """
            INSERT INTO ho_so_gia_su
                (ma_gia_su, ma_nguoi_dung, ho_ten_gia_su, so_dien_thoai, email, cccd,
                 trinh_do, truong_dao_tao, chuyen_nganh, kinh_nghiem_nam,
                 trang_thai, trang_thai_bo_sung)
            VALUES (%s, NULL, %s, %s, %s, %s, %s, %s, %s, %s, 'ung_vien_moi', %s)
            """,
            (
                ma_gs, ho_ten, sdt, email, cccd,
                trinh_do, truong, chuyen_nganh, kinh_nghiem, tt_bo_sung,
            ),
        )

        # Chuyên môn ứng tuyển ban đầu (nếu ứng viên chọn)
        if ma_mon:
            con_tro.execute("SELECT 1 FROM mon_hoc WHERE ma_mon = %s", (ma_mon,))
            if con_tro.fetchone():
                khoi_luu = ma_khoi or None
                if khoi_luu:
                    con_tro.execute("SELECT 1 FROM khoi_cap_do WHERE ma_khoi = %s", (khoi_luu,))
                    if not con_tro.fetchone():
                        khoi_luu = None
                con_tro.execute(
                    "INSERT INTO gia_su_mon_hoc (ma_gia_su, ma_mon, ma_khoi, trang_thai_xac_minh) "
                    "VALUES (%s, %s, %s, 'cho_xac_minh')",
                    (ma_gs, ma_mon, khoi_luu),
                )

        # Gửi thông báo tới QLGS về ứng viên mới
        con_tro.execute(
            "SELECT ma_nguoi_dung FROM tai_khoan_nguoi_dung WHERE vai_tro = 'qlgs' AND trang_thai = 'hoat_dong'"
        )
        ds_qlgs = [r["ma_nguoi_dung"] for r in con_tro.fetchall()]
        if ds_qlgs:
            mo_ta_tep = f", đính kèm tệp '{ten_tep}'" if ten_tep else ""
            _gui_thong_bao_nhanh(
                con_tro,
                None,
                ds_qlgs,
                f"Hồ sơ ứng viên gia sư mới — {ma_gs}",
                f"Ứng viên {ho_ten} (SĐT: {sdt}, trình độ: {trinh_do}{mo_ta_tep}) vừa nộp hồ sơ trực tuyến chờ QLGS kiểm tra.",
                loai="chung",
            )

        ket_noi.commit()
    except Exception as loi:
        try:
            ket_noi.rollback()
        except Exception:
            pass
        return GT.tao_goi_phan_hoi(GT.MA_LOI_MAY_CHU, f"Không thể lưu hồ sơ ứng tuyển: {loi}")
    finally:
        if con_tro:
            con_tro.close()
        ket_noi.close()

    # Lưu tệp minh chứng CV / bằng cấp nếu ứng viên có đính kèm
    if ten_tep and b64 and ma_gs:
        ok_mc, msg_mc = gia_su_dao.dang_tai_minh_chung(
            ma_gs, loai_mc, ten_tep, b64,
            ghi_chu="CV / Bằng cấp nộp khi ứng tuyển trực tuyến",
            ma_tk_gui=None,
            gui_thong_bao=False,
        )
        if not ok_mc:
            return GT.tao_goi_phan_hoi(
                GT.MA_TAO_MOI,
                f"Đã tiếp nhận hồ sơ ứng tuyển {ma_gs}, nhưng lưu tệp '{ten_tep}' gặp lỗi: {msg_mc}.",
                du_lieu={"ma_gia_su": ma_gs, "ten_dang_nhap": None},
            )

    return GT.tao_goi_phan_hoi(
        GT.MA_TAO_MOI,
        f"Nộp hồ sơ ứng tuyển gia sư thành công! Mã hồ sơ: {ma_gs}. Bộ phận QLGS sẽ xét duyệt và cấp tài khoản sau khi đạt.",
        du_lieu={"ma_gia_su": ma_gs, "ten_dang_nhap": None},
    )


def cong_khai_tra_cuu_ho_so(du_lieu: dict) -> dict:
    """Tra cứu công khai trạng thái hồ sơ & lịch hẹn phỏng vấn/tư vấn theo SĐT và (tùy chọn) Mã hồ sơ."""
    sdt = _dinh_dang_sdt(du_lieu.get("so_dien_thoai") or "")
    ma_hs = (du_lieu.get("ma_ho_so") or "").strip().upper()
    if not sdt or len(sdt) < 9 or len(sdt) > 12:
        return GT.tao_goi_phan_hoi(GT.MA_LOI_YEU_CAU, "Vui lòng nhập Số điện thoại đã dùng khi đăng ký / ứng tuyển (9–12 chữ số).")

    ket_noi = lay_ket_noi()
    if not ket_noi:
        return GT.tao_goi_phan_hoi(GT.MA_LOI_MAY_CHU, "Không kết nối được cơ sở dữ liệu.")

    con_tro = None
    ket_qua = []
    try:
        con_tro = ket_noi.cursor(dictionary=True)

        # 1. Tra cứu hồ sơ ứng viên / gia sư
        sql_gs = """
            SELECT gs.ma_gia_su, gs.ho_ten_gia_su, gs.so_dien_thoai, gs.trinh_do,
                   gs.truong_dao_tao, gs.chuyen_nganh, gs.trang_thai,
                   gs.diem_day_thu_15p, gs.ghi_chu_bo_sung, gs.ngay_ky_hop_dong,
                   tk.ten_dang_nhap
            FROM ho_so_gia_su gs
            LEFT JOIN tai_khoan_nguoi_dung tk ON gs.ma_nguoi_dung = tk.ma_nguoi_dung
            WHERE gs.so_dien_thoai = %s
        """
        params_gs = [sdt]
        if ma_hs:
            sql_gs += " AND gs.ma_gia_su = %s"
            params_gs.append(ma_hs)
        con_tro.execute(sql_gs, params_gs)

        tt_gs_map = {
            "ung_vien_moi": ("Ứng viên mới", "Hồ sơ đang chờ bộ phận QLGS xem xét CV."),
            "cho_phong_van": ("Được mời Phỏng vấn & Dạy thử", "Bạn đã qua vòng lọc hồ sơ! Vui lòng đến/tham gia đúng ngày giờ lịch hẹn bên dưới."),
            "chinh_thuc": ("Trúng tuyển Gia sư Chính thức", "Hồ sơ đã được duyệt chính thức. Sử dụng tài khoản đăng nhập hệ thống để xem lớp được phân công."),
            "tam_khoa": ("Tạm khóa", "Hồ sơ hiện đang tạm khóa."),
            "khong_dat": ("Chưa đạt tuyển dụng", "Rất tiếc, hồ sơ chưa phù hợp trong đợt tuyển dụng này."),
        }
        for r in con_tro.fetchall():
            ten_tt, huong_dan = tt_gs_map.get(r["trang_thai"], (r["trang_thai"], ""))
            ket_qua.append({
                "loai": "ung_vien_gia_su",
                "ten_loai": "Hồ sơ Ứng viên Gia sư",
                "ma_ho_so": r["ma_gia_su"],
                "ho_ten": r["ho_ten_gia_su"],
                "mo_ta_chinh": f"Trình độ: {r.get('trinh_do') or '-'} · Chuyên ngành: {r.get('chuyen_nganh') or '-'}",
                "trang_thai": r["trang_thai"],
                "ten_trang_thai": ten_tt,
                "huong_dan": huong_dan,
                "lich_hen_ghi_chu": r.get("ghi_chu_bo_sung") or "",
                "diem_day_thu_15p": float(r["diem_day_thu_15p"]) if r.get("diem_day_thu_15p") is not None else None,
                "ten_dang_nhap": r.get("ten_dang_nhap") if r["trang_thai"] == "chinh_thuc" else None,
            })

        # 2. Tra cứu nhu cầu học của Phụ huynh
        sql_nc = """
            SELECT nc.ma_nhu_cau, nc.ten_hoc_vien_du_tuyen, nc.ma_mon, nc.ma_khoi,
                   nc.trang_thai, nc.so_buoi_tuan, nc.khung_gio_mong_muon,
                   ph.ho_ten_phu_huynh, nv.ho_ten AS ten_cskh
            FROM nhu_cau_tuyen_sinh nc
            JOIN phu_huynh ph ON nc.ma_phu_huynh = ph.ma_phu_huynh
            LEFT JOIN nhan_vien nv ON nc.ma_nhan_vien_cskh = nv.ma_nhan_vien
            WHERE ph.so_dien_thoai = %s
        """
        params_nc = [sdt]
        if ma_hs:
            sql_nc += " AND nc.ma_nhu_cau = %s"
            params_nc.append(ma_hs)
        sql_nc += " ORDER BY nc.ngay_tao DESC"
        con_tro.execute(sql_nc, params_nc)

        tt_nc_map = {
            "moi_tiep_nhan": ("Mới tiếp nhận", "CSKH sẽ liên hệ lại với Quý phụ huynh trong thời gian sớm nhất."),
            "dang_tu_van": ("Đang tư vấn", "Chuyên viên CSKH đang tư vấn & sắp xếp lớp phù hợp."),
            "da_chot": ("Đã chốt đăng ký", "Đăng ký nhập học đã hoàn tất. Quý phụ huynh liên hệ CSKH để nhận tài khoản theo dõi TKB & học phí."),
            "khong_thanh_cong": ("Đã hủy", "Nhu cầu đã được đóng/hủy."),
        }
        for r in con_tro.fetchall():
            ten_tt, huong_dan = tt_nc_map.get(r["trang_thai"], (r["trang_thai"], ""))
            cskh_phu_trach = r.get("ten_cskh") or "Chờ phân công CSKH"
            ket_qua.append({
                "loai": "nhu_cau_hoc",
                "ten_loai": "Nhu cầu Học viên",
                "ma_ho_so": r["ma_nhu_cau"],
                "ho_ten": f"{r['ten_hoc_vien_du_tuyen']} (PH: {r['ho_ten_phu_huynh']})",
                "mo_ta_chinh": f"Môn {r['ma_mon']} · Khối {r['ma_khoi']} ({r['so_buoi_tuan']} buổi/tuần)",
                "trang_thai": r["trang_thai"],
                "ten_trang_thai": ten_tt,
                "huong_dan": huong_dan,
                "lich_hen_ghi_chu": f"CSKH phụ trách: {cskh_phu_trach} | Khung giờ: {r.get('khung_gio_mong_muon') or 'Linh hoạt'}",
                "diem_day_thu_15p": None,
                "ten_dang_nhap": None,
            })

        if not ket_qua:
            return GT.tao_goi_phan_hoi(
                GT.MA_KHONG_TIM_THAY,
                f"Không tìm thấy hồ sơ nào khớp với SĐT {sdt}" + (f" và mã {ma_hs}" if ma_hs else "") + ".",
                du_lieu=[],
            )
        return GT.tao_goi_phan_hoi(
            GT.MA_THANH_CONG,
            f"Tìm thấy {len(ket_qua)} hồ sơ phù hợp.",
            du_lieu=ket_qua,
        )
    except Exception as loi:
        return GT.tao_goi_phan_hoi(GT.MA_LOI_MAY_CHU, f"Lỗi tra cứu hồ sơ: {loi}")
    finally:
        if con_tro:
            con_tro.close()
        ket_noi.close()
