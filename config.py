"""Konfigurasi aplikasi dan parameter model rekomendasi.

File ini memuat semua konstanta, pembobotan, dan path file yang digunakan
oleh seluruh komponen sistem.
"""

from pathlib import Path

# Path dataset utama
BASE_DIR: Path = Path(__file__).resolve().parent
DATA_PATH: Path = BASE_DIR / "datasetPksaipul.csv"

# Parameter pembobotan teks dan rekomendasi
GENRE_REPEAT: int = 3
TEXT_WEIGHT: float = 0.8
GENRE_WEIGHT: float = 0.2
SEARCH_MIN_SCORE: float = 0.05
PROFILE_WEIGHT: float = 0.7
GENRE_PREF_WEIGHT: float = 0.3

# Parameter batas jumlah rekomendasi default
DEFAULT_K: int = 10
SIMILAR_K: int = 5

# Port aplikasi Flask
FLASK_HOST: str = "127.0.0.1"
FLASK_PORT: int = 5000
FLASK_DEBUG: bool = False

