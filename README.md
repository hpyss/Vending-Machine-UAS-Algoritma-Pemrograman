# Vending Machine — Project UAS Algoritma & Pemrograman

Aplikasi **Vending Machine** berbasis GUI menggunakan **Python (Tkinter)** dengan penyimpanan data menggunakan **JSON**.

## Fitur Utama

### 1. Mode Pembeli
- Menampilkan daftar produk lengkap dengan **gambar thumbnail**, harga, dan sisa stok.
- **Pencarian Produk**: mencari barang secara langsung berdasarkan nama atau kode produk.
- **Keranjang Belanja Multi-Item**: menambahkan beberapa jenis produk dan mengatur jumlah (`+1`, `-1`, `Hapus`, `Kosongkan`) dengan validasi stok otomatis.
- **Info Ketersediaan Kembalian**: menampilkan informasi maksimal kembalian yang dapat dilayani mesin sesuai saldo saat ini.
- Pembayaran menggunakan input nominal atau tombol cepat (`+Rp5.000`, `+Rp10.000`, `+Rp20.000`, `Uang Pas`), validasi `kembalian <= saldo`, mencetak struk pembelian, mengurangi stok, menambah saldo mesin, dan mencatat transaksi.

### 2. Mode Admin
- **Login & Logout Admin** untuk mengakses panel pengelolaan.
- **Saldo Vending Machine**:
  - **Deposit Saldo** (input custom atau nominal cepat `+Rp10.000`, `+Rp50.000`, `+Rp100.000`).
  - **Opsi Tarik Saldo** (tarik cepat `Rp10.000`, `Rp20.000`, `Rp50.000`, `Rp100.000`, `Tarik Semua`, atau `Tarik Custom`).
- **Kelola Produk & Stok** (maksimal **8 barang**, stok maksimal **10** per barang):
  - **Tambah Barang** dan **Hapus Barang**.
  - **Tambah / Ganti Gambar** dan **Hapus Gambar** produk (disimpan di folder `images/`).
  - **Tambah / Kurangi Stok** (aksi cepat `-5`, `-1`, `+1`, `+5` atau jumlah custom) dengan validasi stok `0` sampai `10`.
  - **Update Nama** dan **Update Harga** barang.
- **History Transaksi**: melihat seluruh riwayat transaksi pembelian lengkap dengan detail item yang dibeli.

## Struktur File

- `main.py` — Antarmuka GUI Tkinter (Mode Pembeli, Dialog Login Admin, dan Mode Admin).
- `storage.py` — Modul baca/simpan JSON, autentikasi admin, manajemen produk, stok, gambar, saldo, dan history transaksi.
- `data_produk.json` — Database JSON untuk data produk, saldo mesin, dan kredensial admin.
- `history_transaksi.json` — Database JSON terpisah khusus untuk menyimpan riwayat transaksi pembelian.
- `images/` — Folder penyimpanan gambar produk.

## Cara Menjalankan

1. Pastikan Python 3 dan library **Pillow** (`pip install pillow`) sudah terpasang.
2. Jalankan aplikasi:
   ```bash
   python main.py
   ```

## Akun Admin Default

- **Username**: `admin`
- **Password**: `123`

*(Kredensial admin dan daftar produk dapat disesuaikan di `data_produk.json` atau melalui Mode Admin.)*
