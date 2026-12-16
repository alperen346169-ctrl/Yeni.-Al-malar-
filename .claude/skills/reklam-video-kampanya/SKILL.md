---
name: reklam-video-kampanya
description: >
  Use when the user wants to generate a full ad/video campaign (ad copy variations,
  short video script, image-generation prompts, slogans) from a product or brand
  brief — without N8N. Triggers: "reklam kampanyası hazırla", "reklam metni üret",
  "video script yaz", "ürün için reklam", "görsel prompt üret", "kampanya oluştur".
---

# reklam-video-kampanya

Bir ürün ya da marka brief'inden **baştan sona bir reklam kampanyası paketi**
üretir. Pahalı bir reklam ajansına gitmeden, yapay zekayla hızlı ve ucuz reklam
içeriği çıkarmak için tasarlandı. (Bu, bir N8N "campaign / video" otomasyonunun
Claude Code ile çalışan eşdeğeridir.)

## Ne üretir

Tek bir brief'ten şu paketi çıkarır:

- **3 reklam metni varyasyonu** — her biri hook / gövde / CTA yapısında.
- **Kısa video script'i** — 0-30 saniye, sahne sahne (görüntü + seslendirme).
- **3-5 görsel üretim prompt'u** — bir görsel modeline (Midjourney, DALL·E,
  Stable Diffusion, Higgsfield vb.) doğrudan verilebilecek İngilizce, detaylı
  prompt'lar.
- **Başlık / slogan seti** — 3-5 kısa slogan.

Çıktı iki dosyaya yazılır: makine-okur `campaign.json` ve insan-okur
`campaign.md`.

## Ne zaman devreye girer

Kullanıcı bir ürün/marka için reklam içeriği istediğinde: "reklam kampanyası
hazırla", "şu ürün için reklam metni ve video script üret", "görsel prompt'ları
da çıkar" gibi taleplerde. Girdi bir ürün/marka (ad, ne olduğu, hedef kitle,
ton); çıktı yukarıdaki kampanya paketidir.

## Adım adım akış (Claude Code'un izleyeceği)

1. **Brief'i oluştur ya da al.**
   - Kullanıcının hazır bir brief'i yoksa şablon üret:
     `python3 scripts/render_brief_template.py --out brief.json`
     Sonra alanları kullanıcının verdiği bilgilerle doldur.
   - Kullanıcı bilgileri sohbette verdiyse doğrudan `generate_campaign.py`
     argümanlarını (`--product`, `--category`, `--audience`, `--features`,
     `--tone`, `--language`) kullanabilirsin — brief dosyası şart değil.

2. **Kampanyayı üret.**
   - Brief dosyasından:
     `python3 scripts/generate_campaign.py --brief brief.json --out ./cikti`
   - Ya da argümanlarla:
     `python3 scripts/generate_campaign.py --product "AroBrew" --category "Kahve makinesi" --audience "Evden çalışanlar" --tone "sıcak" --out ./cikti`
   - API anahtarı yoksa ya da önce akışı görmek istiyorsan `--dry-run` ekle;
     API çağrısı yapılmadan örnek çıktı üretir.

3. **Çıktıyı gözden geçir.**
   - `cikti/campaign.md` dosyasını oku, kullanıcıya kısa bir özet ver.
   - Görsel prompt'larını kullanıcının seçtiği görsel modeline yapıştırabilmesi
     için `campaign.md` içindeki kod bloklarını göster.

## Güvenlik notu

API anahtarı **yalnızca `ANTHROPIC_API_KEY` ortam değişkeninden** okunur; koda
gömülmez. Anahtar tanımlı değilken `--dry-run` dışında çalıştırma net bir hata
verir. Kurulum ve anahtar alma adımları için `KULLANIM.md`'ye bak.

## Model

Varsayılan model `claude-sonnet-5`. Gerekirse `--model` ile değiştirilebilir.
Yapılandırılmış çıktı, Anthropic Messages API'sinin tool-use (araç kullanımı)
şemasıyla alınır; böylece yanıt güvenilir biçimde parse edilir.
