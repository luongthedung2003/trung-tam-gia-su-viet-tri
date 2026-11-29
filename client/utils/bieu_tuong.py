# =============================================================================
# THƯ VIỆN ICON VECTOR SẮC NÉT - CLIENT/UTILS/BIEU_TUONG.PY
# Mô tả: Vẽ icon vector anti-aliased bằng Pillow (supersampling 4x + LANCZOS)
#        thay thế Unicode emoji rời rạc trên Windows Tkinter.
#        Cache PhotoImage theo (ten, size, color) để tái sử dụng an toàn.
# =============================================================================

import tkinter as tk
from PIL import Image, ImageDraw, ImageTk

_ICON_CACHE: dict[tuple[str, int, str], ImageTk.PhotoImage] = {}


def _hex_to_rgba(mau_hex: str, alpha: int = 255) -> tuple[int, int, int, int]:
    h = (mau_hex or "#1E293B").lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    r = int(h[0:2], 16)
    g = int(h[2:4], 16)
    b = int(h[4:6], 16)
    return (r, g, b, alpha)


def _ve_icon_pil(ten: str, size: int, color_hex: str) -> Image.Image:
    s = 4
    w = size * s
    img = Image.new("RGBA", (w, w), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    col = _hex_to_rgba(color_hex, 255)
    soft = _hex_to_rgba(color_hex, 55)
    sw = max(2, round(w * 0.085))  # stroke width cân đối

    def p(x, y):
        return (x * w, y * w)

    def line(pts, width=sw):
        d.line([p(x, y) for x, y in pts], fill=col, width=width, joint="curve")
        for x, y in pts:
            r = width / 2.2
            cx, cy = p(x, y)
            d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=col)

    def rect(x1, y1, x2, y2, radius=0.12, fill=None, outline=col, width=sw):
        d.rounded_rectangle(
            (x1 * w, y1 * w, x2 * w, y2 * w),
            radius=int(radius * w),
            fill=fill,
            outline=outline,
            width=width,
        )

    def circle(cx, cy, r, fill=None, outline=col, width=sw):
        d.ellipse(
            ((cx - r) * w, (cy - r) * w, (cx + r) * w, (cy + r) * w),
            fill=fill,
            outline=outline,
            width=width,
        )

    k = (ten or "grid").lower()

    if k == "home":
        line([(0.14, 0.48), (0.50, 0.16), (0.86, 0.48)])
        line([(0.24, 0.44), (0.24, 0.84), (0.76, 0.84), (0.76, 0.44)])
        line([(0.42, 0.84), (0.42, 0.58), (0.58, 0.58), (0.58, 0.84)])

    elif k in ("plus", "add"):
        line([(0.50, 0.20), (0.50, 0.80)])
        line([(0.20, 0.50), (0.80, 0.50)])

    elif k == "plus_circle":
        circle(0.50, 0.50, 0.36, fill=soft)
        line([(0.50, 0.32), (0.50, 0.68)])
        line([(0.32, 0.50), (0.68, 0.50)])

    elif k == "check":
        line([(0.20, 0.52), (0.42, 0.74), (0.82, 0.28)])

    elif k == "check_circle":
        circle(0.50, 0.50, 0.36, fill=soft)
        line([(0.33, 0.51), (0.45, 0.63), (0.69, 0.37)])

    elif k in ("close", "cancel", "x"):
        line([(0.26, 0.26), (0.74, 0.74)])
        line([(0.74, 0.26), (0.26, 0.74)])

    elif k == "refresh":
        d.arc((0.16 * w, 0.16 * w, 0.84 * w, 0.84 * w), start=35, end=315, fill=col, width=sw)
        line([(0.66, 0.18), (0.84, 0.20), (0.80, 0.38)])

    elif k in ("edit", "pencil"):
        line([(0.22, 0.78), (0.26, 0.60), (0.68, 0.18), (0.82, 0.32), (0.40, 0.74), (0.22, 0.78)])
        line([(0.58, 0.28), (0.72, 0.42)])

    elif k == "trash":
        line([(0.20, 0.28), (0.80, 0.28)])
        line([(0.38, 0.28), (0.38, 0.17), (0.62, 0.17), (0.62, 0.28)])
        line([(0.28, 0.28), (0.32, 0.82), (0.68, 0.82), (0.72, 0.28)])
        line([(0.43, 0.42), (0.44, 0.70)])
        line([(0.57, 0.42), (0.56, 0.70)])

    elif k == "user":
        circle(0.50, 0.33, 0.16, fill=soft)
        d.arc((0.20 * w, 0.55 * w, 0.80 * w, 1.05 * w), start=185, end=355, fill=col, width=sw)

    elif k in ("users", "user_plus"):
        circle(0.40, 0.34, 0.14, fill=soft)
        d.arc((0.14 * w, 0.54 * w, 0.66 * w, 1.00 * w), start=185, end=355, fill=col, width=sw)
        circle(0.68, 0.36, 0.11, fill=None)
        d.arc((0.54 * w, 0.54 * w, 0.88 * w, 0.94 * w), start=220, end=350, fill=col, width=sw)

    elif k in ("clipboard", "list"):
        rect(0.22, 0.20, 0.78, 0.86, radius=0.10, fill=soft)
        rect(0.37, 0.12, 0.63, 0.24, radius=0.06, fill=col, width=max(1, sw // 2))
        line([(0.34, 0.44), (0.66, 0.44)])
        line([(0.34, 0.60), (0.66, 0.60)])
        line([(0.34, 0.74), (0.54, 0.74)])

    elif k in ("book", "school"):
        rect(0.18, 0.20, 0.82, 0.82, radius=0.08, fill=soft)
        line([(0.50, 0.20), (0.50, 0.82)])
        line([(0.28, 0.38), (0.42, 0.38)])
        line([(0.28, 0.54), (0.42, 0.54)])
        line([(0.58, 0.38), (0.72, 0.38)])
        line([(0.58, 0.54), (0.72, 0.54)])

    elif k == "graduation":
        line([(0.12, 0.40), (0.50, 0.22), (0.88, 0.40), (0.50, 0.58), (0.12, 0.40)])
        line([(0.26, 0.48), (0.26, 0.72), (0.50, 0.82), (0.74, 0.72), (0.74, 0.48)])
        line([(0.84, 0.42), (0.84, 0.68)])

    elif k == "calendar":
        rect(0.16, 0.22, 0.84, 0.84, radius=0.10, fill=soft)
        line([(0.16, 0.40), (0.84, 0.40)])
        line([(0.34, 0.14), (0.34, 0.28)])
        line([(0.66, 0.14), (0.66, 0.28)])
        line([(0.32, 0.56), (0.44, 0.56)])
        line([(0.56, 0.56), (0.68, 0.56)])
        line([(0.32, 0.70), (0.44, 0.70)])

    elif k == "layers":
        line([(0.16, 0.34), (0.50, 0.18), (0.84, 0.34), (0.50, 0.50), (0.16, 0.34)])
        line([(0.16, 0.52), (0.50, 0.68), (0.84, 0.52)])
        line([(0.16, 0.68), (0.50, 0.84), (0.84, 0.68)])

    elif k == "repeat":
        line([(0.20, 0.36), (0.78, 0.36)])
        line([(0.64, 0.22), (0.78, 0.36), (0.64, 0.50)])
        line([(0.80, 0.64), (0.22, 0.64)])
        line([(0.36, 0.50), (0.22, 0.64), (0.36, 0.78)])

    elif k in ("chart", "bar_chart"):
        rect(0.18, 0.18, 0.84, 0.84, radius=0.08, fill=soft)
        line([(0.34, 0.72), (0.34, 0.52)])
        line([(0.50, 0.72), (0.50, 0.34)])
        line([(0.66, 0.72), (0.66, 0.44)])

    elif k == "activity":
        line([(0.14, 0.52), (0.32, 0.52), (0.44, 0.24), (0.58, 0.76), (0.70, 0.52), (0.86, 0.52)])

    elif k == "bell":
        d.arc((0.24 * w, 0.18 * w, 0.76 * w, 0.72 * w), start=180, end=360, fill=col, width=sw)
        line([(0.24, 0.45), (0.20, 0.68), (0.80, 0.68), (0.76, 0.45)])
        line([(0.43, 0.78), (0.57, 0.78)])

    elif k == "award":
        circle(0.50, 0.38, 0.22, fill=soft)
        line([(0.38, 0.56), (0.32, 0.86), (0.50, 0.76), (0.68, 0.86), (0.62, 0.56)])

    elif k in ("wallet", "money"):
        rect(0.16, 0.24, 0.84, 0.78, radius=0.10, fill=soft)
        line([(0.16, 0.40), (0.84, 0.40)])
        circle(0.66, 0.59, 0.06, fill=col, width=1)

    elif k == "shield":
        line([(0.50, 0.15), (0.82, 0.27), (0.78, 0.58), (0.50, 0.85), (0.22, 0.58), (0.18, 0.27), (0.50, 0.15)])
        line([(0.38, 0.50), (0.47, 0.59), (0.64, 0.41)])

    elif k == "lock":
        rect(0.22, 0.44, 0.78, 0.84, radius=0.10, fill=soft)
        d.arc((0.32 * w, 0.16 * w, 0.68 * w, 0.56 * w), start=180, end=360, fill=col, width=sw)
        circle(0.50, 0.64, 0.05, fill=col, width=1)

    elif k == "settings":
        circle(0.50, 0.50, 0.18, fill=soft)
        circle(0.50, 0.50, 0.33, fill=None, width=sw)

    elif k == "logout":
        line([(0.52, 0.20), (0.22, 0.20), (0.22, 0.80), (0.52, 0.80)])
        line([(0.44, 0.50), (0.84, 0.50)])
        line([(0.68, 0.34), (0.84, 0.50), (0.68, 0.66)])

    elif k == "server":
        rect(0.18, 0.20, 0.82, 0.46, radius=0.08, fill=soft)
        rect(0.18, 0.54, 0.82, 0.80, radius=0.08, fill=soft)
        circle(0.32, 0.33, 0.04, fill=col, width=1)
        circle(0.32, 0.67, 0.04, fill=col, width=1)

    elif k == "database":
        d.ellipse((0.20 * w, 0.18 * w, 0.80 * w, 0.36 * w), fill=soft, outline=col, width=sw)
        d.arc((0.20 * w, 0.40 * w, 0.80 * w, 0.60 * w), start=0, end=180, fill=col, width=sw)
        d.arc((0.20 * w, 0.64 * w, 0.80 * w, 0.84 * w), start=0, end=180, fill=col, width=sw)
        line([(0.20, 0.27), (0.20, 0.74)])
        line([(0.80, 0.27), (0.80, 0.74)])

    elif k == "search":
        circle(0.44, 0.44, 0.24, fill=soft)
        line([(0.62, 0.62), (0.82, 0.82)])

    elif k == "phone":
        rect(0.30, 0.16, 0.70, 0.84, radius=0.10, fill=soft)
        line([(0.44, 0.72), (0.56, 0.72)])

    elif k == "pin":
        circle(0.50, 0.38, 0.22, fill=soft)
        line([(0.50, 0.60), (0.50, 0.86)])

    elif k == "send":
        line([(0.14, 0.46), (0.86, 0.16), (0.60, 0.86), (0.44, 0.56), (0.14, 0.46)])
        line([(0.44, 0.56), (0.86, 0.16)])

    else:
        rect(0.20, 0.20, 0.45, 0.45, radius=0.06, fill=soft)
        rect(0.55, 0.20, 0.80, 0.45, radius=0.06, fill=soft)
        rect(0.20, 0.55, 0.45, 0.80, radius=0.06, fill=soft)
        rect(0.55, 0.55, 0.80, 0.80, radius=0.06, fill=soft)

    return img.resize((size, size), Image.Resampling.LANCZOS)


def lay_icon(ten: str, size: int = 16, mau: str = "#1E293B") -> ImageTk.PhotoImage:
    """Trả về ImageTk.PhotoImage sắc nét đã được cache."""
    khoa = (ten, int(size), str(mau).upper())
    if khoa not in _ICON_CACHE:
        pil_img = _ve_icon_pil(ten, size, mau)
        _ICON_CACHE[khoa] = ImageTk.PhotoImage(pil_img)
    return _ICON_CACHE[khoa]

