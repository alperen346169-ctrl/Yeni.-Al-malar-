"""Mercedes tarzı 'PARA MUTLU ETMEZ AMA HAYALİNDEKİ iPHONE EDER' (10,1 sn, referansla aynı uzunluk).
Kullanım: python3 uret.py <klip_klasoru> <mercedes_referans_video> <cikti_klasoru>
Ritim referanstan: kesmeler 0,50 1,27 1,93 2,50 3,03 3,43 4,00 4,33 4,73 5,17 5,57 6,00 6,47 sn; satırlar kesmeyle aynı karede biner,
son satır harf harf yazılır (3,4-5,0), 6,43'te yazı kalkar. Son 3,6 sn: sinematik sabit plan (elde turuncu telefon),
ekran ortasında BİZİM TELEFONCU + altında BİZE WHATSAPP'TAN YAZ (aynı serif font), referanstaki gibi atan anatomik kalp."""
import sys, math, subprocess
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
D, REF, OUT = Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3]); OUT.mkdir(parents=True, exist_ok=True)
SERIF = str(Path(__file__).parent.parent / "PlayfairDisplay-Medium.ttf")
EMOJI = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"
W, H, FPS = 1080, 1920, 30
CUT = [0, 15, 38, 58, 75, 91, 103, 120, 130, 142, 155, 167, 180, 194]
N = 304
GRADE = ("eq=contrast=1.10:saturation=0.97:gamma=0.97,colorbalance=rs=0.02:bs=-0.025:rh=0.03:bh=-0.03,"
         "unsharp=5:5:0.6:5:5:0.0,vignette=a=PI/7")
CINE = ("eq=contrast=1.16:saturation=0.92:gamma=0.93,colorbalance=gs=0.012:rh=0.035:bh=-0.03,unsharp=5:5:0.6:5:5:0.0,"
        "split[a][b];[b]gblur=sigma=26,eq=brightness=-0.04[c];[a][c]blend=all_mode=screen:all_opacity=0.16,"
        "noise=alls=5:allf=t,vignette=a=PI/4.6")
P = [("21_idkmih.mov",0.4),("08_mdzq49.mov",2.0),("17_y8t9ug.mov",3.4),("09_ugoiv5.mov",2.0),("20_ahxdna.mov",1.0),
     ("10_5tclc3.mov",4.0),("10_5tclc3.mov",2.0),("11_q0tb80.mov",6.0),("08_mdzq49.mov",3.0),("01_12iiqy.mov",1.0),
     ("12_j8i9ih.mov",2.0),("21_idkmih.mov",3.0),("20_ahxdna.mov",8.0)]       # ağaçlı plan çıkarıldı; yazının tabelayla çakışmaması için temiz raf planı
SON = ("09_ugoiv5.mov", 3.0)
def ff(*a): subprocess.run(["ffmpeg","-v","error","-y",*a],check=True)
CODEC = ["-c:v","libx264","-crf","12","-preset","fast","-pix_fmt","yuv420p"]
(OUT/"p").mkdir(exist_ok=True); lst=[]
def shot(name, clip, t, n, grade):
    ff("-ss",str(t),"-i",str(D/clip),"-an","-vf",f"scale={W}:{H}:flags=lanczos,{grade},fps={FPS}","-frames:v",str(n),*CODEC,str(OUT/"p"/f"{name}.mp4")); lst.append(f"file 'p/{name}.mp4'")
for i,(c,t) in enumerate(P): shot(f"{i:02d}", c, t, CUT[i+1]-CUT[i], GRADE)
shot("99", SON[0], SON[1], N-CUT[-1], GRADE)
(OUT/"liste.txt").write_text("\n".join(lst)+"\n")
ff("-f","concat","-i",str(OUT/"liste.txt"),*CODEC[:2],"-crf","12","-preset","fast","-pix_fmt","yuv420p",str(OUT/"govde.mp4"))

SIZE, LH, Y0 = 96, 88, 170
F = ImageFont.truetype(SERIF, SIZE)
T1 = [("PARA",0,0),("MUTLU",16,0),("ETMEZ",38,0),("AMA",58,0),("HAYALİNDEKİ",75,0),("iPHONE",91,0),("EDER.",102,7)]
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

# ---- kapanış: ekran ortasında BİZİM TELEFONCU + altında WhatsApp satırı + atan anatomik kalp ----
def heart_img():
    ef = ImageFont.truetype(EMOJI, 109); im = Image.new("RGBA",(136,128),(0,0,0,0)); ImageDraw.Draw(im).text((0,0),"\U0001FAC0",font=ef,embedded_color=True)
    im = im.crop(im.getbbox()); s = 250/im.height
    return im.resize((int(im.width*s),250),Image.LANCZOS).filter(ImageFilter.UnsharpMask(2,60,2))
HEART = heart_img()
def atis(r):                       # çift vuruşlu kalp atışı, ~1 sn
    ph = (r % 32) / 32
    return 1 + 0.17*math.exp(-((ph-0.04)/0.07)**2) + 0.11*math.exp(-((ph-0.30)/0.07)**2)
FB = ImageFont.truetype(SERIF, 104); FS = ImageFont.truetype(SERIF, 66)
M1, M2 = "BİZİM TELEFONCU", "BİZE WHATSAPP'TAN YAZ"
def yaz_satir(L, Sg, m, f, cy, o, tr, renk=(250,246,238)):
    tw = f.getlength(m) + tr*len(m); x = (W-tw)/2; y = cy - f.size*0.62
    d, g = ImageDraw.Draw(L), ImageDraw.Draw(Sg)
    for j,ch in enumerate(m):
        xx = x + f.getlength(m[:j]) + j*tr
        g.text((xx+3,y+4),ch,font=f,fill=(0,0,0,int(200*o))); d.text((xx,y),ch,font=f,fill=(*renk,int(255*o)))
_rd = np.hypot((np.arange(W)[None,:]-W/2)/(W*0.62),(np.arange(H)[:,None]-H*0.5)/(H*0.36)); DIM = Image.fromarray(np.clip((1-_rd)*0.0+np.exp(-_rd**2*1.4)*90,0,255).astype(np.uint8),"L")
DIMI = Image.new("RGBA",(W,H),(0,0,0,255)); DIMI.putalpha(DIM)
def kapanis(r):
    L = Image.new("RGBA",(W,H),(0,0,0,0)); Sg = Image.new("RGBA",(W,H),(0,0,0,0))
    o1 = min(1.0, max(0,(r-14)/12)); o2 = min(1.0, max(0,(r-30)/12))
    if o1 > 0: yaz_satir(L, Sg, M1, FB, H*0.50 + (1-o1)*18, o1, 3)
    if o2 > 0: yaz_satir(L, Sg, M2, FS, H*0.50 + 112 + (1-o2)*14, o2, 3, (255,214,150))
    Sg = Sg.filter(ImageFilter.GaussianBlur(6))
    H_ = Image.new("RGBA",(W,H),(0,0,0,0)); u = r - 4
    if u >= 0:
        pop = min(1.0, u/6); s = atis(u)*(0.5+0.5*pop)*(1+0.12*(1-pop))
        hw, hh = int(HEART.width*s), int(HEART.height*s); h2 = HEART.resize((hw,hh),Image.LANCZOS)
        a = h2.getchannel("A").point(lambda v:int(v*min(1.0,u/4)))
        cx, cy = W//2, int(H*0.50 - 190)
        glow = Image.new("RGBA",(W,H),(0,0,0,0)); gl = Image.new("RGBA",h2.size,(255,40,50,255)); gl.putalpha(a.point(lambda v:int(v*0.6)))
        glow.paste(gl,(cx-hw//2,cy-hh//2),gl); glow = glow.filter(ImageFilter.GaussianBlur(26)); H_.alpha_composite(glow)
        h2.putalpha(a); H_.paste(h2,(cx-hw//2,cy-hh//2),h2)
    return Sg, L, H_

dec = subprocess.Popen(["ffmpeg","-v","error","-i",str(OUT/"govde.mp4"),"-f","rawvideo","-pix_fmt","rgb24","-"],stdout=subprocess.PIPE)
enc = subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-",*CODEC[:2],"-crf","13","-preset","slow","-pix_fmt","yuv420p","-movflags","+faststart",str(OUT/"yazili.mp4")],stdin=subprocess.PIPE)
FS_ = W*H*3; i = 0; NS = N - CUT[-1]
while True:
    buf = dec.stdout.read(FS_)
    if len(buf) < FS_: break
    im = Image.frombytes("RGB",(W,H),buf)
    if i >= CUT[-1]:                                                     # yavaş sinematik yaklaşma
        pass
    im = im.convert("RGBA")
    if i < KALK + 8: im.alpha_composite(GR)
    if i < CUT[-1]:
        s, l = siir(i); im.alpha_composite(s); im.alpha_composite(l)
    else:
        r = i - CUT[-1]
        if r < 4: s1, l1 = siir(i); im.alpha_composite(s1); im.alpha_composite(l1)
        d_ = DIMI.copy(); d_.putalpha(d_.getchannel("A").point(lambda v:int(v*min(1.0,r/10)))); im.alpha_composite(d_)
        s, l, hh = kapanis(r); im.alpha_composite(s); im.alpha_composite(l)
    enc.stdin.write(im.convert("RGB").tobytes()); i += 1
enc.stdin.close(); enc.wait(); dec.wait()
dur = N/FPS
ff("-i",REF,"-i",str(OUT/"yazili.mp4"),"-map","1:v","-map","0:a","-c:v","copy","-c:a","aac","-b:a","192k","-af",f"afade=t=out:st={dur-0.4:.2f}:d=0.4","-t",f"{dur:.3f}",str(OUT/"mercedes-hayalindeki-iphone.mp4"))
print("tamam", i, dur)
