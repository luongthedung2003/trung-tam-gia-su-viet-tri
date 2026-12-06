# =============================================================================
# TIỆN ÍCH XEM ẢNH / MỞ TỆP MINH CHỨNG - CLIENT/UTILS/XEM_MINH_CHUNG.PY
# Mô tả: Tải nội dung base64 của 1 tệp minh chứng từ Server qua TCP Socket,
#        hiển thị xem trước ảnh trực tiếp bằng Pillow hoặc lưu & mở tài liệu.
# =============================================================================

import base64
import io
import os
import tempfile
import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk

from client.utils import giao_dien as GD

ANH_EXTS = (".png", ".jpg", ".jpeg", ".bmp", ".webp")


def mo_xem_minh_chung(parent, controller, mc_meta: dict):
    """Tải dữ liệu tệp từ Server và mở cửa sổ xem ảnh / lưu mở tệp."""
    ma_mc = mc_meta.get("ma_minh_chung")
    if not ma_mc:
        return
    kq = controller.lay_noi_dung_minh_chung(int(ma_mc))
    if not kq.get("thanh_cong") or not kq.get("du_lieu"):
        messagebox.showerror("Lỗi", kq.get("thong_bao") or "Không tải được tệp minh chứng.", parent=parent)
        return

    du_lieu = kq["du_lieu"]
    ten_tep = du_lieu.get("ten_tep") or f"minh_chung_{ma_mc}"
    ext = (du_lieu.get("dinh_dang") or os.path.splitext(ten_tep)[1]).lower()
    b64_str = (du_lieu.get("du_lieu_base64") or "").strip()
    if not b64_str or b64_str.startswith("FILE:"):
        messagebox.showerror(
            "Thiếu tệp trên máy chủ",
            du_lieu.get("loi_tep") or f"Không tìm thấy dữ liệu của tệp '{ten_tep}' trên máy chủ.",
            parent=parent,
        )
        return
    try:
        raw = base64.b64decode(b64_str)
    except Exception as loi_b64:
        messagebox.showerror("Lỗi giải mã tệp", f"Không thể đọc dữ liệu tệp '{ten_tep}': {loi_b64}", parent=parent)
        return

    cs = tk.Toplevel(parent)
    cs.title(f"Xem minh chứng — {ten_tep}")
    cs.configure(bg=GD.MAU_CARD)
    cs.grab_set()

    khung = tk.Frame(cs, bg=GD.MAU_CARD, padx=20, pady=16)
    khung.pack(fill=tk.BOTH, expand=True)

    tk.Label(
        khung,
        text=f"{ten_tep}  •  Loại: {du_lieu.get('loai_minh_chung')}  •  Trạng thái: {du_lieu.get('trang_thai_duyet')}",
        font=(GD.FONT_CHINH, 10, "bold"), fg=GD.MAU_TIM_CHINH, bg=GD.MAU_CARD
    ).pack(anchor=tk.W, pady=(0, 4))
    if du_lieu.get("ghi_chu"):
        tk.Label(khung, text=f"Ghi chú gia sư: {du_lieu['ghi_chu']}", font=(GD.FONT_CHINH, 9),
                 fg=GD.MAU_CHU_PHU, bg=GD.MAU_CARD).pack(anchor=tk.W, pady=(0, 8))

    if ext in ANH_EXTS:
        try:
            img = Image.open(io.BytesIO(raw))
            img.thumbnail((680, 460), Image.Resampling.LANCZOS)
            photo = ImageTk.PhotoImage(img)
            lbl_anh = tk.Label(khung, image=photo, bg="#F8FAFC", highlightbackground=GD.MAU_VIEN, highlightthickness=1)
            lbl_anh._photo_ref = photo
            lbl_anh.pack(pady=(4, 12))
        except Exception as loi:
            tk.Label(khung, text=f"Không thể hiển thị ảnh xem trước: {loi}", font=(GD.FONT_CHINH, 10),
                     fg=GD.MAU_DO, bg=GD.MAU_CARD).pack(pady=16)
    else:
        hop = tk.Frame(khung, bg="#F8FAFC", padx=20, pady=20, highlightbackground=GD.MAU_VIEN, highlightthickness=1)
        hop.pack(fill=tk.X, pady=(4, 12))
        tk.Label(
            hop,
            text=f"Tệp tài liệu: {ten_tep} ({len(raw) / 1024:.1f} KB)\nNhấn 'Mở bằng ứng dụng ngoài' hoặc 'Tải xuống máy' để xem chi tiết nội dung.",
            font=(GD.FONT_CHINH, 10), fg=GD.MAU_CHU_CHINH, bg="#F8FAFC", justify=tk.LEFT
        ).pack(anchor=tk.W)

    def _mo_ngoai():
        try:
            tmp_dir = tempfile.mkdtemp(prefix="gsvt_mc_")
            duong_dan = os.path.join(tmp_dir, os.path.basename(ten_tep))
            with open(duong_dan, "wb") as f:
                f.write(raw)
            os.startfile(duong_dan)
        except Exception as loi:
            messagebox.showerror("Không mở được tệp", str(loi), parent=cs)

    def _tai_ve():
        luu_tai = filedialog.asksaveasfilename(
            parent=cs,
            initialfile=os.path.basename(ten_tep),
            title="Lưu tệp minh chứng về máy",
        )
        if luu_tai:
            with open(luu_tai, "wb") as f:
                f.write(raw)
            messagebox.showinfo("Đã lưu", f"Đã lưu tệp tại:\n{luu_tai}", parent=cs)

    hang_nut = tk.Frame(khung, bg=GD.MAU_CARD)
    hang_nut.pack(fill=tk.X)
    GD.tao_nut(hang_nut, text="Mở bằng ứng dụng ngoài", icon="search", command=_mo_ngoai,
               mau_nen=GD.MAU_TIM_CHINH, mau_chu=GD.MAU_CHU_TRANG, font_size=9, padx=12, pady=7).pack(side=tk.LEFT, padx=(0, 8))
    GD.tao_nut(hang_nut, text="Tải xuống máy", icon="plus", command=_tai_ve,
               mau_nen="#EFF6FF", mau_chu="#1D4ED8", font_size=9, padx=12, pady=7).pack(side=tk.LEFT, padx=(0, 8))
    GD.tao_nut(hang_nut, text="Đóng", command=cs.destroy,
               mau_nen="#E2E8F0", mau_chu=GD.MAU_CHU_CHINH, font_size=9, padx=12, pady=7).pack(side=tk.RIGHT)

    GD.can_giua_cua_so(cs, 740 if ext in ANH_EXTS else 520)

