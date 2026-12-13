"""Sahne taslağı panosu: gerçek karelerin üstüne planlanan yazı ve renk ayarı."""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont
KARE, FONT_DIR, CIKTI = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]
ANTON = str(FONT_DIR / "Anton-Regular.ttf"); POP = str(FONT_DIR / "Poppins-ExtraBold.ttf")
W, H = 1080, 1920
SARI, BEYAZ = (255, 214, 0), (255, 255, 255)

def hazirla(ad):
    im = Image.open(KARE / f"f_{ad}.png").convert("RGB").resize((W, H), Image.LANCZOS)
    im = im.filter(ImageFilter.UnsharpMask(2.2, 70, 3))
    im = ImageEnhance.Contrast(im).enhance(1.07); im = ImageEnhance.Color(im).enhance(1.08)
    r, g, b = im.split(); r = r.point(lambda v: min(255, int(v * 1.025))); b = b.point(lambda v: int(v * 0.975))
    return Image.merge("RGB", (r, g, b))

def yaz(im, satirlar, y, f_boyut=190, hiza="orta"):
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(g); gl = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dg = ImageDraw.Draw(gl)
    for metin, renk, oran in satirlar:
        f = ImageFont.truetype(ANTON, int(f_boyut * oran))
        while f.getlength(metin) > W * 0.92: f = ImageFont.truetype(ANTON, f.size - 4)
        x = (W - f.getlength(metin)) / 2
        dg.text((x + 5, y + 7), metin, font=f, fill=(0, 0, 0, 210)); d.text((x, y), metin, font=f, fill=renk); y += int(f.size * 1.17)
    out = im.convert("RGBA"); out.alpha_composite(gl.filter(ImageFilter.GaussianBlur(10))); out.alpha_composite(g); return out.convert("RGB")

def altyazi(im, kelimeler, aktif, y=1180):
    boy = 96
    while sum(ImageFont.truetype(ANTON, boy).getlength(k + " ") for k in kelimeler) > W * 0.90: boy -= 4
    f = ImageFont.truetype(ANTON, boy); toplam = sum(f.getlength(k + " ") for k in kelimeler)
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(g); x = (W - toplam) / 2
    for i, k in enumerate(kelimeler):
        d.text((x + 4, y + 5), k, font=f, fill=(0, 0, 0, 220)); d.text((x, y), k, font=f, fill=SARI if i == aktif else BEYAZ); x += f.getlength(k + " ")
    out = im.convert("RGBA"); out.alpha_composite(g); return out.convert("RGB")

def bant(im, a, b, guc=170):
    g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(g)
    for yy in range(a, b):
        t = (yy - a) / (b - a); d.line([(0, yy), (W, yy)], fill=(0, 0, 0, int(guc * (1 - abs(t - 0.5) * 2) ** 0.7)))
    out = im.convert("RGBA"); out.alpha_composite(g); return out.convert("RGB")

P = []
# 1 KANCA
im = hazirla("24.5"); im = bant(im, 760, 1500)
im = yaz(im, [("DEFALARCA ALDI,", BEYAZ, 1.0), ("YİNE GELDİ.", SARI, 1.0)], 880, 200)
im = altyazi(im, ["Çok", "memnun", "kaldım."], 0, 1330); P.append((im, "1 · KANCA", "0–2,3 sn", "ilk sahne müşterinin cevabı"))
# 2 BAĞLAM
im = hazirla("8.2"); im = bant(im, 1000, 1700)
im = altyazi(im, ["defalarca", "bizden", "alışveriş", "yapmış"], 0, 1260); P.append((im, "2 · BAĞLAM", "2,3–7,8 sn", "tekrar gelen müşteri"))
# 3 ANNESİNE
im = hazirla("14.8"); im = bant(im, 900, 1700)
im = yaz(im, [("ANNESİNE HEDİYE", SARI, 0.55), ("iPHONE 15", BEYAZ, 1.0)], 1090, 190)
im = altyazi(im, ["bir", "tane", "de", "annesine", "hediye"], 3, 1440); P.append((im, "3 · HEDİYE", "7,8–11,5 sn", "yazı sesle aynı anda düşer"))
# 4 KENDİSİNE
im = hazirla("17.4"); im = bant(im, 900, 1700)
im = yaz(im, [("KENDİSİNE", SARI, 0.55), ("18 PRO MAX", BEYAZ, 1.0)], 1090, 190)
im = altyazi(im, ["18", "Pro", "Max", "siyah", "veriyoruz"], 2, 1440); P.append((im, "4 · ÜRÜN", "11,5–15,3 sn", "kutu yavaş yakınlaşır"))
# 5 GÜVEN
im = hazirla("35.2"); im = bant(im, 1000, 1760)
g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(g); f = ImageFont.truetype(POP, 44); t = "GERÇEK MÜŞTERİ YORUMU"
w = f.getlength(t) + 70; x = (W - w) / 2; d.rounded_rectangle([x, 1040, x + w, 1120], radius=40, fill=SARI); d.text((x + 35, 1050), t, font=f, fill=(15, 15, 15))
im = im.convert("RGBA"); im.alpha_composite(g); im = im.convert("RGB")
im = altyazi(im, ["Güvenilir", "bir", "yer."], 0, 1240); P.append((im, "5 · GÜVEN", "15,3–23 sn", "müşterinin kendi sözleri"))
# 6 KAPANIŞ
im = hazirla("43.0"); im = bant(im, 700, 1800, 200)
im = yaz(im, [("YILBAŞINDA HEM KENDİNE", BEYAZ, 0.62), ("HEM SEVDİKLERİNE", SARI, 0.78)], 860, 190)
im = yaz(im, [("BİZİM TELEFONCU", BEYAZ, 0.78), ("WhatsApp'tan yaz · Pendik · Tuzla", SARI, 0.36)], 1250, 190); P.append((im, "6 · KAPANIŞ", "23–28,5 sn", "logo, çağrı, 2 sn boşluk"))

k = 450; kh = k * H // W; pad = 36; alt = 120
pano = Image.new("RGB", (3 * k + 4 * pad, 2 * (kh + alt) + pad), (245, 245, 245)); fl = ImageFont.truetype(POP, 30); fk = ImageFont.truetype(POP, 24)
for i, (im, ad, sure, not_) in enumerate(P):
    cx = pad + (i % 3) * (k + pad); cy = pad // 2 + (i // 3) * (kh + alt)
    pano.paste(im.resize((k, kh), Image.LANCZOS), (cx, cy)); d = ImageDraw.Draw(pano)
    d.text((cx, cy + kh + 10), ad, font=fl, fill=(20, 20, 20)); d.text((cx, cy + kh + 52), sure + "  ·  " + not_, font=fk, fill=(90, 90, 90))
pano.save(CIKTI, quality=92)
