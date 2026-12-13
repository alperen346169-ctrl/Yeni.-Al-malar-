"""Müşteri teslim videosu: kurgu, renk, yakınlaşma, yazılar, ses. Tek geçişte 1080x1920, 24 fps.
python3 render.py <kaynak.mp4> <konusma.json> <font_klasoru> <cikti.mp4> <gecici_klasor>"""
import json, subprocess, sys, wave
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

SRC, WORDS, FONTS, OUT, TMP = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3]), Path(sys.argv[4]), Path(sys.argv[5])
TMP.mkdir(parents=True, exist_ok=True)
W, H, FPS, SW, SH = 1080, 1920, 24, 720, 1280
ANTON = str(FONTS / "Anton-Regular.ttf"); POP = str(FONTS / "Poppins-ExtraBold.ttf")
SARI, BEYAZ = (255, 214, 0), (255, 255, 255)

# --- kurgu listesi (kaynak sn): konuşmadaki kelime sınırlarına oturtuldu, duraksamalar atıldı
SEG_IN = [(23.55, 26.15), (5.55, 11.35), (11.75, 13.35), (14.20, 16.15), (16.45, 19.50),
          (26.35, 28.70), (29.35, 30.45), (31.20, 35.05), (38.85, 41.75), (41.98, 44.20)]
NF = [round((b - a) * FPS) for a, b in SEG_IN]             # her parçanın kare sayısı
SEG = [(a, n / FPS) for (a, _), n in zip(SEG_IN, NF)]       # (başlangıç, süre) kare hizalı
ST = [sum(NF[:i]) / FPS for i in range(len(NF))]            # çıktıdaki başlangıç (sn)
HOLD = 38
TOTAL_F = sum(NF) + HOLD; TOTAL = TOTAL_F / FPS
ZOOM = [(1.00, 1.05) if i % 2 == 0 else (1.06, 1.10) for i in range(len(SEG))]  # tek sayılarda "punch-in"
ANCH = (756, 192)   # yakınlaşma sabiti: sağ üstteki sunucu penceresi kadrajda kalır

def out_t(src_t):
    for i, (a, d) in enumerate(SEG):
        if a - 0.02 <= src_t <= a + d + 0.02: return ST[i] + max(0, src_t - a)
    return None

kelime = []
for w in json.load(open(WORDS))["words"]:
    if w["type"] != "word": continue
    s, e = out_t(w["start"]), out_t(w["end"])
    if s is not None and e is not None: kelime.append((w["text"], s, max(e, s + 0.05), w["start"]))

def kaynak_to_out(t): return out_t(t)

# --- altyazı grupları
gruplar, cur = [], []
for k in kelime:
    if cur:
        gap = k[1] - cur[-1][2]; son = cur[-1][0][-1]
        if len(cur) >= 4 or gap > 0.6 or son in ".?!" or (son == "," and len(cur) >= 2): gruplar.append(cur); cur = []
    cur.append(k)
if cur: gruplar.append(cur)
CTA_T = out_t(42.92)
gruplar = [g for g in gruplar if g[0][1] < CTA_T - 0.05]

# --- yazı olayları (çıktı saniyesi)
EV = {  # ad: başlangıç
    "h1": 0.083, "h2": 0.375, "a1": out_t(14.70), "a2": out_t(15.40), "b1": out_t(16.86), "b2": out_t(17.82),
    "y1": out_t(39.22), "y2": out_t(40.46), "c1": out_t(42.92), "c2": out_t(43.56)}
HIT = [EV[k] for k in ("h1", "h2", "a1", "a2", "b1", "b2", "y1", "y2", "c1")]

def font(boyut): return ImageFont.truetype(ANTON, int(boyut))
def sigdir(metin, boyut, oran=0.92):
    f = font(boyut)
    while f.getlength(metin) > W * oran: f = font(f.size - 4)
    return f
DROP = [-60, -24, 8, -3, 0]
def dusus(t, t0):
    k = int(round((t - t0) * FPS))
    return None if k < 0 else (DROP[k] if k < len(DROP) else 0)

def satir(katman, golge, metin, renk, boyut, y, t, t0, oran=0.92):
    dy = dusus(t, t0)
    if dy is None: return
    f = sigdir(metin, boyut, oran); x = (W - f.getlength(metin)) / 2
    golge.text((x + 5, y + dy + 7), metin, font=f, fill=(0, 0, 0, 215)); katman.text((x, y + dy), metin, font=f, fill=renk)

def katmanlar(): 
    a = Image.new("RGBA", (W, H), (0, 0, 0, 0)); b = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    return a, ImageDraw.Draw(a), b, ImageDraw.Draw(b)

def overlay(t):
    img, d, gimg, g = katmanlar(); var = False
    i = int(round(t * FPS)); bitis_kanca = 2.45
    if t < bitis_kanca + 0.13:
        sol = 1.0 if t < bitis_kanca else max(0, 1 - (t - bitis_kanca) / 0.125)
        if t >= EV["h1"]:
            var = True; f = sigdir("DEFALARCA ALDI,", 200); y1 = 850; y2 = y1 + int(f.size * 1.17)
            satir(d, g, "DEFALARCA ALDI,", BEYAZ, 200, y1, t, EV["h1"]); satir(d, g, "YİNE GELDİ.", SARI, 200, y2, t, EV["h2"])
    if EV["a1"] <= t < ST[4] + 0.05:
        var = True; satir(d, g, "ANNESİNE HEDİYE", SARI, 104, 850, t, EV["a1"])
        if t >= EV["a2"]: satir(d, g, "iPHONE 15", BEYAZ, 190, 850 + 122, t, EV["a2"])
    if EV["b1"] <= t < ST[5]:
        var = True; satir(d, g, "KENDİSİNE", SARI, 104, 850, t, EV["b1"])
        if t >= EV["b2"]: satir(d, g, "18 PRO MAX", BEYAZ, 190, 850 + 122, t, EV["b2"])
    if ST[5] + 0.15 <= t < ST[8]:                                # güven etiketi
        var = True; k = min(1, (t - ST[5] - 0.15) / 0.17); f = ImageFont.truetype(POP, 44); m = "GERÇEK MÜŞTERİ YORUMU"
        w = f.getlength(m) + 70; x = (W - w) / 2 + (1 - k) * -300
        d.rounded_rectangle([x, 1030, x + w, 1110], radius=40, fill=SARI); d.text((x + 35, 1040), m, font=f, fill=(15, 15, 15))
    if t >= EV["y1"]:                                            # yılbaşı + kapanış
        var = True; satir(d, g, "YILBAŞINDA HEM KENDİNE", BEYAZ, 118, 800, t, EV["y1"])
        if t >= EV["y2"]: satir(d, g, "HEM SEVDİKLERİNE", SARI, 148, 800 + 140, t, EV["y2"])
    if t >= EV["c1"]:
        satir(d, g, "BİZİM TELEFONCU", BEYAZ, 148, 1200, t, EV["c1"])
        if t >= EV["c2"]: satir(d, g, "WhatsApp'tan yaz · Pendik · Tuzla", SARI, 70, 1200 + 172, t, EV["c2"], 0.90)
    if t < EV["c1"] - 0.05:                                      # altyazı
        for grp in gruplar:
            bas = grp[0][1] - 0.04; son = min(grp[-1][2] + 0.22, ST[min(range(len(ST)), key=lambda q: abs(ST[q] - 0) if False else 0)] + 99)
            seg = max(q for q in range(len(ST)) if ST[q] <= grp[0][1] + 1e-6); seg_son = ST[seg] + NF[seg] / FPS
            son = min(grp[-1][2] + 0.22, seg_son)
            if bas <= t < son:
                var = True; metinler = [k[0] for k in grp]; boyut = 100
                while sum(font(boyut).getlength(m + " ") for m in metinler) > W * 0.90: boyut -= 4
                f = font(boyut); toplam = sum(f.getlength(m + " ") for m in metinler); x = (W - toplam) / 2
                akt = max([q for q, k in enumerate(grp) if k[1] <= t] or [0])
                y = 1250 if t > bitis_kanca else 1290
                for q, m in enumerate(metinler):
                    g.text((x + 4, y + 5), m, font=f, fill=(0, 0, 0, 225)); d.text((x, y), m, font=f, fill=SARI if q == akt else BEYAZ); x += f.getlength(m + " ")
                break
    if not var: return None
    gimg = gimg.filter(ImageFilter.GaussianBlur(9)); gimg.alpha_composite(img); return gimg

# --- alt gradyan (okunurluk): sabit hafif + kapanışta güçlenen
yy = np.arange(H)[:, None].astype(float)
def grad(tepe, orta, yay): return np.broadcast_to(np.clip(tepe * np.exp(-(((yy - orta) / yay) ** 2)), 0, 255), (H, W)).astype(np.uint8)
def rgba(alfa):
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); im.putalpha(Image.fromarray(alfa, "L")); return im
G1 = grad(120, 1150, 520); G2 = grad(110, 1350, 520); GRAD1 = rgba(G1)

def sinema(im):
    im = im.filter(ImageFilter.UnsharpMask(2.2, 70, 3)); im = ImageEnhance.Contrast(im).enhance(1.07); im = ImageEnhance.Color(im).enhance(1.08)
    r, g, b = im.split(); r = r.point(lambda v: min(255, int(v * 1.025))); b = b.point(lambda v: int(v * 0.975)); return Image.merge("RGB", (r, g, b))

def kare(src_img, z):
    a = 1 / (1.5 * z); c = ANCH[0] * (1 - 1 / z) / 1.5; f = ANCH[1] * (1 - 1 / z) / 1.5
    return sinema(src_img.transform((W, H), Image.AFFINE, (a, 0, c, 0, a, f), Image.BICUBIC))

enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
    "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-preset", "slow", "-crf", "16",
    "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-movflags", "+faststart", str(TMP / "video.mp4")], stdin=subprocess.PIPE)
idx = 0; son_kare = None
def yaz(base, t):
    global idx
    im = base.convert("RGBA"); im.alpha_composite(GRAD1)
    ramp = min(1, max(0, (t - (EV["c1"] - 0.2)) / 0.5))
    if ramp > 0: im.alpha_composite(rgba((G2 * ramp).astype(np.uint8)))
    ov = overlay(t)
    if ov is not None: im.alpha_composite(ov)
    enc.stdin.write(im.convert("RGB").tobytes()); idx += 1

for s, ((a, d), n) in enumerate(zip(SEG, NF)):
    z0, z1 = ZOOM[s]
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{a:.3f}", "-i", SRC, "-t", f"{d:.3f}", "-vf", f"hqdn3d=1.5:1.2:4:3,fps={FPS}",
        "-pix_fmt", "rgb24", "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
    for j in range(n):
        buf = dec.stdout.read(SW * SH * 3)
        if len(buf) < SW * SH * 3: buf = son_buf
        son_buf = buf; fr = Image.frombytes("RGB", (SW, SH), buf)
        z = z0 + (z1 - z0) * j / max(1, n - 1); son_kare = kare(fr, z); yaz(son_kare, idx / FPS)
    dec.stdout.close(); dec.wait()
for j in range(HOLD): yaz(son_kare, idx / FPS)
enc.stdin.close(); enc.wait()

# --- ses: aynı parçalar, 12 ms geçiş, temizleme, seviye eşitleme (-14 LUFS), hafif vuruş efektleri
SR = 48000; rng = np.random.default_rng(5)
def gum():
    t = np.arange(int(SR * 0.3)) / SR; fr = 45 + 90 * np.exp(-t * 28)
    return np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t * 10) + rng.normal(0, 1, len(t)) * np.exp(-t * 90) * 0.25
sfx = np.zeros(int(SR * TOTAL) + SR)
for h in HIT:
    s0 = int(SR * (round(h * FPS) + 2) / FPS); x = gum(); sfx[s0:s0 + len(x)] += x
sfx = (sfx / np.abs(sfx).max() * 0.16 * 32767).astype(np.int16)[: int(SR * TOTAL)]
with wave.open(str(TMP / "sfx.wav"), "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(sfx.tobytes())
fc = []
for i, (a, d) in enumerate(SEG):
    fc.append(f"[0:a]atrim=start={a:.3f}:end={a + d:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.012,afade=t=out:st={d - 0.012:.3f}:d=0.012[a{i}]")
fc.append("".join(f"[a{i}]" for i in range(len(SEG))) + f"concat=n={len(SEG)}:v=0:a=1,aresample={SR},highpass=f=75,afftdn=nr=8:nf=-30,"
          f"acompressor=threshold=0.14:ratio=3:attack=8:release=120:makeup=2,loudnorm=I=-14:TP=-1.5:LRA=11,apad=whole_dur={TOTAL:.3f}[ses]")
fc.append("[1:a]volume=1[fx];[ses][fx]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.89,pan=stereo|c0=c0|c1=c0[son]")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", SRC, "-i", str(TMP / "sfx.wav"), "-filter_complex", ";".join(fc), "-map", "[son]",
                "-c:a", "aac", "-b:a", "192k", str(TMP / "ses.m4a")], check=True)
# seviyeyi ölç, -14 LUFS'a getir
olc = subprocess.run(["ffmpeg", "-nostats", "-i", str(TMP / "ses.m4a"), "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
li = float(olc.split("Integrated loudness:")[-1].split("I:")[1].split("LUFS")[0])
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(TMP / "ses.m4a"), "-af", f"volume={-14 - li:.2f}dB,alimiter=limit=0.89", "-c:a", "aac", "-b:a", "192k", str(TMP / "ses2.m4a")], check=True)
print("ses seviyesi", li, "->", -14)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(TMP / "video.mp4"), "-i", str(TMP / "ses2.m4a"), "-map", "0:v", "-map", "1:a",
                "-c:v", "copy", "-c:a", "copy", "-shortest", "-movflags", "+faststart", str(OUT)], check=True)
print("tamam", round(TOTAL, 2), "sn", TOTAL_F, "kare")
