# Ofis (7/24 nöbet düzeni)

Ajanlar `.claude/agents/` altında: kurgu-uzmani, reklam-uzmani, performans-analisti, icerik-uzmani.

## Otomatik görevler (zamanlanmış)
| Görev | Ne zaman (TR saati) | Kim | Çıktı |
|---|---|---|---|
| Günlük içerik paketi | Her gün ~07:43 | icerik-uzmani | `reklam/ofis/gunluk/YYYY-MM-DD.md` |
| Haftalık plan + çekim listesi + rapor | Pazartesi ~08:17 | icerik-uzmani + performans-analisti | `reklam/ofis/haftalik/YYYY-Www.md` |

## Kurallar
- Hiçbir görev Instagram'a, Meta'ya veya müşteriye bir şey **göndermez/yayınlamaz**. Sadece hazırlar, depoya yazar. Yayın sahibinde.
- Taksit kapalı (sahibi açana kadar). Fiyat, indirim, garanti, takas yazılmaz.
- Meta bağlayıcısı bağlı değilse rapor "veri yok" der, rakam uydurmaz.
- Video üretimi (kurgu) kullanıcı klipleri yüklediğinde ve istediğinde yapılır. Klipler depoda yok, geçici ortamda tutulur.

## Bağlayıcı bağlanınca eklenecekler
- Günlük akşam kontrol: reklam performansı (performans-analisti), yorulan kreatif uyarısı.
- Haftalık kreatif değişimi önerisi: en kötü 2 reklamı performansa göre değiştir.

## Günlük plan (14 Aralık 2026 kararı)
- Dükkân ekibi: her gün 1 Reels (müşteri ile iletişim) + 3 hikâye.
- Alperen: her gün 1 kaliteli edit (eski ve yeni çekimler + yapay zekâ videoları).
- Görsel ofis (artifact "Bizim Telefoncu Ofis"): 21 günlük takvim, durum işaretleri, çekim günleri. Kaynak veri: `reklam/ofis/takvim/*.json`, üretici: `reklam/ofis/takvim_uret.py`. Çekim günleri: Çarşamba ve Pazar.

## Kural: hook ilk (15 Aralık, kullanıcı kararı)
Her video ve senaryoda ilk bakılacak şey hook'tur: ilk 1 saniye izletmeli. Her fikir "İlk 1 sn:" satırıyla başlar. Isınma sahnesi (selamlama, kapıdan girme, logo) ilk saniyeye konmaz.
