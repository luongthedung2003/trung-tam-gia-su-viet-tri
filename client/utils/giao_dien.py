# =============================================================================
# TIỆN ÍCH GIAO DIỆN SÁNG HIỆN ĐẠI - CLIENT/UTILS/GIAO_DIEN.PY
# Mô tả: Bảng màu Light Theme (Trắng - Indigo/Violet hiện đại), cấu hình
#        ttk.Style đồng bộ và các helper tạo nút, thẻ, bảng, popup chuẩn mực.
# =============================================================================

import tkinter as tk
from tkinter import ttk
from client.utils.bieu_tuong import lay_icon

# ─────────────────────────────────────────────────────
# BẢNG MÀU LIGHT THEME HIỆN ĐẠI
# ─────────────────────────────────────────────────────
MAU_NEN         = "#F1F5F9"   # Nền chính Slate-100 dịu mắt
MAU_CARD        = "#FFFFFF"   # Nền thẻ / khung trắng tinh
MAU_SIDEBAR     = "#FFFFFF"   # Nền thanh menu trái
MAU_VIEN        = "#E2E8F0"   # Viền mỏng Slate-200
MAU_VIEN_DAM    = "#CBD5E1"   # Viền input Slate-300
MAU_INPUT_NEN   = "#FFFFFF"   # Nền ô nhập liệu trắng sạch

MAU_TIM_CHINH   = "#5B21B6"   # Tím Indigo đậm (Nút chính, Tiêu đề)
MAU_TIM_HOVER   = "#4C1D95"   # Tím đậm hơn khi hover
MAU_TIM_NOI     = "#6D28D9"   # Tím sáng nổi bật (Menu đang chọn)
MAU_TIM_NHAT    = "#EDE9FE"   # Tím pastel nhạt (Chọn dòng, badge)

MAU_XANH_LA     = "#059669"   # Xanh ngọc Emerald (Thêm mới / Thành công)
MAU_XANH_DUONG  = "#2563EB"   # Xanh dương (Làm mới / Thông tin)
MAU_CAM         = "#D97706"   # Vàng hổ phách (Cảnh báo / Đang tư vấn)
MAU_DO          = "#DC2626"   # Đỏ hiện đại (Đăng xuất / Xóa)

MAU_CHU_CHINH   = "#0F172A"   # Slate-900 sắc nét
MAU_CHU_PHU     = "#64748B"   # Slate-500 trung tính
MAU_CHU_TRANG   = "#FFFFFF"

# Màu pastel cho các thẻ thống kê Dashboard
PASTEL_TIM      = "#EDE9FE"
PASTEL_HONG     = "#FCE7F3"
PASTEL_XANH     = "#E0F2FE"
PASTEL_VANG     = "#FEF3C7"

FONT_CHINH      = "Segoe UI"


def _dieu_chinh_mau_hex(mau_hex: str, he_so: float) -> str:
    """Làm tối (he_so < 1) hoặc làm sáng nhẹ màu hex cho trạng thái hover."""
    try:
        h = mau_hex.lstrip("#")
        r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
        r = max(0, min(255, int(r * he_so)))
        g = max(0, min(255, int(g * he_so)))
        b = max(0, min(255, int(b * he_so)))
        return f"#{r:02X}{g:02X}{b:02X}"
    except Exception:
        return mau_hex


def cau_hinh_style_ttk(cua_so=None):
    """Cấu hình giao diện sáng hiện đại cho Treeview, Entry, Combobox, Notebook, Scrollbar."""
    style = ttk.Style()
    try:
        style.theme_use("clam")
    except tk.TclError:
        pass

    # Tùy chỉnh dropdown Combobox Listbox cho trắng sạch
    try:
        target = cua_so or tk._default_root
        if target:
            target.option_add("*TCombobox*Listbox.background", "#FFFFFF")
            target.option_add("*TCombobox*Listbox.foreground", MAU_CHU_CHINH)
            target.option_add("*TCombobox*Listbox.selectBackground", MAU_TIM_NHAT)
            target.option_add("*TCombobox*Listbox.selectForeground", MAU_TIM_CHINH)
            target.option_add("*TCombobox*Listbox.font", (FONT_CHINH, 10))
    except Exception:
        pass

    # ── Treeview (Bảng dữ liệu) ──
    style.configure(
        "Treeview",
        background=MAU_CARD,
        foreground=MAU_CHU_CHINH,
        fieldbackground=MAU_CARD,
        borderwidth=0,
        relief="flat",
        rowheight=36,
        font=(FONT_CHINH, 10),
    )
    style.configure(
        "Treeview.Heading",
        background="#F8FAFC",
        foreground="#334155",
        relief="flat",
        borderwidth=1,
        bordercolor="#E2E8F0",
        lightcolor="#F8FAFC",
        darkcolor="#E2E8F0",
        padding=(10, 9),
        font=(FONT_CHINH, 9, "bold"),
    )
    style.map(
        "Treeview.Heading",
        background=[("active", "#EEF2FF")],
        foreground=[("active", MAU_TIM_CHINH)],
    )
    style.map(
        "Treeview",
        background=[("selected", MAU_TIM_NHAT)],
        foreground=[("selected", MAU_TIM_CHINH)],
    )

    # ── Combobox (trắng sạch, viền mảnh, không bị xám bệt clam) ──
    style.configure(
        "TCombobox",
        fieldbackground="#FFFFFF",
        background="#F8FAFC",
        foreground=MAU_CHU_CHINH,
        bordercolor=MAU_VIEN_DAM,
        lightcolor="#FFFFFF",
        darkcolor="#FFFFFF",
        arrowcolor=MAU_TIM_CHINH,
        arrowsize=13,
        padding=(8, 6),
        font=(FONT_CHINH, 10),
    )
    style.map(
        "TCombobox",
        fieldbackground=[("readonly", "#FFFFFF"), ("disabled", "#F8FAFC")],
        background=[("active", "#EDE9FE"), ("readonly", "#F8FAFC")],
        foreground=[("readonly", MAU_CHU_CHINH), ("disabled", MAU_CHU_PHU)],
        selectbackground=[("readonly", "#FFFFFF")],
        selectforeground=[("readonly", MAU_CHU_CHINH)],
        bordercolor=[("focus", MAU_TIM_NOI), ("hover", MAU_TIM_NOI), ("readonly", MAU_VIEN_DAM)],
    )

    # ── Entry (nền trắng, viền slate, focus tím) ──
    style.configure(
        "TEntry",
        fieldbackground="#FFFFFF",
        foreground=MAU_CHU_CHINH,
        bordercolor=MAU_VIEN_DAM,
        lightcolor="#FFFFFF",
        darkcolor="#FFFFFF",
        insertcolor=MAU_TIM_CHINH,
        padding=(9, 6),
        font=(FONT_CHINH, 10),
    )
    style.map(
        "TEntry",
        bordercolor=[("focus", MAU_TIM_NOI), ("hover", "#94A3B8")],
    )

    # ── Notebook & Tab (Tab phẳng gọn gàng) ──
    style.configure(
        "TNotebook",
        background=MAU_NEN,
        borderwidth=0,
        tabmargins=(0, 0, 0, 0),
    )
    style.configure(
        "TNotebook.Tab",
        background="#E2E8F0",
        foreground="#475569",
        borderwidth=0,
        padding=(18, 9),
        font=(FONT_CHINH, 10, "bold"),
    )
    style.map(
        "TNotebook.Tab",
        background=[("selected", MAU_CARD), ("active", "#EEF2FF")],
        foreground=[("selected", MAU_TIM_CHINH), ("active", MAU_TIM_CHINH)],
        expand=[("selected", (0, 2, 0, 0))],
    )

    # Notebook ẩn thanh tab (khi các mục con đã được tách lên Sidebar)
    style.layout("AnTab.TNotebook.Tab", [])
    style.configure("AnTab.TNotebook", background=MAU_NEN, borderwidth=0, tabmargins=(0, 0, 0, 0))

    # ── Scrollbar mảnh phẳng ──
    for orient in ("Vertical.TScrollbar", "Horizontal.TScrollbar"):
        style.configure(
            orient,
            troughcolor="#F1F5F9",
            background="#CBD5E1",
            bordercolor="#F1F5F9",
            lightcolor="#CBD5E1",
            darkcolor="#CBD5E1",
            arrowcolor="#64748B",
            borderwidth=0,
            relief="flat",
            width=10,
        )
        style.map(
            orient,
            background=[("active", "#94A3B8"), ("pressed", "#64748B")],
        )


_EMOJI_ICON_MAP = {
    "🔄": "refresh",
    "➕": "plus",
    "✏️": "edit",
    "✏": "edit",
    "🗑": "trash",
    "🗑️": "trash",
    "✅": "check",
    "❌": "close",
    "💾": "check_circle",
    "👥": "users",
    "▶": "check",
    "⏸": "settings",
    "🔁": "repeat",
    "💵": "wallet",
    "💰": "wallet",
    "🧾": "clipboard",
    "📞": "phone",
    "📝": "edit",
    "🔍": "search",
    "📢": "bell",
    "📩": "bell",
    "🔓": "lock",
    "🔐": "lock",
    "🧹": "refresh",
    "📅": "calendar",
    "🏆": "award",
    "🧮": "chart",
    "📊": "chart",
    "🤝": "user_plus",
}


def _tach_emoji_icon(text: str) -> tuple[str | None, str]:
    """Tách emoji đầu chuỗi nút để tự động chuyển sang icon vector PIL đồng bộ."""
    s = (text or "").lstrip()
    for emo, icon_name in _EMOJI_ICON_MAP.items():
        if s.startswith(emo):
            sach = s[len(emo):].lstrip()
            return icon_name, sach
    if s.startswith("+ "):
        return "plus", s[2:].lstrip()
    return None, text


def tao_nut(cha, text: str, command, mau_nen: str = MAU_TIM_CHINH,
            mau_chu: str = MAU_CHU_TRANG, font_size: int = 10,
            bold: bool = True, padx: int = 14, pady: int = 7,
            icon: str | None = None, icon_size: int = 15,
            rong: int | None = None, cao: int | None = None) -> tk.Button:
    """Tạo nút phẳng hiện đại có hiệu ứng hover và icon vector sắc nét."""
    kieu = "bold" if bold else "normal"
    mau_hover = _dieu_chinh_mau_hex(mau_nen, 0.92)
    hien_thi_text = text
    if icon is None:
        auto_ico, text_sach = _tach_emoji_icon(text)
        if auto_ico:
            icon = auto_ico
            hien_thi_text = text_sach

    kwargs = {}
    if icon:
        img = lay_icon(icon, size=icon_size, mau=mau_chu)
        kwargs["image"] = img
        kwargs["compound"] = tk.LEFT
    if rong is not None:
        kwargs["width"] = rong
    if cao is not None:
        kwargs["height"] = cao

    nut = tk.Button(
        cha,
        text=f" {hien_thi_text}" if (icon and hien_thi_text and not hien_thi_text.startswith(" ")) else hien_thi_text,
        command=command,
        font=(FONT_CHINH, font_size, kieu),
        bg=mau_nen,
        fg=mau_chu,
        activebackground=mau_hover,
        activeforeground=mau_chu,
        relief=tk.FLAT,
        bd=0,
        padx=padx,
        pady=pady,
        cursor="hand2",
        **kwargs,
    )
    if icon:
        nut._icon_ref = kwargs["image"]

    nut._gd_mau_nen = mau_nen
    nut._gd_mau_hover = mau_hover
    nut.bind("<Enter>", lambda _e: nut.config(bg=getattr(nut, "_gd_mau_hover", mau_hover)))
    nut.bind("<Leave>", lambda _e: nut.config(bg=getattr(nut, "_gd_mau_nen", mau_nen)))
    return nut


def trang_tri_bang(tree: ttk.Treeview, mau_chan: str = "#FFFFFF", mau_le: str = "#F8FAFC"):
    """Cấu hình sọc ngựa vằn dịu mắt cho Treeview."""
    tree.tag_configure("chan", background=mau_chan)
    tree.tag_configure("le", background=mau_le)


def gan_cuon_ngang_cho_bang(khung_cha: tk.Frame, bang: ttk.Treeview):
    """Bổ sung thanh cuộn ngang gọn dưới Treeview nếu cần."""
    cuon_ngang = ttk.Scrollbar(khung_cha, orient=tk.HORIZONTAL, command=bang.xview)
    bang.configure(xscrollcommand=cuon_ngang.set)
    cuon_ngang.pack(side=tk.BOTTOM, fill=tk.X)
    return cuon_ngang


def _xu_ly_cuon_chuot_toan_cuc(event):
    """Định tuyến sự kiện lăn chuột thông minh cho widget nội bộ hoặc KhungCuonDoc cha."""
    widget = event.widget
    if not widget:
        return
    try:
        if not widget.winfo_exists():
            return
    except tk.TclError:
        return

    buoc = int(-1 * (event.delta / 120))
    if buoc == 0 and event.delta:
        buoc = -1 if event.delta > 0 else 1
    if buoc == 0:
        return

    w = widget
    while w is not None:
        if isinstance(w, (tk.Text, ttk.Treeview, tk.Listbox)):
            try:
                lo, hi = w.yview()
                if (lo, hi) != (0.0, 1.0):
                    return
            except Exception:
                pass
        elif isinstance(w, tk.Canvas) and getattr(w, "_la_khung_cuon", False):
            try:
                lo, hi = w.yview()
                if (lo, hi) != (0.0, 1.0):
                    w.yview_scroll(buoc, "units")
                    return "break"
            except Exception:
                pass
        elif isinstance(w, tk.Canvas):
            try:
                lo, hi = w.yview()
                sr = w.cget("scrollregion")
                if sr and (lo, hi) != (0.0, 1.0):
                    if w is not widget or not w.bind("<MouseWheel>"):
                        w.yview_scroll(buoc, "units")
                    return
            except Exception:
                pass
        w = getattr(w, "master", None)


class KhungCuonDoc(tk.Frame):
    """Khung chứa tự động cuộn dọc khi nội dung cao hơn màn hình, giữ nguyên giãn toàn màn hình khi nội dung vừa."""

    def __init__(self, cha, bg: str = MAU_NEN, padx: int = 0, pady: int = 0):
        super().__init__(cha, bg=bg)
        self._bg = bg
        self._trang_thai_cu = None

        self.canvas = tk.Canvas(self, bg=bg, highlightthickness=0, bd=0)
        self.canvas._la_khung_cuon = True
        self.scrollbar = ttk.Scrollbar(self, orient=tk.VERTICAL, command=self.canvas.yview)
        self.canvas.configure(yscrollcommand=self.scrollbar.set)
        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        self.noi_dung = tk.Frame(self.canvas, bg=bg, padx=padx, pady=pady)
        self._win_id = self.canvas.create_window((0, 0), window=self.noi_dung, anchor="nw")

        self.canvas.bind("<Configure>", self._cap_nhat_khung)
        self.noi_dung.bind("<Configure>", self._cap_nhat_khung)

        try:
            top = self.winfo_toplevel()
            if not getattr(top, "_da_gan_cuon_chuot", False):
                top.bind("<MouseWheel>", _xu_ly_cuon_chuot_toan_cuc, add="+")
                top._da_gan_cuon_chuot = True
        except Exception:
            pass

    def _cap_nhat_khung(self, _e=None):
        if not self.winfo_exists() or not self.canvas.winfo_exists():
            return
        cw = self.canvas.winfo_width()
        ch = self.canvas.winfo_height()
        if cw <= 1 or ch <= 1:
            return
        req_h = max(self.noi_dung.winfo_reqheight(), ch)
        trang_thai = (cw, ch, req_h)
        if trang_thai == self._trang_thai_cu:
            return
        self._trang_thai_cu = trang_thai

        self.canvas.itemconfig(self._win_id, width=cw, height=req_h)
        self.canvas.configure(scrollregion=(0, 0, cw, req_h))
        if req_h > ch + 2:
            if not self.scrollbar.winfo_ismapped():
                self.scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        else:
            if self.scrollbar.winfo_ismapped():
                self.scrollbar.pack_forget()
                self.canvas.yview_moveto(0.0)

    def cuon_ve_dau(self):
        if self.canvas.winfo_exists():
            self.canvas.yview_moveto(0.0)
            self._trang_thai_cu = None
            self.after_idle(self._cap_nhat_khung)


def tao_khung_cuon(cha, bg: str = MAU_NEN, padx: int = 0, pady: int = 0) -> KhungCuonDoc:
    """Khởi tạo nhanh khung cuộn dọc thông minh cho trang dài."""
    return KhungCuonDoc(cha, bg=bg, padx=padx, pady=pady)


def can_giua_cua_so(cua_so: tk.Toplevel, rong: int | None = None, cao: int | None = None):
    """Tự động căn giữa cửa sổ popup và đảm bảo không bị cắt nút dưới đáy."""
    cua_so.update_idletasks()
    scr_w = cua_so.winfo_screenwidth()
    scr_h = cua_so.winfo_screenheight()
    w = rong or max(cua_so.winfo_reqwidth(), 420)
    h = max(cao or 0, cua_so.winfo_reqheight() + 18)
    w = min(w, scr_w - 60)
    h = min(h, scr_h - 80)
    x = max(0, (scr_w - w) // 2)
    y = max(0, (scr_h - h) // 2)
    cua_so.geometry(f"{w}x{h}+{x}+{y}")
    cua_so.minsize(min(w, 360), min(h, 240))
    cua_so.bind("<Escape>", lambda _e: cua_so.destroy())


def gan_tooltip(widget: tk.Widget, noi_dung: str):
    """Hiển thị hộp chú thích gọn nhẹ khi di chuột qua widget."""
    trang_thai = {"win": None}

    def _hien(_e=None):
        if trang_thai["win"] is not None or not widget.winfo_exists():
            return
        win = tk.Toplevel(widget)
        win.wm_overrideredirect(True)
        try:
            win.attributes("-topmost", True)
        except tk.TclError:
            pass
        khung = tk.Frame(win, bg="#0F172A", padx=10, pady=6, highlightbackground="#334155", highlightthickness=1)
        khung.pack()
        tk.Label(
            khung, text=noi_dung, font=(FONT_CHINH, 9),
            fg="#F8FAFC", bg="#0F172A", justify=tk.LEFT, wraplength=320,
        ).pack()
        win.update_idletasks()
        x = widget.winfo_rootx()
        y = widget.winfo_rooty() + widget.winfo_height() + 6
        scr_w = win.winfo_screenwidth()
        w = win.winfo_reqwidth()
        if x + w > scr_w - 12:
            x = max(8, scr_w - w - 12)
        win.wm_geometry(f"+{x}+{y}")
        trang_thai["win"] = win

    def _an(_e=None):
        win = trang_thai.get("win")
        trang_thai["win"] = None
        if win is not None:
            try:
                win.destroy()
            except tk.TclError:
                pass

    widget.bind("<Enter>", _hien, add="+")
    widget.bind("<Leave>", _an, add="+")
    widget.bind("<ButtonPress>", _an, add="+")
    widget.bind("<Destroy>", _an, add="+")
    return trang_thai

