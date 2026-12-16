#!/usr/bin/env python3
"""Kullanıcının doldurabileceği örnek bir brief.json şablonu üretir.

generate_campaign.py bu şablonu --brief ile okuyabilir. Alanları kendi
ürününe göre doldur, boş bıraktıklarını silebilirsin.

Kullanım:

    # Geçerli klasöre brief.json yazar
    python3 render_brief_template.py

    # Belirli bir yola yazar
    python3 render_brief_template.py --out ./cikti/brief.json

    # Var olan dosyanın üzerine yazmaya izin verir
    python3 render_brief_template.py --out brief.json --force
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

# Doldurulacak örnek brief. Alanlar Türkçe; değerler açıklayıcı örneklerdir.
BRIEF_TEMPLATE = {
    "urun": "Örnek Ürün Adı",
    "kategori": "ör. akıllı kahve makinesi",
    "hedef_kitle": "ör. evden çalışan 25-40 yaş profesyoneller",
    "ozellikler": [
        "ör. tek dokunuşla demleme",
        "ör. telefondan kontrol",
        "ör. sessiz çalışma",
    ],
    "ton": "ör. sıcak, güven veren, sade",
    "dil": "tr",
}


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    """Komut satırı argümanlarını ayrıştırır."""
    parser = argparse.ArgumentParser(
        description="Doldurulabilir örnek brief.json şablonu üretir.",
    )
    parser.add_argument(
        "--out",
        type=str,
        default="brief.json",
        help="Çıktı dosyası yolu (varsayılan: brief.json).",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Var olan dosyanın üzerine yaz.",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    """Giriş noktası. Başarıda 0, hatada sıfırdan farklı değer döndürür."""
    args = parse_args(argv)
    out_path = Path(args.out)

    if out_path.exists() and not args.force:
        print(
            f"Hata: {out_path} zaten var. Üzerine yazmak için --force kullan.",
            file=sys.stderr,
        )
        return 1

    if out_path.parent and not out_path.parent.exists():
        out_path.parent.mkdir(parents=True, exist_ok=True)

    out_path.write_text(
        json.dumps(BRIEF_TEMPLATE, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(f"Brief şablonu yazıldı: {out_path}")
    print("Alanları doldur, sonra: python3 generate_campaign.py --brief " + str(out_path))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
