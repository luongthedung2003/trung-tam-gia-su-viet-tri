# Hệ Thống Quản Lý Trung Tâm Gia Sư Việt Trì
**Đồ án Lập trình Mạng — Kiến trúc Client-Server (Socket TCP/IP) theo mô hình MVC**

> **Cam kết môn học:** Đây là ứng dụng **Lập trình Mạng thuần túy** sử dụng **Socket TCP/IP đa luồng** (`socket` + `threading`) và giao diện **Desktop GUI (Tkinter)**. Hoàn toàn **KHÔNG** sử dụng công nghệ Web hay HTTP/REST API.

---

## 1. Cấu trúc thư mục theo mô hình MVC

```text
giasuvietri_app/
├── common/                        # Dùng chung Server & Client
│   ├── cau_hinh.py                # Cấu hình IP/Port, MySQL (XAMPP / Railway ENV)
│   └── giao_thuc.py               # Giao thức đóng gói TCP (4-byte Length Prefix + JSON)
│
├── server/                        # PHÍA SERVER (Socket Server + MySQL)
│   ├── main_server.py             # Chạy Local kèm Dashboard Tkinter giám sát
│   ├── main_server_cloud.py       # Chạy Cloud (Railway) chế độ Headless không GUI
│   ├── models/                    # [M] Đối tượng dữ liệu (TaiKhoan, HocVien, GiaSu, LopHoc, NhuCau)
│   ├── dao/                       # [M] Tầng truy vấn MySQL (Connection Pool)
│   ├── controllers/               # [C] Điều phối gói tin & Thread phục vụ từng Client
│   ├── views/                     # [V] Dashboard Desktop giám sát kết nối & Log TCP
│   └── utils/                     # Kết nối CSDL Pool & Quản lý phiên Token
│
├── client/                        # PHÍA CLIENT (Desktop GUI Tkinter)
│   ├── main_client.py             # Điểm khởi chạy ứng dụng Client Desktop
│   ├── models/                    # [M] Phiên đăng nhập & DTO phía Client
│   ├── controllers/               # [C] Bắt sự kiện giao diện, gửi/nhận gói tin TCP
│   ├── views/                     # [V] Màn hình Đăng nhập, Màn hình chính, Nhu cầu, Gia sư, Lớp học
│   └── utils/                     # KetNoiServer (Quản lý TCP Socket phía Client)
│
├── Dockerfile                     # Đóng gói Server chạy trên Railway
├── railway.toml                   # Cấu hình khởi chạy Railway
└── requirements.txt               # Thư viện Python (mysql-connector-python)
```

---

## 2. Hướng dẫn chạy Local (XAMPP)

### Bước 1: Chuẩn bị CSDL MySQL trên XAMPP
1. Mở **XAMPP Control Panel** → bấm **Start** mục **MySQL**.
2. Mở trình duyệt vào `http://localhost/phpmyadmin`.
3. Tạo database `giasuvietri_db` (nếu chưa có) và **Import** file `database_schema.sql`.

### Bước 2: Chạy Socket Server (kèm Dashboard giám sát)
```bash
python server/main_server.py
```

### Bước 3: Chạy Client Desktop (có thể mở nhiều cửa sổ Client cùng lúc)
```bash
python client/main_client.py
```

**Tài khoản mẫu để đăng nhập thử:**
- Admin: `admin` / Mật khẩu: `admin`
- CSKH: `cskh_mai` / Mật khẩu: `cskh_mai`
- Đào tạo: `daotao_tuan` / Mật khẩu: `daotao_tuan`
- Gia sư: `giasu_quang` / Mật khẩu: `giasu_quang`

---

## 3. Hướng dẫn Deploy Server lên Railway Cloud

1. Đẩy thư mục `giasuvietri_app` lên **GitHub** (để chế độ Public).
2. Trên **Railway.app**, tạo Project mới → **Deploy from GitHub repo**.
3. Thêm dịch vụ **MySQL** vào cùng Project trên Railway, sau đó import file `database_schema.sql` vào MySQL của Railway.
4. Trong phần **Variables** của Service Python Server, liên kết các biến môi trường MySQL từ dịch vụ MySQL (`MYSQLHOST`, `MYSQLPORT`, `MYSQLDATABASE`, `MYSQLUSER`, `MYSQLPASSWORD`).
5. Trong phần **Settings → Networking** của Service Python Server, bật **TCP Proxy** (chỉ định port `8888`). Railway sẽ cấp cho bạn địa chỉ public dạng `viaduct.proxy.rlwy.net:12345`.
6. Trên máy Local chạy Client, cập nhật biến môi trường hoặc sửa trong `common/cau_hinh.py`:
   ```python
   CLIENT_KET_NOI_HOST = "viaduct.proxy.rlwy.net"
   CLIENT_KET_NOI_PORT = 12345
   ```
   Sau đó chạy `python client/main_client.py` để kết nối trực tiếp tới Server trên Cloud qua TCP Socket!

