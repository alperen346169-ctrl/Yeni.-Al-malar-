"""Mercedes tarzı 'PARA MUTLU ETMEZ AMA HAYALİNDEKİ iPHONE EDER' (10,1 sn, referansla aynı uzunluk).
Kullanım: python3 uret.py <klip_klasoru> <mercedes_referans_video> <cikti_klasoru>
Ritim referanstan: kesmeler 0,50 1,27 1,93 2,50 3,03 3,43 4,00 4,33 4,73 5,17 5,57 6,00 6,47 sn; satırlar kesmeyle aynı karede biner,
son satır harf harf yazılır (3,4-5,0), 6,43'te yazı kalkar. Son 3,6 sn: Ferrari projesindeki gibi çapraz dükkân planı + Anton kapanış + WhatsApp butonu."""
import sys, math, subprocess
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
D, REF, OUT = Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3]); OUT.mkdir(parents=True, exist_ok=True)
K = Path(__file__).parent.parent
SERIF, ANTON = str(K / "PlayfairDisplay-Medium.ttf"), str(K / "Anton-Regular.ttf")
W, H, FPS = 1080, 1920, 30
CUT = [0, 15, 38, 58, 75, 91, 103, 120, 130, 142, 155, 167, 180, 194]
N = 304                                                              # 10,13 sn = referans uzunluğu
GRADE = ("eq=contrast=1.10:saturation=0.97:gamma=0.97,colorbalance=rs=0.02:bs=-0.025:rh=0.03:bh=-0.03,"
         "unsharp=5:5:0.6:5:5:0.0,vignette=a=PI/7")
P = [("21_idkmih.mov",0.4),("08_mdzq49.mov",2.0),("17_y8t9ug.mov",3.4),("09_ugoiv5.mov",2.0),("20_ahxdna.mov",1.0),
     ("10_5tclc3.mov",4.0),                                           # siyah telefon kutusu (iPhone tabela planının yerine)
     ("10_5tclc3.mov",2.0),("11_q0tb80.mov",6.0),("08_mdzq49.mov",3.0),("01_12iiqy.mov",1.0),("12_j8i9ih.mov",2.0),
     ("21_idkmih.mov",3.0),("17_y8t9ug.mov",5.0)]
SON = ("16_q993ad.mov", 3.7, 0.55)                                   # çapraz dükkân planı, yavaşlatılmış; tabela + Apple logosu kadrajda
def ff(*a): subprocess.run(["ffmpeg","-v","error","-y",*a],check=True)
CODEC = ["-c:v","libx264","-crf","12","-preset","fast","-pix_fmt","yuv420p"]
(OUT/"p").mkdir(exist_ok=True); lst=[]
def shot(name, clip, t, n, hiz=1.0):
    vf = f"scale={W}:{H}:flags=lanczos," + (f"setpts=PTS/{hiz},minterpolate=fps={FPS}:mi_mode=mci:mc_mode=aobmc:vsbmc=1," if hiz!=1.0 else "") + f"{GRADE},fps={FPS}"
    ff("-ss",str(t),"-i",str(D/clip),"-an","-vf",vf,"-frames:v",str(n),*CODEC,str(OUT/"p"/f"{name}.mp4")); lst.append(f"file 'p/{name}.mp4'")
for i,(c,t) in enumerate(P): shot(f"{i:02d}", c, t, CUT[i+1]-CUT[i])
shot("99", *SON[:2], N-CUT[-1], SON[2])
(OUT/"liste.txt").write_text("\n".join(lst)+"\n")
ff("-f","concat","-i",str(OUT/"liste.txt"),*CODEC[:2],"-crf","12","-preset","fast","-pix_fmt","yuv420p",str(OUT/"govde.mp4"))

# ---- şiir: serif, üstte biriken blok (büyütüldü) ----
SIZE, LH, Y0 = 96, 88, 170
F = ImageFont.truetype(SERIF, SIZE)
T1 = [("PARA",0,0),("MUTLU",16,0),("ETMEZ",38,0),("AMA",58,0),("HAYALİNDEKİ",75,0),("iPHONE",91,0),("EDER.",102,7)]   # son satır 7 kare/harf
KALK = 193
_g = np.linspace(120, 0, int(H*0.46)); GR = Image.new("RGBA",(W,H),(0,0,0,0))
GR.paste(Image.new("RGBA",(W,int(H*0.46)),(0,0,0,255)), mask=Image.fromarray(np.broadcast_to(_g[:,None],(len(_g),W)).astype(np.uint8),"L"))
def siir(k):
    L = Image.new("RGBA",(W,H),(0,0,0,0)); Sg = Image.new("RGBA",(W,H),(0,0,0,0)); d, g = ImageDraw.Draw(L), ImageDraw.Draw(Sg)
    op = 1.0 if k < KALK else max(0.0, 1 - (k-KALK)/6)
    for i,(m,f0,tip) in enumerate(T1):
        if k < f0: continue
        n = len(m) if not tip else min(len(m), 1 + (k-f0)//tip)
        x = (W - F.getlength(m) - 1.5*len(m)) / 2; y = Y0 + i*LH
        for j in range(n):
            xx = x + F.getlength(m[:j]) + j*1.5
            g.text((xx+3,y+4),m[j],font=F,fill=(0,0,0,180)); d.text((xx,y),m[j],font=F,fill=(250,246,238,255))
    Sg = Sg.filter(ImageFilter.GaussianBlur(6))
    if op < 1:
        L.putalpha(L.getchannel("A").point(lambda v:int(v*op))); Sg.putalpha(Sg.getchannel("A").point(lambda v:int(v*op)))
    return Sg, L

# ---- kapanış: Ferrari projesindeki gibi Anton harf düşüşü + WhatsApp butonu ----
BEAT = 13; SATIR = {0:("YILBAŞI HEDİYESİ",(255,214,0),0.70),1:("BİZİM",(255,255,255),0.74),2:("TELEFONCU",(255,255,255),0.74)}
PARC = [(0,0,7,1),(0,8,16,2),(1,0,5,3),(2,0,9,4)]                          # (satır, a, b, vuruş)
DROP=[-70,-26,8,-3,0]; SHAKE=[0,7,-4,2]
sz = {}
for k,(t,c,fr) in SATIR.items():
    s=700
    while ImageFont.truetype(ANTON,s).getlength(t) > W*fr: s -= 2
    sz[k]=s
sz[1]=sz[2]=min(sz[1],sz[2])
TOP = H*0.352; YL=[TOP]
for k in range(2): YL.append(YL[-1]+sz[k]*1.12)
_y = np.arange(H)[:,None]; _m = np.exp(-(((_y-H*0.52)/(H*0.22))**2))*185
BANT = Image.new("RGBA",(W,H),(0,0,0,0)); BANT.paste(Image.new("RGBA",(W,H),(0,0,0,255)),mask=Image.fromarray(np.broadcast_to(_m,(H,W)).astype(np.uint8),"L"))
def kapanis(r):
    L = Image.new("RGBA",(W,H),(0,0,0,0)); Sg = Image.new("RGBA",(W,H),(0,0,0,0)); d, g = ImageDraw.Draw(L), ImageDraw.Draw(Sg)
    for (k,a,b,no) in PARC:
        kk = r - no*BEAT
        if kk < 0: continue
        dy = DROP[kk] if kk < len(DROP) else 0
        t_,c,fr = SATIR[k]; f = ImageFont.truetype(ANTON,sz[k]); X=(W-f.getlength(t_))/2; sw=max(1,int(sz[k]*0.018))
        for j in range(a,min(b,len(t_))):
            if t_[j]==" ": continue
            x = X+f.getlength(t_[:j]); y = YL[k]+dy
            g.text((x+5,y+7),t_[j],font=f,fill=(0,0,0,170),stroke_width=sw); d.text((x,y),t_[j],font=f,fill=c,stroke_width=sw,stroke_fill=c)
    ysub = YL[2] + sz[2]*1.16
    if r >= 5*BEAT:      # küçük konum satırı
        f = ImageFont.truetype(ANTON, 54); m = "PENDİK · TUZLA"; x = (W-f.getlength(m)-4*len(m))/2
        for j,ch in enumerate(m):
            xx = x + f.getlength(m[:j]) + j*4
            g.text((xx+3,ysub+4),ch,font=f,fill=(0,0,0,200)); d.text((xx,ysub),ch,font=f,fill=(255,255,255,255))
    return Sg.filter(ImageFilter.GaussianBlur(9)), L, ysub + 54*1.25

# WhatsApp butonu (yeşil hap, sohbet balonu simgesi, parıltı geçişi, nabız halkaları)
PW_, PH_ = 840, 138
def pill_img():
    S = 2; im = Image.new("RGBA",(PW_*S,PH_*S),(0,0,0,0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0,0,PW_*S-1,PH_*S-1],radius=PH_*S//2,fill=(37,211,102,255))
    d.rounded_rectangle([6*S,6*S,PW_*S-7*S,PH_*S//2],radius=PH_*S//2-6*S,fill=(255,255,255,38))          # üst yansıma
    cx, cy, R = 92*S, PH_*S//2, 40*S                                                                      # balon simgesi
    d.ellipse([cx-R,cy-R,cx+R,cy+R],fill=(255,255,255,255)); d.polygon([(cx-R*0.55,cy+R*0.62),(cx-R*1.12,cy+R*1.18),(cx+R*0.05,cy+R*0.92)],fill=(255,255,255,255))
    for q in (-1,0,1): d.ellipse([cx+q*15*S-6*S,cy-6*S,cx+q*15*S+6*S,cy+6*S],fill=(37,211,102,255))
    f = ImageFont.truetype(ANTON, 70*S); m = "WHATSAPP'TAN YAZ"; tw = f.getlength(m)
    d.text((152*S + (PW_*S-152*S-30*S-tw)/2, PH_*S//2 - 44*S), m, font=f, fill=(255,255,255,255))
    return im.resize((PW_,PH_),Image.LANCZOS)
PILL = pill_img(); MASK = PILL.getchannel("A")
def buton(r, ycent):
    """r: kapanış karesi (0'dan). Belirme 78'de, 6 karede taşarak oturur; sonra hafif nabız, halkalar, tek parıltı."""
    L = Image.new("RGBA",(W,H),(0,0,0,0)); t0 = 78
    if r < t0: return L
    u = r - t0
    sc = (0.55 + 0.6*min(1,u/4)) if u < 4 else (1.15 - 0.15*min(1,(u-4)/4)) if u < 8 else 1 + 0.022*math.sin((u-8)/4.0)
    cx, cy = W//2, int(ycent + PH_/2)
    for q in range(3):                                                    # nabız halkaları
        a = (u - 10 - q*10) % 34 if u >= 10 else None
        if a is None: continue
        pr = a/34; rw = int(PW_*(1+0.12*pr)); rh = int(PH_*(1+0.5*pr))
        ring = Image.new("RGBA",(W,H),(0,0,0,0)); ImageDraw.Draw(ring).rounded_rectangle([cx-rw//2,cy-rh//2,cx+rw//2,cy+rh//2],radius=rh//2,outline=(37,211,102,int(190*(1-pr))),width=6)
        L.alpha_composite(ring)
    pw, ph = int(PW_*sc), int(PH_*sc); p = PILL.copy()
    if 14 <= u <= 30:                                                     # parıltı geçişi (bir kez)
        sh = Image.new("RGBA",(PW_,PH_),(0,0,0,0)); x = int(-200 + (u-14)/16*(PW_+400)); sd = ImageDraw.Draw(sh)
        sd.polygon([(x,0),(x+90,0),(x+30,PH_),(x-60,PH_)],fill=(255,255,255,120)); sh.putalpha(Image.fromarray(np.minimum(np.array(sh.getchannel("A")),np.array(MASK))))
        p.alpha_composite(sh)
    p = p.resize((pw,ph),Image.LANCZOS)
    gl = Image.new("RGBA",(W,H),(0,0,0,0)); gl.paste((37,211,102,110),(cx-pw//2-14,cy-ph//2+14),p.getchannel("A").filter(ImageFilter.GaussianBlur(6)).resize(p.size))
    L.alpha_composite(gl.filter(ImageFilter.GaussianBlur(14))); L.paste(p,(cx-pw//2,cy-ph//2),p)
    return L

dec = subprocess.Popen(["ffmpeg","-v","error","-i",str(OUT/"govde.mp4"),"-f","rawvideo","-pix_fmt","rgb24","-"],stdout=subprocess.PIPE)
enc = subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-",*CODEC[:2],"-crf","13","-preset","slow","-pix_fmt","yuv420p","-movflags","+faststart",str(OUT/"yazili.mp4")],stdin=subprocess.PIPE)
FS = W*H*3; i = 0; NS = N - CUT[-1]
while True:
    buf = dec.stdout.read(FS)
    if len(buf) < FS: break
    im = Image.frombytes("RGB",(W,H),buf)
    if i >= CUT[-1]:                                                     # kapanış: çok hafif yakınlaşma, tepe sabit
        r = i - CUT[-1]; z = 1 + 0.035*(r/(NS-1)); im = im.transform(im.size,Image.AFFINE,(1/z,0,W/2*(1-1/z),0,1/z,0),Image.BICUBIC)
    im = im.convert("RGBA")
    if i < KALK + 8: im.alpha_composite(GR)
    if i < CUT[-1]:
        s, l = siir(i); im.alpha_composite(s); im.alpha_composite(l)
    else:
        r = i - CUT[-1]; o = min(1.0, r/8); b = BANT.copy(); b.putalpha(b.getchannel("A").point(lambda v:int(v*o))); im.alpha_composite(b)
        s, l, yb = kapanis(r)
        s2, l2 = (None, None)
        if r < 4:                                                         # kapanış girerken şiir hâlâ sönüyor
            s1, l1 = siir(i); im.alpha_composite(s1); im.alpha_composite(l1)
        im.alpha_composite(s); im.alpha_composite(l)
        im.alpha_composite(buton(r, yb + 16))
        sh = min((r-no*BEAT-2 for *_,no in PARC if r >= no*BEAT+2),default=99)
        if sh < 4: im = im.transform(im.size,Image.AFFINE,(1,0,0,0,1,-SHAKE[sh]),Image.BICUBIC)
    enc.stdin.write(im.convert("RGB").tobytes()); i += 1
enc.stdin.close(); enc.wait(); dec.wait()
dur = N/FPS
ff("-i",REF,"-i",str(OUT/"yazili.mp4"),"-map","1:v","-map","0:a","-c:v","copy","-c:a","aac","-b:a","192k","-af",f"afade=t=out:st={dur-0.4:.2f}:d=0.4","-t",f"{dur:.3f}",str(OUT/"mercedes-hayalindeki-iphone.mp4"))
print("tamam", i, dur)
