---
name: magaza-video-kurgu
description: Bizim Telefoncu için kısa dikey reklam ve Reels videoları üretir ve kurgular: referans videoyu çözümleme, mağaza çekimlerini kesme, ritme oturan yazı, altyazı, renk ayarı, ses, Blender 3D açılışı. "Video yap", "kurgula", "edit", "Ferrari gibi", "Mercedes gibi", "kreatif", "reklam videosu" denince kullan.
---

# Mağaza video kurgusu · Bizim Telefoncu

Önce `reklam/ISLETME_PROFILI.md` (söylenebilecekler ve söylenmeyecekler) ve `reklam/kreatif/referanslar/STIL_REHBERI.md` dosyalarını oku. Kullanıcı referans verdiği viral videonun **yapısını** istiyor, görüntüsünü ve sesini değil.

## Sabit kurallar
- **Önce sahne taslağı, onay, sonra render.** Taslak = gerçek karelerin üstüne planlanan yazı ve renk ayarı (`03-musteri-teslim/taslak.py`). Kullanıcı onay vermeden tam render yapma.
- **Müzik koyma.** Kullanıcı kendisi ekler. Ses: temizle, -14 LUFS'a getir, yazı düşüşlerine çok hafif vuruş efekti (kendi ürettiğin, telifsiz) koyulabilir.
- **Telifli müzik, viral şarkı ve başkasının videosu reklama girmez.** Referanstan ritim ve yapı alınır. Organik paylaşımda kullanıcı kendi kararını verir; reklam sürümünde telifsiz ses.
- **Ucuz efekt yok:** glitch, titreme, parıltı, sahte lens parlaması kullanma. Yavaş yakınlaşma, kesmeyle senkron yazı, hafif sıcak renk ayarı yeter.
- **Gerçek insan yerine geçen yapay zekâ görüntüsü yok.** Yapay zekâ/3D yalnızca kanca ve geçişte; son sahne gerçek mağaza.
- **Taksit sayısını doğrulamadan yazıya koyma.** Profilde 3·6·12, vitrin yazısında 6-9-12 var; çelişki çözülmedi (bkz. ISLETME_PROFILI.md). "En ucuz", indirim, kargo, takas fiyatı yazma.
- **İzin:** müşteri yüzü/adı ve çalışan görüntüsü için kullanıcıdan izin teyidi iste; müşteri yüzü olan videoyu depoya koyma.
- Asistanın adı (eski "Selin") reklamda geçmez.

## Akış
1. **Kaynağı incele:** `ffprobe` ile çözünürlük, fps, süre, dönüş. 720p geliyorsa kullanıcıya söyle (yükleme ya da uygulama küçültmüş olabilir). Sohbete yükleme sınırı **30 MB**: büyük dosyaları Drive/Dropbox bağlantısıyla al (bu oturumda `drive.google.com`, `drive.usercontent.google.com`, `www.dropbox.com`, `dl.dropbox.com`, `dl.dropboxusercontent.com` izinli; herkese açık bağlantı gerekir). Her gelen dosyayı `reklam/medya/ham/` altına anlamlı adla kaydet ve `reklam/medya/liste.md` dosyasına bir satır yaz.
2. **Konuşmalı videoda** sesi çıkar (`ffmpeg -ac 1 -ar 16000`) ve ElevenLabs Scribe ile kelime zamanlarını al: `POST https://api.elevenlabs.io/v1/speech-to-text`, `model_id=scribe_v1`, `timestamps_granularity=word`, `language_code=tur`, dosya `-F file=@ses.wav`. Anahtarı proxy ekler, başlığa sahte değer yazılır. Yerel whisper bu ağda model indiremez.
3. **Referansı ölç:** kareleri `fps=2` ile kontak sayfasına diz, kesmeleri alt bölgede kareler arası fark ile bul, yazı artışını üst bölgede parlak piksel sayısı ile bul (numpy). Çıkan kare zamanlarını `STIL_REHBERI.md`'ye yaz.
4. **Kurgu listesini** kelime sınırlarına oturt: kesme noktası = kelime başı −0,1 sn, sonu +0,15 sn; duraksamaları at. Hedef 15–30 sn. Her kesme 12 ms ses geçişi.
5. **Taslak panosu** üret, kullanıcıya göster, planı ve açık soruları (izin, taksit, şube) yaz.
6. Onaydan sonra **render.** Sonra kontrol: kare kare kontak sayfası (yazı çakışması, taşma, PiP kapanması), `ebur128` ile seviye (hedef ≈ -14 LUFS, tepe < -1,5 dBFS), süre.
7. Bitmiş videoyu `SendUserFile` ile gönder. Betik ve plan depoya (`reklam/kreatif/NN-ad/`), müşteri yüzü olan video depoya değil. Commit ve push et.

## Teknik tarif (kanıtlanmış)
- **Tek geçişli render:** ffmpeg kaynağı ham RGB olarak okur (`-ss -t`, `hqdn3d=1.5:1.2:4:3`, `fps=24`), Python/PIL her kareyi işler, ikinci ffmpeg `libx264 -crf 16 -preset slow`, bt709 etiketli, `yuv420p` ile yazar. Sonra ses ayrı hazırlanıp `-c copy` ile birleşir. Örnek: `03-musteri-teslim/render.py`.
- **Yakınlaşma:** `Image.transform(AFFINE, BICUBIC)` ile tek örnekleme, alt piksel hassasiyetli. Sabit nokta ekranda tutulması gereken şeyin köşesi (sağ üstteki sunucu penceresi için `(756,192)`). Ffmpeg `scale`+`crop` kare kare titrer, kullanma. Kesmelerde sırayla 1,00→1,05 ve 1,06→1,10 ("punch-in").
- **Renk:** `UnsharpMask(2.2,70,3)`, kontrast 1,07, doygunluk 1,08, kırmızı ×1,025, mavi ×0,975. 720p kaynağı 1,5× büyütür; yumuşaklığı kullanıcıya söyle.
- **Yazı (E stili, kullanıcının seçimi):** Anton (`reklam/kreatif/Anton-Regular.ttf`), beyaz, vurgu sarı `(255,214,0)`, gölge. Düşüş: `[-60,-24,8,-3,0]` px, harf grupları kesmeyle aynı karede. Ferrari ritmi: 24/30 fps'te 13 karede bir vuruş. Altyazı: kelime kelime vurgulu, `y≈1250`, ekranın alt %25'i Reels arayüzüne bırakılır, sağ üstte sabit pencere varsa yazı onu kapatmaz.
- **Alt gradyan:** `peak 120, merkez y=1150` okunurluk için, kapanışta güçlenir.
- **Ses zinciri:** `atrim`+12 ms fade → `concat` → `highpass=75` → `afftdn=nr=8:nf=-30` → `acompressor` → `loudnorm`; sonra `ebur128` ile ölç, farkı `volume` ile düzelt (tek geçiş loudnorm hedefi tutturmadı). Vuruş efekti: 45→135 Hz düşen sinüs + kısa gürültü, ses seviyesinin ~%16'sı.
- **Blender 3D açılış:** `apt install blender` (4.0) çalışır; EEVEE için `libegl1 libgl1-mesa-dri libgbm1` kur, motor `BLENDER_EEVEE`, yazılım GL ile 720p ≈ 15 sn/kare. Cycles'ta denoiser yok (`use_denoising=False`). Örnek: `02-blender-hediye/sahne.py` (hediye kutusu, telefon), kareleri `kurgu.py` yazı ve ses ekler. Telefon ekranında marka logosu yok.
- **Araçlar bu oturum bitince silinir:** HyperFrames (`npm i hyperframes`), Remotion, Motion Canvas ayrı klasörlere kurulur (birlikte kurulunca vite sürüm çakışması). HyperFrames render için `PUPPETEER_EXECUTABLE_PATH=/opt/pw-browsers/chromium-1243/chrome-linux64/chrome`. Pratikte ffmpeg + PIL yeterli oldu.

## Hazır şablonlar
| Klasör | Ne |
|---|---|
| `01-taksit-hook` | Ferrari ritmi: BİZİM / TELEFONCU / taksit harf harf düşer, dükkân fotoğrafı yavaş yakınlaşır (`uret.py`) |
| `02-blender-hediye` | Hediye kutusu açılır, telefon yükselir, yazılar düşer (`sahne.py`, `kurgu.py`) |
| `03-musteri-teslim` | Konuşmalı müşteri teslim videosu: kanca, altyazı, ürün yazıları, kapanış (`taslak.py`, `render.py`) |
| `referanslar` | Ferrari ve Mercedes stil çözümlemesi |

## Hızlı hatalar
- Yazı iki satırı üst üste biniyorsa düşüş mesafesini ve satır aralığını kontrol et; callout ile altyazı arasında ≥ 100 px boşluk bırak.
- Altyazı kadraj dışına taşıyorsa yazı boyunu genişliğe göre küçült (`%90 genişlik`).
- `Broken pipe` mesajları okuyucu ffmpeg'in erken kapanmasından gelir, zararsız. Bitişi `pgrep`'le bekle, log'daki "Error" kelimesine bakma.
