"""Aplikasi Web Flask Sistem Rekomendasi Buku Cerita Indonesia.

Menyediakan API JSON dan tampilan web interaktif berbasis Content-Based Filtering.
"""

from typing import Tuple, Any, List
from flask import Flask, jsonify, request, render_template, Response
import config
from service import service

app = Flask(__name__)

# Inisialisasi dataset dan model rekomendasi sekali saat startup
service.init_app()


# ==============================================================================
# CONTROLLER HALAMAN (WEB UI)
# ==============================================================================

@app.route("/")
def index() -> str:
    """Halaman beranda utama dengan rekomendasi 'Untukmu' dan katalog buku."""
    genres = service.get_genres()
    return render_template("index.html", genres=genres)


@app.route("/welcome")
def welcome() -> str:
    """Halaman onboarding untuk pengguna baru memilih preferensi genre."""
    genres = service.get_genres()
    return render_template("welcome.html", genres=genres)


@app.route("/search")
def search_page() -> str:
    """Halaman eksplorasi dan hasil pencarian buku berdasarkan kata kunci."""
    genres = service.get_genres()
    query = request.args.get("q", "").strip()
    selected_genre = request.args.get("genre", "").strip()
    return render_template(
        "search.html",
        genres=genres,
        query=query,
        selected_genre=selected_genre
    )


@app.route("/book/<int:book_id>")
def detail_page(book_id: int) -> Tuple[str, int]:
    """Halaman rincian informasi buku dan 5 buku serupa."""
    book = service.get_book(book_id)
    if not book:
        return render_template("404.html", message="Buku yang Anda cari tidak ditemukan."), 404

    similar_books = service.similar(book_id, k=config.SIMILAR_K)
    return render_template("detail.html", book=book, similar_books=similar_books), 200


# ==============================================================================
# CONTROLLER API (JSON ENDPOINTS)
# ==============================================================================

@app.route("/api/genres", methods=["GET"])
def api_genres() -> Response:
    """Endpoint daftar genre unik dan jumlah buku di tiap genre."""
    genres = service.get_genres()
    return jsonify([g.to_dict() for g in genres])


@app.route("/api/books", methods=["GET"])
def api_books() -> Response:
    """Endpoint daftar buku dengan filter genre dan pagination."""
    genre = request.args.get("genre", "").strip() or None
    try:
        page = max(1, int(request.args.get("page", 1)))
        per_page = max(1, min(100, int(request.args.get("per_page", 12))))
    except ValueError:
        return jsonify({"error": "Parameter page dan per_page harus berupa bilangan bulat positif."}), 400

    data = service.get_books(genre=genre, page=page, per_page=per_page)
    return jsonify(data)


@app.route("/api/books/<int:book_id>", methods=["GET"])
def api_book_detail(book_id: int) -> Tuple[Response, int]:
    """Endpoint detail data sebuah buku berdasarkan ID."""
    book = service.get_book(book_id)
    if not book:
        return jsonify({"error": f"Buku dengan ID {book_id} tidak ditemukan."}), 404
    return jsonify(book.to_dict()), 200


@app.route("/api/similar/<int:book_id>", methods=["GET"])
def api_similar(book_id: int) -> Tuple[Response, int]:
    """Endpoint daftar buku yang serupa dengan buku acuan."""
    book = service.get_book(book_id)
    if not book:
        return jsonify({"error": f"Buku acuan dengan ID {book_id} tidak ditemukan."}), 404

    try:
        k = max(1, min(50, int(request.args.get("k", config.SIMILAR_K))))
    except ValueError:
        return jsonify({"error": "Parameter k harus berupa bilangan bulat positif."}), 400

    results = service.similar(book_id, k=k)
    return jsonify({
        "book_id": book_id,
        "k": k,
        "results": [r.to_dict() for r in results]
    }), 200


@app.route("/api/search", methods=["GET"])
def api_search() -> Tuple[Response, int]:
    """Endpoint pencarian buku berdasarkan kata kunci atau nuansa cerita."""
    query = request.args.get("q", "").strip()
    if not query:
        return jsonify({"error": "Parameter pencarian 'q' wajib diisi dan tidak boleh kosong."}), 400

    try:
        k = max(1, min(50, int(request.args.get("k", config.DEFAULT_K))))
    except ValueError:
        return jsonify({"error": "Parameter k harus berupa bilangan bulat positif."}), 400

    genre = request.args.get("genre", "").strip() or None
    results = service.search(query=query, k=k, genre=genre)

    return jsonify({
        "query": query,
        "genre": genre,
        "k": k,
        "total": len(results),
        "results": [r.to_dict() for r in results]
    }), 200


@app.route("/api/recommend", methods=["GET"])
def api_recommend() -> Tuple[Response, int]:
    """Endpoint rekomendasi cold start berdasarkan satu atau lebih genre."""
    genres_param = request.args.get("genres", "").strip()
    genres_list = [g.strip() for g in genres_param.split(",") if g.strip()]

    try:
        k = max(1, min(50, int(request.args.get("k", config.DEFAULT_K))))
    except ValueError:
        return jsonify({"error": "Parameter k harus berupa bilangan bulat positif."}), 400

    results = service.recommend(genres=genres_list, k=k)
    return jsonify({
        "genres": genres_list,
        "k": k,
        "total": len(results),
        "results": [r.to_dict() for r in results]
    }), 200


@app.route("/api/recommend/personalized", methods=["POST"])
def api_recommend_personalized() -> Tuple[Response, int]:
    """Endpoint rekomendasi gabungan preferensi genre dan riwayat disukai (liked)."""
    payload = request.get_json(silent=True) or {}
    genres = payload.get("genres", [])
    if isinstance(genres, str):
        genres = [genres]
    elif not isinstance(genres, list):
        genres = []

    liked_ids_raw = payload.get("liked_ids", [])
    liked_ids: List[int] = []
    if isinstance(liked_ids_raw, list):
        for item in liked_ids_raw:
            try:
                liked_ids.append(int(item))
            except (ValueError, TypeError):
                continue

    try:
        k = max(1, min(50, int(payload.get("k", config.DEFAULT_K))))
    except (ValueError, TypeError):
        k = config.DEFAULT_K

    results = service.recommend_personalized(genres=genres, liked_ids=liked_ids, k=k)
    return jsonify({
        "genres": genres,
        "liked_ids": liked_ids,
        "k": k,
        "total": len(results),
        "results": [r.to_dict() for r in results]
    }), 200


@app.errorhandler(404)
def handle_not_found(e: Any) -> Tuple[Response, int]:
    """Penanganan rute yang tidak ditemukan."""
    if request.path.startswith("/api/"):
        return jsonify({"error": "Resource API yang Anda minta tidak ditemukan."}), 404
    return render_template("404.html", message="Halaman yang Anda tuju tidak ditemukan."), 404


if __name__ == "__main__":
    print(f"Sistem Rekomendasi Buku aktif di http://{config.FLASK_HOST}:{config.FLASK_PORT}")
    app.run(
        host=config.FLASK_HOST,
        port=config.FLASK_PORT,
        debug=config.FLASK_DEBUG
    )

