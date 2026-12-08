# Sistem Rekomendasi Buku Cerita Bahasa Indonesia

Sistem rekomendasi buku cerita berbahasa Indonesia berbasis web menggunakan pendekatan **Content-Based Filtering** dengan representasi **TF-IDF (Term Frequency - Inverse Document Frequency)** dan kemiripan **Cosine Similarity**. 

Aplikasi ini dibangun menggunakan arsitektur modular dengan **Flask**, **pandas**, dan **scikit-learn** di sisi backend, serta antarmuka web modern, responsif, dan interaktif (**HTML5, CSS3, Vanilla JavaScript**) tanpa framework frontend maupun build step yang rumit.

---

## 🌟 Fitur Utama

1. **Alur Onboarding Interaktif (`/welcome`)**:
   - Pengguna baru langsung diarahkan untuk memilih satu atau beberapa genre cerita favorit.
   - Preferensi disimpan secara lokal di browser (`localStorage`) melalui modul `PreferenceStore`.
2. **Beranda & Rekomendasi "Untukmu" (`/`)**:
   - Rekomendasi personalisasi *cold start* berbasis kemiripan centroid TF-IDF dari genre terpilih.
   - Personalisasi dinamis saat pengguna menyukai buku (tombol *Suka*), menggabungkan profil buku yang disukai dan preferensi genre.
   - Katalog buku lengkap (105 buku) dengan filter genre dan pagination interaktif.
3. **Pencarian Cerdas (`/search?q=...`)**:
   - Pencarian bebas berdasarkan judul, latar cerita, tema (misal: *"kisah kerajaan dan perjuangan"*, *"cinta masa sma"*, *"misteri pembunuhan"*).
   - Opsi filter berdasarkan genre tertentu.
   - Dilengkapi skor kecocokan persentase dan alasan relevansi yang transparan.
4. **Detail Buku & 5 Buku Serupa (`/book/<id>`)**:
   - Menampilkan informasi lengkap: judul, penulis, genre, tahun terbit, dan sinopsis cerita.
   - Tombol *Suka* interaktif untuk melatih preferensi pembaca.
   - Menampilkan **5 buku paling serupa** berdasarkan kombinasi bobot alur cerita dan genre.
5. **Integrasi Sampul Buku Asli & Graceful Fallback**:
   - Terintegrasi dengan pemetaan gambar sampul asli di `data/book_covers.json`.
   - Menggunakan sistem fallback otomatis: jika link gambar kosong, rusak, atau terkena rate limit, antarmuka otomatis menampilkan kartu sampul visual SVG/CSS yang rapi dengan ikon, judul, dan penulis.
6. **Performa Tinggi**:
   - Matriks TF-IDF dan Cosine Similarity dihitung **sekali saat aplikasi start** (*in-memory*), bukan per-request HTTP.

---

## 📁 Struktur Direktori Proyek

```text
sistemRekomenBuku/
│
├── datasetPksaipul.csv      # File dataset asli (105 buku, tanpa diubah)
├── config.py                # Parameter konfigurasi, bobot, host/port, dan konstanta
├── models.py                # Data class: Book, GenreCount, ScoredBook
├── repository.py            # Repositori pemuatan CSV & resolusi sampul buku
├── preprocessor.py          # Pra-pemrosesan teks (pembersihan, stopwords, stemming)
├── recommender.py           # Mesin TF-IDF, Cosine Similarity, & Personalisasi
├── service.py               # Lapisan orkestrasi bisnis (RecommendationService)
├── cover_fetcher.py         # Skrip pencarian sampul buku otomatis dari API publik
├── check_urls.py            # Skrip diagnostik dan audit validitas link sampul buku
├── app.py                   # Server Flask (API Controller & Web Routes)
│
├── data/
│   └── book_covers.json     # Pemetaan 105 buku ke link URL gambar sampul asli
├── requirements.txt         # Daftar pustaka dependensi Python
├── evaluate_sample.py       # Skrip evaluasi manual 5 buku & 5 query di terminal
├── README.md                # Dokumentasi sistem, instalasi, dan panduan teknis
│
├── static/
│   ├── css/
│   │   └── style.css        # Desain antarmuka modern & responsif (dark/light contrast)
│   └── js/
│       ├── preferences.js   # PreferenceStore (localStorage browser)
│       └── app.js           # Komponen UI, interaksi kartu, like, dan fetch API
│
├── templates/
│   ├── base.html            # Template layout dasar (navbar & footer)
│   ├── index.html           # Halaman beranda & katalog buku dengan pagination
│   ├── welcome.html         # Halaman onboarding pemilihan genre
│   ├── search.html          # Halaman pencarian buku cerdas
│   ├── detail.html          # Halaman rincian buku & 5 buku serupa
│   └── 404.html             # Halaman penanganan 404 Not Found
│
└── tests/
    ├── __init__.py
    ├── test_api.py          # Pengujian integrasi endpoint API Flask
    ├── test_book_covers.py  # Pengujian struktur dan resolusi sampul buku
    ├── test_cover_fetcher.py# Pengujian fungsi modul cover fetcher
    ├── test_pages.py        # Pengujian render halaman web HTML
    ├── test_recommender.py  # Pengujian unit mesin TF-IDF & logika rekomendasi
    └── test_repository.py   # Pengujian unit repositori data & filter genre
```

---

## 🛠️ Persyaratan Sistem & Instalasi

### 1. Kebutuhan Lingkungan
- Python versi **3.10** atau lebih baru (telah diuji pada Python 3.10 - 3.14).
- Pip (Python Package Manager).

### 2. Instalasi Dependensi
Jalankan perintah berikut di terminal:

```bash
pip install -r requirements.txt
```

Pustaka yang digunakan:
- `flask`: Web framework ringan untuk REST API dan penyajian halaman web.
- `pandas`: Pemuatan dan manipulasi dataset CSV *in-memory*.
- `scikit-learn`: Ekstraksi fitur TF-IDF Vectorizer dan perhitungan Cosine Similarity.
- `PySastrawi`: Stemming dan stopword remover bahasa Indonesia (dengan fallback kamus bawaan).
- `pytest`: Kerangka pengujian unit dan integrasi otomatis.

---

## 🚀 Cara Menjalankan Aplikasi

Aplikasi dapat dijalankan dengan perintah:

```bash
python app.py
```

Setelah server aktif, buka peramban web dan akses:
👉 **[http://127.0.0.1:5000](http://127.0.0.1:5000)** (atau **http://localhost:5000**)

> [!NOTE]
> **Penting Mengenai Pengeditan Sampul Buku:**
> Data buku dan pemetaan sampul dari `data/book_covers.json` dimuat ke memori saat server startup. Jika Anda melakukan perubahan atau menambahkan link pada `data/book_covers.json`, **restart server Flask** (`Ctrl + C` lalu jalankan kembali `python app.py`) agar data terbaru diterapkan di antarmuka web.

---

## 🖼️ Panduan Pengelolaan Sampul Buku (`book_covers.json`)

Setiap entri buku di `data/book_covers.json` memiliki struktur:
```json
"1": {
  "title": "Dilan: Dia adalah Dilanku Tahun 1990",
  "author": "Pidi Baiq",
  "year": 2014,
  "genre": "Romance",
  "cover_url": "https://www.belbuk.com/images/products/.../cover.jpg"
}
```

### Tips Pengambilan Link Gambar:
1. **Wajib Direct Image Link:** Pastikan URL mengarah langsung ke file gambar (berakhiran `.jpg`, `.jpeg`, `.png`, `.webp`, dll).
2. **Bukan Tautan Halaman Web:** Jangan menggunakan URL halaman produk toko buku (misal berakhiran `.html` atau `/produk/...`) karena tag `<img>` browser tidak dapat merender halaman web sebagai gambar.
3. **Sumber Gambar yang Direkomendasikan:**
   - **Bukukita / Belbuk (Direct Image):** Salin langsung alamat gambarnya (biasanya di `/displaybuku/` atau `/images/products/`).
   - **Wikipedia / Wikimedia:** Sangat cepat dan stabil (misal: `https://upload.wikimedia.org/wikipedia/id/...jpg`).
   - **Google Books / Goodreads CDN.**
   - **Aset Lokal:** Simpan gambar di folder `static/img/covers/{id}.jpg` dan isi `"cover_url": "/static/img/covers/{id}.jpg"` agar terbebas dari risiko broken link atau rate-limiting eksternal.

---

## 🧪 Pengujian & Skrip Pembantu

### 1. Menjalankan Tes Otomatis (Pytest)
Seluruh **28 pengujian unit dan integrasi** dapat dijalankan dengan perintah:

```bash
python -m pytest tests/ -v
```

### 2. Evaluasi Sampel Rekomendasi
Untuk melihat evaluasi keluaran rekomendasi 5 buku acuan dan 5 contoh query pencarian di terminal:

```bash
python evaluate_sample.py
```

### 3. Validasi Link Sampul Buku
Untuk memeriksa status kelengkapan sampul dan mendeteksi link yang bermasalah:

```bash
python check_urls.py
```

### 4. Pengambil Sampul Otomatis (API Publik)
Untuk mencoba mengambil cover buku dari Wikipedia Indonesia, Google Books, dan Open Library:

```bash
python cover_fetcher.py
```

---

## 📡 Dokumentasi Endpoint API

Semua respons API menggunakan format JSON standar:

| Metode | Endpoint | Parameter Query / Body | Keterangan |
|---|---|---|---|
| `GET` | `/api/genres` | - | Mengembalikan daftar genre unik beserta jumlah bukunya. |
| `GET` | `/api/books` | `genre` (opsional), `page` (default 1), `per_page` (default 12) | Daftar buku dengan filter genre dan pagination. |
| `GET` | `/api/books/<id>` | - | Detail lengkap buku berdasarkan ID numerik (404 jika tidak ada). |
| `GET` | `/api/similar/<id>` | `k` (default 5) | Daftar $k$ buku paling serupa dengan buku acuan. |
| `GET` | `/api/search` | `q` (wajib), `genre` (opsional), `k` (default 10) | Pencarian buku berdasarkan teks kata kunci (400 jika `q` kosong). |
| `GET` | `/api/recommend` | `genres` (dipisah koma), `k` (default 10) | Rekomendasi cold start berdasarkan preferensi genre. |
| `POST` | `/api/recommend/personalized` | Body JSON: `{"genres": [...], "liked_ids": [...], "k": 10}` | Rekomendasi personalisasi gabungan riwayat disukai dan genre. |

---

## 📌 Asumsi Desain & Keputusan Teknis

1. **Integritas File Dataset**:
   - File dataset asli (`datasetPksaipul.csv`, 105 entri) tidak dimodifikasi.
   - Dataset menggunakan delimiter titik koma (`;`). Loader data memetakan kolom (`judul`, `genre`, `penulis`, `tahun_terbit`, `sinopsis`) ke model standar (`title`, `genre`, `author`, `year`, `description`).
2. **Formula Pembobotan Dokumen Teks**:
   - Dokumen per buku disusun dari:
     $$\text{Dokumen} = \text{title} + \text{" "} + \text{author} + \text{" "} + (\text{genre} \times 3) + \text{" "} + \text{description}$$
   - Pengulangan kata genre sebanyak 3 kali (`GENRE_REPEAT=3`) bertujuan memberikan sinyal klasifikasi yang seimbang terhadap sinopsis deskripsi yang lebih panjang.
   - Tahun terbit (`year`) digunakan sebagai pemecah seri (*tie-breaker*) agar buku yang lebih mutakhir diprioritaskan saat skor kemiripan sama.
3. **Kemiripan Buku Serupa (`similar_to`)**:
   - Menggunakan kombinasi:
     $$\text{Skor} = 0.8 \times \text{Cosine}_{\text{teks}} + 0.2 \times (\text{1 jika genre sama, 0 jika beda})$$
   - Buku itu sendiri secara tegas dikeluarkan dari daftar rekomendasi.
4. **Penanganan Kasus Tepi Genre Sedikit ($\le 3$ buku)**:
   - Beberapa genre seperti *Misteri* (2 buku), *Thriller* (3 buku), dan *Cerita Anak* (3 buku) memiliki jumlah buku kurang dari kuota rekomendasi default $k=5$.
   - **Solusi**: Algoritma merekomendasikan seluruh buku dalam genre tersebut terlebih dahulu, kemudian secara cerdas mengisi sisa kuota yang belum terpenuhi menggunakan buku dari luar genre yang memiliki kedekatan alur tertinggi terhadap vektor centroid genre dengan keterangan *"Mirip dengan genre pilihanmu"*.
5. **Pemisahan State Klien & Server**:
   - Interaksi pengguna (pilihan genre dan buku yang disukai) dikelola di sisi klien melalui `PreferenceStore` (`localStorage`).
   - Pendekatan ini memungkinkan pengalaman pengguna yang instan dan bebas sesi/akun tanpa memerlukan database relational tambahan.
