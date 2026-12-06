# =============================================================================
# LUỒNG XỬ LÝ CLIENT - SERVER/CONTROLLERS/LUONG_CLIENT.PY
# Mô tả: Mỗi khi 1 Client TCP kết nối vào Server, 1 Thread mới được tạo
#        và chạy hàm phuc_vu_client() để xử lý toàn bộ giao tiếp với Client đó.
# =============================================================================

import json
import socket
import threading
import time
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from common import giao_thuc as GT
from server.controllers.xu_ly_goi_tin import xu_ly_goi_tin
from server.utils.ket_noi_csdl import bat_dau_ghi_sql, lay_va_xoa_sql_da_ghi

# Danh sách kết nối đang hoạt động (dùng cho Server Dashboard)
_lock_danh_sach = threading.Lock()
_danh_sach_client: list[dict] = []

_TRUONG_AN = {"mat_khau", "mat_khau_cu", "mat_khau_moi", "du_lieu_base64", "minh_chung_base64"}

_MO_TA_NGHIEP_VU = (
    (("DANG_NHAP", "DANG_XUAT", "DOI_MAT_KHAU"), "Xác thực phiên & truy vấn bảng tai_khoan_nguoi_dung trong MySQL..."),
    (("TAI_KHOAN", "VAI_TRO", "NHAT_KY", "CAU_HINH"), "Truy vấn/cập nhật tai_khoan_nguoi_dung, nhat_ky_he_thong trong MySQL..."),
    (("DANH_MUC", "KHOI", "MON_HOC", "CA_HOC", "PHONG"), "Truy vấn/cập nhật danh mục (khoi_cap_do, mon_hoc, ca_hoc, phong_hoc) trong MySQL..."),
    (("NHU_CAU", "PHU_HUYNH", "DANG_KY"), "Truy vấn/cập nhật phu_huynh, nhu_cau_tuyen_sinh, dang_ky_nhap_hoc trong MySQL..."),
    (("GIA_SU", "UNG_VIEN", "CHUYEN_MON", "LICH_RANH", "MINH_CHUNG"), "Truy vấn/xử lý ho_so_gia_su, gia_su_mon_hoc, lich_ranh_gia_su trong MySQL..."),
    (("LOP", "XEP_LOP", "GOM_LOP", "PHAN_CONG"), "Truy vấn/xử lý lop_hoc, hoc_vien_trong_lop, phan_cong_gia_su trong MySQL..."),
    (("LICH_", "BUOI_", "DIEM_DANH", "NGHI"), "Truy vấn/cập nhật lich_lop_hoc, buoi_hoc, diem_danh_buoi_hoc, de_xuat_nghi_day_bu..."),
    (("HOC_PHI", "VIETQR", "PHIEU_THU", "CONG_NO", "THU_LAO", "BANG_LUONG", "DOI_SOAT"), "Truy vấn/tính toán hoa_don_hoc_phi, phieu_thu_tien, bang_luong_gia_su trong MySQL..."),
    (("THONG_BAO", "DANH_GIA", "BAO_CAO", "THONG_KE", "DASHBOARD"), "Truy vấn/tổng hợp dữ liệu báo cáo & thông báo trong MySQL..."),
)


def _che_du_lieu_nhay_cam(gia_tri, gioi_han_str: int = 80):
    """Làm sạch giá trị để hiển thị đầy đủ cấu trúc gói tin JSON mà không lộ mật khẩu hoặc làm tràn log."""
    if isinstance(gia_tri, dict):
        return {
            k: ("***" if k in _TRUONG_AN else _che_du_lieu_nhay_cam(v, gioi_han_str))
            for k, v in gia_tri.items()
        }
    if isinstance(gia_tri, list):
        if len(gia_tri) > 2:
            return [_che_du_lieu_nhay_cam(gia_tri[0], 50), f"... (+{len(gia_tri) - 1} mục nữa)"]
        return [_che_du_lieu_nhay_cam(x, 50) for x in gia_tri]
    if isinstance(gia_tri, str) and len(gia_tri) > gioi_han_str:
        return gia_tri[:gioi_han_str - 3] + "..."
    return gia_tri


def _dinh_dang_goi_yeu_cau(goi_tin_nhan: dict) -> str:
    """Hiển thị nguyên gói tin JSON nhận được từ Client (che token & mật khẩu gọn gàng)."""
    token = str(goi_tin_nhan.get("phien_token") or "")
    token_hien = (token[:10] + "...") if len(token) > 12 else token
    goi_sach = {
        "hanh_dong": goi_tin_nhan.get("hanh_dong", ""),
        "phien_token": token_hien,
        "du_lieu": _che_du_lieu_nhay_cam(goi_tin_nhan.get("du_lieu") or {}),
    }
    return json.dumps(goi_sach, ensure_ascii=False)


def _dinh_dang_goi_phan_hoi(goi_tin_tra: dict) -> str:
    """Hiển thị tóm tắt gói JSON Server gửi trả về Client."""
    dl = goi_tin_tra.get("du_lieu")
    if isinstance(dl, list):
        dl_hien = _che_du_lieu_nhay_cam(dl[:1], 45) if dl else []
        if len(dl) > 1:
            dl_hien.append(f"... tổng {len(dl)} bản ghi")
    else:
        dl_hien = _che_du_lieu_nhay_cam(dl, 60)
    goi_sach = {
        "trang_thai": goi_tin_tra.get("trang_thai"),
        "ma": goi_tin_tra.get("ma"),
        "thong_bao": goi_tin_tra.get("thong_bao"),
        "du_lieu": dl_hien,
    }
    return json.dumps(goi_sach, ensure_ascii=False)


def _mo_ta_xu_ly(hanh_dong: str) -> str:
    """Ánh xạ mã hành động sang mô tả bước xử lý Server & MySQL."""
    hd = (hanh_dong or "").upper()
    for nhom_tu, mo_ta in _MO_TA_NGHIEP_VU:
        if any(t in hd for t in nhom_tu):
            return mo_ta
    return "Định tuyến xu_ly_goi_tin() & thực thi truy vấn MySQL..."


def _tom_tat_du_lieu_tra(du_lieu) -> str:
    """Đếm số bản ghi / tóm tắt dữ liệu trả về từ MySQL."""
    if du_lieu is None:
        return "0 bản ghi"
    if isinstance(du_lieu, list):
        return f"{len(du_lieu)} bản ghi"
    if isinstance(du_lieu, dict):
        tong_list = sum(len(v) for v in du_lieu.values() if isinstance(v, list))
        if tong_list:
            return f"{tong_list} bản ghi ({len(du_lieu)} nhóm)"
        return f"1 đối tượng ({len(du_lieu)} trường)"
    return "1 giá trị"


def _dinh_dang_bytes(so_byte: int) -> str:
    return f"{so_byte} B" if so_byte < 1024 else f"{so_byte / 1024:.2f} KB"


def phuc_vu_client(ket_noi_client: socket.socket, dia_chi_client: tuple, callback_cap_nhat=None, callback_log=None):
    """
    Hàm chạy trong Thread riêng cho mỗi Client kết nối vào.
    Vòng lặp liên tục nhận gói tin → xử lý → gửi phản hồi cho đến khi Client ngắt.
    """
    dia_chi_ip = dia_chi_client[0]
    so_hieu_cong = dia_chi_client[1]
    ten_thread = threading.current_thread().name

    def _ghi_nhat_ky(thong_diep: str, loai: str = "INFO"):
        print(f"[SERVER] {thong_diep}")
        if callback_log:
            callback_log(thong_diep, loai)

    thong_tin_client = {
        "ip": dia_chi_ip,
        "cong": so_hieu_cong,
        "ten_thread": ten_thread,
        "trang_thai": "Đã kết nối",
        "tai_khoan": "Chưa đăng nhập"
    }
    with _lock_danh_sach:
        _danh_sach_client.append(thong_tin_client)

    print(f"[SERVER] ✓ Client mới kết nối: {dia_chi_ip}:{so_hieu_cong} (Thread: {ten_thread})")
    if callback_cap_nhat:
        callback_cap_nhat()

    try:
        while True:
            # ── Bước 1: Nhận và giải mã gói tin TCP từ Client ──
            goi_tin_nhan = GT.giai_goi_tin(ket_noi_client)
            if goi_tin_nhan is None:
                _ghi_nhat_ky(
                    f"[DISCONNECT] {dia_chi_ip}:{so_hieu_cong} ({ten_thread} · {thong_tin_client['tai_khoan']}) đã đóng kết nối.",
                    "INFO",
                )
                break

            t_bat_dau = time.perf_counter()
            hanh_dong = goi_tin_nhan.get("hanh_dong", "KHONG_XAC_DINH")
            kt_nhan = len(json.dumps(goi_tin_nhan, ensure_ascii=False).encode("utf-8")) + 4
            _ghi_nhat_ky(
                f"[RECV] Từ {dia_chi_ip}:{so_hieu_cong} ({ten_thread} · {thong_tin_client['tai_khoan']}) "
                f"-> Action: {hanh_dong} | Kích thước: {_dinh_dang_bytes(kt_nhan)}\n"
                f"          Gói JSON nhận: {_dinh_dang_goi_yeu_cau(goi_tin_nhan)}",
                "RECV",
            )

            # ── Bước 2: Xử lý nghiệp vụ & truy vấn MySQL thay cho Client ──
            _ghi_nhat_ky(f"[PROCESS] {ten_thread} -> Bộ điều phối xu_ly_goi_tin() -> {_mo_ta_xu_ly(hanh_dong)}", "PROCESS")
            bat_dau_ghi_sql()
            try:
                goi_tin_tra_loi = xu_ly_goi_tin(goi_tin_nhan, dia_chi_ip)
            except Exception as loi_ht:
                print(f"[SERVER] [LOI] Ngoại lệ hệ thống khi xử lý {hanh_dong} ({ten_thread}): {loi_ht}")
                goi_tin_tra_loi = GT.tao_goi_phan_hoi(
                    GT.MA_LOI_MAY_CHU,
                    f"Lỗi hệ thống máy chủ khi xử lý '{hanh_dong}': {loi_ht}",
                )
            finally:
                ds_sql = lay_va_xoa_sql_da_ghi()

            so_cau_sql = sum(1 for s in ds_sql if s.get("loai") in ("SQL", "SQL_ERR"))
            tong_ms_sql = sum(float(s.get("ms") or 0.0) for s in ds_sql)
            print(f"[SERVER] [SQL] {ten_thread} ({hanh_dong}) -> {so_cau_sql} câu SQL ({tong_ms_sql:.1f} ms)")
            if callback_log:
                callback_log(
                    f"[SQL_TRACE] {ten_thread} -> {json.dumps(ds_sql, ensure_ascii=False)}",
                    "SQL",
                )

            # Cập nhật thông tin tài khoản vào danh sách nếu vừa đăng nhập/đăng xuất
            if hanh_dong == GT.HANH_DONG_DANG_NHAP and goi_tin_tra_loi.get("ma") == GT.MA_THANH_CONG:
                du_lieu_tai_khoan = goi_tin_tra_loi.get("du_lieu", {})
                thong_tin_client["tai_khoan"] = du_lieu_tai_khoan.get("ten_dang_nhap", "?")
                thong_tin_client["trang_thai"] = "Đang hoạt động"
                if callback_cap_nhat:
                    callback_cap_nhat()
            elif hanh_dong == GT.HANH_DONG_DANG_XUAT and goi_tin_tra_loi.get("ma") == GT.MA_THANH_CONG:
                thong_tin_client["tai_khoan"] = "Chưa đăng nhập"
                thong_tin_client["trang_thai"] = "Đã kết nối"
                if callback_cap_nhat:
                    callback_cap_nhat()

            # ── Bước 3: Đóng gói và gửi phản hồi về Client ──
            goi_bytes_tra_loi = GT.dong_goi_tin(goi_tin_tra_loi)
            ket_noi_client.sendall(goi_bytes_tra_loi)
            thoi_gian_ms = (time.perf_counter() - t_bat_dau) * 1000
            ma_ph = int(goi_tin_tra_loi.get("ma", 200))
            loai_gui = "LOI" if ma_ph >= 500 else ("CANH_BAO" if ma_ph >= 400 else "SEND")
            tom_tat_kq = _tom_tat_du_lieu_tra(goi_tin_tra_loi.get("du_lieu"))
            _ghi_nhat_ky(
                f"[SEND] Trả về {ten_thread} ({dia_chi_ip}:{so_hieu_cong}) -> Mã {ma_ph} "
                f"| {tom_tat_kq} ({_dinh_dang_bytes(len(goi_bytes_tra_loi))}) | {thoi_gian_ms:.1f} ms\n"
                f"          Gói JSON trả: {_dinh_dang_goi_phan_hoi(goi_tin_tra_loi)}",
                loai_gui,
            )

    except (ConnectionResetError, BrokenPipeError, OSError) as loi:
        _ghi_nhat_ky(f"[LOI] Mất kết nối từ {dia_chi_ip}:{so_hieu_cong} ({ten_thread}): {loi}", "LOI")
    finally:
        with _lock_danh_sach:
            if thong_tin_client in _danh_sach_client:
                _danh_sach_client.remove(thong_tin_client)
        ket_noi_client.close()
        print(f"[SERVER] Socket {dia_chi_ip}:{so_hieu_cong} đã đóng.")
        if callback_cap_nhat:
            callback_cap_nhat()


def lay_danh_sach_client() -> list[dict]:
    """Trả về bản sao danh sách Client đang kết nối (cho Dashboard)."""
    with _lock_danh_sach:
        return list(_danh_sach_client)

