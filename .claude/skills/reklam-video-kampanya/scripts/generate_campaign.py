#!/usr/bin/env python3
"""Ürün/marka brief'inden baştan sona bir reklam kampanyası paketi üretir.

Girdi olarak bir ürün/marka bilgisi alır (ad, kategori, hedef kitle, öne çıkan
özellikler, ton, dil) ve Anthropic Claude API ile yapılandırılmış bir reklam
kampanyası üretir:

  - 3 farklı reklam metni varyasyonu (hook / gövde / CTA)
  - Kısa video script'i (0-30 sn, sahne sahne: görüntü + seslendirme)
  - 3-5 görsel üretim prompt'u (İngilizce, bir görsel modeline verilebilecek düzeyde)
  - Başlık / slogan seti

Çıktı iki dosya olarak yazılır: makine-okur `campaign.json` ve insan-okur
`campaign.md`.

Kullanım (örnekler):

    # Brief dosyasından (önerilen)
    python3 generate_campaign.py --brief brief.json --out ./cikti

    # Argümanlarla
    python3 generate_campaign.py \\
        --product "AroBrew" --category "Kahve makinesi" \\
        --audience "Evden çalışan profesyoneller" --tone "sıcak, güven veren" \\
        --language tr --out ./cikti

    # API çağrısı yapmadan örnek/şablon çıktı (anahtar gerektirmez)
    python3 generate_campaign.py --brief brief.json --dry-run

Güvenlik: API anahtarı yalnızca ANTHROPIC_API_KEY ortam değişkeninden okunur;
koda gömülmez.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path
from typing import Any

# Anthropic Messages API modeli. Kullanıcı --model ile değiştirebilir.
DEFAULT_MODEL = "claude-sonnet-5"
DEFAULT_MAX_TOKENS = 8000

# Claude'un doldurması istenen yapılandırılmış çıktı şeması. Tool use (araç
# kullanımı) ile bu şemayı zorunlu kılıyoruz ki yanıt güvenilir parse edilsin.
CAMPAIGN_TOOL = {
    "name": "reklam_kampanyasi",
    "description": (
        "Bir ürün/marka brief'inden üretilen tam reklam kampanyası paketini "
        "yapılandırılmış olarak döndürür. Tüm alanları doldur."
    ),
    "input_schema": {
        "type": "object",
        "properties": {
            "sloganlar": {
                "type": "array",
                "description": "3-5 kısa, akılda kalıcı başlık/slogan.",
                "items": {"type": "string"},
            },
            "reklam_metinleri": {
                "type": "array",
                "description": "3 farklı reklam metni varyasyonu.",
                "items": {
                    "type": "object",
                    "properties": {
                        "hook": {
                            "type": "string",
                            "description": "Dikkat çeken ilk cümle.",
                        },
                        "govde": {
                            "type": "string",
                            "description": "Faydayı anlatan ana metin.",
                        },
                        "cta": {
                            "type": "string",
                            "description": "Harekete geçirici kapanış çağrısı.",
                        },
                    },
                    "required": ["hook", "govde", "cta"],
                },
            },
            "video_script": {
                "type": "object",
                "description": "0-30 saniyelik kısa video script'i.",
                "properties": {
                    "sure_saniye": {
                        "type": "integer",
                        "description": "Toplam süre (saniye), 30'u geçmemeli.",
                    },
                    "sahneler": {
                        "type": "array",
                        "description": "Sahne sahne görüntü ve seslendirme.",
                        "items": {
                            "type": "object",
                            "properties": {
                                "sahne_no": {"type": "integer"},
                                "goruntu": {
                                    "type": "string",
                                    "description": "Ekranda ne görünüyor.",
                                },
                                "seslendirme": {
                                    "type": "string",
                                    "description": "Voice-over / diyalog metni.",
                                },
                            },
                            "required": ["sahne_no", "goruntu", "seslendirme"],
                        },
                    },
                },
                "required": ["sure_saniye", "sahneler"],
            },
            "gorsel_promptlari": {
                "type": "array",
                "description": (
                    "3-5 detaylı görsel üretim prompt'u. İngilizce olabilir; bir "
                    "görsel modeline doğrudan verilebilecek düzeyde detaylı."
                ),
                "items": {
                    "type": "object",
                    "properties": {
                        "tur": {
                            "type": "string",
                            "description": "product / lifestyle / ad gibi kısa etiket.",
                        },
                        "prompt": {
                            "type": "string",
                            "description": "Görsel modeline verilecek detaylı prompt.",
                        },
                    },
                    "required": ["tur", "prompt"],
                },
            },
        },
        "required": [
            "sloganlar",
            "reklam_metinleri",
            "video_script",
            "gorsel_promptlari",
        ],
    },
}

SYSTEM_PROMPT = (
    "Sen deneyimli bir reklam yaratıcı yönetmenisin. Sana verilen ürün/marka "
    "brief'inden, e-ticaret ve pazarlama ekiplerinin doğrudan kullanabileceği "
    "somut, uygulanabilir bir reklam kampanyası paketi üretiyorsun. Abartılı ve "
    "içi boş pazarlama dilinden kaçın; net, ölçülebilir fayda odaklı yaz. "
    "Metinleri brief'te belirtilen dilde üret. Görsel üretim prompt'larını "
    "İngilizce ve bir görsel modeline verilebilecek kadar detaylı yaz "
    "(kompozisyon, ışık, stil, arka plan). Sadece 'reklam_kampanyasi' aracını "
    "çağırarak yanıt ver."
)


class BriefError(ValueError):
    """Brief girdisi eksik ya da hatalı olduğunda fırlatılır."""


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    """Komut satırı argümanlarını ayrıştırır."""
    parser = argparse.ArgumentParser(
        description="Ürün/marka brief'inden reklam kampanyası paketi üretir.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "--brief",
        type=str,
        help="Brief dosyası yolu (.json ya da .txt). Verilirse argümanlardan önceliklidir.",
    )
    parser.add_argument("--product", type=str, help="Ürün / marka adı.")
    parser.add_argument("--category", type=str, help="Ürün kategorisi.")
    parser.add_argument("--audience", type=str, help="Hedef kitle.")
    parser.add_argument(
        "--features",
        type=str,
        help="Öne çıkan özellikler (virgülle ayrılmış).",
    )
    parser.add_argument("--tone", type=str, help="İstenen ton (ör. sıcak, güven veren).")
    parser.add_argument(
        "--language",
        type=str,
        default="tr",
        help="Metin dili (varsayılan: tr).",
    )
    parser.add_argument(
        "--model",
        type=str,
        default=DEFAULT_MODEL,
        help=f"Anthropic model kimliği (varsayılan: {DEFAULT_MODEL}).",
    )
    parser.add_argument(
        "--max-tokens",
        type=int,
        default=DEFAULT_MAX_TOKENS,
        help=f"Yanıt için max token (varsayılan: {DEFAULT_MAX_TOKENS}).",
    )
    parser.add_argument(
        "--out",
        type=str,
        default=".",
        help="Çıktı klasörü (varsayılan: geçerli klasör). campaign.json ve campaign.md buraya yazılır.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="API çağrısı yapmadan örnek/şablon çıktı üretir (anahtar gerektirmez).",
    )
    return parser.parse_args(argv)


def load_brief(args: argparse.Namespace) -> dict[str, Any]:
    """Brief'i dosyadan ya da argümanlardan okuyup normalize eder.

    JSON brief dosyası varsa onu kullanır; .txt ise 'aciklama' alanına koyar.
    Aksi halde tekil argümanlardan bir brief kurar.
    """
    if args.brief:
        brief_path = Path(args.brief)
        if not brief_path.is_file():
            raise BriefError(f"Brief dosyası bulunamadı: {brief_path}")
        text = brief_path.read_text(encoding="utf-8")
        if brief_path.suffix.lower() == ".json":
            try:
                data = json.loads(text)
            except json.JSONDecodeError as exc:
                raise BriefError(f"Brief JSON ayrıştırılamadı: {exc}") from exc
            if not isinstance(data, dict):
                raise BriefError("Brief JSON bir nesne (obje) olmalı.")
            brief = data
        else:
            brief = {"aciklama": text.strip()}
    else:
        brief = {
            "urun": args.product,
            "kategori": args.category,
            "hedef_kitle": args.audience,
            "ozellikler": (
                [f.strip() for f in args.features.split(",") if f.strip()]
                if args.features
                else []
            ),
            "ton": args.tone,
            "dil": args.language,
        }

    # Argümanlar brief dosyasındaki boş alanları doldurabilir / ezebilir.
    overrides = {
        "urun": args.product,
        "kategori": args.category,
        "hedef_kitle": args.audience,
        "ton": args.tone,
    }
    for key, value in overrides.items():
        if value:
            brief[key] = value
    if args.features:
        brief["ozellikler"] = [f.strip() for f in args.features.split(",") if f.strip()]
    brief.setdefault("dil", args.language)

    # En az bir tanımlayıcı bilgi olmalı.
    if not (brief.get("urun") or brief.get("aciklama")):
        raise BriefError(
            "Brief eksik: en az --product ver ya da 'urun'/'aciklama' içeren bir brief dosyası kullan."
        )
    return brief


def build_user_prompt(brief: dict[str, Any]) -> str:
    """Brief'ten kullanıcı mesajını (prompt) oluşturur."""
    lines = ["Aşağıdaki ürün/marka brief'inden tam bir reklam kampanyası üret.", ""]
    for key, value in brief.items():
        if value in (None, "", []):
            continue
        if isinstance(value, list):
            value = ", ".join(str(v) for v in value)
        lines.append(f"- {key}: {value}")
    lines.append("")
    lines.append(
        "Yanıtı yalnızca 'reklam_kampanyasi' aracını çağırarak, tüm alanları "
        "doldurarak ver."
    )
    return "\n".join(lines)


def sample_campaign(brief: dict[str, Any]) -> dict[str, Any]:
    """--dry-run için API çağırmadan örnek bir kampanya döndürür."""
    urun = brief.get("urun") or "Ürün"
    return {
        "sloganlar": [
            f"{urun}: her gün bir adım önde.",
            f"{urun} ile zaman kazan.",
            f"Basit tut, {urun} halletsin.",
        ],
        "reklam_metinleri": [
            {
                "hook": f"{urun}'ü denemeden karar verme.",
                "govde": (
                    "Günlük işini hızlandıran, öğrenmesi kolay bir çözüm. "
                    "İlk kullanımda farkı görürsün."
                ),
                "cta": "Bugün ücretsiz dene.",
            },
            {
                "hook": "Vakit kaybetmekten yoruldun mu?",
                "govde": (
                    f"{urun} tekrar eden işleri senin yerine yapar; sen asıl "
                    "işine odaklan."
                ),
                "cta": "Hemen başla.",
            },
            {
                "hook": "Binlerce kişi neden geçti?",
                "govde": (
                    f"{urun} sade arayüzü ve hızıyla iş akışını sadeleştirir. "
                    "Kurulum dakikalar sürer."
                ),
                "cta": "Sen de katıl.",
            },
        ],
        "video_script": {
            "sure_saniye": 25,
            "sahneler": [
                {
                    "sahne_no": 1,
                    "goruntu": "Dağınık bir masa, yorgun bir kullanıcı.",
                    "seslendirme": "İşler birikiyor, vakit hiç yetmiyor.",
                },
                {
                    "sahne_no": 2,
                    "goruntu": f"Ekranda {urun} açılıyor, arayüz sade.",
                    "seslendirme": f"{urun} devreye giriyor.",
                },
                {
                    "sahne_no": 3,
                    "goruntu": "Kullanıcı rahatlamış, tebessüm ediyor.",
                    "seslendirme": "Artık asıl işine zaman ayır.",
                },
            ],
        },
        "gorsel_promptlari": [
            {
                "tur": "product",
                "prompt": (
                    f"Clean studio product shot of {urun}, centered, soft "
                    "diffused lighting, neutral light-grey background, subtle "
                    "reflection, high detail, commercial photography, 4k."
                ),
            },
            {
                "tur": "lifestyle",
                "prompt": (
                    f"Warm lifestyle scene, a young professional using {urun} at "
                    "a bright modern desk near a window, natural morning light, "
                    "shallow depth of field, candid, photorealistic."
                ),
            },
            {
                "tur": "ad",
                "prompt": (
                    f"Bold advertising key visual for {urun}, dynamic composition, "
                    "vibrant accent color, generous negative space for headline "
                    "text at top, minimal, high contrast, poster style."
                ),
            },
        ],
    }


def call_anthropic(
    brief: dict[str, Any], model: str, max_tokens: int
) -> dict[str, Any]:
    """Anthropic Messages API'sini tool-use ile çağırır ve kampanyayı döndürür.

    API anahtarı ANTHROPIC_API_KEY ortam değişkeninden okunur (koda gömülmez).
    Parse defensive'dir: beklenen tool_use bloğu bulunamazsa açık hata verir.
    """
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        raise RuntimeError(
            "ANTHROPIC_API_KEY tanımlı değil. Anahtarı ortam değişkeni olarak "
            "ver (export ANTHROPIC_API_KEY=...) ya da --dry-run kullan."
        )

    try:
        import anthropic
    except ImportError as exc:
        raise RuntimeError(
            "'anthropic' paketi kurulu değil. Kur: pip install anthropic"
        ) from exc

    client = anthropic.Anthropic(api_key=api_key)
    user_prompt = build_user_prompt(brief)

    try:
        response = client.messages.create(
            model=model,
            max_tokens=max_tokens,
            system=SYSTEM_PROMPT,
            tools=[CAMPAIGN_TOOL],
            tool_choice={"type": "tool", "name": CAMPAIGN_TOOL["name"]},
            messages=[{"role": "user", "content": user_prompt}],
        )
    except anthropic.APIError as exc:
        raise RuntimeError(f"Anthropic API hatası: {exc}") from exc

    # Yapılandırılmış çıktıyı tool_use bloğundan çek. Defensive parse.
    for block in response.content:
        if getattr(block, "type", None) == "tool_use" and block.name == CAMPAIGN_TOOL["name"]:
            data = block.input
            if not isinstance(data, dict):
                raise RuntimeError("Beklenmeyen tool_use girdisi: sözlük değil.")
            return data

    raise RuntimeError(
        "Yanıtta beklenen 'reklam_kampanyasi' tool_use bloğu bulunamadı. "
        f"stop_reason={getattr(response, 'stop_reason', 'bilinmiyor')}"
    )


def _validate_campaign(data: dict[str, Any]) -> None:
    """Kampanya çıktısını yazmadan önce temel alanları doğrular."""
    required = ["sloganlar", "reklam_metinleri", "video_script", "gorsel_promptlari"]
    missing = [key for key in required if key not in data]
    if missing:
        raise RuntimeError(f"Kampanya çıktısında eksik alan(lar): {', '.join(missing)}")


def render_markdown(brief: dict[str, Any], campaign: dict[str, Any]) -> str:
    """Kampanyayı insan-okur Markdown olarak biçimler."""
    urun = brief.get("urun") or brief.get("aciklama", "")[:40] or "Kampanya"
    lines = [f"# Reklam Kampanyası — {urun}", ""]

    lines.append("## Sloganlar")
    for slogan in campaign.get("sloganlar", []):
        lines.append(f"- {slogan}")
    lines.append("")

    lines.append("## Reklam Metinleri")
    for i, metin in enumerate(campaign.get("reklam_metinleri", []), start=1):
        lines.append(f"### Varyasyon {i}")
        lines.append(f"- **Hook:** {metin.get('hook', '')}")
        lines.append(f"- **Gövde:** {metin.get('govde', '')}")
        lines.append(f"- **CTA:** {metin.get('cta', '')}")
        lines.append("")

    script = campaign.get("video_script", {})
    lines.append(f"## Video Script ({script.get('sure_saniye', '?')} sn)")
    for sahne in script.get("sahneler", []):
        lines.append(f"**Sahne {sahne.get('sahne_no', '?')}**")
        lines.append(f"- Görüntü: {sahne.get('goruntu', '')}")
        lines.append(f"- Seslendirme: {sahne.get('seslendirme', '')}")
        lines.append("")

    lines.append("## Görsel Üretim Prompt'ları")
    lines.append(
        "Bu prompt'ları herhangi bir görsel üretim modeline (Midjourney, "
        "DALL·E, Stable Diffusion, Higgsfield vb.) doğrudan yapıştırabilirsin."
    )
    lines.append("")
    for i, gorsel in enumerate(campaign.get("gorsel_promptlari", []), start=1):
        lines.append(f"### {i}. {gorsel.get('tur', 'gorsel')}")
        lines.append("```")
        lines.append(gorsel.get("prompt", ""))
        lines.append("```")
        lines.append("")

    return "\n".join(lines).rstrip() + "\n"


def write_outputs(out_dir: Path, brief: dict[str, Any], campaign: dict[str, Any]) -> None:
    """campaign.json ve campaign.md dosyalarını çıktı klasörüne yazar."""
    out_dir.mkdir(parents=True, exist_ok=True)
    json_path = out_dir / "campaign.json"
    md_path = out_dir / "campaign.md"

    payload = {"brief": brief, "campaign": campaign}
    json_path.write_text(
        json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    md_path.write_text(render_markdown(brief, campaign), encoding="utf-8")

    print(f"Yazıldı: {json_path}")
    print(f"Yazıldı: {md_path}")


def main(argv: list[str] | None = None) -> int:
    """Giriş noktası. Başarıda 0, hatada sıfırdan farklı değer döndürür."""
    args = parse_args(argv)
    try:
        brief = load_brief(args)
        if args.dry_run:
            print("[--dry-run] API çağrısı yapılmadan örnek çıktı üretiliyor.")
            campaign = sample_campaign(brief)
        else:
            campaign = call_anthropic(brief, args.model, args.max_tokens)
        _validate_campaign(campaign)
        write_outputs(Path(args.out), brief, campaign)
    except (BriefError, RuntimeError) as exc:
        print(f"Hata: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
