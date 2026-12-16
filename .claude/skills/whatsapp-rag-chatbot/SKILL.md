---
name: whatsapp-rag-chatbot
description: >
  Use when the user wants a RAG chatbot over their own documents (legal files,
  product catalog, company docs) — index, retrieve, answer, optionally serve on
  WhatsApp — without N8N. Triggers: "kendi dokümanlarımla chatbot", "RAG kur",
  "dosyalarım üzerinde soru-cevap", "WhatsApp botu", "ürün kataloğu chatbotu".
---

# WhatsApp RAG Chatbot

Kullanıcının **kendi verisi** üzerinde çalışan bir soru-cevap (RAG) botu kurar:
dokümanları indeksle → soruya en alakalı parçaları getir → Claude ile cevapla →
(isteğe bağlı) WhatsApp'a bağla. N8N gerekmez; hepsi çalışan Python scriptleri.

## Ne zaman devreye girer

Kullanıcı şunları istediğinde:
- "Kendi PDF/dosyalarımla konuşan bir chatbot istiyorum."
- "Şirket dokümanlarım üzerinde RAG kur."
- "Ürün kataloğumdan doğru ürünü getiren bir bot."
- "WhatsApp'tan soru sorulunca dosyalarımdan cevap versin."

## Mimari (kısaca)

1. **Yerel embedding** — `sentence-transformers` (`all-MiniLM-L6-v2`). Ücretsiz,
   API'siz, makinede çalışır. İndeksleme için hiçbir anahtar gerekmez.
2. **Taşınabilir vektör deposu** — chunk metinleri + embedding'ler tek bir
   `.npz` dosyasında. Harici vektör servisi yok. Arama cosine similarity ile.
3. **Cevaplama** — Anthropic Claude (`claude-sonnet-5`; gerekirse
   `claude-haiku-4-5-20251001`). Anahtar `ANTHROPIC_API_KEY` env var'dan.

## Claude Code'un izleyeceği adım adım akış

Kod `scripts/` altında hazır. Sırasıyla:

1. **Bağımlılıkları kur** (bir kez):
   `pip install -r requirements.txt`
2. **İndeksle** — kullanıcının dokümanları bir klasördeyse:
   `python scripts/index_docs.py <klasor> --out kb.npz`
   Bu adım **API anahtarı gerektirmez** (yerel embedding).
3. **Test et (anahtarsız)** — retrieval doğru mu:
   `python scripts/query.py "örnek soru" --no-llm`
   En alakalı chunk'ları yazdırır; RAG'in doğru parçaları bulduğunu doğrular.
4. **Cevapla (Claude ile)** — `ANTHROPIC_API_KEY` ayarlıyken:
   `python scripts/query.py "gerçek soru"`
5. **(Opsiyonel) WhatsApp'a bağla** — `scripts/whatsapp_webhook.py`. Meta Cloud
   API webhook'u için minimal Flask sunucusu. `WHATSAPP_TOKEN`,
   `WHATSAPP_PHONE_ID`, `WHATSAPP_VERIFY_TOKEN` env var'larını ister.

> Chunking, top-k ve model seçenekleri `--help` ile ayarlanabilir:
> `python scripts/index_docs.py --help`, `python scripts/query.py --help`.

## Güvenlik notları

- **Yalnız bağlamdan cevap.** Sistem promptu modele "verilen `<baglam>` dışına
  çıkma, yoksa 'bilmiyorum' de" der (halüsinasyona karşı).
- **Prompt injection'a karşı.** Getirilen doküman içeriği kullanıcı bağlamı
  olarak AYRI verilir, sistem talimatına gömülmez; içerikteki yönergeler komut
  olarak yorumlanmaz.
- **API anahtarı asla koda gömülmez.** `ANTHROPIC_API_KEY` env var'dan okunur;
  yoksa `query.py --no-llm` ile anahtarsız retrieval testi yapılabilir.
- **WhatsApp token'ları da env var'dan** okunur, koda gömülmez.

## İki örnek senaryo

**1. Hukuk bürosu dosyaları.** Büronun yıllardır biriktirdiği mevzuat, dilekçe
ve içtihat metinlerini (`.pdf`/`.txt`) bir klasöre koy → `index_docs.py` ile
indeksle → "Bu davada X maddesi uygulanır mı?" gibi sorular Claude tarafından
yalnızca büronun kendi dosyalarına dayanarak cevaplanır.

**2. E-ticaret ürün kataloğu.** 10.000 ürünün açıklamalarını (`.md`/`.txt`)
indeksle → "Şöyle bir oturma odam var, hangi ürün uygun?" sorusunda retrieval
en alakalı ürün açıklamalarını getirir, Claude doğru ürünü önerir. WhatsApp
webhook'una bağlanarak müşteri hizmeti botu olarak çalışabilir.
