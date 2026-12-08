"""Service layer yang mengorkestrasi BookRepository dan RecommenderEngine.

Menyediakan antarmuka tunggal untuk kontroler API dan halaman web.
"""

from pathlib import Path
from typing import List, Optional, Dict, Any, Union
import math

import config
from models import Book, GenreCount, ScoredBook
from repository import BookRepository
from preprocessor import TextPreprocessor
from recommender import RecommenderEngine


class RecommendationService:
    """Layanan penyedia data dan rekomendasi buku."""

    def __init__(self) -> None:
        """Inisialisasi service."""
        self.repo: Optional[BookRepository] = None
        self.engine: Optional[RecommenderEngine] = None

    def init_app(self, csv_path: Optional[Union[str, Path]] = None) -> None:
        """Memuat dataset dan melatih model rekomendasi sekali pada saat aplikasi start.
        
        Args:
            csv_path: Lokasi file CSV. Jika None, gunakan DATA_PATH dari config.
        """
        target_path = csv_path or config.DATA_PATH
        self.repo = BookRepository(target_path)
        
        preprocessor = TextPreprocessor()
        self.engine = RecommenderEngine(preprocessor)
        self.engine.fit(self.repo.get_all())

    def get_genres(self) -> List[GenreCount]:
        """Mengambil seluruh daftar genre dan jumlah buku tiap genre.
        
        Returns:
            List[GenreCount]: Daftar genre terurut abjad.
        """
        if not self.repo:
            return []
        return self.repo.get_genres()

    def get_books(
        self,
        genre: Optional[str] = None,
        page: int = 1,
        per_page: int = 12
    ) -> Dict[str, Any]:
        """Mengambil daftar buku dengan filter opsional genre dan pagination.
        
        Args:
            genre: Nama genre untuk penyaringan (opsional).
            page: Halaman data saat ini (1-based index).
            per_page: Jumlah buku per halaman.
            
        Returns:
            Dict[str, Any]: Metadata pagination dan daftar buku.
        """
        if not self.repo:
            return {"total": 0, "page": page, "per_page": per_page, "total_pages": 0, "books": []}

        if genre and genre.strip():
            books = self.repo.filter_by_genres([genre.strip()])
        else:
            books = self.repo.get_all()

        total = len(books)
        total_pages = max(1, math.ceil(total / per_page)) if per_page > 0 else 1
        page = max(1, min(page, total_pages))

        start_idx = (page - 1) * per_page
        end_idx = start_idx + per_page
        paginated_books = books[start_idx:end_idx]

        return {
            "total": total,
            "page": page,
            "per_page": per_page,
            "total_pages": total_pages,
            "books": [b.to_dict() for b in paginated_books],
        }

    def get_book(self, book_id: int) -> Optional[Book]:
        """Mengambil detail satu buku berdasarkan ID.
        
        Args:
            book_id: ID unik buku.
            
        Returns:
            Optional[Book]: Objek buku jika ada, selain itu None.
        """
        if not self.repo:
            return None
        return self.repo.get_by_id(book_id)

    def similar(self, book_id: int, k: int = config.SIMILAR_K) -> List[ScoredBook]:
        """Mendapatkan daftar rekomendasi buku yang mirip dengan ID acuan.
        
        Args:
            book_id: ID buku acuan.
            k: Jumlah buku rekomendasi.
            
        Returns:
            List[ScoredBook]: Daftar buku serupa dengan skor dan alasan.
        """
        if not self.engine:
            return []
        return self.engine.similar_to(book_id, k=k)

    def search(
        self,
        query: str,
        k: int = config.DEFAULT_K,
        genre: Optional[str] = None
    ) -> List[ScoredBook]:
        """Mencari buku berdasarkan query kata kunci bebas dan genre opsional.
        
        Args:
            query: Kata kunci pencarian.
            k: Jumlah maksimal hasil yang dikembalikan.
            genre: Opsi saringan genre.
            
        Returns:
            List[ScoredBook]: Hasil pencarian berbobot.
        """
        if not self.engine:
            return []
        return self.engine.search(query, k=k, genre=genre)

    def recommend(self, genres: List[str], k: int = config.DEFAULT_K) -> List[ScoredBook]:
        """Rekomendasi cold start berdasarkan preferensi genre pengguna.
        
        Args:
            genres: Daftar nama genre pilihan.
            k: Jumlah rekomendasi yang diminta.
            
        Returns:
            List[ScoredBook]: Daftar buku berbobot skor.
        """
        if not self.engine:
            return []
        return self.engine.recommend_for_genres(genres, k=k)

    def recommend_personalized(
        self,
        genres: List[str],
        liked_ids: List[int],
        k: int = config.DEFAULT_K
    ) -> List[ScoredBook]:
        """Rekomendasi personalisasi menggabungkan riwayat suka dan genre favorit.
        
        Args:
            genres: Daftar nama genre terpilih.
            liked_ids: Daftar ID buku yang disukai pembaca.
            k: Jumlah rekomendasi.
            
        Returns:
            List[ScoredBook]: Buku rekomendasi terbaik yang belum pernah disukai.
        """
        if not self.engine:
            return []
        return self.engine.recommend_personalized(genres, liked_ids=liked_ids, k=k)


# Singleton instance layanan rekomendasi
service = RecommendationService()

