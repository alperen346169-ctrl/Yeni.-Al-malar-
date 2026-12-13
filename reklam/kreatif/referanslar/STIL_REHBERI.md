# Kullanıcının verdiği iki referans video: stil rehberi

Videolar başkasına ait, depoya konmadı. Yalnızca ritim ve yapı çıkarıldı. Aynı yapıyla kendi çekimimizden video üretilecek. Kullanıcı 2026-12-13'te "bu 2 video tarzıyla videolar çıkartacaksın, drive linki verince" dedi.

## 1. Ferrari referansı (TikTok, ilk 4,4 sn hook)
- Dikey, 30 fps. Konu: kırmızı Ferrari 812 Superfast, arka planda araç.
- **Yazı:** kalın, dar, beyaz, ortalı. F-E-R-R-A-R-I harfleri **her 13 karede bir (0,433 sn)** ekrana düşer. 3,47 sn'de "812", 3,9 sn'de "SUPERFAST" gelir. 4,37 sn'de yazı biter ve görüntü araç yakın çekimlerine geçer. Üstte sabit bir TikTok altyazısı var (taklit edilmedi).
- **Ses:** 0–4,4 sn düzenli vuruş (her harfte bir), 4,4–10 sn ikili vuruşlar. Vuruşlar harften yaklaşık 0,13 sn önce gelir.
- **Görüntü:** hook boyunca tek plan, yavaş yakınlaşma. Sonra hızlı araç detay kesmeleri (araba etrafında dönüş, logo, lens).
- Bizim karşılığımız: `01-taksit-hook/` (BİZİM / TELEFONCU / taksit, E stili Anton).

## 2. Mercedes G-Serisi referansı (10,1 sn)
- Dikey 720×1280, 30 fps, **konuşma yok, yalnız müzik**. Showroom, çok sayıda G-serisi araç.
- **Yazı:** yüksek kontrastlı **serif** (Playfair/Times benzeri), beyaz, BÜYÜK HARF, ortalı, sıkı satır aralığı, üst üçte birde **satır satır biriken blok**. Her yeni satır **bir kesmeyle aynı karede** gelir:
  PARA (0,00) · MUTLULUK (0,53) · GETİRMEZ (1,27) · AMA (1,93) · MERCEDES (2,50) · G-KASA (3,03) · GETİRİR. (3,4–5,0 arası harf harf yazılır)
  Yazı 6,43 sn'de topluca kalkar.
- **Kesmeler (sn):** 0,50 · 1,27 · 1,93 · 2,50 · 3,03 · 3,43 · 4,00 · 4,33 · 4,73 · 5,17 · 5,57 · 6,00 · 6,47. Yani ortalama 0,4–0,6 sn'lik plan, her biri farklı araç ya da açı.
- **Kapanış:** 6,47–10,1 sn (3,6 sn) tek sabit plan, yazı yok: mavi G'nin arkası, yedek lastik. Lastiğin tepesinde kırmızı kalp (anatomik kalp) çıkartması.
- Mantık: **"X Y getirmez ama Z getirir"** espri cümlesi + hızlı ürün kesmeleri + yazı kesmeyle senkron + sakin kapanış planı.
- Bizim karşılığımız (öneri, onaylanmadı): "PARA MUTLULUK GETİRMEZ AMA [model] GETİRİR." ya da yılbaşı: "HEDİYE ALMAK ZOR DEĞİL / BİZİM TELEFONCU VAR".

## Ortak ilkeler
- Yazı ve görüntü aynı ritimde (kesme = yeni yazı).
- İlk 0,5 sn'de ilk yazı görünür.
- Müzik kullanıcı tarafından eklenir; telifli müzik reklamda kullanılmaz.
- Kaynak malzeme: kullanıcı Drive/Dropbox bağlantısı verecek; klipler `reklam/medya/ham/` altında.
