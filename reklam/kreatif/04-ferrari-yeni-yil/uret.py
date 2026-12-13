"""Ferrari tarzı 'YENİ YILDA BİZİM TELEFONCU'. Kullanım: python3 uret.py <klip_klasoru> <referans_video> <cikti_klasoru>"""
import sys, subprocess, shutil
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageEnhance
sys.path.insert(0, str(Path(__file__).parent))
from plan import *
D, REF, OUT = Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3]); OUT.mkdir(parents=True, exist_ok=True)
ANTON = str(Path(__file__).parent.parent / "Anton-Regular.ttf")
N_HOOK = 131; N = N_HOOK + BEAT * len(KESMELER)
GRADE = "eq=contrast=1.07:saturation=1.10,unsharp=5:5:0.7:5:5:0.0"
def ff(*a): subprocess.run(["ffmpeg", "-v", "error", "-y", *a], check=True)

# 1) kesmeler: tek ffmpeg geçişiyle 13'er karelik parçalar
parca = OUT / "parca"; parca.mkdir(exist_ok=True)
vf = f"scale=1080:1920:flags=lanczos,{GRADE},fps={FPS}"
for i, (c, t) in enumerate(KESMELER):
    ff("-ss", str(t), "-i", str(D / c), "-an", "-vf", vf, "-frames:v", str(BEAT),
       "-c:v", "libx264", "-crf", "12", "-preset", "fast", "-pix_fmt", "yuv420p", str(parca / f"{i:02d}.mp4"))
# 2) hook arka planı kareleri (klip 21, 1,12x ölçekli, yavaş yakınlaşma)
hk = OUT / "hookbg"; hk.mkdir(exist_ok=True)
BW, BH = int(W * 1.12), int(H * 1.12)
ff("-ss", str(HOOK_BG[1]), "-i", str(D / HOOK_BG[0]), "-an", "-vf", f"scale={BW}:{BH}:flags=lanczos,{GRADE},fps={FPS}",
   "-frames:v", str(N_HOOK), str(hk / "%04d.png"))
NBG = len(list(hk.glob("*.png")))
# 3) yazı
sizes = {}
for k, (t, c, fr) in SATIR.items():
    s = 700
    while ImageFont.truetype(ANTON, s).getlength(t) > W * fr: s -= 2
    sizes[k] = s
sizes[1] = sizes[2] = min(sizes[1], sizes[2])
TOP = H * 0.25
YL = [TOP]; 
for k in range(3): YL.append(YL[-1] + sizes[k] * 1.12)
_y = np.arange(H)[:, None]; _m = np.exp(-(((_y - H * 0.43) / (H * 0.2)) ** 2)) * 150
BANT = Image.new("RGBA", (W, H), (0, 0, 0, 0)); BANT.paste(Image.new("RGBA", (W, H), (0, 0, 0, 255)), mask=Image.fromarray(np.broadcast_to(_m, (H, W)).astype(np.uint8), "L"))
DROP = [-70, -26, 8, -3, 0]; SHAKE = [0, 7, -4, 2]
def hook(i):
    t = i / (N_HOOK - 1); z = 1 + 0.10 * (t * t * (3 - 2 * t)); w, h = BW / 1.12 / z, BH / 1.12 / z
    bg = Image.open(hk / f"{min(i+1, NBG):04d}.png").convert("RGB")
    x0, y0 = (BW - w) / 2, (BH - h) / 2
    im = bg.resize((W, H), Image.LANCZOS, box=(x0, y0, x0 + w, y0 + h)).convert("RGBA"); im.alpha_composite(BANT)
    kat = Image.new("RGBA", (W, H), (0, 0, 0, 0)); g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(kat); dg = ImageDraw.Draw(g)
    for (k, txt, a, b, no) in PARCALAR:
        kk = i - no * BEAT
        if kk < 0: continue
        dy = DROP[kk] if kk < len(DROP) else 0
        t_, c, fr = SATIR[k]; f = ImageFont.truetype(ANTON, sizes[k]); X = (W - f.getlength(t_)) / 2; sw = max(1, int(sizes[k] * 0.018))
        for j in range(a, min(b, len(t_))):
            if t_[j] == " ": continue
            x = X + f.getlength(t_[:j]); y = YL[k] + dy
            dg.text((x + 5, y + 7), t_[j], font=f, fill=(0, 0, 0, 170), stroke_width=sw)
            d.text((x, y), t_[j], font=f, fill=c, stroke_width=sw, stroke_fill=c)
    im.alpha_composite(g.filter(ImageFilter.GaussianBlur(9))); im.alpha_composite(kat)
    s = min((i - no * BEAT for *_, no in PARCALAR if i >= no * BEAT + 2), default=99)
    s = min((i - no * BEAT - 2 for *_, no in PARCALAR if i >= no * BEAT + 2), default=99)
    if s < 4: im = im.transform(im.size, Image.AFFINE, (1, 0, 0, 0, 1, -SHAKE[s]), Image.BICUBIC)
    return im.convert("RGB")
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
    "-c:v", "libx264", "-crf", "15", "-preset", "slow", "-pix_fmt", "yuv420p", str(OUT / "hook.mp4")], stdin=subprocess.PIPE)
for i in range(N_HOOK): enc.stdin.write(hook(i).tobytes())
enc.stdin.close(); enc.wait()
# 4) birleştir + referans ses (0,25 sn'den, vuruşlar 13 karelik ritme oturacak şekilde hafif hızlandırılmış)
lst = OUT / "liste.txt"
lst.write_text("file 'hook.mp4'\n" + "".join(f"file 'parca/{i:02d}.mp4'\n" for i in range(len(KESMELER))))
ff("-f", "concat", "-i", str(lst), "-c:v", "libx264", "-crf", "15", "-preset", "slow", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(OUT / "sessiz.mp4"))
dur = N / FPS
ff("-i", str(OUT / "sessiz.mp4"), "-ss", "0.25", "-i", REF, "-map", "0:v", "-map", "1:a",
   "-af", f"atempo=1.0154,afade=t=out:st={dur-0.35:.2f}:d=0.35", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", f"{dur:.3f}", str(OUT / "ferrari-yeni-yil.mp4"))
print("tamam", N, dur)
