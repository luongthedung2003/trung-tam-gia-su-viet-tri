# Dockerfile dùng để deploy Socket Server lên Railway Cloud
FROM python:3.11-slim

WORKDIR /app

# Cài đặt thư viện phụ thuộc
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy mã nguồn common và server
COPY common/ ./common/
COPY server/ ./server/

# Đảm bảo log in ra ngay lập tức trên Railway console
ENV PYTHONUNBUFFERED=1

# Chạy Server ở chế độ Cloud (không GUI Tkinter)
CMD ["python", "server/main_server_cloud.py"]

