#!/usr/bin/env python3
"""Web sitesi URL'lerinden e-posta adresi çıkarır.

Her site için ana sayfa ve yaygın iletişim sayfaları (/contact, /iletisim,
/iletisim.html, /hakkimizda ...) denenir, sayfa içeriğinden regex ile
e-posta toplanır. Çıktı: her satırda 'site,email'.

Nazik davranır: timeout, gerçek bir User-Agent, istekler arası kısa bekleme.
Hatalar sessizce yutulmaz; kısa bir satır stderr'e loglanır.

Kullanım:
    python3 extract_emails.py --file sites.txt
    cat sites.txt | python3 extract_emails.py
    python3 extract_emails.py --file sites.txt --pattern info@ --out emails.csv
"""

import argparse
import csv
import re
import sys
import time
from urllib.parse import urljoin, urlparse

try:
    import requests
except ImportError:
    print(
        "Bu script 'requests' paketine ihtiyaç duyar. Kurmak için:\n"
        "    pip install requests",
        file=sys.stderr,
    )
    sys.exit(1)

USER_AGENT = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"
)
DEFAULT_TIMEOUT = 10
DEFAULT_DELAY = 1.0

# Denenecek yaygın iletişim/hakkında sayfa yolları.
CONTACT_PATHS = [
    "",
    "/contact",
    "/contact-us",
    "/iletisim",
    "/iletisim.html",
    "/iletisim/",
    "/hakkimizda",
    "/about",
]

# Genel e-posta regex'i. mailto: bağlantıları da yakalanır (aşağıda ayrıca aranır).
EMAIL_RE = re.compile(r"[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}")

# Görsel/asset dosya adlarının e-posta gibi yakalanmasını önlemek için filtre.
IGNORE_SUFFIXES = (".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg", ".css", ".js")


def normalize_url(raw: str) -> str:
    """URL'nin başında şema yoksa https:// ekler."""
    raw = raw.strip()
    if not raw:
        return ""
    if not urlparse(raw).scheme:
        raw = "https://" + raw
    return raw


def fetch(url: str, timeout: int) -> str:
    """URL'yi çeker; metin içerik döner, hata olursa boş string döner."""
    try:
        resp = requests.get(
            url,
            headers={"User-Agent": USER_AGENT},
            timeout=timeout,
            allow_redirects=True,
        )
        if resp.status_code == 200 and "text/html" in resp.headers.get("Content-Type", "text/html"):
            return resp.text
    except requests.RequestException as exc:
        print(f"  [atlandı] {url} -> {exc.__class__.__name__}", file=sys.stderr)
    return ""


def is_valid_email(email: str) -> bool:
    """Asset dosyalarını ve açık şekilde geçersiz adresleri eler."""
    lower = email.lower()
    if lower.endswith(IGNORE_SUFFIXES):
        return False
    if lower.count("@") != 1:
        return False
    return True


def emails_from_html(html: str, pattern: str) -> set:
    """HTML metninden e-posta adreslerini toplar, pattern'e göre süzer."""
    found = set()
    for match in EMAIL_RE.findall(html):
        if is_valid_email(match) and (not pattern or pattern.lower() in match.lower()):
            found.add(match.lower())
    return found


def collect_site_emails(site: str, pattern: str, timeout: int, delay: float) -> set:
    """Bir site için ana sayfa + iletişim sayfalarını gezip e-posta toplar."""
    emails = set()
    base = normalize_url(site)
    if not base:
        return emails

    for path in CONTACT_PATHS:
        page_url = urljoin(base + "/", path.lstrip("/")) if path else base
        html = fetch(page_url, timeout)
        if html:
            emails |= emails_from_html(html, pattern)
        time.sleep(delay)
        # Ana sayfada zaten e-posta bulunduysa iletişim sayfalarını atlayabiliriz.
        if emails and path == "":
            continue
    return emails


def read_sites(file_path: str) -> list:
    """Dosyadan veya stdin'den site listesi okur."""
    if file_path:
        with open(file_path, "r", encoding="utf-8") as f:
            lines = f.readlines()
    else:
        lines = sys.stdin.readlines()
    return [ln.strip() for ln in lines if ln.strip() and not ln.strip().startswith("#")]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Web sitelerinden e-posta çıkarır (site,email satırları üretir).",
    )
    parser.add_argument(
        "--file",
        help="Her satırda bir web sitesi URL'si olan dosya. Verilmezse stdin okunur.",
    )
    parser.add_argument(
        "--pattern",
        default="",
        help="E-posta filtresi, ör. 'info@'. Boş bırakılırsa tüm e-postalar toplanır.",
    )
    parser.add_argument("--out", help="Sonuçları 'site,email' başlıklı CSV'ye de yaz.")
    parser.add_argument("--timeout", type=int, default=DEFAULT_TIMEOUT, help="İstek zaman aşımı (sn).")
    parser.add_argument("--delay", type=float, default=DEFAULT_DELAY, help="İstekler arası bekleme (sn).")
    return parser.parse_args()


def main() -> int:
    args = parse_args()

    try:
        sites = read_sites(args.file)
    except OSError as exc:
        print(f"Site listesi okunamadı: {exc}", file=sys.stderr)
        return 1

    if not sites:
        print("İşlenecek site bulunamadı.", file=sys.stderr)
        return 1

    print("site,email")
    rows = []
    for site in sites:
        print(f"[işleniyor] {site}", file=sys.stderr)
        emails = collect_site_emails(site, args.pattern, args.timeout, args.delay)
        if not emails:
            print(f"  [e-posta yok] {site}", file=sys.stderr)
        for email in sorted(emails):
            print(f"{site},{email}")
            rows.append((site, email))

    if args.out:
        try:
            with open(args.out, "w", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                writer.writerow(["site", "email"])
                writer.writerows(rows)
            print(f"\n{len(rows)} e-posta yazıldı: {args.out}", file=sys.stderr)
        except OSError as exc:
            print(f"CSV yazılamadı: {exc}", file=sys.stderr)
            return 1

    return 0


if __name__ == "__main__":
    sys.exit(main())
