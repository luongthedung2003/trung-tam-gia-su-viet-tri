# =============================================================================
# MODEL: TÀI KHOẢN NGƯỜI DÙNG - SERVER/MODELS/TAI_KHOAN.PY
# Mô tả: Lớp đối tượng đại diện cho bảng tai_khoan_nguoi_dung trong CSDL.
#        Chứa dữ liệu và phương thức tiện ích, KHÔNG truy cập DB trực tiếp.
# =============================================================================


class TaiKhoan:
    """Lớp Model đại diện cho 1 bản ghi tài khoản người dùng."""

    # Danh sách vai trò hợp lệ trong hệ thống
    VAI_TRO_HOP_LE = [
        "admin", "giam_doc", "cskh", "dao_tao",
        "qlgs", "ke_toan", "gia_su", "phu_huynh", "hoc_vien"
    ]

    # Tên hiển thị tiếng Việt cho từng vai trò
    TEN_VAI_TRO = {
        "admin":      "Quản Trị Viên",
        "giam_doc":   "Giám Đốc",
        "cskh":       "Chuyên Viên CSKH",
        "dao_tao":    "Phòng Đào Tạo",
        "qlgs":       "Quản Lý Gia Sư",
        "ke_toan":    "Kế Toán",
        "gia_su":     "Gia Sư",
        "phu_huynh":  "Phụ Huynh",
        "hoc_vien":   "Học Viên"
    }

    def __init__(self, ma_nguoi_dung: str, ten_dang_nhap: str,
                 mat_khau_hash: str, vai_tro: str,
                 trang_thai: str = "hoat_dong", ngay_tao: str = None):
        self.ma_nguoi_dung = ma_nguoi_dung
        self.ten_dang_nhap = ten_dang_nhap
        self.mat_khau_hash = mat_khau_hash
        self.vai_tro       = vai_tro
        self.trang_thai    = trang_thai
        self.ngay_tao      = ngay_tao

    def la_hoat_dong(self) -> bool:
        """Kiểm tra tài khoản có đang hoạt động không."""
        return self.trang_thai == "hoat_dong"

    def lay_ten_vai_tro_viet(self) -> str:
        """Trả về tên vai trò tiếng Việt."""
        return self.TEN_VAI_TRO.get(self.vai_tro, self.vai_tro)

    def thanh_dict(self) -> dict:
        """Chuyển đổi thành dict (không bao gồm mật khẩu hash - bảo mật)."""
        return {
            "ma_nguoi_dung": self.ma_nguoi_dung,
            "ten_dang_nhap": self.ten_dang_nhap,
            "vai_tro":       self.vai_tro,
            "ten_vai_tro":   self.lay_ten_vai_tro_viet(),
            "trang_thai":    self.trang_thai,
            "ngay_tao":      str(self.ngay_tao) if self.ngay_tao else None
        }

    @classmethod
    def tu_dong_du_lieu(cls, dong: dict) -> "TaiKhoan":
        """Tạo đối tượng TaiKhoan từ 1 dict (kết quả truy vấn MySQL)."""
        return cls(
            ma_nguoi_dung=dong.get("ma_nguoi_dung"),
            ten_dang_nhap=dong.get("ten_dang_nhap"),
            mat_khau_hash=dong.get("mat_khau_hash"),
            vai_tro=dong.get("vai_tro"),
            trang_thai=dong.get("trang_thai", "hoat_dong"),
            ngay_tao=dong.get("ngay_tao")
        )

    def __repr__(self):
        return f"<TaiKhoan {self.ma_nguoi_dung} | {self.vai_tro} | {self.trang_thai}>"

