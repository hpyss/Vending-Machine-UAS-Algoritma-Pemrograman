from datetime import datetime
import json
import os
import shutil
from typing import Any

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE_DIR, "data_produk.json")
HISTORY_FILE = os.path.join(BASE_DIR, "history_transaksi.json")
IMAGES_DIR = os.path.join(BASE_DIR, "images")
MAX_PRODUCTS = 8
MAX_STOCK = 10

DEFAULT_DATA: dict[str, Any] = {
    "admin": {"username": "admin", "password": "123"},
    "saldo": 0,
    "produk": [
        {"id": "A1", "nama": "Air Mineral", "harga": 3000, "stok": 10, "gambar": ""},
        {"id": "A2", "nama": "Teh Manis", "harga": 5000, "stok": 10, "gambar": ""},
        {"id": "A3", "nama": "Kopi Hitam", "harga": 8000, "stok": 8, "gambar": ""},
        {"id": "A4", "nama": "Susu Cokelat", "harga": 10000, "stok": 6, "gambar": ""},
        {"id": "B1", "nama": "Jus Jeruk", "harga": 7000, "stok": 5, "gambar": ""},
        {"id": "B2", "nama": "Minuman Soda", "harga": 6000, "stok": 7, "gambar": ""},
    ],
}


def _save_product_image(product_id: str, source_path: str) -> str:
    """Menyalin file gambar ke folder images/ dan mengembalikan path relatifnya."""
    if not source_path:
        return ""
    os.makedirs(IMAGES_DIR, exist_ok=True)
    _, ext = os.path.splitext(source_path)
    ext = ext.lower() if ext else ".png"
    filename = f"{product_id}{ext}"
    dest_path = os.path.join(IMAGES_DIR, filename)
    if os.path.abspath(source_path) != os.path.abspath(dest_path):
        shutil.copy2(source_path, dest_path)
    return os.path.join("images", filename).replace("\\", "/")


def resolve_image_path(relative_path: str) -> str:
    """Mengubah path gambar relatif menjadi path absolut jika file tersedia."""
    if not relative_path:
        return ""
    full_path = os.path.join(BASE_DIR, relative_path)
    return full_path if os.path.exists(full_path) else ""


def load_data() -> dict[str, Any]:
    """Membaca data produk, saldo, dan akun admin dari file JSON."""
    if not os.path.exists(DATA_FILE):
        save_data(DEFAULT_DATA)
        return json.loads(json.dumps(DEFAULT_DATA))

    with open(DATA_FILE, "r", encoding="utf-8") as file:
        data = json.load(file)

    data.setdefault("admin", {"username": "admin", "password": "123"})
    data.setdefault("saldo", 0)
    data.setdefault("produk", [])
    changed = False
    for item in data["produk"]:
        item.setdefault("gambar", "")
        if item.get("stok", 0) > MAX_STOCK:
            item["stok"] = MAX_STOCK
            changed = True
    if changed:
        save_data(data)
    return data


def save_data(data: dict[str, Any]) -> None:
    """Menyimpan data produk, saldo, dan admin ke file JSON."""
    with open(DATA_FILE, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=2, ensure_ascii=False)


def load_history() -> list[dict[str, Any]]:
    """Membaca data history transaksi dari file JSON terpisah."""
    if not os.path.exists(HISTORY_FILE):
        migrated: list[dict[str, Any]] = []
        if os.path.exists(DATA_FILE):
            data = load_data()
            if "transaksi" in data:
                migrated = data.pop("transaksi", [])
                save_data(data)
        save_history(migrated)
        return migrated

    with open(HISTORY_FILE, "r", encoding="utf-8") as file:
        history = json.load(file)
    return history if isinstance(history, list) else []


def save_history(history: list[dict[str, Any]]) -> None:
    """Menyimpan data history transaksi ke file JSON terpisah."""
    with open(HISTORY_FILE, "w", encoding="utf-8") as file:
        json.dump(history, file, indent=2, ensure_ascii=False)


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
            if new_stock > MAX_STOCK:
                return False, f"Stok {item['nama']} tidak boleh lebih dari {MAX_STOCK}."
            item["stok"] = new_stock
            save_data(data)
            return True, f"Stok {item['nama']} berhasil diperbarui menjadi {new_stock}."
    return False, "Produk tidak ditemukan."


def add_product(
    product_id: str, nama: str, harga: int, stok: int, image_source_path: str = ""
) -> tuple[bool, str]:
    """Menambahkan produk baru ke dalam data JSON."""
    pid = product_id.strip().upper()
    name = nama.strip()
    if not pid or not name:
        return False, "Kode dan nama produk wajib diisi."
    if not all(ch.isalnum() or ch in ("-", "_") for ch in pid):
        return False, "Kode produk hanya boleh berisi huruf, angka, '-' atau '_'."
    if harga <= 0:
        return False, "Harga harus lebih dari 0."
    if stok < 0:
        return False, "Stok awal tidak boleh kurang dari 0."
    if stok > MAX_STOCK:
        return False, f"Stok awal maksimal {MAX_STOCK}."

    data = load_data()
    if len(data["produk"]) >= MAX_PRODUCTS:
        return False, f"Maksimal hanya {MAX_PRODUCTS} barang yang diperbolehkan."
    if any(item["id"].upper() == pid for item in data["produk"]):
        return False, f"Kode produk '{pid}' sudah digunakan."

    gambar = _save_product_image(pid, image_source_path) if image_source_path else ""
    data["produk"].append(
        {"id": pid, "nama": name, "harga": harga, "stok": stok, "gambar": gambar}
    )
    save_data(data)
    return True, f"Produk '{name}' berhasil ditambahkan."


def update_price(product_id: str, new_price: int) -> tuple[bool, str]:
    """Memperbarui harga produk berdasarkan kode produk."""
    if new_price <= 0:
        return False, "Harga harus lebih dari 0."
    data = load_data()
    for item in data["produk"]:
        if item["id"] == product_id:
            item["harga"] = new_price
            save_data(data)
            return True, f"Harga {item['nama']} berhasil diubah menjadi Rp{new_price:,}.".replace(",", ".")
    return False, "Produk tidak ditemukan."


def update_product_name(product_id: str, new_name: str) -> tuple[bool, str]:
    """Memperbarui nama produk berdasarkan kode produk."""
    name = new_name.strip()
    if not name:
        return False, "Nama produk tidak boleh kosong."
    data = load_data()
    for item in data["produk"]:
        if item["id"] == product_id:
            item["nama"] = name
            save_data(data)
            return True, f"Nama produk [{product_id}] berhasil diubah menjadi '{name}'."
    return False, "Produk tidak ditemukan."


def update_product_image(product_id: str, image_source_path: str) -> tuple[bool, str]:
    """Menambah atau mengganti gambar produk."""
    data = load_data()
    for item in data["produk"]:
        if item["id"] == product_id:
            item["gambar"] = _save_product_image(product_id, image_source_path)
            save_data(data)
            return True, f"Gambar {item['nama']} berhasil diperbarui."
    return False, "Produk tidak ditemukan."


def remove_product_image(product_id: str) -> tuple[bool, str]:
    """Menghapus gambar produk dari data JSON dan folder images/."""
    data = load_data()
    for item in data["produk"]:
        if item["id"] == product_id:
            old_path = resolve_image_path(item.get("gambar", ""))
            if not item.get("gambar"):
                return False, f"Produk {item['nama']} belum memiliki gambar."
            item["gambar"] = ""
            save_data(data)
            if old_path and os.path.exists(old_path):
                os.remove(old_path)
            return True, f"Gambar {item['nama']} berhasil dihapus."
    return False, "Produk tidak ditemukan."


def delete_product(product_id: str) -> tuple[bool, str]:
    """Menghapus produk beserta file gambarnya jika ada."""
    data = load_data()
    for idx, item in enumerate(data["produk"]):
        if item["id"] == product_id:
            removed = data["produk"].pop(idx)
            old_path = resolve_image_path(removed.get("gambar", ""))
            save_data(data)
            if old_path and os.path.exists(old_path):
                os.remove(old_path)
            return True, f"Produk '{removed['nama']}' berhasil dihapus."
    return False, "Produk tidak ditemukan."


def deposit_balance(amount: int) -> tuple[bool, str]:
    """Menambahkan saldo (deposit) ke vending machine oleh admin."""
    if amount <= 0:
        return False, "Nominal deposit harus lebih dari 0."
    data = load_data()
    data["saldo"] = data.get("saldo", 0) + amount
    save_data(data)
    return True, f"Berhasil deposit saldo sebesar Rp{amount:,}.".replace(",", ".")


def withdraw_balance(amount: int | None = None) -> tuple[bool, str]:
    """Menarik saldo vending machine (seluruhnya jika amount None)."""
    data = load_data()
    current = data.get("saldo", 0)
    if current <= 0:
        return False, "Saldo vending machine masih Rp0."

    if amount is None:
        data["saldo"] = 0
        save_data(data)
        return True, f"Berhasil menarik seluruh saldo (Rp{current:,}).".replace(",", ".")

    if amount <= 0:
        return False, "Nominal penarikan harus lebih dari 0."
    if amount > current:
        return False, "Nominal penarikan melebihi saldo yang tersedia."

    data["saldo"] = current - amount
    save_data(data)
    return True, f"Berhasil menarik saldo sebesar Rp{amount:,}.".replace(",", ".")


def process_purchase(cart: dict[str, int], paid: int | None = None) -> tuple[bool, str]:
    """Memvalidasi stok, mengurangi stok, menambah saldo, dan mencatat history transaksi."""
    if not cart:
        return False, "Keranjang masih kosong."

    data = load_data()
    products_by_id = {item["id"]: item for item in data["produk"]}
    purchased_items: list[dict[str, Any]] = []
    total = 0

    for product_id, qty in cart.items():
        item = products_by_id.get(product_id)
        if not item:
            return False, f"Produk {product_id} tidak ditemukan."
        if qty <= 0 or qty > item["stok"]:
            return False, f"Stok {item['nama']} tidak mencukupi (tersedia: {item['stok']})."
        subtotal = item["harga"] * qty
        total += subtotal
        purchased_items.append(
            {
                "id": item["id"],
                "nama": item["nama"],
                "qty": qty,
                "harga": item["harga"],
                "subtotal": subtotal,
            }
        )

    actual_paid = total if paid is None else paid
    if actual_paid < total:
        return False, "Uang pembayaran kurang dari total harga."

    kembalian = actual_paid - total
    saldo_sekarang = data.get("saldo", 0)
    if kembalian > saldo_sekarang:
        saldo_fmt = f"Rp{saldo_sekarang:,}".replace(",", ".")
        kembalian_fmt = f"Rp{kembalian:,}".replace(",", ".")
        return (
            False,
            f"Saldo kembalian mesin tidak mencukupi (kembalian: {kembalian_fmt}, "
            f"tersedia: {saldo_fmt}). Silakan gunakan Uang Pas atau nominal lebih kecil.",
        )

    for product_id, qty in cart.items():
        products_by_id[product_id]["stok"] -= qty

    data["saldo"] = data.get("saldo", 0) + total
    save_data(data)

    history = load_history()
    history.append(
        {
            "id": f"TRX-{len(history) + 1:04d}",
            "waktu": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "items": purchased_items,
            "total": total,
            "bayar": actual_paid,
            "kembalian": kembalian,
        }
    )
    save_history(history)
    return True, "Pembelian berhasil."
