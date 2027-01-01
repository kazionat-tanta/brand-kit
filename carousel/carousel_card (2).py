#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""carousel_card.py — كروت كاروسيل عربية (نص كبير، من غير قص حروف).

بياخد ملف سلايدات (JSON أو نص: سطر فاضي بين السلايدات) ويطلع PNG لكل سلايد
+ شيت معاينة. الافتراضي 1080×1350 (4:5)، وفيه --size 1080x1920 للستوري/التيك توك.

الاستخدام:
  python3 carousel_card.py --slides slides.json --out cards --sheet sheet.png
  python3 carousel_card.py --slides slides.txt  --style paper --size 1080x1920
  python3 carousel_card.py --list

صيغة slides.json: [{"kicker": "...", "text": "...", "layout": "cover|beat|detail|cta"}, ...]
صيغة slides.txt: كل سلايد بلوك، والسطر الأول اللي بيبدأ بـ# هو الـkicker.
"""
import argparse, json, os, random, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FONT_DIR = "/usr/share/fonts/truetype/noto/"
F = {
    "sans_black": FONT_DIR + "NotoSansArabic-Black.ttf",
    "sans_xbold": FONT_DIR + "NotoSansArabic-ExtraBold.ttf",
    "sans_bold": FONT_DIR + "NotoSansArabic-Bold.ttf",
    "cond_black": FONT_DIR + "NotoSansArabic-CondensedBlack.ttf",
    "kufi_black": FONT_DIR + "NotoKufiArabic-Black.ttf",
    "kufi_bold": FONT_DIR + "NotoKufiArabic-Bold.ttf",
    "naskh_bold": FONT_DIR + "NotoNaskhArabic-Bold.ttf",
}
AR = dict(direction="rtl", language="ar")
SAFE = 72          # هامش أمان: مفيش حرف بيعديه
GAP = 1.22         # مسافة السطور نسبة لحجم الخط

# ---------------------------------------------------------------- ستايلات
# كل ستايل = شخصية بصرية مختلفة، مش نفس التصميم بألوان.
SHEET_LABEL = {"noir": "نوار", "paper": "ورق", "band": "شريط", "frame": "إطار", "athar": "أثر"}

STYLES = {
    "athar":  dict(bg=(15, 36, 49), fg=(247, 239, 223), accent=(217, 164, 74),
                   mute=(150, 160, 165), rule=(44, 68, 82), font="sans_black",
                   kicker_font="sans_bold", texture="grain", align="center"),
    "noir":   dict(bg=(18, 20, 24), fg=(246, 239, 223), accent=(217, 164, 74),
                   mute=(150, 148, 142), rule=(60, 62, 68), font="sans_black",
                   kicker_font="sans_bold", texture="grain", align="center"),
    "paper":  dict(bg=(243, 236, 222), fg=(26, 26, 28), accent=(150, 62, 32),
                   mute=(120, 112, 100), rule=(200, 188, 170), font="naskh_bold",
                   kicker_font="sans_bold", texture="paper", align="center"),
    "band":   dict(bg=(12, 12, 14), fg=(255, 255, 255), accent=(232, 84, 40),
                   mute=(160, 160, 165), rule=(48, 48, 52), font="cond_black",
                   kicker_font="sans_bold", texture="grain", align="right"),
    "frame":  dict(bg=(22, 24, 28), fg=(238, 238, 236), accent=(120, 200, 190),
                   mute=(150, 156, 160), rule=(70, 78, 82), font="sans_xbold",
                   kicker_font="sans_bold", texture="plain", align="center"),
}
LAYOUTS = ("cover", "beat", "detail", "cta")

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

def fit(d, text, fkey, max_w, max_h, max_size, min_size=40):
    """أكبر حجم خط يخلي النص كله جوه المساحة، من غير قص."""
    size = max_size
    while size > min_size:
        f = font(fkey, size)
        lines = wrap(d, text, f, max_w)
        lh = int(size * GAP)
        if len(lines) * lh <= max_h and all(tlen(d, l, f) <= max_w for l in lines):
            return f, lines, lh, size
        size -= 6
    f = font(fkey, min_size)
    return f, wrap(d, text, f, max_w), int(min_size * GAP), min_size

def texture(size, kind, seed=7):
    w, h = size
    base = Image.new("RGB", size)
    rnd = random.Random(seed)
    if kind == "plain":
        return None
    if kind == "paper":
        d = ImageDraw.Draw(base)
        d.rectangle([0, 0, w, h], fill=(246, 240, 228))
        for _ in range(1400):                      # بقع ورق خفيفة
            x, y = rnd.randrange(w), rnd.randrange(h)
            r = rnd.randint(1, 3)
            v = rnd.randint(228, 250)
            d.ellipse([x, y, x + r, y + r], fill=(v, v - 6, v - 16))
        return base.filter(ImageFilter.GaussianBlur(0.4))
    # grain
    d = ImageDraw.Draw(base)
    d.rectangle([0, 0, w, h], fill=(0, 0, 0))
    for _ in range(26000):
        x, y = rnd.randrange(w), rnd.randrange(h)
        v = rnd.randint(24, 60)
        d.point((x, y), fill=(v, v, v + 4))
    return base.filter(ImageFilter.GaussianBlur(0.6))

def vignette(im, strength=0.55):
    w, h = im.size
    mask = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(mask)
    d.ellipse([-w * 0.25, -h * 0.2, w * 1.25, h * 1.2], fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(w // 6))
    dark = Image.new("RGB", (w, h), (0, 0, 0))
    return Image.composite(im, Image.blend(im, dark, strength), mask)

def draw_lines(d, lines, f, lh, cx, y, fill, align="center", x_right=None):
    for ln in lines:
        w = tlen(d, ln, f)
        if align == "center":
            x = cx - w / 2
        elif align == "right":
            x = (x_right if x_right is not None else cx) - w
        else:
            x = (x_right if x_right is not None else cx)
        d.text((x, y), ln, font=f, fill=fill, **AR)
        y += lh
    return y

# ---------------------------------------------------------------- سلايد واحد
def make_slide(spec, st, W, H, idx, total, brand, size_hint=None):
    S = STYLES[st]
    im = Image.new("RGB", (W, H), S["bg"])
    tex = texture((W, H), S["texture"], seed=11 + idx)
    if tex is not None:
        im = Image.blend(im, tex, 0.35)
    im = vignette(im, 0.35 if S["texture"] != "plain" else 0.15)
    d = ImageDraw.Draw(im)

    layout = spec.get("layout") or ("cover" if idx == 0 else "beat")
    kicker = spec.get("kicker", "")
    text = spec.get("text", "").strip()
    note = spec.get("note", "")

    top = SAFE
    bottom = H - SAFE
    inner_w = W - 2 * SAFE

    # شريط/إطار حسب الستايل
    if st == "frame":
        d.rectangle([SAFE // 2, SAFE // 2, W - SAFE // 2, H - SAFE // 2],
                    outline=S["rule"], width=3)
    if st == "band" and layout == "cover":
        d.rectangle([0, int(H * 0.30), W, int(H * 0.74)], fill=(0, 0, 0))

    # الـkicker فوق
    y = top + (18 if layout == "cover" else 8)
    if kicker:
        kf = font(S["kicker_font"], 34)
        kw = tlen(d, kicker, kf)
        if S["align"] == "right":
            d.text((W - SAFE - kw, y), kicker, font=kf, fill=S["accent"], **AR)
        else:
            d.text((W / 2 - kw / 2, y), kicker, font=kf, fill=S["accent"], **AR)
        y += 34 + 30
        if S["align"] != "right":
            d.line([W / 2 - 40, y - 16, W / 2 + 40, y - 16], fill=S["rule"], width=2)

    # النص الكبير
    reserve = 150 if layout == "cta" else (190 if spec.get("note") else 96)
    max_h = bottom - y - reserve
    max_size = {1080: (150 if layout == "cover" else 116)}.get(W, 150)
    if layout == "cover":
        max_size = 168
    if layout == "detail":
        max_size = 96
    f, lines, lh, used = fit(d, text, S["font"], inner_w, max_h, max_size)
    block_h = len(lines) * lh
    if layout == "cover":
        y0 = y + max(0, (max_h - block_h) // 2)
    else:
        y0 = y + max(0, int((max_h - block_h) * 0.38))
    draw_lines(d, lines, f, lh, W / 2, y0, S["fg"],
               align="right" if S["align"] == "right" else "center",
               x_right=W - SAFE)

    # ملاحظة صغيرة تحت النص
    if note:
        nf = font("sans_bold", 34)
        nl = wrap(d, note, nf, inner_w)
        ny = y0 + block_h + 64
        draw_lines(d, nl, nf, 46, W / 2, ny, S["mute"],
                   align="right" if S["align"] == "right" else "center",
                   x_right=W - SAFE)

    # فوتر: اسم السلسلة + رقم السلايد
    ff = font("kufi_bold", 30)
    fy = H - SAFE - 40
    if brand:
        bw = tlen(d, brand, ff)
        if S["align"] == "right":
            d.text((SAFE, fy), brand, font=ff, fill=S["mute"], **AR)
        else:
            d.text((W / 2 - bw / 2, fy), brand, font=ff, fill=S["mute"], **AR)
    pf = font("sans_bold", 30)
    ptxt = f"{idx + 1}/{total}"
    d.text((SAFE, fy), ptxt, font=pf, fill=S["mute"])

    if layout == "cta":
        cf = font(S["kicker_font"], 40)
        cw = tlen(d, "اسحب", cf)
        d.text((W / 2 - cw / 2, fy - 70), "اسحب", font=cf, fill=S["accent"], **AR)

    return im

# ---------------------------------------------------------------- الإدخال
def load_slides(path):
    with open(path, encoding="utf-8") as fh:
        raw = fh.read()
    if path.lower().endswith(".json"):
        data = json.loads(raw)
        if isinstance(data, dict):
            return data.get("slides", [])
        return data
    blocks = [b.strip("\n") for b in raw.split("\n\n") if b.strip()]
    out = []
    for b in blocks:
        lines = [l.strip() for l in b.splitlines() if l.strip()]
        kick = ""
        if lines and lines[0].startswith("#"):
            kick = lines[0].lstrip("# ").strip()
            lines = lines[1:]
        out.append(dict(kicker=kick, text=" ".join(lines)))
    return out

def main():
    ap = argparse.ArgumentParser(description="كروت كاروسيل عربية")
    ap.add_argument("--slides", help="ملف السلايدات (json أو txt)")
    ap.add_argument("--style", default="noir", help=" | ".join(STYLES))
    ap.add_argument("--size", default="1080x1350", help="1080x1350 أو 1080x1920")
    ap.add_argument("--out", default="cards", help="مجلد الصور")
    ap.add_argument("--sheet", default="", help="شيت معاينة اختياري")
    ap.add_argument("--brand", default="", help="اسم السلسلة في الفوتر")
    ap.add_argument("--list", action="store_true", help="اعرض الستايلات")
    a = ap.parse_args()

    if a.list:
        print("الستايلات:", ", ".join(STYLES))
        print("الليّاوتس:", ", ".join(LAYOUTS))
        print("المقاسات: 1080x1350 (4:5)، 1080x1920 (ستوري)")
        return

    if not a.slides:
        sys.exit("محتاج --slides")

    W, H = [int(x) for x in a.size.lower().split("x")]
    slides = load_slides(a.slides)
    if not slides:
        sys.exit("مفيش سلايدات في الملف")

    os.makedirs(a.out, exist_ok=True)
    imgs = []
    for i, sp in enumerate(slides):
        im = make_slide(sp, a.style, W, H, i, len(slides), a.brand)
        p = os.path.join(a.out, f"{i + 1:02d}.png")
        im.save(p)
        imgs.append(im)
        print("كتبت", p, f"{W}×{H}")

    if a.sheet:
        cols = min(len(imgs), 4) if W > H else min(len(imgs), 3)
        rows = (len(imgs) + cols - 1) // cols
        pad, top = 40, 96
        tw = 520
        th = int(tw * H / W)
        sheet = Image.new("RGB", (pad + cols * (tw + pad), top + rows * (th + pad) + pad), (10, 10, 12))
        ds = ImageDraw.Draw(sheet)
        title = f"{len(imgs)} سلايدات، مقاس {W} في {H}، ستايل {SHEET_LABEL[a.style]}"
        tf = font("sans_bold", 40)
        ds.text((pad, 34), title, font=tf, fill=(232, 232, 230), **AR)
        for i, im in enumerate(imgs):
            r, c = divmod(i, cols)
            sheet.paste(im.resize((tw, th), Image.LANCZOS),
                        (pad + c * (tw + pad), top + r * (th + pad)))
        sheet.save(a.sheet)
        print("كتبت", a.sheet, sheet.size)

if __name__ == "__main__":
    main()
