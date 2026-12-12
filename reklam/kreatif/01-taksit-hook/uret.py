"""Bizim Telefoncu taksit hook videosu.

Referans videodaki yazı ritmi birebir: 30 fps, her vuruş 13 karede bir
(0.433 sn), ilk vuruş 13. kare, video 131. karede (4.37 sn) biter.
Kullanım: python3 uret.py ../BebasNeue-Regular.ttf <cikti_klasoru>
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
UST = "BİZİM TELEFONCU"
ALT = "6  9  12 AY TAKSİT"
# (satır, metindeki başlangıç, bitiş) her vuruşta düşen parça
PARCA = [(0, 0, 2), (0, 2, 5), (0, 6, 8), (0, 8, 10), (0, 10, 13), (0, 13, 15),
         (1, 0, 1), (1, 3, 4), (1, 6, len(ALT))]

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

# --- yazı yerleşimi (referanstaki gibi ortalı, geniş harf aralığı) ---
def olc(metin, font, aralik):
    xs, x = [], 0.0
    for ch in metin:
        xs.append(x); x += font.getlength(ch) + aralik
    return xs, x - aralik

def sigdir(metin, hedef, oran):
    s = 300
    while True:
        f = ImageFont.truetype(FONT, s)
        xs, w = olc(metin, f, s * oran)
        if w <= hedef: return f, xs, w, s * oran
        s -= 2

f1, xs1, w1, a1 = sigdir(UST, W * 0.93, 0.07)
f2, xs2, w2, a2 = sigdir(ALT, W * 0.80, 0.08)
f2 = ImageFont.truetype(FONT, min(f2.size, int(f1.size * 0.66)))
xs2, w2 = olc(ALT, f2, f2.size * 0.08)
# Reels arayüzü altta ~%35 yer kaplar; yazı onun üstünde kalır
Y1, Y2 = int(H * 0.50), int(H * 0.50) + int(f1.size * 1.0)
X1, X2 = (W - w1) / 2, (W - w2) / 2
SAT = [(UST, f1, xs1, X1, Y1), (ALT, f2, xs2, X2, Y2)]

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
_m = np.exp(-(((_y - (Y1 + f1.size * 0.8)) / (f1.size * 1.3)) ** 2)) * 150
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
        metin, f, xs, X, Y = SAT[satir]
        for j in range(a, b):
            if metin[j] == " ": continue
            x, y = X + xs[j], Y + dy
            g.text((x + 5, y + 7), metin[j], font=f, fill=(0, 0, 0, 170))
            d.text((x, y), metin[j], font=f, fill=(255, 255, 255, 255))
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
print("tamam", f1.size, f2.size, w1, w2)
