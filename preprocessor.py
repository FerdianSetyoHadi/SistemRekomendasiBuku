"""Pra-pemrosesan teks bahasa Indonesia untuk TF-IDF.

Menyediakan pembersihan teks, penghapusan tanda baca dan angka,
stopword removal bahasa Indonesia, dan stemming kata dasar.
"""

import re
from typing import Set
from models import Book
import config

# Fallback daftar kata henti (stopwords) bahasa Indonesia
INDONESIAN_STOPWORDS: Set[str] = {
    "ada", "adalah", "adanya", "adapun", "agak", "agaknya", "agar", "akan", "akankah", "akhir",
    "akhiri", "akhirnya", "aku", "akulah", "amat", "amatlah", "anda", "andalah", "antar", "antara",
    "antaranya", "apa", "apaan", "apabila", "apakah", "apalagi", "apatah", "artinya", "asal",
    "asalkan", "atas", "atau", "ataukah", "ataupun", "awal", "awalnya", "bagai", "bagaikan",
    "bagaimana", "bagaimanakah", "bagaimanapun", "bagi", "bagian", "bahkan", "bahwa", "bahwasanya",
    "baik", "bakal", "bakalan", "balik", "banyak", "bapak", "beberapa", "begini", "beginian",
    "beginikah", "beginilah", "begitu", "begitukah", "begitulah", "begitupun", "bekerja", "belakang",
    "belakangan", "belum", "belumlah", "benar", "benarkah", "benarlah", "berada", "berakhir",
    "berakhirlah", "berakhirnya", "berapa", "berapakah", "berapalah", "berapapun", "berarti",
    "berawal", "berbagai", "berdatangan", "beri", "berikan", "berikut", "berikutnya", "berjumlah",
    "berkata", "berkehendak", "berkeinginan", "berkenaan", "berlainan", "berlalu", "berlangsung",
    "berlebihan", "bermacam", "bermaksud", "bermula", "bersama", "bersama-sama", "bersiap",
    "bersiap-siap", "bertanya", "bertanya-tanya", "berturut", "berturut-turut", "bertutur",
    "berujar", "berupa", "besar", "betul", "betulkah", "biasa", "biasanya", "bila", "bilakah",
    "bisa", "bisakah", "boleh", "bolehkah", "bolehlah", "buat", "bukan", "bukankah", "bukanlah",
    "bukannya", "cuma", "percuma", "dahulu", "dalam", "dan", "dapat", "dari", "daripada",
    "dekat", "demi", "demikian", "demikianlah", "dengan", "depan", "di", "dia", "diakhiri",
    "diakhirinya", "dialah", "diantara", "diantaranya", "diberi", "diberikan", "diberikannya",
    "dibuat", "dibuatnya", "didapat", "didatangkan", "digunakan", "diibaratkan", "diibaratkannya",
    "diingat", "diingatkan", "diinginkan", "dijawab", "dijelaskan", "dijelaskannya", "dikarenakan",
    "dikatakan", "dikatakannya", "dikerjakan", "diketahui", "diketahuinya", "dikira", "dilakukan",
    "dilalui", "dilihat", "dimaksud", "dimaksudkan", "dimaksudkannya", "dimaksudnya", "diminta",
    "dimintai", "dimisalkan", "dimulai", "dimulailah", "dimulainya", "dimungkinkan", "dini",
    "dipastikan", "diperbuat", "diperbuatnya", "dipergunakan", "diperkirakan", "diperlihatkan",
    "diperlukan", "diperlukannya", "dipersoalkan", "dipertanyakan", "dipunyai", "diri", "dirinya",
    "disampaikan", "disebut", "disebutkan", "disebutkannya", "disini", "disinilah", "ditambahkan",
    "ditandaskan", "ditanya", "ditanyai", "ditanyakan", "ditegaskan", "ditemukan", "ditentukan",
    "ditentukannya", "dituturkan", "dituturkannya", "diucapkan", "diucapkannya", "diungkapkan",
    "dong", "dua", "dulu", "empat", "enggak", "enggaknya", "entah", "entahlah", "guna",
    "gunakan", "hal", "hampir", "hanya", "hanyalah", "hari", "harus", "haruslah", "harusnya",
    "hendak", "hendaklah", "hendaknya", "hingga", "ia", "ialah", "ibarat", "ibaratkan",
    "ibaratnya", "ibu", "ikut", "ingat", "ingat-ingat", "ingin", "inginkah", "inginkan", "ini",
    "inikah", "inilah", "itu", "itukah", "itulah", "jadi", "jadilah", "jadinya", "jangan",
    "jangankan", "janganlah", "jauh", "jawab", "jawaban", "jawabnya", "jelas", "jelaskan",
    "jelaslah", "jelasnya", "jika", "jikalau", "juga", "jumlah", "jumlahnya", "justru", "kala",
    "kalau", "kalaulah", "kalaupun", "kalian", "kami", "kamilah", "kamu", "kamulah", "kan",
    "kapan", "kapankah", "kapanpun", "karena", "karenanya", "kasus", "kata", "katakan",
    "katakanlah", "katanya", "ke", "keadaan", "kebetulan", "kecil", "kedua", "keduanya",
    "keinginan", "kelenjar", "kelihatan", "kelihatannya", "kelima", "keluar", "kembali",
    "kemudian", "kemungkinan", "kemungkinannya", "kenapa", "kepada", "kepadanya", "kesampaian",
    "keseluruhan", "keseluruhannya", "keterlaluan", "ketika", "khususnya", "kini", "kinilah",
    "kira", "kira-kira", "kiranya", "kita", "kitalah", "kurang", "lagi", "lagian", "lah",
    "lain", "lainnya", "lalu", "lama", "lamanya", "lanjut", "lanjutnya", "lebih", "lewat",
    "lima", "luar", "macam", "maka", "makanya", "makin", "malah", "malahan", "mampu",
    "mampukah", "mana", "manakala", "manalagi", "masing", "masing-masing", "masuk", "mata",
    "mau", "maupun", "melainkan", "melakukan", "melalui", "melihat", "melihatnya", "memang",
    "memastikan", "memberi", "memberikan", "membuat", "memerlukan", "memihak", "meminta",
    "memintakan", "memisalkan", "memperbuat", "mempergunakan", "memperkirakan", "memperlihatkan",
    "mempersiapkan", "mempersoalkan", "mempertanyakan", "mempunyai", "memulai", "memungkinkan",
    "menaiki", "menandaskan", "menanti", "menanti-nanti", "menantikan", "menanya", "menanyai",
    "menanyakan", "mendapat", "mendapatkan", "mendatang", "mendatangi", "mendatangkan", "menegaskan",
    "mengakhiri", "mengapa", "mengatakan", "mengatakannya", "mengenai", "mengerjakan", "mengetahui",
    "menggunakan", "menghendaki", "mengibaratkan", "mengibaratkannya", "mengingat", "mengingatkan",
    "menginginkan", "mengira", "mengucapkan", "mengucapkannya", "mengungkapkan", "menjadi",
    "menjadikan", "menjabat", "menuju", "menunjuk", "menunjuki", "menunjukkan", "menunjuknya",
    "menurut", "menurutnya", "menuturkan", "menyampaikan", "menyangkut", "menyatakan", "menyebutkan",
    "menyeluruh", "menyiapkan", "merasa", "mereka", "merekalah", "merupakan", "meski",
    "meskipun", "meyakini", "meyakinkan", "minta", "mirip", "misal", "misalkan", "misalnya",
    "mula", "mulai", "mulailah", "mulanya", "mungkin", "mungkinkah", "nah", "naik", "namun",
    "nanti", "nantinya", "nyaris", "nyatanya", "olah", "oleh", "olehnya", "orang", "pada",
    "padahal", "padanya", "pak", "paling", "panjang", "pantas", "para", "pasti", "pastilah",
    "penting", "pentingnya", "per", "percuma", "perlu", "perlukah", "perlunya",
    "pernah", "persoalan", "pertama", "pertama-tama", "pertanyaan", "pertanyakan", "pihak",
    "pihaknya", "pukul", "pula", "pun", "punya", "rasa", "rasanya", "rata", "rupanya",
    "saat", "saatnya", "saja", "sajalah", "saling", "sama", "sama-sama", "sambil", "sampai",
    "sampai-sampai", "sampaikan", "sana", "sangat", "sangatlah", "satu", "saya", "sayalah",
    "se", "sebab", "sebabnya", "sebagai", "sebagaimana", "sebagainya", "sebagian", "sebaik",
    "sebaik-baiknya", "sebaiknya", "sebaliknya", "sebanyak", "sebegini", "sebegitu", "sebelum",
    "sebelumnya", "sebenarnya", "seberapa", "sebesar", "sebetulnya", "sebisanya", "sebuah",
    "sebut", "sebutlah", "sebutnya", "secara", "secukupnya", "sedang", "sedangkan", "sedemikian",
    "sedikit", "sedikitnya", "seenaknya", "segala", "segalanya", "segera", "seharusnya",
    "sehingga", "seingat", "sejak", "sejauh", "sejenak", "sejumlah", "sekadar", "sekadarnya",
    "sekali", "sekalian", "sekaligus", "sekalipun", "sekarang", "sekaranglah", "sekecil",
    "seketika", "sekiranya", "sekitar", "sekitarnya", "sekurang-kurangnya", "sekurangnya",
    "sela", "selain", "selaku", "selalu", "selama", "selama-lamanya", "selamanya", "selanjutnya",
    "seluruh", "seluruhnya", "semacam", "semakin", "semampu", "semampunya", "semasa",
    "semasih", "semata", "semata-mata", "semaunya", "sementara", "semisal", "semisalnya",
    "sempat", "semua", "semuanya", "semula", "sendiri", "sendirian", "sendirinya", "seolah",
    "seolah-olah", "seorang", "sepanjang", "sepantasnya", "sepantasnyalah", "seperlunya",
    "seperti", "sepertinya", "sepihak", "sering", "seringnya", "serta", "serupa", "sesaat",
    "sesama", "sesampai", "sesegera", "sesekali", "seseorang", "sesuatu", "sesuatunya",
    "sesudah", "sesudahnya", "setelah", "setempat", "setengah", "seterusnya", "setiap",
    "setiba", "setibanya", "setidak-tidaknya", "setidaknya", "setinggi", "seusai", "sewaktu",
    "siap", "siapa", "siapakah", "siapapun", "sini", "sinilah", "suatu", "sudah", "sudahlah",
    "sudahkah", "sungguh", "sungguhpun", "tahu", "tahun", "tak", "tambah", "tambahnya",
    "tampak", "tampaknya", "tandas", "tandasnya", "tanpa", "tanya", "tanyakan", "tanyanya",
    "tapi", "tegas", "tegasnya", "telah", "tempat", "tengah", "tentang", "tentu", "tentulah",
    "tentunya", "tepat", "terakhir", "terasa", "terbanyak", "terdahulu", "terdapat",
    "terdiri", "terhadap", "terhadapnya", "teringat", "teringat-ingat", "terjadi", "terjadilah",
    "terjadinya", "terkira", "terlalu", "terlebih", "terlihat", "termasuk", "ternyata",
    "tersampaikan", "tersebut", "tersebutlah", "tertentu", "tertuju", "terus", "terusan",
    "tidak", "tidakkah", "tidaklah", "tidaknya", "toh", "tiga", "tinggi", "tutur", "tuturnya",
    "ucap", "ucapnya", "ujar", "ujarnya", "umum", "umumnya", "ungkap", "ungkapnya", "untuk",
    "usah", "usai", "waduh", "wah", "wahai", "waktu", "waktunya", "walau", "walaupun", "wong",
    "yaitu", "yakin", "yakni", "yang"
}


class TextPreprocessor:
    """Membersihkan dan menstandarkan teks berbahasa Indonesia untuk analisis TF-IDF."""

    def __init__(self) -> None:
        """Inisialisasi preprocessor dengan stopwords dan stemmer (bila tersedia)."""
        self._stopwords: Set[str] = set(INDONESIAN_STOPWORDS)
        self._stemmer = None

        # Coba muat PySastrawi jika tersedia
        try:
            from Sastrawi.Stemmer.StemmerFactory import StemmerFactory
            from Sastrawi.StopWordRemover.StopWordRemoverFactory import StopWordRemoverFactory

            factory = StemmerFactory()
            self._stemmer = factory.create_stemmer()

            sastrawi_sw = StopWordRemoverFactory().get_stop_words()
            self._stopwords.update(sastrawi_sw)
        except Exception:
            # Fallback menggunakan kamus bawaan
            self._stemmer = None

    def clean(self, text: str) -> str:
        """Membersihkan teks: lowercase, hapus tanda baca, angka, stopwords, dan stemming.
        
        Args:
            text: Teks masukan bebas.
            
        Returns:
            str: Teks hasil pembersihan berupa kata-kata penting yang dipisahkan spasi.
        """
        if not text:
            return ""

        # Ubah ke huruf kecil
        cleaned = text.lower()

        # Hapus URL atau format khusus
        cleaned = re.sub(r"https?://\S+|www\.\S+", " ", cleaned)

        # Ganti tanda baca dan angka dengan spasi (hanya izinkan huruf a-z)
        cleaned = re.sub(r"[^a-z\s]", " ", cleaned)

        # Pisahkan menjadi token kata
        tokens = cleaned.split()

        # Buang stopwords dan kata yang terlalu pendek (1 huruf)
        tokens = [t for t in tokens if len(t) > 1 and t not in self._stopwords]

        # Stemming jika stemmer aktif
        if self._stemmer and tokens:
            joined_text = " ".join(tokens)
            try:
                stemmed = self._stemmer.stem(joined_text)
                tokens = stemmed.split()
            except Exception:
                pass

        return " ".join(tokens)

    def build_document(self, book: Book) -> str:
        """Menyusun dokumen gabungan untuk representasi TF-IDF buku.
        
        Sesuai spesifikasi:
        Dokumen = title + " " + author + " " + (genre diulang 3x) + " " + description.
        Pengulangan genre menaikkan bobotnya karena genre hanya 1 kata.
        
        Args:
            book: Objek Book yang akan dibuat dokumen teksnya.
            
        Returns:
            str: Teks gabungan yang telah dibersihkan.
        """
        repeated_genre = " ".join([book.genre] * config.GENRE_REPEAT)
        raw_doc = f"{book.title} {book.author} {repeated_genre} {book.description}"
        return self.clean(raw_doc)

