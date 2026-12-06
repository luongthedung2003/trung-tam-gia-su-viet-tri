# =============================================================================
# TIỆN ÍCH ĐỊNH TUYẾN THÔNG BÁO - CLIENT/UTILS/DIEU_HUONG_THONG_BAO.PY
# Mô tả: Suy ra màn hình chức năng tương ứng với từng thông báo theo vai trò,
#        phục vụ bấm vào thông báo → mở đúng màn hình và hiện cảnh báo tại menu.
# =============================================================================


def xac_dinh_menu_tu_thong_bao(tb: dict, vai_tro: str) -> str:
    """Trả về tên menu mục tiêu khi người dùng bấm vào một thông báo."""
    van_ban = f"{tb.get('tieu_de', '')} {tb.get('noi_dung', '')}".lower()
    loai = str(tb.get("loai_thong_bao") or "").lower()

    if vai_tro == "gia_su":
        if any(k in van_ban for k in ("cấp tài khoản", "tài khoản", "chúc mừng", "duyệt chính thức")):
            return "Thông báo"
        if any(k in van_ban for k in ("bổ sung", "minh chứng", "cập nhật hồ sơ", "tạm khóa")):
            return "Cập nhật / Bổ sung hồ sơ"
        if "chuyên môn" in van_ban:
            return "Thông tin cá nhân"
        if any(k in van_ban for k in ("báo bận", "dạy bù", "đề xuất nghỉ", "nghỉ/dạy bù")):
            return "Lịch nghỉ / Dạy bù"
        if any(k in van_ban for k in ("phân công", "đề xuất nhận lớp", "nhận lớp")):
            return "Đề xuất nhận lớp"
        if any(k in van_ban for k in ("thù lao", "lương", "chi trả")):
            return "Thù lao"
        if loai == "lich_hoc" or any(k in van_ban for k in ("lịch dạy", "buổi dạy", "buổi học", "lịch học")):
            return "Lịch dạy theo tuần"
        return "Thông báo"

    if vai_tro == "qlgs":
        if "chuyên môn" in van_ban:
            return "Chuyên môn gia sư"
        if "ứng viên" in van_ban:
            return "Ứng viên gia sư"
        return "Hồ sơ gia sư"

    if vai_tro == "dao_tao":
        if any(k in van_ban for k in ("chờ xếp lớp", "hợp đồng mới", "tổ chức lớp", "xếp lớp")):
            return "Học viên chờ xếp lớp"
        if any(k in van_ban for k in ("báo bận", "đề xuất dạy bù", "xin nghỉ")):
            return "Yêu cầu nghỉ / dạy bù"
        if any(k in van_ban for k in ("buổi học", "dạy bù", "lịch học")):
            return "Buổi học & Nghỉ / Dạy bù"
        return "Theo dõi học tập"

    if vai_tro == "phu_huynh":
        if any(k in van_ban for k in ("cấp tài khoản", "tài khoản", "chào mừng")):
            return "Thông báo"
        if loai == "hoc_phi" or any(k in van_ban for k in ("học phí", "hóa đơn", "công nợ", "vietqr")):
            return "Khoản phải đóng & Công nợ"
        if any(k in van_ban for k in ("điểm", "kết quả", "điểm danh")):
            return "Kết quả học tập"
        if any(k in van_ban for k in ("xếp lớp", "vào lớp", "chuyển lớp")):
            return "Lớp học của học viên"
        if loai == "lich_hoc" or any(k in van_ban for k in ("thời khóa biểu", "lịch học", "buổi học", "nghỉ", "dạy bù")):
            return "Thời khóa biểu"
        return "Thông báo"

    if vai_tro == "hoc_vien":
        if any(k in van_ban for k in ("cấp tài khoản", "tài khoản", "chào mừng")):
            return "Thông báo"
        if any(k in van_ban for k in ("điểm", "kết quả", "điểm danh")):
            return "Kết quả học tập"
        if any(k in van_ban for k in ("xếp lớp", "vào lớp", "chuyển lớp")):
            return "Lớp học của tôi"
        if loai == "lich_hoc" or any(k in van_ban for k in ("thời khóa biểu", "lịch học", "buổi học", "nghỉ", "dạy bù")):
            return "Thời khóa biểu"
        return "Thông báo"

    if vai_tro == "ke_toan":
        if any(k in van_ban for k in ("thù lao", "lương")):
            return "Tổng hợp & Tính thù lao"
        return "Khoản phải thu & Phiếu thu"

    if vai_tro == "cskh":
        return "Danh sách nhu cầu"

    if vai_tro == "giam_doc":
        return "Dashboard điều hành"

    if vai_tro == "admin":
        return "Nhật ký hệ thống"

    return "Tổng quan"

