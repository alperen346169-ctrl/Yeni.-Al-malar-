"""Blender karelerinin üstüne E stili yazı + telifsiz efekt sesleri.
python3 kurgu.py <blender_kare_klasoru> <cikti_klasoru>"""
import subprocess, sys, wave
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

KAYNAK, OUT = Path(sys.argv[1]), Path(sys.argv[2]); OUT.mkdir(parents=True, exist_ok=True)
ANTON = str(Path(__file__).parent.parent / "Anton-Regular.ttf")
W, H, FPS, N = 1080, 1920, 30, 165
SARI, BEYAZ = (255, 214, 0), (255, 255, 255)

def sigdir(metin, hedef, s=400):
    while ImageFont.truetype(ANTON, s).getlength(metin) > hedef: s -= 2
    return ImageFont.truetype(ANTON, s)

# (metin, renk, genişlik oranı, üst y oranı, [(vuruş karesi, başlangıç, bitiş)])
SATIRLAR = [
    ("YILBAŞI HEDİYESİ", SARI, 0.80, 0.045, [(96, 0, 7), (104, 8, 16)]),
    ("BİZİM TELEFONCU", BEYAZ, 0.90, 0.515, [(114, 0, 5), (122, 6, 15)]),
    ("12 AY TAKSİT", SARI, 0.62, 0.590, [(132, 0, 12)]),
    ("PENDİK · TUZLA", BEYAZ, 0.36, 0.672, [(146, 0, 14)]),
]
YER = []
for metin, renk, oran, yo, parcalar in SATIRLAR:
    f = sigdir(metin, W * oran)
    x0 = (W - f.getlength(metin)) / 2
    YER.append((metin, renk, f, [x0 + f.getlength(metin[:j]) for j in range(len(metin))], int(H * yo), parcalar))
VURUS = sorted(v for *_, p in YER for v, _, _ in p)

def dusus(k):
    return None if k < 0 else ([-70, -26, 8, -3, 0][k] if k < 5 else 0)

def kare(i):
    im = Image.open(KAYNAK / f"k_{i + 1:04d}.png").convert("RGB").resize((W, H), Image.LANCZOS).convert("RGBA")
    yazi = Image.new("RGBA", (W, H), (0, 0, 0, 0)); golge = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d, g = ImageDraw.Draw(yazi), ImageDraw.Draw(golge)
    for metin, renk, f, xs, y, parcalar in YER:
        for v, a, b in parcalar:
            dy = dusus(i - v)
            if dy is None: continue
            for j in range(a, b):
                if metin[j] == " ": continue
                g.text((xs[j] + 5, y + dy + 7), metin[j], font=f, fill=(0, 0, 0, 200))
                d.text((xs[j], y + dy), metin[j], font=f, fill=renk)
    im.alpha_composite(golge.filter(ImageFilter.GaussianBlur(10))); im.alpha_composite(yazi)
    k = min((i - v for v in VURUS if i >= v + 2), default=99)
    s = [0, 7, -4, 2][k] if k < 4 else 0
    if s: im = im.transform(im.size, Image.AFFINE, (1, 0, 0, 0, 1, -s), Image.BICUBIC)
    return im.convert("RGB")

kd = OUT / "kareler"; kd.mkdir(exist_ok=True)
for i in range(N): kare(i).save(kd / f"{i:04d}.png")

# --- telifsiz efektler: kapak sallanması, uçuş "vuuş", telefon inişi "çın", yazı "güm"leri
SR = 44100; ses = np.zeros(int(SR * N / FPS)); rng = np.random.default_rng(3)
def ekle(kare_no, x, kazanc=1.0):
    s0 = int(SR * kare_no / FPS); x = x[: len(ses) - s0]; ses[s0:s0 + len(x)] += x * kazanc
def gum(uz=0.35):
    t = np.arange(int(SR * uz)) / SR; fr = 45 + 90 * np.exp(-t * 28)
    return np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t * 9) + rng.normal(0, 1, len(t)) * np.exp(-t * 90) * 0.3
def vuus(uz=0.6):
    n = int(SR * uz); t = np.arange(n) / SR; gurultu = rng.normal(0, 1, n)
    zarf = np.sin(np.pi * t / uz) ** 2; out = np.zeros(n); a = 0.0
    for j in range(n):                                   # süpürülen alçak geçiren süzgeç
        k = 0.02 + 0.25 * (t[j] / uz); a += k * (gurultu[j] - a); out[j] = a
    return out * zarf * 3
def cin(uz=1.4):
    t = np.arange(int(SR * uz)) / SR
    return sum(np.sin(2 * np.pi * f * t) * np.exp(-t * d) * g for f, d, g in
               [(1318, 3, 0.5), (1975, 4, 0.35), (2637, 5, 0.25), (3951, 7, 0.15)])
for k in (22, 28): ekle(k, gum(0.2), 0.5)              # kapak sallanır
ekle(36, vuus(), 0.9)                                    # kapak uçar
ekle(40, vuus(1.6), 0.5)                                 # telefon yükselir
ekle(90, cin(), 0.6)                                     # telefon yerine oturur
for v in VURUS: ekle(v + 2, gum())
ses = (ses / np.abs(ses).max() * 0.85 * 32767).astype(np.int16)
with wave.open(str(OUT / "efekt.wav"), "wb") as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(ses.tobytes())
enc = ["-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "17", "-preset", "slow", "-movflags", "+faststart"]
gir = ["-framerate", str(FPS), "-i", str(kd / "%04d.png")]
subprocess.run(["ffmpeg", "-v", "error", "-y", *gir, *enc, str(OUT / "blender-hediye-sessiz.mp4")], check=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", *gir, "-i", str(OUT / "efekt.wav"), *enc, "-c:a", "aac", "-b:a", "192k",
                "-shortest", str(OUT / "blender-hediye-efektli.mp4")], check=True)
print("tamam")
