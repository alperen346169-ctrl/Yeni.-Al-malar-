# Google Maps Lead Scraper — Kullanım

Bir sektör ve şehir için Google Maps'ten **potansiyel müşteri (lead) listesi**
çıkarır: şirket adı, web sitesi ve e-posta. Reklam bütçesi gerektirmez;
Google Maps'te yer alan her sektöre (klinik, kafe, restoran, mobilyacı,
süpermarket, e-ticaret, üretici, yerel hizmet...) uygulanır.

Videodaki N8N otomasyonunun Claude Code karşılığıdır. Akış:
**bölge bölge Google Maps araması → web sitesi → e-posta → tekilleştir → CSV.**

## Gereksinimler

- Python 3.9+
- `requests` paketi:

  ```bash
  pip install requests
  # veya
  pip install -r requirements.txt
  ```

- (Opsiyonel, önerilen) **Google Places API anahtarı** — tam otomatik yol için.

### Google Places API anahtarı nasıl alınır (kısaca)

1. <https://console.cloud.google.com> → bir proje oluştur.
2. "Places API"yi etkinleştir (Enable).
3. Credentials → "Create credentials" → API key.
4. Anahtarı ortam değişkeni olarak tanımla (koda yazma):

   ```bash
   export GOOGLE_MAPS_API_KEY="buraya-anahtarınız"
   ```

Anahtar yoksa da çalışır; o zaman API'siz (WebFetch/yarı-manuel) yol kullanılır.
Doğrudan Maps HTML scrape kırılgan ve anti-bot riski taşıdığı için, çok sayıda
lead için Places API önerilir.

## Kullanım — Claude Code'a ne yazarsınız

Claude Code'u bir klasörde açıp doğal dille isteyin; yetenek kendiliğinden devreye girer:

- *"İstanbul'daki diş kliniklerinin e-postalarını çıkar."*
- *"Ankara'daki kafelerin şirket + web sitesi + mail listesini çıkar."*
- *"Şu sektör için Google Maps'ten potansiyel müşteri listesi hazırla."*

Places API anahtarınız tanımlıysa Claude Code tam otomatik yolu kullanır;
yoksa arama URL'lerini üretip web sitelerini/e-postaları toplar.

## Kullanım — komut satırından elle

### 1. Arama URL'leri üret (bölge bölge)

```bash
# İstanbul'un 39 ilçesi varsayılan olarak gömülü:
python3 scripts/generate_search_queries.py "diş kliniği" --out queries.csv

# Başka şehir / kendi bölge listeniz:
python3 scripts/generate_search_queries.py "kafe" --regions-file bolgeler.txt --city Ankara
```

`bolgeler.txt` her satırda bir bölge içerir (# ile başlayan satırlar yorumdur).

### 2. (Places API varsa) Şirket + web sitesi çıkar

```bash
export GOOGLE_MAPS_API_KEY="..."
python3 scripts/scrape_places.py "diş kliniği Kadıköy İstanbul" --out places.csv
```

### 3. Web sitelerinden e-posta çıkar

```bash
# Her satırda bir web sitesi olan sites.txt:
python3 scripts/extract_emails.py --file sites.txt --pattern info@ --out emails.csv

# Filtre olmadan tüm e-postaları topla:
python3 scripts/extract_emails.py --file sites.txt --out emails.csv
```

### 4. Tekilleştir ve temiz listeye dök

```bash
python3 scripts/dedup_export.py raw_leads.csv --out leads.csv
```

Aynı e-posta veya (isterseniz `--dedup-key site` ile) aynı site bir kez tutulur;
boş ve geçersiz e-postalı satırlar elenir.

Her script `--help` ile tüm seçeneklerini gösterir.

## Çıktı neye benzer

`leads.csv`:

```csv
sirket,site,email
Akademi Diş Kliniği,https://akademidis.com,info@akademidis.com
Kadıköy Ağız ve Diş Sağlığı,https://kadikoydis.com.tr,iletisim@kadikoydis.com.tr
Beşiktaş Dental,https://besiktasdental.com,info@besiktasdental.com
```

## Not (yasal / anti-bot)

- Toplanan e-postalar KVKK/GDPR kapsamında **izinli pazarlama** kurallarına göre
  kullanılmalıdır. Spam gönderimi yasal sorumluluk doğurur.
- Doğrudan Google Maps scrape yerine **Places API** kullanmak hem yasal hem
  güvenilirdir (anti-bot engeli, ban riski yoktur).
- Scriptler nazik davranır: timeout, gerçek User-Agent, istekler arası bekleme.
  İstek hızını çok artırmayın; hedef sunuculara ve API kotanıza saygılı olun.
