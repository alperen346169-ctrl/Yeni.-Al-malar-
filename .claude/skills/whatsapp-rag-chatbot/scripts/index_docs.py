#!/usr/bin/env python3
"""index_docs.py — Kendi dokümanlarını yerel bir vektör deposuna indeksler.

Bir klasördeki .txt / .md / .pdf dosyalarını okur, örtüşmeli parçalara
(chunk) böler, sentence-transformers ile gömme (embedding) çıkarır ve
sonucu tek bir .npz dosyasına kaydeder. Hiçbir API anahtarı gerekmez;
model ilk çalıştırmada indirilir ve yereldde çalışır.

Kullanım:
    python index_docs.py ./belgelerim
    python index_docs.py ./belgelerim --out kb.npz --chunk-size 800 --overlap 150

Depo (.npz) query.py tarafından okunur.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

# Yerel embedding modeli (yerel, ücretsiz, API'siz).
EMBED_MODEL = "all-MiniLM-L6-v2"

# Chunking varsayılanları (karakter cinsinden).
DEFAULT_CHUNK_SIZE = 800
DEFAULT_OVERLAP = 150

# Desteklenen düz metin uzantıları (PDF ayrı ele alınır).
TEXT_EXTENSIONS = {".txt", ".md", ".markdown"}


def read_text_file(path: Path) -> str:
    """Bir .txt/.md dosyasını UTF-8 olarak okur; hataları görmezden gelir."""
    return path.read_text(encoding="utf-8", errors="ignore")


def read_pdf_file(path: Path) -> str:
    """Bir PDF'in tüm sayfalarını metne çevirir.

    pypdf kurulu değilse nazik bir uyarı basar ve boş string döner;
    böylece .txt/.md dosyaları yine indekslenebilir.
    """
    try:
        from pypdf import PdfReader
    except ImportError:
        print(
            f"  [atlaniyor] '{path.name}' bir PDF ama 'pypdf' kurulu degil. "
            "Kurmak icin: pip install pypdf",
            file=sys.stderr,
        )
        return ""

    try:
        reader = PdfReader(str(path))
        pages = [page.extract_text() or "" for page in reader.pages]
        return "\n".join(pages)
    except Exception as exc:  # bozuk/sifreli PDF: atla, digerleri devam etsin
        print(f"  [atlaniyor] '{path.name}' okunamadi: {exc}", file=sys.stderr)
        return ""


def load_document(path: Path) -> str:
    """Uzantıya göre uygun okuyucuyu seçer ve metni döndürür."""
    suffix = path.suffix.lower()
    if suffix in TEXT_EXTENSIONS:
        return read_text_file(path)
    if suffix == ".pdf":
        return read_pdf_file(path)
    return ""


def chunk_text(text: str, chunk_size: int, overlap: int) -> list[str]:
    """Metni örtüşmeli, sabit uzunluklu parçalara böler.

    Örtüşme (overlap), bir cümlenin parça sınırında bölünmesi durumunda
    bağlamın kaybolmamasını sağlar.
    """
    cleaned = text.strip()
    if not cleaned:
        return []

    if overlap >= chunk_size:
        raise ValueError("overlap, chunk-size'dan kucuk olmali.")

    chunks: list[str] = []
    step = chunk_size - overlap
    for start in range(0, len(cleaned), step):
        piece = cleaned[start : start + chunk_size].strip()
        if piece:
            chunks.append(piece)
    return chunks


def collect_chunks(
    docs_dir: Path, chunk_size: int, overlap: int
) -> tuple[list[str], list[str]]:
    """Klasördeki tüm desteklenen dosyaları okuyup parçalara ayırır.

    Döndürür: (chunk_metinleri, chunk_kaynaklari) — aynı indekste hizalı.
    """
    supported = TEXT_EXTENSIONS | {".pdf"}
    files = sorted(
        p for p in docs_dir.rglob("*") if p.is_file() and p.suffix.lower() in supported
    )

    if not files:
        raise FileNotFoundError(
            f"'{docs_dir}' altinda .txt/.md/.pdf dosyasi bulunamadi."
        )

    texts: list[str] = []
    sources: list[str] = []
    for path in files:
        content = load_document(path)
        if not content.strip():
            continue
        rel = path.relative_to(docs_dir)
        pieces = chunk_text(content, chunk_size, overlap)
        texts.extend(pieces)
        sources.extend([str(rel)] * len(pieces))
        print(f"  {rel}: {len(pieces)} parca")

    if not texts:
        raise ValueError("Hicbir dosyadan metin cikarilamadi; depo bos olurdu.")
    return texts, sources


def embed_and_save(
    texts: list[str], sources: list[str], out_path: Path
) -> None:
    """Parçaların embedding'lerini çıkarır ve .npz olarak kaydeder.

    Ağır importlar (numpy, sentence-transformers) fonksiyon içinde tutulur
    ki paket kurulu olmadan da dosya py_compile'dan geçebilsin.
    """
    import numpy as np
    from sentence_transformers import SentenceTransformer

    print(f"Model yukleniyor: {EMBED_MODEL} (ilk seferde indirilir)...")
    model = SentenceTransformer(EMBED_MODEL)

    print(f"{len(texts)} parca icin embedding cikariliyor...")
    embeddings = model.encode(
        texts,
        batch_size=32,
        show_progress_bar=True,
        normalize_embeddings=True,  # cosine benzerligi = nokta carpimi olur
        convert_to_numpy=True,
    ).astype(np.float32)

    np.savez_compressed(
        out_path,
        embeddings=embeddings,
        texts=np.array(texts, dtype=object),
        sources=np.array(sources, dtype=object),
        model=EMBED_MODEL,
    )
    print(f"Kaydedildi: {out_path}  ({len(texts)} parca)")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Dokumanlari yerel bir vektor deposuna (.npz) indeksler."
    )
    parser.add_argument("docs_dir", help="Indekslenecek dokumanlarin klasoru")
    parser.add_argument(
        "--out",
        default="kb.npz",
        help="Cikti vektor deposu yolu (varsayilan: kb.npz)",
    )
    parser.add_argument(
        "--chunk-size",
        type=int,
        default=DEFAULT_CHUNK_SIZE,
        help=f"Parca boyutu, karakter (varsayilan: {DEFAULT_CHUNK_SIZE})",
    )
    parser.add_argument(
        "--overlap",
        type=int,
        default=DEFAULT_OVERLAP,
        help=f"Parcalar arasi ortusme, karakter (varsayilan: {DEFAULT_OVERLAP})",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    docs_dir = Path(args.docs_dir).expanduser()
    if not docs_dir.is_dir():
        print(f"Hata: '{docs_dir}' bir klasor degil.", file=sys.stderr)
        return 1

    try:
        texts, sources = collect_chunks(docs_dir, args.chunk_size, args.overlap)
        embed_and_save(texts, sources, Path(args.out).expanduser())
    except (FileNotFoundError, ValueError) as exc:
        print(f"Hata: {exc}", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
