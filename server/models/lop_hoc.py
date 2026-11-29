# =============================================================================
# MODEL: LỚP HỌC - SERVER/MODELS/LOP_HOC.PY
# =============================================================================


class LopHoc:
    """Lớp Model đại diện cho 1 bản ghi lớp học."""

    TRANG_THAI = {
        "cho_mo_lop": "Chờ Mở Lớp",
        "dang_hoc":   "Đang Học",
        "tam_dung":   "Tạm Dừng",
        "ket_thuc":   "Kết Thúc"
    }

    HINH_THUC = {
        "tai_trung_tam": "Tại Trung Tâm",
        "online":        "Online",
        "1_kem_1":       "1 Kèm 1"
    }

    def __init__(self, ma_lop, ten_lop, ma_mon, ma_khoi,
                 si_so_toi_da=10, tong_so_buoi_du_kien=24,
                 hinh_thuc_hoc="tai_trung_tam", dia_diem_hoc=None,
                 don_gia_buoi=0, don_gia_thu_lao_gs=0,
                 ngay_khai_giang=None, ngay_ket_thuc_du_kien=None,
                 trang_thai="cho_mo_lop", ma_nhan_vien_tao=None,
                 ngay_tao=None):
        self.ma_lop                 = ma_lop
        self.ten_lop                = ten_lop
        self.ma_mon                 = ma_mon
        self.ma_khoi                = ma_khoi
        self.si_so_toi_da           = si_so_toi_da
        self.tong_so_buoi_du_kien  = int(tong_so_buoi_du_kien or 24)
        self.hinh_thuc_hoc          = "tai_trung_tam" if hinh_thuc_hoc in (None, "", "nhom_nho") else hinh_thuc_hoc
        self.dia_diem_hoc           = dia_diem_hoc
        self.don_gia_buoi           = don_gia_buoi
        self.don_gia_thu_lao_gs     = don_gia_thu_lao_gs
        self.ngay_khai_giang        = ngay_khai_giang
        self.ngay_ket_thuc_du_kien  = ngay_ket_thuc_du_kien
        self.trang_thai             = trang_thai
        self.ma_nhan_vien_tao       = ma_nhan_vien_tao
        self.ngay_tao               = ngay_tao

    def thanh_dict(self) -> dict:
        return {
            "ma_lop":                self.ma_lop,
            "ten_lop":               self.ten_lop,
            "ma_mon":                self.ma_mon,
            "ma_khoi":               self.ma_khoi,
            "si_so_toi_da":          self.si_so_toi_da,
            "tong_so_buoi_du_kien":  self.tong_so_buoi_du_kien,
            "hinh_thuc_hoc":         self.hinh_thuc_hoc,
            "ten_hinh_thuc":         self.HINH_THUC.get(self.hinh_thuc_hoc, self.hinh_thuc_hoc),
            "dia_diem_hoc":          self.dia_diem_hoc,
            "don_gia_buoi":          float(self.don_gia_buoi),
            "don_gia_thu_lao_gs":    float(self.don_gia_thu_lao_gs),
            "ngay_khai_giang":       str(self.ngay_khai_giang) if self.ngay_khai_giang else None,
            "ngay_ket_thuc_du_kien": str(self.ngay_ket_thuc_du_kien) if self.ngay_ket_thuc_du_kien else None,
            "trang_thai":            self.trang_thai,
            "ten_trang_thai":        self.TRANG_THAI.get(self.trang_thai, self.trang_thai),
            "ma_nhan_vien_tao":      self.ma_nhan_vien_tao,
            "ngay_tao":              str(self.ngay_tao) if self.ngay_tao else None
        }

    @classmethod
    def tu_dong_du_lieu(cls, dong: dict) -> "LopHoc":
        return cls(
            ma_lop=dong.get("ma_lop"),
            ten_lop=dong.get("ten_lop"),
            ma_mon=dong.get("ma_mon"),
            ma_khoi=dong.get("ma_khoi"),
            si_so_toi_da=dong.get("si_so_toi_da", 10),
            tong_so_buoi_du_kien=dong.get("tong_so_buoi_du_kien", 24),
            hinh_thuc_hoc=dong.get("hinh_thuc_hoc", "tai_trung_tam"),
            dia_diem_hoc=dong.get("dia_diem_hoc"),
            don_gia_buoi=dong.get("don_gia_buoi", 0),
            don_gia_thu_lao_gs=dong.get("don_gia_thu_lao_gs", 0),
            ngay_khai_giang=dong.get("ngay_khai_giang"),
            ngay_ket_thuc_du_kien=dong.get("ngay_ket_thuc_du_kien"),
            trang_thai=dong.get("trang_thai", "cho_mo_lop"),
            ma_nhan_vien_tao=dong.get("ma_nhan_vien_tao"),
            ngay_tao=dong.get("ngay_tao")
        )

    def __repr__(self):
        return f"<LopHoc {self.ma_lop} | {self.ten_lop} | {self.trang_thai}>"

