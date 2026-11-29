# =============================================================================
# CẤU HÌNH HỆ THỐNG - COMMON/CAU_HINH.PY
# Mô tả: Tập trung toàn bộ thông số kết nối mạng và cơ sở dữ liệu.
#        Server và Client đều import file này.
#        Ưu tiên đọc từ biến môi trường (Railway Cloud), fallback về local (XAMPP).
# =============================================================================

import os

# ─────────────────────────────────────────────────────
# CẤU HÌNH SOCKET SERVER
# ─────────────────────────────────────────────────────

# Địa chỉ IP Server lắng nghe kết nối TCP
# "0.0.0.0" = lắng nghe trên TẤT CẢ card mạng (LAN + localhost)
SERVER_HOST = os.environ.get("SERVER_HOST", "0.0.0.0")

# Cổng TCP Server lắng nghe (Railway sẽ override bằng biến PORT)
SERVER_PORT = int(os.environ.get("PORT", 8888))

# Địa chỉ Client dùng để KẾT NỐI tới Server
# - Nếu chạy local: "127.0.0.1"
# - Nếu dùng Railway: đổi sang host Railway TCP Proxy cấp
CLIENT_KET_NOI_HOST = os.environ.get("CLIENT_SERVER_HOST", "127.0.0.1")
CLIENT_KET_NOI_PORT = int(os.environ.get("CLIENT_SERVER_PORT", 8888))

# Số kết nối Client tối đa đang chờ trong hàng đợi TCP (backlog)
SO_KET_NOI_TOI_DA = 50

# Thời gian timeout nhận dữ liệu từ 1 Client (giây)
THOI_GIAN_TIMEOUT_GIAY = 60

# ─────────────────────────────────────────────────────
# CẤU HÌNH CƠ SỞ DỮ LIỆU MySQL (XAMPP / Railway)
# ─────────────────────────────────────────────────────

MYSQL_HOST     = os.environ.get("MYSQLHOST",     "localhost")
MYSQL_PORT     = int(os.environ.get("MYSQLPORT", 3306))
MYSQL_DATABASE = os.environ.get("MYSQLDATABASE", "giasuvietri_db")
MYSQL_USER     = os.environ.get("MYSQLUSER",     "root")
MYSQL_PASSWORD = os.environ.get("MYSQLPASSWORD", "")   # XAMPP mặc định rỗng

# Số kết nối tối đa trong Connection Pool
SO_KET_NOI_POOL = 5

# ─────────────────────────────────────────────────────
# CẤU HÌNH BẢO MẬT & PHIÊN ĐĂNG NHẬP
# ─────────────────────────────────────────────────────

# Độ dài token phiên (ký tự hex ngẫu nhiên)
DO_DAI_TOKEN = 64

# Thời gian sống của token (giây) - 8 tiếng
THOI_GIAN_SONG_TOKEN = 8 * 60 * 60

# Thuật toán băm mật khẩu
THUAT_TOAN_BAM = "sha256"

# ─────────────────────────────────────────────────────
# CẤU HÌNH GIAO DIỆN SERVER DASHBOARD
# ─────────────────────────────────────────────────────

TEN_UNG_DUNG = "Hệ Thống Quản Lý Trung Tâm Gia Sư Việt Trì"
PHIEN_BAN    = "1.0.0"

