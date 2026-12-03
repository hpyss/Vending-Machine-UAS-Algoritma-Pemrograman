# Vending Machine — Project UAS Algoritma & Pemrograman

Aplikasi **Vending Machine** berbasis GUI menggunakan **Python (Tkinter)** dengan penyimpanan data menggunakan **JSON**.

## Fitur Utama

### 1. Mode Pembeli
- Menampilkan daftar produk beserta harga dan sisa stok.
- **Keranjang Belanja Multi-Item**: pembeli dapat menambahkan beberapa jenis produk dan mengatur jumlah (`+1`, `-1`, `Hapus`, `Kosongkan`).
- Validasi stok otomatis agar jumlah pembelian tidak melebihi stok yang tersedia.
- Pembayaran menggunakan input nominal atau tombol cepat (`+Rp5.000`, `+Rp10.000`, `+Rp20.000`, `Uang Pas`).
- Menghitung kembalian, menampilkan struk pembelian, dan otomatis mengurangi stok pada file JSON.

### 2. Mode Admin
- **Login & Logout Admin** untuk mengakses halaman pengelolaan stok.
- Menampilkan tabel daftar produk dan stok saat ini.
- **Tambah & Kurangi Stok** menggunakan tombol aksi cepat (`-5`, `-1`, `+1`, `+5`) atau input jumlah custom.
- Validasi agar stok tidak dapat dikurangi menjadi kurang dari `0`.

## Struktur File

- `main.py` — Antarmuka GUI Tkinter (Mode Pembeli, Dialog Login Admin, dan Mode Admin).
- `storage.py` — Modul baca/simpan JSON, verifikasi login admin, penyesuaian stok, dan proses transaksi pembelian.
- `data_produk.json` — Penyimpanan data produk, stok, dan kredensial admin.

## Cara Menjalankan

1. Pastikan Python 3 sudah terpasang (Tkinter sudah termasuk dalam instalasi standar Python di Windows).
2. Jalankan aplikasi:
   ```bash
   python main.py
   ```

## Akun Admin Default

- **Username**: `admin`
- **Password**: `123`

*(Kredensial admin dan daftar produk awal dapat diubah langsung di `data_produk.json`.)*
