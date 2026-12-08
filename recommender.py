"""Mesin rekomendasi berbasis konten (Content-Based Filtering).

Menggunakan representasi TF-IDF (1-2 gram) dan Cosine Similarity untuk
pencarian, kemiripan buku, rekomendasi genre, dan personalisasi profil.
"""

from typing import List, Optional, Dict
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

import config
from models import Book, ScoredBook
from preprocessor import TextPreprocessor


class RecommenderEngine:
    """Mesin komputasi rekomendasi buku berbasis konten."""

    def __init__(self, preprocessor: Optional[TextPreprocessor] = None) -> None:
        """Inisialisasi mesin rekomendasi.
        
        Args:
            preprocessor: Objek pembersih teks. Jika None, dibuat instansiasi baru.
        """
        self.preprocessor = preprocessor or TextPreprocessor()
        self.vectorizer: Optional[TfidfVectorizer] = None
        self.tfidf_matrix = None
        self.similarity_matrix = None
        self.books: List[Book] = []
        self._book_index_map: Dict[int, int] = {}

    def fit(self, books: List[Book]) -> None:
        """Melatih model TF-IDF dan menghitung matriks cosine similarity.
        
        Dijalankan sekali saat inisialisasi aplikasi untuk performa optimal.
        
        Args:
            books: Daftar seluruh objek Book.
        """
        self.books = list(books)
        self._book_index_map = {book.id: idx for idx, book in enumerate(self.books)}

        # Buat dokumen teks untuk setiap buku
        documents = [self.preprocessor.build_document(b) for b in self.books]

        # Vectorizer dengan n-gram (1, 2) dan sublinear TF
        self.vectorizer = TfidfVectorizer(
            ngram_range=(1, 2),
            sublinear_tf=True,
            min_df=1
        )
        self.tfidf_matrix = self.vectorizer.fit_transform(documents)

        # Matriks cosine similarity penuh antar buku (N x N)
        self.similarity_matrix = cosine_similarity(self.tfidf_matrix, self.tfidf_matrix)

    def similar_to(self, book_id: int, k: int = config.SIMILAR_K) -> List[ScoredBook]:
        """Mencari buku yang paling mirip dengan buku tertentu.
        
        Kombinasi skor: 0.8 * kemiripan_teks + 0.2 * (1 jika genre sama, 0 jika beda).
        Buku itu sendiri dikeluarkan dari hasil.
        
        Args:
            book_id: ID buku acuan.
            k: Jumlah buku rekomendasi yang diinginkan.
            
        Returns:
            List[ScoredBook]: Daftar rekomendasi buku serupa berbobot skor.
        """
        if book_id not in self._book_index_map or self.similarity_matrix is None:
            return []

        target_idx = self._book_index_map[book_id]
        target_book = self.books[target_idx]
        text_sims = self.similarity_matrix[target_idx]

        scored_candidates: List[ScoredBook] = []
        for idx, book in enumerate(self.books):
            if idx == target_idx:
                continue

            same_genre = 1.0 if book.genre.lower() == target_book.genre.lower() else 0.0
            combined_score = (
                config.TEXT_WEIGHT * float(text_sims[idx]) +
                config.GENRE_WEIGHT * same_genre
            )

            if same_genre == 1.0:
                reason = f"Genre sama ({book.genre}) dan tema cerita serupa"
            else:
                reason = f"Kemiripan alur cerita dengan {target_book.title}"

            scored_candidates.append(
                ScoredBook(book=book, score=combined_score, reason=reason)
            )

        # Urutkan berdasarkan skor menurun, seri dipecah dengan tahun terbaru
        scored_candidates.sort(
            key=lambda x: (x.score, x.book.year, x.book.id),
            reverse=True
        )

        return scored_candidates[:k]

    def search(
        self,
        query: str,
        k: int = config.DEFAULT_K,
        genre: Optional[str] = None
    ) -> List[ScoredBook]:
        """Mencari buku berdasarkan query kata kunci atau selera cerita.
        
        Args:
            query: Kata kunci pencarian pengguna.
            k: Jumlah hasil maksimal.
            genre: Opsi filter genre tertentu.
            
        Returns:
            List[ScoredBook]: Hasil pencarian berbobot skor kemiripan.
        """
        if not query or not query.strip() or self.vectorizer is None or self.tfidf_matrix is None:
            return []

        cleaned_query = self.preprocessor.clean(query)
        if not cleaned_query:
            # Jika semua kata terhapus oleh stopwords, coba pakai query lowercase asli tanpa tanda baca
            raw_tokens = [w for w in query.lower().split() if w.isalnum()]
            cleaned_query = " ".join(raw_tokens)
            if not cleaned_query:
                return []

        query_vec = self.vectorizer.transform([cleaned_query])
        sim_scores = cosine_similarity(query_vec, self.tfidf_matrix).flatten()

        results: List[ScoredBook] = []
        genre_filter = genre.strip().lower() if genre and genre.strip() else None

        for idx, score in enumerate(sim_scores):
            score_val = float(score)
            if score_val < config.SEARCH_MIN_SCORE:
                continue

            book = self.books[idx]
            if genre_filter and book.genre.lower() != genre_filter:
                continue

            reason = "Cocok dengan kata kunci pencarian"
            if genre_filter:
                reason = f"Cocok dengan pencarian di genre {book.genre}"

            results.append(ScoredBook(book=book, score=score_val, reason=reason))

        results.sort(
            key=lambda x: (x.score, x.book.year, x.book.id),
            reverse=True
        )

        return results[:k]

    def recommend_for_genres(
        self,
        genres: List[str],
        k: int = config.DEFAULT_K
    ) -> List[ScoredBook]:
        """Memberikan rekomendasi cold start berdasarkan satu atau beberapa genre pilihan.
        
        Menghitung centroid vektor TF-IDF dari genre terpilih untuk memprioritaskan
        buku paling representatif. Jika kandidat kurang dari k, sisa kuota diisi
        dengan buku paling relevan dari luar genre terpilih.
        
        Args:
            genres: Daftar nama genre yang dipilih pengguna.
            k: Total buku rekomendasi yang diinginkan.
            
        Returns:
            List[ScoredBook]: Daftar rekomendasi buku berbobot skor.
        """
        if not self.books:
            return []

        clean_genres = {g.strip().lower() for g in genres if g and g.strip()}
        if not clean_genres:
            # Fallback jika tidak ada genre: kembalikan buku-buku terbaru
            sorted_by_year = sorted(self.books, key=lambda b: (b.year, b.id), reverse=True)
            return [
                ScoredBook(book=b, score=1.0, reason="Buku pilihan pembaca")
                for b in sorted_by_year[:k]
            ]

        # Temukan index buku-buku yang masuk ke genre terpilih
        chosen_indices = [
            idx for idx, b in enumerate(self.books)
            if b.genre.lower() in clean_genres
        ]

        if not chosen_indices:
            # Genre tidak cocok dengan apapun, fallback ke default terbaru
            sorted_by_year = sorted(self.books, key=lambda b: (b.year, b.id), reverse=True)
            return [
                ScoredBook(book=b, score=1.0, reason="Buku rekomendasi pilihan")
                for b in sorted_by_year[:k]
            ]

        # Hitung centroid dari vektor TF-IDF buku terpilih
        chosen_vectors = self.tfidf_matrix[chosen_indices]
        centroid = np.asarray(chosen_vectors.mean(axis=0))

        # Hitung kemiripan semua buku terhadap centroid
        sims_to_centroid = cosine_similarity(centroid, self.tfidf_matrix).flatten()

        primary_results: List[ScoredBook] = []
        fallback_candidates: List[ScoredBook] = []

        for idx, book in enumerate(self.books):
            sim_score = float(sims_to_centroid[idx])
            if idx in chosen_indices:
                reason = f"Buku pilihan di genre {book.genre}"
                primary_results.append(ScoredBook(book=book, score=sim_score, reason=reason))
            else:
                reason = "Mirip dengan genre pilihanmu"
                fallback_candidates.append(ScoredBook(book=book, score=sim_score, reason=reason))

        # Urutkan buku genre terpilih berdasarkan skor centroid, tahun terbaru
        primary_results.sort(
            key=lambda x: (x.score, x.book.year, x.book.id),
            reverse=True
        )

        if len(primary_results) >= k:
            return primary_results[:k]

        # Jika kurang dari k, isi kekurangannya dengan buku di luar genre terpilih yang paling mirip
        fallback_candidates.sort(
            key=lambda x: (x.score, x.book.year, x.book.id),
            reverse=True
        )

        needed = k - len(primary_results)
        return primary_results + fallback_candidates[:needed]

    def recommend_personalized(
        self,
        genres: List[str],
        liked_ids: List[int],
        k: int = config.DEFAULT_K
    ) -> List[ScoredBook]:
        """Rekomendasi gabungan personalisasi dari riwayat disukai (liked) dan preferensi genre.
        
        Args:
            genres: Daftar genre favorit.
            liked_ids: Daftar ID buku yang disukai pengguna.
            k: Jumlah rekomendasi yang diminta.
            
        Returns:
            List[ScoredBook]: Hasil rekomendasi personalisasi berbobot skor.
        """
        valid_liked = [b_id for b_id in liked_ids if b_id in self._book_index_map]
        if not valid_liked:
            # Jika belum ada buku yang disukai, gunakan rekomendasi cold start genre
            return self.recommend_for_genres(genres, k)

        liked_indices = [self._book_index_map[b_id] for b_id in valid_liked]
        liked_vectors = self.tfidf_matrix[liked_indices]
        profile_vector = np.asarray(liked_vectors.mean(axis=0))

        # Hitung cosine similarity profil terhadap seluruh buku
        profile_sims = cosine_similarity(profile_vector, self.tfidf_matrix).flatten()

        clean_genres = {g.strip().lower() for g in genres if g and g.strip()}
        liked_set = set(valid_liked)

        results: List[ScoredBook] = []
        has_genre_filter = bool(clean_genres)

        for idx, book in enumerate(self.books):
            # Keluarkan buku yang sudah disukai
            if book.id in liked_set:
                continue

            prof_sim = float(profile_sims[idx])

            if has_genre_filter:
                genre_match = 1.0 if book.genre.lower() in clean_genres else 0.0
                combined_score = (
                    config.PROFILE_WEIGHT * prof_sim +
                    config.GENRE_PREF_WEIGHT * genre_match
                )
                if genre_match == 1.0:
                    reason = f"Cocok dengan selera bacaan dan genre {book.genre}"
                else:
                    reason = "Mirip dengan buku-buku yang kamu sukai"
            else:
                combined_score = prof_sim
                reason = "Mirip dengan buku-buku yang kamu sukai"

            results.append(ScoredBook(book=book, score=combined_score, reason=reason))

        results.sort(
            key=lambda x: (x.score, x.book.year, x.book.id),
            reverse=True
        )

        return results[:k]

