-- =============================================================================
-- HỆ THỐNG CƠ SỞ DỮ LIỆU TOÀN DIỆN TRUNG TÂM GIA SƯ VIỆT TRÌ (GIASUVIETRI)
-- HỌC PHẦN: LẬP TRÌNH MẠNG & THIẾT KẾ CƠ SỞ DỮ LIỆU
-- PHIÊN BẢN CHUẨN HÓA 3NF & TINH GỌN (25 BẢNG NGHIỆP VỤ CỐT LÕI)
-- =============================================================================

DROP DATABASE IF EXISTS `giasuvietri_db`;
CREATE DATABASE `giasuvietri_db` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE `giasuvietri_db`;

-- =============================================================================
-- CỤM 1: TÀI KHOẢN & NGƯỜI DÙNG (4 BẢNG)
-- =============================================================================

-- 1. BẢNG TÀI KHOẢN XÁC THỰC TẬP TRUNG
CREATE TABLE `tai_khoan_nguoi_dung` (
    `ma_nguoi_dung` VARCHAR(20) PRIMARY KEY COMMENT 'Mã tài khoản: USR001, USR002...',
    `ten_dang_nhap` VARCHAR(50) NOT NULL UNIQUE COMMENT 'Username đăng nhập hệ thống',
    `mat_khau_hash` VARCHAR(255) NOT NULL COMMENT 'Mật khẩu băm BCrypt',
    `vai_tro` ENUM('admin', 'giam_doc', 'cskh', 'dao_tao', 'qlgs', 'ke_toan', 'gia_su', 'phu_huynh', 'hoc_vien') NOT NULL COMMENT 'Vai trò hệ thống',
    `trang_thai` ENUM('hoat_dong', 'tam_khoa', 'cho_kich_hoat') DEFAULT 'hoat_dong',
    `ngay_tao` DATETIME DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 2. BẢNG NHÂN SỰ NỘI BỘ (GỒM GIÁM ĐỐC, ADMIN, CSKH, ĐÀO TẠO, QLGS, KẾ TOÁN)
CREATE TABLE `nhan_vien` (
    `ma_nhan_vien` VARCHAR(20) PRIMARY KEY COMMENT 'Mã nhân viên: NV001, GD001, ADM001...',
    `ma_tai_khoan` VARCHAR(20) NOT NULL UNIQUE COMMENT 'Khóa ngoại 1-1 tới tai_khoan_nguoi_dung',
    `ho_ten` NVARCHAR(100) NOT NULL COMMENT 'Họ và tên nhân viên',
    `phong_ban` ENUM('ban_giam_doc', 'quan_tri_he_thong', 'tuyen_sinh_cskh', 'phong_dao_tao', 'tuyen_dung_qlgs', 'ke_toan_tai_chinh') NOT NULL COMMENT 'Phòng ban nghiệp vụ',
    `chuc_vu` NVARCHAR(50) NOT NULL COMMENT 'Chức vụ: Giám đốc điều hành, Quản trị mạng, Chuyên viên CSKH...',
    `so_dien_thoai` VARCHAR(15) NOT NULL,
    `email` VARCHAR(100),
    `cccd` VARCHAR(20) NOT NULL,
    `chu_ky_so_hash` VARCHAR(255) COMMENT 'Mã hash chữ ký số phê duyệt (dành cho Giám đốc, Kế toán)',
    `ma_xac_thuc_2fa` VARCHAR(50) COMMENT 'Mã secret xác thực 2 bước 2FA TOTP (dành cho Admin)',
    `ngay_vao_lam` DATE,
    `trang_thai` ENUM('dang_lam_viec', 'nghi_phep', 'da_nghi_viec') DEFAULT 'dang_lam_viec',
    FOREIGN KEY (`ma_tai_khoan`) REFERENCES `tai_khoan_nguoi_dung`(`ma_nguoi_dung`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 3. BẢNG HỒ SƠ PHỤ HUYNH
CREATE TABLE `phu_huynh` (
    `ma_phu_huynh` VARCHAR(20) PRIMARY KEY COMMENT 'Mã phụ huynh: PH001, PH002...',
    `ma_nguoi_dung` VARCHAR(20) NULL UNIQUE COMMENT 'Khóa ngoại 1-1 tới tai_khoan_nguoi_dung (NULL khi mới gửi nhu cầu, cấp khi hoàn tất ĐK)',
    `ho_ten_phu_huynh` NVARCHAR(100) NOT NULL,
    `so_dien_thoai` VARCHAR(15) NOT NULL,
    `email` VARCHAR(100),
    `dia_chi` NVARCHAR(255),
    `nghe_nghiep` NVARCHAR(100),
    `ngay_tao` DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (`ma_nguoi_dung`) REFERENCES `tai_khoan_nguoi_dung`(`ma_nguoi_dung`) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 4. BẢNG HỒ SƠ HỌC VIÊN
CREATE TABLE `hoc_vien` (
    `ma_hoc_vien` VARCHAR(20) PRIMARY KEY COMMENT 'Mã học viên: HV001, HV002...',
    `ma_phu_huynh` VARCHAR(20) NOT NULL COMMENT 'Khóa ngoại tới phu_huynh',
    `ma_tai_khoan` VARCHAR(20) UNIQUE COMMENT 'Khóa ngoại tới tai_khoan_nguoi_dung (nếu học viên tự đăng nhập)',
    `ho_ten_hoc_vien` NVARCHAR(100) NOT NULL,
    `ngay_sinh` DATE,
    `gioi_tinh` ENUM('nam', 'nu', 'khac') DEFAULT 'nam',
    `truong_hoc` NVARCHAR(150),
    `ma_khoi` VARCHAR(10) NOT NULL COMMENT 'Khóa ngoại tới khoi_cap_do',
    `hoc_luc_hien_tai` ENUM('gioi', 'kha', 'trung_binh', 'yeu_kem') DEFAULT 'trung_binh',
    `ghi_chu_tinh_cach` NVARCHAR(255),
    `ngay_nhap_hoc` DATE,
    `trang_thai` ENUM('dang_hoc', 'tam_dung', 'da_thoi_hoc') DEFAULT 'dang_hoc',
    FOREIGN KEY (`ma_phu_huynh`) REFERENCES `phu_huynh`(`ma_phu_huynh`) ON DELETE CASCADE,
    FOREIGN KEY (`ma_tai_khoan`) REFERENCES `tai_khoan_nguoi_dung`(`ma_nguoi_dung`) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- =============================================================================
-- CỤM 2: DANH MỤC ĐÀO TẠO & CƠ SỞ VẬT CHẤT (4 BẢNG)
-- =============================================================================

-- 5. BẢNG PHÒNG HỌC VẬT LÝ
CREATE TABLE `phong_hoc` (
    `ma_phong` VARCHAR(20) PRIMARY KEY COMMENT 'Mã phòng: P101, P102, P201...',
    `ten_phong` NVARCHAR(50) NOT NULL,
    `tang` NVARCHAR(20) DEFAULT 'Tầng 1',
    `suc_chua_toi_da` INT DEFAULT 15,
    `trang_thiet_bi` NVARCHAR(255) COMMENT 'Máy lạnh, máy chiếu, bảng trượt...',
    `trang_thai` ENUM('san_sang', 'dang_hoc', 'bao_tri') DEFAULT 'san_sang',
    `ngay_tao` DATETIME DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 6. BẢNG CA HỌC CHUẨN TRONG NGÀY
CREATE TABLE `ca_hoc` (
    `ma_ca` VARCHAR(10) PRIMARY KEY COMMENT 'Mã ca: CA1, CA2, CA3...',
    `ten_ca` NVARCHAR(50) NOT NULL COMMENT 'Ca 1 (08h00 - 09h30), Ca 4 (17h30 - 19h00)...',
    `gio_bat_dau` TIME NOT NULL,
    `gio_ket_thuc` TIME NOT NULL,
    `buoi_trong_ngay` ENUM('sang', 'chieu', 'toi') NOT NULL,
    `ghi_chu` NVARCHAR(100)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 7. BẢNG KHỐI LỚP / CẤP ĐỘ (QUẢN LÝ BỞI PHÒNG ĐÀO TẠO)
CREATE TABLE `khoi_cap_do` (
    `ma_khoi` VARCHAR(10) PRIMARY KEY COMMENT 'Mã khối lớp: LOP_10, LOP_11, LOP_12, CAP_1, CAP_2, CAP_3, LUYEN_THI...',
    `ten_khoi` NVARCHAR(50) NOT NULL COMMENT 'Tên khối: Lớp 10, Lớp 11, Lớp 12, Luyện Thi Đại Học...',
    `cap_hoc` ENUM('tieu_hoc', 'thcs', 'thpt', 'luyen_thi_dai_hoc') NOT NULL,
    `don_gia_chuan_buoi` DECIMAL(12,2) DEFAULT 150000.00 COMMENT 'Học phí chuẩn Tại trung tâm / buổi',
    `don_gia_online` DECIMAL(12,2) NULL COMMENT 'Học phí tham chiếu Online / buổi',
    `don_gia_1_kem_1` DECIMAL(12,2) NULL COMMENT 'Học phí tham chiếu 1 kèm 1 / buổi',
    `trang_thai` ENUM('dang_ap_dung', 'tam_ngung') DEFAULT 'dang_ap_dung'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Bổ sung ràng buộc khóa ngoại từ hoc_vien tới khoi_cap_do
ALTER TABLE `hoc_vien` ADD CONSTRAINT `fk_hv_khoi` FOREIGN KEY (`ma_khoi`) REFERENCES `khoi_cap_do`(`ma_khoi`);

-- 8. BẢNG DANH MỤC MÔN HỌC (QUẢN LÝ BỞI PHÒNG ĐÀO TẠO)
CREATE TABLE `mon_hoc` (
    `ma_mon` VARCHAR(10) PRIMARY KEY COMMENT 'Mã môn: TOAN, LY, HOA, VAN, ANH, SINH, TIN...',
    `ten_mon` NVARCHAR(50) NOT NULL COMMENT 'Tên môn học',
    `mo_ta` NVARCHAR(255) COMMENT 'Mô tả khung chương trình đào tạo',
    `so_buoi_chuan` INT DEFAULT 24 COMMENT 'Tổng số buổi chuẩn của 1 khóa',
    `so_buoi_tuan_chuan` INT DEFAULT 2 COMMENT 'Số buổi/tuần mặc định',
    `trang_thai` ENUM('dang_day', 'tam_ngung') DEFAULT 'dang_day'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- =============================================================================
-- CỤM 3: GIA SƯ & NĂNG LỰC GIẢNG DẠY (3 BẢNG)
-- =============================================================================

-- 9. BẢNG HỒ SƠ GIA SƯ / GIÁO VIÊN
CREATE TABLE `ho_so_gia_su` (
    `ma_gia_su` VARCHAR(20) PRIMARY KEY COMMENT 'Mã gia sư: GS001, GS002...',
    `ma_nguoi_dung` VARCHAR(20) NULL UNIQUE COMMENT 'Khóa ngoại 1-1 tới tai_khoan_nguoi_dung (NULL khi ứng tuyển, cấp khi duyệt chính thức)',
    `ho_ten_gia_su` NVARCHAR(100) NOT NULL,
    `so_dien_thoai` VARCHAR(15) NOT NULL,
    `email` VARCHAR(100),
    `cccd` VARCHAR(20) NOT NULL,
    `trinh_do` ENUM('sinh_vien', 'cu_nhan_su_pham', 'thac_si', 'giao_vien_truong') DEFAULT 'sinh_vien',
    `truong_dao_tao` NVARCHAR(150),
    `chuyen_nganh` NVARCHAR(100),
    `kinh_nghiem_nam` INT DEFAULT 1,
    `diem_day_thu_15p` DECIMAL(4,2) COMMENT 'Điểm phỏng vấn sư phạm 15p (thang 10)',
    `diem_danh_gia_tb` DECIMAL(3,2) DEFAULT 5.00 COMMENT 'CSAT trung bình',
    `trang_thai` ENUM('ung_vien_moi', 'cho_phong_van', 'chinh_thuc', 'tam_khoa', 'khong_dat') DEFAULT 'ung_vien_moi',
    `ngay_ky_hop_dong` DATE,
    FOREIGN KEY (`ma_nguoi_dung`) REFERENCES `tai_khoan_nguoi_dung`(`ma_nguoi_dung`) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 10. BẢNG CHUYÊN MÔN MÔN DẠY CỦA GIA SƯ
CREATE TABLE `gia_su_mon_hoc` (
    `ma_chuyen_mon` INT AUTO_INCREMENT PRIMARY KEY,
    `ma_gia_su` VARCHAR(20) NOT NULL,
    `ma_mon` VARCHAR(10) NOT NULL,
    `ma_khoi` VARCHAR(10) COMMENT 'Khối phụ trách (NULL nếu dạy được toàn cấp)',
    `trang_thai_xac_minh` ENUM('cho_xac_minh', 'da_xac_minh', 'tu_choi') DEFAULT 'da_xac_minh',
    FOREIGN KEY (`ma_gia_su`) REFERENCES `ho_so_gia_su`(`ma_gia_su`) ON DELETE CASCADE,
    FOREIGN KEY (`ma_mon`) REFERENCES `mon_hoc`(`ma_mon`) ON DELETE CASCADE,
    FOREIGN KEY (`ma_khoi`) REFERENCES `khoi_cap_do`(`ma_khoi`) ON DELETE SET NULL,
    UNIQUE KEY `uq_gs_mon_khoi` (`ma_gia_su`, `ma_mon`, `ma_khoi`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 11. BẢNG LỊCH RẢNH KHAI BÁO CỦA GIA SƯ (PHỤC VỤ SO KHỚP ĐÀO TẠO)
CREATE TABLE `lich_ranh_gia_su` (
    `ma_lich_ranh` INT AUTO_INCREMENT PRIMARY KEY,
    `ma_gia_su` VARCHAR(20) NOT NULL,
    `thu_trong_tuan` ENUM('thu_2', 'thu_3', 'thu_4', 'thu_5', 'thu_6', 'thu_7', 'chu_nhat') NOT NULL,
    `ma_ca` VARCHAR(10) NOT NULL,
    `trang_thai` ENUM('san_sang', 'da_nhan_lop', 'tam_khoa') DEFAULT 'san_sang',
    FOREIGN KEY (`ma_gia_su`) REFERENCES `ho_so_gia_su`(`ma_gia_su`) ON DELETE CASCADE,
    FOREIGN KEY (`ma_ca`) REFERENCES `ca_hoc`(`ma_ca`) ON DELETE CASCADE,
    UNIQUE KEY `uq_gs_thu_ca` (`ma_gia_su`, `thu_trong_tuan`, `ma_ca`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- =============================================================================
-- CỤM 4: TUYỂN SINH & LỚP HỌC (5 BẢNG)
-- =============================================================================

-- 12. BẢNG TIẾP NHẬN & QUẢN LÝ NHU CẦU TUYỂN SINH (LEADS)
CREATE TABLE `nhu_cau_tuyen_sinh` (
    `ma_nhu_cau` VARCHAR(20) PRIMARY KEY COMMENT 'Mã nhu cầu tư vấn: NC001, NC002...',
    `ma_phu_huynh` VARCHAR(20) NOT NULL COMMENT 'Khóa ngoại tới phu_huynh',
    `ten_hoc_vien_du_tuyen` NVARCHAR(100) NOT NULL COMMENT 'Tên con cần học (chưa cấp mã HV)',
    `ma_khoi` VARCHAR(10) NOT NULL COMMENT 'Khóa ngoại tới khoi_cap_do',
    `ma_mon` VARCHAR(10) NOT NULL COMMENT 'Khóa ngoại tới mon_hoc',
    `muc_tieu_hoc_tap` NVARCHAR(255) COMMENT 'Mục tiêu: Lấy lại gốc, Bồi dưỡng HSG, Ôn thi...',
    `hinh_thuc_hoc` ENUM('1_kem_1', 'online', 'tai_trung_tam') DEFAULT 'tai_trung_tam',
    `so_buoi_tuan` INT DEFAULT 2,
    `khung_gio_mong_muon` NVARCHAR(200),
    `hoc_phi_du_kien` DECIMAL(12,2) COMMENT 'Ngân sách gia đình dự kiến',
    `kenh_tiep_nhan` ENUM('truc_tiep_tai_quay', 'cong_online') DEFAULT 'cong_online',
    `ma_nhan_vien_cskh` VARCHAR(20) COMMENT 'Chuyên viên CSKH phụ trách tư vấn',
    `trang_thai` ENUM('moi_tiep_nhan', 'dang_tu_van', 'da_chot', 'khong_thanh_cong') DEFAULT 'moi_tiep_nhan',
    `ngay_tao` DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (`ma_phu_huynh`) REFERENCES `phu_huynh`(`ma_phu_huynh`) ON DELETE CASCADE,
    FOREIGN KEY (`ma_khoi`) REFERENCES `khoi_cap_do`(`ma_khoi`),
    FOREIGN KEY (`ma_mon`) REFERENCES `mon_hoc`(`ma_mon`),
    FOREIGN KEY (`ma_nhan_vien_cskh`) REFERENCES `nhan_vien`(`ma_nhan_vien`) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 13. BẢNG ĐĂNG KÝ NHẬP HỌC / HỢP ĐỒNG ĐÀO TẠO CHÍNH THỨC
CREATE TABLE `dang_ky_nhap_hoc` (
    `ma_dang_ky` VARCHAR(20) PRIMARY KEY COMMENT 'Mã hợp đồng/đăng ký: DK001, DK002...',
    `ma_nhu_cau` VARCHAR(20) NOT NULL UNIQUE COMMENT 'Khóa ngoại 1-1 tới nhu_cau_tuyen_sinh',
    `ma_hoc_vien` VARCHAR(20) NOT NULL COMMENT 'Khóa ngoại tới hoc_vien đã được cấp mã',
    `ma_khoi` VARCHAR(10) NOT NULL,
    `ma_mon` VARCHAR(10) NOT NULL,
    `ma_nhan_vien_tu_van` VARCHAR(20),
    `ngay_dang_ky` DATE NOT NULL,
    `ngay_du_kien_bat_dau` DATE,
    `muc_phi_thoa_thuan` DECIMAL(12,2) NOT NULL COMMENT 'Học phí thỏa thuận chính thức / buổi',
    `so_buoi_tuan` INT DEFAULT 2,
    `thoi_luong_moi_buoi` INT DEFAULT 90 COMMENT 'Thời lượng buổi học (phút)',
    `hinh_thuc_hoc` ENUM('tai_trung_tam', 'online', '1_kem_1') DEFAULT 'tai_trung_tam',
    `dia_diem_hoc` NVARCHAR(255),
    `dieu_khoan_cam_ket` TEXT,
    `trang_thai_hop_dong` ENUM('cho_xep_lop', 'da_vao_lop', 'da_huy') DEFAULT 'cho_xep_lop',
    `ngay_tao` DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (`ma_nhu_cau`) REFERENCES `nhu_cau_tuyen_sinh`(`ma_nhu_cau`),
    FOREIGN KEY (`ma_hoc_vien`) REFERENCES `hoc_vien`(`ma_hoc_vien`),
    FOREIGN KEY (`ma_khoi`) REFERENCES `khoi_cap_do`(`ma_khoi`),
    FOREIGN KEY (`ma_mon`) REFERENCES `mon_hoc`(`ma_mon`),
    FOREIGN KEY (`ma_nhan_vien_tu_van`) REFERENCES `nhan_vien`(`ma_nhan_vien`) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 14. BẢNG QUẢN LÝ LỚP HỌC TẠI TRUNG TÂM
CREATE TABLE `lop_hoc` (
    `ma_lop` VARCHAR(20) PRIMARY KEY COMMENT 'Mã lớp: LH001, LH002...',
    `ten_lop` NVARCHAR(100) NOT NULL COMMENT 'Tên lớp học',
    `ma_mon` VARCHAR(10) NOT NULL COMMENT 'Khóa ngoại trực tiếp tới mon_hoc',
    `ma_khoi` VARCHAR(10) NOT NULL COMMENT 'Khóa ngoại trực tiếp tới khoi_cap_do',
    `si_so_toi_da` INT DEFAULT 10,
    `tong_so_buoi_du_kien` INT DEFAULT 24 COMMENT 'Tổng số buổi dự kiến của lớp/khóa',
    `hinh_thuc_hoc` ENUM('tai_trung_tam', 'online', '1_kem_1') DEFAULT 'tai_trung_tam' COMMENT 'Hình thức giảng dạy của lớp',
    `dia_diem_hoc` NVARCHAR(255) COMMENT 'Địa điểm / link học (nếu online hoặc tại nhà)',
    `don_gia_buoi` DECIMAL(12,2) NOT NULL COMMENT 'Học phí niêm yết của lớp / buổi',
    `don_gia_thu_lao_gs` DECIMAL(12,2) NOT NULL COMMENT 'Thù lao chi trả gia sư / ca dạy',
    `ngay_khai_giang` DATE,
    `ngay_ket_thuc_du_kien` DATE,
    `trang_thai` ENUM('cho_mo_lop', 'dang_hoc', 'tam_dung', 'ket_thuc') DEFAULT 'cho_mo_lop',
    `ma_nhan_vien_tao` VARCHAR(20) COMMENT 'Cán bộ Phòng Đào Tạo tạo lớp',
    `ngay_tao` DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (`ma_mon`) REFERENCES `mon_hoc`(`ma_mon`),
    FOREIGN KEY (`ma_khoi`) REFERENCES `khoi_cap_do`(`ma_khoi`),
    FOREIGN KEY (`ma_nhan_vien_tao`) REFERENCES `nhan_vien`(`ma_nhan_vien`) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 15. BẢNG LỊCH HỌC CỐ ĐỊNH CỦA LỚP (DO PHÒNG ĐÀO TẠO XẾP THỜI KHÓA BIỂU TRONG TUẦN)
CREATE TABLE `lich_lop_hoc` (
    `ma_lich_lop` INT AUTO_INCREMENT PRIMARY KEY COMMENT 'Mã lịch học tự tăng',
    `ma_lop` VARCHAR(20) NOT NULL COMMENT 'Lớp học áp dụng lịch',
    `thu_trong_tuan` ENUM('thu_2', 'thu_3', 'thu_4', 'thu_5', 'thu_6', 'thu_7', 'chu_nhat') NOT NULL COMMENT 'Thứ trong tuần',
    `ma_ca` VARCHAR(10) NOT NULL COMMENT 'Ca học cố định',
    `ma_phong` VARCHAR(20) NOT NULL COMMENT 'Phòng học cố định',
    `ma_nhan_vien_xep_lich` VARCHAR(20) COMMENT 'Cán bộ Phòng Đào Tạo xếp thời khóa biểu',
    `ngay_tao` DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (`ma_lop`) REFERENCES `lop_hoc`(`ma_lop`) ON DELETE CASCADE,
    FOREIGN KEY (`ma_ca`) REFERENCES `ca_hoc`(`ma_ca`),
    FOREIGN KEY (`ma_phong`) REFERENCES `phong_hoc`(`ma_phong`),
    FOREIGN KEY (`ma_nhan_vien_xep_lich`) REFERENCES `nhan_vien`(`ma_nhan_vien`) ON DELETE SET NULL,
    UNIQUE KEY `uq_phong_thu_ca` (`thu_trong_tuan`, `ma_ca`, `ma_phong`),
    UNIQUE KEY `uq_lop_thu_ca` (`ma_lop`, `thu_trong_tuan`, `ma_ca`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 16. BẢNG PHÂN CÔNG GIA SƯ PHỤ TRÁCH LỚP (GỒM CẢ BƯỚC ĐỀ XUẤT VÀ CHÍNH THỨC)
CREATE TABLE `phan_cong_gia_su` (
    `ma_phan_cong` INT AUTO_INCREMENT PRIMARY KEY,
    `ma_lop` VARCHAR(20) NOT NULL,
    `ma_gia_su` VARCHAR(20) NOT NULL,
    `ma_nhan_vien_phan_cong` VARCHAR(20) NOT NULL,
    `muc_thu_lao_thoa_thuan` DECIMAL(12,2) NOT NULL,
    `ngay_de_xuat` DATETIME DEFAULT CURRENT_TIMESTAMP,
    `ngay_phan_cong_chinh_thuc` DATE,
    `ngay_ket_thuc` DATE,
    `trang_thai` ENUM('de_xuat_cho_xac_nhan', 'gia_su_tu_choi', 'dang_phu_trach', 'da_ket_thuc') DEFAULT 'de_xuat_cho_xac_nhan',
    `ly_do_tu_choi` NVARCHAR(255),
    FOREIGN KEY (`ma_lop`) REFERENCES `lop_hoc`(`ma_lop`) ON DELETE CASCADE,
    FOREIGN KEY (`ma_gia_su`) REFERENCES `ho_so_gia_su`(`ma_gia_su`) ON DELETE CASCADE,
    FOREIGN KEY (`ma_nhan_vien_phan_cong`) REFERENCES `nhan_vien`(`ma_nhan_vien`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 16. BẢNG HỌC VIÊN TRONG LỚP (LIÊN KẾT N-N LỚP HỌC VỚI HỌC VIÊN)
CREATE TABLE `hoc_vien_trong_lop` (
    `ma_chi_tiet` INT AUTO_INCREMENT PRIMARY KEY,
    `ma_lop` VARCHAR(20) NOT NULL,
    `ma_hoc_vien` VARCHAR(20) NOT NULL,
    `ma_dang_ky` VARCHAR(20) NOT NULL,
    `ngay_tham_gia` DATE NOT NULL,
    `trang_thai_hoc` ENUM('dang_hoc', 'chuyen_lop', 'tam_dung', 'da_hoan_thanh') DEFAULT 'dang_hoc',
    `ghi_chu` NVARCHAR(255),
    FOREIGN KEY (`ma_lop`) REFERENCES `lop_hoc`(`ma_lop`) ON DELETE CASCADE,
    FOREIGN KEY (`ma_hoc_vien`) REFERENCES `hoc_vien`(`ma_hoc_vien`) ON DELETE CASCADE,
    FOREIGN KEY (`ma_dang_ky`) REFERENCES `dang_ky_nhap_hoc`(`ma_dang_ky`),
    UNIQUE KEY `uq_lop_hoc_vien` (`ma_lop`, `ma_hoc_vien`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- =============================================================================
-- CỤM 5: HOẠT ĐỘNG GIẢNG DẠY & ĐIỂM DANH (2 BẢNG)
-- =============================================================================

-- 17. BẢNG BUỔI HỌC CỤ THỂ / SỔ ĐẦU BÀI ĐIỆN TỬ
CREATE TABLE `buoi_hoc` (
    `ma_buoi_hoc` VARCHAR(25) PRIMARY KEY COMMENT 'Mã buổi: BH001, BH002...',
    `ma_lop` VARCHAR(20) NOT NULL,
    `ma_gia_su_giang_day` VARCHAR(20) NOT NULL,
    `ma_phong` VARCHAR(20),
    `ma_ca` VARCHAR(10) NOT NULL,
    `ngay_hoc` DATE NOT NULL,
    `so_thu_tu_buoi` INT NOT NULL,
    `noi_dung_bai_day` TEXT,
    `bai_tap_ve_nha` TEXT,
    `nhan_xet_chung` NVARCHAR(255),
    `la_buoi_day_bu` BOOLEAN DEFAULT FALSE,
    `ma_buoi_goc_can_bu` VARCHAR(25),
    `don_gia_thu_lao_buoi` DECIMAL(12,2) NULL COMMENT 'Chốt đơn giá thù lao tại thời điểm hoàn thành buổi',
    `trang_thai` ENUM('sap_toi', 'hoan_thanh', 'nghi_co_phep', 'nghi_khong_phep', 'da_huy') DEFAULT 'sap_toi',
    `ngay_tao` DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (`ma_lop`) REFERENCES `lop_hoc`(`ma_lop`) ON DELETE CASCADE,
    FOREIGN KEY (`ma_gia_su_giang_day`) REFERENCES `ho_so_gia_su`(`ma_gia_su`),
    FOREIGN KEY (`ma_phong`) REFERENCES `phong_hoc`(`ma_phong`) ON DELETE SET NULL,
    FOREIGN KEY (`ma_ca`) REFERENCES `ca_hoc`(`ma_ca`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 18. BẢNG ĐIỂM DANH & THEO DÕI CHUYÊN CẦN BUỔI HỌC
CREATE TABLE `diem_danh_buoi_hoc` (
    `ma_diem_danh` INT AUTO_INCREMENT PRIMARY KEY,
    `ma_buoi_hoc` VARCHAR(25) NOT NULL,
    `ma_hoc_vien` VARCHAR(20) NOT NULL,
    `co_mat` ENUM('co_mat', 'vang_co_phep', 'vang_khong_phep', 'den_muon') DEFAULT 'co_mat',
    `diem_kiem_tra` DECIMAL(4,2),
    `thai_do_hoc_tap` NVARCHAR(255),
    `ghi_chu` NVARCHAR(255),
    `thoi_gian_diem_danh` DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (`ma_buoi_hoc`) REFERENCES `buoi_hoc`(`ma_buoi_hoc`) ON DELETE CASCADE,
    FOREIGN KEY (`ma_hoc_vien`) REFERENCES `hoc_vien`(`ma_hoc_vien`) ON DELETE CASCADE,
    UNIQUE KEY `uq_buoi_hoc_vien` (`ma_buoi_hoc`, `ma_hoc_vien`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- =============================================================================
-- CỤM 6: TÀI CHÍNH & KẾ TOÁN (3 BẢNG)
-- =============================================================================

-- 20. BẢNG HÓA ĐƠN HỌC PHÍ ĐỊNH KỲ THÁNG (VIETQR)
CREATE TABLE `hoa_don_hoc_phi` (
    `ma_hoa_don` VARCHAR(25) PRIMARY KEY COMMENT 'Mã hóa đơn: HD001, HD002...',
    `ma_dang_ky` VARCHAR(20) NOT NULL,
    `thang_nam` VARCHAR(10) NOT NULL COMMENT 'Định dạng MM-YYYY, VD: 11-2026',
    `tong_so_buoi_hoc` INT NOT NULL,
    `tong_tien_hoc_phi` DECIMAL(12,2) NOT NULL,
    `so_tien_da_dong` DECIMAL(12,2) DEFAULT 0.00,
    `so_tien_con_no` DECIMAL(12,2) NOT NULL,
    `han_dong_tien` DATE,
    `ma_vietqr` VARCHAR(255) COMMENT 'Chuỗi payload mã VietQR động',
    `trang_thai` ENUM('chua_dong', 'con_no', 'da_thanh_toan') DEFAULT 'chua_dong',
    `ngay_phat_hanh` DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (`ma_dang_ky`) REFERENCES `dang_ky_nhap_hoc`(`ma_dang_ky`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 21. BẢNG PHIẾU THU TIỀN GẠCH NỢ THỰC TẾ
CREATE TABLE `phieu_thu_tien` (
    `ma_phieu_thu` VARCHAR(25) PRIMARY KEY COMMENT 'Mã phiếu thu: PT001, PT002...',
    `ma_hoa_don` VARCHAR(25) NOT NULL,
    `ma_nhan_vien_thu` VARCHAR(20),
    `so_tien_thu` DECIMAL(12,2) NOT NULL,
    `hinh_thuc_nop` ENUM('chuyen_khoan_vietqr', 'tien_mat_tai_quay') DEFAULT 'chuyen_khoan_vietqr',
    `ma_giao_dich_ngan_hang` VARCHAR(100),
    `ngay_thu` DATETIME DEFAULT CURRENT_TIMESTAMP,
    `ghi_chu` NVARCHAR(255),
    FOREIGN KEY (`ma_hoa_don`) REFERENCES `hoa_don_hoc_phi`(`ma_hoa_don`) ON DELETE CASCADE,
    FOREIGN KEY (`ma_nhan_vien_thu`) REFERENCES `nhan_vien`(`ma_nhan_vien`) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 21. BẢNG BẢNG LƯƠNG & THÙ LAO GIA SƯ HÀNG THÁNG
CREATE TABLE `bang_luong_gia_su` (
    `ma_bang_luong` VARCHAR(25) PRIMARY KEY COMMENT 'Mã bảng lương: BL001, BL002...',
    `ma_gia_su` VARCHAR(20) NOT NULL,
    `thang_nam` VARCHAR(10) NOT NULL COMMENT 'Định dạng MM-YYYY, VD: 11-2026',
    `tong_so_buoi_day` INT NOT NULL COMMENT 'Tổng số ca dạy thực tế từ buoi_hoc',
    `tong_thu_lao` DECIMAL(12,2) NOT NULL,
    `tien_thuong` DECIMAL(12,2) DEFAULT 0.00,
    `tien_phat` DECIMAL(12,2) DEFAULT 0.00,
    `thuc_linh` DECIMAL(12,2) NOT NULL,
    `trang_thai` ENUM('cho_ke_toan_lap', 'cho_giam_doc_duyet', 'da_duyet', 'da_thanh_toan') DEFAULT 'cho_ke_toan_lap',
    `ma_giam_doc_duyet` VARCHAR(20) COMMENT 'Khóa ngoại tới nhan_vien (chức vụ Giám đốc)',
    `ngay_duyet` DATE,
    `ghi_chu_duyet` NVARCHAR(255),
    `ngay_thanh_toan` DATE,
    `hinh_thuc_thanh_toan` ENUM('chuyen_khoan_ngan_hang', 'tien_mat') DEFAULT 'chuyen_khoan_ngan_hang',
    FOREIGN KEY (`ma_gia_su`) REFERENCES `ho_so_gia_su`(`ma_gia_su`),
    FOREIGN KEY (`ma_giam_doc_duyet`) REFERENCES `nhan_vien`(`ma_nhan_vien`) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- =============================================================================
-- CỤM 7: ĐÁNH GIÁ, THÔNG BÁO & AN NINH HỆ THỐNG (3 BẢNG)
-- =============================================================================

-- 22. BẢNG ĐÁNH GIÁ CHẤT LƯỢNG & PHẢN HỒI KHIẾU NẠI DỊCH VỤ
CREATE TABLE `danh_gia_phan_hoi` (
    `ma_phan_hoi` VARCHAR(25) PRIMARY KEY COMMENT 'Mã phản hồi: FB001, FB002...',
    `ma_lop` VARCHAR(20),
    `ma_gia_su` VARCHAR(20),
    `ma_nguoi_gui` VARCHAR(20) NOT NULL COMMENT 'Khóa ngoại tới tai_khoan_nguoi_dung',
    `loai_phan_hoi` ENUM('danh_gia_sao', 'khieu_nai_chat_luong', 'gop_y_dich_vu') NOT NULL,
    `so_sao` TINYINT COMMENT '1 đến 5 sao (nếu là đánh giá sao)',
    `noi_dung` TEXT NOT NULL,
    `trang_thai_xu_ly` ENUM('moi_tiep_nhan', 'dang_xu_ly', 'da_giai_quyet') DEFAULT 'moi_tiep_nhan',
    `ma_nhan_vien_xu_ly` VARCHAR(20) COMMENT 'Khóa ngoại tới nhan_vien',
    `bien_phap_xu_ly` TEXT,
    `ngay_tao` DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (`ma_lop`) REFERENCES `lop_hoc`(`ma_lop`) ON DELETE SET NULL,
    FOREIGN KEY (`ma_gia_su`) REFERENCES `ho_so_gia_su`(`ma_gia_su`) ON DELETE SET NULL,
    FOREIGN KEY (`ma_nguoi_gui`) REFERENCES `tai_khoan_nguoi_dung`(`ma_nguoi_dung`),
    FOREIGN KEY (`ma_nhan_vien_xu_ly`) REFERENCES `nhan_vien`(`ma_nhan_vien`) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 23. BẢNG THÔNG BÁO GIAO DỊCH & THÔNG BÁO HỆ THỐNG
CREATE TABLE `thong_bao` (
    `ma_thong_bao` VARCHAR(25) PRIMARY KEY COMMENT 'Mã thông báo: TB001, TB002...',
    `ma_tai_khoan_nhan` VARCHAR(20) COMMENT 'NULL nếu gửi chung toàn hệ thống',
    `ma_nguoi_gui` VARCHAR(20) COMMENT 'Tài khoản người/hệ thống gửi',
    `tieu_de` NVARCHAR(150) NOT NULL,
    `noi_dung` TEXT NOT NULL,
    `loai_thong_bao` ENUM('lich_hoc', 'hoc_phi', 'phan_cong', 'canh_bao', 'chung') NOT NULL,
    `da_doc` BOOLEAN DEFAULT FALSE,
    `ngay_gui` DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (`ma_tai_khoan_nhan`) REFERENCES `tai_khoan_nguoi_dung`(`ma_nguoi_dung`) ON DELETE CASCADE,
    FOREIGN KEY (`ma_nguoi_gui`) REFERENCES `tai_khoan_nguoi_dung`(`ma_nguoi_dung`) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 24. BẢNG NHẬT KÝ AUDIT LOG KỸ THUẬT MẠNG & AN NINH HỆ THỐNG
CREATE TABLE `nhat_ky_he_thong` (
    `ma_log` BIGINT AUTO_INCREMENT PRIMARY KEY,
    `ma_tai_khoan` VARCHAR(20) COMMENT 'Tài khoản thực hiện tác vụ (nếu đã đăng nhập)',
    `dia_chi_ip` VARCHAR(45) NOT NULL COMMENT 'IPv4 hoặc IPv6 máy khách',
    `phuong_thuc` VARCHAR(10) NOT NULL COMMENT 'GET, POST, PUT, DELETE, SOCKET...',
    `duong_dan_api` VARCHAR(255) NOT NULL COMMENT 'Endpoint URL được gọi',
    `thiet_bi_user_agent` TEXT COMMENT 'Thông tin trình duyệt / hệ điều hành',
    `ma_trang_thai_http` INT DEFAULT 200,
    `noi_dung_thao_tac` NVARCHAR(255) NOT NULL,
    `thoi_gian` DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (`ma_tai_khoan`) REFERENCES `tai_khoan_nguoi_dung`(`ma_nguoi_dung`) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- =============================================================================
-- DỮ LIỆU MẪU CHUẨN (MOCK DATA) CHO 24 BẢNG NGHIỆP VỤ
-- =============================================================================

-- 1. tai_khoan_nguoi_dung
INSERT INTO `tai_khoan_nguoi_dung` (`ma_nguoi_dung`, `ten_dang_nhap`, `mat_khau_hash`, `vai_tro`, `trang_thai`) VALUES
('USR_ADMIN', 'admin', '$2a$12$e8YkZ...hashSuperAdmin', 'admin', 'hoat_dong'),
('USR_GD', 'giamdoc', '$2a$12$e8YkZ...hashGiamDoc', 'giam_doc', 'hoat_dong'),
('USR_CSKH', 'cskh_mai', '$2a$12$e8YkZ...hashCSKH', 'cskh', 'hoat_dong'),
('USR_DAOTAO', 'daotao_tuan', '$2a$12$e8YkZ...hashDaoTao', 'dao_tao', 'hoat_dong'),
('USR_QLGS', 'qlgs_linh', '$2a$12$e8YkZ...hashQLGS', 'qlgs', 'hoat_dong'),
('USR_KETOAN', 'ketoan_lan', '$2a$12$e8YkZ...hashKeToan', 'ke_toan', 'hoat_dong'),
('USR_GS01', 'giasu_quang', '$2a$12$e8YkZ...hashGS01', 'gia_su', 'hoat_dong'),
('USR_GS02', 'giasu_huong', '$2a$12$e8YkZ...hashGS02', 'gia_su', 'hoat_dong'),
('USR_PH01', 'phuhuynh_an', '$2a$12$e8YkZ...hashPH01', 'phu_huynh', 'hoat_dong'),
('USR_HV01', 'hocvien_minh', '$2a$12$e8YkZ...hashHV01', 'hoc_vien', 'hoat_dong');

-- 2. nhan_vien
INSERT INTO `nhan_vien` (`ma_nhan_vien`, `ma_tai_khoan`, `ho_ten`, `phong_ban`, `chuc_vu`, `so_dien_thoai`, `email`, `cccd`, `chu_ky_so_hash`, `ma_xac_thuc_2fa`, `ngay_vao_lam`) VALUES
('ADM01', 'USR_ADMIN', 'Nguyễn Kỹ Thuật', 'quan_tri_he_thong', 'Quản Trị Viên Mạng & An Ninh', '0981112233', 'admin@giasuvietri.edu.vn', '025095001122', NULL, 'JBSWY3DPEHPK3PXP', '2023-01-01'),
('GD01', 'USR_GD', 'Trần Lãnh Đạo', 'ban_giam_doc', 'Giám Đốc Điều Hành', '0912345678', 'giamdoc@giasuvietri.edu.vn', '025080003344', 'SHA256_HASH_DIRECTOR_SIGN', NULL, '2022-06-01'),
('NV_CSKH01', 'USR_CSKH', 'Lê Tuyết Mai', 'tuyen_sinh_cskh', 'Chuyên Viên Tư Vấn & CSKH', '0978998877', 'cskh.mai@giasuvietri.edu.vn', '025199005566', NULL, NULL, '2023-03-15'),
('NV_DT01', 'USR_DAOTAO', 'Phạm Minh Tuấn', 'phong_dao_tao', 'Trưởng Ban Giáo Vụ Đào Tạo', '0945667788', 'daotao.tuan@giasuvietri.edu.vn', '025092007788', NULL, NULL, '2023-02-10'),
('NV_QLGS01', 'USR_QLGS', 'Hoàng Mỹ Linh', 'tuyen_dung_qlgs', 'Chuyên Viên Quản Lý & Đánh Giá GS', '0933221144', 'qlgs.linh@giasuvietri.edu.vn', '025196009900', NULL, NULL, '2023-04-01'),
('NV_KT01', 'USR_KETOAN', 'Vũ Thị Lan', 'ke_toan_tai_chinh', 'Kế Toán Trưởng', '0966554433', 'ketoan.lan@giasuvietri.edu.vn', '025188001133', 'SHA256_HASH_ACCOUNTANT_SIGN', NULL, '2022-10-01');

-- 3. phu_huynh
INSERT INTO `phu_huynh` (`ma_phu_huynh`, `ma_nguoi_dung`, `ho_ten_phu_huynh`, `so_dien_thoai`, `email`, `dia_chi`, `nghe_nghiep`) VALUES
('PH001', 'USR_PH01', 'Nguyễn Văn An', '0912999888', 'an.nguyen@gmail.com', 'Phường Tiên Cát, TP. Việt Trì, Phú Thọ', 'Kỹ sư xây dựng');

-- 5. phong_hoc
INSERT INTO `phong_hoc` (`ma_phong`, `ten_phong`, `tang`, `suc_chua_toi_da`, `trang_thiet_bi`, `trang_thai`) VALUES
('P101', 'Phòng Khai Trí 101', 'Tầng 1', 12, 'Máy lạnh, bảng kính, máy chiếu HD', 'san_sang'),
('P102', 'Phòng Khai Trí 102', 'Tầng 1', 10, 'Máy lạnh, bảng kính', 'san_sang'),
('P201', 'Phòng Thực Nghiệm 201', 'Tầng 2', 15, 'Máy lạnh, bảng kính, bộ thí nghiệm cơ bản', 'san_sang');

-- 6. ca_hoc
INSERT INTO `ca_hoc` (`ma_ca`, `ten_ca`, `gio_bat_dau`, `gio_ket_thuc`, `buoi_trong_ngay`, `ghi_chu`) VALUES
('CA1', 'Ca 1 (Sáng sớm)', '07:45:00', '09:15:00', 'sang', 'Khung giờ sáng'),
('CA2', 'Ca 2 (Sáng chính)', '09:30:00', '11:00:00', 'sang', 'Khung giờ sáng'),
('CA3', 'Ca 3 (Chiều sớm)', '14:00:00', '15:30:00', 'chieu', 'Khung giờ chiều'),
('CA4', 'Ca 4 (Chiều muộn)', '16:00:00', '17:30:00', 'chieu', 'Khung giờ chiều'),
('CA5', 'Ca 5 (Tối chính)', '18:00:00', '19:30:00', 'toi', 'Khung giờ cao điểm tối'),
('CA6', 'Ca 6 (Tối muộn)', '19:45:00', '21:15:00', 'toi', 'Khung giờ tối muộn');

-- 7. khoi_cap_do
INSERT INTO `khoi_cap_do` (`ma_khoi`, `ten_khoi`, `cap_hoc`, `don_gia_chuan_buoi`, `trang_thai`) VALUES
('CAP_1', 'Bậc Tiểu Học (Lớp 1 - 5)', 'tieu_hoc', 120000.00, 'dang_ap_dung'),
('THCS_6_8', 'Bậc THCS (Lớp 6 - 8)', 'thcs', 140000.00, 'dang_ap_dung'),
('THCS_9', 'Khối 9 (Ôn thi vào 10)', 'thcs', 160000.00, 'dang_ap_dung'),
('LOP_10', 'Khối 10 THPT', 'thpt', 160000.00, 'dang_ap_dung'),
('LOP_11', 'Khối 11 THPT', 'thpt', 180000.00, 'dang_ap_dung'),
('LOP_12', 'Khối 12 THPT & Luyện Thi', 'thpt', 200000.00, 'dang_ap_dung');

-- 8. mon_hoc
INSERT INTO `mon_hoc` (`ma_mon`, `ten_mon`, `mo_ta`, `trang_thai`) VALUES
('TOAN', 'Toán Học', 'Toán cơ bản, toán nâng cao và tư duy logic', 'dang_day'),
('LY', 'Vật Lý', 'Vật lý tự nhiên, ôn thi THPT quốc gia', 'dang_day'),
('HOA', 'Hóa Học', 'Hóa học đại cương và vô cơ, hữu cơ', 'dang_day'),
('ANH', 'Tiếng Anh', 'Ngữ pháp, từ vựng, giao tiếp và IELTS', 'dang_day'),
('VAN', 'Ngữ Văn', 'Văn học trung đại, hiện đại và nghị luận', 'dang_day');

-- 4. hoc_vien
INSERT INTO `hoc_vien` (`ma_hoc_vien`, `ma_phu_huynh`, `ma_tai_khoan`, `ho_ten_hoc_vien`, `ngay_sinh`, `gioi_tinh`, `truong_hoc`, `ma_khoi`, `hoc_luc_hien_tai`, `ngay_nhap_hoc`) VALUES
('HV001', 'PH001', 'USR_HV01', 'Nguyễn Tuấn Minh', '2009-05-15', 'nam', 'THCS Hùng Vương, Việt Trì', 'THCS_9', 'trung_binh', '2026-09-01');

-- 9. ho_so_gia_su
INSERT INTO `ho_so_gia_su` (`ma_gia_su`, `ma_nguoi_dung`, `ho_ten_gia_su`, `so_dien_thoai`, `email`, `cccd`, `trinh_do`, `truong_dao_tao`, `chuyen_nganh`, `kinh_nghiem_nam`, `diem_day_thu_15p`, `diem_danh_gia_tb`, `trang_thai`, `ngay_ky_hop_dong`) VALUES
('GS001', 'USR_GS01', 'Đỗ Nhật Quang', '0988776655', 'quang.do@gmail.com', '025098004455', 'cu_nhan_su_pham', 'ĐH Sư Phạm Hà Nội', 'Sư Phạm Toán', 3, 9.20, 4.90, 'chinh_thuc', '2024-08-15'),
('GS002', 'USR_GS02', 'Trần Thu Hương', '0911334455', 'huong.tran@gmail.com', '025197008899', 'sinh_vien', 'ĐH Ngoại Ngữ - ĐHQGHN', 'Sư Phạm Tiếng Anh', 2, 8.80, 4.85, 'chinh_thuc', '2025-01-10');

-- 10. gia_su_mon_hoc
INSERT INTO `gia_su_mon_hoc` (`ma_gia_su`, `ma_mon`, `ma_khoi`, `trang_thai_xac_minh`) VALUES
('GS001', 'TOAN', 'THCS_9', 'da_xac_minh'),
('GS001', 'TOAN', 'LOP_10', 'da_xac_minh'),
('GS002', 'ANH', 'THCS_9', 'da_xac_minh');

-- 11. lich_ranh_gia_su
INSERT INTO `lich_ranh_gia_su` (`ma_gia_su`, `thu_trong_tuan`, `ma_ca`, `trang_thai`) VALUES
('GS001', 'thu_2', 'CA5', 'san_sang'),
('GS001', 'thu_5', 'CA5', 'san_sang'),
('GS001', 'thu_6', 'CA5', 'san_sang'),
('GS002', 'thu_3', 'CA5', 'san_sang'),
('GS002', 'thu_5', 'CA5', 'san_sang');

-- 12. nhu_cau_tuyen_sinh
INSERT INTO `nhu_cau_tuyen_sinh` (`ma_nhu_cau`, `ma_phu_huynh`, `ten_hoc_vien_du_tuyen`, `ma_khoi`, `ma_mon`, `muc_tieu_hoc_tap`, `hinh_thuc_hoc`, `so_buoi_tuan`, `khung_gio_mong_muon`, `hoc_phi_du_kien`, `ma_nhan_vien_cskh`, `trang_thai`) VALUES
('NC001', 'PH001', 'Nguyễn Tuấn Minh', 'THCS_9', 'TOAN', 'Lấy lại gốc hình học & Luyện thi vào lớp 10 chuyên', 'tai_trung_tam', 2, 'Tối thứ 2, thứ 5 (Ca 5)', 160000.00, 'NV_CSKH01', 'da_chot');

-- 13. dang_ky_nhap_hoc
INSERT INTO `dang_ky_nhap_hoc` (`ma_dang_ky`, `ma_nhu_cau`, `ma_hoc_vien`, `ma_khoi`, `ma_mon`, `ma_nhan_vien_tu_van`, `ngay_dang_ky`, `ngay_du_kien_bat_dau`, `muc_phi_thoa_thuan`, `so_buoi_tuan`, `hinh_thuc_hoc`, `trang_thai_hop_dong`) VALUES
('DK001', 'NC001', 'HV001', 'THCS_9', 'TOAN', 'NV_CSKH01', '2026-08-25', '2026-09-05', 160000.00, 2, 'tai_trung_tam', 'da_vao_lop');

-- 14. lop_hoc
INSERT INTO `lop_hoc` (`ma_lop`, `ten_lop`, `ma_mon`, `ma_khoi`, `si_so_toi_da`, `don_gia_buoi`, `don_gia_thu_lao_gs`, `ngay_khai_giang`, `trang_thai`, `ma_nhan_vien_tao`) VALUES
('LH001', 'Toán 9 Ôn Thi Vào 10 - Nhóm A1', 'TOAN', 'THCS_9', 8, 160000.00, 250000.00, '2026-09-05', 'dang_hoc', 'NV_DT01');

-- 15. lich_lop_hoc (Thời khóa biểu cố định trong tuần do Phòng Đào Tạo xếp)
INSERT INTO `lich_lop_hoc` (`ma_lop`, `thu_trong_tuan`, `ma_ca`, `ma_phong`, `ma_nhan_vien_xep_lich`) VALUES
('LH001', 'thu_2', 'CA5', 'P101', 'NV_DT01'),
('LH001', 'thu_5', 'CA5', 'P101', 'NV_DT01');

-- 16. phan_cong_gia_su
INSERT INTO `phan_cong_gia_su` (`ma_lop`, `ma_gia_su`, `ma_nhan_vien_phan_cong`, `muc_thu_lao_thoa_thuan`, `ngay_phan_cong_chinh_thuc`, `trang_thai`) VALUES
('LH001', 'GS001', 'NV_DT01', 250000.00, '2026-08-30', 'dang_phu_trach');

-- 17. hoc_vien_trong_lop
INSERT INTO `hoc_vien_trong_lop` (`ma_lop`, `ma_hoc_vien`, `ma_dang_ky`, `ngay_tham_gia`, `trang_thai_hoc`) VALUES
('LH001', 'HV001', 'DK001', '2026-09-05', 'dang_hoc');

-- 18. buoi_hoc
INSERT INTO `buoi_hoc` (`ma_buoi_hoc`, `ma_lop`, `ma_gia_su_giang_day`, `ma_phong`, `ma_ca`, `ngay_hoc`, `so_thu_tu_buoi`, `noi_dung_bai_day`, `bai_tap_ve_nha`, `trang_thai`) VALUES
('BH001', 'LH001', 'GS001', 'P101', 'CA5', '2026-11-02', 1, 'Hệ thức lượng trong tam giác vuông (Phần 1)', 'Bài 1 đến 5 trang 12 SGK', 'hoan_thanh'),
('BH002', 'LH001', 'GS001', 'P101', 'CA5', '2026-11-05', 2, 'Luyện tập giải toán bằng hệ phương trình', 'Đề kiểm tra 15p số 1', 'hoan_thanh'),
('BH003', 'LH001', 'GS001', 'P101', 'CA5', '2026-11-09', 3, 'Góc nội tiếp và cung tròn', 'Bài tập chuyên đề đường tròn', 'hoan_thanh'),
('BH004', 'LH001', 'GS001', 'P101', 'CA5', '2026-11-12', 4, 'Ôn tập tổng hợp giữa kỳ 1', 'Đề thi thử số 2', 'sap_toi');

-- 19. diem_danh_buoi_hoc
INSERT INTO `diem_danh_buoi_hoc` (`ma_buoi_hoc`, `ma_hoc_vien`, `co_mat`, `diem_kiem_tra`, `thai_do_hoc_tap`, `ghi_chu`) VALUES
('BH001', 'HV001', 'co_mat', 8.50, 'Tập trung nghe giảng, làm bài tích cực', 'Làm tốt bài tập về nhà'),
('BH002', 'HV001', 'co_mat', 9.00, 'Nắm bài nhanh', 'Tiến bộ rõ rệt'),
('BH003', 'HV001', 'co_mat', 8.00, 'Tích cực phát biểu', 'Cần rèn thêm kỹ năng vẽ hình');

-- 20. hoa_don_hoc_phi
INSERT INTO `hoa_don_hoc_phi` (`ma_hoa_don`, `ma_dang_ky`, `thang_nam`, `tong_so_buoi_hoc`, `tong_tien_hoc_phi`, `so_tien_da_dong`, `so_tien_con_no`, `han_dong_tien`, `ma_vietqr`, `trang_thai`) VALUES
('HD202611_01', 'DK001', '11-2026', 8, 1280000.00, 1280000.00, 0.00, '2026-11-10', '00020101021238540010A00000072701240006970422...VIETQR_PAYLOAD', 'da_thanh_toan');

-- 21. phieu_thu_tien
INSERT INTO `phieu_thu_tien` (`ma_phieu_thu`, `ma_hoa_don`, `ma_nhan_vien_thu`, `so_tien_thu`, `hinh_thuc_nop`, `ma_giao_dich_ngan_hang`, `ghi_chu`) VALUES
('PT202611_01', 'HD202611_01', 'NV_KT01', 1280000.00, 'chuyen_khoan_vietqr', 'MBVCB.9876543210.VIETQR', 'Phụ huynh Nguyễn Văn An thanh toán học phí tháng 11/2026 qua VietQR');

-- 22. bang_luong_gia_su
INSERT INTO `bang_luong_gia_su` (`ma_bang_luong`, `ma_gia_su`, `thang_nam`, `tong_so_buoi_day`, `tong_thu_lao`, `tien_thuong`, `thuc_linh`, `trang_thai`, `ma_giam_doc_duyet`, `ngay_duyet`, `ngay_thanh_toan`) VALUES
('BL202610_GS01', 'GS001', '10-2026', 8, 2000000.00, 200000.00, 2200000.00, 'da_thanh_toan', 'GD01', '2026-11-02', '2026-11-05');

-- 23. danh_gia_phan_hoi
INSERT INTO `danh_gia_phan_hoi` (`ma_phan_hoi`, `ma_lop`, `ma_gia_su`, `ma_nguoi_gui`, `loai_phan_hoi`, `so_sao`, `noi_dung`, `trang_thai_xu_ly`, `ma_nhan_vien_xu_ly`, `bien_phap_xu_ly`) VALUES
('FB001', 'LH001', 'GS001', 'USR_PH01', 'danh_gia_sao', 5, 'Thầy Quang dạy rất tận tâm, con hiểu bài và tiến bộ rõ rệt', 'da_giai_quyet', 'NV_QLGS01', 'Ghi nhận vào hồ sơ thành tích khen thưởng gia sư');

-- 24. thong_bao
INSERT INTO `thong_bao` (`ma_thong_bao`, `ma_tai_khoan_nhan`, `ma_nguoi_gui`, `tieu_de`, `noi_dung`, `loai_thong_bao`, `da_doc`) VALUES
('TB001', 'USR_PH01', 'USR_KETOAN', 'Hóa đơn học phí tháng 11/2026', 'Hệ thống đã xuất hóa đơn học phí tháng 11/2026. Quý phụ huynh vui lòng quét mã VietQR để thanh toán trước ngày 10/11.', 'hoc_phi', 1),
('TB002', 'USR_GS01', 'USR_DAOTAO', 'Thông báo phân công lớp học mới LH001', 'Phòng Đào tạo đã phân công thầy Đỗ Nhật Quang phụ trách lớp Toán 9 - LH001. Lịch học: Tối T2, T5.', 'phan_cong', 1);

-- 25. nhat_ky_he_thong
INSERT INTO `nhat_ky_he_thong` (`ma_tai_khoan`, `dia_chi_ip`, `phuong_thuc`, `duong_dan_api`, `thiet_bi_user_agent`, `ma_trang_thai_http`, `noi_dung_thao_tac`) VALUES
('USR_ADMIN', '192.168.1.100', 'POST', '/api/auth/login-2fa', 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0', 200, 'SuperAdmin xác thực 2FA thành công'),
('USR_CSKH', '192.168.1.105', 'POST', '/api/leads/create', 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0', 201, 'Tiếp nhận nhu cầu tuyển sinh NC001'),
('USR_KETOAN', '192.168.1.110', 'POST', '/api/finance/invoices/generate-monthly', 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/120.0', 200, 'Tự động xuất hóa đơn học phí tháng 11/2026 kèm mã VietQR');

-- 26. BẢNG ĐỀ XUẤT BÁO BẬN & DẠY BÙ CỦA GIA SƯ
CREATE TABLE IF NOT EXISTS `de_xuat_nghi_day_bu` (
    `ma_de_xuat` INT AUTO_INCREMENT PRIMARY KEY,
    `ma_buoi_goc` VARCHAR(25) NOT NULL,
    `ma_lop` VARCHAR(20) NOT NULL,
    `ma_gia_su` VARCHAR(20) NOT NULL,
    `ly_do_nghi` NVARCHAR(255) NOT NULL,
    `ngay_bu_de_xuat` DATE NOT NULL,
    `ma_ca_de_xuat` VARCHAR(10) NOT NULL,
    `ma_phong_de_xuat` VARCHAR(20),
    `trang_thai_duyet` ENUM('cho_duyet', 'da_duyet', 'tu_choi', 'da_huy') DEFAULT 'cho_duyet',
    `ma_buoi_bu_tao` VARCHAR(25),
    `ghi_chu_dao_tao` NVARCHAR(255),
    `nguoi_duyet` VARCHAR(20),
    `ngay_gui` DATETIME DEFAULT CURRENT_TIMESTAMP,
    `ngay_duyet` DATETIME,
    FOREIGN KEY (`ma_buoi_goc`) REFERENCES `buoi_hoc`(`ma_buoi_hoc`) ON DELETE CASCADE,
    FOREIGN KEY (`ma_lop`) REFERENCES `lop_hoc`(`ma_lop`) ON DELETE CASCADE,
    FOREIGN KEY (`ma_gia_su`) REFERENCES `ho_so_gia_su`(`ma_gia_su`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 27. BẢNG MINH CHỨNG & TỆP ĐÍNH KÈM BỔ SUNG HỒ SƠ GIA SƯ
CREATE TABLE IF NOT EXISTS `ho_so_gia_su_minh_chung` (
    `ma_minh_chung` INT AUTO_INCREMENT PRIMARY KEY,
    `ma_gia_su` VARCHAR(20) NOT NULL,
    `loai_minh_chung` ENUM('bo_sung_ho_so', 'bang_cap', 'cccd', 'chung_chi_chuyen_mon', 'khac') DEFAULT 'bo_sung_ho_so',
    `ten_tep` VARCHAR(255) NOT NULL,
    `dinh_dang` VARCHAR(20),
    `kich_thuoc_bytes` INT DEFAULT 0,
    `du_lieu_base64` LONGTEXT NOT NULL,
    `ghi_chu` NVARCHAR(255),
    `trang_thai_duyet` ENUM('cho_xac_minh', 'da_xac_minh', 'tu_choi') DEFAULT 'cho_xac_minh',
    `ly_do_tu_choi` NVARCHAR(255),
    `ngay_tai` DATETIME DEFAULT CURRENT_TIMESTAMP,
    `ngay_duyet` DATETIME,
    FOREIGN KEY (`ma_gia_su`) REFERENCES `ho_so_gia_su`(`ma_gia_su`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
