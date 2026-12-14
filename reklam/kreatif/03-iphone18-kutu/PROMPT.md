# Dev iPhone 18 Pro Max kutusu: 2. deneme

**İlk 1 sn:** Yazı (18 PRO MAX / KUTU AÇILIŞI / PEK YAKINDA :)) ilk kareden itibaren, vincin kutuyu taşıdığı görüntünün üstünde görünür. Yazı için ayrı bir açılış kartı yapılmaz.

## 1. Önce kutu yönüne karar ver (1. denemenin asıl sorunu bu)

Arabanın arkası kameraya dönük. Yani arabanın uzun ekseni kameradan içeri, derinliğe doğru uzanıyor.
Gerçek iPhone kutusunda telefon resmi kapakta, yani büyük yüzde. Kutu arabanın yerine aynen konursa
kapak yukarı bakar ve kamera telefon resmini görmez.

| | A: Kapak kameraya bakıyor (önerilen) | B: Araba gibi yatık |
|---|---|---|
| Duruş | Kutu uzun kenarı üstünde dik durur. Uzun eksen sağ-sol yatay, kapak kameraya bakar. | Kutu yere paralel yatar, kapak yukarı bakar. Uzun eksen arabanınki gibi derinliğe uzanır. |
| Telefon resmi | Tam görünür | Yalnız kamera yukarıdan bakarsa görünür |
| Risk | Siluet arabadan çok farklı. Model arabaya geri dönmeye çalışabilir. | Siluet arabaya yakın, hareket daha kolay korunur. Ama küp gibi kalınlaşabilir. |

Önce A'yı dene. A'da kutu arabaya ya da küpe dönerse B'yi dene.

**Ölçü (gerçek kutu oranı ~17,5 × 9,5 × 3,5 cm):** 4,5 m uzun × 2,4 m geniş × 0,9 m kalın.
Kalınlık genişliğin üçte biri kadar olmalı. Prompta oran yaz, "arabanın boyutu/kütlesi" yazma.

## 2. Higgsfield ayarı

- Videoyu **girdi olarak alan** düzenleme modunu seç. Adı "Edit / Video-to-video / Replace" gibi bir şey olabilir; senin ekranını göremediğim için tam adını bilmiyorum.
  Yalnız ilk kareyi ya da görseli alıp sıfırdan video üreten modlar evi ve inişi yine bozar.
- Mod referans görsel kabul ediyorsa `iphone18-kutu-referans.png` görselini kutu referansı olarak ekle.
- Girdi: `hazirla.sh` çıktısı `girdi/A-inis-0.6-5.6.mp4` (5 sn, 720x1280). Seçebildiğin en yüksek çözünürlüğü seç.
- Daha sağlam yol: önce `girdi/A-ilk-kare.png` karesinde arabayı kutuyla değiştir (Higgsfield'in görsel düzenleme aracıyla).
  Sonra mod "ilk kare + kaynak video" kabul ediyorsa bu düzenlenmiş kareyi ver. Kutunun şekli ilk kareden itibaren sabitlenmiş olur.
- 10 sn'nin tamamı lazımsa `B-cevirme-5.0-10.0.mp4` için de aynı ayarlarla üretip uç uca ekleriz. İki parça arasında 0,6 sn örtüşme var. Ama iki üretimde kutu farklı görünebilir, bu yüzden önce A tek başına denenmeli.

## 3. Prompt A (önerilen)

```
Replace the black SUV hanging from the crane with a giant sealed iPhone 18 Pro Max retail box. Keep everything else exactly as in the source video: camera, framing, house, chimney, snow, lights, crane, straps, Santa and all motion and timing.

The box is a thin flat rectangular slab, proportions 4.5 m long, 2.4 m tall, 0.9 m deep (like a real phone box, not a cube). It hangs level with its long edge horizontal across the frame and its large front lid facing the camera. Matte deep burgundy cardboard, slightly rounded edges, wrapped in clear glossy shrink-wrap with soft reflections of the Christmas lights. The lid shows a printed photo of the back of a burgundy iPhone 18 Pro Max with its camera module.

The same four red straps run from the crane hook to the box's top corners, and the same big red ribbon bow sits on its top edge. The box slowly descends toward the chimney, swaying gently with real weight. Santa waves with both hands, then grabs the box, turns it and guides it onto the chimney.

Photorealistic, natural winter evening light, sharp detail.
```

Negatif prompt (alan varsa):

```
car, SUV, wheels, windows, cube, thick box, square box, box already on chimney, static box, different house, different chimney, extra text, subtitles, warped logo, melting, blurry
```

## 4. Prompt B (yedek: araba gibi yatık)

```
Replace the black SUV hanging from the crane with a giant sealed iPhone 18 Pro Max retail box lying flat in exactly the same position and orientation as the car. Keep everything else exactly as in the source video: camera, framing, house, chimney, snow, lights, crane, straps, Santa and all motion and timing.

The box is a flat rectangular slab, 4.5 m long, 2.4 m wide and only 0.9 m thick (like a real phone box, not a cube). Its long side points away from the camera like the car did. Matte deep burgundy cardboard in clear glossy shrink-wrap. The top lid shows a printed photo of a burgundy iPhone 18 Pro Max back; the short end facing the camera shows a small white "iPhone" label.

The same four red straps run from the crane hook to the box's four corners, with the same big red ribbon bow on the lid. The box slowly descends toward the chimney with real weight. Santa waves with both hands, then grabs the box, turns it and guides it onto the chimney.

Photorealistic, natural winter evening light, sharp detail.
```

## 5. Bitirme

```
./bitir.sh higgsfield-sonuc.mp4             # 1080x1920, yazı ilk 3,5 sn
SURE=0 ./bitir.sh higgsfield-sonuc.mp4      # yazı video boyunca kalır
```

Font: Anton (beyaz 2 satır + sarı "PEK YAKINDA :)"), önceki kreatifte seçilen E stili.
Büyütme ffmpeg ile yapılır: görüntü netleşir ama yeni detay eklenmez. 480p sonuç zayıf kalırsa
Higgsfield'deki ya da başka bir yapay zekâ büyütücüsüyle önce 1080p yap, sonra `bitir.sh` ile yalnızca yazıyı ekle.
