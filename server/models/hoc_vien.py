# =============================================================================
# MODEL: HỌC VIÊN - SERVER/MODELS/HOC_VIEN.PY
# =============================================================================


class HocVien:
    """Lớp Model đại diện cho 1 bản ghi học viên."""

    TRANG_THAI = {
        "dang_hoc":    "Đang Học",
        "tam_dung":    "Tạm Dừng",
        "da_thoi_hoc": "Đã Thôi Học"
    }

    HOC_LUC = {
        "gioi":       "Giỏi",
        "kha":        "Khá",
        "trung_binh": "Trung Bình",
        "yeu_kem":    "Yếu Kém"
    }

    def __init__(self, ma_hoc_vien, ma_phu_huynh, ho_ten_hoc_vien,
                 ngay_sinh=None, gioi_tinh="nam", truong_hoc=None,
                 ma_khoi=None, hoc_luc_hien_tai="trung_binh",
                 ghi_chu_tinh_cach=None, ngay_nhap_hoc=None,
                 trang_thai="dang_hoc", ma_tai_khoan=None,
                 ten_dang_nhap=None, sdt_phu_huynh=None):
        self.ma_hoc_vien        = ma_hoc_vien
        self.ma_phu_huynh       = ma_phu_huynh
        self.ho_ten_hoc_vien    = ho_ten_hoc_vien
        self.ngay_sinh          = ngay_sinh
        self.gioi_tinh          = gioi_tinh
        self.truong_hoc         = truong_hoc
        self.ma_khoi            = ma_khoi
        self.hoc_luc_hien_tai   = hoc_luc_hien_tai
        self.ghi_chu_tinh_cach  = ghi_chu_tinh_cach
        self.ngay_nhap_hoc      = ngay_nhap_hoc
        self.trang_thai         = trang_thai
        self.ma_tai_khoan       = ma_tai_khoan
        self.ten_dang_nhap      = ten_dang_nhap
        self.sdt_phu_huynh      = sdt_phu_huynh

    def thanh_dict(self) -> dict:
        return {
            "ma_hoc_vien":       self.ma_hoc_vien,
            "ma_phu_huynh":      self.ma_phu_huynh,
            "ma_tai_khoan":      self.ma_tai_khoan,
            "ten_dang_nhap":     self.ten_dang_nhap,
            "sdt_phu_huynh":     self.sdt_phu_huynh,
            "ho_ten_hoc_vien":   self.ho_ten_hoc_vien,
            "ngay_sinh":         str(self.ngay_sinh) if self.ngay_sinh else None,
            "gioi_tinh":         self.gioi_tinh,
            "truong_hoc":        self.truong_hoc,
            "ma_khoi":           self.ma_khoi,
            "hoc_luc_hien_tai":  self.hoc_luc_hien_tai,
            "ten_hoc_luc":       self.HOC_LUC.get(self.hoc_luc_hien_tai, self.hoc_luc_hien_tai),
            "ghi_chu_tinh_cach": self.ghi_chu_tinh_cach,
            "ngay_nhap_hoc":     str(self.ngay_nhap_hoc) if self.ngay_nhap_hoc else None,
            "trang_thai":        self.trang_thai,
            "ten_trang_thai":    self.TRANG_THAI.get(self.trang_thai, self.trang_thai)
        }

    @classmethod
    def tu_dong_du_lieu(cls, dong: dict) -> "HocVien":
        return cls(
            ma_hoc_vien=dong.get("ma_hoc_vien"),
            ma_phu_huynh=dong.get("ma_phu_huynh"),
            ho_ten_hoc_vien=dong.get("ho_ten_hoc_vien"),
            ngay_sinh=dong.get("ngay_sinh"),
            gioi_tinh=dong.get("gioi_tinh", "nam"),
            truong_hoc=dong.get("truong_hoc"),
            ma_khoi=dong.get("ma_khoi"),
            hoc_luc_hien_tai=dong.get("hoc_luc_hien_tai", "trung_binh"),
            ghi_chu_tinh_cach=dong.get("ghi_chu_tinh_cach"),
            ngay_nhap_hoc=dong.get("ngay_nhap_hoc"),
            trang_thai=dong.get("trang_thai", "dang_hoc"),
            ma_tai_khoan=dong.get("ma_tai_khoan"),
            ten_dang_nhap=dong.get("ten_dang_nhap"),
            sdt_phu_huynh=dong.get("sdt_phu_huynh"),
        )

    def __repr__(self):
        return f"<HocVien {self.ma_hoc_vien} | {self.ho_ten_hoc_vien}>"

