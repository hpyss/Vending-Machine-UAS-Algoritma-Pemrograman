import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from typing import Any

import storage
from storage import fmt_rp

try:
    from PIL import Image, ImageTk
    HAS_PIL = True
except ImportError:
    HAS_PIL = False

IMG_TYPES = [("Image Files", "*.png *.jpg *.jpeg *.gif *.webp")]

def _pack(w: tk.Widget, **kw) -> Any:
    w.pack(**kw)
    return w

def _grid(w: tk.Widget, **kw) -> Any:
    w.grid(**kw)
    return w





class VendingMachineApp(tk.Tk):

    def __init__(self) -> None:
        super().__init__()
        self.title("Vending Machine")
        self.geometry("980x640")
        self.minsize(860, 560)
        self.is_admin, self.cart, self.products, self._image_refs = False, {}, [], []

        header = _pack(ttk.Frame(self, padding=(14, 10)), fill=tk.X)
        _pack(ttk.Label(header, text="VENDING MACHINE", font=("Segoe UI", 15, "bold")), side=tk.LEFT)
        self.auth_button = _pack(ttk.Button(header, text="Login Admin", command=self._handle_auth), side=tk.RIGHT)
        self.mode_label = _pack(ttk.Label(header, text="Mode: Pembeli", font=("Segoe UI", 10)), side=tk.RIGHT, padx=(0, 12))
        _pack(ttk.Separator(self, orient=tk.HORIZONTAL), fill=tk.X)
        self.content_frame = _pack(ttk.Frame(self, padding=12), fill=tk.BOTH, expand=True)
        self.show_buyer_view()

    def _handle_auth(self) -> None:
        if self.is_admin:
            self.is_admin = False
            self.show_buyer_view()
        else:
            self._open_login_dialog()

    def _clear_content(self) -> None:
        self._image_refs.clear()
        for w in self.content_frame.winfo_children():
            w.destroy()

    def _load_products(self) -> None:
        self.products = storage.load_data()["produk"]

    def _get_product(self, pid: str) -> dict[str, Any] | None:
        return next((p for p in self.products if p["id"] == pid), None)

    def _load_thumbnail(self, rel_path: str, size: tuple[int, int] = (64, 64)) -> Any | None:
        if not (full_path := storage.resolve_image_path(rel_path)):
            return None
        try:
            if HAS_PIL:
                with Image.open(full_path) as img:
                    thumb = img.copy()
                thumb.thumbnail(size)
                photo = ImageTk.PhotoImage(thumb)
            else:
                photo = tk.PhotoImage(file=full_path)
            self._image_refs.append(photo)
            return photo
        except Exception:
            return None



    def _make_modal(self, title: str, geometry: str) -> tuple[tk.Toplevel, ttk.Frame]:
        win = tk.Toplevel(self)
        win.title(title)
        win.geometry(geometry)
        win.resizable(False, False)
        win.transient(self)
        win.grab_set()
        return win, _pack(ttk.Frame(win, padding=16), fill=tk.BOTH, expand=True)

    def _make_tree(self, parent: ttk.Frame, cols: list[tuple[str, str, int, str]], height: int = 10, grid_row: int | None = None) -> ttk.Treeview:
        tree = ttk.Treeview(parent, columns=[c[0] for c in cols], show="headings", height=height)
        for key, heading, width, anchor in cols:
            tree.heading(key, text=heading)
            tree.column(key, width=width, anchor=anchor)
        if grid_row is not None:
            sb = ttk.Scrollbar(parent, orient=tk.VERTICAL, command=tree.yview)
            tree.configure(yscrollcommand=sb.set)
            tree.grid(row=grid_row, column=0, sticky="nsew")
            sb.grid(row=grid_row, column=1, sticky="ns")
        return tree

    def _entry_row(self, parent: ttk.Frame, label: str, width: int, buttons: list[tuple[str, Any]], pady: tuple[int, int] = (0, 6)) -> tuple[ttk.Frame, ttk.Entry, list[ttk.Button]]:
        row = _pack(ttk.Frame(parent), fill=tk.X, pady=pady)
        _pack(ttk.Label(row, text=label), side=tk.LEFT, padx=(0, 8))
        entry = _pack(ttk.Entry(row, width=width), side=tk.LEFT, padx=(0, 6))
        btns = [_pack(ttk.Button(row, text=t, command=c), side=tk.LEFT, padx=(0, 4)) for t, c in buttons]
        return row, entry, btns

    def _selected_id(self, tree: ttk.Treeview, warn_msg: str = "Pilih produk pada tabel terlebih dahulu.") -> str | None:
        if not (sel := tree.selection()):
            messagebox.showinfo("Info", warn_msg)
            return None
        return sel[0]

    def _parse_pos_int(self, entry: ttk.Entry, err_msg: str) -> int | None:
        raw = entry.get().strip()
        if not raw.isdigit() or int(raw) <= 0:
            messagebox.showerror("Input Tidak Valid", err_msg)
            return None
        return int(raw)

    def _notify(self, ok: bool, msg: str, warn_on_fail: bool = False) -> None:
        (messagebox.showinfo if ok else (messagebox.showwarning if warn_on_fail else messagebox.showerror))("Berhasil" if ok else "Gagal", msg)





    def _open_login_dialog(self) -> None:
        win, frame = self._make_modal("Login Admin", "320x200")
        _pack(ttk.Label(frame, text="Masuk sebagai Admin", font=("Segoe UI", 12, "bold")), pady=(0, 12))
        _pack(ttk.Label(frame, text="Username:"), anchor=tk.W)
        user_e = _pack(ttk.Entry(frame), fill=tk.X, pady=(2, 8))
        user_e.focus()
        _pack(ttk.Label(frame, text="Password:"), anchor=tk.W)
        pass_e = _pack(ttk.Entry(frame, show="*"), fill=tk.X, pady=(2, 12))

        def submit(_e=None) -> None:
            if storage.verify_admin(user_e.get().strip(), pass_e.get().strip()):
                win.destroy()
                self.is_admin = True
                self.show_admin_view()
            else:
                messagebox.showerror("Login Gagal", "Username atau password admin salah.", parent=win)

        btns = _pack(ttk.Frame(frame), fill=tk.X)
        _pack(ttk.Button(btns, text="Batal", command=win.destroy), side=tk.RIGHT, padx=(6, 0))
        _pack(ttk.Button(btns, text="Login", command=submit), side=tk.RIGHT)
        win.bind("<Return>", submit)

    def _open_add_product_dialog(self) -> None:
        if len(self.products) >= storage.MAX_PRODUCTS:
            messagebox.showwarning("Batas Maksimal", f"Maksimal hanya {storage.MAX_PRODUCTS} barang.")
            return
        win, frame = self._make_modal("Tambah Barang Baru", "360x340")
        _pack(ttk.Label(frame, text="Tambah Barang Baru", font=("Segoe UI", 12, "bold")), pady=(0, 10))
        entries = {}
        for k, lbl in (("id", "Kode Barang (contoh: B3):"), ("nama", "Nama Barang:"), ("harga", "Harga (Rp):"), ("stok", "Stok Awal:")):
            _pack(ttk.Label(frame, text=lbl), anchor=tk.W)
            entries[k] = _pack(ttk.Entry(frame), fill=tk.X, pady=(2, 6))
        entries["id"].focus()

        img_path = [""]
        img_row = _pack(ttk.Frame(frame), fill=tk.X, pady=(6, 12))
        img_lbl = ttk.Label(img_row, text="Belum ada gambar", foreground="gray")

        def pick_img() -> None:
            if path := filedialog.askopenfilename(parent=win, title="Pilih Gambar Produk", filetypes=IMG_TYPES):
                img_path[0] = path
                img_lbl.config(text=path.replace("\\", "/").split("/")[-1], foreground="black")

        _pack(ttk.Button(img_row, text="Pilih Gambar...", command=pick_img), side=tk.LEFT)
        _pack(img_lbl, side=tk.LEFT, padx=(8, 0))

        def submit() -> None:
            rp, rs = entries["harga"].get().strip(), entries["stok"].get().strip()
            if not rp.isdigit() or not rs.isdigit():
                messagebox.showerror("Input Tidak Valid", "Harga dan stok harus angka bulat >= 0.", parent=win)
                return
            pid = entries["id"].get().strip()
            ok, msg = storage.add_product(pid, entries["nama"].get().strip(), int(rp), int(rs), img_path[0])
            if not ok:
                messagebox.showerror("Gagal", msg, parent=win)
                return
            win.destroy()
            self._refresh_admin_table(select_id=pid.upper())

        btns = _pack(ttk.Frame(frame), fill=tk.X)
        _pack(ttk.Button(btns, text="Batal", command=win.destroy), side=tk.RIGHT, padx=(6, 0))
        _pack(ttk.Button(btns, text="Simpan", command=submit), side=tk.RIGHT)





    def show_buyer_view(self) -> None:
        self._clear_content()
        self._load_products()
        self.mode_label.config(text="Mode: Pembeli")
        self.auth_button.config(text="Login Admin")
        self.content_frame.columnconfigure(0, weight=3)
        self.content_frame.columnconfigure(1, weight=2)
        self.content_frame.rowconfigure(0, weight=1)

        left = _grid(ttk.LabelFrame(self.content_frame, text="Pilih Produk", padding=8), row=0, column=0, sticky="nsew", padx=(0, 10))
        left.rowconfigure(1, weight=1)
        left.columnconfigure(0, weight=1)

        s_row = _grid(ttk.Frame(left), row=0, column=0, columnspan=2, sticky="ew", pady=(0, 6))
        _pack(ttk.Label(s_row, text="Cari:"), side=tk.LEFT, padx=(0, 6))
        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", lambda *_: self._render_product_cards())
        _pack(ttk.Entry(s_row, textvariable=self.search_var), side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 6))
        _pack(ttk.Button(s_row, text="Reset", command=lambda: self.search_var.set("")), side=tk.LEFT)

        canvas = _grid(tk.Canvas(left, highlightthickness=0), row=1, column=0, sticky="nsew")
        sb = _grid(ttk.Scrollbar(left, orient=tk.VERTICAL, command=canvas.yview), row=1, column=1, sticky="ns")
        self.products_grid = ttk.Frame(canvas)
        self.products_grid.bind("<Configure>", lambda _: canvas.configure(scrollregion=canvas.bbox("all")))
        win_id = canvas.create_window((0, 0), window=self.products_grid, anchor="nw")
        canvas.bind("<Configure>", lambda e: canvas.itemconfigure(win_id, width=e.width))
        canvas.configure(yscrollcommand=sb.set)

        right = _grid(ttk.LabelFrame(self.content_frame, text="Keranjang Belanja", padding=10), row=0, column=1, sticky="nsew")
        right.rowconfigure(0, weight=1)
        right.columnconfigure(0, weight=1)
        self.cart_tree = _grid(self._make_tree(right, [("nama", "Produk", 140, tk.W), ("qty", "Qty", 45, tk.CENTER), ("subtotal", "Subtotal", 95, tk.E)]), row=0, column=0, sticky="nsew")

        c_btns = _grid(ttk.Frame(right), row=1, column=0, sticky="ew", pady=(8, 10))
        _pack(ttk.Button(c_btns, text="+1", width=5, command=lambda: self._update_cart_qty(1)), side=tk.LEFT, padx=(0, 4))
        _pack(ttk.Button(c_btns, text="-1", width=5, command=lambda: self._update_cart_qty(-1)), side=tk.LEFT, padx=(0, 4))
        _pack(ttk.Button(c_btns, text="Hapus", command=self._remove_selected_cart_item), side=tk.LEFT, padx=(0, 4))
        _pack(ttk.Button(c_btns, text="Kosongkan", command=self._clear_cart), side=tk.RIGHT)

        self.total_label = _grid(ttk.Label(right, text="Total: Rp0", font=("Segoe UI", 12, "bold")), row=2, column=0, sticky="w", pady=(0, 8))
        pay = _grid(ttk.Frame(right), row=3, column=0, sticky="ew")
        self.buyer_change_info_label = _pack(ttk.Label(pay, text="", font=("Segoe UI", 9), foreground="#444444"), anchor=tk.W, pady=(0, 4))
        _pack(ttk.Label(pay, text="Uang Masuk (Rp):"), anchor=tk.W)
        self.payment_entry = _pack(ttk.Entry(pay), fill=tk.X, pady=(2, 6))

        cash = _pack(ttk.Frame(pay), fill=tk.X, pady=(0, 8))
        for nom in (5000, 10000, 20000):
            _pack(ttk.Button(cash, text=f"+{fmt_rp(nom)}", command=lambda n=nom: self._add_payment(n)), side=tk.LEFT, expand=True, fill=tk.X, padx=(0, 4))
        _pack(ttk.Button(cash, text="Uang Pas", command=self._set_exact_payment), side=tk.LEFT, expand=True, fill=tk.X)
        _pack(ttk.Button(pay, text="Bayar Sekarang", command=self._checkout), fill=tk.X, ipady=4)

        self._refresh_buyer_ui()
        self._refresh_buyer_change_info()

    def _refresh_buyer_ui(self) -> None:
        self._render_product_cards()
        self._refresh_cart_view()

    def _refresh_buyer_change_info(self) -> None:
        saldo = storage.load_data().get("saldo", 0)
        self.buyer_change_info_label.config(text="Info: Mesin hanya menerima Uang Pas (kembalian tersedia: Rp0)." if saldo <= 0 else f"Info: Maks. kembalian tersedia {fmt_rp(saldo)}.")

    def _render_product_cards(self) -> None:
        self._image_refs.clear()
        for w in self.products_grid.winfo_children():
            w.destroy()
        q = self.search_var.get().strip().lower() if hasattr(self, "search_var") else ""
        filtered = [p for p in self.products if not q or q in p["id"].lower() or q in p["nama"].lower()]
        if not filtered:
            ttk.Label(self.products_grid, text="Produk tidak ditemukan.", font=("Segoe UI", 10)).grid(row=0, column=0, columnspan=2, pady=24)
            return
        for c in range(2):
            self.products_grid.columnconfigure(c, weight=1)
        for idx, item in enumerate(filtered):
            r, c = divmod(idx, 2)
            card = _grid(ttk.Frame(self.products_grid, padding=10, relief=tk.GROOVE, borderwidth=1), row=r, column=c, sticky="nsew", padx=5, pady=5)
            top = _pack(ttk.Frame(card), fill=tk.X, pady=(0, 6))
            if thumb := self._load_thumbnail(item.get("gambar", "")):
                _pack(ttk.Label(top, image=thumb), side=tk.LEFT, padx=(0, 10))
            info = _pack(ttk.Frame(top), side=tk.LEFT, fill=tk.BOTH, expand=True)
            _pack(ttk.Label(info, text=f"[{item['id']}] {item['nama']}", font=("Segoe UI", 10, "bold")), anchor=tk.W)
            _pack(ttk.Label(info, text=fmt_rp(item["harga"])), anchor=tk.W, pady=2)
            _pack(ttk.Label(info, text=f"Stok: {item['stok']}" if item["stok"] > 0 else "STOK HABIS"), anchor=tk.W)
            state = tk.NORMAL if item["stok"] - self.cart.get(item["id"], 0) > 0 else tk.DISABLED
            _pack(ttk.Button(card, text="+ Keranjang", state=state, command=lambda pid=item["id"]: self._add_to_cart(pid)), fill=tk.X)



    def _add_to_cart(self, pid: str) -> None:
        if not (item := self._get_product(pid)):
            return
        if self.cart.get(pid, 0) >= item["stok"]:
            messagebox.showwarning("Stok Terbatas", f"Stok {item['nama']} sudah maksimal di keranjang.")
            return
        self.cart[pid] = self.cart.get(pid, 0) + 1
        self._refresh_buyer_ui()

    def _update_cart_qty(self, delta: int) -> None:
        pid = self._selected_id(self.cart_tree, "Pilih item di keranjang terlebih dahulu.")
        if not pid or not (item := self._get_product(pid)):
            return
        if (new_qty := self.cart.get(pid, 0) + delta) <= 0:
            self.cart.pop(pid, None)
        elif new_qty > item["stok"]:
            messagebox.showwarning("Stok Terbatas", f"Stok {item['nama']} hanya tersisa {item['stok']}.")
            return
        else:
            self.cart[pid] = new_qty
        self._refresh_buyer_ui()
        if pid in self.cart:
            self.cart_tree.selection_set(pid)

    def _remove_selected_cart_item(self) -> None:
        if pid := self._selected_id(self.cart_tree, "Pilih item yang ingin dihapus."):
            self.cart.pop(pid, None)
            self._refresh_buyer_ui()

    def _clear_cart(self) -> None:
        self.cart.clear()
        self._refresh_buyer_ui()

    def _calculate_total(self) -> int:
        return sum(p["harga"] * qty for pid, qty in self.cart.items() if (p := self._get_product(pid)))

    def _refresh_cart_view(self) -> None:
        self.cart_tree.delete(*self.cart_tree.get_children())
        for pid, qty in list(self.cart.items()):
            item = self._get_product(pid)
            if not item or item["stok"] <= 0:
                self.cart.pop(pid, None)
                continue
            qty = min(qty, item["stok"])
            self.cart[pid] = qty
            self.cart_tree.insert("", tk.END, iid=pid, values=(item["nama"], qty, fmt_rp(item["harga"] * qty)))
        self.total_label.config(text=f"Total: {fmt_rp(self._calculate_total())}")



    def _add_payment(self, nominal: int) -> None:
        raw = self.payment_entry.get().strip()
        self.payment_entry.delete(0, tk.END)
        self.payment_entry.insert(0, str((int(raw) if raw.isdigit() else 0) + nominal))

    def _set_exact_payment(self) -> None:
        self.payment_entry.delete(0, tk.END)
        self.payment_entry.insert(0, str(self._calculate_total()))

    def _checkout(self) -> None:
        if not self.cart:
            messagebox.showwarning("Keranjang Kosong", "Tambahkan produk terlebih dahulu.")
            return
        if (paid := self._parse_pos_int(self.payment_entry, "Masukkan nominal uang dalam angka bulat positif.")) is None:
            return
        total = self._calculate_total()
        if paid < total:
            messagebox.showwarning("Uang Kurang", f"Uang Anda masih kurang {fmt_rp(total - paid)}.")
            return
        ok, msg = storage.process_purchase(self.cart, paid=paid)
        if not ok:
            messagebox.showerror("Transaksi Gagal", msg)
            self._load_products()
            self._refresh_buyer_ui()
            return
        lines = ["=== STRUK PEMBELIAN ==="] + [
            f"- {p['nama']} x{q} = {fmt_rp(p['harga'] * q)}" for pid, q in self.cart.items() if (p := self._get_product(pid))
        ] + ["-----------------------", f"Total     : {fmt_rp(total)}", f"Bayar     : {fmt_rp(paid)}", f"Kembalian : {fmt_rp(paid - total)}", "Terima kasih telah berbelanja!"]
        self.cart.clear()
        self.payment_entry.delete(0, tk.END)
        self._load_products()
        self._refresh_buyer_ui()
        self._refresh_buyer_change_info()
        messagebox.showinfo("Pembelian Berhasil", "\n".join(lines))





    def show_admin_view(self) -> None:
        self._clear_content()
        self._load_products()
        self.mode_label.config(text="Mode: Admin")
        self.auth_button.config(text="Logout")

        bal = _pack(ttk.LabelFrame(self.content_frame, text="Saldo Vending Machine", padding=10), fill=tk.X, pady=(0, 10))
        self.saldo_label = _pack(ttk.Label(bal, text="Saldo: Rp0", font=("Segoe UI", 12, "bold")), anchor=tk.W, pady=(0, 8))

        dep_row, self.deposit_entry, _ = self._entry_row(bal, "Deposit Saldo (Rp):", 14, [("Deposit", self._admin_deposit_custom)])
        for nom in (10000, 50000, 100000):
            _pack(ttk.Button(dep_row, text=f"+{fmt_rp(nom)}", command=lambda n=nom: self._admin_deposit(n)), side=tk.LEFT, padx=2)

        wd_row = _pack(ttk.Frame(bal), fill=tk.X)
        _pack(ttk.Label(wd_row, text="Tarik Saldo:"), side=tk.LEFT, padx=(0, 8))
        self.quick_withdraw_buttons = {n: _pack(ttk.Button(wd_row, text=fmt_rp(n), command=lambda amt=n: self._admin_withdraw(amt)), side=tk.LEFT, padx=2) for n in (10000, 20000, 50000, 100000)}
        self.withdraw_all_btn = _pack(ttk.Button(wd_row, text="Tarik Semua", command=self._withdraw_all_balance), side=tk.LEFT, padx=(4, 10))
        self.withdraw_entry = _pack(ttk.Entry(wd_row, width=12), side=tk.LEFT, padx=(0, 6))
        self.withdraw_custom_btn = _pack(ttk.Button(wd_row, text="Tarik Custom", command=self._admin_withdraw_custom), side=tk.LEFT)

        nb = _pack(ttk.Notebook(self.content_frame), fill=tk.BOTH, expand=True)
        prod_tab, hist_tab = ttk.Frame(nb, padding=10), ttk.Frame(nb, padding=10)
        nb.add(prod_tab, text="Kelola Produk & Stok")
        nb.add(hist_tab, text="History Transaksi")
        self._build_admin_product_tab(prod_tab)
        self._build_admin_history_tab(hist_tab)
        self._refresh_balance_label()

    def _build_admin_product_tab(self, parent: ttk.Frame) -> None:
        parent.rowconfigure(1, weight=1)
        parent.columnconfigure(0, weight=1)

        tb = _grid(ttk.Frame(parent), row=0, column=0, sticky="ew", pady=(0, 8))
        self.add_product_btn = _pack(ttk.Button(tb, text="+ Tambah Barang", command=self._open_add_product_dialog), side=tk.LEFT, padx=(0, 6))
        _pack(ttk.Button(tb, text="Tambah / Ganti Gambar", command=self._admin_change_image), side=tk.LEFT, padx=(0, 6))
        self.remove_image_btn = _pack(ttk.Button(tb, text="Hapus Gambar", command=self._admin_remove_image), side=tk.LEFT, padx=(0, 6))
        _pack(ttk.Button(tb, text="Hapus Barang", command=self._admin_delete_product), side=tk.LEFT)
        self.product_count_label = _pack(ttk.Label(tb, text=f"Barang: 0/{storage.MAX_PRODUCTS}", font=("Segoe UI", 9)), side=tk.RIGHT)

        self.admin_tree = self._make_tree(parent, [("id", "Kode", 70, tk.CENTER), ("nama", "Nama Produk", 220, tk.W), ("harga", "Harga", 120, tk.E), ("stok", "Stok", 80, tk.CENTER), ("gambar", "Gambar", 110, tk.CENTER)], height=9, grid_row=1)
        self.admin_tree.bind("<<TreeviewSelect>>", self._on_admin_select)

        ctrl = _grid(ttk.LabelFrame(parent, text="Ubah Stok & Harga Produk Terpilih", padding=10), row=2, column=0, sticky="ew", pady=(10, 0))
        hdr = _pack(ttk.Frame(ctrl), fill=tk.X, pady=(0, 8))
        self.admin_preview_label = _pack(ttk.Label(hdr), side=tk.LEFT, padx=(0, 10))
        self.selected_product_label = _pack(ttk.Label(hdr, text="Pilih produk pada tabel di atas", font=("Segoe UI", 10, "bold")), side=tk.LEFT)

        q_row = _pack(ttk.Frame(ctrl), fill=tk.X, pady=(0, 6))
        _pack(ttk.Label(q_row, text="Stok Cepat:"), side=tk.LEFT, padx=(0, 8))
        self.quick_stock_buttons = {d: _pack(ttk.Button(q_row, text=lbl, width=6, command=lambda delta=d: self._admin_adjust_stock(delta)), side=tk.LEFT, padx=3) for d, lbl in ((-5, "-5"), (-1, "-1"), (1, "+1"), (5, "+5"))}

        _, self.stock_amount_entry, [self.add_custom_btn, self.reduce_custom_btn] = self._entry_row(ctrl, "Jumlah Custom:", 12, [("Tambah Stok", lambda: self._admin_adjust_custom(1)), ("Kurangi Stok", lambda: self._admin_adjust_custom(-1))])
        _, self.price_update_entry, _ = self._entry_row(ctrl, "Update Harga (Rp):", 15, [("Simpan Harga", self._admin_update_price)])
        _, self.name_update_entry, _ = self._entry_row(ctrl, "Update Nama:", 22, [("Simpan Nama", self._admin_update_name)], pady=(0, 0))
        self._refresh_admin_table()

    def _build_admin_history_tab(self, parent: ttk.Frame) -> None:
        parent.rowconfigure(0, weight=1)
        parent.columnconfigure(0, weight=1)
        self.history_tree = self._make_tree(parent, [("id", "ID", 85, tk.CENTER), ("waktu", "Waktu", 135, tk.CENTER), ("items", "Item Dibeli", 260, tk.W), ("total", "Total", 100, tk.E), ("bayar", "Bayar", 100, tk.E), ("kembalian", "Kembalian", 100, tk.E)], height=12, grid_row=0)
        self.history_tree.bind("<<TreeviewSelect>>", self._on_history_select)
        self.history_detail_label = _grid(ttk.Label(parent, text="Pilih transaksi di atas untuk melihat detail item.", wraplength=760, justify=tk.LEFT), row=1, column=0, columnspan=2, sticky="w", pady=(8, 4))
        self.history_summary_label = _grid(ttk.Label(parent, text="Total Transaksi: 0", font=("Segoe UI", 10, "bold")), row=2, column=0, sticky="w")
        self._refresh_history_table()



    def _refresh_balance_label(self) -> None:
        saldo = storage.load_data().get("saldo", 0)
        self.saldo_label.config(text=f"Saldo: {fmt_rp(saldo)}")
        for nom, btn in self.quick_withdraw_buttons.items():
            btn.config(state=tk.NORMAL if saldo >= nom else tk.DISABLED)
        state = tk.NORMAL if saldo > 0 else tk.DISABLED
        self.withdraw_all_btn.config(state=state)
        self.withdraw_custom_btn.config(state=state)

    def _admin_deposit(self, amount: int) -> None:
        self._notify(*storage.deposit_balance(amount), warn_on_fail=True)
        self._refresh_balance_label()

    def _admin_deposit_custom(self) -> None:
        if amt := self._parse_pos_int(self.deposit_entry, "Masukkan nominal deposit angka bulat > 0."):
            self.deposit_entry.delete(0, tk.END)
            self._admin_deposit(amt)

    def _admin_withdraw(self, amount: int) -> None:
        if messagebox.askyesno("Konfirmasi Tarik Saldo", f"Tarik saldo sebesar {fmt_rp(amount)}?"):
            self._notify(*storage.withdraw_balance(amount), warn_on_fail=True)
            self._refresh_balance_label()

    def _admin_withdraw_custom(self) -> None:
        if amt := self._parse_pos_int(self.withdraw_entry, "Masukkan nominal penarikan angka bulat > 0."):
            self.withdraw_entry.delete(0, tk.END)
            self._admin_withdraw(amt)

    def _withdraw_all_balance(self) -> None:
        if (saldo := storage.load_data().get("saldo", 0)) <= 0:
            messagebox.showinfo("Info", "Saldo vending machine masih Rp0.")
            return
        if messagebox.askyesno("Konfirmasi Tarik Saldo", f"Tarik seluruh saldo sebesar {fmt_rp(saldo)}?"):
            self._notify(*storage.withdraw_balance(), warn_on_fail=True)
            self._refresh_balance_label()



    def _refresh_history_table(self) -> None:
        self.history_tree.delete(*self.history_tree.get_children())
        transaksi = storage.load_history()
        for trx in reversed(transaksi):
            summary = ", ".join(f"{i['nama']} x{i['qty']}" for i in trx.get("items", []))
            self.history_tree.insert("", tk.END, iid=trx["id"], values=(trx["id"], trx["waktu"], summary, fmt_rp(trx["total"]), fmt_rp(trx["bayar"]), fmt_rp(trx["kembalian"])))
        self.history_summary_label.config(text=f"Total Transaksi: {len(transaksi)}")

    def _on_history_select(self, _e=None) -> None:
        if (sel := self.history_tree.selection()) and (trx := next((t for t in storage.load_history() if t["id"] == sel[0]), None)):
            detail = ", ".join(f"{i['nama']} x{i['qty']} ({fmt_rp(i['subtotal'])})" for i in trx.get("items", []))
            self.history_detail_label.config(text=f"Detail {trx['id']} ({trx['waktu']}): {detail}")



    def _refresh_admin_table(self, select_id: str | None = None) -> None:
        self._load_products()
        self.admin_tree.delete(*self.admin_tree.get_children())
        for item in self.products:
            has_img = "Ada" if storage.resolve_image_path(item.get("gambar", "")) else "-"
            self.admin_tree.insert("", tk.END, iid=item["id"], values=(item["id"], item["nama"], fmt_rp(item["harga"]), item["stok"], has_img))
        if select_id and self.admin_tree.exists(select_id):
            self.admin_tree.selection_set(select_id)
        count = len(self.products)
        self.product_count_label.config(text=f"Barang: {count}/{storage.MAX_PRODUCTS}")
        self.add_product_btn.config(state=tk.NORMAL if count < storage.MAX_PRODUCTS else tk.DISABLED)
        self._on_admin_select()

    def _on_admin_select(self, _e=None) -> None:
        sel = self.admin_tree.selection()
        if not (item := self._get_product(sel[0]) if sel else None):
            self.selected_product_label.config(text="Pilih produk pada tabel di atas")
            self.admin_preview_label.config(image="", text="")
            self.remove_image_btn.config(state=tk.DISABLED)
            self._update_admin_stock_buttons(None)
            return
        self.selected_product_label.config(text=f"Terpilih: [{item['id']}] {item['nama']} | Harga: {fmt_rp(item['harga'])} | Stok: {item['stok']}")
        thumb = self._load_thumbnail(item.get("gambar", ""), size=(42, 42))
        self.admin_preview_label.config(image=thumb or "", text="")
        self.remove_image_btn.config(state=tk.NORMAL if thumb else tk.DISABLED)
        self._update_admin_stock_buttons(item["stok"])

    def _update_admin_stock_buttons(self, stok: int | None) -> None:
        for d, btn in self.quick_stock_buttons.items():
            btn.config(state=tk.NORMAL if stok is not None and 0 <= stok + d <= storage.MAX_STOCK else tk.DISABLED)
        self.add_custom_btn.config(state=tk.NORMAL if stok is not None and stok < storage.MAX_STOCK else tk.DISABLED)
        self.reduce_custom_btn.config(state=tk.NORMAL if stok is not None and stok > 0 else tk.DISABLED)

    def _admin_change_image(self) -> None:
        if (pid := self._selected_id(self.admin_tree)) and (path := filedialog.askopenfilename(parent=self, title="Pilih Gambar Produk", filetypes=IMG_TYPES)):
            self._notify(*storage.update_product(pid, image_path=path))
            self._refresh_admin_table(select_id=pid)

    def _admin_remove_image(self) -> None:
        pid = self._selected_id(self.admin_tree)
        if not pid or not (item := self._get_product(pid)):
            return
        if not item.get("gambar"):
            messagebox.showinfo("Info", "Produk ini belum memiliki gambar.")
            return
        if messagebox.askyesno("Konfirmasi Hapus Gambar", f"Hapus gambar untuk produk '{item['nama']}'?"):
            self._notify(*storage.update_product(pid, image_path=""))
            self._refresh_admin_table(select_id=pid)

    def _admin_delete_product(self) -> None:
        if not (pid := self._selected_id(self.admin_tree, "Pilih produk yang ingin dihapus.")):
            return
        item = self._get_product(pid)
        if messagebox.askyesno("Konfirmasi Hapus", f"Hapus produk '{item['nama'] if item else pid}' ({pid})?"):
            self._notify(*storage.delete_product(pid))
            self.cart.pop(pid, None)
            self._refresh_admin_table()

    def _admin_adjust_stock(self, delta: int) -> None:
        if not (pid := self._selected_id(self.admin_tree)):
            return
        ok, msg = storage.adjust_stock(pid, delta)
        if not ok:
            messagebox.showwarning("Gagal", msg)
        self._refresh_admin_table(select_id=pid)

    def _admin_adjust_custom(self, sign: int) -> None:
        if amt := self._parse_pos_int(self.stock_amount_entry, "Masukkan jumlah stok angka bulat > 0."):
            self._admin_adjust_stock(sign * amt)
            self.stock_amount_entry.delete(0, tk.END)

    def _admin_update_price(self) -> None:
        pid = self._selected_id(self.admin_tree)
        if not pid or not (price := self._parse_pos_int(self.price_update_entry, "Masukkan harga baru angka bulat > 0.")):
            return
        ok, msg = storage.update_product(pid, harga=price)
        if ok:
            self.price_update_entry.delete(0, tk.END)
        self._notify(ok, msg)
        self._refresh_admin_table(select_id=pid)

    def _admin_update_name(self) -> None:
        if not (pid := self._selected_id(self.admin_tree)):
            return
        if not (name := self.name_update_entry.get().strip()):
            messagebox.showerror("Input Tidak Valid", "Nama produk tidak boleh kosong.")
            return
        ok, msg = storage.update_product(pid, nama=name)
        if ok:
            self.name_update_entry.delete(0, tk.END)
        self._notify(ok, msg)
        self._refresh_admin_table(select_id=pid)





if __name__ == "__main__":
    VendingMachineApp().mainloop()
