# Reklam ajanı kurulumu · Bizim Telefoncu

Videodaki 4 adımın bu depodaki karşılığı. Adım 3 ve 4 hazır, Adım 1 ve 2 senin hesabınla bağlanmalı.

## Adım 1 · Meta reklam hesabını bağla (senin yapman gerekiyor)
Meta'nın resmi Ads MCP sunucusu: `https://mcp.facebook.com/ads` (açık beta, her hesapta açık olmayabilir).

1. Claude Desktop veya claude.ai › Ayarlar › Bağlayıcılar (Connectors) › **Özel bağlayıcı ekle**.
2. Ad: `Meta Ads`, adres: `https://mcp.facebook.com/ads`.
3. Facebook ile giriş yap, Bizim Telefoncu'nun reklam hesabını, sayfasını ve Instagram hesabını seç.
4. Claude'a "Meta reklam hesabımı listele" yaz. Hesap görünüyorsa bağlantı tamam.

Resmi bağlayıcı hesabında açık değilse alternatif: claude.ai bağlayıcı dizinindeki **Adspirer Social Ads** veya **Windsor.ai for Paid Media**.

Görseller: reklamda kullanılacak dosyaları `reklam/medya/` klasörüne koy (bkz. oradaki README).

## Adım 2 · Google Ads (tarayıcı ile)
Google Ads için resmi bağlayıcı yok. Claude Desktop'ta **Claude in Chrome** eklentisini kur, Chrome'da ads.google.com'a kendin giriş yap. Ajan, açık oturum üzerinden paneli okur ve onayınla değişiklik yapar. Bu yalnızca kendi bilgisayarında çalışır, bulut oturumunda çalışmaz.

## Adım 3 · Yetenekler (hazır)
`.claude/skills/` altında, Claude Code bu depoda açıldığında otomatik yüklenir:

| Yetenek | Ne zaman |
|---|---|
| `meta-kampanya-kurulumu` | "Reklam kur", "kampanya aç". Önce keşif soruları sorar, kampanyayı duraklatılmış kurar. |
| `meta-reklam-analizi` | "Reklamlar nasıl gidiyor". Yorulan reklamı, boşa harcamayı bulur. |
| `google-ads-panel` | "Google reklamı". Tarayıcıdan panel yönetimi. |
| `reklam-raporu` | "Haftalık rapor". Sade rapor yazar, paneli günceller. |

Hepsi `reklam/ISLETME_PROFILI.md` dosyasını temel alır. Bütçe, hedef bölge gibi bilgiler değişince orayı güncelle.

**Güvenlik kuralı:** Ajan hiçbir reklamı onaysız yayına almaz, bütçeyi onaysız artırmaz, ödeme ayarlarına dokunmaz.

## Adım 4 · Kontrol paneli (hazır)
`reklam/panel/index.html`: harcama, WhatsApp konuşması, arama ve yol tarifi, kişi başı maliyet ve kampanya tablosu tek ekranda.
- Veri `reklam/panel/veri.json` dosyasından gelir. Şu an **örnek veri** var.
- `reklam-raporu` her çalıştığında `veri.json` dosyasını günceller, sonra `python3 reklam/panel/gomulu_guncelle.py` çalıştırır.
