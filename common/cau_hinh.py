# =============================================================================
# CẤU HÌNH HỆ THỐNG - COMMON/CAU_HINH.PY
# Mô tả: Tập trung toàn bộ thông số kết nối mạng và cơ sở dữ liệu.
#        Server và Client đều import file này.
#        Ưu tiên đọc từ biến môi trường (Railway Cloud), fallback về local (XAMPP).
# =============================================================================

import os

# ─────────────────────────────────────────────────────
# CẤU HÌNH SOCKET SERVER
# ─────────────────────────────────────────────────────

# Địa chỉ IP Server lắng nghe kết nối TCP
# "0.0.0.0" = lắng nghe trên TẤT CẢ card mạng (LAN + localhost)
SERVER_HOST = os.environ.get("SERVER_HOST", "0.0.0.0")

# Cổng TCP Server lắng nghe (Railway sẽ override bằng biến PORT)
SERVER_PORT = int(os.environ.get("PORT", 8888))

# Địa chỉ Client dùng để KẾT NỐI tới Server
# - Nếu chạy local: "127.0.0.1"
# - Nếu dùng Railway: đổi sang host Railway TCP Proxy cấp
CLIENT_KET_NOI_HOST = os.environ.get("CLIENT_SERVER_HOST", "127.0.0.1")
CLIENT_KET_NOI_PORT = int(os.environ.get("CLIENT_SERVER_PORT", 8888))

# Số kết nối Client tối đa đang chờ trong hàng đợi TCP (backlog)
SO_KET_NOI_TOI_DA = 50

# Thời gian timeout nhận dữ liệu từ 1 Client (giây)
THOI_GIAN_TIMEOUT_GIAY = 60

# ─────────────────────────────────────────────────────
# CẤU HÌNH CƠ SỞ DỮ LIỆU MySQL (XAMPP / Railway)
# ─────────────────────────────────────────────────────

MYSQL_HOST     = os.environ.get("MYSQLHOST",     "localhost")
MYSQL_PORT     = int(os.environ.get("MYSQLPORT", 3306))
MYSQL_DATABASE = os.environ.get("MYSQLDATABASE", "giasuvietri_db")
MYSQL_USER     = os.environ.get("MYSQLUSER",     "root")
MYSQL_PASSWORD = os.environ.get("MYSQLPASSWORD", "")   # XAMPP mặc định rỗng

# Số kết nối tối đa trong Connection Pool
SO_KET_NOI_POOL = 5

# ─────────────────────────────────────────────────────
# CẤU HÌNH BẢO MẬT & PHIÊN ĐĂNG NHẬP
# ─────────────────────────────────────────────────────

# Độ dài token phiên (ký tự hex ngẫu nhiên)
DO_DAI_TOKEN = 64

# Thời gian sống của token (giây) - 8 tiếng
THOI_GIAN_SONG_TOKEN = 8 * 60 * 60

# Thuật toán băm mật khẩu
THUAT_TOAN_BAM = "sha256"

# ─────────────────────────────────────────────────────
# CẤU HÌNH GIAO DIỆN SERVER DASHBOARD
# ─────────────────────────────────────────────────────

TEN_UNG_DUNG = "Hệ Thống Quản Lý Trung Tâm Gia Sư Việt Trì"
PHIEN_BAN    = "1.0.0"

# ─────────────────────────────────────────────────────
# MA TRẬN PHÂN QUYỀN MẶC ĐỊNH (9 VAI TRÒ × 12 CHỨC NĂNG)
# Mức quyền: FULL (Toàn quyền), APPROVE (Phê duyệt), EDIT (Thao tác), VIEW (Chỉ xem), NONE (Không)
# ─────────────────────────────────────────────────────

DS_VAI_TRO_MA_TRAN = [
    ("admin", "Admin"),
    ("giam_doc", "Giám đốc"),
    ("ke_toan", "Kế toán"),
    ("cskh", "CSKH"),
    ("qlgs", "QLGS"),
    ("dao_tao", "Đào tạo"),
    ("gia_su", "Gia sư"),
    ("phu_huynh", "Phụ huynh"),
    ("hoc_vien", "Học viên"),
]

DS_CHUC_NANG_MA_TRAN = [
    ("quan_tri_he_thong", "Quản trị hệ thống (Tài khoản, Phân quyền, Nhật ký, Cấu hình)"),
    ("dieu_hanh_bieu_do", "Dashboard điều hành & 8 Biểu đồ thống kê quản trị"),
    ("tuyen_sinh_dang_ky", "Tiếp nhận nhu cầu học & Xác nhận đăng ký nhập học"),
    ("ho_so_ph_hv", "Quản lý hồ sơ Phụ huynh & Học viên"),
    ("tuyen_dung_qlgs", "Tuyển dụng ứng viên, Hồ sơ, Minh chứng & Chuyên môn GS"),
    ("quan_ly_lop_xep_lop", "Danh mục đào tạo, Lớp học & Xếp học viên vào lớp"),
    ("lich_buoi_nghi_bu", "Lịch cố định, Sinh buổi hàng loạt & Duyệt Nghỉ / Dạy bù"),
    ("phan_cong_gia_su", "Phân công gia sư vào lớp & Phản hồi nhận lớp"),
    ("diem_danh_so_dau_bai", "Điểm danh, Sổ đầu bài & Gửi đề xuất nghỉ / dạy bù"),
    ("hoc_phi_cong_no", "Quản lý mức học phí, Công nợ & Lập phiếu thu"),
    ("thu_lao_gia_su", "Tổng hợp, Phê duyệt & Chi trả thù lao gia sư"),
    ("theo_doi_ket_qua_csat", "Theo dõi lớp, TKB, Kết quả học tập & Đánh giá CSAT"),
]

MA_TRAN_PHAN_QUYEN_MAC_DINH = {
    "quan_tri_he_thong":     {"admin": "FULL", "giam_doc": "NONE",    "ke_toan": "NONE", "cskh": "NONE", "qlgs": "NONE", "dao_tao": "NONE", "gia_su": "NONE",    "phu_huynh": "NONE", "hoc_vien": "NONE"},
    "dieu_hanh_bieu_do":     {"admin": "VIEW", "giam_doc": "VIEW",    "ke_toan": "VIEW", "cskh": "NONE", "qlgs": "NONE", "dao_tao": "NONE", "gia_su": "NONE",    "phu_huynh": "NONE", "hoc_vien": "NONE"},
    "tuyen_sinh_dang_ky":    {"admin": "FULL", "giam_doc": "VIEW",    "ke_toan": "VIEW", "cskh": "FULL", "qlgs": "NONE", "dao_tao": "VIEW", "gia_su": "NONE",    "phu_huynh": "EDIT", "hoc_vien": "NONE"},
    "ho_so_ph_hv":           {"admin": "FULL", "giam_doc": "VIEW",    "ke_toan": "VIEW", "cskh": "FULL", "qlgs": "NONE", "dao_tao": "EDIT", "gia_su": "NONE",    "phu_huynh": "NONE", "hoc_vien": "NONE"},
    "tuyen_dung_qlgs":       {"admin": "FULL", "giam_doc": "VIEW",    "ke_toan": "NONE", "cskh": "NONE", "qlgs": "FULL", "dao_tao": "VIEW", "gia_su": "EDIT",    "phu_huynh": "NONE", "hoc_vien": "NONE"},
    "quan_ly_lop_xep_lop":   {"admin": "FULL", "giam_doc": "VIEW",    "ke_toan": "VIEW", "cskh": "VIEW", "qlgs": "NONE", "dao_tao": "FULL", "gia_su": "VIEW",    "phu_huynh": "VIEW", "hoc_vien": "VIEW"},
    "lich_buoi_nghi_bu":     {"admin": "FULL", "giam_doc": "NONE",    "ke_toan": "NONE", "cskh": "NONE", "qlgs": "NONE", "dao_tao": "FULL", "gia_su": "VIEW",    "phu_huynh": "VIEW", "hoc_vien": "VIEW"},
    "phan_cong_gia_su":      {"admin": "FULL", "giam_doc": "NONE",    "ke_toan": "NONE", "cskh": "NONE", "qlgs": "VIEW", "dao_tao": "FULL", "gia_su": "APPROVE", "phu_huynh": "NONE", "hoc_vien": "NONE"},
    "diem_danh_so_dau_bai":  {"admin": "FULL", "giam_doc": "NONE",    "ke_toan": "NONE", "cskh": "NONE", "qlgs": "NONE", "dao_tao": "EDIT", "gia_su": "FULL",    "phu_huynh": "VIEW", "hoc_vien": "VIEW"},
    "hoc_phi_cong_no":       {"admin": "FULL", "giam_doc": "VIEW",    "ke_toan": "FULL", "cskh": "NONE", "qlgs": "NONE", "dao_tao": "NONE", "gia_su": "NONE",    "phu_huynh": "VIEW", "hoc_vien": "NONE"},
    "thu_lao_gia_su":        {"admin": "FULL", "giam_doc": "APPROVE", "ke_toan": "FULL", "cskh": "NONE", "qlgs": "NONE", "dao_tao": "NONE", "gia_su": "VIEW",    "phu_huynh": "NONE", "hoc_vien": "NONE"},
    "theo_doi_ket_qua_csat": {"admin": "FULL", "giam_doc": "VIEW",    "ke_toan": "NONE", "cskh": "NONE", "qlgs": "VIEW", "dao_tao": "VIEW", "gia_su": "VIEW",    "phu_huynh": "EDIT", "hoc_vien": "VIEW"},
}

THU_TU_MUC_QUYEN = {"NONE": 0, "VIEW": 1, "EDIT": 2, "APPROVE": 3, "FULL": 4}
VAI_TRO_NOI_BO = ("admin", "giam_doc", "ke_toan", "cskh", "dao_tao", "qlgs")
VAI_TRO_KHACH_NGOAI = ("gia_su", "phu_huynh", "hoc_vien")
NHAN_MUC_QUYEN = {
    "NONE": "Không có quyền",
    "VIEW": "Chỉ xem",
    "EDIT": "Thao tác",
    "APPROVE": "Phê duyệt",
    "FULL": "Toàn quyền",
}
NHAN_NGAN_CHUC_NANG = {
    "quan_tri_he_thong": "Quản trị hệ thống",
    "dieu_hanh_bieu_do": "Điều hành & biểu đồ",
    "tuyen_sinh_dang_ky": "Tuyển sinh & ĐK",
    "ho_so_ph_hv": "Hồ sơ PH & HV",
    "tuyen_dung_qlgs": "Tuyển dụng & QLGS",
    "quan_ly_lop_xep_lop": "Lớp học & xếp lớp",
    "lich_buoi_nghi_bu": "Lịch & buổi học",
    "phan_cong_gia_su": "Phân công GS",
    "diem_danh_so_dau_bai": "Điểm danh & sổ đầu bài",
    "hoc_phi_cong_no": "Học phí & công nợ",
    "thu_lao_gia_su": "Thù lao GS",
    "theo_doi_ket_qua_csat": "Kết quả & CSAT",
}


def tom_tat_pham_vi_tu_ma_tran(ma_tran: dict, vai_tro: str) -> str:
    """Tạo chuỗi mô tả phạm vi quyền thực tế của vai trò dựa trên Ma trận phân quyền."""
    quyen_vt = trich_xuat_quyen_vai_tro(ma_tran, vai_tro)
    theo_muc: dict[str, list[str]] = {m: [] for m in ("FULL", "APPROVE", "EDIT", "VIEW")}
    for ma_cn, _ten in DS_CHUC_NANG_MA_TRAN:
        muc = quyen_vt.get(ma_cn, "NONE")
        if muc in theo_muc:
            theo_muc[muc].append(NHAN_NGAN_CHUC_NANG.get(ma_cn, ma_cn))
    phan = [
        f"{NHAN_MUC_QUYEN[muc]}: {', '.join(ds)}"
        for muc in ("FULL", "APPROVE", "EDIT", "VIEW")
        if (ds := theo_muc[muc])
    ]
    return " | ".join(phan) if phan else "Chưa cấp quyền chức năng"


def trich_xuat_quyen_vai_tro(ma_tran: dict, vai_tro: str) -> dict[str, str]:
    """Lấy bản đồ {ma_chuc_nang: muc_quyen} cho 1 vai trò cụ thể từ ma trận."""
    kq = {}
    for ma_cn, _ten in DS_CHUC_NANG_MA_TRAN:
        mac_dinh = MA_TRAN_PHAN_QUYEN_MAC_DINH.get(ma_cn, {}).get(vai_tro, "NONE")
        kq[ma_cn] = (ma_tran or {}).get(ma_cn, {}).get(vai_tro, mac_dinh)
    return kq


def du_quyen_ma_tran(quyen_vai_tro: dict[str, str], yeu_cau) -> bool:
    """Kiểm tra quyền của vai trò có đáp ứng yêu cầu (tuple hoặc danh sách lựa chọn OR) hay không."""
    if not yeu_cau:
        return True
    cac_lua_chon = yeu_cau if isinstance(yeu_cau, list) else [yeu_cau]
    for ma_cn, muc_toi_thieu in cac_lua_chon:
        cap_co = THU_TU_MUC_QUYEN.get((quyen_vai_tro or {}).get(ma_cn, "NONE"), 0)
        cap_can = THU_TU_MUC_QUYEN.get(muc_toi_thieu, 0)
        if cap_co >= cap_can and cap_co > 0:
            return True
    return False



