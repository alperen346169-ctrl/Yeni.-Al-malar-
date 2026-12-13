"""Mercedes tarzı 'PARA MUTLU ETMEZ AMA HAYALİNDEKİ iPHONE EDER' (19,4 sn = iki perde).
Kullanım: python3 uret.py <klip_klasoru> <mercedes_referans_video> <cikti_klasoru>
Ritim referanstan: kesmeler 0,50 1,27 1,93 2,50 3,03 3,43 4,00 4,33 4,73 5,17 5,57 6,00 6,47 sn; satırlar kesmeyle aynı karede biner,
son satır harf harf yazılır (3,4-5,0), 6,43'te yazı kalkar, sonra sabit plan. Referans ses iki kez çalınır (perde 2 için baştan)."""
import sys, subprocess
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
D, REF, OUT = Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3]); OUT.mkdir(parents=True, exist_ok=True)
FONT = str(Path(__file__).parent.parent / "PlayfairDisplay-Medium.ttf")
W, H, FPS = 1080, 1920, 30
CUT = [0, 15, 38, 58, 75, 91, 103, 120, 130, 142, 155, 167, 180, 194]       # referans kesme kareleri
A1, A2 = 304, 278                                                          # perde uzunlukları (kare); toplam 582 = 19,4 sn
GRADE = ("eq=contrast=1.10:saturation=0.97:gamma=0.97,colorbalance=rs=0.02:bs=-0.025:rh=0.03:bh=-0.03,"
         "unsharp=5:5:0.6:5:5:0.0,vignette=a=PI/7")
P1 = [("21_idkmih.mov",0.4),("08_mdzq49.mov",2.0),("17_y8t9ug.mov",3.4),("09_ugoiv5.mov",2.0),("20_ahxdna.mov",1.0),("04_ydua9i.mov",1.5),
      ("10_5tclc3.mov",2.0),("11_q0tb80.mov",6.0),("08_mdzq49.mov",3.0),("01_12iiqy.mov",1.0),("12_j8i9ih.mov",2.0),("21_idkmih.mov",3.0),
      ("17_y8t9ug.mov",5.0)]
S1 = ("09_ugoiv5.mov", 3.0, 1.0)            # sabit plan (klip, başlangıç, hız)
P2 = [("16_q993ad.mov",4.6),("03_xa15wi.mov",2.25),("05_cr3yzr.mov",0.3),("13_tisnyp.mov",2.0),("07_7o4b2i.mov",1.5),("09_ugoiv5.mov",5.0),
      ("10_5tclc3.mov",4.0),("20_ahxdna.mov",6.0),("11_q0tb80.mov",2.0),("02_spxop0.mov",2.3),("19_lt3tgh.mov",3.0),("01_12iiqy.mov",3.0),
      ("12_j8i9ih.mov",4.0)]
S2 = ("16_q993ad.mov", 3.7, 0.65)           # çapraz dükkân planı, yavaşlatılmış; tabela ve Apple logosu kadrajda
def ff(*a): subprocess.run(["ffmpeg","-v","error","-y",*a],check=True)
CODEC = ["-c:v","libx264","-crf","12","-preset","fast","-pix_fmt","yuv420p"]
(OUT/"p").mkdir(exist_ok=True); lst=[]
def shot(name, clip, t, n, hiz=1.0):
    vf = f"scale={W}:{H}:flags=lanczos," + (f"setpts=PTS/{hiz},minterpolate=fps={FPS}:mi_mode=mci:mc_mode=aobmc:vsbmc=1," if hiz!=1.0 else "") + f"{GRADE},fps={FPS}"
    ff("-ss",str(t),"-i",str(D/clip),"-an","-vf",vf,"-frames:v",str(n),*CODEC,str(OUT/"p"/f"{name}.mp4")); lst.append(f"file 'p/{name}.mp4'")
for perde,(P,S,total) in enumerate([(P1,S1,A1),(P2,S2,A2)]):
    for i,(c,t) in enumerate(P): shot(f"{perde}{i:02d}", c, t, CUT[i+1]-CUT[i])
    shot(f"{perde}99", S[0], S[1], total-CUT[-1], S[2])
(OUT/"liste.txt").write_text("\n".join(lst)+"\n")
ff("-f","concat","-i",str(OUT/"liste.txt"),*CODEC[:2],"-crf","12","-preset","fast","-pix_fmt","yuv420p",str(OUT/"govde.mp4"))

# ---- yazı: serif, üstte biriken blok ----
SIZE, LH = 80, 74
F = ImageFont.truetype(FONT, SIZE)
def satir_xy(i, metin, n=None): 
    m = metin if n is None else metin[:n]
    return (W - F.getlength(metin)) / 2, 150 + i * LH, m
# (satır, metin, giriş karesi, yazma: karakter başına kare ya da 0)
T1 = [("PARA",0,0),("MUTLU",16,0),("ETMEZ",38,0),("AMA",58,0),("HAYALİNDEKİ",75,0),("iPHONE",91,0),("EDER.",102,6)]   # son satır harf harf: 6 kare/harf
T2 = [("YENİ YILDA",0,0),("HAYALİNDEKİ",16,0),("iPHONE",38,0),("BİZİM",58,0),("TELEFONCU'DA",75,0),("SENİ BEKLİYOR.",102,3)]
KALK = 193                                                                       # 6,43 sn: yazı kalkar
SON = {1: [("BİZİM TELEFONCU", 40)],                                           # perde 1 kapanış (küçük imza)
       2: [("PENDİK · TUZLA", 40), ("WHATSAPP'TAN YAZ", 62)]}
_g = np.linspace(110, 0, int(H*0.42)); GR = Image.new("RGBA",(W,H),(0,0,0,0))
GR.paste(Image.new("RGBA",(W,int(H*0.42)),(0,0,0,255)), mask=Image.fromarray(np.broadcast_to(_g[:,None],(len(_g),W)).astype(np.uint8),"L"))
def katman(T, k, perde):
    L = Image.new("RGBA",(W,H),(0,0,0,0)); Sg = Image.new("RGBA",(W,H),(0,0,0,0)); d, g = ImageDraw.Draw(L), ImageDraw.Draw(Sg)
    op = 1.0
    if k >= KALK: op = max(0.0, 1 - (k-KALK)/6)
    for i,(m,f0,tip) in enumerate(T):
        if k < f0: continue
        n = len(m) if not tip else min(len(m), 1 + (k-f0)//tip)
        x = (W - F.getlength(m)) / 2; y = 170 + i*LH
        if tip: x = (W - F.getlength(m)) / 2
        for j in range(n):
            xx = x + F.getlength(m[:j]) + j*1.5
            g.text((xx+2,y+3),m[j],font=F,fill=(0,0,0,170)); d.text((xx,y),m[j],font=F,fill=(250,246,238,255))
    L2 = Image.new("RGBA",(W,H),(0,0,0,0)); d2 = ImageDraw.Draw(L2)
    if k >= 230:   # kapanış imzası: yavaşça belirir
        o2 = min(1.0, (k-230)/18); f2 = ImageFont.truetype(FONT, 54)
        for q,(m,_) in enumerate(SON[perde]):
            y = H*0.72 + q*84; x = (W - f2.getlength(m) - 2*len(m)) / 2
            for j,ch in enumerate(m):
                xx = x + f2.getlength(m[:j]) + j*2
                g.text((xx+3,y+4),ch,font=f2,fill=(0,0,0,int(230*o2))); d2.text((xx,y),ch,font=f2,fill=(250,246,238,int(255*o2)))
    Sg = Sg.filter(ImageFilter.GaussianBlur(6))
    if op < 1: 
        a = L.getchannel("A"); L.putalpha(a.point(lambda v:int(v*op)))
    L.alpha_composite(L2)
    return Sg, L
_g2 = np.linspace(0, 150, int(H*0.38)); GR2 = Image.new("RGBA",(W,H),(0,0,0,0))
GR2.paste(Image.new("RGBA",(W,int(H*0.38)),(0,0,0,255)), (0,H-int(H*0.38)), mask=Image.fromarray(np.broadcast_to(_g2[:,None],(len(_g2),W)).astype(np.uint8),"L"))
dec = subprocess.Popen(["ffmpeg","-v","error","-i",str(OUT/"govde.mp4"),"-f","rawvideo","-pix_fmt","rgb24","-"],stdout=subprocess.PIPE)
enc = subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-",*CODEC[:2],"-crf","13","-preset","slow","-pix_fmt","yuv420p","-movflags","+faststart",str(OUT/"yazili.mp4")],stdin=subprocess.PIPE)
FS = W*H*3; i = 0
while True:
    buf = dec.stdout.read(FS)
    if len(buf) < FS: break
    im = Image.frombytes("RGB",(W,H),buf).convert("RGBA")
    perde, k = (1, i) if i < A1 else (2, i - A1)
    T = T1 if perde == 1 else T2
    if k < KALK + 8:
        im.alpha_composite(GR)
    if k >= 226:
        o3 = min(1.0, (k-226)/18); g2 = GR2.copy(); g2.putalpha(g2.getchannel('A').point(lambda v:int(v*o3))); im.alpha_composite(g2)
    s, l = katman(T, k, perde); im.alpha_composite(s); im.alpha_composite(l)
    enc.stdin.write(im.convert("RGB").tobytes()); i += 1
enc.stdin.close(); enc.wait(); dec.wait()
# ---- ses: referans iki kez; 0,25 sn çapraz geçiş ----
dur = (A1+A2)/FPS
af = (f"[0:a]asplit=2[s1][s2];[s1]atrim=0:{A1/FPS:.3f},asetpts=PTS-STARTPTS,afade=t=out:st={A1/FPS-0.12:.3f}:d=0.12[a];"
      f"[s2]atrim=0:{dur-A1/FPS:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.12[b];[a][b]concat=n=2:v=0:a=1,afade=t=out:st={dur-0.5:.2f}:d=0.5[o]")
ff("-i",REF,"-i",str(OUT/"yazili.mp4"),"-filter_complex",af,"-map","1:v","-map","[o]","-c:v","copy","-c:a","aac","-b:a","192k","-t",f"{dur:.3f}",str(OUT/"mercedes-hayalindeki-iphone.mp4"))
print("tamam", i, dur)
