# Catatan Revisi — Vending Machine UAS

## Hasil Pengecekan Logika Proyek Asli

Logika inti program **sudah benar**. Dari 26 skenario uji otomatis, 23 lulus:

| Fitur | Hasil |
|---|---|
| File JSON dibuat otomatis jika belum ada | Benar |
| Login admin (benar / salah) | Benar |
| Tambah & kurangi stok, stok tidak boleh < 0 | Benar |
| Keranjang multi-item, total = Σ(harga × qty) | Benar |
| Jumlah di keranjang tidak bisa melebihi stok | Benar |
| Uang kurang ditolak, kembalian dihitung benar | Benar |
| Stok berkurang & tersimpan setelah pembelian | Benar |
| Pembelian gagal tidak mengurangi stok sama sekali (atomik) | Benar |
| Keranjang menyesuaikan jika admin mengurangi stok | Benar |

Ada **3 kasus tepi yang gagal** (bug kecil):

1. **Input angka khusus membuat error.** `"²".isdigit()` bernilai `True`, tetapi `int("²")` memunculkan `ValueError`.
   Ini terjadi di kolom *Uang Masuk* dan di kolom *Jumlah Custom* admin, sehingga tombol tidak merespons dan error muncul di terminal.
2. **File `data_produk.json` rusak membuat program gagal dibuka** (`JSONDecodeError`).

## Daftar Revisi

| No | File | Perubahan |
|---|---|---|
| 1 | `main.py` | Fungsi baru `parse_angka()` untuk membaca angka dengan aman: hanya menerima digit 0-9, juga menerima format `10.000`, dan mengembalikan `None` jika input tidak valid. Dipakai di pembayaran, tombol uang cepat, dan input stok custom admin. |
| 2 | `storage.py` | `load_data()` memeriksa isi JSON. Jika file rusak atau strukturnya salah, file lama dicadangkan ke `data_produk.json.bak` lalu diganti data default, sehingga program tetap bisa berjalan. |
| 3 | `storage.py` | Pesan error dipisah: *jumlah tidak valid* dan *stok tidak mencukupi*. |
| 4 | `main.py` | Kartu produk menampilkan sisa stok yang masih bisa dibeli, contoh `Sisa: 3 (di keranjang: 2)`. |
| 5 | `main.py` | Login admin: muncul peringatan jika username/password kosong, dan password tidak lagi di-`strip()` (spasi tetap dihitung). |
| 6 | `main.py` | Admin: kolom *Jumlah Custom* hanya dikosongkan jika perubahan stok berhasil. |

## File Tambahan

- `test_logika.py`: tes otomatis (28 skenario, semua lulus). Jalankan dengan `python test_logika.py`. Tes memakai file JSON sementara, jadi `data_produk.json` tidak berubah.
- `flowchart_vending_machine.drawio`: flowchart dalam format XML draw.io (3 halaman).

## Cara Membuka Flowchart

1. Buka https://app.diagrams.net (atau aplikasi draw.io desktop).
2. Pilih **File → Open from → Device**, lalu pilih `flowchart_vending_machine.drawio`.
   Cara lain: **Extras → Edit Diagram**, lalu tempel isi file XML.
3. Ada 3 tab halaman di bawah:
   - **1. Alur Utama**: mulai, baca data, menu Mode Pembeli, dan perulangan aksi.
   - **2. Keranjang & Pembayaran**: 2A proses keranjang, 2B proses checkout.
   - **3. Login & Mode Admin**: validasi login dan kelola stok.

Simbol yang dipakai: oval = mulai/selesai, persegi panjang = proses, belah ketupat = keputusan,
jajar genjang = input/output (merah = pesan error), kotak bergaris ganda = sub-proses.
