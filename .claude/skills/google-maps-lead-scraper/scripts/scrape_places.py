#!/usr/bin/env python3
"""Google Places API ile bir arama sorgusundan şirket adı + web sitesi çıkarır.

Google Maps'i doğrudan scrape etmek anti-bot riski taşır ve kırılgandır.
Resmî yol Places API'dir: Text Search ile yerler bulunur, Place Details ile
her yerin web sitesi alınır. Bu script tam-otomatik yolun ilk adımıdır;
çıktısı (site listesi) sonra extract_emails.py'ye beslenir.

API anahtarı ASLA koda gömülmez; GOOGLE_MAPS_API_KEY ortam değişkeninden okunur:
    export GOOGLE_MAPS_API_KEY="..."

Kullanım:
    python3 scrape_places.py "diş kliniği Kadıköy İstanbul"
    python3 scrape_places.py "kafe Beşiktaş" --out places.csv --max-results 40
"""

import argparse
import csv
import os
import sys
import time

try:
    import requests
except ImportError:
    print(
        "Bu script 'requests' paketine ihtiyaç duyar. Kurmak için:\n"
        "    pip install requests",
        file=sys.stderr,
    )
    sys.exit(1)

TEXT_SEARCH_URL = "https://maps.googleapis.com/maps/api/place/textsearch/json"
DETAILS_URL = "https://maps.googleapis.com/maps/api/place/details/json"
ENV_KEY = "GOOGLE_MAPS_API_KEY"
PAGE_DELAY = 2.0  # next_page_token aktifleşene kadar Google kısa bir gecikme ister.


def get_api_key() -> str:
    """API anahtarını ortam değişkeninden okur; yoksa net hata verip çıkar."""
    key = os.environ.get(ENV_KEY, "").strip()
    if not key:
        print(
            f"'{ENV_KEY}' ortam değişkeni tanımlı değil.\n"
            "Google Cloud'dan bir Places API anahtarı alıp şöyle tanımlayın:\n"
            f'    export {ENV_KEY}="ANAHTARINIZ"\n'
            "API'siz çalışmak için WebFetch/manuel yolu kullanın (bkz. SKILL.md).",
            file=sys.stderr,
        )
        sys.exit(2)
    return key


def text_search(query: str, api_key: str, max_results: int) -> list:
    """Text Search ile yer place_id + isim listesi toplar (sayfalama dâhil)."""
    results = []
    params = {"query": query, "key": api_key, "language": "tr"}
    while len(results) < max_results:
        resp = requests.get(TEXT_SEARCH_URL, params=params, timeout=15)
        resp.raise_for_status()
        data = resp.json()
        status = data.get("status")
        if status not in ("OK", "ZERO_RESULTS"):
            raise RuntimeError(f"Places Text Search hatası: {status} - {data.get('error_message', '')}")
        for item in data.get("results", []):
            results.append({"name": item.get("name", ""), "place_id": item.get("place_id", "")})
        token = data.get("next_page_token")
        if not token or len(results) >= max_results:
            break
        time.sleep(PAGE_DELAY)
        params = {"pagetoken": token, "key": api_key}
    return results[:max_results]


def place_website(place_id: str, api_key: str) -> str:
    """Place Details ile bir yerin web sitesini döner (yoksa boş string)."""
    params = {"place_id": place_id, "fields": "website", "key": api_key, "language": "tr"}
    resp = requests.get(DETAILS_URL, params=params, timeout=15)
    resp.raise_for_status()
    data = resp.json()
    if data.get("status") != "OK":
        return ""
    return data.get("result", {}).get("website", "") or ""


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Google Places API ile arama sorgusundan şirket + web sitesi çıkarır.",
    )
    parser.add_argument("query", help="Arama sorgusu, ör. 'diş kliniği Kadıköy İstanbul'.")
    parser.add_argument("--out", help="Sonuçları 'sirket,site' başlıklı CSV'ye de yaz.")
    parser.add_argument(
        "--max-results",
        type=int,
        default=60,
        help="Toplanacak azami yer sayısı (varsayılan: 60, API sayfa başına 20 döner).",
    )
    parser.add_argument("--delay", type=float, default=0.2, help="Details istekleri arası bekleme (sn).")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    api_key = get_api_key()

    try:
        places = text_search(args.query, api_key, args.max_results)
    except (requests.RequestException, RuntimeError) as exc:
        print(f"Text Search başarısız: {exc}", file=sys.stderr)
        return 1

    if not places:
        print("Sonuç bulunamadı.", file=sys.stderr)
        return 0

    print("sirket,site")
    rows = []
    for place in places:
        website = ""
        if place["place_id"]:
            try:
                website = place_website(place["place_id"], api_key)
            except requests.RequestException as exc:
                print(f"  [detay atlandı] {place['name']} -> {exc.__class__.__name__}", file=sys.stderr)
        time.sleep(args.delay)
        if website:
            print(f"{place['name']},{website}")
            rows.append((place["name"], website))
        else:
            print(f"  [web sitesi yok] {place['name']}", file=sys.stderr)

    if args.out:
        try:
            with open(args.out, "w", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                writer.writerow(["sirket", "site"])
                writer.writerows(rows)
            print(f"\n{len(rows)} yer (web siteli) yazıldı: {args.out}", file=sys.stderr)
        except OSError as exc:
            print(f"CSV yazılamadı: {exc}", file=sys.stderr)
            return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
