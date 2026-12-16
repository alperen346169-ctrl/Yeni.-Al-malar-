---
name: google-maps-lead-scraper
description: >
  Use when the user wants to find business leads (companies, websites, emails) from
  Google Maps by sector and location without paid ads or N8N. Triggers: "lead çıkar",
  "potansiyel müşteri bul", "Google Maps'ten e-posta topla", "<sektör> firmalarının
  maillerini bul", "müşteri listesi oluştur". Bölge bölge Google Maps araması → web
  sitesi → e-posta → tekilleştir → CSV.
---

# Google Maps Lead Scraper

Bir sektör ve konum için Google Maps'ten sistematik olarak potansiyel müşteri
(lead) listesi çıkarır: şirket adı + web sitesi + e-posta. Reklam bütçesi
gerektirmez. Restoran, klinik, kafe, mobilyacı, süpermarket, e-ticaret,
üretici, yerel hizmet gibi Google Maps'te yer alan her sektöre uygulanır.

## Ne zaman devreye girer

Kullanıcı bir sektörün firmalarını / iletişim bilgilerini toplamak istediğinde:
"İstanbul'daki diş kliniklerinin e-postalarını çıkar", "Ankara'daki kafelerin
mail listesini yap", "şu sektör için potansiyel müşteri bul" gibi.

## Neden bölge bölge

Google Maps araması tek sorguda ~200-250 sonuçla sınırlıdır. Bu yüzden aynı
anahtar kelime her ilçe/mahalle için ayrı aranır (URL'nin bölge kısmı değişir).
Böylece bir şehrin tamamı kat kat daha geniş kapsanır.

## İki yol

Kullanıcıda Google Places API anahtarı (`GOOGLE_MAPS_API_KEY`) varsa **A yolu**
(tam otomatik, güvenilir) tercih edilir. Yoksa **B yolu** (API'siz) kullanılır.
Doğrudan Google Maps HTML'ini scrape etmek anti-bot riski taşır ve kırılgandır;
bu yüzden mümkünse Places API önerilir.

### Hazırlık (her iki yol)

1. `requests` kurulu mu diye bak; değilse: `pip install requests`
2. Çıktı klasörü belirle (varsayılan: mevcut çalışma dizininde `leads/`).

### A yolu — Google Places API (tam otomatik, önerilen)

1. **Arama sorguları üret.** Anahtar kelime + bölge listesinden sorgu metinleri
   çıkar. `generate_search_queries.py` URL üretir; A yolunda sorgu metinlerine
   ihtiyaç var, o yüzden her bölge için `"<anahtar kelime> <ilçe> <şehir>"`
   biçiminde düz sorgular kurup her birini `scrape_places.py`'ye ver.

   ```bash
   # Anahtar yoksa net hata verir; koda anahtar gömme.
   python3 scripts/scrape_places.py "diş kliniği Kadıköy İstanbul" --out leads/places_kadikoy.csv
   ```

   Bölgeleri döngüyle geç (İstanbul'un 39 ilçesi generate script'inde gömülü;
   listeyi oradan alabilirsin).

2. **Web sitelerini topla.** Tüm `places_*.csv` dosyalarındaki `site` sütununu
   birleştirip tek bir `sites.txt` (her satır bir URL) oluştur.

3. **E-posta çıkar.**

   ```bash
   python3 scripts/extract_emails.py --file leads/sites.txt --pattern info@ --out leads/emails.csv
   ```

   `--pattern` opsiyoneldir; boş bırakılırsa sitedeki tüm e-postalar toplanır.

4. **Birleştir + tekilleştir.** `places_*.csv` (sirket,site) ile `emails.csv`
   (site,email) verilerini site üzerinden eşleyip `sirket,site,email` satırlı
   bir ara CSV oluştur, sonra tekilleştir:

   ```bash
   python3 scripts/dedup_export.py leads/merged.csv --out leads/leads.csv
   ```

### B yolu — API'siz (WebFetch / yarı-manuel)

1. **Arama URL'leri üret.**

   ```bash
   python3 scripts/generate_search_queries.py "diş kliniği" --out leads/queries.csv
   # Argümansız da çalışır: İstanbul'un 39 ilçesi varsayılan gelir.
   # Başka şehir/bölge için: --regions-file bolgeler.txt --city Ankara
   ```

2. **Şirket + web sitesi topla.** Her arama URL'sini WebFetch ile aç, sonuç
   listesindeki firma adlarını ve web sitelerini çıkar. Topladıklarını
   `sirket,site` sütunlu bir CSV'ye yaz (ör. `leads/places.csv`).
   (Google Maps HTML'i dinamik yüklenir; WebFetch her zaman tam sonuç
   döndürmeyebilir — o durumda Places API'li A yolunu öner.)

3. **E-posta çıkar.** `places.csv`'deki `site` sütununu `sites.txt`'e çıkar, sonra:

   ```bash
   python3 scripts/extract_emails.py --file leads/sites.txt --out leads/emails.csv
   ```

4. **Birleştir + tekilleştir.** A yolundaki 4. adımla aynı:
   `sirket,site,email` ara CSV → `dedup_export.py` → `leads/leads.csv`.

## Scriptler

| Script | Görev |
|--------|-------|
| `generate_search_queries.py` | Anahtar kelime + bölge listesi → Google Maps arama URL'leri |
| `scrape_places.py` | Places API (Text Search + Details) → şirket + web sitesi |
| `extract_emails.py` | Web siteleri → e-posta (ana sayfa + iletişim sayfaları, regex) |
| `dedup_export.py` | Ham CSV'ler → tekilleştirilmiş, temiz `leads.csv` |

Her script `--help` destekler. Ayrıntılı komut örnekleri için `KULLANIM.md`.

## Sonuç nereye yazılır

Varsayılan olarak çalışma dizininde `leads/leads.csv`. Kullanıcı başka bir yol
verirse oraya. Nihai dosya sütunları: `sirket,site,email`.

## Kurallar

- API anahtarları ASLA koda gömülmez; `GOOGLE_MAPS_API_KEY` ortam değişkeninden
  okunur. Anahtar yoksa script net hata verip nazikçe çıkar.
- Nazik scrape: timeout, gerçek User-Agent, istekler arası bekleme. İstekleri
  hızlandırmak için kullanıcı `--delay 0` verebilir ama önerilmez.
- Doğrudan Maps HTML scrape yerine mümkünse Places API kullan (yasal + güvenilir).
- Kullanıcıya toplanan e-postaların izinli pazarlama (KVKK/GDPR) kapsamında
  kullanılması gerektiğini hatırlat.
