"""Sahne taslağı panosu. Kullanım: python3 taslak.py <klip_klasoru> <cikti.jpg>"""
import sys, subprocess, tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from plan import *
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np
K = Path(__file__).parent.parent; ANTON = str(K / "Anton-Regular.ttf"); POP = str(K / "Poppins-ExtraBold.ttf")
D = Path(sys.argv[1]); TMP = Path(tempfile.mkdtemp())
def frame(clip, t):
    p = TMP / "t.png"
    subprocess.run(["ffmpeg","-v","error","-y","-ss",str(t),"-i",str(D/clip),"-frames:v","1","-vf","scale=540:960",str(p)],check=True)
    return Image.open(p).convert("RGB")
def metin_kare(bg, frm):
    w, h = bg.size; sc = w / W
    im = bg.convert("RGBA")
    yy = np.arange(h)[:, None]; m = np.exp(-(((yy - h*0.43)/(h*0.2))**2)) * 150
    band = Image.new("RGBA",(w,h),(0,0,0,0)); band.paste(Image.new("RGBA",(w,h),(0,0,0,255)), mask=Image.fromarray(np.broadcast_to(m,(h,w)).astype(np.uint8),"L")); im.alpha_composite(band)
    sizes = {}
    for k,(t,c,fr) in SATIR.items():
        s = 700
        while ImageFont.truetype(ANTON,s).getlength(t) > w*fr: s -= 2
        sizes[k] = s
    sizes[1] = sizes[2] = min(sizes[1], sizes[2])
    y = h*0.25; kat = Image.new("RGBA",(w,h),(0,0,0,0)); g = Image.new("RGBA",(w,h),(0,0,0,0)); d = ImageDraw.Draw(kat); dg = ImageDraw.Draw(g)
    for k in range(4):
        t,c,fr = SATIR[k]; f = ImageFont.truetype(ANTON,sizes[k]); X = (w-f.getlength(t))/2; sw = max(1,int(sizes[k]*0.018))
        for (sa,txt,a,b,no) in PARCALAR:
            if sa != k or frm < no*BEAT+2: continue
            for j in range(a, min(b,len(t))):
                if t[j] == " ": continue
                x = X + f.getlength(t[:j])
                dg.text((x+5*sc,y+7*sc),t[j],font=f,fill=(0,0,0,170),stroke_width=sw)
                d.text((x,y),t[j],font=f,fill=c,stroke_width=sw,stroke_fill=c)
        y += sizes[k]*1.12
    im.alpha_composite(g.filter(ImageFilter.GaussianBlur(8*sc))); im.alpha_composite(kat); return im.convert("RGB")
ff = ImageFont.truetype(POP,26)
hook = [(metin_kare(frame(HOOK_BG[0], HOOK_BG[1]+fr/30*0.5), fr), f"kare {fr} · {fr/30:.1f} sn") for fr in (30,58,100,128)]
shots = [(frame(c,t), f"{i+1}. {(131+13*i)/30:.1f} sn · klip {c[:2]}") for i,(c,t) in enumerate(KESMELER)]
PW,PH,cols,M = 270,480,7,10
B = Image.new("RGB",(cols*(PW+M)+M, 44+PH+40+36+2*(PH+40)+10),(24,24,24)); d = ImageDraw.Draw(B)
d.text((M,6),"HOOK (0–4,4 sn): klip 21, yavaş yakınlaşma, harfler 13 karede bir düşer",font=ff,fill=(255,214,0))
for i,(im,l) in enumerate(hook):
    B.paste(im.resize((PW,PH)),(M+i*(PW+M),44)); d.text((M+i*(PW+M),44+PH+4),l,font=ff,fill=(255,255,255))
d.text((M+4*(PW+M)+10,44+PH//2-60),"Vuruşlar:\n1 YENİ\n2 YILDA\n3-7 B·İ·Z·İ·M\n8 TELEFONCU\n9 PENDİK · TUZLA",font=ff,fill=(255,255,255))
y0 = 44+PH+40
d.text((M,y0),"KESMELER (4,4–10 sn): her biri 13 kare = bir vuruş",font=ff,fill=(255,214,0)); y0 += 36
for i,(im,l) in enumerate(shots):
    r,c = divmod(i,cols); x = M+c*(PW+M); y = y0+r*(PH+40)
    B.paste(im.resize((PW,PH)),(x,y)); d.text((x,y+PH+4),l,font=ff,fill=(255,255,255))
B.save(sys.argv[2],quality=88); print(B.size)
