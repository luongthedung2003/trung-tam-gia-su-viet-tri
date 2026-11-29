# =============================================================================
# MODEL: NHU CẦU TUYỂN SINH - SERVER/MODELS/NHU_CAU.PY
# =============================================================================


class NhuCauTuyenSinh:
    """Lớp Model đại diện cho 1 bản ghi nhu cầu tuyển sinh (lead)."""

    TRANG_THAI = {
        "moi_tiep_nhan":      "Mới Tiếp Nhận",
        "dang_tu_van":        "Đang Tư Vấn",
        "da_chot":            "Đã Chốt",
        "khong_thanh_cong":   "Không Thành Công"
    }

    HINH_THUC_HOC = {
        "1_kem_1":       "1 Kèm 1",
        "online":        "Online",
        "tai_trung_tam": "Tại Trung Tâm"
    }

    def __init__(self, ma_nhu_cau, ma_phu_huynh, ten_hoc_vien_du_tuyen,
                 ma_khoi, ma_mon, muc_tieu_hoc_tap=None,
                 hinh_thuc_hoc="tai_trung_tam", so_buoi_tuan=2,
                 khung_gio_mong_muon=None, hoc_phi_du_kien=None,
                 kenh_tiep_nhan="cong_online", ma_nhan_vien_cskh=None,
                 trang_thai="moi_tiep_nhan", ngay_tao=None,
                 ho_ten_phu_huynh=None, sdt_phu_huynh=None,
                 email_phu_huynh=None, dia_chi_phu_huynh=None,
                 ten_nhan_vien_cskh=None, ghi_chu_tu_van=None):
        self.ma_nhu_cau             = ma_nhu_cau
        self.ma_phu_huynh           = ma_phu_huynh
        self.ten_hoc_vien_du_tuyen  = ten_hoc_vien_du_tuyen
        self.ma_khoi                = ma_khoi
        self.ma_mon                 = ma_mon
        self.muc_tieu_hoc_tap       = muc_tieu_hoc_tap
        self.hinh_thuc_hoc          = "tai_trung_tam" if hinh_thuc_hoc in (None, "", "nhom_nho") else hinh_thuc_hoc
        self.so_buoi_tuan           = so_buoi_tuan
        self.khung_gio_mong_muon    = khung_gio_mong_muon
        self.hoc_phi_du_kien        = hoc_phi_du_kien
        self.kenh_tiep_nhan         = kenh_tiep_nhan
        self.ma_nhan_vien_cskh      = ma_nhan_vien_cskh
        self.trang_thai             = trang_thai
        self.ngay_tao               = ngay_tao
        self.ho_ten_phu_huynh       = ho_ten_phu_huynh
        self.sdt_phu_huynh          = sdt_phu_huynh
        self.email_phu_huynh        = email_phu_huynh
        self.dia_chi_phu_huynh      = dia_chi_phu_huynh
        self.ten_nhan_vien_cskh     = ten_nhan_vien_cskh
        self.ghi_chu_tu_van         = ghi_chu_tu_van

    def thanh_dict(self) -> dict:
        return {
            "ma_nhu_cau":             self.ma_nhu_cau,
            "ma_phu_huynh":           self.ma_phu_huynh,
            "ten_hoc_vien_du_tuyen":  self.ten_hoc_vien_du_tuyen,
            "ma_khoi":                self.ma_khoi,
            "ma_mon":                 self.ma_mon,
            "muc_tieu_hoc_tap":       self.muc_tieu_hoc_tap,
            "hinh_thuc_hoc":          self.hinh_thuc_hoc,
            "ten_hinh_thuc":          self.HINH_THUC_HOC.get(self.hinh_thuc_hoc, self.hinh_thuc_hoc),
            "so_buoi_tuan":           self.so_buoi_tuan,
            "khung_gio_mong_muon":    self.khung_gio_mong_muon,
            "hoc_phi_du_kien":        float(self.hoc_phi_du_kien) if self.hoc_phi_du_kien else None,
            "kenh_tiep_nhan":         self.kenh_tiep_nhan,
            "ma_nhan_vien_cskh":      self.ma_nhan_vien_cskh,
            "trang_thai":             self.trang_thai,
            "ten_trang_thai":         self.TRANG_THAI.get(self.trang_thai, self.trang_thai),
            "ngay_tao":               str(self.ngay_tao) if self.ngay_tao else None,
            "ho_ten_phu_huynh":       self.ho_ten_phu_huynh,
            "sdt_phu_huynh":          self.sdt_phu_huynh,
            "email_phu_huynh":        self.email_phu_huynh,
            "dia_chi_phu_huynh":      self.dia_chi_phu_huynh,
            "ten_nhan_vien_cskh":     self.ten_nhan_vien_cskh,
            "ghi_chu_tu_van":         self.ghi_chu_tu_van,
        }

    @classmethod
    def tu_dong_du_lieu(cls, dong: dict) -> "NhuCauTuyenSinh":
        return cls(
            ma_nhu_cau=dong.get("ma_nhu_cau"),
            ma_phu_huynh=dong.get("ma_phu_huynh"),
            ten_hoc_vien_du_tuyen=dong.get("ten_hoc_vien_du_tuyen"),
            ma_khoi=dong.get("ma_khoi"),
            ma_mon=dong.get("ma_mon"),
            muc_tieu_hoc_tap=dong.get("muc_tieu_hoc_tap"),
            hinh_thuc_hoc=dong.get("hinh_thuc_hoc", "tai_trung_tam"),
            so_buoi_tuan=dong.get("so_buoi_tuan", 2),
            khung_gio_mong_muon=dong.get("khung_gio_mong_muon"),
            hoc_phi_du_kien=dong.get("hoc_phi_du_kien"),
            kenh_tiep_nhan=dong.get("kenh_tiep_nhan", "cong_online"),
            ma_nhan_vien_cskh=dong.get("ma_nhan_vien_cskh"),
            trang_thai=dong.get("trang_thai", "moi_tiep_nhan"),
            ngay_tao=dong.get("ngay_tao"),
            ho_ten_phu_huynh=dong.get("ho_ten_phu_huynh"),
            sdt_phu_huynh=dong.get("sdt_phu_huynh"),
            email_phu_huynh=dong.get("email_phu_huynh"),
            dia_chi_phu_huynh=dong.get("dia_chi_phu_huynh"),
            ten_nhan_vien_cskh=dong.get("ten_nhan_vien_cskh"),
            ghi_chu_tu_van=dong.get("ghi_chu_tu_van"),
        )

    def __repr__(self):
        return f"<NhuCau {self.ma_nhu_cau} | {self.ten_hoc_vien_du_tuyen} | {self.trang_thai}>"

