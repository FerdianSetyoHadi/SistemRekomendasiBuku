"""Script evaluasi manual untuk 5 buku dan 5 query pencarian."""

from config import DATA_PATH
from repository import BookRepository
from preprocessor import TextPreprocessor
from recommender import RecommenderEngine


def evaluate():
    repo = BookRepository(DATA_PATH)
    preprocessor = TextPreprocessor()
    engine = RecommenderEngine(preprocessor)
    engine.fit(repo.get_all())

    print("==================================================")
    print("EVALUASI 1: 5 BUKU DAN BUKU REKOMENDASI SERUPA")
    print("==================================================")
    sample_ids = [1, 27, 43, 63, 90]  # Dilan 1990, Laskar Pelangi, Bumi, Malin Kundang, Bumi Manusia

    for b_id in sample_ids:
        target = repo.get_by_id(b_id)
        print(f"\n[Buku Acuan ID {target.id}] {target.title} ({target.year}) | Genre: {target.genre}")
        print(f"Sinopsis: {target.description}")
        similar_books = engine.similar_to(b_id, k=3)
        print("-> 3 Rekomendasi Buku Serupa:")
        for idx, rec in enumerate(similar_books, 1):
            print(f"   {idx}. {rec.book.title} ({rec.book.genre}, {rec.book.year}) - Skor: {rec.score:.4f} | Alasan: {rec.reason}")

    print("\n==================================================")
    print("EVALUASI 2: 5 QUERY PENCARIAN")
    print("==================================================")
    queries = [
        "kisah kerajaan dan perjuangan",
        "cinta romantis remaja sma",
        "petualangan luar angkasa dunia paralel",
        "cerita rakyat anak kutukan",
        "misteri pembunuhan dan detektif"
    ]

    for q in queries:
        print(f"\n[Query]: \"{q}\"")
        search_results = engine.search(q, k=3)
        if not search_results:
            print("   (Tidak ada hasil yang cocok)")
        for idx, rec in enumerate(search_results, 1):
            print(f"   {idx}. {rec.book.title} ({rec.book.genre}, {rec.book.year}) - Skor: {rec.score:.4f} | Alasan: {rec.reason}")


if __name__ == "__main__":
    evaluate()

