#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""hook_card.py — كارت الهوك (أول فريم) 1080×1920 من عنوان + صورة.

الاستخدام:
  python3 hook_card.py --title "لما المدير يقول تمام" --image char.png \
      --logo logo-fruit-company.jpg --logo-pos bottom-right --style all --sheet sheet.png

  python3 hook_card.py --title "..." --image char.png --style neon      # ستايل واحد بالاسم
  python3 hook_card.py --title "..." --image char.png --style 6         # أو بالرقم
  python3 hook_card.py --list                                           # أسماء وستايلات

الستايلات ١٢، كل واحد شخصية بصرية مختلفة (مش نفس التصميم بألوان).
"""
import argparse, os, sys, json
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps

W, H = 1080, 1920
SAFE = 64
FONT_DIR = "/usr/share/fonts/truetype/noto/"
F = {
    "sans_black": FONT_DIR + "NotoSansArabic-Black.ttf",
    "sans_xbold": FONT_DIR + "NotoSansArabic-ExtraBold.ttf",
    "sans_bold": FONT_DIR + "NotoSansArabic-Bold.ttf",
    "cond_black": FONT_DIR + "NotoSansArabic-CondensedBlack.ttf",
    "kufi_black": FONT_DIR + "NotoKufiArabic-Black.ttf",
    "kufi_bold": FONT_DIR + "NotoKufiArabic-Bold.ttf",
    "naskh_bold": FONT_DIR + "NotoNaskhArabic-Bold.ttf",
    "naskh_semi": FONT_DIR + "NotoNaskhArabic-SemiBold.ttf",
}
AR = dict(direction="rtl", language="ar")
BADGE = [None]

# ---------------------------------------------------------------- helpers
def font(key, size):
    return ImageFont.truetype(F[key], size)

def tlen(d, txt, f):
    return d.textlength(txt, font=f, **AR)

def wrap(d, text, f, max_w):
    words, lines, cur = text.split(), [], ""
    for w in words:
        cand = (cur + " " + w).strip()
        if not cur or tlen(d, cand, f) <= max_w:
            cur = cand
        else:
            lines.append(cur); cur = w
    if cur:
        lines.append(cur)
    return lines

def fit(d, text, fkey, max_w, max_h, max_size, min_size=44, gap=1.20):
    size = max_size
    while size > min_size:
        f = font(fkey, size)
        lines = wrap(d, text, f, max_w)
        lh = int(size * gap)
        if len(lines) * lh <= max_h and all(tlen(d, l, f) <= max_w for l in lines):
            return f, lines, lh, size
        size -= 6
    f = font(fkey, min_size)
    return f, wrap(d, text, f, max_w), int(min_size * gap), min_size

def cover(im, w, h, fx=0.5, fy=0.32):
    iw, ih = im.size
    s = max(w / iw, h / ih)
    nw, nh = max(1, int(iw * s + .5)), max(1, int(ih * s + .5))
    im = im.resize((nw, nh), Image.LANCZOS)
    x, y = int((nw - w) * fx), int((nh - h) * fy)
    return im.crop((x, y, x + w, y + h))

def gradient(size, top, bottom):
    top = tuple(top) + ((255,) if len(top) == 3 else ())
    bottom = tuple(bottom) + ((255,) if len(bottom) == 3 else ())
    w, h = size
    g = Image.new("L", (1, h))
    for y in range(h):
        g.putpixel((0, y), int(255 * (y / max(1, h - 1)) ** 0.85))
    g = g.resize((w, h))
    a = Image.new("RGBA", (w, h), top)
    b = Image.new("RGBA", (w, h), bottom)
    return Image.composite(b, a, g)

def load_logo(path):
    if not path or not os.path.exists(path):
        return None
    im = Image.open(path).convert("RGBA")
    return im

def logo_rect(pos, logo, frac, margin=SAFE):
    lw = int(W * frac)
    lh = int(logo.height * lw / logo.width)
    if pos.endswith("right"):
        x = W - margin - lw
    elif pos.endswith("left"):
        x = margin
    else:
        x = (W - lw) // 2
    if pos.startswith("top"):
        y = margin
    elif pos.startswith("bottom"):
        y = H - margin - lh
    else:
        y = H - margin - lh - 40
    return (x, y, x + lw, y + lh), (lw, lh)

def paste_logo(card, logo, pos, frac=0.20, margin=SAFE, opacity=255):
    if logo is None:
        return None
    r, (lw, lh) = logo_rect(pos, logo, frac, margin)
    lg = logo.resize((lw, lh), Image.LANCZOS)
    if opacity < 255:
        a = lg.split()[3].point(lambda v: v * opacity // 255)
        lg.putalpha(a)
    card.alpha_composite(lg, (r[0], r[1]))
    return r

def _c(c):
    c = tuple(c)
    return c + ((255,) if len(c) == 3 else ())

def text_block(card, lines, f, lh, region, fill, align="center", stroke=0, stroke_fill=None,
               shadow=None, glow=None):
    """region = (x0,y0,x1,y1). يرسم السطور جوه المنطقة."""
    d = ImageDraw.Draw(card)
    x0, y0, x1, y1 = region
    total = lh * len(lines)
    y = y0 + (y1 - y0 - total) // 2 + lh // 2
    for ln in lines:
        if align == "center":
            x = (x0 + x1) // 2
        elif align == "right":
            x = x1
        else:
            x = x0
        anchor = {"center": "mm", "right": "rm", "left": "lm"}[align]
        if glow:
            gcol, gsize = glow
            gl = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            gd = ImageDraw.Draw(gl)
            gd.text((x, y), ln, font=f, fill=_c(gcol), anchor=anchor, **AR)
            gl = gl.filter(ImageFilter.GaussianBlur(gsize))
            card.alpha_composite(gl)
        if shadow:
            d.text((x + shadow[0], y + shadow[1]), ln, font=f, fill=_c(shadow[2]), anchor=anchor, **AR)
        d.text((x, y), ln, font=f, fill=_c(fill), anchor=anchor,
               stroke_width=stroke, stroke_fill=_c(stroke_fill) if stroke_fill else None, **AR)
        y += lh
    return (x0, y0, x1, y1)

def base(bg=(14, 15, 17)):
    return Image.new("RGBA", (W, H), bg + (255,))

def kicker(card, text, xy, fkey="sans_bold", size=40, fill=(255, 255, 255), anchor="mm", spacing=10):
    d = ImageDraw.Draw(card)
    f = font(fkey, size)
    d.text(xy, text, font=f, fill=fill + (255,), anchor=anchor, **AR)

# ---------------------------------------------------------------- styles
def st1_bold_band(title, img, logo, lpos):
    """١ — شريط عريض: خلفية غامقة، عنوان أبيض ضخم، خط دهبي فاصل."""
    card = base((12, 34, 38))
    d = ImageDraw.Draw(card)
    lr = logo_rect(lpos, logo, 0.20) if logo else None
    y0 = (lr[0][3] + 40) if (lr and lpos.startswith("top")) else 220
    y1 = (lr[0][1] - 40) if (lr and lpos.startswith("bottom")) else H - 300
    f, lines, lh, size = fit(d, title, "sans_black", W - 2 * SAFE, int((y1 - y0) * .78), 210, 96, 1.16)
    tb = text_block(card, lines, f, lh, (SAFE, y0, W - SAFE, y1), (255, 255, 255), "center")
    d.rectangle((W // 2 - 90, y1 + 40, W // 2 + 90, y1 + 56), fill=(201, 167, 90, 255))
    kicker(card, "حلقة جديدة", (W // 2, y0 - 90), size=44, fill=(201, 167, 90))
    if logo: paste_logo(card, logo, lpos, 0.20)
    return card

def st2_kufi_block(title, img, logo, lpos):
    """٢ — بلوك كوفي: إطار بزوايا، عنوان دهبي، خلفية فحمية."""
    card = base((20, 21, 24))
    d = ImageDraw.Draw(card)
    lr = logo_rect(lpos, logo, 0.16) if logo else None
    y0 = (lr[0][3] + 60) if (lr and lpos.startswith("top")) else 260
    y1 = (lr[0][1] - 60) if (lr and lpos.startswith("bottom")) else H - 340
    f, lines, lh, size = fit(d, title, "kufi_black", W - 2 * SAFE - 80, int((y1 - y0) * .8), 190, 90, 1.34)
    text_block(card, lines, f, lh, (SAFE + 40, y0, W - SAFE - 40, y1), (232, 193, 90), "center")
    m, L = 56, 130
    corners = [(m, m, 1, 1, "top-left"), (W - m, m, -1, 1, "top-right"),
               (m, H - m, 1, -1, "bottom-left"), (W - m, H - m, -1, -1, "bottom-right")]
    for (cx, cy, dx, dy, tag) in corners:
        if logo and tag == lpos:
            continue
        d.line((cx, cy, cx + dx * L, cy), fill=(232, 193, 90, 255), width=6)
        d.line((cx, cy, cx, cy + dy * L), fill=(232, 193, 90, 255), width=6)
    if logo: paste_logo(card, logo, lpos, 0.16)
    return card

def st3_naskh_paper(title, img, logo, lpos):
    """٣ — ورق ونسخ: خلفية كريمي، خط نسخ، خطوط رفيعة."""
    card = base((243, 236, 224))
    d = ImageDraw.Draw(card)
    lr = logo_rect(lpos, logo, 0.18) if logo else None
    y0 = (lr[0][3] + 60) if (lr and lpos.startswith("top")) else 300
    y1 = (lr[0][1] - 60) if (lr and lpos.startswith("bottom")) else H - 380
    y0 = 640; y1 = H - 620
    d.line((SAFE, y0 - 90, W - SAFE, y0 - 90), fill=(27, 26, 23, 255), width=4)
    f, lines, lh, size = fit(d, title, "naskh_bold", W - 2 * SAFE, int((y1 - y0) * .8), 185, 84, 1.30)
    text_block(card, lines, f, lh, (SAFE, y0, W - SAFE, y1), (27, 26, 23), "center")
    d.line((SAFE, y1 + 60, W - SAFE, y1 + 60), fill=(27, 26, 23, 255), width=4)
    d.ellipse((W // 2 - 14, y1 + 46, W // 2 + 14, y1 + 74), fill=(176, 58, 46, 255))
    kicker(card, "فيديوهات أحمد سلامه", (W // 2, y0 - 130), "naskh_semi", 42, (90, 84, 72))
    if logo: paste_logo(card, logo, lpos, 0.18)
    return card

def st4_split_panel(title, img, logo, lpos):
    """٤ — بانل مقسوم: صورة فوق، بانل نص تحت."""
    card = base((17, 18, 21))
    if img:
        card.paste(cover(img, W, int(H * .54), fy=.25), (0, 0))
    d = ImageDraw.Draw(card)
    top = int(H * .54)
    d.rectangle((0, top, W, H), fill=(17, 18, 21, 255))
    d.rectangle((0, top, W, top + 10), fill=(201, 167, 90, 255))
    y1 = (H - SAFE - 40 - int(W * 0.18 * (logo.height / logo.width))) if (logo and lpos.startswith("bottom")) else H - 200
    f, lines, lh, size = fit(d, title, "cond_black", W - 2 * SAFE, int((y1 - top - 90) * .85), 165, 76, 1.18)
    text_block(card, lines, f, lh, (SAFE, top + 60, W - SAFE, y1), (255, 255, 255), "center")
    if logo: paste_logo(card, logo, lpos, 0.18)
    return card

def st5_full_bleed(title, img, logo, lpos):
    """٥ — صورة كاملة: تدرّج غامق تحت والنص أبيض."""
    card = base((10, 10, 12))
    if img:
        card.paste(cover(img, W, H, fy=.30), (0, 0))
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    g = gradient((W, H), (0, 0, 0, 0), (0, 0, 0, 255))
    ov.alpha_composite(g)
    card.alpha_composite(ov)
    d = ImageDraw.Draw(card)
    y1 = (H - SAFE - 60 - int(W * .18 * (logo.height / logo.width))) if (logo and lpos.startswith("bottom")) else H - 240
    f, lines, lh, size = fit(d, title, "sans_black", W - 2 * SAFE, int(H * .34), 170, 80, 1.16)
    text_block(card, lines, f, lh, (SAFE, H - 240 - lh * len(lines), W - SAFE, y1), (255, 255, 255), "center",
               shadow=(0, 6, (0, 0, 0)))
    d.rectangle((SAFE, H - 210, SAFE + 180, H - 202), fill=(201, 167, 90, 255))
    if logo: paste_logo(card, logo, lpos, 0.18)
    return card

def st6_neon(title, img, logo, lpos):
    """٦ — نيون: نص متوهّج على أسود."""
    card = base((6, 6, 10))
    if img:
        bg = cover(img, W, H, fy=.3).convert("RGBA")
        bg.putalpha(70)
        card.alpha_composite(bg)
    d = ImageDraw.Draw(card)
    y0 = 380
    y1 = H - 420
    f, lines, lh, size = fit(d, title, "sans_black", W - 2 * SAFE, int((y1 - y0) * .8), 175, 84, 1.18)
    text_block(card, lines, f, lh, (SAFE, y0, W - SAFE, y1), (240, 250, 255), "center", glow=((0, 220, 255), 26))
    d2 = ImageDraw.Draw(card)
    text_block(card, lines, f, lh, (SAFE, y0, W - SAFE, y1), (255, 255, 255), "center", stroke=3, stroke_fill=(10, 10, 20))
    kicker(card, "جديد", (W // 2, y0 - 120), "kufi_bold", 56, (255, 60, 160))
    d.rectangle((SAFE, y1 + 90, W - SAFE, y1 + 98), fill=(255, 60, 160, 255))
    if logo: paste_logo(card, logo, lpos, 0.16)
    return card

def st7_number_badge(title, img, logo, lpos):
    """٧ — رقم كبير: دايرة برقم/رمز ونص غامق على خلفية فاتحة."""
    card = base((247, 247, 244))
    d = ImageDraw.Draw(card)
    first = title.split()[0] if title.split() else ""
    badge = BADGE[0] or (first if any(ch.isdigit() for ch in first) else "")
    cx, cy, r = W // 2, 470, 210
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(214, 62, 48, 255))
    if badge:
        bf = font("kufi_black", 190 if len(badge) <= 2 else 110)
        d.text((cx, cy - 6), badge, font=bf, fill=(255, 255, 255, 255), anchor="mm", **AR)
    else:
        import math
        pts = []
        for k in range(10):
            ang = -math.pi / 2 + k * math.pi / 5
            rr = r * (0.62 if k % 2 == 0 else 0.26)
            pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
        d.polygon(pts, fill=(255, 255, 255, 255))
    y0, y1 = cy + r + 90, H - 330
    f, lines, lh, size = fit(d, title, "kufi_black", W - 2 * SAFE, int((y1 - y0) * .9), 150, 72, 1.30)
    text_block(card, lines, f, lh, (SAFE, y0, W - SAFE, y1), (24, 24, 26), "center")
    if img:
        strip = cover(img, W - 2 * SAFE, 240, fy=.25)
        card.paste(strip, (SAFE, H - 300))
    if logo: paste_logo(card, logo, lpos, 0.16)
    return card

def st8_sticker(title, img, logo, lpos):
    """٨ — ستيكر: لافتة مايلة على الصورة."""
    card = base((18, 18, 20))
    if img:
        card.paste(cover(img, W, H, fy=.28), (0, 0))
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 90)); card.alpha_composite(ov)
    d = ImageDraw.Draw(card)
    f, lines, lh, size = fit(d, title, "sans_bold", int(W * .78), int(H * .30), 165, 68, 1.22)
    pad = 56
    bw = max(int(tlen(d, l, f)) for l in lines) + pad * 2
    bh = lh * len(lines) + pad * 2
    plate = Image.new("RGBA", (bw, bh), (255, 255, 255, 255))
    pd = ImageDraw.Draw(plate)
    pd.rectangle((0, 0, bw - 1, bh - 1), outline=(24, 24, 26, 255), width=8)
    y = pad + lh // 2
    for l in lines:
        pd.text((bw // 2, y), l, font=f, fill=(20, 20, 22, 255), anchor="mm", **AR)
        y += lh
    plate = plate.rotate(-4, expand=True, resample=Image.BICUBIC)
    card.alpha_composite(plate, ((W - plate.width) // 2, int(H * 0.70) - plate.height // 2))
    if logo: paste_logo(card, logo, lpos, 0.18)
    return card

def st9_outline(title, img, logo, lpos):
    """٩ — نص مفرّغ: حدود بيضا على صورة مغبّشة."""
    card = base((10, 10, 12))
    if img:
        bg = cover(img, W, H, fy=.3).filter(ImageFilter.GaussianBlur(3))
        card.paste(bg, (0, 0))
    ov = Image.new("RGBA", (W, H), (12, 20, 34, 150)); card.alpha_composite(ov)
    d = ImageDraw.Draw(card)
    y0, y1 = 420, H - 460
    f, lines, lh, size = fit(d, title, "sans_black", W - 2 * SAFE, int((y1 - y0) * .82), 185, 88, 1.20)
    text_block(card, lines, f, lh, (SAFE, y0, W - SAFE, y1), (0, 0, 0, 0), "center", stroke=6, stroke_fill=(255, 255, 255))
    kicker(card, "اسمع الحكاية", (W // 2, y1 + 110), "sans_bold", 44, (201, 167, 90))
    if logo: paste_logo(card, logo, lpos, 0.18)
    return card

def st10_duotone(title, img, logo, lpos):
    """١٠ — دوتون: صورتين لونين + شريط نص."""
    card = base((16, 24, 40))
    if img:
        g = cover(img, W, int(H * .62), fy=.25).convert("L")
        duo = ImageOps.colorize(g, black=(16, 24, 40), white=(232, 138, 66)).convert("RGBA")
        card.paste(duo, (0, 0))
    d = ImageDraw.Draw(card)
    top = int(H * .62)
    d.rectangle((0, top, W, H), fill=(16, 24, 40, 255))
    d.rectangle((0, top, W, top + 12), fill=(232, 138, 66, 255))
    y1 = (H - SAFE - 40 - int(W * .18 * (logo.height / logo.width))) if (logo and lpos.startswith("bottom")) else H - 220
    f, lines, lh, size = fit(d, title, "cond_black", W - 2 * SAFE, int((y1 - top - 80) * .85), 158, 74, 1.18)
    text_block(card, lines, f, lh, (SAFE, top + 50, W - SAFE, y1), (255, 255, 255), "center")
    if logo: paste_logo(card, logo, lpos, 0.18)
    return card

def st11_magazine(title, img, logo, lpos):
    """١١ — مجلة: مساحة بيضا، خطوط رفيعة، نسخ."""
    card = base((252, 251, 248))
    d = ImageDraw.Draw(card)
    y0 = 380
    d.line((SAFE, 260, W - SAFE, 260), fill=(20, 20, 22, 255), width=3)
    kicker(card, "العدد الجديد", (W - SAFE, 210), "naskh_semi", 44, (120, 114, 102), anchor="rm")
    kicker(card, "أحمد سلامه", (SAFE, 210), "naskh_semi", 44, (120, 114, 102), anchor="lm")
    f, lines, lh, size = fit(d, title, "naskh_bold", W - 2 * SAFE, int(H * .34), 160, 76, 1.28)
    text_block(card, lines, f, lh, (SAFE, y0, W - SAFE, y0 + lh * len(lines)), (20, 20, 22), "right")
    d.line((SAFE, y0 + lh * len(lines) + 70, W - SAFE, y0 + lh * len(lines) + 70), fill=(20, 20, 22, 255), width=3)
    if img:
        ytop = y0 + lh * len(lines) + 130
        hh = min(int(H * .42), (H - 300 - ytop) if (logo and lpos.startswith("bottom")) else H - 200 - ytop)
        if hh > 120:
            card.paste(cover(img, W - 2 * SAFE, hh, fy=.28), (SAFE, ytop))
    if logo: paste_logo(card, logo, lpos, 0.16)
    return card

def st12_frame(title, img, logo, lpos):
    """١٢ — إطار: برواز أبيض والنص على بلاطة شفافة."""
    card = base((8, 8, 10))
    if img:
        card.paste(cover(img, W, H, fy=.3), (0, 0))
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 110)); card.alpha_composite(ov)
    d = ImageDraw.Draw(card)
    m = 46
    d.rectangle((m, m, W - m, H - m), outline=(255, 255, 255, 235), width=10)
    d.rectangle((m + 22, m + 22, W - m - 22, H - m - 22), outline=(255, 255, 255, 90), width=3)
    y0, y1 = 520, H - 520
    f, lines, lh, size = fit(d, title, "sans_black", W - 2 * SAFE - 120, int((y1 - y0) * .8), 150, 74, 1.18)
    bh = lh * len(lines) + 120
    plate = Image.new("RGBA", (W - 200, bh), (12, 12, 14, 190))
    card.alpha_composite(plate, (100, (H - bh) // 2 - 40))
    text_block(card, lines, f, lh, (130, (H - bh) // 2 - 40 + 60, W - 130, (H - bh) // 2 - 40 + 60 + lh * len(lines)),
               (255, 255, 255), "center")
    if logo: paste_logo(card, logo, lpos, 0.16)
    return card

STYLES = [
    ("bold-band", "شريط عريض", st1_bold_band),
    ("kufi-block", "بلوك كوفي", st2_kufi_block),
    ("naskh-paper", "ورق ونسخ", st3_naskh_paper),
    ("split-panel", "بانل مقسوم", st4_split_panel),
    ("full-bleed", "صورة كاملة", st5_full_bleed),
    ("neon", "نيون", st6_neon),
    ("number-badge", "رقم كبير", st7_number_badge),
    ("sticker", "ستيكر", st8_sticker),
    ("outline", "نص مفرّغ", st9_outline),
    ("duotone", "دوتون", st10_duotone),
    ("magazine", "مجلة", st11_magazine),
    ("frame", "إطار", st12_frame),
]
BY_NAME = {n: (i, ar, fn) for i, (n, ar, fn) in enumerate(STYLES, 1)}
BY_NUM = {i: (n, ar, fn) for i, (n, ar, fn) in enumerate(STYLES, 1)}

# ---------------------------------------------------------------- sheet
def make_sheet(cards, title, out, cols=4):
    tw, th = 270, 480
    gap, lab = 26, 56
    rows = (len(cards) + cols - 1) // cols
    head = 190
    sw = cols * tw + (cols + 1) * gap
    sh = head + rows * (th + lab) + (rows + 1) * gap
    sheet = Image.new("RGB", (sw, sh), (14, 15, 17))
    d = ImageDraw.Draw(sheet)
    fh = font("sans_black", 62)
    d.text((sw // 2, 78), title, font=fh, fill=(236, 233, 227), anchor="mm", **AR)
    fl = font("sans_bold", 30)
    d.text((sw // 2, 146), "١٢ ستايل لكارت الهوك، نفس العنوان", font=fl, fill=(150, 148, 140), anchor="mm", **AR)
    for i, (name, ar, card) in enumerate(cards):
        r, c = divmod(i, cols)
        x = gap + c * (tw + gap)
        y = head + gap + r * (th + lab + gap)
        sheet.paste(card.convert("RGB").resize((tw, th), Image.LANCZOS), (x, y))
        d.rectangle((x, y, x + tw, y + th), outline=(60, 62, 68), width=2)
        flab = font("sans_bold", 30)
        d.text((x + tw // 2, y + th + 30), f"{i + 1}. {ar}", font=flab, fill=(214, 209, 198), anchor="mm", **AR)
    sheet.save(out, "PNG")
    return out

# ---------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser(description="كارت الهوك 1080×1920")
    ap.add_argument("--title")
    ap.add_argument("--image")
    ap.add_argument("--logo")
    ap.add_argument("--logo-pos", default="bottom-right",
                    choices=["top-right", "top-left", "bottom-right", "bottom-left", "center-bottom"])
    ap.add_argument("--style", default="1", help="رقم أو اسم أو all")
    ap.add_argument("--out", default="out")
    ap.add_argument("--sheet", help="مسار شيت المعاينة (كل الستايلات)")
    ap.add_argument("--badge", help="نص/رقم دايرة الستايل ٧ (افتراضي: أول رقم في العنوان أو نجمة)")
    ap.add_argument("--list", action="store_true")
    a = ap.parse_args()

    if a.list:
        for i, (n, ar, _) in enumerate(STYLES, 1):
            print(f"{i:2d}  {n:14s} {ar}")
        return

    BADGE[0] = a.badge
    if not a.title:
        sys.exit("لازم --title")
    os.makedirs(a.out, exist_ok=True)
    img = Image.open(a.image).convert("RGB") if a.image else None
    logo = load_logo(a.logo)

    if a.style == "all" or a.sheet:
        cards = []
        for i, (n, ar, fn) in enumerate(STYLES, 1):
            c = fn(a.title, img, logo, a.logo_pos)
            c.convert("RGB").save(os.path.join(a.out, f"{i:02d}-{n}.png"), "PNG")
            cards.append((n, ar, c))
        if a.sheet:
            make_sheet(cards, a.title, a.sheet)
            print("sheet:", a.sheet)
        print("cards:", len(cards), "→", a.out)
        return

    if a.style.isdigit():
        name, ar, fn = BY_NUM.get(int(a.style)) or (None, None, None)
    else:
        hit = BY_NAME.get(a.style)
        name, ar, fn = (a.style, hit[1], hit[2]) if hit else (None, None, None)
    if not fn:
        sys.exit("ستايل مش معروف، استخدم --list")
    card = fn(a.title, img, logo, a.logo_pos)
    out = os.path.join(a.out, f"{name}.png")
    card.convert("RGB").save(out, "PNG")
    print("card:", out)

if __name__ == "__main__":
    main()
