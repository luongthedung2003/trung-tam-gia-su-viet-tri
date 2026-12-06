# =============================================================================
# CLIENT MODEL: PHIÊN ĐĂNG NHẬP - CLIENT/MODELS/PHIEN_DANG_NHAP.PY
# Mô tả: DTO (Data Transfer Object) lưu trạng thái phiên làm việc
#        của người dùng trên Client. KHÔNG kết nối DB.
# =============================================================================


class PhienDangNhap:
    """
    Lưu trữ thông tin phiên đăng nhập hiện tại của Client.
    Singleton: 1 phiên duy nhất tồn tại trong suốt vòng đời ứng dụng Client.
    """

    _the_hien = None  # Singleton instance

    def __init__(self):
        self.phien_token: str = ""
        self.ma_nguoi_dung: str = ""
        self.ten_dang_nhap: str = ""
        self.vai_tro: str = ""
        self.ten_vai_tro: str = ""
        self.trang_thai: str = ""
        self.da_dang_nhap: bool = False
        self.quyen_ma_tran: dict[str, str] = {}

    @classmethod
    def lay_the_hien(cls) -> "PhienDangNhap":
        """Lấy instance singleton."""
        if cls._the_hien is None:
            cls._the_hien = cls()
        return cls._the_hien

    def cap_nhat_tu_phan_hoi(self, du_lieu_phan_hoi: dict):
        """Cập nhật thông tin phiên từ dữ liệu Server trả về sau đăng nhập thành công."""
        self.phien_token    = du_lieu_phan_hoi.get("phien_token", "")
        self.ma_nguoi_dung  = du_lieu_phan_hoi.get("ma_nguoi_dung", "")
        self.ten_dang_nhap  = du_lieu_phan_hoi.get("ten_dang_nhap", "")
        self.vai_tro        = du_lieu_phan_hoi.get("vai_tro", "")
        self.ten_vai_tro    = du_lieu_phan_hoi.get("ten_vai_tro", "")
        self.trang_thai     = du_lieu_phan_hoi.get("trang_thai", "")
        self.quyen_ma_tran  = du_lieu_phan_hoi.get("quyen_ma_tran") or {}
        self.da_dang_nhap   = True

    def xoa_phien(self):
        """Xóa thông tin phiên khi đăng xuất."""
        self.__init__()

    def co_quyen(self, *danh_sach_vai_tro: str) -> bool:
        """Kiểm tra vai trò hiện tại có nằm trong danh sách quyền cho phép không."""
        return self.vai_tro in danh_sach_vai_tro

    def co_quyen_chuc_nang(self, yeu_cau) -> bool:
        """Kiểm tra quyền thực tế theo ma trận phân quyền do Admin cấu hình."""
        if not self.quyen_ma_tran:
            return True
        from common.cau_hinh import du_quyen_ma_tran
        return du_quyen_ma_tran(self.quyen_ma_tran, yeu_cau)

    def __repr__(self):
        return f"<PhienDangNhap {self.ten_dang_nhap} | {self.vai_tro} | Đã đăng nhập: {self.da_dang_nhap}>"

