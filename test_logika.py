"""Tes otomatis logika Vending Machine (storage + GUI disimulasikan tanpa klik).

Jalankan:  python test_logika.py
Data asli (data_produk.json) TIDAK diubah; tes memakai file JSON sementara.
"""
import json
import os
import shutil
import sys
import tempfile

PROJECT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, PROJECT)

import storage  # noqa: E402
import main  # noqa: E402

tmpdir = tempfile.mkdtemp()
storage.DATA_FILE = os.path.join(tmpdir, "data_produk.json")

msgs = []
for name in ("showinfo", "showwarning", "showerror"):
    setattr(main.messagebox, name, lambda title, text, _n=name, **kw: msgs.append((_n, title, text)))

results = []


def check(label, cond, detail=""):
    results.append((label, bool(cond), detail))


def reset():
    if os.path.exists(storage.DATA_FILE):
        os.remove(storage.DATA_FILE)
    msgs.clear()


def stok(pid):
    return {p["id"]: p["stok"] for p in storage.load_data()["produk"]}[pid]


# ---------- storage ----------
reset()
d = storage.load_data()
check("File JSON dibuat otomatis jika belum ada", os.path.exists(storage.DATA_FILE))
check("Login admin benar", storage.verify_admin("admin", "123"))
check("Login admin salah ditolak", not storage.verify_admin("admin", "salah"))
ok, _ = storage.adjust_stock("A1", 5)
check("Tambah stok +5", ok and stok("A1") == 15)
ok, _ = storage.adjust_stock("A1", -100)
check("Kurangi stok di bawah 0 ditolak", not ok and stok("A1") == 15)
ok, _ = storage.adjust_stock("ZZ", 1)
check("Produk tidak dikenal ditolak", not ok)
ok, _ = storage.process_purchase({})
check("Pembelian keranjang kosong ditolak", not ok)
ok, _ = storage.process_purchase({"A1": 2, "B1": 5})
check("Pembelian multi-item mengurangi stok", ok and stok("A1") == 13 and stok("B1") == 0)
ok, _ = storage.process_purchase({"A1": 1, "B1": 1})
check("Pembelian melebihi stok ditolak & atomik (A1 tidak berkurang)", not ok and stok("A1") == 13)

# ---------- GUI ----------
reset()
app = main.VendingMachineApp()
app.withdraw()
app._add_to_cart("A1"); app._add_to_cart("A1"); app._add_to_cart("A2")
check("Total keranjang 2xA1 + 1xA2 = 11000", app._calculate_total() == 11000, app._calculate_total())

app.payment_entry.insert(0, "5000"); msgs.clear(); app._checkout()
check("Uang kurang ditolak", msgs and msgs[-1][1] == "Uang Kurang" and stok("A1") == 10)

app.payment_entry.delete(0, "end"); app._add_payment(10000); app._add_payment(5000)
check("Tombol cepat menjumlah uang (15000)", app.payment_entry.get() == "15000")
msgs.clear(); app._checkout()
check("Checkout berhasil + kembalian 4000", msgs and "Kembalian : Rp4.000" in msgs[-1][2], msgs[-1:] )
check("Stok berkurang setelah checkout", stok("A1") == 8 and stok("A2") == 9)
check("Keranjang dikosongkan setelah checkout", app.cart == {})

# Batas stok di keranjang
for _ in range(10):
    app._add_to_cart("B1")
check("Keranjang tidak melebihi stok B1 (5)", app.cart.get("B1") == 5, app.cart)
app._clear_cart()

# Input pembayaran aneh
app._add_to_cart("A1")
for bad in ("abc", "-5000", "", "12a"):
    app.payment_entry.delete(0, "end"); app.payment_entry.insert(0, bad); msgs.clear()
    try:
        app._checkout()
        check(f"Input bayar '{bad}' ditolak dengan pesan", msgs and msgs[-1][0] == "showerror")
    except Exception as e:  # noqa: BLE001
        check(f"Input bayar '{bad}' ditolak dengan pesan", False, repr(e))
app.payment_entry.delete(0, "end"); app.payment_entry.insert(0, "²"); msgs.clear()
try:
    app._checkout()
    check("Input bayar superscript '²' tidak membuat crash", True)
except Exception as e:  # noqa: BLE001
    check("Input bayar superscript '²' tidak membuat crash", False, repr(e))
app._clear_cart()
if hasattr(main, "parse_angka"):
    check("parse_angka('10.000') = 10000", main.parse_angka("10.000") == 10000)
    check("parse_angka tolak '-5', '²', '1,5'", all(main.parse_angka(x) is None for x in ("-5", "²", "1,5")))

# Admin
app._on_admin_login()
app.admin_tree.selection_set("A3"); app._on_admin_select()
app._admin_adjust_stock(5)
check("Admin +5 stok A3", stok("A3") == 13)
app.stock_amount_entry.insert(0, "100"); msgs.clear(); app._admin_adjust_custom(-1)
check("Admin kurangi custom melebihi stok ditolak", stok("A3") == 13 and msgs)
app.stock_amount_entry.delete(0, "end"); app.stock_amount_entry.insert(0, "²")
try:
    app._admin_adjust_custom(1)
    check("Admin input superscript tidak membuat crash", True)
except Exception as e:  # noqa: BLE001
    check("Admin input superscript tidak membuat crash", False, repr(e))

# Keranjang tetap ada saat admin mengubah stok jadi lebih kecil
app._handle_auth_action()  # logout
app._add_to_cart("A4"); app._add_to_cart("A4"); app._add_to_cart("A4")
app._on_admin_login()
app.admin_tree.selection_set("A4"); app._admin_adjust_stock(-5)  # A4: 6 -> 1
app._handle_auth_action()
check("Keranjang disesuaikan setelah stok dikurangi admin", app.cart.get("A4") == 1, app.cart)
app.destroy()

# JSON rusak
with open(storage.DATA_FILE, "w") as f:
    f.write("{rusak")
try:
    d = storage.load_data()
    check("File JSON rusak ditangani", len(d["produk"]) == 6 and os.path.exists(storage.DATA_FILE + ".bak"))
except Exception as e:  # noqa: BLE001
    check("File JSON rusak ditangani", False, type(e).__name__)

shutil.rmtree(tmpdir)
fail = 0
for label, ok, detail in results:
    print(("LULUS " if ok else "GAGAL ") + label + (f"  -> {detail}" if not ok and detail != "" else ""))
    fail += not ok
print(f"\n{len(results) - fail}/{len(results)} lulus")
