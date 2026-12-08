"""Definisi model data untuk sistem rekomendasi buku.

Memuat representasi entitas buku, agregasi genre, dan hasil buku berbobot skor.
"""

from dataclasses import dataclass, asdict
from typing import Optional, Dict, Any


@dataclass
class Book:
    """Representasi data sebuah buku."""
    id: int
    title: str
    author: str
    description: str
    genre: str
    year: int
    cover_url: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        """Mengonversi objek Book menjadi dictionary serializable JSON."""
        return asdict(self)


@dataclass
class GenreCount:
    """Representasi agregasi genre dan total buku di dalamnya."""
    name: str
    count: int

    def to_dict(self) -> Dict[str, Any]:
        """Mengonversi objek GenreCount menjadi dictionary serializable JSON."""
        return asdict(self)


@dataclass
class ScoredBook:
    """Representasi buku dengan skor relevansi dan alasan rekomendasi."""
    book: Book
    score: float
    reason: str

    def to_dict(self) -> Dict[str, Any]:
        """Mengonversi objek ScoredBook menjadi dictionary serializable JSON."""
        return {
            "book": self.book.to_dict(),
            "score": round(float(self.score), 4),
            "reason": self.reason
        }

