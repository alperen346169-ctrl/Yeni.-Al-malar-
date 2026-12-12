---
name: meta-reklam-analizi
description: Bizim Telefoncu'nun yayındaki Facebook ve Instagram (Meta) reklamlarını inceler, boşa giden bütçeyi ve yorulan reklamları bulur, somut iyileştirme önerir. "Reklamlar nasıl gidiyor", "neden pahalı", "hangi reklamı kapatalım", "analiz et" denince kullan.
---

# Meta reklam analizi · Bizim Telefoncu

Önce `reklam/ISLETME_PROFILI.md` dosyasını oku. Meta Ads MCP bağlı değilse kullanıcıdan Reklam Yöneticisi'nden dışa aktarılmış bir CSV iste ve aynı analizi onunla yap.

## 1. Veriyi çek
- Varsayılan dönem: son 7 gün, karşılaştırma: ondan önceki 7 gün. Kullanıcı başka dönem derse onu kullan.
- Seviye: kampanya › reklam seti › reklam.
- Metrikler: harcama, gösterim, erişim, sıklık, bağlantı tıklaması, TO (CTR), TBM (CPC), BGM (CPM), başlatılan mesajlaşma (WhatsApp), mesaj başı maliyet, varsa yol tarifi ve arama tıklamaları.

## 2. Ana ölçüt
Bizim Telefoncu için asıl sonuç **WhatsApp'ta başlayan konuşma** ve **konuşma başı maliyet (₺)**. Beğeni ve erişim ikincildir. İlk iki haftanın ortalaması "başlangıç çizgisi" olur. Sonraki yorumlar bu çizgiye göre yapılır, dışarıdan sektör ortalaması uydurma.

## 3. Uyarı kuralları
| Durum | Anlamı | Öneri |
|---|---|---|
| Sıklık 7 günde 3'ün üstünde ve TO düşüyor | Reklam yoruldu | Yeni görsel veya kanca |
| Konuşma başı maliyet çizginin %40 üstünde, 3 gün üst üste | Pahalılaştı | Kötü reklamı durdur, bütçeyi iyiye kaydır |
| Harcama var, 2 gündür konuşma yok | Boşa harcama | Reklam setini durdurmayı öner |
| TO iyi ama konuşma az | Tıklayan yazmıyor | Metin ve eylem çağrısı uyumsuz, WhatsApp karşılama mesajını kontrol et |
| Öğrenme aşamasında (ilk ~50 sonuç) | Dalgalanma normal | Büyük değişiklik yapma |
| Bölge dışından sonuç | Hedefleme kaçağı | Yarıçapı ve "bu bölgede yaşayan" ayarını kontrol et |

## 4. Çıktı biçimi
Kullanıcı reklamcı değil. Teknik terimi ilk geçtiği yerde açıkla. Şu sırayla yaz:
1. **Tek cümlelik özet:** "Bu hafta 2.140 ₺ harcandı, WhatsApp'a 96 kişi yazdı, kişi başı 22 ₺ (geçen hafta 27 ₺)."
2. **İyi giden** (en fazla 3 madde).
3. **Sorunlu olan** (en fazla 3 madde, rakamıyla).
4. **Önerilen işlemler:** her biri tek satır ve beklenen etkisiyle. Örnek: "Reklam B'yi durdur, günlük 100 ₺ onu A'ya kaydır."
5. Sonucu `reklam/raporlar/YYYY-AA-GG-analiz.md` dosyasına kaydet. Paneli güncellemek gerekirse `reklam-raporu` yeteneğindeki "Kaydetme" adımlarını uygula.

## Değişiklik yetkisi
Analiz yalnızca okur. Durdurma, bütçe kaydırma, yeni reklam gibi her değişikliği önce listele, kullanıcı "uygula" deyince yap. Bütçe artırma her zaman ayrıca onay ister.
