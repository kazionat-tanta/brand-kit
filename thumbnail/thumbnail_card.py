#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""thumbnail_card.py — صورة مصغرة (ثمبنيل) ١٢٨٠×٧٢٠ لكل فيديو.

نفس نظام hook-card و carousel: نص عربي كبير، هامش أمان، من غير قص حروف،
واللوجو حسب السلسلة. بتشتغل واحدة واحدة أو بالجملة، وبتختار الستايل تلقائيًا
عشان الفيديوهات المتتالية ماتطلعش بنفس الشكل.

الاستخدام:
  python3 thumbnail_card.py --title "ملك فرنسا دخلها أسير!" --series athar \
      --image bg.jpg --style band --out out/x.png

  python3 thumbnail_card.py --list items.json --out out --sheet sheet.png
  python3 thumbnail_card.py --list items.tsv  --out out --sheet sheet.png
  python3 thumbnail_card.py --styles

صيغة JSON:  [{"title": "...", "series": "tanmiya", "image": "bg.jpg", "style": "auto"}, ...]
صيغة TSV:   title <tab> series [<tab> image]   (# = تعليق)

كل تشغيل بالجملة بيكتب out/manifest.json فيه الستايل اللي اتستخدم لكل صورة.
"""
import argparse, json, os, re, sys, subprocess, tempfile, random, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

W, H = 1280, 720
SAFE = 88          # 6.9% من العرض: الكلام بعيد عن الحواف
TB = H - SAFE - 64  # آخر سطر نص: أسفل يمين مسيبة فاضية لمدة الفيديو
AR_DIR = "/usr/share/fonts/truetype/noto/"
LAT_DIR = "/usr/share/fonts/truetype/dejavu/"
AR_FONT = {"black": AR_DIR + "NotoSansArabic-Black.ttf",
           "xbold": AR_DIR + "NotoSansArabic-ExtraBold.ttf",
           "bold":  AR_DIR + "NotoSansArabic-Bold.ttf",
           "cond":  AR_DIR + "NotoSansArabic-CondensedBlack.ttf"}
LAT_FONT = {"black": LAT_DIR + "DejaVuSans-Bold.ttf",
            "xbold": LAT_DIR + "DejaVuSans-Bold.ttf",
            "bold":  LAT_DIR + "DejaVuSans-Bold.ttf",
            "cond":  LAT_DIR + "DejaVuSansCondensed-Bold.ttf"}
RTL = dict(direction="rtl", language="ar")
LTR = dict(direction="ltr", language="en")

SERIES = {
    "athar":              dict(bg=(15, 36, 49),   ink=(247, 239, 223), accent=(217, 164, 74), label="أَثَر",               logo="logo-nova.png"),
    "omma-azamaa":        dict(bg=(36, 26, 18),   ink=(247, 241, 226), accent=(212, 168, 92), label="أمة العظماء",         logo="logo-ahmed-salama.png"),
    "mawaqif":            dict(bg=(30, 24, 20),   ink=(245, 240, 230), accent=(198, 154, 84), label="مواقف",               logo="logo-ahmed-salama.png"),
    "tarikh-omma":        dict(bg=(28, 22, 18),   ink=(244, 238, 226), accent=(196, 150, 80), label="تاريخ الأمة",         logo="logo-ahmed-salama.png"),
    "tanmiya":            dict(bg=(16, 35, 59),   ink=(238, 244, 252), accent=(232, 176, 74), label="التنمية",             logo="logo-ahmed-salama.png"),
    "khareetat-elhekaya": dict(bg=(44, 34, 22),   ink=(246, 238, 222), accent=(224, 170, 92), label="خريطة الحكاية",       logo="logo-ahmed-salama.png"),
    "alamah":             dict(bg=(26, 16, 48),   ink=(240, 234, 252), accent=(214, 96, 160), label="العلامة",             logo="logo-ahmed-salama.png"),
    "aqwal":              dict(bg=(20, 32, 43),   ink=(236, 242, 246), accent=(120, 196, 190), label="أقوال الحكماء",       logo="logo-ahmed-salama.png"),
    "pixel-alam":         dict(bg=(11, 37, 69),   ink=(232, 244, 255), accent=(64, 196, 232), label="عالم بكسِل",          logo="logo-pixel-alam.png"),
    "doros":              dict(bg=(18, 51, 31),   ink=(236, 250, 240), accent=(126, 214, 156), label="دروس",                logo="logo-alsalama-edu.png"),
    "fruit-company":      dict(bg=(20, 52, 43),   ink=(245, 250, 240), accent=(244, 138, 62), label="شركة الفواكه",        logo="logo-fruit-company.jpg"),
    "sakina":             dict(bg=(14, 46, 38),   ink=(240, 248, 240), accent=(200, 178, 120), label="أذكار",               logo=None),
    "railway":            dict(bg=(22, 26, 34),   ink=(238, 242, 248), accent=(240, 120, 60), label="إشارات السكة الحديد",  logo=None),
    "tadrib":             dict(bg=(28, 28, 34),   ink=(240, 240, 244), accent=(226, 178, 90), label="تدريب",               logo="logo-ahmed-salama.png"),
    "office":             dict(bg=(24, 30, 36),   ink=(238, 244, 250), accent=(150, 200, 120), label="أوفيس",              logo="logo-ahmed-salama.png"),
    "default":            dict(bg=(20, 22, 26),   ink=(240, 240, 240), accent=(226, 178, 90), label="",                    logo="logo-ahmed-salama.png"),
}
STYLES = ("band", "bold", "stripe", "frame", "blocks", "breaking", "side", "mega", "top", "ticket",
          "composite", "mark-top", "mark-side", "mark-bottom", "mark-polaroid")
STYLE_AR = {"band": "شريط سفلي", "bold": "نص ضخم", "stripe": "شريط لوني",
            "frame": "إطار", "blocks": "بلوكات", "breaking": "خبر عاجل", "side": "بانل جانبي",
            "mega": "كلمة عملاقة", "top": "شريط علوي", "ticket": "كارت عائم",
            "mark-top": "فريم + دايرة وسهم (عنوان فوق)", "mark-side": "فريم + دايرة وسهم (عنوان جنب)",
            "mark-bottom": "فريم + دايرة وسهم (عنوان تحت)",
            "mark-polaroid": "بولارويد + عنوان فوق يمين + دايرة وسهم",
            "composite": "كومبوزيت"}
CLEAN = {"·": "،", "…": "،", "—": "-", "–": "-", "|": "/"}

# ---------------------------------------------------------------- نصوص مختلطة
def clean(t):
    for k, v in CLEAN.items():
        t = t.replace(k, v)
    return " ".join(t.split())

def _cls(ch):
    o = ord(ch)
    if 0x0600 <= o <= 0x06FF or 0x0750 <= o <= 0x077F or 0x08A0 <= o <= 0x08FF \
            or 0xFB50 <= o <= 0xFDFF or 0xFE70 <= o <= 0xFEFF:
        return "ar"
    if ch.isascii() and (ch.isalnum() or ch in "+#@&%$"):
        return "lat"
    if ch in "×÷✓✗→←":
        return "lat"
    return "cm"

def runs(text):
    """يقسّم النص لمقاطع عربي/لاتيني عشان كل مقطع يتكتب بخطه."""
    out = []
    for ch in text:
        c = _cls(ch)
        if out and (out[-1][0] == c or c == "cm"):
            out[-1][1] += ch
        elif out and out[-1][0] == "cm":
            out[-1] = [c, out[-1][1] + ch]
        else:
            out.append([c, ch])
    return out

def pair(key, size):
    return (ImageFont.truetype(AR_FONT[key], size),
            ImageFont.truetype(LAT_FONT[key], int(size * 0.86)))

def run_w(d, txt, kind, fa, fl):
    if kind == "lat":
        return d.textlength(txt, font=fl, **LTR)
    return d.textlength(txt, font=fa, **RTL)

def line_w(d, text, fa, fl):
    return sum(run_w(d, t, k, fa, fl) for k, t in runs(text))

def draw_line(d, text, fa, fl, x_right, y, fill):
    """بيرسم سطر من اليمين للشمال: العربي بخطه، اللاتيني بخطه، والأرقام في مكانها.
    y هنا هو خط الأساس (baseline) عشان المقاطع تطلع على نفس السطر بالظبط."""
    x = x_right
    prev = None
    for kind, t in runs(text):
        w = run_w(d, t, kind, fa, fl)
        if prev and prev != kind:
            x -= int(fa.size * 0.20)   # مسافة بين العربي واللاتيني
        if kind == "lat":
            d.text((x - w, y), t, font=fl, fill=fill, anchor="ls", **LTR)
        else:
            d.text((x, y), t, font=fa, fill=fill, anchor="rs", **RTL)
        x -= w
        prev = kind
    return x

def wrap(d, text, fa, fl, max_w):
    words, lines, cur = text.split(), [], ""
    for w in words:
        cand = (cur + " " + w).strip()
        if not cur or line_w(d, cand, fa, fl) <= max_w:
            cur = cand
        else:
            lines.append(cur); cur = w
    if cur:
        lines.append(cur)
    return lines

def fit(d, text, key, max_w, max_h, max_size, min_size=32, gap=1.34):
    size = max_size
    while size > min_size:
        fa, fl = pair(key, size)
        lines = wrap(d, text, fa, fl, max_w)
        lh = int(size * gap)
        if len(lines) * lh <= max_h and all(line_w(d, l, fa, fl) <= max_w for l in lines):
            return fa, fl, lines, lh
        size -= 4
    fa, fl = pair(key, min_size)
    return fa, fl, wrap(d, text, fa, fl, max_w), int(min_size * gap)

def draw_block(d, lines, fa, fl, lh, box, ink, align="right", accent=None):
    """بيكتب السطور من اليمين للشمال. الكلمة اللي بين [قوسين] بتتكتب بلون الأكسنت
    من غير ما القوسين يظهروا في الصورة."""
    x0, y0, x1, y1 = box
    y = y0 + max(0, (y1 - y0 - len(lines) * lh) // 2)
    base = int(fa.size * 0.86)
    for ln in lines:
        plain = ln.replace("[", "").replace("]", "")
        w = line_w(d, plain, fa, fl)
        xr = (x1 if align == "right" else x0 + ((x1 - x0) + w) / 2)
        if accent and ("[" in ln or "]" in ln):
            parts = re.split(r"\[([^\]]+)\]", ln)
            x = xr
            for i, part in enumerate(parts):
                if not part:
                    continue
                draw_line(d, part, fa, fl, x, y + base, accent if i % 2 else ink)
                x -= line_w(d, part, fa, fl)
        else:
            draw_line(d, plain, fa, fl, xr, y + base, ink)
        y += lh
    return y

# ---------------------------------------------------------------- رسم
def cover(im, w, h, fx=0.5, fy=0.45):
    iw, ih = im.size
    s = max(w / iw, h / ih)
    nw, nh = max(1, int(iw * s + .5)), max(1, int(ih * s + .5))
    im = im.resize((nw, nh), Image.LANCZOS)
    x, y = int((nw - w) * fx), int((nh - h) * fy)
    return im.crop((x, y, x + w, y + h))

def canvas(pal, image=None, from_video=False, spec=None):
    if image:
        im = cover(Image.open(image).convert("RGB"), W, H)
        if from_video:
            mode = (spec or {}).get("frame_mode") or "clean"
            blur, mix = {"clean": (1.8, 0.30), "mid": (2.6, 0.42), "heavy": (4.5, 0.58)}[mode]
            im = im.filter(ImageFilter.GaussianBlur(blur))
            return Image.blend(im, Image.new("RGB", (W, H), pal["bg"]), mix)
        return Image.blend(im, Image.new("RGB", (W, H), pal["bg"]), 0.18)
    im = Image.new("RGB", (W, H), pal["bg"])
    d = ImageDraw.Draw(im)
    for i in range(0, W + H, 6):
        v = 7 if (i // 6) % 2 else 0
        d.line([(i, 0), (i - H, H)], fill=tuple(min(255, c + v) for c in pal["bg"]), width=6)
    return im

def scrim(im, side, strength=0.88):
    w, h = im.size
    mask = Image.new("L", (w, h), 0)
    if side == "bottom":
        for y in range(h):
            t = (y - h * 0.42) / (h * 0.58)
            mask.paste(int(255 * strength * max(0.0, min(1.0, t))), (0, y, w, y + 1))
    elif side == "top":
        for y in range(h):
            t = 1 - (y - h * 0.10) / (h * 0.60)
            mask.paste(int(255 * strength * max(0.0, min(1.0, t))), (0, y, w, y + 1))
    else:
        for x in range(w):
            t = (x - w * 0.40) / (w * 0.60)
            mask.paste(int(255 * strength * max(0.0, min(1.0, 1 - t))), (x, 0, x + 1, h))
    mask = mask.filter(ImageFilter.GaussianBlur(14))
    return Image.composite(Image.new("RGB", (w, h), (0, 0, 0)), im, mask)

def put_logo(im, logo_path, pos, size=92, m=44):
    if not logo_path or not os.path.exists(logo_path):
        return
    lg = Image.open(logo_path).convert("RGBA").resize((size, size), Image.LANCZOS)
    x = im.width - m - size if "right" in pos else m
    y = m if "top" in pos else im.height - m - size
    im.paste(lg, (x, y), lg)

def chip(im, d, text, pal, right_x, y, fs=30):
    fa, fl = pair("bold", fs)
    w = line_w(d, text, fa, fl)
    d.rounded_rectangle([right_x - w - 26, y, right_x + 26, y + fs + 18], radius=10, fill=pal["accent"])
    draw_line(d, text, fa, fl, right_x, y + int(fs * 0.86) + 4, (12, 12, 14))


# ---------------------------------------------------------------- فريم من فيديو
_FACE = None
_HERE = os.path.dirname(os.path.abspath(__file__))
_YN_NAME = "face_detection_yunet_2023mar.onnx"
_YN_PATH = next((p for p in (os.path.join(_HERE, "data", _YN_NAME), os.path.join(_HERE, _YN_NAME))
                 if os.path.exists(p)), os.path.join(_HERE, "data", _YN_NAME))

class _FaceShim:
    """غلاف صغير حوالين YuNet بنفس واجهة detectMultiScale."""
    def __init__(self, model):
        self.m = model
        self.cv2 = __import__("cv2")
    def detectMultiScale(self, gray, scaleFactor=1.1, minNeighbors=5, minSize=(60, 60)):
        import cv2
        h, w = gray.shape[:2]
        self.m.setInputSize((w, h))
        bgr = cv2.cvtColor(gray, cv2.COLOR_GRAY2BGR)
        _, faces = self.m.detect(bgr)
        out = []
        if faces is None:
            return out
        for f in faces:
            x, y, fw, fh, score = float(f[0]), float(f[1]), float(f[2]), float(f[3]), float(f[14])
            if score < 0.6:
                continue
            if fw * fh < 0.006 * w * h:
                continue
            if x < 0 or y < 0 or x + fw > w or y + fh > h:      # وش داخل نصه بره الكادر
                continue
            out.append((int(x), int(y), int(fw), int(fh)))
        return out

def _face_detector():
    global _FACE
    if _FACE is None:
        try:
            import cv2
            if os.path.exists(_YN_PATH):
                _FACE = _FaceShim(cv2.FaceDetectorYN_create(_YN_PATH, "", (320, 320), 0.5, 0.3, 5000))
            else:
                _FACE = False
        except Exception as e:
            print("  كاشف الوشوش مش شغال:", e)
            _FACE = False
    return _FACE

def _dur(path):
    try:
        out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                              "-of", "csv=p=0", path], capture_output=True, text=True).stdout.strip()
        return float(out)
    except Exception:
        return 0.0

def _grab(video, t, out, scale_w=None):
    cmd = ["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", video, "-frames:v", "1", "-y"]
    if scale_w:
        cmd += ["-vf", f"scale={scale_w}:-2"]
    subprocess.run(cmd + [out], check=False)
    return os.path.exists(out) and os.path.getsize(out) > 0

def _text_density(g, cv2, np):
    """قد إيه الفريم فيه نص مطبوع: خطوط نصية قصيرة كتير متجمّعة."""
    grad = cv2.morphologyEx(g, cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8))
    _, bw = cv2.threshold(grad, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    bw = cv2.dilate(bw, np.ones((3, 17), np.uint8), 1)
    n, lab, stats, _ = cv2.connectedComponentsWithStats(bw, 8)
    h, w = g.shape
    area = 0
    for i in range(1, n):
        x, y, ww, hh, a = stats[i]
        if 0.018 * h <= hh <= 0.11 * h and ww >= 0.03 * w:
            area += a
    return area / float(h * w)

def pick_frame(video, at=None, samples=28, workdir=None, style="band", rng=(0.12, 0.88)):
    """يختار فريم من نص الفيديو: حاد، مش ضبابي ولا فاضي، ووشه مش مقصوص.
    بيرجع (مسار الفريم, الثانية, تقرير)."""
    import numpy as np
    import cv2
    workdir = workdir or tempfile.mkdtemp(prefix="thumb-")
    dur = _dur(video)
    if dur <= 0:
        raise SystemExit(f"مش عارف أقرا مدة الفيديو: {video}")
    if at is not None:
        times = [float(at)]
    else:
        lo, hi = dur * rng[0], dur * rng[1]      # مش أول فريم ومش آخر لحظة
        times = [lo + (hi - lo) * i / max(1, samples - 1) for i in range(samples)]
    det = _face_detector()
    best, rows = None, []
    for i, t in enumerate(times):
        small = os.path.join(workdir, f"c{i}.jpg")
        if not _grab(video, t, small, 480):
            continue
        img = cv2.imread(small)
        if img is None:
            continue
        g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        h, w = g.shape
        sharp = float(cv2.Laplacian(g, cv2.CV_64F).var())
        mean, std = float(g.mean()), float(g.std())
        score = sharp
        if mean < 38 or mean > 214:
            score *= 0.20                        # فريم غامق أو محروق
        if std < 18:
            score *= 0.45                        # فريم فاضي/سادة
        faces = []
        if det is not False:
            faces = list(det.detectMultiScale(g, 1.1, 5, minSize=(max(24, h // 9),) * 2))
        cut = any(x < 0.04 * w or y < 0.04 * h or x + fw > 0.96 * w or y + fh > 0.96 * h
                  for (x, y, fw, fh) in faces)
        if cut:
            score *= 0.15                        # وش مقصوص على الحرف
        if faces:
            score *= 1.25                        # فيه وش واضح = صورة ليها موضوع
        td = _text_density(g, cv2, np)           # نص مطبوع جوّه الفيديو نفسه
        zone = g[:int(h * 0.50)] if style in ("top",) else g[int(h * 0.40):]
        tz = _text_density(zone, cv2, np)
        score *= max(0.02, 1 - 22 * td) * max(0.04, 1 - 16 * tz)
        rows.append((score, t, sharp, mean, len(faces), cut, td, tz))
        if best is None or score > best[0]:
            best = (score, t, small, sharp, mean, len(faces), cut, td, tz)
    if best is None:
        raise SystemExit(f"مفيش فريم اتقرا من {video}")
    full = os.path.join(workdir, "frame.jpg")
    _grab(video, best[1], full)
    tds = sorted(r[6] for r in rows)
    rep = dict(second=round(best[1], 2), duration=round(dur, 2), sharp=round(best[3], 1),
               mean=round(best[4], 1), faces=best[5], cut=best[6], text=round(best[7], 3),
               text_zone=round(best[8], 3), samples=len(rows),
               text_min=round(tds[0], 3) if tds else 0.0,
               text_med=round(tds[len(tds) // 2], 3) if tds else 0.0)
    return full, best[1], rep

def focus_box(img_path):
    """أهم حاجة في الفريم بإحداثيات نسبية (nx, ny, nr): الوش لو موجود، وإلا أكبر عنصر، وإلا أكتر منطقة فيها تفاصيل."""
    import cv2, numpy as np
    img = cv2.imread(img_path)
    if img is None:
        return (0.5, 0.45, 0.15)
    ih, iw = img.shape[:2]
    sc = min(1.0, 760.0 / max(ih, iw))
    small = cv2.resize(img, (int(iw * sc), int(ih * sc))) if sc < 1 else img
    sh, sw = small.shape[:2]
    g = cv2.cvtColor(small, cv2.COLOR_BGR2GRAY)
    det = _face_detector()
    if det:
        faces = det.detectMultiScale(g, 1.1, 5, minSize=(40, 40))
        if len(faces):
            fx, fy, fw, fh = max(faces, key=lambda f: f[2] * f[3])
            return ((fx + fw / 2) / sw, (fy + fh / 2) / sh, fw / float(sw) * 1.55)
    try:
        got = _cutout(img_path)
        if got:
            _ci, area, bb = got
            if 0.05 <= area <= 0.55:
                bx, by, bw, bh = bb
                return ((bx + bw / 2) / float(iw), (by + bh / 2) / float(ih),
                        max(bw, bh) / float(iw) * 0.60)
    except Exception as e:
        print("  أكبر عنصر مش متاح:", e)
    lap = cv2.Laplacian(g, cv2.CV_64F)
    energy = cv2.GaussianBlur(np.abs(lap).astype("float32"), (0, 0), sigmaX=sw * 0.045)
    energy[: int(sh * 0.10), :] = 0
    energy[int(sh * 0.92):, :] = 0
    energy[:, : int(sw * 0.06)] = 0
    energy[:, int(sw * 0.94):] = 0
    _, _, _, maxloc = cv2.minMaxLoc(energy)
    return (maxloc[0] / sw, maxloc[1] / sh, 0.15)

def _grad(im, y0, y1, color, top_alpha, bot_alpha):
    ov = Image.new("RGBA", im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    span = max(1, y1 - y0)
    for y in range(y0, y1):
        t = (y - y0) / span
        a = int(top_alpha + (bot_alpha - top_alpha) * t)
        d.line([(0, y), (im.width, y)], fill=color + (a,))
    return Image.alpha_composite(im.convert("RGBA"), ov).convert("RGB")

def _circle(d, cx, cy, rx, ry, color, seed=5, passes=2):
    rnd = random.Random(seed)
    for k in range(passes):
        pts = []
        for i in range(0, 361, 2):
            a = math.radians(i + rnd.uniform(-2.5, 2.5))
            jx = rx * (1 + rnd.uniform(-0.05, 0.05))
            jy = ry * (1 + rnd.uniform(-0.05, 0.05))
            pts.append((cx + math.cos(a) * jx, cy + math.sin(a) * jy))
        d.line(pts, fill=color, width=rnd.choice([7, 8, 9]), joint="curve")

def _arrow(d, x0, y0, x1, y1, color, w=8, seed=9):
    """سهم مرسوم بإيد من نقطة لحد الدايرة."""
    rnd = random.Random(seed)
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2
    mx += rnd.uniform(-30, 30)
    my += rnd.uniform(-30, 30)
    pts = []
    for i in range(0, 21):
        t = i / 20.0
        px = (1 - t) ** 2 * x0 + 2 * (1 - t) * t * mx + t * t * x1
        py = (1 - t) ** 2 * y0 + 2 * (1 - t) * t * my + t * t * y1
        pts.append((px, py))
    d.line(pts, fill=color, width=w, joint="curve")
    a = math.atan2(y1 - pts[-3][1], x1 - pts[-3][0])
    L = 34
    for sgn in (-1, 1):
        d.line([(x1, y1), (x1 - L * math.cos(a + sgn * 0.5), y1 - L * math.sin(a + sgn * 0.5))],
               fill=color, width=w, joint="curve")

def _halftone(w, h, base, dot, step=22, r=3.2):
    im = Image.new("RGB", (w, h), base)
    d = ImageDraw.Draw(im)
    for y in range(0, h + step, step):
        for x in range(0, w + step, step):
            off = (step // 2) if (y // step) % 2 else 0
            d.ellipse([x + off - r, y - r, x + off + r, y + r], fill=dot)
    return im

def _photo_card(src, w, h, angle=0, border=10, radius=18, shadow=90):
    """كارت مايل بحرف أبيض وظل، جوّاه صورة مقصوصة cover."""
    pic = cover(src.convert("RGB"), w, h)
    card = Image.new("RGBA", (w + 2 * border, h + 2 * border), (255, 255, 255, 255))
    mask = Image.new("L", card.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, card.size[0] - 1, card.size[1] - 1], radius, fill=255)
    card.putalpha(mask)
    card.paste(pic, (border, border))
    card = card.rotate(angle, expand=True, resample=Image.BICUBIC)
    sh = Image.new("RGBA", card.size, (0, 0, 0, 0))
    sh.paste((0, 0, 0, shadow), (0, 0), card.split()[3])
    return card, sh.filter(ImageFilter.GaussianBlur(16))

def _paste_card(im, card, sh, x, y):
    im.paste(sh, (x + 10, y + 16), sh)
    im.paste(card, (x, y), card)

def pick_cutout(video, samples=9, rng=(0.14, 0.92), workdir=None):
    """بيدور في الفيديو على فريم فيه عنصر ينفع يتقص (وش/شخصية/حاجة متميزة)."""
    import cv2, numpy as np
    tmp = tempfile.mkdtemp(dir=workdir or None, prefix="cut_")
    cap = cv2.VideoCapture(video)
    dur = cap.get(cv2.CAP_PROP_FRAME_COUNT) / max(1.0, cap.get(cv2.CAP_PROP_FPS))
    best = None
    for i in range(samples):
        t = dur * (rng[0] + (rng[1] - rng[0]) * i / max(1, samples - 1))
        cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000)
        ok, fr = cap.read()
        if not ok:
            continue
        path = os.path.join(tmp, f"f{i}.png")
        cv2.imwrite(path, fr)
        try:
            got = _cutout(path)
        except Exception:
            continue
        if not got:
            continue
        cut, area, _bbox = got
        h, w = fr.shape[:2]
        bw, bh = cut.size
        aspect = bh / max(1, bw)
        if not (0.8 <= aspect <= 2.3):
            continue
        if bw > 0.74 * w or bh < 0.35 * h:
            continue
        g = cv2.cvtColor(fr, cv2.COLOR_BGR2GRAY)
        crop = g[int(h * 0.03):int(h * 0.98), int(w * 0.10):int(w * 0.90)]
        td = _text_density(crop, cv2, np) if crop.size else 1.0
        std = float(crop.std()) if crop.size else 0.0
        if td > 0.035 or std < 26:
            print(f"    رفض {t:.1f}s: نص {td:.3f} تباين {std:.0f}")
            continue
        sc = cv2.Laplacian(g, cv2.CV_64F).var()
        faces = len(_face_detector().detectMultiScale(
            cv2.cvtColor(fr, cv2.COLOR_BGR2GRAY), 1.08, 5, minSize=(60, 60))) if _face_detector() else 0
        score = float(sc) * (1.0 + 1.4 * faces) * (1.0 + 0.6 * min(area, 0.4) / 0.4)
        if best is None or score > best[0]:
            best = (score, cut, path, t, area, faces)
    cap.release()
    if not best:
        return None
    print(f"  عنصر مقصوص من {best[3]:.1f}s  ({best[4]:.1%} من الكادر، وشوش {best[5]})")
    return {"cut": best[1], "path": best[2], "second": best[3]}

def _cutout(path):
    """يقص العنصر الأساسي من الفريم بـ grabCut على نسخة مصغّرة (أسرع). بيرجع (RGBA, مساحة) أو None."""
    import cv2, numpy as np
    full = cv2.imread(path)
    h0, w0 = full.shape[:2]
    sc = min(1.0, 760.0 / max(h0, w0))
    img = cv2.resize(full, (int(w0 * sc), int(h0 * sc)), interpolation=cv2.INTER_AREA) if sc < 1 else full
    h, w = img.shape[:2]
    mask = np.zeros((h, w), np.uint8)
    rect = (int(w * 0.10), int(h * 0.03), int(w * 0.80), int(h * 0.95))
    bgd = np.zeros((1, 65), np.float64)
    fgd = np.zeros((1, 65), np.float64)
    cv2.grabCut(img, mask, rect, bgd, fgd, 4, cv2.GC_INIT_WITH_RECT)
    m = np.where((mask == cv2.GC_FGD) | (mask == cv2.GC_PR_FGD), 255, 0).astype("uint8")
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((11, 11), np.uint8))
    n, lab, stats, _ = cv2.connectedComponentsWithStats(m, 8)
    if n <= 1:
        return None
    i = 1 + int(np.argmax(stats[1:, cv2.CC_STAT_AREA]))
    area = stats[i, cv2.CC_STAT_AREA] / float(w * h)
    if area < 0.045 or area > 0.62:
        return None
    m = np.where(lab == i, 255, 0).astype("uint8")
    x, y = int(stats[i, cv2.CC_STAT_LEFT]), int(stats[i, cv2.CC_STAT_TOP])
    ww, hh = int(stats[i, cv2.CC_STAT_WIDTH]), int(stats[i, cv2.CC_STAT_HEIGHT])
    m = cv2.GaussianBlur(m, (5, 5), 0)[y:y + hh, x:x + ww]
    m = cv2.resize(m, (int(ww / sc), int(hh / sc)), interpolation=cv2.INTER_LINEAR)
    X, Y = int(x / sc), int(y / sc)
    W2, H2 = m.shape[1], m.shape[0]
    rgba = cv2.cvtColor(full[Y:Y + H2, X:X + W2], cv2.COLOR_BGR2BGRA)
    rgba[:, :, 3] = m
    return Image.fromarray(cv2.cvtColor(rgba, cv2.COLOR_BGRA2RGBA)), area, (X, Y, W2, H2)

def pick_rich_frame(video, samples=10, rng=(0.2, 0.9)):
    """فريم فيه تفاصيل بصرية كتير (مش كارت فاضي) للكارت الكبير."""
    import cv2, numpy as np
    tmp = tempfile.mkdtemp(prefix="rich-")
    cap = cv2.VideoCapture(video)
    dur = cap.get(cv2.CAP_PROP_FRAME_COUNT) / max(1.0, cap.get(cv2.CAP_PROP_FPS))
    best = None
    for i in range(samples):
        t = dur * (rng[0] + (rng[1] - rng[0]) * i / max(1, samples - 1))
        cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000)
        ok, fr = cap.read()
        if not ok:
            continue
        g = cv2.cvtColor(fr, cv2.COLOR_BGR2GRAY)
        td = _text_density(g, cv2, np)
        if td > 0.06:
            continue
        std = float(g.std())
        sh = float(cv2.Laplacian(g, cv2.CV_64F).var())
        score = std * (sh ** 0.5)
        if best is None or score > best[0]:
            path = os.path.join(tmp, f"r{i}.png")
            cv2.imwrite(path, fr)
            best = (score, path, t, std)
    cap.release()
    if not best:
        return None
    print(f"  كارت كبير من {best[2]:.1f}s (تباين {best[3]:.0f})")
    return {"path": best[1], "second": best[2]}

def _scribble(w, h, color=(214, 42, 42), seed=7, passes=2):
    """دايرة حمرا مرسومة بإيد (خطوط مرجرجة)."""
    pad = 46
    layer = Image.new("RGBA", (w + pad * 2, h + pad * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    rnd = random.Random(seed)
    cx, cy = (w + pad * 2) / 2, (h + pad * 2) / 2
    for k in range(passes):
        pts = []
        for i in range(0, 361, 2):
            a = math.radians(i + rnd.uniform(-1.6, 1.6))
            rx = w / 2 * (1 + rnd.uniform(-0.035, 0.035))
            ry = h / 2 * (1 + rnd.uniform(-0.035, 0.035))
            pts.append((cx + math.cos(a) * rx, cy + math.sin(a) * ry))
        d.line(pts, fill=color + (255,), width=rnd.choice([7, 8, 9]), joint="curve")
    return layer

def _cursor(scale=9, flip=False):
    """مؤشر ماوس بكسل."""
    im = Image.new("RGBA", (13, 19), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    pts = [(0, 0), (0, 15), (4, 11), (7, 18), (9, 17), (6, 10), (11, 10)]
    d.polygon(pts, fill=(255, 255, 255, 255), outline=(0, 0, 0, 255))
    im = im.resize((13 * scale, 19 * scale), Image.NEAREST)
    return im.transpose(Image.FLIP_LEFT_RIGHT) if flip else im

def make_one(spec, pal, style, logo_path, out_path):
    title = clean(spec.get("hook") or spec["title"])
    image = spec.get("image")
    im = canvas(pal, image, from_video=bool(spec.get("video")), spec=spec)
    d = ImageDraw.Draw(im)
    accent, ink = pal["accent"], pal["ink"]
    LM = 44                      # هامش اللوجو من الحرف

    if style == "band":
        im = scrim(im, "bottom", 0.92); d = ImageDraw.Draw(im)
        d.rectangle([SAFE, int(H * 0.38), SAFE + 150, int(H * 0.38) + 9], fill=accent)
        box = (SAFE, int(H * 0.44), W - SAFE, TB)
        fa, fl, lines, lh = fit(d, title, "black", box[2] - box[0], box[3] - box[1], 128)
        draw_block(d, lines, fa, fl, lh, box, ink, "right", accent=pal["accent"])
        put_logo(im, logo_path, "top-right", 92, LM)

    elif style == "bold":
        im = scrim(im, "bottom", 0.64); d = ImageDraw.Draw(im)
        box = (SAFE, int(H * 0.22), W - SAFE, TB)
        fa, fl, lines, lh = fit(d, title, "black", box[2] - box[0], box[3] - box[1], 176)
        draw_block(d, lines, fa, fl, lh, box, ink, "center", accent=pal["accent"])
        put_logo(im, logo_path, "top-right", 88, LM)

    elif style == "stripe":
        if image:
            im = scrim(im, "bottom", 0.80); d = ImageDraw.Draw(im)
        d.rectangle([0, 0, 20, H], fill=accent)
        d.rectangle([0, H - 14, W, H], fill=accent)
        box = (SAFE + 24, SAFE + 64, W - SAFE, TB)
        fa, fl, lines, lh = fit(d, title, "cond", box[2] - box[0], box[3] - box[1], 148)
        draw_block(d, lines, fa, fl, lh, box, ink, "right", accent=pal["accent"])
        put_logo(im, logo_path, "bottom-left", 84, LM)

    elif style == "frame":
        if image:
            im = scrim(im, "bottom", 0.72); d = ImageDraw.Draw(im)
        d.rectangle([26, 26, W - 26, H - 26], outline=accent, width=6)
        box = (SAFE + 26, SAFE + 46, W - SAFE - 26, TB)
        fa, fl, lines, lh = fit(d, title, "xbold", box[2] - box[0], box[3] - box[1], 116)
        draw_block(d, lines, fa, fl, lh, box, ink, "center", accent=pal["accent"])
        put_logo(im, logo_path, "top-right", 80, LM)

    elif style == "blocks":
        right_w = int(W * 0.62)
        d.rectangle([right_w, 0, W, H], fill=accent)
        if image:
            lay = Image.new("RGBA", (right_w, H), tuple(int(c * 0.55) for c in pal["bg"]) + (205,))
            im.paste(lay, (0, 0), lay)
        else:
            d.rectangle([0, 0, right_w, H], fill=tuple(int(c * 0.55) for c in pal["bg"]))
        d.rectangle([0, H - 16, right_w, H], fill=accent)
        box = (SAFE, SAFE, right_w - SAFE, TB)
        fa, fl, lines, lh = fit(d, title, "black", box[2] - box[0], box[3] - box[1], 112)
        draw_block(d, lines, fa, fl, lh, box, ink, "right", accent=pal["accent"])
        if logo_path and os.path.exists(logo_path):
            lg = Image.open(logo_path).convert("RGBA").resize((136, 136), Image.LANCZOS)
            im.paste(lg, (right_w + (W - right_w - 136) // 2, (H - 136) // 2), lg)

    elif style == "breaking":
        im = scrim(im, "bottom", 0.5); d = ImageDraw.Draw(im)
        bar = int(H * 0.54)
        d.rectangle([0, bar, W, H], fill=(14, 14, 16))
        d.rectangle([0, bar, W, bar + 10], fill=(214, 44, 36))
        chip(im, d, "عاجل", pal, W - SAFE, bar + 26, 30)
        if not image and pal.get("label"):
            lay = Image.new("RGBA", im.size, (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
            lfa, lfl = pair("black", 88)
            draw_line(dl, pal["label"], lfa, lfl, W - SAFE, int(H * 0.30), (255, 255, 255, 30))
            im = Image.alpha_composite(im.convert("RGBA"), lay).convert("RGB"); d = ImageDraw.Draw(im)
        box = (SAFE, bar + 86, W - SAFE, TB)
        fa, fl, lines, lh = fit(d, title, "black", box[2] - box[0], box[3] - box[1], 128)
        draw_block(d, lines, fa, fl, lh, box, (246, 244, 240), "right")
        put_logo(im, logo_path, "top-right", 88, LM)

    elif style == "mega":
        im = scrim(im, "bottom", 0.55); d = ImageDraw.Draw(im)
        box = (SAFE, SAFE, W - SAFE, TB)
        fa, fl, lines, lh = fit(d, title, "black", box[2] - box[0], box[3] - box[1], 220)
        draw_block(d, lines, fa, fl, lh, box, ink, "right", accent=pal["accent"])
        d.rectangle([W - SAFE - 190, TB + 10, W - SAFE, TB + 20], fill=accent)
        put_logo(im, logo_path, "top-left", 76, LM)

    elif style == "top":
        im = scrim(im, "top", 0.92); d = ImageDraw.Draw(im)
        box = (SAFE, SAFE, W - SAFE, int(H * 0.44))
        fa, fl, lines, lh = fit(d, title, "black", box[2] - box[0], box[3] - box[1], 140)
        draw_block(d, lines, fa, fl, lh, box, ink, "right", accent=pal["accent"])
        d.rectangle([SAFE, box[3] + 8, SAFE + 150, box[3] + 17], fill=accent)
        put_logo(im, logo_path, "bottom-left", 88, LM)

    elif style == "ticket":
        im = scrim(im, "right", 0.55); d = ImageDraw.Draw(im)
        cw = int(W * 0.70)
        cx0, cy0, cx1, cy1 = SAFE, int(H * 0.14), SAFE + cw, TB + 16
        card = Image.new("RGBA", (cw, cy1 - cy0), tuple(pal["bg"]) + (232,))
        im.paste(card, (cx0, cy0), card)
        d.rectangle([cx0, cy0, cx0 + 10, cy1], fill=accent)
        box = (cx0 + 34, cy0 + 26, cx1 - 30, cy1 - 24)
        fa, fl, lines, lh = fit(d, title, "black", box[2] - box[0], box[3] - box[1], 124)
        draw_block(d, lines, fa, fl, lh, box, ink, "right", accent=pal["accent"])
        put_logo(im, logo_path, "top-right", 84, LM)

    elif style == "composite":
        # خلفية معالجة + عنصر مقصوص كبير على الشمال + كارت صغير بدايرة حمرا + مؤشر بكسل + الهوك
        main = spec.get("image")
        if main:
            src = Image.open(main).convert("RGB")
            bg = cover(src, W, H).filter(ImageFilter.GaussianBlur(24))
            bg = ImageEnhance.Brightness(bg).enhance(0.58)
            bg = ImageEnhance.Color(bg).enhance(0.7)
        else:
            bg = Image.new("RGB", (W, H), pal["bg"])
        im = bg.copy()
        glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(glow).ellipse([W - 760, 40, W + 200, 760], fill=tuple(pal["accent"]) + (46,))
        glow = glow.filter(ImageFilter.GaussianBlur(110))
        im = Image.alpha_composite(im.convert("RGBA"), glow).convert("RGB")
        cutinfo = spec.get("cutout")
        if cutinfo is None and spec.get("video") and os.path.exists(spec["video"]):
            try:
                cutinfo = pick_cutout(spec["video"])
            except Exception as e:
                print("  cutout failed:", e)
            spec["cutout"] = cutinfo
        if cutinfo:
            ci = cutinfo["cut"]
            ch = int(H * 1.0)
            cw = int(ci.size[0] * ch / ci.size[1])
            ci = ci.resize((cw, ch), Image.LANCZOS)
            im.paste(ci, (-int(cw * 0.12), H - ch + 2), ci)
        elif main:
            print("  مفيش عنصر ينفع يتقص — كارت كبير بداله")
            bigsrc = src
            if spec.get("video") and os.path.exists(spec["video"]):
                rf = spec.get("rich")
                if rf is None:
                    rf = pick_rich_frame(spec["video"])
                    spec["rich"] = rf
                if rf:
                    bigsrc = Image.open(rf["path"]).convert("RGB")
            fb, fbs = _photo_card(bigsrc, 340, 470, angle=-3, border=11, radius=22)
            _paste_card(im, fb, fbs, 24, H - fb.size[1] + 16)
        second = spec.get("image2")
        if second:
            card, csh = _photo_card(Image.open(second).convert("RGB"), 300, 200, angle=-6, border=10, radius=16, shadow=110)
            cxp, cyp = 730, 336
            _paste_card(im, card, csh, cxp, cyp)
            scr = _scribble(352, 244)
            im.paste(scr, (cxp - 76, cyp - 54), scr)
        cur = _cursor(7)
        im.paste(cur, (1062, 486), cur)
        d = ImageDraw.Draw(im)
        box = (460, 96, W - SAFE, 292)
        fa, fl, lines, lh = fit(d, title, "black", box[2] - box[0], box[3] - box[1], 86)
        draw_block(d, lines, fa, fl, lh, box, pal["ink"], "right", accent=pal["accent"])
        if logo_path and os.path.exists(logo_path):
            lg = Image.open(logo_path).convert("RGBA").resize((64, 64), Image.LANCZOS)
            im.paste(lg, (470, H - LM - 64), lg)

    elif style in ("mark-top", "mark-side", "mark-bottom"):
        # الأساس المعتمد: فريم حقيقي + عنوان كبير + دايرة وسهم على أهم حاجة في الفريم + اللوجو فوق يمين
        src_im = Image.open(spec["image"]).convert("RGB") if spec.get("image") else None
        fkey = {"mark-top": "black", "mark-side": "cond", "mark-bottom": "xbold"}[style]
        mark_col = spec.get("mark_color") or ((226, 62, 48) if style != "mark-side" else pal["accent"])
        portrait = bool(src_im and src_im.height > src_im.width * 1.1)
        if portrait:
            # الفريم طولي: يتساب كامل على جنب، والخلفية نسخة مبلّرة منه
            bg = cover(src_im, W, H).filter(ImageFilter.GaussianBlur(28))
            bg = ImageEnhance.Brightness(bg).enhance(0.46)
            bg = ImageEnhance.Color(bg).enhance(0.8)
            im = bg.copy()
            fh = H
            fw = int(src_im.width * fh / src_im.height)
            fg = src_im.resize((fw, fh), Image.LANCZOS)
            fgx = W - fw
            im.paste(fg, (fgx, 0))
            fw_px, fh_px = fw, fh
        else:
            im = cover(src_im, W, H) if src_im else canvas(pal)
            im = ImageEnhance.Brightness(im).enhance(0.9)
            fgx, fw_px, fh_px = 0, W, H
        fspec = spec.get("focus")
        if isinstance(fspec, (list, tuple)) and len(fspec) >= 2:
            nx, ny = float(fspec[0]), float(fspec[1])
            nr = float(fspec[2]) if len(fspec) > 2 else 0.13
        else:
            nx, ny, nr = focus_box(spec["image"])
        fx = int(fgx + nx * fw_px)
        fy = int(ny * fh_px)
        frx = int(nr * fw_px) + 24
        fry = int(frx * 0.84)
        # الدايرة تفضل جوّه الفريم ومش تحت اللوجو
        frx = min(frx, int(min(fw_px, fh_px) * 0.28))
        fry = int(frx * 0.84)
        fx = max(fgx + frx + 6, min(fx, W - frx - 6))
        fy = max(150 + fry, min(fy, H - fry - 6))
        def _clear(fy, fry, fx, frx, box):
            if (fx + frx > box[0] and fx - frx < box[2] and
                    fy - fry < box[3] and fy + fry > box[1]):
                ny2 = box[3] + fry + 14
                if ny2 + fry > H - 6:
                    ny2 = box[1] - fry - 14
                return max(fry + 8, ny2)
            return fy
        if style == "mark-top":
            im = _grad(im, 0, 360, pal["bg"], 236, 0) if not portrait else im
            if portrait:
                side = Image.new("RGBA", (W, H), (0, 0, 0, 0))
                dd = ImageDraw.Draw(side)
                for x in range(0, fgx + 60):
                    a_ = int(215 * max(0.0, 1 - x / float(fgx + 60)) ** 0.6)
                    dd.line([(x, 0), (x, H)], fill=tuple(pal["bg"]) + (a_,))
                im = Image.alpha_composite(im.convert("RGBA"), side).convert("RGB")
            box = (SAFE, 96, (fgx - 40) if portrait else (W - SAFE), 430 if portrait else 320)
            fy = _clear(fy, fry, fx, frx, box)
            ink = pal["ink"]
            d = ImageDraw.Draw(im)
            _circle(d, fx, fy, frx, fry, mark_col)
            _arrow(d, box[2] - 40, 360, fx - frx * 0.9, fy - fry * 0.55, mark_col, 8)
        elif style == "mark-side":
            panel = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            pw = fgx - 30 if portrait else int(W * 0.40)
            ImageDraw.Draw(panel).rounded_rectangle([-40, 40, pw, H - 40], radius=26,
                                                    fill=tuple(pal["bg"]) + (224,))
            im = Image.alpha_composite(im.convert("RGBA"), panel).convert("RGB")
            box = (SAFE, 90, pw - 40, H - 90)
            fy = _clear(fy, fry, fx, frx, box)
            ink = pal["ink"]
            d = ImageDraw.Draw(im)
            _circle(d, fx, fy, frx, fry, mark_col)
            _arrow(d, pw - 10, H // 2, fx - frx * 0.85, fy + fry * 0.3, mark_col, 8)
        else:
            band_top = 392 if portrait else 400
            im = _grad(im, band_top, H, pal["accent"], 0, 246)
            box = (SAFE, band_top + 34, (fgx - 40) if portrait else (W - SAFE), H - 54)
            fy = _clear(fy, fry, fx, frx, box)
            ink = pal["bg"]
            d = ImageDraw.Draw(im)
            _circle(d, fx, fy, frx, fry, mark_col)
            _arrow(d, box[2] + 70, band_top + 44, fx + frx * 0.55, fy + fry * 0.85, mark_col, 8)
        d = ImageDraw.Draw(im)
        fa, fl, lines, lh = fit(d, title, fkey, box[2] - box[0], box[3] - box[1], 112)
        acc_t = (250, 250, 248) if style == "mark-bottom" else pal["accent"]
        draw_block(d, lines, fa, fl, lh, box, ink, "right", accent=acc_t)
        # لوجو فوق يمين على خلفية مدوّرة بتغطي لوجو الفيديو المطبوع في الفريم
        if logo_path and os.path.exists(logo_path):
            badge = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            ImageDraw.Draw(badge).rounded_rectangle([W - 186, -30, W + 30, 140], radius=30,
                                                    fill=tuple(pal["bg"]) + (248,))
            im = Image.alpha_composite(im.convert("RGBA"), badge).convert("RGB")
            lg = Image.open(logo_path).convert("RGBA").resize((78, 78), Image.LANCZOS)
            im.paste(lg, (W - 78 - 40, 30), lg)
            d = ImageDraw.Draw(im)

    elif style == "mark-polaroid":
        # بولارويد على الشمال + عنوان فوق يمين + لقطة صغيرة بدايرة حمرا ومؤشر + لوجو تحت في النص
        src_im = Image.open(spec["image"]).convert("RGB") if spec.get("image") else None
        bg = cover(src_im, W, H).filter(ImageFilter.GaussianBlur(26)) if src_im else canvas(pal)
        bg = ImageEnhance.Brightness(bg).enhance(0.52)
        bg = ImageEnhance.Color(bg).enhance(0.8)
        im = bg.copy()
        # بولارويد كبير: مش أقل من ثلث الكادر عرضًا (0.345 × 1280 = 442px)
        pw = int(W * 0.345)
        ph = int(pw * 1.30)
        pad = 18
        strip = int(ph * 0.16)          # شريط الكابشن الغامق
        photo_h = ph - strip
        card = Image.new("RGBA", (pw, ph), (250, 248, 244, 255))
        if src_im:
            _c = src_im.crop((0, 0, src_im.width, int(src_im.height * 0.82)))   # نقص الشريط اللي فيه الكابشن المطبوع
            pic = cover(_c, pw - pad * 2, photo_h - pad, fy=0.35)
        else:
            pic = Image.new("RGB", (pw - pad * 2, photo_h - pad), pal["bg"])
        card.paste(pic, (pad, pad))
        cap = Image.new("RGBA", (pw - pad * 2, strip - 8), tuple(pal["bg"]) + (255,))
        card.alpha_composite(cap, (pad, photo_h - 4))
        card = card.rotate(-2.5, expand=True, resample=Image.BICUBIC)
        sh = Image.new("RGBA", card.size, (0, 0, 0, 0))
        sh.paste((0, 0, 0, 120), (0, 0), card.split()[3])
        sh = sh.filter(ImageFilter.GaussianBlur(16))
        px, py = 44, 84
        im.paste(sh, (px + 10, py + 16), sh)
        im.paste(card, (px, py), card)
        # الكابشن
        capt = clean(spec.get("caption") or "")
        if capt:
            d0 = ImageDraw.Draw(im)
            fa, fl, lines, lh = fit(d0, capt, "bold", pw - pad * 2 - 16, strip - 14, 32, 18, 1.2)
            draw_block(d0, lines[:2], fa, fl, lh, (px + pad + 6, py + photo_h + 4, px + pw - pad - 6, py + ph - 14),
                       pal["ink"], "right")
        # لقطة صغيرة وسط يمين بدايرة حمرا ومؤشر — أكبر من الأول
        second = spec.get("image2") or spec.get("image")
        if second:
            small, ssh = _photo_card(Image.open(second).convert("RGB"), 396, 256, angle=-6, border=12, radius=16, shadow=110)
            cxp, cyp = 704, 334
            _paste_card(im, small, ssh, cxp, cyp)
            scr = _scribble(444, 300, color=(226, 62, 48))
            im.paste(scr, (cxp - 94, cyp - 74), scr)
            cur = _cursor(7)
            im.paste(cur, (1104, 586), cur)
        d = ImageDraw.Draw(im)
        box = (556, 48, W - SAFE, 316)
        fa, fl, lines, lh = fit(d, title, "black", box[2] - box[0], box[3] - box[1], 96)
        draw_block(d, lines, fa, fl, lh, box, pal["ink"], "right", accent=pal["accent"])
        if logo_path and os.path.exists(logo_path):
            lg = Image.open(logo_path).convert("RGBA").resize((88, 88), Image.LANCZOS)
            im.paste(lg, ((W - 88) // 2, H - 88 - 30), lg)

    else:  # side
        im = scrim(im, "right", 0.92); d = ImageDraw.Draw(im)
        d.rectangle([W - SAFE, SAFE + 70, W - SAFE + 12, TB], fill=accent)
        box = (int(W * 0.32), SAFE, W - SAFE - 34, TB)
        fa, fl, lines, lh = fit(d, title, "xbold", box[2] - box[0], box[3] - box[1], 132)
        draw_block(d, lines, fa, fl, lh, box, ink, "right", accent=pal["accent"])
        put_logo(im, logo_path, "top-right", 84, LM)

    os.makedirs(os.path.dirname(out_path) or ".", exist_ok=True)
    im.save(out_path)
    return im

def pick_style(series, index, forced=None):
    """تدوير تلقائي: كل فيديو ياخد ستايل مختلف، وكل سلسلة تبدأ من حتة مختلفة."""
    polaroid_series = ("fruit-company", "juha", "juha-series", "جحا", "جحا-series")
    if (series in polaroid_series or "juha" in str(series).lower() or "جحا" in str(series)) \
            and (not forced or str(forced) in ("auto", "mark-side")):
        return "mark-polaroid"          # شركة الفواكه وجحا ليهم ستايل البولارويد
    if forced and forced not in ("auto", ""):
        f = str(forced).strip()
        if f.isdigit() and 1 <= int(f) <= len(STYLES):   # --style 2 = الستايل التاني في القايمة
            return STYLES[int(f) - 1]
        return f
    return STYLES[index % len(STYLES)]

# ---------------------------------------------------------------- الإدخال
def load_items(path):
    if path.lower().endswith(".json"):
        data = json.load(open(path, encoding="utf-8"))
        return data if isinstance(data, list) else data.get("items", [])
    items = []
    for line in open(path, encoding="utf-8"):
        line = line.rstrip("\n")
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        p = [x.strip() for x in line.split("\t")]
        it = {"title": p[0]}
        if len(p) > 1 and p[1]:
            it["series"] = p[1]
        if len(p) > 2 and p[2]:
            it["image"] = p[2]
        items.append(it)
    return items

def fname(i, title):
    t = "".join(ch if (ch.isalnum() or ch in "-_") else "-" for ch in title)[:56].strip("-")
    return f"{i:03d}-{t or 'thumb'}.png"

def main():
    ap = argparse.ArgumentParser(description="صورة مصغرة 1280×720")
    ap.add_argument("--title")
    ap.add_argument("--series", default="default")
    ap.add_argument("--image")
    ap.add_argument("--video", help="ملف فيديو: الأداة تختار فريم منه وتستخدمه خلفية")
    ap.add_argument("--frame-at", type=float, help="ثانية محددة بدل الاختيار التلقائي")
    ap.add_argument("--logo")
    ap.add_argument("--logo-dir", default=".")
    ap.add_argument("--style", default="mark-side", help="auto أو " + " | ".join(STYLES))
    ap.add_argument("--out", default="out")
    ap.add_argument("--list", nargs="?", const="", help="ملف JSON/TSV للجملة")
    ap.add_argument("--sheet", default="")
    ap.add_argument("--cols", type=int, default=6)
    ap.add_argument("--tw", type=int, default=300)
    ap.add_argument("--pages", type=int, default=1)
    ap.add_argument("--styles", action="store_true")
    a = ap.parse_args()

    if a.styles:
        print("الستايلات:", ", ".join(f"{s} ({STYLE_AR[s]})" for s in STYLES))
        print("السلاسل:")
        for k, v in SERIES.items():
            print(f"  {k:20s} {v['label']:18s} logo={v['logo']}")
        return

    def logo_for(series, explicit):
        if explicit:
            return explicit
        name = SERIES.get(series, SERIES["default"])["logo"]
        return os.path.join(a.logo_dir, name) if name else None

    if a.list is not None:
        items = load_items(a.list)
        if not items:
            sys.exit("مفيش عناصر في الملف")
        made = []
        for i, it in enumerate(items):
            series = it.get("series") or "default"
            pal = SERIES.get(series, SERIES["default"])
            style = pick_style(series, i, it.get("style") or a.style)
            vid = it.get("video")
            if vid and not it.get("image"):
                frame, sec, rep = pick_frame(vid, at=it.get("frame_at"), style=style)
                print(f"  فريم {os.path.basename(vid)} @ {sec:.1f}s  sharp={rep['sharp']} faces={rep['faces']} "
                      f"text={rep['text']} min={rep['text_min']} med={rep['text_med']} zone={rep['text_zone']}")
                mode = "clean" if rep["text"] < 0.03 else ("mid" if rep["text"] < 0.05 else "heavy")
                print(f"  معالجة الفريم: {mode} (نص {rep['text']})")
                it = dict(it, image=frame, frame_second=sec, frame_report=rep,
                          frame_text=rep["text"], frame_mode=mode)
                if style == "composite":
                    f2, sec2, rep2 = pick_frame(vid, style=style, rng=(0.55, 0.97))
                    it["image2"] = f2
                    print(f"  فريم تاني للكارت: {sec2:.1f}s  text={rep2['text']}")
            out = os.path.join(a.out, fname(i, clean(it.get("hook") or it["title"])))
            im = make_one(it, pal, style, logo_for(series, it.get("logo")), out)
            made.append((it, im, series, style))
            print(f"{out}\t{style}")
        if a.sheet:
            cols, tw = a.cols, a.tw
            th = int(tw * H / W)
            pad, top = 22, 92
            pages = max(1, a.pages)
            per = (len(made) + pages - 1) // pages
            chunks = [made[i:i + per] for i in range(0, len(made), per)]
            lf = pair("bold", 15)
            for pi, chunk in enumerate(chunks, 1):
                rows = (len(chunk) + cols - 1) // cols
                sheet = Image.new("RGB", (pad + cols * (tw + pad), top + rows * (th + 40 + pad) + pad), (12, 12, 14))
                ds = ImageDraw.Draw(sheet)
                fa, fl = pair("bold", 34)
                head = f"{len(made)} صورة مصغرة، {W}x{H}" + (f" — صفحة {pi}/{len(chunks)}" if len(chunks) > 1 else "")
                draw_line(ds, head, fa, fl, sheet.width - pad, 28, (232, 232, 230))
                for i, (it, im, series, style) in enumerate(chunk):
                    r, c = divmod(i, cols)
                    x = pad + c * (tw + pad)
                    y = top + r * (th + 40 + pad)
                    sheet.paste(im.resize((tw, th), Image.LANCZOS), (x, y))
                    lab = SERIES.get(series, SERIES["default"])["label"] or series
                    draw_line(ds, lab, lf[0], lf[1], x + tw, y + th + 3, (150, 150, 150))
                    draw_line(ds, STYLE_AR.get(style, style), lf[0], lf[1], x + tw, y + th + 21, (100, 100, 104))
                name = a.sheet if len(chunks) == 1 else a.sheet.replace(".png", f"-{pi}.png")
                sheet.save(name)
                print("شيت:", name, sheet.size)
        man = [{"file": fname(i, clean(it.get("hook") or it["title"])), "title": it.get("title", ""),
                "hook": it.get("hook", ""),
                "series": series, "style": style,
                **({"video": os.path.basename(it["video"]), "frame": it.get("frame_second")}
                   if it.get("video") else {})}
               for i, (it, im, series, style) in enumerate(made)]
        mp = os.path.join(a.out, "manifest.json")
        json.dump(man, open(mp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print("manifest:", mp)
        return

    if not a.title:
        sys.exit("محتاج --title أو --list")
    pal = SERIES.get(a.series, SERIES["default"])
    st = pick_style(a.series, 0, a.style)
    out = a.out if a.out.endswith(".png") else os.path.join(a.out, "thumb.png")
    image = a.image
    if a.video and not image:
        image, sec, rep = pick_frame(a.video, at=a.frame_at, style=st)
        print(f"فريم {os.path.basename(a.video)} @ {sec:.1f}s من {rep['duration']}s  sharp={rep['sharp']} mean={rep['mean']} faces={rep['faces']} cut={rep['cut']}")
    make_one(dict(title=a.title, image=image), pal, st, logo_for(a.series, a.logo), out)
    print(f"{out}\t{st}")

if __name__ == "__main__":
    main()
