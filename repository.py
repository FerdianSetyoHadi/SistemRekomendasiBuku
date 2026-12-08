"""Repositori buku untuk membaca, menormalkan, dan mengakses data dari CSV.

Mengelola dataset secara in-memory menggunakan pandas DataFrame tanpa mengubah
file CSV asli di disk.
"""

from pathlib import Path
from typing import List, Optional, Union, Dict, Any
import json
import pandas as pd

from models import Book, GenreCount


class BookRepository:
    """Menyediakan akses query data buku dari file CSV."""

    def __init__(self, csv_path: Optional[Union[str, Path]] = None) -> None:
        """Inisialisasi repositori buku.
        
        Args:
            csv_path: Jalur ke file CSV. Jika None, data belum dimuat.
        """
        self._df: Optional[pd.DataFrame] = None
        self._books: List[Book] = []
        self._books_by_id: dict[int, Book] = {}
        if csv_path:
            self.load(csv_path)

    def load(self, csv_path: Union[str, Path]) -> None:
        """Memuat dataset dari CSV, menormalkan kolom dan tipe data.
        
        Args:
            csv_path: Jalur ke file CSV dataset buku.
            
        Raises:
            FileNotFoundError: Jika file CSV tidak ditemukan.
            ValueError: Jika kolom wajib tidak lengkap.
        """
        path = Path(csv_path)
        if not path.exists():
            raise FileNotFoundError(f"File dataset tidak ditemukan: {path}")

        # Dataset dapat menggunakan titik koma (;) atau koma (,)
        try:
            df = pd.read_csv(path, sep=';', encoding='utf-8')
            if len(df.columns) == 1:
                df = pd.read_csv(path, sep=',', encoding='utf-8')
        except Exception:
            df = pd.read_csv(path, sep=None, engine='python', encoding='utf-8')

        # Pemetaan nama kolom ke standar
        column_mapping = {
            "judul": "title",
            "penulis": "author",
            "sinopsis": "description",
            "deskripsi": "description",
            "genre": "genre",
            "tahun_terbit": "year",
            "tahun": "year",
        }

        # Bersihkan spasi dan huruf kecil pada header kolom
        normalized_cols = {col: col.strip().lower() for col in df.columns}
        df = df.rename(columns=normalized_cols)
        df = df.rename(columns=column_mapping)

        required_cols = ["title", "author", "description", "genre", "year"]
        missing_cols = [c for c in required_cols if c not in df.columns]
        if missing_cols:
            raise ValueError(f"Kolom wajib tidak ditemukan di CSV: {missing_cols}")

        # Normalisasi data
        df["title"] = df["title"].astype(str).str.strip()
        df["author"] = df["author"].astype(str).str.strip()
        df["description"] = df["description"].astype(str).str.strip()
        df["genre"] = df["genre"].astype(str).str.strip().str.title()
        df["year"] = pd.to_numeric(df["year"], errors="coerce").fillna(0).astype(int)

        # Buat id unik terurut 1-based index
        df = df.reset_index(drop=True)
        df["id"] = df.index + 1

        # Muat mapping sampul dari data/book_covers.json
        covers_map: Dict[str, Any] = {}
        covers_file = Path(__file__).resolve().parent / "data" / "book_covers.json"
        if covers_file.exists():
            try:
                with open(covers_file, "r", encoding="utf-8") as f:
                    covers_map = json.load(f)
            except Exception:
                covers_map = {}

        def resolve_cover(book_id: int) -> Optional[str]:
            entry = covers_map.get(str(book_id)) or covers_map.get(book_id)
            if not entry:
                return None
            if isinstance(entry, dict):
                url = entry.get("cover_url", "")
            else:
                url = str(entry)
            url = url.strip() if url else ""
            return url if url else None

        self._df = df
        self._books = [
            Book(
                id=int(row["id"]),
                title=str(row["title"]),
                author=str(row["author"]),
                description=str(row["description"]),
                genre=str(row["genre"]),
                year=int(row["year"]),
                cover_url=resolve_cover(int(row["id"])),
            )
            for _, row in df.iterrows()
        ]
        self._books_by_id = {book.id: book for book in self._books}

    def get_all(self) -> List[Book]:
        """Mengembalikan seluruh daftar buku.
        
        Returns:
            List[Book]: Daftar semua buku.
        """
        return list(self._books)

    def get_by_id(self, book_id: int) -> Optional[Book]:
        """Mengambil satu buku berdasarkan ID numerik.
        
        Args:
            book_id: ID unik buku.
            
        Returns:
            Optional[Book]: Objek Book jika ditemukan, selain itu None.
        """
        return self._books_by_id.get(book_id)

    def get_genres(self) -> List[GenreCount]:
        """Mengambil daftar genre unik beserta total buku di tiap genre.
        
        Returns:
            List[GenreCount]: Daftar genre terurut abjad.
        """
        if self._df is None or self._df.empty:
            return []
        counts = self._df["genre"].value_counts().sort_index()
        return [GenreCount(name=genre, count=int(cnt)) for genre, cnt in counts.items()]

    def filter_by_genres(self, genres: List[str]) -> List[Book]:
        """Menyaring buku berdasarkan satu atau beberapa genre.
        
        Args:
            genres: Daftar nama genre yang dicari (case-insensitive).
            
        Returns:
            List[Book]: Daftar buku yang cocok dengan genre terpilih.
        """
        if not genres:
            return []
        lower_genres = {g.strip().lower() for g in genres if g and g.strip()}
        return [b for b in self._books if b.genre.lower() in lower_genres]

    def count(self) -> int:
        """Mengembalikan total jumlah buku yang dimuat.
        
        Returns:
            int: Jumlah buku.
        """
        return len(self._books)

