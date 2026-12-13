from datetime import datetime
import json
from pathlib import Path
import shutil
from typing import Any

BASE_DIR = Path(__file__).resolve().parent
DATA_FILE = BASE_DIR / "data_produk.json"
HISTORY_FILE = BASE_DIR / "history_transaksi.json"
IMAGES_DIR = BASE_DIR / "images"
MAX_PRODUCTS, MAX_STOCK = 8, 10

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





def fmt_rp(nominal: int) -> str:
    return f"Rp{nominal:,}".replace(",", ".")

def _read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))

def _write_json(path: Path, payload: Any) -> None:
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")

def _save_product_image(product_id: str, source_path: str) -> str:
    if not source_path:
        return ""
    IMAGES_DIR.mkdir(exist_ok=True)
    dest = IMAGES_DIR / f"{product_id}{(Path(source_path).suffix or '.png').lower()}"
    if Path(source_path).resolve() != dest.resolve():
        shutil.copy2(source_path, dest)
    return f"images/{dest.name}"

def resolve_image_path(relative_path: str) -> str:
    full = BASE_DIR / relative_path if relative_path else None
    return str(full) if full and full.exists() else ""





def load_data() -> dict[str, Any]:
    if not DATA_FILE.exists():
        _write_json(DATA_FILE, DEFAULT_DATA)
        return json.loads(json.dumps(DEFAULT_DATA))
    data = _read_json(DATA_FILE)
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
    _write_json(DATA_FILE, data)

def load_history() -> list[dict[str, Any]]:
    if not HISTORY_FILE.exists():
        migrated: list[dict[str, Any]] = []
        if DATA_FILE.exists() and "transaksi" in (data := load_data()):
            migrated = data.pop("transaksi", [])
            save_data(data)
        save_history(migrated)
        return migrated
    history = _read_json(HISTORY_FILE)
    return history if isinstance(history, list) else []

def save_history(history: list[dict[str, Any]]) -> None:
    _write_json(HISTORY_FILE, history)

def verify_admin(username: str, password: str) -> bool:
    admin = load_data().get("admin", {})
    return username == admin.get("username") and password == admin.get("password")





def adjust_stock(product_id: str, delta: int) -> tuple[bool, str]:
    data = load_data()
    if not (item := next((p for p in data["produk"] if p["id"] == product_id), None)):
        return False, "Produk tidak ditemukan."
    if not 0 <= (new_stock := item["stok"] + delta) <= MAX_STOCK:
        return False, f"Stok {item['nama']} harus antara 0 dan {MAX_STOCK}."
    item["stok"] = new_stock
    save_data(data)
    return True, f"Stok {item['nama']} diperbarui menjadi {new_stock}."

def add_product(product_id: str, nama: str, harga: int, stok: int, image_source_path: str = "") -> tuple[bool, str]:
    pid, name = product_id.strip().upper(), nama.strip()
    if not pid or not name:
        return False, "Kode dan nama produk wajib diisi."
    if not all(ch.isalnum() or ch in ("-", "_") for ch in pid):
        return False, "Kode produk hanya boleh huruf, angka, '-' atau '_'."
    if harga <= 0 or not 0 <= stok <= MAX_STOCK:
        return False, f"Harga harus > 0 dan stok awal antara 0-{MAX_STOCK}."
    data = load_data()
    if len(data["produk"]) >= MAX_PRODUCTS:
        return False, f"Maksimal hanya {MAX_PRODUCTS} barang yang diperbolehkan."
    if any(p["id"].upper() == pid for p in data["produk"]):
        return False, f"Kode produk '{pid}' sudah digunakan."
    gambar = _save_product_image(pid, image_source_path) if image_source_path else ""
    data["produk"].append({"id": pid, "nama": name, "harga": harga, "stok": stok, "gambar": gambar})
    save_data(data)
    return True, f"Produk '{name}' berhasil ditambahkan."

def update_product(product_id: str, *, nama: str | None = None, harga: int | None = None, image_path: str | None = None) -> tuple[bool, str]:
    data = load_data()
    if not (item := next((p for p in data["produk"] if p["id"] == product_id), None)):
        return False, "Produk tidak ditemukan."
    if harga is not None:
        if harga <= 0:
            return False, "Harga harus lebih dari 0."
        item["harga"] = harga
        msg = f"Harga {item['nama']} diubah menjadi {fmt_rp(harga)}."
    elif nama is not None:
        if not (clean := nama.strip()):
            return False, "Nama produk tidak boleh kosong."
        item["nama"] = clean
        msg = f"Nama produk [{product_id}] diubah menjadi '{clean}'."
    elif image_path is not None:
        if image_path == "":
            if not item.get("gambar"):
                return False, f"Produk {item['nama']} belum memiliki gambar."
            if old := resolve_image_path(item["gambar"]):
                Path(old).unlink(missing_ok=True)
            item["gambar"] = ""
            msg = f"Gambar {item['nama']} berhasil dihapus."
        else:
            item["gambar"] = _save_product_image(product_id, image_path)
            msg = f"Gambar {item['nama']} berhasil diperbarui."
    else:
        return False, "Tidak ada perubahan yang diberikan."
    save_data(data)
    return True, msg

def delete_product(product_id: str) -> tuple[bool, str]:
    data = load_data()
    for idx, item in enumerate(data["produk"]):
        if item["id"] == product_id:
            removed = data["produk"].pop(idx)
            save_data(data)
            if old := resolve_image_path(removed.get("gambar", "")):
                Path(old).unlink(missing_ok=True)
            return True, f"Produk '{removed['nama']}' berhasil dihapus."
    return False, "Produk tidak ditemukan."





def deposit_balance(amount: int) -> tuple[bool, str]:
    if amount <= 0:
        return False, "Nominal deposit harus lebih dari 0."
    data = load_data()
    data["saldo"] = data.get("saldo", 0) + amount
    save_data(data)
    return True, f"Berhasil deposit saldo sebesar {fmt_rp(amount)}."

def withdraw_balance(amount: int | None = None) -> tuple[bool, str]:
    data = load_data()
    if (current := data.get("saldo", 0)) <= 0:
        return False, "Saldo vending machine masih Rp0."
    if amount is None:
        data["saldo"] = 0
        save_data(data)
        return True, f"Berhasil menarik seluruh saldo ({fmt_rp(current)})."
    if amount <= 0 or amount > current:
        return False, "Nominal penarikan tidak valid atau melebihi saldo."
    data["saldo"] = current - amount
    save_data(data)
    return True, f"Berhasil menarik saldo sebesar {fmt_rp(amount)}."





def process_purchase(cart: dict[str, int], paid: int | None = None) -> tuple[bool, str]:
    if not cart:
        return False, "Keranjang masih kosong."
    data = load_data()
    by_id = {p["id"]: p for p in data["produk"]}
    items, total = [], 0

    for pid, qty in cart.items():
        if not (item := by_id.get(pid)):
            return False, f"Produk {pid} tidak ditemukan."
        if qty <= 0 or qty > item["stok"]:
            return False, f"Stok {item['nama']} tidak mencukupi (tersedia: {item['stok']})."
        subtotal = item["harga"] * qty
        total += subtotal
        items.append({"id": pid, "nama": item["nama"], "qty": qty, "harga": item["harga"], "subtotal": subtotal})

    actual_paid = total if paid is None else paid
    if actual_paid < total:
        return False, "Uang pembayaran kurang dari total harga."
    kembalian, saldo = actual_paid - total, data.get("saldo", 0)
    if kembalian > saldo:
        return False, f"Saldo kembalian tidak cukup (kembalian: {fmt_rp(kembalian)}, tersedia: {fmt_rp(saldo)})."

    for pid, qty in cart.items():
        by_id[pid]["stok"] -= qty
    data["saldo"] = saldo + total
    save_data(data)

    history = load_history()
    history.append({
        "id": f"TRX-{len(history) + 1:04d}",
        "waktu": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "items": items, "total": total, "bayar": actual_paid, "kembalian": kembalian,
    })
    save_history(history)
    return True, "Pembelian berhasil."
