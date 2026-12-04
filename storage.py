import json
import os
from typing import Any

DATA_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data_produk.json")

DEFAULT_DATA: dict[str, Any] = {
    "admin": {"username": "admin", "password": "123"},
    "produk": [
        {"id": "A1", "nama": "Air Mineral", "harga": 3000, "stok": 10},
        {"id": "A2", "nama": "Teh Manis", "harga": 5000, "stok": 10},
        {"id": "A3", "nama": "Kopi Hitam", "harga": 8000, "stok": 8},
        {"id": "A4", "nama": "Susu Cokelat", "harga": 10000, "stok": 6},
        {"id": "B1", "nama": "Jus Jeruk", "harga": 7000, "stok": 5},
        {"id": "B2", "nama": "Minuman Soda", "harga": 6000, "stok": 7},
    ],
}


def _salin_default() -> dict[str, Any]:
    """Mengembalikan salinan baru dari DEFAULT_DATA (agar data default tidak ikut berubah)."""
    return json.loads(json.dumps(DEFAULT_DATA))


def _data_valid(data: Any) -> bool:
    """Memeriksa apakah isi JSON memiliki struktur yang dibutuhkan program."""
    if not isinstance(data, dict):
        return False
    if not isinstance(data.get("admin"), dict) or not isinstance(data.get("produk"), list):
        return False
    for item in data["produk"]:
        if not isinstance(item, dict):
            return False
        for kunci in ("id", "nama", "harga", "stok"):
            if kunci not in item:
                return False
    return True


def load_data() -> dict[str, Any]:
    """Membaca data produk dan akun admin dari file JSON.

    REVISI: jika file belum ada -> dibuat dari data default.
    Jika file rusak / strukturnya salah -> file lama dicadangkan
    (data_produk.json.bak) lalu diganti data default, sehingga program tidak crash.
    """
    if not os.path.exists(DATA_FILE):
        save_data(DEFAULT_DATA)
        return _salin_default()

    try:
        with open(DATA_FILE, "r", encoding="utf-8") as file:
            data = json.load(file)
    except (json.JSONDecodeError, UnicodeDecodeError):
        data = None

    if not _data_valid(data):
        os.replace(DATA_FILE, DATA_FILE + ".bak")
        save_data(DEFAULT_DATA)
        return _salin_default()

    return data


def save_data(data: dict[str, Any]) -> None:
    """Menyimpan data produk dan akun admin ke file JSON."""
    with open(DATA_FILE, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=2, ensure_ascii=False)


def verify_admin(username: str, password: str) -> bool:
    """Memverifikasi kredensial login admin."""
    data = load_data()
    admin = data.get("admin", {})
    return username == admin.get("username") and password == admin.get("password")


def adjust_stock(product_id: str, delta: int) -> tuple[bool, str]:
    """Mengubah stok produk berdasarkan delta (+ untuk tambah, - untuk kurang)."""
    data = load_data()
    for item in data["produk"]:
        if item["id"] == product_id:
            new_stock = item["stok"] + delta
            if new_stock < 0:
                return False, f"Stok {item['nama']} tidak boleh kurang dari 0."
            item["stok"] = new_stock
            save_data(data)
            return True, f"Stok {item['nama']} berhasil diperbarui menjadi {new_stock}."
    return False, "Produk tidak ditemukan."


def process_purchase(cart: dict[str, int]) -> tuple[bool, str]:
    """Memvalidasi stok dan mengurangi stok sesuai isi keranjang pembelian."""
    if not cart:
        return False, "Keranjang masih kosong."

    data = load_data()
    products_by_id = {item["id"]: item for item in data["produk"]}

    for product_id, qty in cart.items():
        item = products_by_id.get(product_id)
        if not item:
            return False, f"Produk {product_id} tidak ditemukan."
        if qty <= 0:
            return False, f"Jumlah {item['nama']} tidak valid."
        if qty > item["stok"]:
            return False, f"Stok {item['nama']} tidak mencukupi (tersedia: {item['stok']})."

    for product_id, qty in cart.items():
        products_by_id[product_id]["stok"] -= qty

    save_data(data)
    return True, "Pembelian berhasil."
