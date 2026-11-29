# =============================================================================
# MODEL: GIA SƯ - SERVER/MODELS/GIA_SU.PY
# =============================================================================


class GiaSu:
    """Lớp Model đại diện cho 1 bản ghi hồ sơ gia sư."""

    TRANG_THAI = {
        "ung_vien_moi":    "Ứng Viên Mới",
        "cho_phong_van":   "Chờ Phỏng Vấn",
        "chinh_thuc":      "Chính Thức",
        "tam_khoa":        "Tạm Khóa",
        "khong_dat":       "Không Đạt"
    }

    TRINH_DO = {
        "sinh_vien":          "Sinh Viên",
        "cu_nhan_su_pham":    "Cử Nhân Sư Phạm",
        "thac_si":            "Thạc Sĩ",
        "giao_vien_truong":   "Giáo Viên Trường"
    }

    def __init__(self, ma_gia_su, ma_nguoi_dung, ho_ten_gia_su,
                 so_dien_thoai, email=None, cccd=None,
                 trinh_do="sinh_vien", truong_dao_tao=None,
                 chuyen_nganh=None, kinh_nghiem_nam=1,
                 diem_day_thu_15p=None, diem_danh_gia_tb=5.0,
                 trang_thai="ung_vien_moi", ngay_ky_hop_dong=None,
                 trang_thai_bo_sung="binh_thuong", ghi_chu_bo_sung=None,
                 so_minh_chung=0, so_minh_chung_cho=0,
                 ten_dang_nhap=None):
        self.ma_gia_su           = ma_gia_su
        self.ma_nguoi_dung       = ma_nguoi_dung
        self.ho_ten_gia_su       = ho_ten_gia_su
        self.so_dien_thoai       = so_dien_thoai
        self.email               = email
        self.cccd                = cccd
        self.trinh_do            = trinh_do
        self.truong_dao_tao      = truong_dao_tao
        self.chuyen_nganh        = chuyen_nganh
        self.kinh_nghiem_nam     = kinh_nghiem_nam
        self.diem_day_thu_15p    = diem_day_thu_15p
        self.diem_danh_gia_tb    = diem_danh_gia_tb
        self.trang_thai          = trang_thai
        self.ngay_ky_hop_dong    = ngay_ky_hop_dong
        self.trang_thai_bo_sung  = trang_thai_bo_sung or "binh_thuong"
        self.ghi_chu_bo_sung     = ghi_chu_bo_sung
        self.so_minh_chung       = int(so_minh_chung or 0)
        self.so_minh_chung_cho   = int(so_minh_chung_cho or 0)
        self.ten_dang_nhap       = ten_dang_nhap

    def thanh_dict(self) -> dict:
        return {
            "ma_gia_su":          self.ma_gia_su,
            "ma_nguoi_dung":      self.ma_nguoi_dung,
            "ten_dang_nhap":      self.ten_dang_nhap,
            "ho_ten_gia_su":      self.ho_ten_gia_su,
            "so_dien_thoai":      self.so_dien_thoai,
            "email":              self.email,
            "cccd":               self.cccd,
            "trinh_do":           self.trinh_do,
            "ten_trinh_do":       self.TRINH_DO.get(self.trinh_do, self.trinh_do),
            "truong_dao_tao":     self.truong_dao_tao,
            "chuyen_nganh":       self.chuyen_nganh,
            "kinh_nghiem_nam":    self.kinh_nghiem_nam,
            "diem_day_thu_15p":   float(self.diem_day_thu_15p) if self.diem_day_thu_15p else None,
            "diem_danh_gia_tb":   float(self.diem_danh_gia_tb),
            "trang_thai":         self.trang_thai,
            "ten_trang_thai":     self.TRANG_THAI.get(self.trang_thai, self.trang_thai),
            "ngay_ky_hop_dong":   str(self.ngay_ky_hop_dong) if self.ngay_ky_hop_dong else None,
            "trang_thai_bo_sung": self.trang_thai_bo_sung,
            "ghi_chu_bo_sung":    self.ghi_chu_bo_sung,
            "so_minh_chung":      self.so_minh_chung,
            "so_minh_chung_cho":  self.so_minh_chung_cho,
        }

    @classmethod
    def tu_dong_du_lieu(cls, dong: dict) -> "GiaSu":
        return cls(
            ma_gia_su=dong.get("ma_gia_su"),
            ma_nguoi_dung=dong.get("ma_nguoi_dung"),
            ho_ten_gia_su=dong.get("ho_ten_gia_su"),
            so_dien_thoai=dong.get("so_dien_thoai"),
            email=dong.get("email"),
            cccd=dong.get("cccd"),
            trinh_do=dong.get("trinh_do", "sinh_vien"),
            truong_dao_tao=dong.get("truong_dao_tao"),
            chuyen_nganh=dong.get("chuyen_nganh"),
            kinh_nghiem_nam=dong.get("kinh_nghiem_nam", 1),
            diem_day_thu_15p=dong.get("diem_day_thu_15p"),
            diem_danh_gia_tb=dong.get("diem_danh_gia_tb", 5.0),
            trang_thai=dong.get("trang_thai", "ung_vien_moi"),
            ngay_ky_hop_dong=dong.get("ngay_ky_hop_dong"),
            trang_thai_bo_sung=dong.get("trang_thai_bo_sung", "binh_thuong"),
            ghi_chu_bo_sung=dong.get("ghi_chu_bo_sung"),
            so_minh_chung=dong.get("so_minh_chung", 0),
            so_minh_chung_cho=dong.get("so_minh_chung_cho", 0),
            ten_dang_nhap=dong.get("ten_dang_nhap"),
        )

    def __repr__(self):
        return f"<GiaSu {self.ma_gia_su} | {self.ho_ten_gia_su} | {self.trang_thai}>"

