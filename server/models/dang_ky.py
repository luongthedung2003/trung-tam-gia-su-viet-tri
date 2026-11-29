# =============================================================================
# MODEL: ĐĂNG KÝ NHẬP HỌC - SERVER/MODELS/DANG_KY.PY
# =============================================================================


class DangKyNhapHoc:
    """Lớp Model đại diện cho 1 bản ghi hợp đồng đăng ký nhập học."""

    TRANG_THAI = {
        "cho_xep_lop": "Chờ Xếp Lớp",
        "da_vao_lop":  "Đã Vào Lớp",
        "da_huy":      "Đã Hủy"
    }

    HINH_THUC = {
        "tai_trung_tam": "Tại Trung Tâm",
        "online":        "Online",
        "1_kem_1":       "1 Kèm 1"
    }

    def __init__(self, ma_dang_ky: str, ma_nhu_cau: str, ma_hoc_vien: str,
                 ma_khoi: str, ma_mon: str, ma_nhan_vien_tu_van: str = None,
                 ngay_dang_ky: str = None, ngay_du_kien_bat_dau: str = None,
                 muc_phi_thoa_thuan: float = 0, so_buoi_tuan: int = 2,
                 thoi_luong_moi_buoi: int = 90, hinh_thuc_hoc: str = "tai_trung_tam",
                 dia_diem_hoc: str = None, dieu_khoan_cam_ket: str = None,
                 trang_thai_hop_dong: str = "cho_xep_lop", ngay_tao: str = None,
                 ho_ten_hoc_vien: str = None,
                 ten_dang_nhap_ph: str = None, ten_dang_nhap_hv: str = None,
                 ho_ten_phu_huynh: str = None, so_dien_thoai_ph: str = None,
                 khung_gio_mong_muon: str = None, muc_tieu_hoc_tap: str = None):
        self.ma_dang_ky           = ma_dang_ky
        self.ma_nhu_cau           = ma_nhu_cau
        self.ma_hoc_vien          = ma_hoc_vien
        self.ma_khoi              = ma_khoi
        self.ma_mon               = ma_mon
        self.ma_nhan_vien_tu_van  = ma_nhan_vien_tu_van
        self.ngay_dang_ky         = ngay_dang_ky
        self.ngay_du_kien_bat_dau = ngay_du_kien_bat_dau
        self.muc_phi_thoa_thuan   = muc_phi_thoa_thuan
        self.so_buoi_tuan         = so_buoi_tuan
        self.thoi_luong_moi_buoi  = thoi_luong_moi_buoi
        self.hinh_thuc_hoc        = "tai_trung_tam" if hinh_thuc_hoc in (None, "", "nhom_nho") else hinh_thuc_hoc
        self.dia_diem_hoc         = dia_diem_hoc
        self.dieu_khoan_cam_ket   = dieu_khoan_cam_ket
        self.trang_thai_hop_dong  = trang_thai_hop_dong
        self.ngay_tao             = ngay_tao
        self.ho_ten_hoc_vien      = ho_ten_hoc_vien
        self.ten_dang_nhap_ph     = ten_dang_nhap_ph
        self.ten_dang_nhap_hv     = ten_dang_nhap_hv
        self.ho_ten_phu_huynh     = ho_ten_phu_huynh
        self.so_dien_thoai_ph     = so_dien_thoai_ph
        self.khung_gio_mong_muon  = khung_gio_mong_muon
        self.muc_tieu_hoc_tap     = muc_tieu_hoc_tap

    def thanh_dict(self) -> dict:
        return {
            "ma_dang_ky":           self.ma_dang_ky,
            "ma_nhu_cau":           self.ma_nhu_cau,
            "ma_hoc_vien":          self.ma_hoc_vien,
            "ho_ten_hoc_vien":      self.ho_ten_hoc_vien or "",
            "ma_khoi":              self.ma_khoi,
            "ma_mon":               self.ma_mon,
            "ma_nhan_vien_tu_van":  self.ma_nhan_vien_tu_van,
            "ngay_dang_ky":         str(self.ngay_dang_ky) if self.ngay_dang_ky else None,
            "ngay_du_kien_bat_dau": str(self.ngay_du_kien_bat_dau) if self.ngay_du_kien_bat_dau else None,
            "muc_phi_thoa_thuan":   float(self.muc_phi_thoa_thuan or 0),
            "so_buoi_tuan":         self.so_buoi_tuan,
            "thoi_luong_moi_buoi":  self.thoi_luong_moi_buoi,
            "hinh_thuc_hoc":        self.hinh_thuc_hoc,
            "ten_hinh_thuc":        self.HINH_THUC.get(self.hinh_thuc_hoc, self.hinh_thuc_hoc),
            "dia_diem_hoc":         self.dia_diem_hoc,
            "dieu_khoan_cam_ket":   self.dieu_khoan_cam_ket,
            "trang_thai_hop_dong":  self.trang_thai_hop_dong,
            "ten_trang_thai":       self.TRANG_THAI.get(self.trang_thai_hop_dong, self.trang_thai_hop_dong),
            "ngay_tao":             str(self.ngay_tao) if self.ngay_tao else None,
            "ten_dang_nhap_ph":     self.ten_dang_nhap_ph,
            "ten_dang_nhap_hv":     self.ten_dang_nhap_hv,
            "ho_ten_phu_huynh":     self.ho_ten_phu_huynh,
            "so_dien_thoai_ph":     self.so_dien_thoai_ph,
            "khung_gio_mong_muon":  self.khung_gio_mong_muon,
            "muc_tieu_hoc_tap":     self.muc_tieu_hoc_tap,
        }

    @classmethod
    def tu_dong_du_lieu(cls, dong: dict) -> "DangKyNhapHoc":
        return cls(
            ma_dang_ky=dong.get("ma_dang_ky"),
            ma_nhu_cau=dong.get("ma_nhu_cau"),
            ma_hoc_vien=dong.get("ma_hoc_vien"),
            ma_khoi=dong.get("ma_khoi"),
            ma_mon=dong.get("ma_mon"),
            ma_nhan_vien_tu_van=dong.get("ma_nhan_vien_tu_van"),
            ngay_dang_ky=dong.get("ngay_dang_ky"),
            ngay_du_kien_bat_dau=dong.get("ngay_du_kien_bat_dau"),
            muc_phi_thoa_thuan=dong.get("muc_phi_thoa_thuan", 0),
            so_buoi_tuan=dong.get("so_buoi_tuan", 2),
            thoi_luong_moi_buoi=dong.get("thoi_luong_moi_buoi", 90),
            hinh_thuc_hoc=dong.get("hinh_thuc_hoc", "tai_trung_tam"),
            dia_diem_hoc=dong.get("dia_diem_hoc"),
            dieu_khoan_cam_ket=dong.get("dieu_khoan_cam_ket"),
            trang_thai_hop_dong=dong.get("trang_thai_hop_dong", "cho_xep_lop"),
            ngay_tao=dong.get("ngay_tao"),
            ho_ten_hoc_vien=dong.get("ho_ten_hoc_vien"),
            ten_dang_nhap_ph=dong.get("ten_dang_nhap_ph"),
            ten_dang_nhap_hv=dong.get("ten_dang_nhap_hv"),
            ho_ten_phu_huynh=dong.get("ho_ten_phu_huynh"),
            so_dien_thoai_ph=dong.get("so_dien_thoai_ph"),
            khung_gio_mong_muon=dong.get("khung_gio_mong_muon"),
            muc_tieu_hoc_tap=dong.get("muc_tieu_hoc_tap"),
        )

