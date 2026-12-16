#!/usr/bin/env python3
"""Bir anahtar kelime ve bir bölge listesinden Google Maps arama URL'leri üretir.

Google Maps aramasında tek sorgu ~200-250 sonuçla sınırlıdır. Bu yüzden
bölge (ilçe/mahalle) bazında arama yapılır: aynı anahtar kelime her bölge
için ayrı bir URL'ye dönüştürülür. Böylece kapsam çok daha geniş olur.

Kullanım:
    python3 generate_search_queries.py "diş kliniği"
    python3 generate_search_queries.py "kafe" --regions-file ilceler.txt
    python3 generate_search_queries.py "mobilyacı" --city Ankara --out queries.csv
"""

import argparse
import csv
import sys
from urllib.parse import quote_plus

# İstanbul'un 39 ilçesi — argümansız çalışabilmek için gömülü varsayılan liste.
ISTANBUL_ILCELERI = [
    "Adalar", "Arnavutköy", "Ataşehir", "Avcılar", "Bağcılar",
    "Bahçelievler", "Bakırköy", "Başakşehir", "Bayrampaşa", "Beşiktaş",
    "Beykoz", "Beylikdüzü", "Beyoğlu", "Büyükçekmece", "Çatalca",
    "Çekmeköy", "Esenler", "Esenyurt", "Eyüpsultan", "Fatih",
    "Gaziosmanpaşa", "Güngören", "Kadıköy", "Kağıthane", "Kartal",
    "Küçükçekmece", "Maltepe", "Pendik", "Sancaktepe", "Sarıyer",
    "Silivri", "Sultanbeyli", "Sultangazi", "Şile", "Şişli",
    "Tuzla", "Ümraniye", "Üsküdar", "Zeytinburnu",
]

MAPS_SEARCH_BASE = "https://www.google.com/maps/search/"


def build_url(keyword: str, region: str, city: str) -> str:
    """Anahtar kelime + bölge + şehirden bir Google Maps arama URL'si kurar."""
    parcalar = [keyword, region]
    if city:
        parcalar.append(city)
    sorgu = " ".join(p.strip() for p in parcalar if p.strip())
    return MAPS_SEARCH_BASE + quote_plus(sorgu)


def load_regions(regions_file: str) -> list:
    """Dosyadan bölge listesi okur (her satır bir bölge, boş satırlar atlanır)."""
    regions = []
    with open(regions_file, "r", encoding="utf-8") as f:
        for line in f:
            temiz = line.strip()
            if temiz and not temiz.startswith("#"):
                regions.append(temiz)
    if not regions:
        raise ValueError(f"'{regions_file}' içinde geçerli bölge bulunamadı.")
    return regions


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Anahtar kelime + bölge listesinden Google Maps arama URL'leri üretir.",
    )
    parser.add_argument("keyword", help="Sektör anahtar kelimesi, ör. 'diş kliniği', 'kafe'.")
    parser.add_argument(
        "--regions-file",
        help="Her satırda bir bölge olan dosya. Verilmezse İstanbul'un 39 ilçesi kullanılır.",
    )
    parser.add_argument(
        "--city",
        default="İstanbul",
        help="Bölge adına eklenecek şehir (varsayılan: İstanbul). Boş vermek için --city ''.",
    )
    parser.add_argument(
        "--out",
        help="URL'leri 'region,url' başlıklı bir CSV'ye de yaz.",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()

    try:
        regions = load_regions(args.regions_file) if args.regions_file else ISTANBUL_ILCELERI
    except (OSError, ValueError) as exc:
        print(f"Bölge listesi okunamadı: {exc}", file=sys.stderr)
        return 1

    rows = [(region, build_url(args.keyword, region, args.city)) for region in regions]

    for _, url in rows:
        print(url)

    if args.out:
        try:
            with open(args.out, "w", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                writer.writerow(["region", "url"])
                writer.writerows(rows)
            print(f"\n{len(rows)} arama URL'si yazıldı: {args.out}", file=sys.stderr)
        except OSError as exc:
            print(f"CSV yazılamadı: {exc}", file=sys.stderr)
            return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
