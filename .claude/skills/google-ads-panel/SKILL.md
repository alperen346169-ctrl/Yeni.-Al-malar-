---
name: google-ads-panel
description: Bizim Telefoncu'nun Google Ads hesabını tarayıcı üzerinden (Claude in Chrome eklentisi) yönetir. Arama ve Haritalar reklamlarını kontrol eder, rapor çeker, onayla değişiklik yapar. "Google reklamı", "Google Ads", "aramada çıkalım", "Haritalar'da reklam" denince kullan.
---

# Google Ads panel yönetimi · Bizim Telefoncu

Önce `reklam/ISLETME_PROFILI.md` dosyasını oku.

## Neden tarayıcı
Google Ads için Claude'a resmi bir bağlantı yok. Panel, kullanıcının kendi Chrome'unda oturum açık olan ads.google.com üzerinden Claude in Chrome eklentisiyle yönetilir. Bu yalnızca Claude Desktop'ta, kullanıcının bilgisayarında çalışır. Bulut oturumunda eklenti yoksa işlemi yapma; adımları kullanıcıya liste halinde ver.

## Tarayıcı kuralları
- Yeni sekmede çalış, kullanıcının açık sekmelerine dokunma.
- Giriş, iki adımlı doğrulama ve ödeme ekranlarını kullanıcı kendisi geçer. Şifre isteme, yazma.
- Her sayfada önce ne gördüğünü kısaca yaz, sonra işlem yap.
- **"Kaydet", "Yayınla", "Uygula" düğmelerine basmadan önce** yapılacak değişikliği kullanıcıya göster ve onay al.
- Faturalandırma ve ödeme yöntemi sayfalarında hiçbir şey değiştirme.

## Önerilen yapı (yerel telefoncu)
- **Kampanya 1 · Arama, marka dışı:** "pendik telefoncu", "tuzla ikinci el iphone", "pendik iphone 12 taksit", "tuzla telefon tamiri" (yalnızca Tuzla). Eşleme: sıralı ve tam eşleme.
- **Kampanya 2 · Marka koruma:** "bizim telefoncu". Düşük bütçe.
- **Konum:** Mağaza çevresi 5–7 km, seçenek "bu konumda bulunan kişiler". "İlgilenen kişiler" kapalı (kargo yok).
- **Uzantılar (öğeler):** konum (Google İşletme Profili bağlı), arama, site bağlantıları (WhatsApp, yol tarifi), açıklama metinleri ("Türkiye kayıtlı cihazlar", "12 taksit", "Apple garantili sıfır").
- **Negatif kelimeler:** "kargo", "ücretsiz", "bedava", "yurtdışı", "yd", "orijinal mi nasıl anlaşılır", "nasıl yapılır", "iş ilanı", "eleman", diğer iller.
- **Hedef:** telefon araması, yol tarifi ve WhatsApp tıklaması dönüşüm olarak tanımlı olmalı. Değilse önce bunu kurmayı öner.

## Haftalık kontrol listesi
1. Arama terimleri raporu: alakasız terimleri negatif listeye ekleme önerisi.
2. Harcanan ama dönüşüm getirmeyen anahtar kelimeler.
3. Gösterim payı bütçe yüzünden kaybediliyorsa bunu belirt (bütçe artışı kullanıcı kararıdır).
4. Reklam metinlerinin profildeki "söylenmeyecekler" listesine uyduğunu kontrol et.

## Çıktı
`meta-reklam-analizi` ile aynı biçim: tek cümle özet, iyi giden, sorunlu olan, önerilen işlemler. Sonucu `reklam/raporlar/YYYY-AA-GG-google.md` dosyasına, paneli `reklam-raporu` yeteneğindeki "Kaydetme" adımlarıyla güncelle.
