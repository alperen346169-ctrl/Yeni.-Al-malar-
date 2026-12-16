# Kullanım Kılavuzu — WhatsApp RAG Chatbot

Kendi dokümanların (PDF, metin, markdown) üzerinde soru-cevap yapan bir bot.
Dosyalarını bir yapay zekaya verirsin, o da yalnızca senin verine dayanarak
cevap üretir. N8N gibi bir araca gerek yok; birkaç Python scripti yeterli.

## Nasıl çalışır (3 adım)

1. **İndeksle** — dosyaların okunur, küçük parçalara bölünür, sayısallaştırılır
   (embedding) ve tek bir `kb.npz` dosyasına kaydedilir. Bu adım tamamen yerel,
   ücretsiz ve **API anahtarı gerektirmez.**
2. **Sor** — sorun en alakalı parçalarla eşleştirilir (retrieval).
3. **Cevapla** — bulunan parçalar Claude'a verilir, cevap üretilir.

## Gereksinimler

- Python 3.9+
- Bağımlılıklar:
  ```bash
  pip install -r requirements.txt
  ```
- Cevap üretmek için bir **Anthropic API anahtarı** (indeksleme/retrieval için
  gerekmez).

### Anthropic API anahtarı nasıl alınır

1. https://console.anthropic.com adresine gir, hesabını oluştur.
2. **API Keys** bölümünden yeni bir anahtar oluştur.
3. Anahtarı ortam değişkeni olarak ayarla (koda yazma):
   ```bash
   export ANTHROPIC_API_KEY="sk-ant-..."
   ```

## Adım adım örnek

### 1. Dokümanlarını bir klasöre koy

```
belgelerim/
├── iade-politikasi.md
├── sozlesme.pdf
└── sss.txt
```
Desteklenen türler: `.txt`, `.md`, `.pdf`.

### 2. İndeksle (anahtarsız, yerel)

```bash
python scripts/index_docs.py ./belgelerim
```
Çıktı: `kb.npz` (vektör deposu). Örnek:
```
  iade-politikasi.md: 3 parca
  sozlesme.pdf: 41 parca
  sss.txt: 12 parca
Kaydedildi: kb.npz  (56 parca)
```
İlk çalıştırmada embedding modeli (~90 MB) bir kez indirilir.

### 3. Önce anahtarsız test et (retrieval doğru mu?)

```bash
python scripts/query.py "iade süresi kaç gün?" --no-llm
```
En alakalı parçaları skorlarıyla listeler — bot doğru yeri buluyor mu görürsün.

### 4. Gerçek cevabı al (Claude ile)

```bash
export ANTHROPIC_API_KEY="sk-ant-..."
python scripts/query.py "iade süresi kaç gün?"
```
Örnek çıktı:
```
Dokumanlara gore iade suresi, urun teslim alindiktan sonra 14 gundur.
Kullanilmamis ve ambalaji bozulmamis urunler icin gecerlidir.
```
Cevap dokümanlarda yoksa bot uydurmaz:
```
Bu konuda elimdeki dokumanlarda bilgi yok.
```

### Ayarlar

```bash
# Daha ucuz/hizli model, daha fazla parca getir:
python scripts/query.py "sorum" --model claude-haiku-4-5-20251001 --top-k 6

# Farkli parca boyutuyla yeniden indeksle:
python scripts/index_docs.py ./belgelerim --chunk-size 1000 --overlap 200
```
Tüm seçenekler için `--help` kullan.

## (Opsiyonel) WhatsApp'a bağlama

Botu WhatsApp'tan erişilebilir yapmak için `scripts/whatsapp_webhook.py` küçük
bir Flask sunucusu sunar. Bunun için **Meta WhatsApp Cloud API** kurulumu gerekir:

1. https://developers.facebook.com üzerinde bir uygulama + WhatsApp ürünü kur.
2. Bir **kalıcı erişim token'ı** ve **telefon numarası kimliği (phone number ID)** al.
3. Ortam değişkenlerini ayarla:
   ```bash
   export ANTHROPIC_API_KEY="sk-ant-..."
   export WHATSAPP_TOKEN="EAAB..."          # Meta erisim token'i
   export WHATSAPP_PHONE_ID="1234567890"    # gonderim icin telefon kimligi
   export WHATSAPP_VERIFY_TOKEN="gizli-dogrulama-dizeniz"  # kendin belirlersin
   ```
4. Sunucuyu başlat:
   ```bash
   python scripts/whatsapp_webhook.py       # 0.0.0.0:8000 dinler
   ```
5. Sunucuyu internete aç (ör. `ngrok http 8000`) ve Meta panelinde webhook
   URL'sini `https://<adres>/webhook`, doğrulama token'ını
   `WHATSAPP_VERIFY_TOKEN` ile aynı gir.

Gelen **metin** mesajları otomatik cevaplanır. Ses ve görsel işleme şimdilik
kapsam dışıdır (kodda yol gösteren `TODO` notları var).

## Güvenlik

- API anahtarları ve WhatsApp token'ları **kodda değil**, ortam değişkenlerinde.
- Bot **yalnızca senin dokümanlarından** cevap verir; bağlamda olmayan şeyi
  uydurmaz. Doküman içeriği modele veri olarak verilir, komut olarak değil.
