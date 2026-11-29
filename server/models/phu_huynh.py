# =============================================================================
# MODEL: PHỤ HUYNH - SERVER/MODELS/PHU_HUYNH.PY
# =============================================================================


class PhuHuynh:
    """Lớp Model đại diện cho 1 bản ghi phụ huynh."""

    def __init__(self, ma_phu_huynh: str, ma_nguoi_dung: str, ho_ten_phu_huynh: str,
                 so_dien_thoai: str, email: str = None, dia_chi: str = None,
                 nghe_nghiep: str = None, ngay_tao: str = None,
                 ten_dang_nhap: str = None):
        self.ma_phu_huynh     = ma_phu_huynh
        self.ma_nguoi_dung    = ma_nguoi_dung
        self.ho_ten_phu_huynh = ho_ten_phu_huynh
        self.so_dien_thoai    = so_dien_thoai
        self.email            = email
        self.dia_chi          = dia_chi
        self.nghe_nghiep      = nghe_nghiep
        self.ngay_tao         = ngay_tao
        self.ten_dang_nhap    = ten_dang_nhap

    def thanh_dict(self) -> dict:
        return {
            "ma_phu_huynh":     self.ma_phu_huynh,
            "ma_nguoi_dung":    self.ma_nguoi_dung,
            "ten_dang_nhap":    self.ten_dang_nhap,
            "ho_ten_phu_huynh": self.ho_ten_phu_huynh,
            "so_dien_thoai":    self.so_dien_thoai,
            "email":            self.email,
            "dia_chi":          self.dia_chi,
            "nghe_nghiep":      self.nghe_nghiep,
            "ngay_tao":         str(self.ngay_tao) if self.ngay_tao else None
        }

    @classmethod
    def tu_dong_du_lieu(cls, dong: dict) -> "PhuHuynh":
        return cls(
            ma_phu_huynh=dong.get("ma_phu_huynh"),
            ma_nguoi_dung=dong.get("ma_nguoi_dung"),
            ho_ten_phu_huynh=dong.get("ho_ten_phu_huynh"),
            so_dien_thoai=dong.get("so_dien_thoai"),
            email=dong.get("email"),
            dia_chi=dong.get("dia_chi"),
            nghe_nghiep=dong.get("nghe_nghiep"),
            ngay_tao=dong.get("ngay_tao"),
            ten_dang_nhap=dong.get("ten_dang_nhap"),
        )

