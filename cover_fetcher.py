"""Modul pengambil dan pengelola sampul buku (Cover Fetcher).

Mengambil URL gambar sampul buku dari API publik (Google Books, Open Library,
dan Wikipedia), menyimpannya ke file JSON pemetaan, serta menyediakan
pembuatan sampul visual vektor (SVG) otomatis sebagai fallback.
"""

from pathlib import Path
from typing import Dict, Optional, List
import json
import urllib.request
import urllib.parse
import re

from config import DATA_PATH
from repository import BookRepository
from models import Book

COVERS_JSON_PATH: Path = Path(__file__).resolve().parent / "data" / "covers.json"


class CoverFetcher:
    """Mengambil dan mengelola data sampul buku dari berbagai sumber."""

    def __init__(self, storage_path: Path = COVERS_JSON_PATH) -> None:
        """Inisialisasi fetcher sampul.
        
        Args:
            storage_path: Lokasi file JSON penyimpanan pemetaan sampul.
        """
        self.storage_path = storage_path
        self._cache: Dict[str, str] = self._load_storage()

    def _load_storage(self) -> Dict[str, str]:
        """Memuat data pemetaan sampul yang tersimpan di disk.
        
        Returns:
            Dict[str, str]: Kamus mapping ID buku (string) ke URL gambar sampul.
        """
        if self.storage_path.exists():
            try:
                with open(self.storage_path, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception:
                return {}
        return {}

    def save_storage(self) -> None:
        """Menyimpan pemetaan sampul dari memori ke file JSON."""
        self.storage_path.parent.mkdir(parents=True, exist_ok=True)
        with open(self.storage_path, "w", encoding="utf-8") as f:
            json.dump(self._cache, f, indent=2, ensure_ascii=False)

    def get_cover(self, book_id: int) -> Optional[str]:
        """Mengambil URL sampul dari cache lokal jika sudah ada.
        
        Args:
            book_id: ID unik buku.
            
        Returns:
            Optional[str]: URL gambar sampul atau None.
        """
        return self._cache.get(str(book_id))

    def fetch_from_wikipedia(self, title: str) -> Optional[str]:
        """Mencari gambar sampul buku dari Wikipedia Bahasa Indonesia.
        
        Args:
            title: Judul buku.
            
        Returns:
            Optional[str]: URL gambar sampul jika ditemukan.
        """
        candidates = [
            title,
            f"{title} (novel)",
            f"{title} (buku)",
            re.sub(r":.*", "", title).strip()  # Ambil judul utama sebelum tanda titik dua
        ]

        headers = {"User-Agent": "SistemRekomBuku/1.0 (rekomendasi@buku.local)"}

        for cand in candidates:
            slug = urllib.parse.quote(cand.replace(" ", "_"))
            url = f"https://id.wikipedia.org/api/rest_v1/page/summary/{slug}"
            try:
                req = urllib.request.Request(url, headers=headers)
                with urllib.request.urlopen(req, timeout=4) as res:
                    data = json.loads(res.read().decode("utf-8"))
                    thumb = data.get("thumbnail", {}).get("source")
                    orig = data.get("originalimage", {}).get("source")
                    img_url = orig or thumb
                    if img_url:
                        return img_url
            except Exception:
                continue

        return None

    def fetch_from_google_books(self, title: str, author: str) -> Optional[str]:
        """Mencari sampul buku dari Google Books API.
        
        Args:
            title: Judul buku.
            author: Penulis buku.
            
        Returns:
            Optional[str]: URL thumbnail sampul buku jika ada.
        """
        clean_title = re.sub(r":.*", "", title).strip()
        q = urllib.parse.quote(f"{clean_title} {author}")
        url = f"https://www.googleapis.com/books/v1/volumes?q={q}&maxResults=1"
        headers = {"User-Agent": "Mozilla/5.0"}

        try:
            req = urllib.request.Request(url, headers=headers)
            with urllib.request.urlopen(req, timeout=4) as res:
                data = json.loads(res.read().decode("utf-8"))
                items = data.get("items", [])
                if items:
                    volume_info = items[0].get("volumeInfo", {})
                    images = volume_info.get("imageLinks", {})
                    thumb = images.get("thumbnail") or images.get("smallThumbnail")
                    if thumb:
                        # Ganti http ke https agar aman di browser
                        return thumb.replace("http://", "https://")
        except Exception:
            pass

        return None

    def fetch_from_open_library(self, title: str, author: str) -> Optional[str]:
        """Mencari sampul buku dari Open Library API.
        
        Args:
            title: Judul buku.
            author: Penulis buku.
            
        Returns:
            Optional[str]: URL cover buku Open Library.
        """
        clean_title = re.sub(r":.*", "", title).strip()
        q = urllib.parse.quote(f"{clean_title} {author}")
        url = f"https://openlibrary.org/search.json?q={q}&limit=1"
        headers = {"User-Agent": "SistemRekomBuku/1.0"}

        try:
            req = urllib.request.Request(url, headers=headers)
            with urllib.request.urlopen(req, timeout=5) as res:
                data = json.loads(res.read().decode("utf-8"))
                docs = data.get("docs", [])
                if docs:
                    cover_id = docs[0].get("cover_i")
                    if cover_id:
                        return f"https://covers.openlibrary.org/b/id/{cover_id}-M.jpg"
        except Exception:
            pass

        return None

    def find_cover(self, book: Book) -> Optional[str]:
        """Mencari cover buku dengan mencoba berbagai sumber secara bertingkat.
        
        Urutan pencarian:
        1. Wikipedia Indonesia API
        2. Google Books API
        3. Open Library API
        
        Args:
            book: Objek Book yang ingin dicari sampulnya.
            
        Returns:
            Optional[str]: URL sampul jika ditemukan dari salah satu sumber.
        """
        # 1. Coba Wikipedia
        url = self.fetch_from_wikipedia(book.title)
        if url:
            return url

        # 2. Coba Google Books
        url = self.fetch_from_google_books(book.title, book.author)
        if url:
            return url

        # 3. Coba Open Library
        url = self.fetch_from_open_library(book.title, book.author)
        if url:
            return url

        return None

    def populate_covers(self, books: List[Book], limit: Optional[int] = None) -> int:
        """Mengisi dan menyimpan sampul untuk daftar buku yang belum memiliki cover.
        
        Args:
            books: Daftar buku yang akan dicari sampulnya.
            limit: Batas maksimal buku yang diproses (opsional).
            
        Returns:
            int: Jumlah sampul baru yang berhasil ditemukan dan disimpan.
        """
        found_count = 0
        target_books = books[:limit] if limit else books

        for book in target_books:
            b_id_str = str(book.id)
            if b_id_str in self._cache and self._cache[b_id_str]:
                continue

            print(f"Mencari sampul untuk [{book.id}] '{book.title}'...", end=" ", flush=True)
            cover_url = self.find_cover(book)
            if cover_url:
                self._cache[b_id_str] = cover_url
                found_count += 1
                print(f"DITEMUKAN -> {cover_url[:60]}...")
            else:
                print("Tidak ditemukan.")

        self.save_storage()
        return found_count


if __name__ == "__main__":
    print("=== PENCARIAN OTOMATIS SAMPUL BUKU ===")
    repo = BookRepository(DATA_PATH)
    all_books = repo.get_all()
    print(f"Total buku yang akan diproses: {len(all_books)}")

    fetcher = CoverFetcher()
    # Proses pencarian sampul buku
    new_found = fetcher.populate_covers(all_books)
    print(f"\nSelesai! Berhasil menyimpan {new_found} sampul baru ke {COVERS_JSON_PATH}")

