"""Bizim Telefoncu taksit hook videosu.

Referans videodaki yazı ritmi birebir: 30 fps, her vuruş 13 karede bir
(0.433 sn), ilk vuruş 13. kare, video 131. karede (4.37 sn) biter.
Kullanım: python3 uret.py ../Anton-Regular.ttf <cikti_klasoru>
"""
import math, subprocess, sys, wave
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

FONT = sys.argv[1]
OUT = Path(sys.argv[2]); OUT.mkdir(parents=True, exist_ok=True)
HERE = Path(__file__).parent
W, H, FPS, N = 1080, 1920, 30, 131

# Referans: F E R R A R I | 812 | SUPERFAST  ->  karelerdeki vuruşlar
VURUS = [13, 26, 39, 52, 65, 78, 91, 104, 117]
# --- arka plan: dükkân fotoğrafı, 9:16 kırpım, yavaş yakınlaşma ---
src = Image.open(HERE / "dukkan.jpg").convert("RGB")
sw, sh = src.size
cw = round(sh * W / H)                      # 9:16 için genişlik
cx = 122                                    # tabela ortası
crop = src.crop((cx - cw // 2, 0, cx - cw // 2 + cw, sh))
BW, BH = int(W * 1.12), int(H * 1.12)
base = crop
while base.width < BW:                      # adım adım büyüt, daha az bulanık
    base = base.resize((min(BW, base.width * 2), min(BH, base.height * 2)), Image.LANCZOS)
base = base.resize((BW, BH), Image.LANCZOS)
base = base.filter(ImageFilter.UnsharpMask(radius=3, percent=90, threshold=2))

def arka(i):
    t = i / (N - 1)
    z = 1.0 + 0.10 * (t * t * (3 - 2 * t))  # yumuşak yakınlaşma
    w, h = BW / 1.12 / z * 1.0, BH / 1.12 / z
    x0, y0 = (BW - w) / 2, (BH - h) / 2 - 40 * (z - 1) / 0.10
    return base.resize((W, H), Image.LANCZOS, box=(x0, y0, x0 + w, y0 + h))

# --- yazı yerleşimi: E stili (iri Anton, iki satır, sarı taksit) ---
FONT_DIR = Path(FONT).parent
ANTON = str(FONT_DIR / "Anton-Regular.ttf")
SATIRLAR_METIN = ["BİZİM", "TELEFONCU", "6 · 9 · 12 AY TAKSİT"]
PARCA = [(0, 0, 2), (0, 2, 5), (1, 0, 2), (1, 2, 4), (1, 4, 7), (1, 7, 9),
         (2, 0, 3), (2, 4, 7), (2, 8, len(SATIRLAR_METIN[2]))]

def sigdir(metin, hedef, s=400):
    while ImageFont.truetype(ANTON, s).getlength(metin) > hedef: s -= 2
    return ImageFont.truetype(ANTON, s)

def konumlar(metin, f):
    return [f.getlength(metin[:j]) for j in range(len(metin))]

fb = sigdir("TELEFONCU", W * 0.86)
ft = sigdir(SATIRLAR_METIN[2], W * 0.80)
RENK = [(255, 255, 255), (255, 255, 255), (255, 214, 0)]
FONTLAR = [fb, fb, ft]
# Reels arayüzü altta ~%35 yer kaplar; blok ekranın ortasında kalır
y = int(H * 0.36)
SAT = []
for metin, f, renk in zip(SATIRLAR_METIN, FONTLAR, RENK):
    SAT.append((metin, f, konumlar(metin, f), (W - f.getlength(metin)) / 2, y, renk))
    y += int(f.size * 1.18)
Y1, f1 = SAT[0][4], fb

def dusus(k):
    """vuruştan k kare sonra dikey kayma: yukarıdan düşer, hafif sekme."""
    if k < 0: return None
    tablo = [-70, -26, 8, -3, 0]
    return tablo[k] if k < len(tablo) else 0

def sarsinti(i):
    k = min((i - v for v in VURUS if i >= v + 2), default=99)
    return [0, 7, -4, 2][k] if k < 4 else 0

# yazının arkasında okunurluk için yumuşak koyu bant
_y = np.arange(H)[:, None]
_m = np.exp(-(((_y - (Y1 + f1.size * 1.5)) / (f1.size * 1.6)) ** 2)) * 150
BANT = Image.fromarray(np.broadcast_to(_m, (H, W)).astype(np.uint8), "L")
SIYAH = Image.new("RGBA", (W, H), (0, 0, 0, 255))

def kare(i):
    im = arka(i).convert("RGBA")
    bant = Image.new("RGBA", (W, H), (0, 0, 0, 0)); bant.paste(SIYAH, mask=BANT)
    im.alpha_composite(bant)
    katman = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    golge = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d, g = ImageDraw.Draw(katman), ImageDraw.Draw(golge)
    for (satir, a, b), v in zip(PARCA, VURUS):
        dy = dusus(i - v)
        if dy is None: continue
        metin, f, xs, X, Y, renk = SAT[satir]
        for j in range(a, b):
            if metin[j] == " ": continue
            x, y = X + xs[j], Y + dy
            g.text((x + 5, y + 7), metin[j], font=f, fill=(0, 0, 0, 170))
            d.text((x, y), metin[j], font=f, fill=renk)
    golge = golge.filter(ImageFilter.GaussianBlur(9))
    im.alpha_composite(golge); im.alpha_composite(katman)
    s = sarsinti(i)
    if s:
        im = im.transform(im.size, Image.AFFINE, (1, 0, 0, 0, 1, -s), Image.BICUBIC)
    return im.convert("RGB")

kareler = OUT / "kareler"; kareler.mkdir(exist_ok=True)
for i in range(N):
    kare(i).save(kareler / f"{i:04d}.png")

# --- telifsiz vuruş sesi: her harf düşüşünde "güm" ---
SR = 44100
ses = np.zeros(int(SR * N / FPS) + SR // 2)
for v in VURUS:
    t = np.arange(int(SR * 0.35)) / SR
    frek = 45 + 90 * np.exp(-t * 28)
    gum = np.sin(2 * np.pi * np.cumsum(frek) / SR) * np.exp(-t * 9)
    tik = np.random.default_rng(v).normal(0, 1, len(t)) * np.exp(-t * 90) * 0.35
    s0 = int(SR * (v + 2) / FPS)            # harf yere değdiği an
    ses[s0:s0 + len(t)] += (gum + tik)[: len(ses) - s0]
ses = ses[: int(SR * N / FPS)]
ses = (ses / np.abs(ses).max() * 0.85 * 32767).astype(np.int16)
with wave.open(str(OUT / "vurus.wav"), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(ses.tobytes())

ortak = ["-framerate", str(FPS), "-i", str(kareler / "%04d.png")]
enc = ["-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "16", "-preset", "slow", "-movflags", "+faststart"]
subprocess.run(["ffmpeg", "-v", "error", "-y", *ortak, *enc, str(OUT / "taksit-hook-sessiz.mp4")], check=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", *ortak, "-i", str(OUT / "vurus.wav"), *enc,
                "-c:a", "aac", "-b:a", "192k", "-shortest", str(OUT / "taksit-hook-efektli.mp4")], check=True)
print("tamam", fb.size, ft.size)
