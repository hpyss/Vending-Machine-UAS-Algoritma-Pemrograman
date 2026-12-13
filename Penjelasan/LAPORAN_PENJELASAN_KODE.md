# Laporan Penjelasan Kode Program — Aplikasi Vending Machine (Python + Tkinter + JSON)

Laporan ini menjelaskan arsitektur, pembagian blok fungsi, serta kegunaan **setiap baris kode** pada proyek **Vending Machine** (`storage.py` dan `main.py`). Penomoran baris di bawah ini sudah disesuaikan dengan pemisahan jarak baris antar bagian (**5 baris kosong** untuk pergantian bagian besar, **3 baris kosong** untuk pergantian sub-bagian, dan **1 baris kosong** antar fungsi sekelompok) tanpa menambahkan komentar di dalam kode sumber.

---

## Ringkasan Arsitektur Proyek

| File / Folder | Peran Utama |
|---|---|
| `main.py` (591 baris) | Antarmuka pengguna (GUI Tkinter): header navigasi, popup login & tambah barang, Mode Pembeli, dan Mode Admin. |
| `storage.py` (233 baris) | Lapisan data & logika bisnis: baca/tulis JSON, validasi stok (0–10), batas maksimal 8 produk, pengelolaan saldo, penyimpanan gambar, serta transaksi pembelian & pencatatan riwayat. |
| `data_produk.json` | Penyimpanan akun admin, daftar produk, dan saldo mesin kembalian. |
| `history_transaksi.json` | Penyimpanan terpisah untuk riwayat transaksi pembelian. |
| `images/` | Folder penyimpanan salinan gambar produk (`A1.jpg`–`B4.jpg`, dst.). |

---

## Peta Cepat Bagian Kode

### `storage.py` (233 baris)
- **Bagian 1 (`L1–L24`)**: Import, Konfigurasi Path, Konstanta Batas, & Data Default
- **Bagian 2 (`L30–L50`)**: Utilitas Dasar (Format Rupiah, JSON, & Gambar)
- **Bagian 3 (`L56–L93`)**: Database (Data Produk & History) serta Verifikasi Login Admin
- **Bagian 4 (`L99–L166`)**: Kelola Produk & Stok (CRUD)
- **Bagian 5 (`L172–L192`)**: Kelola Saldo Mesin
- **Bagian 6 (`L198–L233`)**: Proses Transaksi Pembelian

### `main.py` (591 baris)
- **Bagian 1 (`L1–L22`)**: Import, Pengecekan Pillow, & Helper Layout Global
- **Bagian 2 (`L28–L123`)**: Class Utama (`VendingMachineApp`), Inisialisasi, & Helper UI/Validasi
  - *Sub-bagian 2A (`L28–L77`)*: Inisialisasi Window, Header, Auth, & Helper Data/Thumbnail
  - *Sub-bagian 2B (`L81–L123`)*: Helper Pembuat Widget & Validasi Input
- **Bagian 3 (`L129–L190`)**: Jendela Popup / Modal (Login Admin & Tambah Barang)
- **Bagian 4 (`L196–L367`)**: Mode Pembeli
  - *Sub-bagian 4A (`L196–L280`)*: Tampilan Mode Pembeli & Katalog Kartu Produk
  - *Sub-bagian 4B (`L284–L330`)*: Pengelolaan Keranjang Belanja
  - *Sub-bagian 4C (`L334–L367`)*: Pembayaran & Checkout
- **Bagian 5 (`L373–L584`)**: Mode Admin
  - *Sub-bagian 5A (`L373–L436`)*: Tampilan Utama Admin & Pembuatan Tab
  - *Sub-bagian 5B (`L440–L474`)*: Kelola Saldo (Deposit & Tarik Saldo)
  - *Sub-bagian 5C (`L478–L489`)*: Tabel & Detail History Transaksi
  - *Sub-bagian 5D (`L493–L584`)*: Kelola Produk, Gambar, Stok, Harga, & Nama
- **Bagian 6 (`L590–L591`)**: Entry Point Program

---

# BAB 1 — Penjelasan Per Baris: `storage.py` (233 Baris)

## Bagian 1 — Import, Konfigurasi Path, Konstanta, & Data Default (`L1–L24`)

| Baris | Kode | Kegunaan |
|---|---|---|
| L1 | `from datetime import datetime` | Mengimpor kelas `datetime` untuk membuat timestamp tanggal dan waktu pada setiap transaksi. |
| L2 | `import json` | Mengimpor modul `json` untuk membaca dan menulis file database berformat JSON. |
| L3 | `from pathlib import Path` | Mengimpor kelas `Path` agar pengelolaan jalur (path) file dan folder lebih rapi dan lintas sistem operasi. |
| L4 | `import shutil` | Mengimpor modul `shutil` untuk menyalin file gambar produk ke folder `images/`. |
| L5 | `from typing import Any` | Mengimpor tipe `Any` untuk type hint pada dictionary dan list yang tipe nilainya beragam. |
| L7 | `BASE_DIR = Path(__file__).resolve().parent` | Menentukan direktori utama proyek secara otomatis berdasarkan lokasi file `storage.py`. |
| L8 | `DATA_FILE = BASE_DIR / "data_produk.json"` | Menentukan path lengkap file `data_produk.json` (berisi admin, saldo, dan daftar produk). |
| L9 | `HISTORY_FILE = BASE_DIR / "history_transaksi.json"` | Menentukan path lengkap file `history_transaksi.json` untuk menyimpan riwayat transaksi secara terpisah. |
| L10 | `IMAGES_DIR = BASE_DIR / "images"` | Menentukan path lengkap folder `images/` tempat gambar produk disimpan. |
| L11 | `MAX_PRODUCTS, MAX_STOCK = 8, 10` | Konstanta aturan mesin: maksimal 8 jenis produk dan stok maksimal 10 unit per produk. |
| L13 | `DEFAULT_DATA: dict[str, Any] = {` | Awal struktur data bawaan jika file `data_produk.json` belum ada saat program dijalankan. |
| L14 | `"admin": {"username": "admin", "password": "123"},` | Kredensial akun admin default (`admin` / `123`). |
| L15 | `"saldo": 0,` | Saldo awal kembalian vending machine diset `0`. |
| L16 | `"produk": [` | Awal daftar produk bawaan pada data default. |
| L17 | `{"id": "A1", "nama": "Air Mineral", "harga": 3000, "stok": 10, "gambar": ""},` | Data produk default A1 (Air Mineral, Rp3.000, stok 10). |
| L18 | `{"id": "A2", "nama": "Teh Manis", "harga": 5000, "stok": 10, "gambar": ""},` | Data produk default A2 (Teh Manis, Rp5.000, stok 10). |
| L19 | `{"id": "A3", "nama": "Kopi Hitam", "harga": 8000, "stok": 8, "gambar": ""},` | Data produk default A3 (Kopi Hitam, Rp8.000, stok 8). |
| L20 | `{"id": "A4", "nama": "Susu Cokelat", "harga": 10000, "stok": 6, "gambar": ""},` | Data produk default A4 (Susu Cokelat, Rp10.000, stok 6). |
| L21 | `{"id": "B1", "nama": "Jus Jeruk", "harga": 7000, "stok": 5, "gambar": ""},` | Data produk default B1 (Jus Jeruk, Rp7.000, stok 5). |
| L22 | `{"id": "B2", "nama": "Minuman Soda", "harga": 6000, "stok": 7, "gambar": ""},` | Data produk default B2 (Minuman Soda, Rp6.000, stok 7). |
| L23 | `],` | Penutup list `"produk"` pada `DEFAULT_DATA`. |
| L24 | `}` | Penutup dictionary `DEFAULT_DATA`. |

## Bagian 2 — Utilitas Dasar: Format Rupiah, JSON, & Gambar (`L30–L50`)

| Baris | Kode | Kegunaan |
|---|---|---|
| L30 | `def fmt_rp(nominal: int) -> str:` | Fungsi pemformat angka bulat menjadi string mata uang Rupiah. |
| L31 | `return f"Rp{nominal:,}".replace(",", ".")` | Menambahkan pemisah ribuan koma lalu menggantinya menjadi titik (mis. `3000` → `"Rp3.000"`). |
| L33 | `def _read_json(path: Path) -> Any:` | Fungsi pembantu internal untuk membaca dan mengurai file JSON. |
| L34 | `return json.loads(path.read_text(encoding="utf-8"))` | Membaca isi file teks UTF-8 lalu mengonversinya menjadi objek Python (`dict`/`list`). |
| L36 | `def _write_json(path: Path, payload: Any) -> None:` | Fungsi pembantu internal untuk menulis data Python ke file JSON. |
| L37 | `path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")` | Mengubah objek Python ke teks JSON rapi (indentasi 2 spasi, karakter non-ASCII tetap terbaca) lalu menyimpannya. |
| L39 | `def _save_product_image(product_id: str, source_path: str) -> str:` | Fungsi internal untuk menyalin file gambar produk yang dipilih ke folder `images/`. |
| L40 | `if not source_path:` | Mengecek apakah path gambar sumber kosong. |
| L41 | `return ""` | Jika kosong, langsung mengembalikan string kosong. |
| L42 | `IMAGES_DIR.mkdir(exist_ok=True)` | Membuat folder `images/` jika belum tersedia tanpa menimbulkan error bila sudah ada. |
| L43 | `dest = IMAGES_DIR / f"{product_id}{(Path(source_path).suffix or '.png').lower()}"` | Menentukan nama file tujuan di `images/` berdasarkan kode produk dan ekstensi huruf kecil (default `.png`). |
| L44 | `if Path(source_path).resolve() != dest.resolve():` | Mencegah penyalinan ke file yang sama jika file sumber sudah berada di lokasi tujuan. |
| L45 | `shutil.copy2(source_path, dest)` | Menyalin file gambar sumber beserta metadatanya ke lokasi tujuan. |
| L46 | `return f"images/{dest.name}"` | Mengembalikan path relatif (`images/namafile.ext`) untuk disimpan di `data_produk.json`. |
| L48 | `def resolve_image_path(relative_path: str) -> str:` | Fungsi untuk mengubah path relatif gambar menjadi path absolut dan mengecek keberadaannya. |
| L49 | `full = BASE_DIR / relative_path if relative_path else None` | Menggabungkan `BASE_DIR` dengan `relative_path` jika tidak kosong. |
| L50 | `return str(full) if full and full.exists() else ""` | Mengembalikan path absolut berbentuk string jika filenya ada, atau `""` jika tidak ditemukan. |

## Bagian 3 — Baca/Tulis Database & Verifikasi Login Admin (`L56–L93`)

| Baris | Kode | Kegunaan |
|---|---|---|
| L56 | `def load_data() -> dict[str, Any]:` | Fungsi untuk memuat data utama (admin, saldo, produk) dari `data_produk.json`. |
| L57 | `if not DATA_FILE.exists():` | Mengecek apakah file `data_produk.json` belum ada. |
| L58 | `_write_json(DATA_FILE, DEFAULT_DATA)` | Jika belum ada, tulis `DEFAULT_DATA` ke file JSON baru. |
| L59 | `return json.loads(json.dumps(DEFAULT_DATA))` | Mengembalikan salinan baru (*deep copy*) dari `DEFAULT_DATA` agar data default asli tidak ikut termodifikasi. |
| L60 | `data = _read_json(DATA_FILE)` | Membaca isi file `data_produk.json` yang sudah ada. |
| L61 | `data.setdefault("admin", {"username": "admin", "password": "123"})` | Memastikan key `"admin"` selalu tersedia pada dictionary data. |
| L62 | `data.setdefault("saldo", 0)` | Memastikan key `"saldo"` selalu tersedia (default `0`). |
| L63 | `data.setdefault("produk", [])` | Memastikan key `"produk"` selalu tersedia (default list kosong). |
| L64 | `changed = False` | Penanda apakah ada koreksi data yang perlu disimpan kembali ke file. |
| L65 | `for item in data["produk"]:` | Melakukan iterasi pada setiap dictionary produk. |
| L66 | `item.setdefault("gambar", "")` | Memastikan setiap produk memiliki key `"gambar"`. |
| L67 | `if item.get("stok", 0) > MAX_STOCK:` | Mengecek jika ada data stok di JSON yang melebihi batas `MAX_STOCK` (10). |
| L68 | `item["stok"] = MAX_STOCK` | Menurunkan nilai stok yang berlebih agar sesuai batas maksimal 10. |
| L69 | `changed = True` | Menandai bahwa data mengalami perbaikan. |
| L70 | `if changed:` | Mengecek apakah terjadi perubahan saat normalisasi data. |
| L71 | `save_data(data)` | Menyimpan data yang sudah dinormalisasi kembali ke `data_produk.json`. |
| L72 | `return data` | Mengembalikan dictionary data yang siap dipakai. |
| L74 | `def save_data(data: dict[str, Any]) -> None:` | Fungsi untuk menyimpan dictionary data utama ke `data_produk.json`. |
| L75 | `_write_json(DATA_FILE, data)` | Memanggil helper `_write_json` menuju `DATA_FILE`. |
| L77 | `def load_history() -> list[dict[str, Any]]:` | Fungsi untuk membaca daftar riwayat transaksi dari `history_transaksi.json`. |
| L78 | `if not HISTORY_FILE.exists():` | Mengecek apakah file `history_transaksi.json` belum ada. |
| L79 | `migrated: list[dict[str, Any]] = []` | Menyiapkan list kosong untuk menampung hasil migrasi (jika ada). |
| L80 | `if DATA_FILE.exists() and "transaksi" in (data := load_data()):` | Mengecek apakah masih ada data lama berkunci `"transaksi"` di `data_produk.json`. |
| L81 | `migrated = data.pop("transaksi", [])` | Mengambil sekaligus menghapus key `"transaksi"` lama dari `data_produk.json`. |
| L82 | `save_data(data)` | Menyimpan ulang `data_produk.json` yang sudah bersih dari key `"transaksi"`. |
| L83 | `save_history(migrated)` | Membuat file `history_transaksi.json` baru berisi hasil migrasi atau list kosong. |
| L84 | `return migrated` | Mengembalikan list transaksi tersebut. |
| L85 | `history = _read_json(HISTORY_FILE)` | Membaca isi file `history_transaksi.json`. |
| L86 | `return history if isinstance(history, list) else []` | Mengembalikan isi file jika valid berbentuk list, atau list kosong bila formatnya rusak. |
| L88 | `def save_history(history: list[dict[str, Any]]) -> None:` | Fungsi untuk menyimpan list riwayat transaksi ke `history_transaksi.json`. |
| L89 | `_write_json(HISTORY_FILE, history)` | Memanggil helper `_write_json` menuju `HISTORY_FILE`. |
| L91 | `def verify_admin(username: str, password: str) -> bool:` | Fungsi untuk memverifikasi kecocokan username dan password admin. |
| L92 | `admin = load_data().get("admin", {})` | Mengambil objek kredensial `"admin"` dari file JSON. |
| L93 | `return username == admin.get("username") and password == admin.get("password")` | Mengembalikan `True` hanya jika username dan password persis cocok. |

## Bagian 4 — Kelola Produk & Stok / CRUD (`L99–L166`)

| Baris | Kode | Kegunaan |
|---|---|---|
| L99 | `def adjust_stock(product_id: str, delta: int) -> tuple[bool, str]:` | Fungsi untuk menambah (`delta > 0`) atau mengurangi (`delta < 0`) stok suatu produk. |
| L100 | `data = load_data()` | Memuat data terbaru dari `data_produk.json`. |
| L101 | `if not (item := next((p for p in data["produk"] if p["id"] == product_id), None)):` | Mencari produk dengan ID yang cocok; jika tidak ada, masuk ke cabang error. |
| L102 | `return False, "Produk tidak ditemukan."` | Mengembalikan status gagal karena produk tidak ditemukan. |
| L103 | `if not 0 <= (new_stock := item["stok"] + delta) <= MAX_STOCK:` | Menghitung stok baru dan memvalidasi agar berada dalam rentang `0` sampai `MAX_STOCK` (10). |
| L104 | `return False, f"Stok {item['nama']} harus antara 0 dan {MAX_STOCK}."` | Menolak perubahan jika stok baru keluar dari batas 0–10. |
| L105 | `item["stok"] = new_stock` | Memperbarui nilai stok produk pada dictionary. |
| L106 | `save_data(data)` | Menyimpan perubahan ke `data_produk.json`. |
| L107 | `return True, f"Stok {item['nama']} diperbarui menjadi {new_stock}."` | Mengembalikan status sukses beserta pesan stok terbaru. |
| L109 | `def add_product(product_id: str, nama: str, harga: int, stok: int, image_source_path: str = "") -> tuple[bool, str]:` | Fungsi untuk menambahkan produk baru oleh admin beserta validasinya. |
| L110 | `pid, name = product_id.strip().upper(), nama.strip()` | Membersihkan spasi tepi dan menyeragamkan kode produk menjadi huruf kapital. |
| L111 | `if not pid or not name:` | Memvalidasi agar kode dan nama produk tidak kosong. |
| L112 | `return False, "Kode dan nama produk wajib diisi."` | Mengembalikan pesan error jika kode atau nama kosong. |
| L113 | `if not all(ch.isalnum() or ch in ("-", "_") for ch in pid):` | Memvalidasi agar kode produk hanya mengandung huruf, angka, `-`, atau `_`. |
| L114 | `return False, "Kode produk hanya boleh huruf, angka, '-' atau '_'."` | Mengembalikan pesan error jika kode mengandung karakter tidak diizinkan. |
| L115 | `if harga <= 0 or not 0 <= stok <= MAX_STOCK:` | Memvalidasi agar harga lebih dari `0` dan stok awal berada di rentang `0–10`. |
| L116 | `return False, f"Harga harus > 0 dan stok awal antara 0-{MAX_STOCK}."` | Mengembalikan pesan error bila harga atau stok tidak memenuhi syarat. |
| L117 | `data = load_data()` | Memuat data produk saat ini dari JSON. |
| L118 | `if len(data["produk"]) >= MAX_PRODUCTS:` | Mengecek apakah jumlah produk sudah mencapai kuota maksimal 8 barang. |
| L119 | `return False, f"Maksimal hanya {MAX_PRODUCTS} barang yang diperbolehkan."` | Menolak penambahan jika slot produk sudah penuh. |
| L120 | `if any(p["id"].upper() == pid for p in data["produk"]):` | Mengecek apakah kode produk sudah dipakai oleh produk lain (tidak peka huruf besar/kecil). |
| L121 | `return False, f"Kode produk '{pid}' sudah digunakan."` | Menolak penambahan jika kode produk duplikat. |
| L122 | `gambar = _save_product_image(pid, image_source_path) if image_source_path else ""` | Menyalin file gambar ke folder `images/` jika admin memilih gambar. |
| L123 | `data["produk"].append({"id": pid, "nama": name, "harga": harga, "stok": stok, "gambar": gambar})` | Menambahkan dictionary produk baru ke dalam list `data["produk"]`. |
| L124 | `save_data(data)` | Menyimpan daftar produk terbaru ke `data_produk.json`. |
| L125 | `return True, f"Produk '{name}' berhasil ditambahkan."` | Mengembalikan status sukses penambahan produk. |
| L127 | `def update_product(product_id: str, *, nama: str \| None = None, harga: int \| None = None, image_path: str \| None = None) -> tuple[bool, str]:` | Fungsi terpadu untuk memperbarui harga, nama, atau gambar produk (parameter keyword-only). |
| L128 | `data = load_data()` | Memuat data produk terbaru dari JSON. |
| L129 | `if not (item := next((p for p in data["produk"] if p["id"] == product_id), None)):` | Mencari produk berdasarkan `product_id`. |
| L130 | `return False, "Produk tidak ditemukan."` | Mengembalikan gagal jika produk tidak ada. |
| L131 | `if harga is not None:` | Cabang 1: dijalankan jika ingin mengubah harga produk. |
| L132 | `if harga <= 0:` | Memvalidasi agar harga baru lebih dari `0`. |
| L133 | `return False, "Harga harus lebih dari 0."` | Mengembalikan error bila harga `<= 0`. |
| L134 | `item["harga"] = harga` | Mengubah field `"harga"` pada produk. |
| L135 | `msg = f"Harga {item['nama']} diubah menjadi {fmt_rp(harga)}."` | Menyiapkan pesan sukses perubahan harga. |
| L136 | `elif nama is not None:` | Cabang 2: dijalankan jika ingin mengubah nama produk. |
| L137 | `if not (clean := nama.strip()):` | Membersihkan spasi dan memeriksa apakah nama tidak kosong. |
| L138 | `return False, "Nama produk tidak boleh kosong."` | Mengembalikan error bila nama kosong. |
| L139 | `item["nama"] = clean` | Mengubah field `"nama"` pada produk. |
| L140 | `msg = f"Nama produk [{product_id}] diubah menjadi '{clean}'."` | Menyiapkan pesan sukses perubahan nama. |
| L141 | `elif image_path is not None:` | Cabang 3: dijalankan jika ingin menghapus atau mengganti gambar produk. |
| L142 | `if image_path == "":` | Jika `image_path` berupa string kosong, berarti operasi hapus gambar. |
| L143 | `if not item.get("gambar"):` | Mengecek apakah produk memang memiliki gambar sebelumnya. |
| L144 | `return False, f"Produk {item['nama']} belum memiliki gambar."` | Mengembalikan gagal jika produk belum punya gambar. |
| L145 | `if old := resolve_image_path(item["gambar"]):` | Mencari lokasi file gambar lama di disk. |
| L146 | `Path(old).unlink(missing_ok=True)` | Menghapus file gambar fisik dari folder `images/` secara aman. |
| L147 | `item["gambar"] = ""` | Mengosongkan field `"gambar"` di JSON. |
| L148 | `msg = f"Gambar {item['nama']} berhasil dihapus."` | Menyiapkan pesan sukses penghapusan gambar. |
| L149 | `else:` | Jika `image_path` berisi path file baru, berarti operasi tambah/ganti gambar. |
| L150 | `item["gambar"] = _save_product_image(product_id, image_path)` | Menyalin gambar baru ke `images/` dan memperbarui path relatifnya. |
| L151 | `msg = f"Gambar {item['nama']} berhasil diperbarui."` | Menyiapkan pesan sukses pembaruan gambar. |
| L152 | `else:` | Jika tidak satu pun argumen (`harga`, `nama`, `image_path`) diberikan. |
| L153 | `return False, "Tidak ada perubahan yang diberikan."` | Mengembalikan pesan tidak ada perubahan. |
| L154 | `save_data(data)` | Menyimpan perubahan ke `data_produk.json`. |
| L155 | `return True, msg` | Mengembalikan status sukses beserta pesan sesuai cabang yang dijalankan. |
| L157 | `def delete_product(product_id: str) -> tuple[bool, str]:` | Fungsi untuk menghapus produk dari daftar sekaligus file gambarnya. |
| L158 | `data = load_data()` | Memuat data terbaru dari JSON. |
| L159 | `for idx, item in enumerate(data["produk"]):` | Menelusuri list produk beserta nomor indeksnya. |
| L160 | `if item["id"] == product_id:` | Mengecek apakah ID produk cocok dengan yang ingin dihapus. |
| L161 | `removed = data["produk"].pop(idx)` | Mengeluarkan item produk dari list dan menyimpan referensinya ke `removed`. |
| L162 | `save_data(data)` | Menyimpan daftar produk terbaru ke `data_produk.json`. |
| L163 | `if old := resolve_image_path(removed.get("gambar", "")):` | Mengecek apakah produk yang dihapus memiliki file gambar di disk. |
| L164 | `Path(old).unlink(missing_ok=True)` | Menghapus file gambar fisik produk tersebut. |
| L165 | `return True, f"Produk '{removed['nama']}' berhasil dihapus."` | Mengembalikan status sukses penghapusan produk. |
| L166 | `return False, "Produk tidak ditemukan."` | Mengembalikan gagal jika loop selesai tanpa menemukan ID produk. |

## Bagian 5 — Kelola Saldo Mesin (`L172–L192`)

| Baris | Kode | Kegunaan |
|---|---|---|
| L172 | `def deposit_balance(amount: int) -> tuple[bool, str]:` | Fungsi untuk menambah (deposit) saldo kembalian pada vending machine. |
| L173 | `if amount <= 0:` | Memvalidasi agar nominal deposit bernilai positif (`> 0`). |
| L174 | `return False, "Nominal deposit harus lebih dari 0."` | Menolak deposit jika nominal `<= 0`. |
| L175 | `data = load_data()` | Memuat data terbaru dari JSON. |
| L176 | `data["saldo"] = data.get("saldo", 0) + amount` | Menambahkan nominal deposit ke saldo saat ini. |
| L177 | `save_data(data)` | Menyimpan saldo terbaru ke `data_produk.json`. |
| L178 | `return True, f"Berhasil deposit saldo sebesar {fmt_rp(amount)}."` | Mengembalikan status sukses beserta nominal yang didepositkan. |
| L180 | `def withdraw_balance(amount: int \| None = None) -> tuple[bool, str]:` | Fungsi untuk menarik sebagian saldo atau seluruh saldo (`amount=None`). |
| L181 | `data = load_data()` | Memuat data terbaru dari JSON. |
| L182 | `if (current := data.get("saldo", 0)) <= 0:` | Mengambil saldo saat ini dan memeriksa apakah masih kosong (`<= 0`). |
| L183 | `return False, "Saldo vending machine masih Rp0."` | Menolak penarikan jika saldo mesin masih Rp0. |
| L184 | `if amount is None:` | Cabang "Tarik Semua": dijalankan bila parameter `amount` tidak diisi. |
| L185 | `data["saldo"] = 0` | Mengatur ulang saldo mesin menjadi `0`. |
| L186 | `save_data(data)` | Menyimpan perubahan saldo ke `data_produk.json`. |
| L187 | `return True, f"Berhasil menarik seluruh saldo ({fmt_rp(current)})."` | Mengembalikan status sukses beserta total saldo yang ditarik. |
| L188 | `if amount <= 0 or amount > current:` | Memvalidasi agar nominal tarik sebagian lebih dari `0` dan tidak melebihi saldo. |
| L189 | `return False, "Nominal penarikan tidak valid atau melebihi saldo."` | Menolak penarikan jika nominal tidak valid atau melebihi saldo tersedia. |
| L190 | `data["saldo"] = current - amount` | Mengurangi saldo mesin sesuai nominal penarikan. |
| L191 | `save_data(data)` | Menyimpan saldo terbaru ke `data_produk.json`. |
| L192 | `return True, f"Berhasil menarik saldo sebesar {fmt_rp(amount)}."` | Mengembalikan status sukses penarikan saldo. |

## Bagian 6 — Proses Transaksi Pembelian (`L198–L233`)

| Baris | Kode | Kegunaan |
|---|---|---|
| L198 | `def process_purchase(cart: dict[str, int], paid: int \| None = None) -> tuple[bool, str]:` | Fungsi inti transaksi pembelian: validasi stok & kembalian, potong stok, update saldo, dan catat riwayat. |
| L199 | `if not cart:` | Memastikan keranjang belanja tidak kosong. |
| L200 | `return False, "Keranjang masih kosong."` | Membatalkan transaksi jika keranjang kosong. |
| L201 | `data = load_data()` | Memuat data produk dan saldo terbaru dari JSON. |
| L202 | `by_id = {p["id"]: p for p in data["produk"]}` | Membuat dictionary indeks `{id_produk: data_produk}` untuk pencarian cepat. |
| L203 | `items, total = [], 0` | Menyiapkan list rincian item transaksi dan akumulator `total` harga awal `0`. |
| L205 | `for pid, qty in cart.items():` | Melakukan iterasi pada setiap pasangan kode produk dan jumlah beli di keranjang. |
| L206 | `if not (item := by_id.get(pid)):` | Memeriksa apakah produk di keranjang benar-benar ada di database. |
| L207 | `return False, f"Produk {pid} tidak ditemukan."` | Membatalkan transaksi jika produk tidak ditemukan. |
| L208 | `if qty <= 0 or qty > item["stok"]:` | Memvalidasi jumlah beli harus `> 0` dan tidak melebihi stok yang tersedia. |
| L209 | `return False, f"Stok {item['nama']} tidak mencukupi (tersedia: {item['stok']})."` | Membatalkan transaksi jika stok produk tidak mencukupi. |
| L210 | `subtotal = item["harga"] * qty` | Menghitung subtotal item (`harga satuan × jumlah`). |
| L211 | `total += subtotal` | Menambahkan subtotal ke total belanja keseluruhan. |
| L212 | `items.append({"id": pid, "nama": item["nama"], "qty": qty, "harga": item["harga"], "subtotal": subtotal})` | Mencatat detail item ke list `items` untuk disimpan di riwayat transaksi. |
| L214 | `actual_paid = total if paid is None else paid` | Menentukan jumlah uang dibayar (jika `paid=None`, dianggap uang pas sebesar `total`). |
| L215 | `if actual_paid < total:` | Memeriksa apakah uang pembayaran kurang dari total belanja. |
| L216 | `return False, "Uang pembayaran kurang dari total harga."` | Membatalkan transaksi bila uang pembayaran kurang. |
| L217 | `kembalian, saldo = actual_paid - total, data.get("saldo", 0)` | Menghitung besar kembalian dan membaca saldo kembalian yang tersedia di mesin. |
| L218 | `if kembalian > saldo:` | Memeriksa apakah mesin memiliki cukup saldo untuk mengembalikan uang pembeli. |
| L219 | `return False, f"Saldo kembalian tidak cukup (kembalian: {fmt_rp(kembalian)}, tersedia: {fmt_rp(saldo)})."` | Menolak transaksi agar saldo mesin tidak minus jika kembalian melebihi saldo tersedia. |
| L221 | `for pid, qty in cart.items():` | Setelah seluruh validasi lolos, lakukan loop kedua untuk mengurangi stok semua item secara atomik. |
| L222 | `by_id[pid]["stok"] -= qty` | Mengurangi stok masing-masing produk sesuai jumlah yang dibeli. |
| L223 | `data["saldo"] = saldo + total` | Memperbarui saldo mesin (`saldo + bayar - kembalian = saldo + total`). |
| L224 | `save_data(data)` | Menyimpan perubahan stok dan saldo ke `data_produk.json`. |
| L226 | `history = load_history()` | Memuat daftar riwayat transaksi saat ini dari `history_transaksi.json`. |
| L227 | `history.append({` | Menambahkan record transaksi baru ke daftar riwayat. |
| L228 | `"id": f"TRX-{len(history) + 1:04d}",` | Membuat nomor transaksi otomatis berurutan 4 digit (mis. `TRX-0001`, `TRX-0002`). |
| L229 | `"waktu": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),` | Mencatat tanggal dan jam transaksi saat ini. |
| L230 | `"items": items, "total": total, "bayar": actual_paid, "kembalian": kembalian,` | Menyimpan rincian produk dibeli, total harga, uang dibayar, dan kembalian. |
| L231 | `})` | Menutup dictionary record transaksi baru. |
| L232 | `save_history(history)` | Menyimpan daftar riwayat transaksi terbaru ke `history_transaksi.json`. |
| L233 | `return True, "Pembelian berhasil."` | Mengembalikan status sukses transaksi. |

---

# BAB 2 — Penjelasan Per Baris: `main.py` (591 Baris)

## Bagian 1 — Import, Pengecekan Pillow, & Helper Layout Global (`L1–L22`)

| Baris | Kode | Kegunaan |
|---|---|---|
| L1 | `import tkinter as tk` | Mengimpor pustaka GUI bawaan Python (`tkinter`) dengan alias `tk`. |
| L2 | `from tkinter import filedialog, messagebox, ttk` | Mengimpor dialog pemilih file (`filedialog`), popup notifikasi (`messagebox`), dan widget modern (`ttk`). |
| L3 | `from typing import Any` | Mengimpor tipe `Any` untuk anotasi tipe data yang fleksibel. |
| L5 | `import storage` | Mengimpor modul `storage.py` sebagai penghubung ke logika bisnis dan file JSON. |
| L6 | `from storage import fmt_rp` | Mengimpor fungsi `fmt_rp` secara langsung agar pemformatan Rupiah lebih ringkas saat dipanggil. |
| L8 | `try:` | Awal blok percobaan untuk mengimpor pustaka Pillow (`PIL`). |
| L9 | `from PIL import Image, ImageTk` | Mengimpor `Image` (membuka/mengubah ukuran gambar) dan `ImageTk` (konversi ke gambar Tkinter). |
| L10 | `HAS_PIL = True` | Menandai bahwa pustaka Pillow tersedia sehingga gambar JPG/WEBP/PNG bisa di-resize jadi thumbnail. |
| L11 | `except ImportError:` | Menangkap error apabila Pillow belum terpasang di komputer pengguna. |
| L12 | `HAS_PIL = False` | Menandai Pillow tidak tersedia agar aplikasi tetap bisa berjalan memakai fallback bawaan Tkinter. |
| L14 | `IMG_TYPES = [("Image Files", "*.png *.jpg *.jpeg *.gif *.webp")]` | Daftar filter ekstensi file gambar yang diizinkan saat membuka dialog pilih gambar. |
| L16 | `def _pack(w: tk.Widget, **kw) -> Any:` | Helper ringkas untuk memanggil `.pack()` sekaligus mengembalikan widgetnya dalam satu baris. |
| L17 | `w.pack(**kw)` | Menempatkan widget menggunakan geometry manager `pack`. |
| L18 | `return w` | Mengembalikan objek widget agar bisa langsung disimpan ke variabel. |
| L20 | `def _grid(w: tk.Widget, **kw) -> Any:` | Helper ringkas untuk memanggil `.grid()` sekaligus mengembalikan widgetnya dalam satu baris. |
| L21 | `w.grid(**kw)` | Menempatkan widget menggunakan geometry manager `grid` (berbasis baris dan kolom). |
| L22 | `return w` | Mengembalikan objek widget agar bisa langsung disimpan ke variabel. |

## Bagian 2 — Class Utama, Inisialisasi, & Helper UI/Validasi (`L28–L123`)

### Sub-bagian 2A — Inisialisasi Window, Header, Auth, & Helper Data/Thumbnail (`L28–L77`)

| Baris | Kode | Kegunaan |
|---|---|---|
| L28 | `class VendingMachineApp(tk.Tk):` | Mendefinisikan kelas utama aplikasi yang mewarisi jendela induk Tkinter (`tk.Tk`). |
| L30 | `def __init__(self) -> None:` | Konstruktor yang otomatis berjalan saat objek aplikasi pertama kali dibuat. |
| L31 | `super().__init__()` | Menginisialisasi kelas induk `tk.Tk` untuk membentuk jendela utama. |
| L32 | `self.title("Vending Machine")` | Mengatur judul pada title bar jendela aplikasi. |
| L33 | `self.geometry("980x640")` | Mengatur ukuran awal jendela aplikasi menjadi `980×640` piksel. |
| L34 | `self.minsize(860, 560)` | Menetapkan ukuran minimal jendela agar tata letak tidak rusak saat diperkecil. |
| L35 | `self.is_admin, self.cart, self.products, self._image_refs = False, {}, [], []` | Menginisialisasi state aplikasi: status login admin, keranjang belanja, daftar produk, dan penyimpan referensi gambar. |
| L37 | `header = _pack(ttk.Frame(self, padding=(14, 10)), fill=tk.X)` | Membuat frame bagian header atas yang melebar penuh secara horizontal. |
| L38 | `_pack(ttk.Label(header, text="VENDING MACHINE", font=("Segoe UI", 15, "bold")), side=tk.LEFT)` | Menampilkan judul besar `"VENDING MACHINE"` di sisi kiri header. |
| L39 | `self.auth_button = _pack(ttk.Button(header, text="Login Admin", command=self._handle_auth), side=tk.RIGHT)` | Membuat tombol `"Login Admin"` di sisi kanan header yang memicu `_handle_auth`. |
| L40 | `self.mode_label = _pack(ttk.Label(header, text="Mode: Pembeli", font=("Segoe UI", 10)), side=tk.RIGHT, padx=(0, 12))` | Menampilkan indikator mode aktif (`Mode: Pembeli` / `Mode: Admin`) di sebelah kiri tombol auth. |
| L41 | `_pack(ttk.Separator(self, orient=tk.HORIZONTAL), fill=tk.X)` | Menampilkan garis pemisah horizontal antara header dan area konten utama. |
| L42 | `self.content_frame = _pack(ttk.Frame(self, padding=12), fill=tk.BOTH, expand=True)` | Membuat wadah utama konten yang mengisi seluruh sisa ruang jendela. |
| L43 | `self.show_buyer_view()` | Menampilkan layar awal aplikasi yaitu Mode Pembeli. |
| L45 | `def _handle_auth(self) -> None:` | Menangani klik pada tombol Login Admin / Logout di header. |
| L46 | `if self.is_admin:` | Mengecek apakah saat ini sedang berada di Mode Admin. |
| L47 | `self.is_admin = False` | Jika ya, ubah status menjadi logout (`False`). |
| L48 | `self.show_buyer_view()` | Kembalikan tampilan ke Mode Pembeli. |
| L49 | `else:` | Jika belum login sebagai admin, |
| L50 | `self._open_login_dialog()` | buka jendela popup Login Admin. |
| L52 | `def _clear_content(self) -> None:` | Menghapus seluruh widget di dalam `content_frame` sebelum berpindah tampilan. |
| L53 | `self._image_refs.clear()` | Mengosongkan daftar referensi gambar lama agar memori tetap bersih. |
| L54 | `for w in self.content_frame.winfo_children():` | Menelusuri semua widget anak yang ada di `content_frame`. |
| L55 | `w.destroy()` | Menghancurkan setiap widget lama agar tidak bertumpuk dengan tampilan baru. |
| L57 | `def _load_products(self) -> None:` | Memuat ulang daftar produk terbaru dari `storage.py`. |
| L58 | `self.products = storage.load_data()["produk"]` | Mengambil list `"produk"` dari `data_produk.json` dan menyimpannya ke `self.products`. |
| L60 | `def _get_product(self, pid: str) -> dict[str, Any] \| None:` | Mencari satu produk di memori (`self.products`) berdasarkan kode produk `pid`. |
| L61 | `return next((p for p in self.products if p["id"] == pid), None)` | Mengembalikan dictionary produk pertama yang ID-nya cocok, atau `None` jika tidak ada. |
| L63 | `def _load_thumbnail(self, rel_path: str, size: tuple[int, int] = (64, 64)) -> Any \| None:` | Membaca file gambar produk dan mengecilkannya menjadi thumbnail untuk widget Tkinter. |
| L64 | `if not (full_path := storage.resolve_image_path(rel_path)):` | Mengubah path relatif ke path absolut dan mengecek apakah file gambarnya benar-benar ada. |
| L65 | `return None` | Jika file tidak ada, kembalikan `None` agar produk tampil tanpa gambar. |
| L66 | `try:` | Awal blok pengaman agar program tidak crash jika file gambar korup atau format tidak didukung. |
| L67 | `if HAS_PIL:` | Jika Pillow terpasang: |
| L68 | `with Image.open(full_path) as img:` | Membuka file gambar secara aman dengan context manager `with`. |
| L69 | `thumb = img.copy()` | Menyalin gambar ke memori agar file di disk langsung tertutup dan tidak terkunci. |
| L70 | `thumb.thumbnail(size)` | Mengecilkan ukuran gambar secara proporsional sesuai dimensi `size` (default `64×64`). |
| L71 | `photo = ImageTk.PhotoImage(thumb)` | Mengonversi gambar Pillow menjadi objek `PhotoImage` agar bisa ditampilkan di `ttk.Label`. |
| L72 | `else:` | Jika Pillow tidak terpasang: |
| L73 | `photo = tk.PhotoImage(file=full_path)` | Menggunakan pemuat gambar bawaan Tkinter sebagai fallback. |
| L74 | `self._image_refs.append(photo)` | Menyimpan referensi objek gambar di `self._image_refs` agar tidak dihapus oleh *garbage collector* Python. |
| L75 | `return photo` | Mengembalikan objek gambar siap tampil. |
| L76 | `except Exception:` | Menangkap segala error saat membaca/mengonversi gambar. |
| L77 | `return None` | Mengembalikan `None` secara aman bila gagal memuat gambar. |

### Sub-bagian 2B — Helper Pembuat Widget & Validasi Input (`L81–L123`)

| Baris | Kode | Kegunaan |
|---|---|---|
| L81 | `def _make_modal(self, title: str, geometry: str) -> tuple[tk.Toplevel, ttk.Frame]:` | Helper pembuat jendela popup modal (`Toplevel`) yang dipakai oleh dialog Login dan Tambah Barang. |
| L82 | `win = tk.Toplevel(self)` | Membuat jendela anak baru di atas jendela utama. |
| L83 | `win.title(title)` | Mengatur judul popup. |
| L84 | `win.geometry(geometry)` | Mengatur ukuran popup (lebar × tinggi). |
| L85 | `win.resizable(False, False)` | Menonaktifkan perubahan ukuran popup oleh pengguna. |
| L86 | `win.transient(self)` | Memastikan popup selalu berada di atas jendela induknya. |
| L87 | `win.grab_set()` | Mengunci interaksi pada popup (modal) sehingga jendela utama tidak bisa diklik sebelum popup ditutup. |
| L88 | `return win, _pack(ttk.Frame(win, padding=16), fill=tk.BOTH, expand=True)` | Mengembalikan jendela popup beserta frame isi berpadding 16 piksel. |
| L90 | `def _make_tree(self, parent: ttk.Frame, cols: list[tuple[str, str, int, str]], height: int = 10, grid_row: int \| None = None) -> ttk.Treeview:` | Helper pembuat tabel `ttk.Treeview` lengkap dengan konfigurasi kolom dan scrollbar vertikal opsional. |
| L91 | `tree = ttk.Treeview(parent, columns=[c[0] for c in cols], show="headings", height=height)` | Membuat tabel dengan daftar kunci kolom dari `cols` tanpa kolom pohon kosong di kiri. |
| L92 | `for key, heading, width, anchor in cols:` | Melakukan iterasi pada definisi tiap kolom (kunci, judul, lebar, perataan teks). |
| L93 | `tree.heading(key, text=heading)` | Mengatur teks header masing-masing kolom. |
| L94 | `tree.column(key, width=width, anchor=anchor)` | Mengatur lebar dan perataan isi masing-masing kolom. |
| L95 | `if grid_row is not None:` | Jika parameter `grid_row` diisi, otomatis pasang tabel beserta scrollbar ke layout `grid`. |
| L96 | `sb = ttk.Scrollbar(parent, orient=tk.VERTICAL, command=tree.yview)` | Membuat scrollbar vertikal yang menggerakkan posisi scroll tabel. |
| L97 | `tree.configure(yscrollcommand=sb.set)` | Menghubungkan perpindahan tabel kembali ke indikator scrollbar. |
| L98 | `tree.grid(row=grid_row, column=0, sticky="nsew")` | Menempatkan tabel di baris `grid_row` kolom 0 agar melebar penuh. |
| L99 | `sb.grid(row=grid_row, column=1, sticky="ns")` | Menempatkan scrollbar tepat di sebelah kanan tabel (kolom 1). |
| L100 | `return tree` | Mengembalikan objek `Treeview` yang sudah jadi. |
| L102 | `def _entry_row(self, parent: ttk.Frame, label: str, width: int, buttons: list[tuple[str, Any]], pady: tuple[int, int] = (0, 6)) -> tuple[ttk.Frame, ttk.Entry, list[ttk.Button]]:` | Helper pembuat satu baris form horizontal berisi Label, kotak input `Entry`, dan satu/beberapa tombol aksi. |
| L103 | `row = _pack(ttk.Frame(parent), fill=tk.X, pady=pady)` | Membuat frame wadah satu baris. |
| L104 | `_pack(ttk.Label(row, text=label), side=tk.LEFT, padx=(0, 8))` | Menempatkan label keterangan di sisi kiri baris. |
| L105 | `entry = _pack(ttk.Entry(row, width=width), side=tk.LEFT, padx=(0, 6))` | Menempatkan kotak input dengan lebar karakter sesuai `width`. |
| L106 | `btns = [_pack(ttk.Button(row, text=t, command=c), side=tk.LEFT, padx=(0, 4)) for t, c in buttons]` | Membuat seluruh tombol dari daftar `(teks, callback)` secara berurutan di kanan input. |
| L107 | `return row, entry, btns` | Mengembalikan tuple `(frame_baris, entry, daftar_tombol)`. |
| L109 | `def _selected_id(self, tree: ttk.Treeview, warn_msg: str = "Pilih produk pada tabel terlebih dahulu.") -> str \| None:` | Helper untuk mengambil ID baris yang sedang dipilih pada sebuah tabel `Treeview`. |
| L110 | `if not (sel := tree.selection()):` | Mengecek apakah pengguna belum memilih baris apa pun di tabel. |
| L111 | `messagebox.showinfo("Info", warn_msg)` | Menampilkan popup pengingat agar memilih baris terlebih dahulu. |
| L112 | `return None` | Mengembalikan `None` untuk menghentikan proses pemanggil. |
| L113 | `return sel[0]` | Mengembalikan ID (`iid`) baris pertama yang terpilih. |
| L115 | `def _parse_pos_int(self, entry: ttk.Entry, err_msg: str) -> int \| None:` | Helper untuk membaca dan memvalidasi input angka bulat positif (`> 0`) dari `Entry`. |
| L116 | `raw = entry.get().strip()` | Mengambil teks dari kotak input dan menghapus spasi di tepi. |
| L117 | `if not raw.isdigit() or int(raw) <= 0:` | Mengecek apakah teks bukan digit angka murni atau nilainya `<= 0`. |
| L118 | `messagebox.showerror("Input Tidak Valid", err_msg)` | Menampilkan pesan error input tidak valid. |
| L119 | `return None` | Mengembalikan `None` jika input tidak valid. |
| L120 | `return int(raw)` | Mengembalikan hasil konversi teks menjadi bilangan bulat (`int`). |
| L122 | `def _notify(self, ok: bool, msg: str, warn_on_fail: bool = False) -> None:` | Helper notifikasi untuk menampilkan popup sukses atau gagal berdasarkan hasil `(ok, msg)` dari `storage.py`. |
| L123 | `(messagebox.showinfo if ok else (messagebox.showwarning if warn_on_fail else messagebox.showerror))("Berhasil" if ok else "Gagal", msg)` | Memilih jenis popup (`showinfo`, `showwarning`, atau `showerror`) secara ringkas sesuai status `ok` dan `warn_on_fail`. |

## Bagian 3 — Jendela Popup / Modal (`L129–L190`)

| Baris | Kode | Kegunaan |
|---|---|---|
| L129 | `def _open_login_dialog(self) -> None:` | Membuka popup form Login Admin saat tombol `"Login Admin"` diklik. |
| L130 | `win, frame = self._make_modal("Login Admin", "320x200")` | Membuat jendela modal berukuran `320×200` piksel. |
| L131 | `_pack(ttk.Label(frame, text="Masuk sebagai Admin", font=("Segoe UI", 12, "bold")), pady=(0, 12))` | Menampilkan judul form login di bagian atas popup. |
| L132 | `_pack(ttk.Label(frame, text="Username:"), anchor=tk.W)` | Menampilkan label `"Username:"` rata kiri. |
| L133 | `user_e = _pack(ttk.Entry(frame), fill=tk.X, pady=(2, 8))` | Membuat kotak input username. |
| L134 | `user_e.focus()` | Memfokuskan kursor langsung ke input username saat dialog terbuka. |
| L135 | `_pack(ttk.Label(frame, text="Password:"), anchor=tk.W)` | Menampilkan label `"Password:"` rata kiri. |
| L136 | `pass_e = _pack(ttk.Entry(frame, show="*"), fill=tk.X, pady=(2, 12))` | Membuat kotak input password dengan karakter tersamar bintang (`*`). |
| L138 | `def submit(_e=None) -> None:` | Fungsi lokal yang dijalankan saat tombol Login diklik atau tombol Enter ditekan. |
| L139 | `if storage.verify_admin(user_e.get().strip(), pass_e.get().strip()):` | Memeriksa kecocokan username dan password ke `storage.verify_admin`. |
| L140 | `win.destroy()` | Jika valid, tutup jendela popup login. |
| L141 | `self.is_admin = True` | Mengubah status aplikasi menjadi mode admin aktif. |
| L142 | `self.show_admin_view()` | Berpindah ke tampilan Mode Admin. |
| L143 | `else:` | Jika username atau password salah: |
| L144 | `messagebox.showerror("Login Gagal", "Username atau password admin salah.", parent=win)` | Menampilkan popup error di atas dialog login. |
| L146 | `btns = _pack(ttk.Frame(frame), fill=tk.X)` | Membuat baris wadah untuk tombol Batal dan Login. |
| L147 | `_pack(ttk.Button(btns, text="Batal", command=win.destroy), side=tk.RIGHT, padx=(6, 0))` | Membuat tombol `"Batal"` untuk menutup popup. |
| L148 | `_pack(ttk.Button(btns, text="Login", command=submit), side=tk.RIGHT)` | Membuat tombol `"Login"` yang memanggil `submit`. |
| L149 | `win.bind("<Return>", submit)` | Mengikat tombol keyboard Enter agar langsung menjalankan proses login. |
| L151 | `def _open_add_product_dialog(self) -> None:` | Membuka popup form Tambah Barang Baru di Mode Admin. |
| L152 | `if len(self.products) >= storage.MAX_PRODUCTS:` | Mengecek apakah jumlah produk sudah mencapai batas maksimal 8 barang. |
| L153 | `messagebox.showwarning("Batas Maksimal", f"Maksimal hanya {storage.MAX_PRODUCTS} barang.")` | Menampilkan peringatan jika kapasitas produk sudah penuh. |
| L154 | `return` | Membatalkan pembukaan dialog bila produk sudah penuh. |
| L155 | `win, frame = self._make_modal("Tambah Barang Baru", "360x340")` | Membuat jendela modal berukuran `360×340` piksel. |
| L156 | `_pack(ttk.Label(frame, text="Tambah Barang Baru", font=("Segoe UI", 12, "bold")), pady=(0, 10))` | Menampilkan judul popup tambah produk. |
| L157 | `entries = {}` | Menyiapkan dictionary untuk menyimpan 4 widget `Entry` (`id`, `nama`, `harga`, `stok`). |
| L158 | `for k, lbl in (("id", "Kode Barang (contoh: B3):"), ("nama", "Nama Barang:"), ("harga", "Harga (Rp):"), ("stok", "Stok Awal:")):` | Mengulang pembuatan 4 baris label dan input agar kode ringkas. |
| L159 | `_pack(ttk.Label(frame, text=lbl), anchor=tk.W)` | Menampilkan label masing-masing field form. |
| L160 | `entries[k] = _pack(ttk.Entry(frame), fill=tk.X, pady=(2, 6))` | Membuat `Entry` dan menyimpannya ke dictionary `entries` berdasarkan kunci `k`. |
| L161 | `entries["id"].focus()` | Mengarahkan kursor awal ke kotak input Kode Barang. |
| L163 | `img_path = [""]` | Menyimpan path gambar sementara dalam list 1 elemen agar bisa diubah dari dalam fungsi lokal `pick_img`. |
| L164 | `img_row = _pack(ttk.Frame(frame), fill=tk.X, pady=(6, 12))` | Membuat baris horizontal untuk tombol pilih gambar dan label nama filenya. |
| L165 | `img_lbl = ttk.Label(img_row, text="Belum ada gambar", foreground="gray")` | Membuat label status gambar awal berwarna abu-abu. |
| L167 | `def pick_img() -> None:` | Fungsi lokal untuk memilih file gambar produk dari komputer. |
| L168 | `if path := filedialog.askopenfilename(parent=win, title="Pilih Gambar Produk", filetypes=IMG_TYPES):` | Membuka dialog pilih file gambar dengan filter ekstensi `IMG_TYPES`. |
| L169 | `img_path[0] = path` | Menyimpan path file terpilih ke `img_path[0]`. |
| L170 | `img_lbl.config(text=path.replace("\\", "/").split("/")[-1], foreground="black")` | Menampilkan nama file saja (tanpa folder panjang) pada label dengan warna hitam. |
| L172 | `_pack(ttk.Button(img_row, text="Pilih Gambar...", command=pick_img), side=tk.LEFT)` | Menempatkan tombol `"Pilih Gambar..."` di sisi kiri baris gambar. |
| L173 | `_pack(img_lbl, side=tk.LEFT, padx=(8, 0))` | Menempatkan label nama file di sebelah kanan tombol pilih gambar. |
| L175 | `def submit() -> None:` | Fungsi lokal untuk memvalidasi dan menyimpan produk baru saat tombol Simpan diklik. |
| L176 | `rp, rs = entries["harga"].get().strip(), entries["stok"].get().strip()` | Membaca teks input harga dan stok awal. |
| L177 | `if not rp.isdigit() or not rs.isdigit():` | Mengecek apakah harga dan stok berupa digit angka bulat non-negatif. |
| L178 | `messagebox.showerror("Input Tidak Valid", "Harga dan stok harus angka bulat >= 0.", parent=win)` | Menampilkan error jika input harga atau stok bukan angka valid. |
| L179 | `return` | Menghentikan proses simpan. |
| L180 | `pid = entries["id"].get().strip()` | Mengambil teks kode barang yang diinput. |
| L181 | `ok, msg = storage.add_product(pid, entries["nama"].get().strip(), int(rp), int(rs), img_path[0])` | Memanggil `storage.add_product` untuk validasi aturan bisnis dan menyimpan produk ke JSON. |
| L182 | `if not ok:` | Jika penyimpanan ditolak (mis. kode duplikat, harga 0, atau stok > 10): |
| L183 | `messagebox.showerror("Gagal", msg, parent=win)` | Menampilkan pesan alasan gagal dari `storage.py`. |
| L184 | `return` | Membiarkan dialog tetap terbuka supaya admin bisa memperbaiki input. |
| L185 | `win.destroy()` | Jika berhasil, tutup dialog Tambah Barang Baru. |
| L186 | `self._refresh_admin_table(select_id=pid.upper())` | Memperbarui tabel admin sekaligus langsung menyorot produk yang baru ditambahkan. |
| L188 | `btns = _pack(ttk.Frame(frame), fill=tk.X)` | Membuat baris wadah untuk tombol Batal dan Simpan. |
| L189 | `_pack(ttk.Button(btns, text="Batal", command=win.destroy), side=tk.RIGHT, padx=(6, 0))` | Membuat tombol `"Batal"` untuk menutup dialog. |
| L190 | `_pack(ttk.Button(btns, text="Simpan", command=submit), side=tk.RIGHT)` | Membuat tombol `"Simpan"` yang memanggil `submit`. |

## Bagian 4 — Mode Pembeli (`L196–L367`)

### Sub-bagian 4A — Tampilan Mode Pembeli & Katalog Kartu Produk (`L196–L280`)

| Baris | Kode | Kegunaan |
|---|---|---|
| L196 | `def show_buyer_view(self) -> None:` | Membangun keseluruhan tata letak Mode Pembeli (katalog produk kiri dan keranjang/bayar kanan). |
| L197 | `self._clear_content()` | Menghapus widget tampilan sebelumnya dari `content_frame`. |
| L198 | `self._load_products()` | Memuat data produk terbaru dari JSON. |
| L199 | `self.mode_label.config(text="Mode: Pembeli")` | Mengubah teks indikator header menjadi `"Mode: Pembeli"`. |
| L200 | `self.auth_button.config(text="Login Admin")` | Mengubah teks tombol kanan atas menjadi `"Login Admin"`. |
| L201 | `self.content_frame.columnconfigure(0, weight=3)` | Memberi rasio lebar 3 bagian untuk kolom kiri (katalog produk). |
| L202 | `self.content_frame.columnconfigure(1, weight=2)` | Memberi rasio lebar 2 bagian untuk kolom kanan (keranjang & pembayaran). |
| L203 | `self.content_frame.rowconfigure(0, weight=1)` | Membuat baris utama melebar vertikal mengikuti tinggi jendela. |
| L205 | `left = _grid(ttk.LabelFrame(self.content_frame, text="Pilih Produk", padding=8), row=0, column=0, sticky="nsew", padx=(0, 10))` | Membuat panel kiri berbingkai `"Pilih Produk"`. |
| L206 | `left.rowconfigure(1, weight=1)` | Membuat area katalog (baris 1) meluas secara vertikal. |
| L207 | `left.columnconfigure(0, weight=1)` | Membuat area katalog (kolom 0) meluas secara horizontal. |
| L209 | `s_row = _grid(ttk.Frame(left), row=0, column=0, columnspan=2, sticky="ew", pady=(0, 6))` | Membuat baris pencarian produk di bagian atas panel kiri. |
| L210 | `_pack(ttk.Label(s_row, text="Cari:"), side=tk.LEFT, padx=(0, 6))` | Menampilkan label `"Cari:"`. |
| L211 | `self.search_var = tk.StringVar()` | Membuat variabel reaktif `StringVar` untuk memantau ketikan pencarian. |
| L212 | `self.search_var.trace_add("write", lambda *_: self._render_product_cards())` | Memicu pemfilteran kartu produk otomatis (*real-time*) setiap kali isi kotak pencarian berubah. |
| L213 | `_pack(ttk.Entry(s_row, textvariable=self.search_var), side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 6))` | Membuat kotak input pencarian yang terhubung ke `self.search_var`. |
| L214 | `_pack(ttk.Button(s_row, text="Reset", command=lambda: self.search_var.set("")), side=tk.LEFT)` | Membuat tombol `"Reset"` untuk mengosongkan kata kunci pencarian. |
| L216 | `canvas = _grid(tk.Canvas(left, highlightthickness=0), row=1, column=0, sticky="nsew")` | Membuat `Canvas` sebagai wadah katalog produk yang bisa di-scroll. |
| L217 | `sb = _grid(ttk.Scrollbar(left, orient=tk.VERTICAL, command=canvas.yview), row=1, column=1, sticky="ns")` | Membuat scrollbar vertikal untuk menggulir `canvas`. |
| L218 | `self.products_grid = ttk.Frame(canvas)` | Membuat frame di dalam `canvas` untuk menampung grid kartu produk. |
| L219 | `self.products_grid.bind("<Configure>", lambda _: canvas.configure(scrollregion=canvas.bbox("all")))` | Memperbarui batas area scroll `canvas` secara otomatis saat isi grid produk berubah. |
| L220 | `win_id = canvas.create_window((0, 0), window=self.products_grid, anchor="nw")` | Menyematkan frame `self.products_grid` di pojok kiri atas `canvas`. |
| L221 | `canvas.bind("<Configure>", lambda e: canvas.itemconfigure(win_id, width=e.width))` | Menyesuaikan lebar grid produk agar selalu selebar `canvas` saat jendela diubah ukurannya. |
| L222 | `canvas.configure(yscrollcommand=sb.set)` | Menghubungkan posisi gulir `canvas` ke scrollbar vertikal. |
| L224 | `right = _grid(ttk.LabelFrame(self.content_frame, text="Keranjang Belanja", padding=10), row=0, column=1, sticky="nsew")` | Membuat panel kanan berbingkai `"Keranjang Belanja"`. |
| L225 | `right.rowconfigure(0, weight=1)` | Membuat baris tabel keranjang (baris 0) melebar secara vertikal. |
| L226 | `right.columnconfigure(0, weight=1)` | Membuat kolom panel kanan melebar secara horizontal. |
| L227 | `self.cart_tree = _grid(self._make_tree(right, [("nama", "Produk", 140, tk.W), ("qty", "Qty", 45, tk.CENTER), ("subtotal", "Subtotal", 95, tk.E)]), row=0, column=0, sticky="nsew")` | Membuat tabel keranjang dengan kolom Produk, Qty, dan Subtotal. |
| L229 | `c_btns = _grid(ttk.Frame(right), row=1, column=0, sticky="ew", pady=(8, 10))` | Membuat baris tombol pengatur isi keranjang di bawah tabel. |
| L230 | `_pack(ttk.Button(c_btns, text="+1", width=5, command=lambda: self._update_cart_qty(1)), side=tk.LEFT, padx=(0, 4))` | Membuat tombol `"+1"` untuk menambah jumlah item terpilih di keranjang. |
| L231 | `_pack(ttk.Button(c_btns, text="-1", width=5, command=lambda: self._update_cart_qty(-1)), side=tk.LEFT, padx=(0, 4))` | Membuat tombol `"-1"` untuk mengurangi jumlah item terpilih di keranjang. |
| L232 | `_pack(ttk.Button(c_btns, text="Hapus", command=self._remove_selected_cart_item), side=tk.LEFT, padx=(0, 4))` | Membuat tombol `"Hapus"` untuk mengeluarkan item terpilih dari keranjang. |
| L233 | `_pack(ttk.Button(c_btns, text="Kosongkan", command=self._clear_cart), side=tk.RIGHT)` | Membuat tombol `"Kosongkan"` di sisi kanan untuk menghapus seluruh isi keranjang. |
| L235 | `self.total_label = _grid(ttk.Label(right, text="Total: Rp0", font=("Segoe UI", 12, "bold")), row=2, column=0, sticky="w", pady=(0, 8))` | Menampilkan total harga belanja dalam huruf tebal. |
| L236 | `pay = _grid(ttk.Frame(right), row=3, column=0, sticky="ew")` | Membuat frame bagian bawah kanan untuk area pembayaran. |
| L237 | `self.buyer_change_info_label = _pack(ttk.Label(pay, text="", font=("Segoe UI", 9), foreground="#444444"), anchor=tk.W, pady=(0, 4))` | Menampilkan informasi batas maksimal kembalian yang tersedia pada mesin. |
| L238 | `_pack(ttk.Label(pay, text="Uang Masuk (Rp):"), anchor=tk.W)` | Menampilkan label `"Uang Masuk (Rp):"`. |
| L239 | `self.payment_entry = _pack(ttk.Entry(pay), fill=tk.X, pady=(2, 6))` | Membuat kotak input nominal uang yang dimasukkan pembeli. |
| L241 | `cash = _pack(ttk.Frame(pay), fill=tk.X, pady=(0, 8))` | Membuat baris tombol nominal cepat dan tombol Uang Pas. |
| L242 | `for nom in (5000, 10000, 20000):` | Melakukan iterasi untuk 3 pecahan uang cepat (`5000`, `10000`, `20000`). |
| L243 | `_pack(ttk.Button(cash, text=f"+{fmt_rp(nom)}", command=lambda n=nom: self._add_payment(n)), side=tk.LEFT, expand=True, fill=tk.X, padx=(0, 4))` | Membuat tombol `+Rp5.000`, `+Rp10.000`, dan `+Rp20.000` untuk menambah uang masuk. |
| L244 | `_pack(ttk.Button(cash, text="Uang Pas", command=self._set_exact_payment), side=tk.LEFT, expand=True, fill=tk.X)` | Membuat tombol `"Uang Pas"` yang mengisi uang masuk persis sebesar total belanja. |
| L245 | `_pack(ttk.Button(pay, text="Bayar Sekarang", command=self._checkout), fill=tk.X, ipady=4)` | Membuat tombol utama `"Bayar Sekarang"` untuk memproses pembelian. |
| L247 | `self._refresh_buyer_ui()` | Memuat dan menggambar kartu produk serta isi keranjang untuk pertama kali. |
| L248 | `self._refresh_buyer_change_info()` | Memperbarui label informasi kembalian berdasarkan saldo mesin saat ini. |
| L250 | `def _refresh_buyer_ui(self) -> None:` | Helper untuk memperbarui katalog kartu produk sekaligus tabel keranjang. |
| L251 | `self._render_product_cards()` | Menggambar ulang semua kartu produk (termasuk status aktif/nonaktif tombol `+ Keranjang`). |
| L252 | `self._refresh_cart_view()` | Memperbarui isi tabel keranjang dan total harga. |
| L254 | `def _refresh_buyer_change_info(self) -> None:` | Membaca saldo mesin dari JSON lalu memperbarui teks info batas kembalian untuk pembeli. |
| L255 | `saldo = storage.load_data().get("saldo", 0)` | Mengambil nilai `"saldo"` terbaru dari `data_produk.json`. |
| L256 | `self.buyer_change_info_label.config(text="Info: Mesin hanya menerima Uang Pas (kembalian tersedia: Rp0)." if saldo <= 0 else f"Info: Maks. kembalian tersedia {fmt_rp(saldo)}.")` | Menampilkan pesan khusus Uang Pas bila saldo 0, atau batas maksimal kembalian bila saldo `> 0`. |
| L258 | `def _render_product_cards(self) -> None:` | Merender kartu-kartu produk dalam layout grid 2 kolom sesuai kata kunci pencarian. |
| L259 | `self._image_refs.clear()` | Menghapus referensi thumbnail lama sebelum membuat kartu baru. |
| L260 | `for w in self.products_grid.winfo_children():` | Menelusuri seluruh kartu produk lama pada grid. |
| L261 | `w.destroy()` | Menghancurkan kartu lama agar tidak bertumpuk. |
| L262 | `q = self.search_var.get().strip().lower() if hasattr(self, "search_var") else ""` | Mengambil kata kunci pencarian dalam huruf kecil tanpa spasi tepi. |
| L263 | `filtered = [p for p in self.products if not q or q in p["id"].lower() or q in p["nama"].lower()]` | Menyaring produk yang kode atau namanya mengandung kata kunci `q`. |
| L264 | `if not filtered:` | Mengecek jika tidak ada produk yang cocok dengan pencarian. |
| L265 | `ttk.Label(self.products_grid, text="Produk tidak ditemukan.", font=("Segoe UI", 10)).grid(row=0, column=0, columnspan=2, pady=24)` | Menampilkan pesan `"Produk tidak ditemukan."` di tengah area katalog. |
| L266 | `return` | Menghentikan fungsi karena tidak ada kartu yang perlu digambar. |
| L267 | `for c in range(2):` | Mengatur 2 kolom pada grid kartu produk. |
| L268 | `self.products_grid.columnconfigure(c, weight=1)` | Memberi bobot lebar yang seimbang (`weight=1`) pada kolom 0 dan kolom 1. |
| L269 | `for idx, item in enumerate(filtered):` | Melakukan iterasi pada setiap produk hasil filter beserta urutan indeksnya. |
| L270 | `r, c = divmod(idx, 2)` | Menghitung posisi baris `r` dan kolom `c` agar tersusun 2 kartu per baris. |
| L271 | `card = _grid(ttk.Frame(self.products_grid, padding=10, relief=tk.GROOVE, borderwidth=1), row=r, column=c, sticky="nsew", padx=5, pady=5)` | Membuat kotak kartu produk bergaris tepi `GROOVE`. |
| L272 | `top = _pack(ttk.Frame(card), fill=tk.X, pady=(0, 6))` | Membuat bagian atas kartu yang memuat thumbnail di kiri dan teks di kanan. |
| L273 | `if thumb := self._load_thumbnail(item.get("gambar", "")):` | Memuat thumbnail gambar produk berukuran `64×64` jika tersedia. |
| L274 | `_pack(ttk.Label(top, image=thumb), side=tk.LEFT, padx=(0, 10))` | Menampilkan thumbnail gambar di sisi kiri kartu. |
| L275 | `info = _pack(ttk.Frame(top), side=tk.LEFT, fill=tk.BOTH, expand=True)` | Membuat wadah teks informasi produk di sisi kanan gambar. |
| L276 | `_pack(ttk.Label(info, text=f"[{item['id']}] {item['nama']}", font=("Segoe UI", 10, "bold")), anchor=tk.W)` | Menampilkan kode dan nama produk dengan teks tebal. |
| L277 | `_pack(ttk.Label(info, text=fmt_rp(item["harga"])), anchor=tk.W, pady=2)` | Menampilkan harga produk dalam format Rupiah. |
| L278 | `_pack(ttk.Label(info, text=f"Stok: {item['stok']}" if item["stok"] > 0 else "STOK HABIS"), anchor=tk.W)` | Menampilkan sisa stok produk atau label `"STOK HABIS"` bila stok 0. |
| L279 | `state = tk.NORMAL if item["stok"] - self.cart.get(item["id"], 0) > 0 else tk.DISABLED` | Menentukan tombol `+ Keranjang` aktif hanya jika sisa stok dikurangi isi keranjang masih `> 0`. |
| L280 | `_pack(ttk.Button(card, text="+ Keranjang", state=state, command=lambda pid=item["id"]: self._add_to_cart(pid)), fill=tk.X)` | Membuat tombol `"+ Keranjang"` di bagian bawah kartu produk. |

### Sub-bagian 4B — Pengelolaan Keranjang Belanja (`L284–L330`)

| Baris | Kode | Kegunaan |
|---|---|---|
| L284 | `def _add_to_cart(self, pid: str) -> None:` | Menambahkan 1 unit produk berkode `pid` ke keranjang belanja. |
| L285 | `if not (item := self._get_product(pid)):` | Mencari data produk di memori. |
| L286 | `return` | Keluar jika produk tidak ditemukan. |
| L287 | `if self.cart.get(pid, 0) >= item["stok"]:` | Memeriksa apakah jumlah di keranjang sudah sama dengan seluruh stok tersedia. |
| L288 | `messagebox.showwarning("Stok Terbatas", f"Stok {item['nama']} sudah maksimal di keranjang.")` | Menampilkan peringatan batas stok. |
| L289 | `return` | Menghentikan penambahan agar keranjang tidak melebihi stok. |
| L290 | `self.cart[pid] = self.cart.get(pid, 0) + 1` | Menambah jumlah produk di dictionary `self.cart` sebanyak 1. |
| L291 | `self._refresh_buyer_ui()` | Memperbarui tampilan kartu produk dan tabel keranjang. |
| L293 | `def _update_cart_qty(self, delta: int) -> None:` | Mengubah jumlah item terpilih di keranjang sebesar `delta` (`+1` atau `-1`). |
| L294 | `pid = self._selected_id(self.cart_tree, "Pilih item di keranjang terlebih dahulu.")` | Mengambil ID item yang sedang dipilih pada tabel keranjang. |
| L295 | `if not pid or not (item := self._get_product(pid)):` | Mengecek apakah ada item terpilih dan datanya valid. |
| L296 | `return` | Keluar jika belum memilih item. |
| L297 | `if (new_qty := self.cart.get(pid, 0) + delta) <= 0:` | Menghitung jumlah baru dan mengecek apakah menjadi `<= 0`. |
| L298 | `self.cart.pop(pid, None)` | Jika `<= 0`, hapus item tersebut dari keranjang. |
| L299 | `elif new_qty > item["stok"]:` | Mengecek apakah jumlah baru melampaui stok tersedia. |
| L300 | `messagebox.showwarning("Stok Terbatas", f"Stok {item['nama']} hanya tersisa {item['stok']}.")` | Menampilkan peringatan sisa stok produk. |
| L301 | `return` | Membatalkan perubahan jumlah. |
| L302 | `else:` | Jika jumlah baru valid (`1` sampai `stok`): |
| L303 | `self.cart[pid] = new_qty` | Menyimpan jumlah baru ke dictionary `self.cart`. |
| L304 | `self._refresh_buyer_ui()` | Menyegarkan kartu produk dan tabel keranjang. |
| L305 | `if pid in self.cart:` | Jika item masih tersisa di keranjang setelah diperbarui: |
| L306 | `self.cart_tree.selection_set(pid)` | Mempertahankan sorotan pilihan pada item tersebut agar mudah diklik `+1`/`-1` berulang kali. |
| L308 | `def _remove_selected_cart_item(self) -> None:` | Menghapus satu item yang sedang dipilih dari tabel keranjang. |
| L309 | `if pid := self._selected_id(self.cart_tree, "Pilih item yang ingin dihapus."):` | Mengambil ID item terpilih di keranjang. |
| L310 | `self.cart.pop(pid, None)` | Menghapus item dari `self.cart`. |
| L311 | `self._refresh_buyer_ui()` | Memperbarui tampilan pembeli. |
| L313 | `def _clear_cart(self) -> None:` | Mengosongkan seluruh isi keranjang belanja sekaligus. |
| L314 | `self.cart.clear()` | Menghapus semua pasangan key-value di `self.cart`. |
| L315 | `self._refresh_buyer_ui()` | Memperbarui tampilan pembeli. |
| L317 | `def _calculate_total(self) -> int:` | Menghitung total harga keseluruhan isi keranjang belanja. |
| L318 | `return sum(p["harga"] * qty for pid, qty in self.cart.items() if (p := self._get_product(pid)))` | Menjumlahkan `harga × qty` untuk setiap produk valid yang ada di keranjang. |
| L320 | `def _refresh_cart_view(self) -> None:` | Menyegarkan isi baris pada tabel keranjang dan label total harga. |
| L321 | `self.cart_tree.delete(*self.cart_tree.get_children())` | Menghapus semua baris lama di tabel keranjang. |
| L322 | `for pid, qty in list(self.cart.items()):` | Mengulang salinan item keranjang (`list(...)`) agar aman bila ada item yang dihapus saat loop. |
| L323 | `item = self._get_product(pid)` | Mengambil data produk terbaru dari `self.products`. |
| L324 | `if not item or item["stok"] <= 0:` | Mengecek jika produk sudah dihapus admin atau stoknya habis. |
| L325 | `self.cart.pop(pid, None)` | Mengeluarkan produk tidak tersedia tersebut dari keranjang. |
| L326 | `continue` | Melanjutkan ke item berikutnya. |
| L327 | `qty = min(qty, item["stok"])` | Menyesuaikan jumlah di keranjang agar tidak pernah melebihi stok terbaru. |
| L328 | `self.cart[pid] = qty` | Menyimpan hasil penyesuaian jumlah ke `self.cart`. |
| L329 | `self.cart_tree.insert("", tk.END, iid=pid, values=(item["nama"], qty, fmt_rp(item["harga"] * qty)))` | Memasukkan baris nama produk, qty, dan subtotal ke tabel keranjang. |
| L330 | `self.total_label.config(text=f"Total: {fmt_rp(self._calculate_total())}")` | Memperbarui teks label total harga belanja. |

### Sub-bagian 4C — Pembayaran & Checkout (`L334–L367`)

| Baris | Kode | Kegunaan |
|---|---|---|
| L334 | `def _add_payment(self, nominal: int) -> None:` | Menambahkan nominal pecahan cepat (`+Rp5.000`, `+Rp10.000`, `+Rp20.000`) ke kotak Uang Masuk. |
| L335 | `raw = self.payment_entry.get().strip()` | Membaca teks nominal yang saat ini tertulis di kotak pembayaran. |
| L336 | `self.payment_entry.delete(0, tk.END)` | Mengosongkan isi kotak pembayaran. |
| L337 | `self.payment_entry.insert(0, str((int(raw) if raw.isdigit() else 0) + nominal))` | Mengisi kembali kotak dengan hasil penjumlahan nilai lama (atau 0 jika kosong) ditambah `nominal`. |
| L339 | `def _set_exact_payment(self) -> None:` | Mengisi otomatis kotak Uang Masuk sesuai total belanja saat tombol `"Uang Pas"` diklik. |
| L340 | `self.payment_entry.delete(0, tk.END)` | Mengosongkan isi kotak pembayaran. |
| L341 | `self.payment_entry.insert(0, str(self._calculate_total()))` | Memasukkan angka total belanja ke dalam kotak pembayaran. |
| L343 | `def _checkout(self) -> None:` | Memproses pembayaran saat tombol `"Bayar Sekarang"` diklik. |
| L344 | `if not self.cart:` | Memastikan keranjang belanja tidak kosong. |
| L345 | `messagebox.showwarning("Keranjang Kosong", "Tambahkan produk terlebih dahulu.")` | Menampilkan peringatan jika keranjang masih kosong. |
| L346 | `return` | Menghentikan proses checkout. |
| L347 | `if (paid := self._parse_pos_int(self.payment_entry, "Masukkan nominal uang dalam angka bulat positif.")) is None:` | Memvalidasi agar uang masuk berupa bilangan bulat positif (`> 0`). |
| L348 | `return` | Menghentikan checkout bila nominal tidak valid. |
| L349 | `total = self._calculate_total()` | Menghitung total harga belanja. |
| L350 | `if paid < total:` | Memeriksa apakah uang yang dimasukkan masih kurang dari total harga. |
| L351 | `messagebox.showwarning("Uang Kurang", f"Uang Anda masih kurang {fmt_rp(total - paid)}.")` | Menampilkan peringatan beserta jumlah kekurangan uang. |
| L352 | `return` | Menghentikan checkout bila uang kurang. |
| L353 | `ok, msg = storage.process_purchase(self.cart, paid=paid)` | Memanggil `storage.process_purchase` untuk validasi final (stok & kembalian), potong stok, update saldo, dan simpan histori. |
| L354 | `if not ok:` | Jika transaksi ditolak oleh `storage.py` (mis. kembalian melebihi saldo mesin): |
| L355 | `messagebox.showerror("Transaksi Gagal", msg)` | Menampilkan pesan alasan kegagalan transaksi. |
| L356 | `self._load_products()` | Memuat ulang data produk terbaru dari JSON. |
| L357 | `self._refresh_buyer_ui()` | Menyegarkan tampilan pembeli sesuai data terbaru. |
| L358 | `return` | Menghentikan checkout tanpa menghapus keranjang. |
| L359 | `lines = ["=== STRUK PEMBELIAN ==="] + [` | Menyusun baris-baris teks struk pembelian (diawali judul struk). |
| L360 | `f"- {p['nama']} x{q} = {fmt_rp(p['harga'] * q)}" for pid, q in self.cart.items() if (p := self._get_product(pid))` | Menambahkan baris rincian setiap produk yang dibeli beserta jumlah dan subtotalnya. |
| L361 | `] + ["-----------------------", f"Total     : {fmt_rp(total)}", f"Bayar     : {fmt_rp(paid)}", f"Kembalian : {fmt_rp(paid - total)}", "Terima kasih telah berbelanja!"]` | Menambahkan garis pemisah, Total, Bayar, Kembalian, dan ucapan terima kasih pada struk. |
| L362 | `self.cart.clear()` | Mengosongkan keranjang belanja setelah pembelian berhasil. |
| L363 | `self.payment_entry.delete(0, tk.END)` | Mengosongkan kotak input uang masuk. |
| L364 | `self._load_products()` | Memuat ulang daftar produk karena stok baru saja berkurang. |
| L365 | `self._refresh_buyer_ui()` | Memperbarui kartu produk dan tabel keranjang. |
| L366 | `self._refresh_buyer_change_info()` | Memperbarui informasi batas kembalian karena saldo mesin bertambah. |
| L367 | `messagebox.showinfo("Pembelian Berhasil", "\n".join(lines))` | Menampilkan popup struk pembelian lengkap kepada pembeli. |

## Bagian 5 — Mode Admin (`L373–L584`)

### Sub-bagian 5A — Tampilan Utama Admin & Pembuatan Tab (`L373–L436`)

| Baris | Kode | Kegunaan |
|---|---|---|
| L373 | `def show_admin_view(self) -> None:` | Membangun keseluruhan tata letak Mode Admin (panel saldo di atas dan 2 tab di bawah). |
| L374 | `self._clear_content()` | Menghapus semua widget tampilan sebelumnya dari `content_frame`. |
| L375 | `self._load_products()` | Memuat daftar produk terbaru dari JSON. |
| L376 | `self.mode_label.config(text="Mode: Admin")` | Mengubah teks indikator header menjadi `"Mode: Admin"`. |
| L377 | `self.auth_button.config(text="Logout")` | Mengubah teks tombol kanan atas menjadi `"Logout"`. |
| L379 | `bal = _pack(ttk.LabelFrame(self.content_frame, text="Saldo Vending Machine", padding=10), fill=tk.X, pady=(0, 10))` | Membuat panel atas berbingkai `"Saldo Vending Machine"`. |
| L380 | `self.saldo_label = _pack(ttk.Label(bal, text="Saldo: Rp0", font=("Segoe UI", 12, "bold")), anchor=tk.W, pady=(0, 8))` | Menampilkan nominal saldo mesin saat ini dalam huruf tebal. |
| L382 | `dep_row, self.deposit_entry, _ = self._entry_row(bal, "Deposit Saldo (Rp):", 14, [("Deposit", self._admin_deposit_custom)])` | Membuat baris input deposit custom beserta tombol `"Deposit"`. |
| L383 | `for nom in (10000, 50000, 100000):` | Melakukan iterasi untuk 3 tombol cepat deposit (`10000`, `50000`, `100000`). |
| L384 | `_pack(ttk.Button(dep_row, text=f"+{fmt_rp(nom)}", command=lambda n=nom: self._admin_deposit(n)), side=tk.LEFT, padx=2)` | Membuat tombol `+Rp10.000`, `+Rp50.000`, dan `+Rp100.000` di baris deposit. |
| L386 | `wd_row = _pack(ttk.Frame(bal), fill=tk.X)` | Membuat baris horizontal untuk fitur Tarik Saldo. |
| L387 | `_pack(ttk.Label(wd_row, text="Tarik Saldo:"), side=tk.LEFT, padx=(0, 8))` | Menampilkan label `"Tarik Saldo:"`. |
| L388 | `self.quick_withdraw_buttons = {n: _pack(ttk.Button(wd_row, text=fmt_rp(n), command=lambda amt=n: self._admin_withdraw(amt)), side=tk.LEFT, padx=2) for n in (10000, 20000, 50000, 100000)}` | Membuat 4 tombol cepat tarik saldo (`Rp10.000`–`Rp100.000`) dan menyimpannya di dictionary agar bisa diaktifkan/dinonaktifkan sesuai saldo. |
| L389 | `self.withdraw_all_btn = _pack(ttk.Button(wd_row, text="Tarik Semua", command=self._withdraw_all_balance), side=tk.LEFT, padx=(4, 10))` | Membuat tombol `"Tarik Semua"` untuk mengosongkan seluruh saldo mesin. |
| L390 | `self.withdraw_entry = _pack(ttk.Entry(wd_row, width=12), side=tk.LEFT, padx=(0, 6))` | Membuat kotak input nominal tarik saldo custom. |
| L391 | `self.withdraw_custom_btn = _pack(ttk.Button(wd_row, text="Tarik Custom", command=self._admin_withdraw_custom), side=tk.LEFT)` | Membuat tombol `"Tarik Custom"` untuk menarik nominal sesuai ketikan. |
| L393 | `nb = _pack(ttk.Notebook(self.content_frame), fill=tk.BOTH, expand=True)` | Membuat widget tab (`ttk.Notebook`) yang mengisi sisa ruang jendela. |
| L394 | `prod_tab, hist_tab = ttk.Frame(nb, padding=10), ttk.Frame(nb, padding=10)` | Membuat dua frame wadah untuk tab Produk dan tab History. |
| L395 | `nb.add(prod_tab, text="Kelola Produk & Stok")` | Menambahkan tab pertama berjudul `"Kelola Produk & Stok"`. |
| L396 | `nb.add(hist_tab, text="History Transaksi")` | Menambahkan tab kedua berjudul `"History Transaksi"`. |
| L397 | `self._build_admin_product_tab(prod_tab)` | Mengisi isi tab Kelola Produk & Stok. |
| L398 | `self._build_admin_history_tab(hist_tab)` | Mengisi isi tab History Transaksi. |
| L399 | `self._refresh_balance_label()` | Memperbarui label saldo dan status tombol tarik sesuai saldo terbaru. |
| L401 | `def _build_admin_product_tab(self, parent: ttk.Frame) -> None:` | Membangun seluruh komponen UI di tab `"Kelola Produk & Stok"`. |
| L402 | `parent.rowconfigure(1, weight=1)` | Membuat baris tabel produk (baris 1) meluas secara vertikal. |
| L403 | `parent.columnconfigure(0, weight=1)` | Membuat kolom utama (kolom 0) meluas secara horizontal. |
| L405 | `tb = _grid(ttk.Frame(parent), row=0, column=0, sticky="ew", pady=(0, 8))` | Membuat toolbar tombol aksi di bagian atas tab produk. |
| L406 | `self.add_product_btn = _pack(ttk.Button(tb, text="+ Tambah Barang", command=self._open_add_product_dialog), side=tk.LEFT, padx=(0, 6))` | Membuat tombol `"+ Tambah Barang"` yang membuka dialog tambah produk. |
| L407 | `_pack(ttk.Button(tb, text="Tambah / Ganti Gambar", command=self._admin_change_image), side=tk.LEFT, padx=(0, 6))` | Membuat tombol `"Tambah / Ganti Gambar"` untuk produk terpilih. |
| L408 | `self.remove_image_btn = _pack(ttk.Button(tb, text="Hapus Gambar", command=self._admin_remove_image), side=tk.LEFT, padx=(0, 6))` | Membuat tombol `"Hapus Gambar"` untuk menghapus gambar produk terpilih. |
| L409 | `_pack(ttk.Button(tb, text="Hapus Barang", command=self._admin_delete_product), side=tk.LEFT)` | Membuat tombol `"Hapus Barang"` untuk menghapus produk terpilih. |
| L410 | `self.product_count_label = _pack(ttk.Label(tb, text=f"Barang: 0/{storage.MAX_PRODUCTS}", font=("Segoe UI", 9)), side=tk.RIGHT)` | Menampilkan indikator jumlah produk terhadap kuota maksimal (mis. `Barang: 8/8`). |
| L412 | `self.admin_tree = self._make_tree(parent, [("id", "Kode", 70, tk.CENTER), ("nama", "Nama Produk", 220, tk.W), ("harga", "Harga", 120, tk.E), ("stok", "Stok", 80, tk.CENTER), ("gambar", "Gambar", 110, tk.CENTER)], height=9, grid_row=1)` | Membuat tabel daftar produk admin beserta scrollbar vertikalnya. |
| L413 | `self.admin_tree.bind("<<TreeviewSelect>>", self._on_admin_select)` | Menghubungkan event pemilihan baris tabel ke fungsi `_on_admin_select`. |
| L415 | `ctrl = _grid(ttk.LabelFrame(parent, text="Ubah Stok & Harga Produk Terpilih", padding=10), row=2, column=0, sticky="ew", pady=(10, 0))` | Membuat panel bawah untuk mengubah stok, harga, dan nama produk terpilih. |
| L416 | `hdr = _pack(ttk.Frame(ctrl), fill=tk.X, pady=(0, 8))` | Membuat baris header info produk terpilih di dalam panel kontrol. |
| L417 | `self.admin_preview_label = _pack(ttk.Label(hdr), side=tk.LEFT, padx=(0, 10))` | Membuat label wadah thumbnail kecil (`42×42`) produk yang sedang dipilih. |
| L418 | `self.selected_product_label = _pack(ttk.Label(hdr, text="Pilih produk pada tabel di atas", font=("Segoe UI", 10, "bold")), side=tk.LEFT)` | Menampilkan ringkasan kode, nama, harga, dan stok produk terpilih. |
| L420 | `q_row = _pack(ttk.Frame(ctrl), fill=tk.X, pady=(0, 6))` | Membuat baris tombol pengubah stok cepat. |
| L421 | `_pack(ttk.Label(q_row, text="Stok Cepat:"), side=tk.LEFT, padx=(0, 8))` | Menampilkan label `"Stok Cepat:"`. |
| L422 | `self.quick_stock_buttons = {d: _pack(ttk.Button(q_row, text=lbl, width=6, command=lambda delta=d: self._admin_adjust_stock(delta)), side=tk.LEFT, padx=3) for d, lbl in ((-5, "-5"), (-1, "-1"), (1, "+1"), (5, "+5"))}` | Membuat 4 tombol stok cepat (`-5`, `-1`, `+1`, `+5`) dan menyimpannya ke dictionary `quick_stock_buttons`. |
| L424 | `_, self.stock_amount_entry, [self.add_custom_btn, self.reduce_custom_btn] = self._entry_row(ctrl, "Jumlah Custom:", 12, [("Tambah Stok", lambda: self._admin_adjust_custom(1)), ("Kurangi Stok", lambda: self._admin_adjust_custom(-1))])` | Membuat baris input jumlah stok custom beserta tombol `"Tambah Stok"` dan `"Kurangi Stok"`. |
| L425 | `_, self.price_update_entry, _ = self._entry_row(ctrl, "Update Harga (Rp):", 15, [("Simpan Harga", self._admin_update_price)])` | Membuat baris input ubah harga beserta tombol `"Simpan Harga"`. |
| L426 | `_, self.name_update_entry, _ = self._entry_row(ctrl, "Update Nama:", 22, [("Simpan Nama", self._admin_update_name)], pady=(0, 0))` | Membuat baris input ubah nama beserta tombol `"Simpan Nama"`. |
| L427 | `self._refresh_admin_table()` | Mengisi tabel daftar produk admin untuk pertama kali. |
| L429 | `def _build_admin_history_tab(self, parent: ttk.Frame) -> None:` | Membangun seluruh komponen UI di tab `"History Transaksi"`. |
| L430 | `parent.rowconfigure(0, weight=1)` | Membuat baris tabel riwayat transaksi (baris 0) meluas secara vertikal. |
| L431 | `parent.columnconfigure(0, weight=1)` | Membuat kolom tabel meluas secara horizontal. |
| L432 | `self.history_tree = self._make_tree(parent, [("id", "ID", 85, tk.CENTER), ("waktu", "Waktu", 135, tk.CENTER), ("items", "Item Dibeli", 260, tk.W), ("total", "Total", 100, tk.E), ("bayar", "Bayar", 100, tk.E), ("kembalian", "Kembalian", 100, tk.E)], height=12, grid_row=0)` | Membuat tabel histori transaksi dengan 6 kolom (ID, Waktu, Item Dibeli, Total, Bayar, Kembalian) plus scrollbar. |
| L433 | `self.history_tree.bind("<<TreeviewSelect>>", self._on_history_select)` | Menghubungkan klik baris histori ke `_on_history_select` untuk menampilkan detail item. |
| L434 | `self.history_detail_label = _grid(ttk.Label(parent, text="Pilih transaksi di atas untuk melihat detail item.", wraplength=760, justify=tk.LEFT), row=1, column=0, columnspan=2, sticky="w", pady=(8, 4))` | Membuat label di bawah tabel untuk menampilkan detail item dan subtotal transaksi terpilih. |
| L435 | `self.history_summary_label = _grid(ttk.Label(parent, text="Total Transaksi: 0", font=("Segoe UI", 10, "bold")), row=2, column=0, sticky="w")` | Menampilkan ringkasan total jumlah transaksi yang pernah tercatat. |
| L436 | `self._refresh_history_table()` | Memuat data transaksi dari `history_transaksi.json` ke tabel histori. |

### Sub-bagian 5B — Admin: Kelola Saldo (`L440–L474`)

| Baris | Kode | Kegunaan |
|---|---|---|
| L440 | `def _refresh_balance_label(self) -> None:` | Membaca saldo terbaru lalu memperbarui label saldo serta status aktif/nonaktif tombol tarik saldo. |
| L441 | `saldo = storage.load_data().get("saldo", 0)` | Mengambil saldo terbaru dari `data_produk.json`. |
| L442 | `self.saldo_label.config(text=f"Saldo: {fmt_rp(saldo)}")` | Memperbarui teks label saldo dengan format Rupiah. |
| L443 | `for nom, btn in self.quick_withdraw_buttons.items():` | Menelusuri 4 tombol tarik saldo cepat (`10000`–`100000`). |
| L444 | `btn.config(state=tk.NORMAL if saldo >= nom else tk.DISABLED)` | Mengaktifkan tombol hanya jika saldo cukup (`>= nom`), jika kurang otomatis dinonaktifkan. |
| L445 | `state = tk.NORMAL if saldo > 0 else tk.DISABLED` | Menentukan status aktif bila saldo `> 0` dan nonaktif bila saldo `0`. |
| L446 | `self.withdraw_all_btn.config(state=state)` | Mengatur status tombol `"Tarik Semua"`. |
| L447 | `self.withdraw_custom_btn.config(state=state)` | Mengatur status tombol `"Tarik Custom"`. |
| L449 | `def _admin_deposit(self, amount: int) -> None:` | Menjalankan penambahan saldo mesin sebesar `amount`. |
| L450 | `self._notify(*storage.deposit_balance(amount), warn_on_fail=True)` | Memanggil `storage.deposit_balance` dan langsung menampilkan popup hasilnya. |
| L451 | `self._refresh_balance_label()` | Memperbarui tampilan saldo dan tombol tarik. |
| L453 | `def _admin_deposit_custom(self) -> None:` | Membaca nominal deposit custom dari kotak input lalu memproses deposit. |
| L454 | `if amt := self._parse_pos_int(self.deposit_entry, "Masukkan nominal deposit angka bulat > 0."):` | Memvalidasi agar ketikan pada `deposit_entry` adalah bilangan bulat `> 0`. |
| L455 | `self.deposit_entry.delete(0, tk.END)` | Mengosongkan kotak input deposit. |
| L456 | `self._admin_deposit(amt)` | Meneruskan nominal yang sudah tervalidasi ke `_admin_deposit`. |
| L458 | `def _admin_withdraw(self, amount: int) -> None:` | Menjalankan penarikan saldo sebesar `amount` dengan konfirmasi terlebih dahulu. |
| L459 | `if messagebox.askyesno("Konfirmasi Tarik Saldo", f"Tarik saldo sebesar {fmt_rp(amount)}?"):` | Menampilkan dialog konfirmasi Ya/Tidak sebelum menarik saldo. |
| L460 | `self._notify(*storage.withdraw_balance(amount), warn_on_fail=True)` | Jika Ya, panggil `storage.withdraw_balance` dan tampilkan notifikasi hasilnya. |
| L461 | `self._refresh_balance_label()` | Memperbarui tampilan saldo dan tombol tarik. |
| L463 | `def _admin_withdraw_custom(self) -> None:` | Membaca nominal tarik saldo custom dari kotak input lalu memproses penarikan. |
| L464 | `if amt := self._parse_pos_int(self.withdraw_entry, "Masukkan nominal penarikan angka bulat > 0."):` | Memvalidasi agar ketikan pada `withdraw_entry` adalah bilangan bulat `> 0`. |
| L465 | `self.withdraw_entry.delete(0, tk.END)` | Mengosongkan kotak input tarik saldo. |
| L466 | `self._admin_withdraw(amt)` | Meneruskan nominal ke `_admin_withdraw` (akan memunculkan konfirmasi). |
| L468 | `def _withdraw_all_balance(self) -> None:` | Menarik seluruh saldo vending machine hingga menjadi Rp0. |
| L469 | `if (saldo := storage.load_data().get("saldo", 0)) <= 0:` | Membaca saldo terbaru dan mengecek apakah masih Rp0. |
| L470 | `messagebox.showinfo("Info", "Saldo vending machine masih Rp0.")` | Memberi informasi jika saldo masih kosong. |
| L471 | `return` | Menghentikan penarikan. |
| L472 | `if messagebox.askyesno("Konfirmasi Tarik Saldo", f"Tarik seluruh saldo sebesar {fmt_rp(saldo)}?"):` | Meminta konfirmasi admin untuk menarik seluruh saldo. |
| L473 | `self._notify(*storage.withdraw_balance(), warn_on_fail=True)` | Jika Ya, memanggil `storage.withdraw_balance()` tanpa argumen (`amount=None`). |
| L474 | `self._refresh_balance_label()` | Memperbarui tampilan saldo menjadi Rp0 dan menonaktifkan tombol tarik. |

### Sub-bagian 5C — Admin: History Transaksi (`L478–L489`)

| Baris | Kode | Kegunaan |
|---|---|---|
| L478 | `def _refresh_history_table(self) -> None:` | Mengisi ulang tabel History Transaksi dari `history_transaksi.json`. |
| L479 | `self.history_tree.delete(*self.history_tree.get_children())` | Menghapus seluruh baris lama di tabel histori. |
| L480 | `transaksi = storage.load_history()` | Memuat seluruh list transaksi dari `history_transaksi.json`. |
| L481 | `for trx in reversed(transaksi):` | Mengulang dari belakang (`reversed`) agar transaksi terbaru tampil paling atas. |
| L482 | `summary = ", ".join(f"{i['nama']} x{i['qty']}" for i in trx.get("items", []))` | Menggabungkan daftar item menjadi ringkasan satu baris (mis. `"Jus Jeruk x2"`). |
| L483 | `self.history_tree.insert("", tk.END, iid=trx["id"], values=(trx["id"], trx["waktu"], summary, fmt_rp(trx["total"]), fmt_rp(trx["bayar"]), fmt_rp(trx["kembalian"])))` | Menambahkan baris transaksi ke dalam tabel histori. |
| L484 | `self.history_summary_label.config(text=f"Total Transaksi: {len(transaksi)}")` | Memperbarui label ringkasan total jumlah transaksi. |
| L486 | `def _on_history_select(self, _e=None) -> None:` | Menampilkan detail lengkap item saat salah satu baris transaksi diklik. |
| L487 | `if (sel := self.history_tree.selection()) and (trx := next((t for t in storage.load_history() if t["id"] == sel[0]), None)):` | Mengambil baris terpilih dan mencari data transaksi yang ID-nya cocok di `history_transaksi.json`. |
| L488 | `detail = ", ".join(f"{i['nama']} x{i['qty']} ({fmt_rp(i['subtotal'])})" for i in trx.get("items", []))` | Menyusun teks detail tiap produk beserta jumlah dan subtotal Rupiahnya. |
| L489 | `self.history_detail_label.config(text=f"Detail {trx['id']} ({trx['waktu']}): {detail}")` | Menampilkan rincian transaksi tersebut pada label detail di bawah tabel. |

### Sub-bagian 5D — Admin: Kelola Produk, Gambar, Stok, Harga, & Nama (`L493–L584`)

| Baris | Kode | Kegunaan |
|---|---|---|
| L493 | `def _refresh_admin_table(self, select_id: str \| None = None) -> None:` | Mengisi ulang tabel produk admin, memperbarui kuota barang, dan menyegarkan panel kontrol bawah. |
| L494 | `self._load_products()` | Memuat ulang daftar produk terbaru dari JSON. |
| L495 | `self.admin_tree.delete(*self.admin_tree.get_children())` | Menghapus semua baris lama di tabel produk admin. |
| L496 | `for item in self.products:` | Mengulang setiap produk yang tersimpan. |
| L497 | `has_img = "Ada" if storage.resolve_image_path(item.get("gambar", "")) else "-"` | Menentukan isi kolom Gambar (`"Ada"` jika file gambarnya ditemukan, `"-"` jika tidak). |
| L498 | `self.admin_tree.insert("", tk.END, iid=item["id"], values=(item["id"], item["nama"], fmt_rp(item["harga"]), item["stok"], has_img))` | Memasukkan data produk ke dalam baris tabel admin. |
| L499 | `if select_id and self.admin_tree.exists(select_id):` | Mengecek apakah pemanggil meminta menyorot kembali ID produk tertentu (mis. setelah edit). |
| L500 | `self.admin_tree.selection_set(select_id)` | Memilih kembali baris produk tersebut secara otomatis. |
| L501 | `count = len(self.products)` | Menghitung total jumlah produk saat ini. |
| L502 | `self.product_count_label.config(text=f"Barang: {count}/{storage.MAX_PRODUCTS}")` | Memperbarui label kuota barang (mis. `"Barang: 8/8"`). |
| L503 | `self.add_product_btn.config(state=tk.NORMAL if count < storage.MAX_PRODUCTS else tk.DISABLED)` | Menonaktifkan tombol `"+ Tambah Barang"` otomatis jika jumlah produk sudah mencapai batas maksimal 8. |
| L504 | `self._on_admin_select()` | Memperbarui panel kontrol produk terpilih di bagian bawah. |
| L506 | `def _on_admin_select(self, _e=None) -> None:` | Menangani perubahan pilihan baris pada tabel produk admin (update info, preview gambar, dan status tombol stok). |
| L507 | `sel = self.admin_tree.selection()` | Mengambil daftar ID baris yang sedang disorot di tabel admin. |
| L508 | `if not (item := self._get_product(sel[0]) if sel else None):` | Jika belum ada baris yang dipilih atau produk tidak ditemukan: |
| L509 | `self.selected_product_label.config(text="Pilih produk pada tabel di atas")` | Mengembalikan teks label ke petunjuk awal. |
| L510 | `self.admin_preview_label.config(image="", text="")` | Menghapus preview gambar sebelumnya. |
| L511 | `self.remove_image_btn.config(state=tk.DISABLED)` | Menonaktifkan tombol `"Hapus Gambar"`. |
| L512 | `self._update_admin_stock_buttons(None)` | Menonaktifkan seluruh tombol pengubah stok. |
| L513 | `return` | Menghentikan fungsi. |
| L514 | `self.selected_product_label.config(text=f"Terpilih: [{item['id']}] {item['nama']} \| Harga: {fmt_rp(item['harga'])} \| Stok: {item['stok']}")` | Menampilkan ringkasan kode, nama, harga, dan stok produk terpilih. |
| L515 | `thumb = self._load_thumbnail(item.get("gambar", ""), size=(42, 42))` | Memuat thumbnail preview berukuran `42×42` piksel. |
| L516 | `self.admin_preview_label.config(image=thumb or "", text="")` | Menampilkan thumbnail pada panel preview (atau mengosongkannya jika tidak ada gambar). |
| L517 | `self.remove_image_btn.config(state=tk.NORMAL if thumb else tk.DISABLED)` | Mengaktifkan tombol `"Hapus Gambar"` jika thumbnail berhasil dimuat. |
| L518 | `self._update_admin_stock_buttons(item["stok"])` | Menyesuaikan tombol stok agar tetap berada dalam rentang `0–10`. |
| L520 | `def _update_admin_stock_buttons(self, stok: int \| None) -> None:` | Mengatur aktif/nonaktif tombol pengubah stok cepat & custom berdasarkan nilai `stok` saat ini. |
| L521 | `for d, btn in self.quick_stock_buttons.items():` | Menelusuri 4 tombol stok cepat (`-5`, `-1`, `+1`, `+5`). |
| L522 | `btn.config(state=tk.NORMAL if stok is not None and 0 <= stok + d <= storage.MAX_STOCK else tk.DISABLED)` | Mengaktifkan tombol hanya jika hasil `stok + d` tetap berada di rentang `0` hingga `10`. |
| L523 | `self.add_custom_btn.config(state=tk.NORMAL if stok is not None and stok < storage.MAX_STOCK else tk.DISABLED)` | Mengaktifkan tombol `"Tambah Stok"` custom hanya jika stok masih `< 10`. |
| L524 | `self.reduce_custom_btn.config(state=tk.NORMAL if stok is not None and stok > 0 else tk.DISABLED)` | Mengaktifkan tombol `"Kurangi Stok"` custom hanya jika stok masih `> 0`. |
| L526 | `def _admin_change_image(self) -> None:` | Menambahkan atau mengganti file gambar untuk produk yang sedang dipilih. |
| L527 | `if (pid := self._selected_id(self.admin_tree)) and (path := filedialog.askopenfilename(parent=self, title="Pilih Gambar Produk", filetypes=IMG_TYPES)):` | Memastikan ada produk terpilih lalu membuka dialog pilih file gambar. |
| L528 | `self._notify(*storage.update_product(pid, image_path=path))` | Menyimpan gambar baru melalui `storage.update_product` dan menampilkan popup hasilnya. |
| L529 | `self._refresh_admin_table(select_id=pid)` | Menyegarkan tabel admin sambil mempertahankan pilihan pada produk tersebut. |
| L531 | `def _admin_remove_image(self) -> None:` | Menghapus gambar dari produk yang sedang dipilih. |
| L532 | `pid = self._selected_id(self.admin_tree)` | Mengambil ID produk terpilih. |
| L533 | `if not pid or not (item := self._get_product(pid)):` | Memeriksa apakah produk terpilih valid. |
| L534 | `return` | Keluar bila belum ada produk terpilih. |
| L535 | `if not item.get("gambar"):` | Mengecek apakah produk memang memiliki gambar. |
| L536 | `messagebox.showinfo("Info", "Produk ini belum memiliki gambar.")` | Menampilkan info jika produk belum memiliki gambar. |
| L537 | `return` | Menghentikan proses hapus gambar. |
| L538 | `if messagebox.askyesno("Konfirmasi Hapus Gambar", f"Hapus gambar untuk produk '{item['nama']}'?"):` | Meminta konfirmasi Ya/Tidak sebelum menghapus gambar. |
| L539 | `self._notify(*storage.update_product(pid, image_path=""))` | Memanggil `storage.update_product` dengan `image_path=""` untuk menghapus gambar. |
| L540 | `self._refresh_admin_table(select_id=pid)` | Menyegarkan tabel admin sambil tetap menyorot produk tersebut. |
| L542 | `def _admin_delete_product(self) -> None:` | Menghapus produk yang sedang dipilih dari vending machine. |
| L543 | `if not (pid := self._selected_id(self.admin_tree, "Pilih produk yang ingin dihapus.")):` | Mengambil ID produk terpilih. |
| L544 | `return` | Keluar jika belum ada produk yang dipilih. |
| L545 | `item = self._get_product(pid)` | Mengambil data produk untuk menampilkan namanya pada pesan konfirmasi. |
| L546 | `if messagebox.askyesno("Konfirmasi Hapus", f"Hapus produk '{item['nama'] if item else pid}' ({pid})?"):` | Meminta konfirmasi penghapusan produk kepada admin. |
| L547 | `self._notify(*storage.delete_product(pid))` | Memanggil `storage.delete_product` dan menampilkan notifikasi hasilnya. |
| L548 | `self.cart.pop(pid, None)` | Ikut menghapus produk tersebut dari keranjang pembeli jika kebetulan masih ada di `self.cart`. |
| L549 | `self._refresh_admin_table()` | Menyegarkan tabel admin dan kuota barang. |
| L551 | `def _admin_adjust_stock(self, delta: int) -> None:` | Mengubah stok produk terpilih sebesar `delta` (positif untuk tambah, negatif untuk kurang). |
| L552 | `if not (pid := self._selected_id(self.admin_tree)):` | Mengambil ID produk terpilih. |
| L553 | `return` | Keluar bila belum ada produk yang dipilih. |
| L554 | `ok, msg = storage.adjust_stock(pid, delta)` | Memanggil `storage.adjust_stock` untuk validasi batas `0–10` dan menyimpan ke JSON. |
| L555 | `if not ok:` | Jika perubahan stok ditolak oleh `storage.py`: |
| L556 | `messagebox.showwarning("Gagal", msg)` | Menampilkan peringatan alasan gagal. |
| L557 | `self._refresh_admin_table(select_id=pid)` | Menyegarkan tabel admin dan status tombol stok sambil tetap menyorot produk tersebut. |
| L559 | `def _admin_adjust_custom(self, sign: int) -> None:` | Mengubah stok berdasarkan angka custom dari kotak input (`sign=+1` untuk tambah, `sign=-1` untuk kurang). |
| L560 | `if amt := self._parse_pos_int(self.stock_amount_entry, "Masukkan jumlah stok angka bulat > 0."):` | Memvalidasi agar ketikan pada `stock_amount_entry` adalah bilangan bulat `> 0`. |
| L561 | `self._admin_adjust_stock(sign * amt)` | Meneruskan selisih stok bertanda (`+amt` atau `-amt`) ke `_admin_adjust_stock`. |
| L562 | `self.stock_amount_entry.delete(0, tk.END)` | Mengosongkan kotak input jumlah stok custom. |
| L564 | `def _admin_update_price(self) -> None:` | Menyimpan harga baru untuk produk yang sedang dipilih. |
| L565 | `pid = self._selected_id(self.admin_tree)` | Mengambil ID produk terpilih. |
| L566 | `if not pid or not (price := self._parse_pos_int(self.price_update_entry, "Masukkan harga baru angka bulat > 0.")):` | Memastikan produk sudah dipilih dan input harga baru berupa bilangan bulat `> 0`. |
| L567 | `return` | Menghentikan proses bila tidak valid. |
| L568 | `ok, msg = storage.update_product(pid, harga=price)` | Memanggil `storage.update_product` dengan parameter `harga`. |
| L569 | `if ok:` | Jika pembaruan harga berhasil: |
| L570 | `self.price_update_entry.delete(0, tk.END)` | Mengosongkan kotak input update harga. |
| L571 | `self._notify(ok, msg)` | Menampilkan popup hasil pembaruan harga. |
| L572 | `self._refresh_admin_table(select_id=pid)` | Menyegarkan tabel admin sambil tetap menyorot produk tersebut. |
| L574 | `def _admin_update_name(self) -> None:` | Menyimpan nama baru untuk produk yang sedang dipilih. |
| L575 | `if not (pid := self._selected_id(self.admin_tree)):` | Mengambil ID produk terpilih. |
| L576 | `return` | Keluar jika belum ada produk terpilih. |
| L577 | `if not (name := self.name_update_entry.get().strip()):` | Mengambil teks nama baru dan memastikan tidak kosong. |
| L578 | `messagebox.showerror("Input Tidak Valid", "Nama produk tidak boleh kosong.")` | Menampilkan error jika kotak nama masih kosong. |
| L579 | `return` | Menghentikan proses update nama. |
| L580 | `ok, msg = storage.update_product(pid, nama=name)` | Memanggil `storage.update_product` dengan parameter `nama`. |
| L581 | `if ok:` | Jika pembaruan nama berhasil: |
| L582 | `self.name_update_entry.delete(0, tk.END)` | Mengosongkan kotak input update nama. |
| L583 | `self._notify(ok, msg)` | Menampilkan popup hasil pembaruan nama. |
| L584 | `self._refresh_admin_table(select_id=pid)` | Menyegarkan tabel admin sambil tetap menyorot produk tersebut. |

## Bagian 6 — Entry Point Program (`L590–L591`)

| Baris | Kode | Kegunaan |
|---|---|---|
| L590 | `if __name__ == "__main__":` | Memastikan aplikasi GUI hanya dijalankan jika file `main.py` dieksekusi langsung (bukan saat diimpor sebagai modul). |
| L591 | `VendingMachineApp().mainloop()` | Membuat instance jendela utama `VendingMachineApp` lalu menjalankan *event loop* Tkinter agar aplikasi tetap aktif menerima klik dan input. |

---

# Lampiran — Panduan Cepat Membedakan Fungsi yang Mirip (Tanya-Jawab Presentasi)

| Pasangan Fungsi | Perbedaan Utama |
|---|---|
| `storage.py` vs `main.py` (`adjust_stock` vs `_admin_adjust_stock`, dst.) | Fungsi di `storage.py` mengurus **aturan bisnis & baca/tulis JSON**, sedangkan fungsi berawalan `_admin_` di `main.py` mengurus **antarmuka (ambil pilihan tabel, popup konfirmasi/notifikasi, refresh tampilan)** lalu memanggil `storage.py`. |
| `_admin_deposit` vs `_admin_deposit_custom` *(juga `withdraw` & `adjust_stock`)* | Versi tanpa `_custom` menerima angka langsung (tombol cepat seperti `+Rp10.000` atau `+5`); versi `_custom` membaca & memvalidasi ketikan di kotak input dulu lalu memanggil versi tanpa `_custom`. |
| `_checkout` (`main.py`) vs `process_purchase` (`storage.py`) | `_checkout` mengecek validasi awal di GUI dan mencetak popup struk; `process_purchase` melakukan validasi final ke file JSON (termasuk cek **kembalian ≤ saldo**), memotong stok, menambah saldo, dan menyimpan riwayat transaksi. |
| `load_data` vs `_load_products` vs `_get_product` | `load_data()` membaca seluruh file `data_produk.json`; `_load_products()` menyimpan daftar `["produk"]`-nya ke `self.products`; `_get_product(pid)` mencari 1 produk tertentu berdasarkan kodenya. |
| `_clear_content` vs `_clear_cart` | `_clear_content()` menghapus seluruh widget GUI saat ganti layar Pembeli ↔ Admin; `_clear_cart()` mengosongkan isi keranjang belanja pembeli. |
| `_save_product_image` vs `resolve_image_path` vs `_load_thumbnail` | `_save_product_image` menyalin foto ke folder `images/`; `resolve_image_path` mengubah path relatif ke path absolut & mengecek keberadaan file; `_load_thumbnail` mengecilkan gambar jadi `PhotoImage` Tkinter. |
