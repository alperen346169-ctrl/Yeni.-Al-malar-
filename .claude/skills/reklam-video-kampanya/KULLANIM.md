# reklam-video-kampanya — Kullanım

Bir ürün/marka brief'inden reklam kampanyası paketi üretir: 3 reklam metni
varyasyonu, 0-30 sn video script'i, 3-5 görsel üretim prompt'u ve slogan seti.
Çıktı hem `campaign.json` (makine-okur) hem `campaign.md` (insan-okur) olarak
yazılır.

## Gereksinimler

- Python 3.9+
- Anthropic Python paketi:

  ```
  pip install anthropic
  ```

  (ya da `pip install -r requirements.txt`)

- Bir Anthropic API anahtarı. Anahtarı almak için: <https://console.anthropic.com>
  → Settings → API Keys → yeni anahtar oluştur. Anahtarı ortam değişkeni olarak
  ver, koda yazma:

  ```
  export ANTHROPIC_API_KEY="sk-ant-..."
  ```

## Adım adım

### 1. Brief'i doldur

Örnek şablonu üret:

```
python3 scripts/render_brief_template.py --out brief.json
```

`brief.json` içindeki alanları kendi ürününe göre doldur:

```json
{
  "urun": "AroBrew",
  "kategori": "akıllı kahve makinesi",
  "hedef_kitle": "evden çalışan 25-40 yaş profesyoneller",
  "ozellikler": ["tek dokunuşla demleme", "telefondan kontrol", "sessiz çalışma"],
  "ton": "sıcak, güven veren, sade",
  "dil": "tr"
}
```

Kullanmadığın alanları silebilirsin. En az `urun` ya da bir `aciklama` alanı
bulunmalı.

### 2. Çalıştır

Brief dosyasından:

```
python3 scripts/generate_campaign.py --brief brief.json --out ./cikti
```

Ya da brief dosyası olmadan, doğrudan argümanlarla:

```
python3 scripts/generate_campaign.py \
  --product "AroBrew" \
  --category "akıllı kahve makinesi" \
  --audience "evden çalışan profesyoneller" \
  --features "tek dokunuşla demleme, telefondan kontrol" \
  --tone "sıcak, güven veren" \
  --language tr \
  --out ./cikti
```

### 3. Örnek çıktı (API'siz deneme)

API anahtarın yoksa ya da önce akışı görmek istiyorsan `--dry-run` ekle. API
çağrısı yapmadan örnek bir kampanya üretir:

```
python3 scripts/generate_campaign.py --brief brief.json --dry-run
```

Çıktı olarak `cikti/campaign.md` içinde şunları görürsün: sloganlar, üç reklam
metni varyasyonu, sahne sahne video script'i ve görsel prompt'ları.

## Görsel prompt'larını nasıl kullanırsın

`campaign.md` içindeki her görsel prompt'u bir kod bloğu içinde İngilizce olarak
verilir. Bu prompt'ları **herhangi bir görsel üretim modeline** doğrudan
yapıştırabilirsin:

- Midjourney (`/imagine` sonrası)
- DALL·E / ChatGPT görsel
- Stable Diffusion (Automatic1111, ComfyUI vb.)
- Higgsfield, Ideogram, Leonardo vb.

Prompt'lar kompozisyon, ışık, arka plan ve stil detayı içerir; ürün adını
değiştirerek varyasyon üretebilirsin.

## Yararlı bayraklar

| Bayrak         | Açıklama                                              |
| -------------- | ---------------------------------------------------- |
| `--brief`      | Brief dosyası (.json ya da .txt).                    |
| `--product`    | Ürün / marka adı.                                    |
| `--audience`   | Hedef kitle.                                         |
| `--tone`       | İstenen ton.                                         |
| `--language`   | Metin dili (varsayılan `tr`).                        |
| `--model`      | Anthropic modeli (varsayılan `claude-sonnet-5`).     |
| `--out`        | Çıktı klasörü.                                        |
| `--dry-run`    | API çağrısı yapmadan örnek çıktı.                    |

Tüm seçenekler için: `python3 scripts/generate_campaign.py --help`
