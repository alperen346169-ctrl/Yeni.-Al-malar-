#!/usr/bin/env python3
"""whatsapp_webhook.py — WhatsApp Cloud API (Meta) için minimal Flask webhook.

WhatsApp'tan gelen METİN mesajını alır, rag_core ile dokümanlar üzerinde
cevaplar ve cevabı WhatsApp Cloud API üzerinden geri gönderir.

OPSİYONELDİR — RAG hattının çalışması için gerekmez; sadece botu WhatsApp'a
bağlamak isteyenler içindir. Bu dosya çalıştırılmasa da import edilebilir /
py_compile'dan geçer (ağır importlar fonksiyon içindedir).

Gerekli ortam değişkenleri (KODA GÖMÜLMEZ):
    ANTHROPIC_API_KEY       Claude API anahtarı (rag_core kullanır)
    WHATSAPP_TOKEN          Meta Cloud API kalıcı erişim token'ı
    WHATSAPP_PHONE_ID       Gönderim için telefon numarası kimliği
    WHATSAPP_VERIFY_TOKEN   Webhook doğrulaması için kendi belirlediğin dize
    RAG_STORE               (opsiyonel) vektör deposu yolu, varsayılan kb.npz

Çalıştırma:
    export ANTHROPIC_API_KEY=... WHATSAPP_TOKEN=... WHATSAPP_PHONE_ID=... \
           WHATSAPP_VERIFY_TOKEN=...
    python whatsapp_webhook.py      # http://0.0.0.0:8000 dinler

Meta webhook'unu bu sunucunun public URL'sine (ör. ngrok) yönlendir.
"""
from __future__ import annotations

import os

# Meta Graph API sürümü (güncel stabil).
GRAPH_API_VERSION = "v25.0"
WHATSAPP_API_BASE = "https://graph.facebook.com"

# Vektör deposu yolu (env ile geçersiz kılınabilir).
STORE_PATH = os.environ.get("RAG_STORE", "kb.npz")


def create_app():
    """Flask uygulamasını kurar ve döndürür.

    Flask/rag_core importları bu fonksiyon içinde tutulur ki modül,
    bağımlılıklar kurulu olmadan da import edilebilsin (py_compile geçer).
    """
    import requests
    from flask import Flask, request

    import rag_core

    app = Flask(__name__)

    # Vektör deposu bir kez yüklenir; her istekte yeniden okunmaz.
    _store_cache: dict[str, object] = {}

    def get_store():
        if "store" not in _store_cache:
            _store_cache["store"] = rag_core.load_store(STORE_PATH)
        return _store_cache["store"]

    def send_whatsapp_text(to_number: str, text: str) -> None:
        """WhatsApp Cloud API ile bir metin mesajı gönderir."""
        token = os.environ.get("WHATSAPP_TOKEN")
        phone_id = os.environ.get("WHATSAPP_PHONE_ID")
        if not token or not phone_id:
            app.logger.error("WHATSAPP_TOKEN / WHATSAPP_PHONE_ID ayarli degil.")
            return

        url = f"{WHATSAPP_API_BASE}/{GRAPH_API_VERSION}/{phone_id}/messages"
        payload = {
            "messaging_product": "whatsapp",
            "recipient_type": "individual",
            "to": to_number,
            "type": "text",
            "text": {"body": text},
        }
        headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
        }
        resp = requests.post(url, json=payload, headers=headers, timeout=30)
        if resp.status_code >= 400:
            app.logger.error("WhatsApp gonderim hatasi %s: %s", resp.status_code, resp.text)

    @app.get("/webhook")
    def verify():
        """Meta webhook doğrulaması (ilk kurulumda çağrılır)."""
        mode = request.args.get("hub.mode")
        token = request.args.get("hub.verify_token")
        challenge = request.args.get("hub.challenge")
        expected = os.environ.get("WHATSAPP_VERIFY_TOKEN")

        if mode == "subscribe" and token and token == expected:
            return challenge or "", 200
        return "Dogrulama basarisiz", 403

    @app.post("/webhook")
    def incoming():
        """Gelen mesajı işler ve cevabı geri gönderir."""
        data = request.get_json(silent=True) or {}
        for message, sender in _iter_messages(data):
            _handle_message(message, sender)
        # Meta tekrar denemesin diye her zaman 200 don.
        return "", 200

    def _iter_messages(data: dict):
        """Webhook gövdesinden (mesaj, gonderen) çiftlerini çıkarır."""
        for entry in data.get("entry", []):
            for change in entry.get("changes", []):
                value = change.get("value", {})
                for message in value.get("messages", []):
                    sender = message.get("from")
                    if sender:
                        yield message, sender

    def _handle_message(message: dict, sender: str) -> None:
        """Tek bir gelen mesajı işler."""
        msg_type = message.get("type")

        if msg_type == "text":
            question = message.get("text", {}).get("body", "").strip()
            if not question:
                return
            try:
                reply = rag_core.answer_question(question, get_store())
            except Exception as exc:  # cevabi ureten katman hata verirse kullaniciyi bilgilendir
                app.logger.exception("Cevap uretilemedi: %s", exc)
                reply = "Uzgunum, su an cevap uretemiyorum. Lutfen daha sonra tekrar dene."
            send_whatsapp_text(sender, reply)
            return

        # TODO: Ses (audio) ve gorsel (image) islemesi kapsam disi. Yol haritasi:
        #   audio -> Meta Media API'den indir -> konusma-metin (STT) -> question
        #   image -> Meta Media API'den indir -> Claude vision ile acikla/analiz et
        # Simdilik desteklenmeyen turler icin nazik bir yanit don:
        send_whatsapp_text(
            sender,
            "Su an yalnizca metin mesajlarini yanitlayabiliyorum.",
        )

    return app


def main() -> int:
    app = create_app()
    port = int(os.environ.get("PORT", "8000"))
    app.run(host="0.0.0.0", port=port)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
