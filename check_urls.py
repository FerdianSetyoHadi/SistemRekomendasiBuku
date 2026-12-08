"""Skrip diagnostik dan validasi URL sampul buku pada data/book_covers.json.

Memeriksa kelengkapan cover, mendeteksi URL non-gambar (seperti halaman HTML),
dan menguji status keterjangkauan HTTP (status 200 vs 404/429/error).
"""

import json
import re
import ssl
import sys
import urllib.request
from pathlib import Path

DATA_JSON = Path(__file__).resolve().parent / "data" / "book_covers.json"


def main():
    if not DATA_JSON.exists():
        print(f"[ERROR] File tidak ditemukan: {DATA_JSON}")
        sys.exit(1)

    with open(DATA_JSON, "r", encoding="utf-8") as f:
        data = json.load(f)

    total = len(data)
    filled = 0
    empty = 0
    html_links = []
    image_links = []

    print(f"==================================================")
    print(f"  PEMERIKSAAN DATA SAMPUL BUKU ({total} Buku)")
    print(f"==================================================\n")

    for book_id, item in data.items():
        if isinstance(item, dict):
            title = item.get("title", f"Buku {book_id}")
            url = item.get("cover_url", "").strip()
        else:
            title = f"Buku {book_id}"
            url = str(item).strip()

        if not url:
            empty += 1
            continue

        filled += 1
        # Cek apakah ekstensi gambar valid atau URL halaman web
        if re.search(r'\.(jpg|jpeg|png|webp|gif|svg)($|\?)', url, re.IGNORECASE) or "google.com/books" in url or "encrypted-tbn0" in url:
            image_links.append((book_id, title, url))
        else:
            html_links.append((book_id, title, url))

    print(f"📊 Ringkasan Data:")
    print(f" - Total buku terdaftar : {total}")
    print(f" - Memiliki cover_url   : {filled}")
    print(f" - Belum memiliki cover : {empty}")
    print(f" - URL format gambar    : {len(image_links)}")
    print(f" - URL terdeteksi bukan gambar (HTML/link produk): {len(html_links)}\n")

    if html_links:
        print(f"⚠️  PERINGATAN: Ditemukan {len(html_links)} URL yang bukan link file gambar:")
        print(f"   (URL halaman web .html / produk toko buku tidak dapat ditampilkan di tag <img>)\n")
        for bid, title, url in html_links:
            print(f"   [ID {bid}] {title}")
            print(f"     -> {url}")
        print()

    # Opsi cek koneksi HTTP untuk beberapa sampel gambar
    test_sample = image_links[:10]
    if test_sample:
        print(f"🌐 Menguji koneksi HTTP untuk {len(test_sample)} sampel gambar pertama...")
        ctx = ssl._create_unverified_context()
        for bid, title, url in test_sample:
            req = urllib.request.Request(
                url,
                headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
            )
            try:
                with urllib.request.urlopen(req, context=ctx, timeout=6) as res:
                    ct = res.headers.get("Content-Type", "")
                    status = res.status
                    print(f"   ✓ [ID {bid}] {title[:30]}: HTTP {status} ({ct})")
            except Exception as e:
                print(f"   ✗ [ID {bid}] {title[:30]}: ERROR ({e})")

    print("\nSelesai! Pastikan selalu restart 'python app.py' setelah mengedit book_covers.json.")


if __name__ == "__main__":
    main()
