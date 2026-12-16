#!/usr/bin/env python3
"""query.py — İndekslenmiş dokümanlar üzerinde soru-cevap.

index_docs.py'nin oluşturduğu vektör deposundan en alakalı top-k parçayı
cosine similarity ile getirir (retrieval), sonra bu bağlamı kullanıp
Anthropic Claude API ile cevap üretir.

Kullanım:
    export ANTHROPIC_API_KEY=...          # anahtar koda gomulmez
    python query.py "iade politikasi nedir?"
    python query.py "sorum" --store kb.npz --top-k 6 --model claude-haiku-4-5-20251001

Sadece retrieval (API anahtarsız test için):
    python query.py "sorum" --no-llm
"""
from __future__ import annotations

import argparse
import sys

import rag_core


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Indekslenmis dokumanlar uzerinde RAG ile soru-cevap."
    )
    parser.add_argument("question", help="Sorulacak soru (tirnak icinde)")
    parser.add_argument(
        "--store",
        default="kb.npz",
        help="Vektor deposu yolu (varsayilan: kb.npz)",
    )
    parser.add_argument(
        "--top-k",
        type=int,
        default=rag_core.DEFAULT_TOP_K,
        help=f"Getirilecek parca sayisi (varsayilan: {rag_core.DEFAULT_TOP_K})",
    )
    parser.add_argument(
        "--model",
        default=rag_core.DEFAULT_LLM_MODEL,
        help=f"Anthropic model kimligi (varsayilan: {rag_core.DEFAULT_LLM_MODEL})",
    )
    parser.add_argument(
        "--max-tokens",
        type=int,
        default=rag_core.DEFAULT_MAX_TOKENS,
        help=f"Cevap icin max token (varsayilan: {rag_core.DEFAULT_MAX_TOKENS})",
    )
    parser.add_argument(
        "--no-llm",
        action="store_true",
        help="LLM'i atla; sadece en alakali parcalari yazdir (API anahtarsiz test)",
    )
    return parser


def print_retrieval(chunks: list[rag_core.RetrievedChunk]) -> None:
    """--no-llm modunda getirilen parçaları okunaklı biçimde yazdırır."""
    if not chunks:
        print("Alakali parca bulunamadi.")
        return
    for i, chunk in enumerate(chunks, start=1):
        print(f"\n[{i}] kaynak={chunk.source}  skor={chunk.score:.3f}")
        print(chunk.text)


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    try:
        store = rag_core.load_store(args.store)
    except FileNotFoundError as exc:
        print(f"Hata: {exc}", file=sys.stderr)
        return 1

    chunks = store.retrieve(args.question, top_k=args.top_k)

    if args.no_llm:
        print_retrieval(chunks)
        return 0

    try:
        reply = rag_core.answer(
            args.question,
            chunks,
            model=args.model,
            max_tokens=args.max_tokens,
        )
    except RuntimeError as exc:  # eksik API anahtari gibi
        print(f"Hata: {exc}", file=sys.stderr)
        return 1

    print(reply)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
