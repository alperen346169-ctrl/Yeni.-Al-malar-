"""Ferrari tarzı uzun sürüm (19,4 sn). Kullanım: python3 uret19.py <klip_klasoru> <referans_video> <cikti_klasoru>
Yapı: hook 131 kare (YENİ YILDA BİZİM TELEFONCU) -> 27 vuruşluk kesme akışı (13 kare = 1 vuruş) -> 100 karelik kapanış (YILBAŞI HEDİYESİ / BİZİM TELEFONCU / WhatsApp)."""
import sys, subprocess, os
SON = os.environ.get('SADECE_SON')=="1"
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
sys.path.insert(0, str(Path(__file__).parent))
from plan import FPS, W, H, BEAT, PARCALAR as HP, SATIR as HS, HOOK_BG
D, REF, OUT = Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3]); OUT.mkdir(parents=True, exist_ok=True)
ANTON = str(Path(__file__).parent.parent / "Anton-Regular.ttf")
N_HOOK, N_END = 131, 100
# (klip, başlangıç sn, vuruş sayısı)
AKIS = [("16_q993ad.mov",4.6,2),("17_y8t9ug.mov",3.4,1),("08_mdzq49.mov",2.0,2),("20_ahxdna.mov",1.0,1),("10_5tclc3.mov",2.0,1),
        ("09_ugoiv5.mov",2.0,2),("11_q0tb80.mov",6.0,1),("04_ydua9i.mov",1.5,1),
        ("05_cr3yzr.mov",0.3,2),("13_tisnyp.mov",2.0,1),("07_7o4b2i.mov",1.5,1),
        ("02_spxop0.mov",2.3,2),("03_xa15wi.mov",2.25,3),("12_j8i9ih.mov",2.0,1),
        ("21_idkmih.mov",2.5,1),("19_lt3tgh.mov",3.0,1),("11_q0tb80.mov",2.0,1),("18_2jbri7.mov",1.0,2),
        ("09_ugoiv5.mov",5.0,1)]
# altyazılar: (AKIS indeksi, kaç vuruş sürsün, [(metin, renk, boy)]) ; yalnız ekranda doğrulanan bilgiler
KAPANIS_BG = ("16_q993ad.mov", 3.7)   # hafif çapraz dükkân planı; %65 hıza yavaşlatılır, tabela ve Apple logosu kadrajda kalır
tot = sum(a[2] for a in AKIS); assert tot == 27, tot
N = N_HOOK + BEAT * tot + N_END
KP = [(0,"YILBAŞI",0,7,0),(0,"HEDİYESİ",8,16,1),(1,"BİZİM",0,5,2),(2,"TELEFONCU",0,9,3),(3,"BİZİ ARA",0,8,4),(4,"0216 375 82 82",0,14,5)]
KS = {0:("YILBAŞI HEDİYESİ",(255,214,0),0.53),1:("BİZİM",(255,255,255),0.60),2:("TELEFONCU",(255,255,255),0.60),3:("BİZİ ARA",(255,214,0),0.34),4:("0216 375 82 82",(255,255,255),0.57)}
GRADE = "eq=contrast=1.07:saturation=1.10,unsharp=5:5:0.7:5:5:0.0"
def ff(*a): subprocess.run(["ffmpeg","-v","error","-y",*a],check=True)
CODEC = ["-c:v","libx264","-crf","12","-preset","fast","-pix_fmt","yuv420p"]
parca = OUT/"parca"; parca.mkdir(exist_ok=True)
for i,(c,t,n) in enumerate([] if SON else AKIS):
    ff("-ss",str(t),"-i",str(D/c),"-an","-vf",f"scale={W}:{H}:flags=lanczos,{GRADE},fps={FPS}","-frames:v",str(BEAT*n),*CODEC,str(parca/f"{i:02d}.mp4"))
BW,BH = int(W*1.12),int(H*1.12)
def bgframes(name,clip,t,n,bw=None,bh=None,hiz=1.0):
    bw,bh = bw or BW, bh or BH
    d = OUT/name; d.mkdir(exist_ok=True)
    if hiz == 1.0: vf = f"scale={bw}:{bh}:flags=lanczos,{GRADE},fps={FPS}"
    else: vf = f"scale={bw}:{bh}:flags=lanczos,setpts=PTS/{hiz},minterpolate=fps={FPS}:mi_mode=mci:mc_mode=aobmc:vsbmc=1,{GRADE}"
    ff("-ss",str(t),"-i",str(D/clip),"-an","-vf",vf,"-frames:v",str(n),str(d/"%04d.png")); return d, len(list(d.glob("*.png")))
_y = np.arange(H)[:,None]
def bant(yc,sg,g): 
    m = np.exp(-(((_y-yc)/sg)**2))*g; B = Image.new("RGBA",(W,H),(0,0,0,0)); B.paste(Image.new("RGBA",(W,H),(0,0,0,255)),mask=Image.fromarray(np.broadcast_to(m,(H,W)).astype(np.uint8),"L")); return B
DROP=[-70,-26,8,-3,0]; SHAKE=[0,7,-4,2]
def blok(satir, parca_, n, dir_, nbg, anim_bant, top, bw=None, bh=None, s0=1.12, zmax=0.10, ust=False):
    bw,bh = bw or BW, bh or BH
    sizes={}
    for k,(t,c,fr) in satir.items():
        s=700
        while ImageFont.truetype(ANTON,s).getlength(t)>W*fr: s-=2
        sizes[k]=s
    sizes[1]=sizes[2]=min(sizes[1],sizes[2])
    YL=[H*top]
    for k in range(max(satir)+1): YL.append(YL[-1]+sizes[k]*1.12)
    def kare(i):
        t=i/(n-1); z=1+zmax*(t*t*(3-2*t)); w,h=bw/s0/z,bh/s0/z
        bg=Image.open(dir_/f"{min(i+1,nbg):04d}.png").convert("RGB"); x0,y0=(bw-w)/2,(0 if ust else (bh-h)/2)
        im=bg.resize((W,H),Image.LANCZOS,box=(x0,y0,x0+w,y0+h)).convert("RGBA"); im.alpha_composite(anim_bant)
        kat=Image.new("RGBA",(W,H),(0,0,0,0)); g=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(kat); dg=ImageDraw.Draw(g)
        for (k,txt,a,b,no) in parca_:
            kk=i-no*BEAT
            if kk<0: continue
            dy=DROP[kk] if kk<len(DROP) else 0
            t_,c,fr=satir[k]; f=ImageFont.truetype(ANTON,sizes[k]); X=(W-f.getlength(t_))/2; sw=max(1,int(sizes[k]*0.018))
            for j in range(a,min(b,len(t_))):
                if t_[j]==" ": continue
                x=X+f.getlength(t_[:j]); y=YL[k]+dy
                dg.text((x+5,y+7),t_[j],font=f,fill=(0,0,0,170),stroke_width=sw); d.text((x,y),t_[j],font=f,fill=c,stroke_width=sw,stroke_fill=c)
        im.alpha_composite(g.filter(ImageFilter.GaussianBlur(9))); im.alpha_composite(kat)
        s=min((i-no*BEAT-2 for *_,no in parca_ if i>=no*BEAT+2),default=99)
        if s<4: im=im.transform(im.size,Image.AFFINE,(1,0,0,0,1,-SHAKE[s]),Image.BICUBIC)
        return im.convert("RGB")
    return kare
def yaz(kare,n,dosya):
    e=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-",*CODEC[:2],"-crf","14","-preset","slow","-pix_fmt","yuv420p",str(OUT/dosya)],stdin=subprocess.PIPE)
    for i in range(n): e.stdin.write(kare(i).tobytes())
    e.stdin.close(); e.wait()
if not SON:
    d,nb = bgframes("hookbg",HOOK_BG[0],HOOK_BG[1],N_HOOK)
    yaz(blok(HS,HP,N_HOOK,d,nb,bant(H*0.43,H*0.2,150),0.25),N_HOOK,"hook.mp4")
d,nb = bgframes("endbg",KAPANIS_BG[0],KAPANIS_BG[1],N_END,W,H,0.65)
yaz(blok(KS,KP,N_END,d,nb,bant(H*0.47,H*0.16,115),0.285,W,H,1.0,0.035,True),N_END,"kapanis.mp4")
(OUT/"liste.txt").write_text("file 'hook.mp4'\n"+"".join(f"file 'parca/{i:02d}.mp4'\n" for i in range(len(AKIS)))+"file 'kapanis.mp4'\n")
ff("-f","concat","-i",str(OUT/"liste.txt"),*CODEC[:2],"-crf","14","-preset","slow","-pix_fmt","yuv420p","-movflags","+faststart",str(OUT/"sessiz.mp4"))

# ---- altyazı geçişi (az dikkat çeken alt bilgi yazıları) ----
SARI=(255,214,0); BEYAZ=(255,255,255)
ALT = [  # (AKIS idx başlangıç, vuruş süresi, [(metin, renk, boy)])
  (1,1,[("SINCE 2009",BEYAZ,64)]),
  (4,1,[("RENK SEÇENEKLERİ",BEYAZ,64)]),
  (8,4,[("İKİNCİ EL MODELLER",SARI,46)]),
  (8,2,[("iPHONE 16 PRO MAX",BEYAZ,74)]),
  (9,1,[("iPHONE 17",BEYAZ,74)]),
  (11,2,[("GÜVENİLİR ALIŞVERİŞ",BEYAZ,64)]),
  (15,1,[("AKSESUAR DUVARI",BEYAZ,64)]),
]
# AKIS indeksinden başlangıç karesi
bas=[]; k=N_HOOK
for (_,_,n) in AKIS: bas.append(k); k+=BEAT*n
def alt_katman(satirlar, a, nfr):
    """a: pencerede kaçıncı kare. Girişte 6 karede yukarı süzülür, çıkışta 5 karede solar."""
    gir=min(1,(a+1)/6); cik=min(1,(nfr-a)/5); op=max(0,min(gir,cik)); dy=int((1-gir)**2*26)
    return op,dy
def yaz_alt(im, satirlar, op, dy, y0):
    L=Image.new("RGBA",(W,H),(0,0,0,0)); Gl=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(L); g=ImageDraw.Draw(Gl)
    y=y0+dy; x=72
    for metin,renk,boy in satirlar:
        f=ImageFont.truetype(ANTON,boy); 
        d.rectangle([x-26,y+6,x-18,y+boy*1.05],fill=SARI)          # sarı ince işaret çubuğu
        gx=x
        for ch in metin:
            g.text((gx+3,y+4),ch,font=f,fill=(0,0,0,200)); d.text((gx,y),ch,font=f,fill=renk); gx+=f.getlength(ch)+3
        y+=int(boy*1.15)
    Gl=Gl.filter(ImageFilter.GaussianBlur(6))
    a=L.getchannel("A").point(lambda v:int(v*op)); L.putalpha(a); Gl.putalpha(Gl.getchannel("A").point(lambda v:int(v*op)))
    out=im.convert("RGBA"); out.alpha_composite(Gl); out.alpha_composite(L); return out.convert("RGB")
PEN={}
for idx,nb,sat in ALT:
    a=bas[idx]+2; b=bas[idx]+BEAT*nb-1
    PEN.setdefault("w",[]).append((a,b,sat,idx))
def alt_kare(i,im):
    # aynı anda en fazla iki katman: üstte etiket (sarı), altta model/metin
    aktif=[(a,b,sat) for a,b,sat,_ in PEN["w"] if a<=i<=b]
    if not aktif: return im
    etiket=[x for x in aktif if x[2][0][1]==SARI]; diger=[x for x in aktif if x[2][0][1]!=SARI]
    satirlar=[]; op=1; dy=0
    for a,b,sat in etiket+diger:
        o,d_=alt_katman(sat,i-a,b-a+1); satirlar+= sat; op=min(op,o) if len(aktif)==1 else max(op,o); dy=d_
    # tek blok: etiket üstte, diğeri altta; blok y=1210
    if etiket and diger:
        o1,d1=alt_katman(None,i-etiket[0][0],etiket[0][1]-etiket[0][0]+1); o2,d2=alt_katman(None,i-diger[0][0],diger[0][1]-diger[0][0]+1)
        im=yaz_alt(im,etiket[0][2],o1,d1,1180); im=yaz_alt(im,diger[0][2],o2,d2,1180+int(46*1.15))
        return im
    a,b,sat=aktif[0]; o,d_=alt_katman(None,i-a,b-a+1)
    return yaz_alt(im,sat,o,d_,1230 if sat[0][1]!=SARI else 1180)
dec=subprocess.Popen(["ffmpeg","-v","error","-i",str(OUT/"sessiz.mp4"),"-f","rawvideo","-pix_fmt","rgb24","-"],stdout=subprocess.PIPE)
enc=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-",*CODEC[:2],"-crf","13","-preset","slow","-pix_fmt","yuv420p","-movflags","+faststart",str(OUT/"altyazili.mp4")],stdin=subprocess.PIPE)
FS=W*H*3; i=0
while True:
    buf=dec.stdout.read(FS)
    if len(buf)<FS: break
    im=Image.frombytes("RGB",(W,H),buf); im=alt_kare(i,im); enc.stdin.write(im.tobytes()); i+=1
enc.stdin.close(); enc.wait(); dec.wait()
dur=N/FPS
# ses: referans vuruşları 0,26 sn'den; 8,5 sn'de vuruş-fazı aynı kalacak şekilde geri sarılır (4,19 sn'deki vuruşa), 20 ms çapraz geçiş
af=(f"[0:a]atrim=0.26:8.50,asetpts=PTS-STARTPTS[a];[0:a]atrim=4.17:{4.17+dur-8.24+0.02:.2f},asetpts=PTS-STARTPTS[b];"
    f"[a][b]acrossfade=d=0.02,afade=t=out:st={dur-0.4:.2f}:d=0.4[o]")
ff("-i",REF,"-i",str(OUT/"altyazili.mp4"),"-filter_complex",af,"-map","1:v","-map","[o]","-c:v","copy","-c:a","aac","-b:a","192k","-t",f"{dur:.3f}",str(OUT/"ferrari-yeni-yil-19sn.mp4"))
print("tamam",N,dur)
