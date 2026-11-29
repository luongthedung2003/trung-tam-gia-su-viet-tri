# =============================================================================
# TẦNG GIAO THỨC MẠNG - COMMON/GIAO_THUC.PY
# Mô tả: Định nghĩa giao thức truyền thông tầng ứng dụng trên nền TCP Socket.
#        Chống dính gói / vỡ gói TCP bằng cơ chế Length-Prefix Framing (4 byte).
# Dùng chung cho cả Server và Client.
# =============================================================================

import socket
import struct
import json
from decimal import Decimal
from datetime import date, datetime, time, timedelta

# ─────────────────────────────────────────────
# HẰNG SỐ HÀNH ĐỘNG (ACTION CODE) - Giao thức
# ─────────────────────────────────────────────

# Xác thực
HANH_DONG_DANG_NHAP         = "DANG_NHAP"
HANH_DONG_DANG_XUAT         = "DANG_XUAT"
HANH_DONG_DOI_MAT_KHAU      = "DOI_MAT_KHAU"

# Cổng thông tin công khai (Tuyển sinh & Tuyển dụng gia sư)
HANH_DONG_LAY_CONG_THONG_TIN_TT   = "LAY_CONG_THONG_TIN_TT"
HANH_DONG_CONG_KHAI_GUI_NHU_CAU   = "CONG_KHAI_GUI_NHU_CAU"
HANH_DONG_CONG_KHAI_UNG_TUYEN_GS  = "CONG_KHAI_UNG_TUYEN_GS"
HANH_DONG_CONG_KHAI_TRA_CUU_HO_SO = "CONG_KHAI_TRA_CUU_HO_SO"

# Nhu cầu tuyển sinh
HANH_DONG_TAO_NHU_CAU       = "TAO_NHU_CAU"
HANH_DONG_LAY_DANH_SACH_NHU_CAU = "LAY_DANH_SACH_NHU_CAU"
HANH_DONG_CAP_NHAT_NHU_CAU  = "CAP_NHAT_NHU_CAU"

# Phụ huynh & Đăng ký nhập học (CSKH)
HANH_DONG_LAY_DANH_SACH_PHU_HUYNH = "LAY_DANH_SACH_PHU_HUYNH"
HANH_DONG_THEM_PHU_HUYNH          = "THEM_PHU_HUYNH"
HANH_DONG_LAY_DANH_SACH_DANG_KY   = "LAY_DANH_SACH_DANG_KY"
HANH_DONG_TAO_DANG_KY             = "TAO_DANG_KY"
HANH_DONG_CAP_NHAT_DANG_KY        = "CAP_NHAT_DANG_KY"
HANH_DONG_HOAN_TAT_DANG_KY        = "HOAN_TAT_DANG_KY"
HANH_DONG_HUY_DANG_KY             = "HUY_DANG_KY"

# Học viên
HANH_DONG_LAY_DANH_SACH_HOC_VIEN  = "LAY_DANH_SACH_HOC_VIEN"
HANH_DONG_THEM_HOC_VIEN            = "THEM_HOC_VIEN"
HANH_DONG_CAP_NHAT_HOC_VIEN       = "CAP_NHAT_HOC_VIEN"

# Lớp học & Phòng Đào Tạo
HANH_DONG_LAY_DANH_SACH_LOP       = "LAY_DANH_SACH_LOP"
HANH_DONG_TAO_LOP                  = "TAO_LOP"
HANH_DONG_CAP_NHAT_LOP             = "CAP_NHAT_LOP"
HANH_DONG_CAP_NHAT_THONG_TIN_LOP   = "CAP_NHAT_THONG_TIN_LOP"
HANH_DONG_XEP_HOC_VIEN_VAO_LOP     = "XEP_HOC_VIEN_VAO_LOP"
HANH_DONG_LAY_HOC_VIEN_TRONG_LOP   = "LAY_HOC_VIEN_TRONG_LOP"
HANH_DONG_RUT_HOC_VIEN_KHOI_LOP    = "RUT_HOC_VIEN_KHOI_LOP"
HANH_DONG_CHUYEN_LOP_HOC_VIEN      = "CHUYEN_LOP_HOC_VIEN"
HANH_DONG_LAY_LICH_LOP_HOC         = "LAY_LICH_LOP_HOC"
HANH_DONG_XEP_LICH_LOP             = "XEP_LICH_LOP"
HANH_DONG_DIEU_CHINH_LICH_LOP      = "DIEU_CHINH_LICH_LOP"
HANH_DONG_XOA_LICH_LOP             = "XOA_LICH_LOP"
HANH_DONG_XEM_TIEN_DO_HOC_VIEN     = "XEM_TIEN_DO_HOC_VIEN"

# Gia sư & Phân công & QLGS
HANH_DONG_LAY_DANH_SACH_GIA_SU    = "LAY_DANH_SACH_GIA_SU"
HANH_DONG_THEM_UNG_VIEN_GIA_SU    = "THEM_UNG_VIEN_GIA_SU"
HANH_DONG_DUYET_UNG_VIEN_GIA_SU   = "DUYET_UNG_VIEN_GIA_SU"
HANH_DONG_CAP_NHAT_HO_SO_GIA_SU   = "CAP_NHAT_HO_SO_GIA_SU"
HANH_DONG_CAP_NHAT_TRANG_THAI_GS  = "CAP_NHAT_TRANG_THAI_GS"
HANH_DONG_LAY_CHUYEN_MON_GIA_SU   = "LAY_CHUYEN_MON_GIA_SU"
HANH_DONG_DE_XUAT_CHUYEN_MON      = "DE_XUAT_CHUYEN_MON"
HANH_DONG_XAC_NHAN_CHUYEN_MON     = "XAC_NHAN_CHUYEN_MON"
HANH_DONG_DANG_TAI_MINH_CHUNG     = "DANG_TAI_MINH_CHUNG"
HANH_DONG_LAY_MINH_CHUNG_GS       = "LAY_MINH_CHUNG_GS"
HANH_DONG_TAI_NOI_DUNG_MINH_CHUNG = "TAI_NOI_DUNG_MINH_CHUNG"
HANH_DONG_XAC_NHAN_BO_SUNG_GS     = "XAC_NHAN_BO_SUNG_GS"
HANH_DONG_LAY_HIEU_SUAT_GIA_SU    = "LAY_HIEU_SUAT_GIA_SU"
HANH_DONG_LAY_HO_SO_CA_NHAN_GS    = "LAY_HO_SO_CA_NHAN_GS"
HANH_DONG_CAP_NHAT_LICH_RANH_GS   = "CAP_NHAT_LICH_RANH_GS"
HANH_DONG_PHAN_HOI_DE_XUAT_LOP    = "PHAN_HOI_DE_XUAT_LOP"
HANH_DONG_LAY_THU_LAO_CA_NHAN     = "LAY_THU_LAO_CA_NHAN"
HANH_DONG_LAY_LICH_RANH_GIA_SU    = "LAY_LICH_RANH_GIA_SU"
HANH_DONG_PHAN_CONG_GIA_SU        = "PHAN_CONG_GIA_SU"
HANH_DONG_LAY_PHAN_CONG_GIA_SU    = "LAY_PHAN_CONG_GIA_SU"
HANH_DONG_TAO_PHAN_CONG_GIA_SU    = "TAO_PHAN_CONG_GIA_SU"
HANH_DONG_XAC_NHAN_PHAN_CONG      = "XAC_NHAN_PHAN_CONG"

# Buổi học & Điểm danh
HANH_DONG_LAY_DANH_SACH_BUOI_HOC  = "LAY_DANH_SACH_BUOI_HOC"
HANH_DONG_TAO_BUOI_HOC            = "TAO_BUOI_HOC"
HANH_DONG_SINH_BUOI_HOC_TU_LICH   = "SINH_BUOI_HOC_TU_LICH"
HANH_DONG_XAC_NHAN_BUOI_HOC       = "XAC_NHAN_BUOI_HOC"
HANH_DONG_XU_LY_NGHI_DAY_BU       = "XU_LY_NGHI_DAY_BU"
HANH_DONG_TAO_DE_XUAT_NGHI_BU     = "TAO_DE_XUAT_NGHI_BU"
HANH_DONG_LAY_DE_XUAT_NGHI_BU     = "LAY_DE_XUAT_NGHI_BU"
HANH_DONG_DUYET_DE_XUAT_NGHI_BU   = "DUYET_DE_XUAT_NGHI_BU"
HANH_DONG_HUY_DE_XUAT_NGHI_BU     = "HUY_DE_XUAT_NGHI_BU"
HANH_DONG_LAY_DIEM_DANH_BUOI      = "LAY_DIEM_DANH_BUOI"
HANH_DONG_DIEM_DANH               = "DIEM_DANH"

# Hóa đơn & Tài chính & Giám đốc
HANH_DONG_LAY_DANH_SACH_HOA_DON   = "LAY_DANH_SACH_HOA_DON"
HANH_DONG_TAO_HOA_DON              = "TAO_HOA_DON"
HANH_DONG_GHI_NHAN_THANH_TOAN      = "GHI_NHAN_THANH_TOAN"
HANH_DONG_LAY_LICH_SU_PHIEU_THU    = "LAY_LICH_SU_PHIEU_THU"
HANH_DONG_LAY_CONG_NO              = "LAY_CONG_NO"
HANH_DONG_LAY_BANG_LUONG           = "LAY_BANG_LUONG"
HANH_DONG_TONG_HOP_BUOI_DAY        = "TONG_HOP_BUOI_DAY"
HANH_DONG_TINH_LUU_BANG_LUONG      = "TINH_LUU_BANG_LUONG"
HANH_DONG_DUYET_BANG_LUONG         = "DUYET_BANG_LUONG"
HANH_DONG_XAC_NHAN_CHI_TRA_LUONG   = "XAC_NHAN_CHI_TRA_LUONG"
HANH_DONG_CAP_NHAT_DON_GIA_THU_LAO = "CAP_NHAT_DON_GIA_THU_LAO"
HANH_DONG_LAY_THONG_KE_DIEU_HANH   = "LAY_THONG_KE_DIEU_HANH"
HANH_DONG_LAY_BAO_CAO_THU_CHI      = "LAY_BAO_CAO_THU_CHI"

# Quản trị hệ thống (Admin)
HANH_DONG_LAY_DANH_SACH_TAI_KHOAN  = "LAY_DANH_SACH_TAI_KHOAN"
HANH_DONG_TAO_TAI_KHOAN            = "TAO_TAI_KHOAN"
HANH_DONG_CAP_NHAT_TAI_KHOAN       = "CAP_NHAT_TAI_KHOAN"
HANH_DONG_DAT_LAI_MAT_KHAU         = "DAT_LAI_MAT_KHAU"
HANH_DONG_LAY_THONG_KE_VAI_TRO     = "LAY_THONG_KE_VAI_TRO"
HANH_DONG_LAY_NHAT_KY_HE_THONG     = "LAY_NHAT_KY_HE_THONG"
HANH_DONG_LAY_CAU_HINH_HE_THONG    = "LAY_CAU_HINH_HE_THONG"
HANH_DONG_LUU_CAU_HINH_HE_THONG    = "LUU_CAU_HINH_HE_THONG"

# Phụ huynh & Học viên
HANH_DONG_LAY_LOP_CUA_HV           = "LAY_LOP_CUA_HV"
HANH_DONG_LAY_THOI_KHOA_BIEU_HV    = "LAY_THOI_KHOA_BIEU_HV"
HANH_DONG_LAY_KET_QUA_HOC_TAP_HV   = "LAY_KET_QUA_HOC_TAP_HV"
HANH_DONG_LAY_HOC_PHI_PH           = "LAY_HOC_PHI_PH"

# Thông báo
HANH_DONG_LAY_THONG_BAO            = "LAY_THONG_BAO"
HANH_DONG_GUI_THONG_BAO            = "GUI_THONG_BAO"
HANH_DONG_DANH_DAU_DA_DOC          = "DANH_DAU_DA_DOC"

# Phản hồi đánh giá
HANH_DONG_LAY_PHAN_HOI             = "LAY_PHAN_HOI"
HANH_DONG_GUI_PHAN_HOI             = "GUI_PHAN_HOI"

# Danh mục
HANH_DONG_LAY_DANH_MUC_MON        = "LAY_DANH_MUC_MON"
HANH_DONG_THEM_MON                = "THEM_MON"
HANH_DONG_CAP_NHAT_MON            = "CAP_NHAT_MON"
HANH_DONG_LAY_DANH_MUC_KHOI       = "LAY_DANH_MUC_KHOI"
HANH_DONG_THEM_KHOI               = "THEM_KHOI"
HANH_DONG_CAP_NHAT_KHOI           = "CAP_NHAT_KHOI"
HANH_DONG_LAY_DANH_SACH_PHONG     = "LAY_DANH_SACH_PHONG"
HANH_DONG_LAY_DANH_SACH_CA_HOC    = "LAY_DANH_SACH_CA_HOC"

# Mã trạng thái phản hồi
MA_THANH_CONG   = 200
MA_TAO_MOI      = 201
MA_LOI_YEU_CAU  = 400
MA_CHUA_XAC_THUC = 401
MA_KHONG_QUYEN  = 403
MA_KHONG_TIM_THAY = 404
MA_LOI_MAY_CHU  = 500


def _chuyen_kieu_json(obj):
    """Chuyển đổi các kiểu dữ liệu MySQL (Decimal, date, datetime, timedelta) sang JSON hợp lệ."""
    if isinstance(obj, Decimal):
        return float(obj)
    if isinstance(obj, (date, datetime, time, timedelta)):
        return str(obj)
    raise TypeError(f"Không thể tuần tự hóa kiểu {type(obj).__name__}")


def dong_goi_tin(du_lieu: dict) -> bytes:
    """
    Đóng gói một dict Python thành chuỗi byte để gửi qua TCP Socket.
    Cơ chế: [4 byte độ dài (big-endian)] + [chuỗi JSON mã hóa UTF-8]
    
    Tham số:
        du_lieu (dict): Dữ liệu cần gửi (gói tin request hoặc response)
    Trả về:
        bytes: Chuỗi byte đã đóng gói sẵn để gửi qua socket.send()
    """
    chuoi_json = json.dumps(du_lieu, ensure_ascii=False, default=_chuyen_kieu_json)
    chuoi_bytes = chuoi_json.encode("utf-8")
    do_dai = len(chuoi_bytes)
    # Ghép 4 byte header độ dài + nội dung JSON
    return struct.pack("!I", do_dai) + chuoi_bytes


def giai_goi_tin(ket_noi: socket.socket) -> dict | None:
    """
    Nhận và giải mã gói tin TCP đầy đủ từ socket theo cơ chế Length-Prefix.
    Xử lý chính xác hiện tượng TCP dính gói (Nagle Algorithm) và vỡ gói.
    
    Tham số:
        ket_noi (socket.socket): Đối tượng socket đã kết nối
    Trả về:
        dict: Dữ liệu đã giải mã, hoặc None nếu kết nối bị đóng / lỗi.
    """
    try:
        # Bước 1: Đọc chính xác 4 byte header độ dài
        header = _doc_chinh_xac(ket_noi, 4)
        if header is None:
            return None
        do_dai = struct.unpack("!I", header)[0]

        # Bước 2: Đọc chính xác do_dai byte nội dung JSON
        noi_dung_bytes = _doc_chinh_xac(ket_noi, do_dai)
        if noi_dung_bytes is None:
            return None

        # Bước 3: Giải mã JSON thành dict Python
        chuoi_json = noi_dung_bytes.decode("utf-8")
        return json.loads(chuoi_json)

    except (json.JSONDecodeError, struct.error, OSError):
        return None


def _doc_chinh_xac(ket_noi: socket.socket, so_byte: int) -> bytes | None:
    """
    Hàm nội bộ: Đọc đúng so_byte byte từ socket, không dừng sớm.
    Giải quyết vấn đề socket.recv() không đảm bảo đọc đủ số byte yêu cầu.
    
    Tham số:
        ket_noi (socket.socket): Đối tượng socket
        so_byte (int): Số byte cần đọc chính xác
    Trả về:
        bytes: Đúng so_byte byte, hoặc None nếu kết nối đóng.
    """
    du_lieu = b""
    while len(du_lieu) < so_byte:
        phan_du_lieu = ket_noi.recv(so_byte - len(du_lieu))
        if not phan_du_lieu:
            return None  # Kết nối bị đóng từ phía đối tác
        du_lieu += phan_du_lieu
    return du_lieu


def tao_goi_phan_hoi(ma_trang_thai: int, thong_bao: str, du_lieu=None) -> dict:
    """
    Tạo dict gói tin phản hồi chuẩn từ Server gửi về Client.
    
    Tham số:
        ma_trang_thai (int): Mã trạng thái (200, 201, 400, 401, 403, 404, 500)
        thong_bao (str): Thông báo ngắn gọn mô tả kết quả
        du_lieu: Dữ liệu trả về (list, dict, None...)
    Trả về:
        dict: Gói tin phản hồi chuẩn hóa.
    """
    trang_thai_chu = "THANH_CONG" if ma_trang_thai < 400 else "THAT_BAI"
    return {
        "trang_thai": trang_thai_chu,
        "ma": ma_trang_thai,
        "thong_bao": thong_bao,
        "du_lieu": du_lieu
    }


def tao_goi_yeu_cau(hanh_dong: str, du_lieu: dict = None, phien_token: str = "") -> dict:
    """
    Tạo dict gói tin yêu cầu chuẩn từ Client gửi lên Server.
    
    Tham số:
        hanh_dong (str): Mã hành động (ví dụ: DANG_NHAP, LAY_DANH_SACH_HOC_VIEN...)
        du_lieu (dict): Dữ liệu đi kèm yêu cầu
        phien_token (str): Token xác thực phiên đăng nhập
    Trả về:
        dict: Gói tin yêu cầu chuẩn hóa.
    """
    return {
        "hanh_dong": hanh_dong,
        "phien_token": phien_token,
        "du_lieu": du_lieu or {}
    }

