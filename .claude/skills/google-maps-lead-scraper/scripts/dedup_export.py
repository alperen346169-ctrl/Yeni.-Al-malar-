#!/usr/bin/env python3
"""Ham lead CSV'lerini birleştirir, tekilleştirir ve temiz bir leads.csv yazar.

Girdi: 'sirket,site,email' sütunlarını içeren bir veya birden fazla CSV.
(Başlık satırı esnek eşlenir: firma/company -> sirket, website/url -> site,
mail/eposta -> email.) Aynı e-posta veya aynı site tekrar ediyorsa bir kez
tutulur; boş/geçersiz e-postalı satırlar elenir.

Kullanım:
    python3 dedup_export.py raw1.csv raw2.csv
    python3 dedup_export.py raw.csv --out leads.csv --dedup-key email
"""

import argparse
import csv
import re
import sys

EMAIL_RE = re.compile(r"^[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}$")

# Esnek sütun eşlemesi: farklı başlıklar tek standart isme indirgenir.
COLUMN_ALIASES = {
    "sirket": {"sirket", "şirket", "firma", "company", "name", "ad", "isim"},
    "site": {"site", "website", "web", "url", "domain"},
    "email": {"email", "e-mail", "mail", "eposta", "e-posta"},
}


def resolve_columns(fieldnames: list) -> dict:
    """CSV başlıklarını standart 'sirket/site/email' isimlerine eşler."""
    mapping = {}
    for standard, aliases in COLUMN_ALIASES.items():
        for field in fieldnames or []:
            if field and field.strip().lower() in aliases:
                mapping[standard] = field
                break
    return mapping


def read_rows(path: str) -> list:
    """Bir CSV'yi okur ve standart anahtarlı sözlük listesi döner."""
    with open(path, "r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        columns = resolve_columns(reader.fieldnames)
        if "email" not in columns:
            print(
                f"  [uyarı] '{path}' içinde e-posta sütunu bulunamadı, atlanıyor.",
                file=sys.stderr,
            )
            return []
        rows = []
        for raw in reader:
            rows.append(
                {
                    "sirket": (raw.get(columns.get("sirket", ""), "") or "").strip(),
                    "site": (raw.get(columns.get("site", ""), "") or "").strip(),
                    "email": (raw.get(columns["email"], "") or "").strip().lower(),
                }
            )
        return rows


def dedup(rows: list, dedup_key: str) -> list:
    """Geçersiz e-postaları eler, dedup_key'e göre tekilleştirir (ilk görülen kalır)."""
    seen = set()
    result = []
    for row in rows:
        email = row["email"]
        if not EMAIL_RE.match(email):
            continue
        key = row[dedup_key] if row.get(dedup_key) else email
        if key in seen:
            continue
        seen.add(key)
        result.append(row)
    return result


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Lead CSV'lerini birleştirip tekilleştirir, temiz leads.csv yazar.",
    )
    parser.add_argument("inputs", nargs="+", help="Bir veya birden fazla girdi CSV dosyası.")
    parser.add_argument("--out", default="leads.csv", help="Çıktı dosyası (varsayılan: leads.csv).")
    parser.add_argument(
        "--dedup-key",
        choices=["email", "site"],
        default="email",
        help="Tekilleştirme ölçütü: aynı e-posta (varsayılan) ya da aynı site bir kez tutulur.",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()

    all_rows = []
    for path in args.inputs:
        try:
            all_rows.extend(read_rows(path))
        except OSError as exc:
            print(f"Okunamadı, atlanıyor: {path} -> {exc}", file=sys.stderr)

    if not all_rows:
        print("Hiç geçerli satır okunamadı.", file=sys.stderr)
        return 1

    clean = dedup(all_rows, args.dedup_key)

    try:
        with open(args.out, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["sirket", "site", "email"])
            for row in clean:
                writer.writerow([row["sirket"], row["site"], row["email"]])
    except OSError as exc:
        print(f"Çıktı yazılamadı: {exc}", file=sys.stderr)
        return 1

    print(
        f"{len(all_rows)} ham satır -> {len(clean)} tekil lead. Yazıldı: {args.out}",
        file=sys.stderr,
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
