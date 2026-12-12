---
name: reklam-raporu
description: Bizim Telefoncu için Meta ve Google reklamlarının haftalık veya aylık sade raporunu hazırlar ve kontrol panelinin verisini günceller. "Rapor", "haftalık özet", "bu ay ne kadar harcadık", "patrona gönderilecek rapor" denince kullan.
---

# Reklam raporu · Bizim Telefoncu

Önce `reklam/ISLETME_PROFILI.md` dosyasını oku.

## Veri
- Meta: Meta Ads MCP (bağlıysa) veya kullanıcının verdiği CSV.
- Google: `google-ads-panel` yeteneğiyle tarayıcıdan veya kullanıcının verdiği CSV.
- Satış ve mağaza verisi varsa (kaç kişi reklamla geldi, kaç satış) kullanıcıdan iste. Yoksa uydurma, "bilinmiyor" yaz.
- Veri eksikse eksik olanı açıkça belirt, tahmin etme.

## Rapor biçimi (işletme sahibi için)
Teknik terim kullanma, kullanırsan parantez içinde açıkla. En fazla 1 sayfa.

```
# Reklam raporu · <dönem>

**Özet:** <toplam harcama> ₺ harcandı. WhatsApp'a <n> kişi yazdı, <n> kişi aradı,
<n> kişi yol tarifi aldı. Kişi başı maliyet <x> ₺ (önceki dönem <y> ₺).

| | Meta | Google | Toplam |
|---|---|---|---|
| Harcama | | | |
| WhatsApp konuşması | | | |
| Arama | | | |
| Yol tarifi | | | |
| Kişi başı maliyet | | | |

**Mağaza bazında:** Pendik … / Tuzla …
**En iyi reklam:** <ad> (neden)
**Durdurulan / değiştirilen:** …
**Gelecek dönem önerisi:** en fazla 3 madde
```

## Kaydetme
1. Raporu `reklam/raporlar/YYYY-AA-GG-rapor.md` dosyasına yaz.
2. `reklam/panel/veri.json` dosyasını güncelle: `ornek` (gerçek veride `false`), `not`, `guncelleme`, `donem`, `onceki_donem`, `gunluk`, `kampanyalar` alanları (biçim için dosyanın kendisine bak). Sonra `python3 reklam/panel/gomulu_guncelle.py` çalıştır. Panel bu veriyi okur.
3. Kullanıcı isterse raporu WhatsApp'a yapıştırılabilir kısa metin olarak da ver (5–6 satır, ölçülü emoji).
