#!/usr/bin/env python3
"""Gaddar marka varliklarini tek kaynaktan (branding/logo-master.png) uretir.

Depo kokunden calistirilir (argumansiz). Idempotenttir; her calistirmada ayni
dosyalari ayni icerikle yeniden yazar. scripts/gaddar-rebrand.py, upstream
birlestirmesinden sonra bunu cagirir: boylece ustten gelen eski logo dosyalari
her zaman Gaddar logosuyla ezilir.

Uretilenler (Android):
  - mipmap-*/ic_launcher_foreground.png   uyarlanabilir simge on plani (66% guvenli alan)
  - drawable-nodpi/logo.png, logo_classic.png ve tum logo_<id>.png / logo_<id>_fg.png
  - drawable-nodpi/mark_closed.png / mark_open.png   ana ekrandaki buyuk anahtar
  - drawable-nodpi/ic_launcher_mono_logo.png          temali (tek renk) simge
  - drawable-*/ic_stat_logo.png, ic_tab_logo.png      bildirim ve sekme silueti (alfa)
  - drawable-xhdpi/tv_banner.png                      Android TV afisi
Uretilenler (masaustu / web, varsa): public/icon.png, public/icon.ico, public/logo.png,
  public/mark-*.png, public/tab-mark.png, public/logos/*.png, logos/*.png, logos/*.ico
"""
import os, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
MASTER = os.path.join("branding", "logo-master.png")
RES = os.path.join("android", "app", "src", "main", "res")
BLACK = (0, 0, 0, 255)

master = Image.open(MASTER).convert("RGBA")
if master.size[0] != master.size[1]:
    s = min(master.size); master = ImageOps.fit(master, (s, s))

def circle(size, pad=0.0):
    """Logo, disi seffaf bir daire icinde (zemin siyah), `size` piksel."""
    s = int(size)
    inner = int(round(s * (1 - 2 * pad)))
    im = master.resize((inner, inner), Image.LANCZOS)
    mask = Image.new("L", (inner * 4, inner * 4), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, inner * 4 - 1, inner * 4 - 1), fill=255)
    mask = mask.resize((inner, inner), Image.LANCZOS)
    out = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    tile = Image.new("RGBA", (inner, inner), BLACK)
    tile.paste(im, (0, 0))
    tile.putalpha(mask)
    off = (s - inner) // 2
    out.paste(tile, (off, off), tile)
    return out

def square(size):
    """Logo, siyah kare zeminde (seffaflik yok)."""
    return master.resize((int(size), int(size)), Image.LANCZOS)

def silhouette(size, color=(255, 255, 255)):
    """Bildirim/sekme simgesi: tek renk + alfa. Daire disi seffaf, logo
    parlakligi alfaya cevrilir; boylece '410' ve kalkan hatlari okunur kalir."""
    base = circle(size * 4)
    g = ImageOps.grayscale(base)
    # parlakligi yukselt, kontrast ver
    a = g.point(lambda v: min(255, 70 + int(v * 2.6)))
    a = a.filter(ImageFilter.GaussianBlur(size * 4 / 256))
    # dairenin disini kes
    ring = base.split()[3]
    a = Image.composite(a, Image.new("L", a.size, 0), ring)
    out = Image.new("RGBA", a.size, color + (0,))
    out.putalpha(a)
    return out.resize((int(size), int(size)), Image.LANCZOS)

def gray(im):
    g = ImageOps.grayscale(im)
    out = Image.merge("RGBA", (g, g, g, im.split()[3]))
    return out

def save(im, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    im.save(path, "PNG", optimize=True)
    written.append(path)

written = []

# --- Android: uyarlanabilir baslatici simgesi -------------------------------
# 108dp tuval, 66dp guvenli alan -> logo tuvalin %66'sini kaplar, ortada.
DENS = {"mdpi": 1, "hdpi": 1.5, "xhdpi": 2, "xxhdpi": 3, "xxxhdpi": 4}
for d, k in DENS.items():
    fg = circle(108 * k, pad=0.17)
    save(fg, os.path.join(RES, f"mipmap-{d}", "ic_launcher_foreground.png"))

# --- Android: secilebilir logolar (ayarlar > gorunum) ----------------------
# Hepsi ayni Gaddar logosu; yalnizca zemin rengi (logo_<id>_bg) degisir.
IDS = ["flat", "line", "paper", "key", "veil", "terminal", "night", "coral",
       "newyear", "halloween", "valentine", "spring", "ramadan", "winter",
       "tr", "ir", "ru", "cn", "pk", "az", "kz", "eg", "vn"]
nodpi = os.path.join(RES, "drawable-nodpi")
save(circle(384), os.path.join(nodpi, "logo.png"))
save(circle(192), os.path.join(nodpi, "logo_classic.png"))
for i in IDS:
    save(circle(192), os.path.join(nodpi, f"logo_{i}.png"))
    save(circle(432, pad=0.17), os.path.join(nodpi, f"logo_{i}_fg.png"))

# --- Android: ana ekran anahtari (kapali = gri, acik = renkli) -------------
save(gray(circle(400, pad=0.04)), os.path.join(nodpi, "mark_closed.png"))
save(circle(400, pad=0.04), os.path.join(nodpi, "mark_open.png"))

# --- Android: temali simge (Android 13+), bildirim ve sekme -----------------
save(silhouette(432).resize((432, 432)), os.path.join(nodpi, "ic_launcher_mono_logo.png"))
# mono simgenin de guvenli alana sigmasi gerekir
mono = Image.new("RGBA", (432, 432), (0, 0, 0, 0))
inner = silhouette(int(432 * 0.66)); mono.paste(inner, ((432 - inner.size[0]) // 2,) * 2, inner)
save(mono, os.path.join(nodpi, "ic_launcher_mono_logo.png"))
for d, k in DENS.items():
    s = int(24 * k)
    save(silhouette(s), os.path.join(RES, f"drawable-{d}", "ic_stat_logo.png"))
    save(silhouette(s), os.path.join(RES, f"drawable-{d}", "ic_tab_logo.png"))

# --- Android TV afisi 320x180 ------------------------------------------------
def banner(w, h):
    im = Image.new("RGBA", (w, h), BLACK)
    logo = circle(int(h * 0.8))
    im.paste(logo, (int(h * 0.1), int(h * 0.1)), logo)
    d = ImageDraw.Draw(im)
    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", int(h * 0.17))
    except OSError:
        font = ImageFont.load_default()
    d.text((int(h * 1.0), int(h * 0.38)), "GADDAR", fill=(200, 30, 30, 255), font=font)
    return im
save(banner(320, 180), os.path.join(RES, "drawable-xhdpi", "tv_banner.png"))

# --- Masaustu / web (dosya varsa uzerine yaz) --------------------------------
def replace_png(path, maker):
    if not os.path.exists(path): return
    w, h = Image.open(path).size
    save(maker(w, h), path)

replace_png(os.path.join("public", "icon.png"), lambda w, h: square(w))
replace_png(os.path.join("public", "logo.png"), lambda w, h: circle(w))
replace_png(os.path.join("public", "mark-closed.png"), lambda w, h: gray(circle(w, pad=0.04)))
replace_png(os.path.join("public", "mark-open.png"), lambda w, h: circle(w, pad=0.04))
replace_png(os.path.join("public", "tab-mark.png"), lambda w, h: silhouette(w))
for d in (os.path.join("public", "logos"), "logos"):
    if not os.path.isdir(d): continue
    for f in os.listdir(d):
        p = os.path.join(d, f)
        if f.endswith(".png"):
            replace_png(p, lambda w, h: circle(w))
        elif f.endswith(".ico"):
            square(256).save(p, sizes=[(16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)]); written.append(p)
ico = os.path.join("public", "icon.ico")
if os.path.exists(ico):
    square(256).save(ico, sizes=[(16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)]); written.append(ico)

# Apple: tek logo.png dosyalari (varsa)
apple = os.path.join("apple", "App", "Assets.xcassets")
if os.path.isdir(apple):
    for dp, _, fs in os.walk(apple):
        for f in fs:
            if f == "logo.png":
                replace_png(os.path.join(dp, f), lambda w, h: square(w))

print(f"branding: {len(written)} dosya yazildi")
