import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from typing import Any

import storage

try:
    from PIL import Image, ImageTk

    HAS_PIL = True
except ImportError:
    HAS_PIL = False


def format_rupiah(nominal: int) -> str:
    """Memformat angka menjadi string Rupiah, contoh: Rp3.000."""
    return f"Rp{nominal:,}".replace(",", ".")


class AdminLoginDialog(tk.Toplevel):
    """Dialog modal untuk login admin."""

    def __init__(self, parent: tk.Tk, on_success) -> None:
        super().__init__(parent)
        self.title("Login Admin")
        self.geometry("320x200")
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()
        self.on_success = on_success

        frame = ttk.Frame(self, padding=16)
        frame.pack(fill=tk.BOTH, expand=True)

        ttk.Label(frame, text="Masuk sebagai Admin", font=("Segoe UI", 12, "bold")).pack(
            pady=(0, 12)
        )

        ttk.Label(frame, text="Username:").pack(anchor=tk.W)
        self.username_entry = ttk.Entry(frame)
        self.username_entry.pack(fill=tk.X, pady=(2, 8))
        self.username_entry.focus()

        ttk.Label(frame, text="Password:").pack(anchor=tk.W)
        self.password_entry = ttk.Entry(frame, show="*")
        self.password_entry.pack(fill=tk.X, pady=(2, 12))

        btn_frame = ttk.Frame(frame)
        btn_frame.pack(fill=tk.X)
        ttk.Button(btn_frame, text="Batal", command=self.destroy).pack(
            side=tk.RIGHT, padx=(6, 0)
        )
        ttk.Button(btn_frame, text="Login", command=self._submit).pack(side=tk.RIGHT)

        self.bind("<Return>", lambda _event: self._submit())

    def _submit(self) -> None:
        username = self.username_entry.get().strip()
        password = self.password_entry.get().strip()

        if storage.verify_admin(username, password):
            self.destroy()
            self.on_success()
        else:
            messagebox.showerror(
                "Login Gagal", "Username atau password admin salah.", parent=self
            )


class AddProductDialog(tk.Toplevel):
    """Dialog modal untuk menambah barang baru oleh admin."""

    def __init__(self, parent: tk.Tk, on_added) -> None:
        super().__init__(parent)
        self.title("Tambah Barang Baru")
        self.geometry("360x340")
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()
        self.on_added = on_added
        self.image_path = ""

        frame = ttk.Frame(self, padding=16)
        frame.pack(fill=tk.BOTH, expand=True)

        ttk.Label(frame, text="Tambah Barang Baru", font=("Segoe UI", 12, "bold")).pack(
            pady=(0, 10)
        )

        self.id_entry = self._labeled_entry(frame, "Kode Barang (contoh: B3):")
        self.name_entry = self._labeled_entry(frame, "Nama Barang:")
        self.price_entry = self._labeled_entry(frame, "Harga (Rp):")
        self.stock_entry = self._labeled_entry(frame, "Stok Awal:")

        img_row = ttk.Frame(frame)
        img_row.pack(fill=tk.X, pady=(6, 12))
        ttk.Button(img_row, text="Pilih Gambar...", command=self._pick_image).pack(
            side=tk.LEFT
        )
        self.img_label = ttk.Label(img_row, text="Belum ada gambar", foreground="gray")
        self.img_label.pack(side=tk.LEFT, padx=(8, 0))

        btn_frame = ttk.Frame(frame)
        btn_frame.pack(fill=tk.X)
        ttk.Button(btn_frame, text="Batal", command=self.destroy).pack(
            side=tk.RIGHT, padx=(6, 0)
        )
        ttk.Button(btn_frame, text="Simpan", command=self._submit).pack(side=tk.RIGHT)

        self.id_entry.focus()

    def _labeled_entry(self, parent: ttk.Frame, label: str) -> ttk.Entry:
        ttk.Label(parent, text=label).pack(anchor=tk.W)
        entry = ttk.Entry(parent)
        entry.pack(fill=tk.X, pady=(2, 6))
        return entry

    def _pick_image(self) -> None:
        path = filedialog.askopenfilename(
            parent=self,
            title="Pilih Gambar Produk",
            filetypes=[("Image Files", "*.png *.jpg *.jpeg *.gif *.webp")],
        )
        if path:
            self.image_path = path
            self.img_label.config(text=path.split("/")[-1].split("\\")[-1], foreground="black")

    def _submit(self) -> None:
        pid = self.id_entry.get().strip()
        nama = self.name_entry.get().strip()
        raw_price = self.price_entry.get().strip()
        raw_stock = self.stock_entry.get().strip()

        if not raw_price.isdigit() or not raw_stock.isdigit():
            messagebox.showerror(
                "Input Tidak Valid",
                "Harga dan stok awal harus berupa angka bulat positif.",
                parent=self,
            )
            return

        ok, msg = storage.add_product(
            pid, nama, int(raw_price), int(raw_stock), self.image_path
        )
        if not ok:
            messagebox.showerror("Gagal", msg, parent=self)
            return

        self.destroy()
        self.on_added(pid.upper())


class VendingMachineApp(tk.Tk):
    """Aplikasi GUI Vending Machine dengan mode Pembeli dan Admin."""

    def __init__(self) -> None:
        super().__init__()
        self.title("Vending Machine")
        self.geometry("980x640")
        self.minsize(860, 560)

        self.is_admin = False
        self.cart: dict[str, int] = {}
        self.products: list[dict[str, Any]] = []
        self._image_refs: list[Any] = []

        self._build_header()

        self.content_frame = ttk.Frame(self, padding=12)
        self.content_frame.pack(fill=tk.BOTH, expand=True)

        self.show_buyer_view()

    def _build_header(self) -> None:
        header = ttk.Frame(self, padding=(14, 10))
        header.pack(fill=tk.X)

        ttk.Label(
            header, text="VENDING MACHINE", font=("Segoe UI", 15, "bold")
        ).pack(side=tk.LEFT)

        self.auth_button = ttk.Button(
            header, text="Login Admin", command=self._handle_auth_action
        )
        self.auth_button.pack(side=tk.RIGHT)

        self.mode_label = ttk.Label(
            header, text="Mode: Pembeli", font=("Segoe UI", 10)
        )
        self.mode_label.pack(side=tk.RIGHT, padx=(0, 12))

        ttk.Separator(self, orient=tk.HORIZONTAL).pack(fill=tk.X)

    def _handle_auth_action(self) -> None:
        if self.is_admin:
            self.is_admin = False
            self.show_buyer_view()
        else:
            AdminLoginDialog(self, on_success=self._on_admin_login)

    def _on_admin_login(self) -> None:
        self.is_admin = True
        self.show_admin_view()

    def _clear_content(self) -> None:
        self._image_refs.clear()
        for widget in self.content_frame.winfo_children():
            widget.destroy()

    def _load_products(self) -> None:
        self.products = storage.load_data()["produk"]

    def _get_product(self, product_id: str) -> dict[str, Any] | None:
        return next((item for item in self.products if item["id"] == product_id), None)

    def _load_thumbnail(
        self, relative_path: str, size: tuple[int, int] = (72, 72)
    ) -> Any | None:
        """Memuat gambar produk sebagai thumbnail Tkinter dan menyimpan referensinya."""
        full_path = storage.resolve_image_path(relative_path)
        if not full_path:
            return None

        try:
            if HAS_PIL:
                with Image.open(full_path) as img:
                    thumb_img = img.copy()
                thumb_img.thumbnail(size)
                photo = ImageTk.PhotoImage(thumb_img)
            else:
                photo = tk.PhotoImage(file=full_path)
            self._image_refs.append(photo)
            return photo
        except Exception:
            return None

    # ==================== MODE PEMBELI ====================

    def show_buyer_view(self) -> None:
        self._clear_content()
        self._load_products()
        self.mode_label.config(text="Mode: Pembeli")
        self.auth_button.config(text="Login Admin")

        self.content_frame.columnconfigure(0, weight=3)
        self.content_frame.columnconfigure(1, weight=2)
        self.content_frame.rowconfigure(0, weight=1)

        # Panel Kiri: Daftar Produk (search + scrollable)
        left_frame = ttk.LabelFrame(self.content_frame, text="Pilih Produk", padding=8)
        left_frame.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        left_frame.rowconfigure(1, weight=1)
        left_frame.columnconfigure(0, weight=1)

        search_frame = ttk.Frame(left_frame)
        search_frame.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 6))
        ttk.Label(search_frame, text="Cari:").pack(side=tk.LEFT, padx=(0, 6))
        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", lambda *_args: self._render_product_cards())
        ttk.Entry(search_frame, textvariable=self.search_var).pack(
            side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 6)
        )
        ttk.Button(
            search_frame, text="Reset", command=lambda: self.search_var.set("")
        ).pack(side=tk.LEFT)

        canvas = tk.Canvas(left_frame, highlightthickness=0)
        scrollbar = ttk.Scrollbar(left_frame, orient=tk.VERTICAL, command=canvas.yview)
        self.products_grid = ttk.Frame(canvas)

        self.products_grid.bind(
            "<Configure>",
            lambda _e: canvas.configure(scrollregion=canvas.bbox("all")),
        )
        canvas_window = canvas.create_window((0, 0), window=self.products_grid, anchor="nw")
        canvas.bind(
            "<Configure>",
            lambda e: canvas.itemconfigure(canvas_window, width=e.width),
        )
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.grid(row=1, column=0, sticky="nsew")
        scrollbar.grid(row=1, column=1, sticky="ns")

        # Panel Kanan: Keranjang & Pembayaran
        right_frame = ttk.LabelFrame(
            self.content_frame, text="Keranjang Belanja", padding=10
        )
        right_frame.grid(row=0, column=1, sticky="nsew")
        right_frame.rowconfigure(0, weight=1)
        right_frame.columnconfigure(0, weight=1)

        columns = ("nama", "qty", "subtotal")
        self.cart_tree = ttk.Treeview(
            right_frame, columns=columns, show="headings", height=10
        )
        self.cart_tree.heading("nama", text="Produk")
        self.cart_tree.heading("qty", text="Qty")
        self.cart_tree.heading("subtotal", text="Subtotal")
        self.cart_tree.column("nama", width=140, anchor=tk.W)
        self.cart_tree.column("qty", width=45, anchor=tk.CENTER)
        self.cart_tree.column("subtotal", width=95, anchor=tk.E)
        self.cart_tree.grid(row=0, column=0, sticky="nsew")

        cart_btn_frame = ttk.Frame(right_frame)
        cart_btn_frame.grid(row=1, column=0, sticky="ew", pady=(8, 10))
        ttk.Button(
            cart_btn_frame, text="+1", width=5, command=lambda: self._update_cart_qty(1)
        ).pack(side=tk.LEFT, padx=(0, 4))
        ttk.Button(
            cart_btn_frame, text="-1", width=5, command=lambda: self._update_cart_qty(-1)
        ).pack(side=tk.LEFT, padx=(0, 4))
        ttk.Button(
            cart_btn_frame, text="Hapus", command=self._remove_selected_cart_item
        ).pack(side=tk.LEFT, padx=(0, 4))
        ttk.Button(cart_btn_frame, text="Kosongkan", command=self._clear_cart).pack(
            side=tk.RIGHT
        )

        self.total_label = ttk.Label(
            right_frame, text="Total: Rp0", font=("Segoe UI", 12, "bold")
        )
        self.total_label.grid(row=2, column=0, sticky="w", pady=(0, 8))

        pay_frame = ttk.Frame(right_frame)
        pay_frame.grid(row=3, column=0, sticky="ew")

        self.buyer_change_info_label = ttk.Label(
            pay_frame, text="", font=("Segoe UI", 9), foreground="#444444"
        )
        self.buyer_change_info_label.pack(anchor=tk.W, pady=(0, 4))

        ttk.Label(pay_frame, text="Uang Masuk (Rp):").pack(anchor=tk.W)
        self.payment_entry = ttk.Entry(pay_frame)
        self.payment_entry.pack(fill=tk.X, pady=(2, 6))

        quick_cash_frame = ttk.Frame(pay_frame)
        quick_cash_frame.pack(fill=tk.X, pady=(0, 8))
        for nominal in (5000, 10000, 20000):
            ttk.Button(
                quick_cash_frame,
                text=f"+{format_rupiah(nominal)}",
                command=lambda n=nominal: self._add_payment(n),
            ).pack(side=tk.LEFT, expand=True, fill=tk.X, padx=(0, 4))
        ttk.Button(
            quick_cash_frame, text="Uang Pas", command=self._set_exact_payment
        ).pack(side=tk.LEFT, expand=True, fill=tk.X)

        ttk.Button(
            pay_frame, text="Bayar Sekarang", command=self._checkout
        ).pack(fill=tk.X, ipady=4)

        self._render_product_cards()
        self._refresh_cart_view()
        self._refresh_buyer_change_info()

    def _refresh_buyer_change_info(self) -> None:
        saldo = storage.load_data().get("saldo", 0)
        if saldo <= 0:
            self.buyer_change_info_label.config(
                text="Info: Mesin hanya menerima Uang Pas (kembalian tersedia: Rp0)."
            )
        else:
            self.buyer_change_info_label.config(
                text=f"Info: Maks. kembalian tersedia {format_rupiah(saldo)}."
            )

    def _render_product_cards(self) -> None:
        self._image_refs.clear()
        for widget in self.products_grid.winfo_children():
            widget.destroy()

        query = self.search_var.get().strip().lower() if hasattr(self, "search_var") else ""
        filtered = [
            item
            for item in self.products
            if not query
            or query in item["id"].lower()
            or query in item["nama"].lower()
        ]

        if not filtered:
            ttk.Label(
                self.products_grid,
                text="Produk tidak ditemukan.",
                font=("Segoe UI", 10),
            ).grid(row=0, column=0, columnspan=2, pady=24)
            return

        cols = 2
        for c in range(cols):
            self.products_grid.columnconfigure(c, weight=1)

        for idx, item in enumerate(filtered):
            row, col = divmod(idx, cols)
            card = ttk.Frame(
                self.products_grid, padding=10, relief=tk.GROOVE, borderwidth=1
            )
            card.grid(row=row, column=col, sticky="nsew", padx=5, pady=5)

            top_row = ttk.Frame(card)
            top_row.pack(fill=tk.X, pady=(0, 6))

            thumb = self._load_thumbnail(item.get("gambar", ""), size=(64, 64))
            if thumb:
                ttk.Label(top_row, image=thumb).pack(side=tk.LEFT, padx=(0, 10))

            info_col = ttk.Frame(top_row)
            info_col.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

            ttk.Label(
                info_col,
                text=f"[{item['id']}] {item['nama']}",
                font=("Segoe UI", 10, "bold"),
            ).pack(anchor=tk.W)
            ttk.Label(info_col, text=format_rupiah(item["harga"])).pack(
                anchor=tk.W, pady=2
            )

            stok_text = f"Stok: {item['stok']}" if item["stok"] > 0 else "STOK HABIS"
            ttk.Label(info_col, text=stok_text).pack(anchor=tk.W)

            in_cart = self.cart.get(item["id"], 0)
            remaining = item["stok"] - in_cart
            btn_state = tk.NORMAL if remaining > 0 else tk.DISABLED
            ttk.Button(
                card,
                text="+ Keranjang",
                state=btn_state,
                command=lambda pid=item["id"]: self._add_to_cart(pid),
            ).pack(fill=tk.X)

    def _add_to_cart(self, product_id: str) -> None:
        item = self._get_product(product_id)
        if not item:
            return
        current_qty = self.cart.get(product_id, 0)
        if current_qty >= item["stok"]:
            messagebox.showwarning(
                "Stok Terbatas", f"Stok {item['nama']} sudah maksimal di keranjang."
            )
            return
        self.cart[product_id] = current_qty + 1
        self._render_product_cards()
        self._refresh_cart_view()

    def _get_selected_cart_id(self) -> str | None:
        selection = self.cart_tree.selection()
        return selection[0] if selection else None

    def _update_cart_qty(self, delta: int) -> None:
        product_id = self._get_selected_cart_id()
        if not product_id:
            messagebox.showinfo("Info", "Pilih item di keranjang terlebih dahulu.")
            return

        item = self._get_product(product_id)
        if not item:
            return

        new_qty = self.cart.get(product_id, 0) + delta
        if new_qty <= 0:
            self.cart.pop(product_id, None)
        elif new_qty > item["stok"]:
            messagebox.showwarning(
                "Stok Terbatas", f"Stok {item['nama']} hanya tersisa {item['stok']}."
            )
            return
        else:
            self.cart[product_id] = new_qty

        self._render_product_cards()
        self._refresh_cart_view()
        if product_id in self.cart:
            self.cart_tree.selection_set(product_id)

    def _remove_selected_cart_item(self) -> None:
        product_id = self._get_selected_cart_id()
        if not product_id:
            messagebox.showinfo("Info", "Pilih item yang ingin dihapus.")
            return
        self.cart.pop(product_id, None)
        self._render_product_cards()
        self._refresh_cart_view()

    def _clear_cart(self) -> None:
        self.cart.clear()
        self._render_product_cards()
        self._refresh_cart_view()

    def _calculate_total(self) -> int:
        total = 0
        for product_id, qty in self.cart.items():
            item = self._get_product(product_id)
            if item:
                total += item["harga"] * qty
        return total

    def _refresh_cart_view(self) -> None:
        for row in self.cart_tree.get_children():
            self.cart_tree.delete(row)

        for product_id, qty in list(self.cart.items()):
            item = self._get_product(product_id)
            if not item or item["stok"] <= 0:
                self.cart.pop(product_id, None)
                continue
            if qty > item["stok"]:
                qty = item["stok"]
                self.cart[product_id] = qty
            subtotal = item["harga"] * qty
            self.cart_tree.insert(
                "",
                tk.END,
                iid=product_id,
                values=(item["nama"], qty, format_rupiah(subtotal)),
            )

        self.total_label.config(text=f"Total: {format_rupiah(self._calculate_total())}")

    def _add_payment(self, nominal: int) -> None:
        raw = self.payment_entry.get().strip()
        current = int(raw) if raw.isdigit() else 0
        self.payment_entry.delete(0, tk.END)
        self.payment_entry.insert(0, str(current + nominal))

    def _set_exact_payment(self) -> None:
        total = self._calculate_total()
        self.payment_entry.delete(0, tk.END)
        self.payment_entry.insert(0, str(total))

    def _checkout(self) -> None:
        if not self.cart:
            messagebox.showwarning("Keranjang Kosong", "Tambahkan produk terlebih dahulu.")
            return

        raw_payment = self.payment_entry.get().strip()
        if not raw_payment.isdigit():
            messagebox.showerror(
                "Input Tidak Valid", "Masukkan nominal uang dalam angka bulat positif."
            )
            return

        paid = int(raw_payment)
        total = self._calculate_total()
        if paid < total:
            kurang = total - paid
            messagebox.showwarning(
                "Uang Kurang", f"Uang Anda masih kurang {format_rupiah(kurang)}."
            )
            return

        ok, msg = storage.process_purchase(self.cart, paid=paid)
        if not ok:
            messagebox.showerror("Transaksi Gagal", msg)
            self._load_products()
            self._render_product_cards()
            self._refresh_cart_view()
            return

        change = paid - total
        receipt_lines = ["=== STRUK PEMBELIAN ==="]
        for product_id, qty in self.cart.items():
            item = self._get_product(product_id)
            if item:
                receipt_lines.append(
                    f"- {item['nama']} x{qty} = {format_rupiah(item['harga'] * qty)}"
                )
        receipt_lines.extend(
            [
                "-----------------------",
                f"Total     : {format_rupiah(total)}",
                f"Bayar     : {format_rupiah(paid)}",
                f"Kembalian : {format_rupiah(change)}",
                "Terima kasih telah berbelanja!",
            ]
        )

        self.cart.clear()
        self.payment_entry.delete(0, tk.END)
        self._load_products()
        self._render_product_cards()
        self._refresh_cart_view()
        self._refresh_buyer_change_info()

        messagebox.showinfo("Pembelian Berhasil", "\n".join(receipt_lines))

    # ==================== MODE ADMIN ====================

    def show_admin_view(self) -> None:
        self._clear_content()
        self._load_products()
        self.mode_label.config(text="Mode: Admin")
        self.auth_button.config(text="Logout")

        # Baris atas: Saldo Vending Machine (Deposit & Opsi Tarik Saldo)
        balance_frame = ttk.LabelFrame(
            self.content_frame, text="Saldo Vending Machine", padding=10
        )
        balance_frame.pack(fill=tk.X, pady=(0, 10))

        top_bal_row = ttk.Frame(balance_frame)
        top_bal_row.pack(fill=tk.X, pady=(0, 8))
        self.saldo_label = ttk.Label(
            top_bal_row, text="Saldo: Rp0", font=("Segoe UI", 12, "bold")
        )
        self.saldo_label.pack(side=tk.LEFT)

        deposit_row = ttk.Frame(balance_frame)
        deposit_row.pack(fill=tk.X, pady=(0, 6))
        ttk.Label(deposit_row, text="Deposit Saldo (Rp):").pack(
            side=tk.LEFT, padx=(0, 8)
        )
        self.deposit_entry = ttk.Entry(deposit_row, width=14)
        self.deposit_entry.pack(side=tk.LEFT, padx=(0, 6))
        ttk.Button(
            deposit_row, text="Deposit", command=self._admin_deposit_custom
        ).pack(side=tk.LEFT, padx=(0, 8))
        for nominal in (10000, 50000, 100000):
            ttk.Button(
                deposit_row,
                text=f"+{format_rupiah(nominal)}",
                command=lambda n=nominal: self._admin_deposit(n),
            ).pack(side=tk.LEFT, padx=2)

        withdraw_row = ttk.Frame(balance_frame)
        withdraw_row.pack(fill=tk.X)
        ttk.Label(withdraw_row, text="Tarik Saldo:").pack(side=tk.LEFT, padx=(0, 8))
        self.quick_withdraw_buttons: dict[int, ttk.Button] = {}
        for nominal in (10000, 20000, 50000, 100000):
            btn = ttk.Button(
                withdraw_row,
                text=format_rupiah(nominal),
                command=lambda n=nominal: self._admin_withdraw(n),
            )
            btn.pack(side=tk.LEFT, padx=2)
            self.quick_withdraw_buttons[nominal] = btn

        self.withdraw_all_btn = ttk.Button(
            withdraw_row, text="Tarik Semua", command=self._withdraw_all_balance
        )
        self.withdraw_all_btn.pack(side=tk.LEFT, padx=(4, 10))

        self.withdraw_entry = ttk.Entry(withdraw_row, width=12)
        self.withdraw_entry.pack(side=tk.LEFT, padx=(0, 6))
        self.withdraw_custom_btn = ttk.Button(
            withdraw_row, text="Tarik Custom", command=self._admin_withdraw_custom
        )
        self.withdraw_custom_btn.pack(side=tk.LEFT)

        # Notebook: Tab Kelola Barang & Tab History Transaksi
        notebook = ttk.Notebook(self.content_frame)
        notebook.pack(fill=tk.BOTH, expand=True)

        product_tab = ttk.Frame(notebook, padding=10)
        history_tab = ttk.Frame(notebook, padding=10)
        notebook.add(product_tab, text="Kelola Produk & Stok")
        notebook.add(history_tab, text="History Transaksi")

        self._build_admin_product_tab(product_tab)
        self._build_admin_history_tab(history_tab)
        self._refresh_balance_label()

    def _build_admin_product_tab(self, parent: ttk.Frame) -> None:
        parent.rowconfigure(1, weight=1)
        parent.columnconfigure(0, weight=1)

        # Toolbar CRUD Barang
        toolbar = ttk.Frame(parent)
        toolbar.grid(row=0, column=0, sticky="ew", pady=(0, 8))
        self.add_product_btn = ttk.Button(
            toolbar, text="+ Tambah Barang", command=self._open_add_product_dialog
        )
        self.add_product_btn.pack(side=tk.LEFT, padx=(0, 6))
        ttk.Button(
            toolbar, text="Tambah / Ganti Gambar", command=self._admin_change_image
        ).pack(side=tk.LEFT, padx=(0, 6))
        self.remove_image_btn = ttk.Button(
            toolbar, text="Hapus Gambar", command=self._admin_remove_image
        )
        self.remove_image_btn.pack(side=tk.LEFT, padx=(0, 6))
        ttk.Button(
            toolbar, text="Hapus Barang", command=self._admin_delete_product
        ).pack(side=tk.LEFT)

        self.product_count_label = ttk.Label(
            toolbar, text=f"Barang: 0/{storage.MAX_PRODUCTS}", font=("Segoe UI", 9)
        )
        self.product_count_label.pack(side=tk.RIGHT)

        columns = ("id", "nama", "harga", "stok", "gambar")
        self.admin_tree = ttk.Treeview(
            parent, columns=columns, show="headings", height=9
        )
        self.admin_tree.heading("id", text="Kode")
        self.admin_tree.heading("nama", text="Nama Produk")
        self.admin_tree.heading("harga", text="Harga")
        self.admin_tree.heading("stok", text="Stok")
        self.admin_tree.heading("gambar", text="Gambar")

        self.admin_tree.column("id", width=70, anchor=tk.CENTER)
        self.admin_tree.column("nama", width=220, anchor=tk.W)
        self.admin_tree.column("harga", width=120, anchor=tk.E)
        self.admin_tree.column("stok", width=80, anchor=tk.CENTER)
        self.admin_tree.column("gambar", width=110, anchor=tk.CENTER)
        admin_scroll = ttk.Scrollbar(
            parent, orient=tk.VERTICAL, command=self.admin_tree.yview
        )
        self.admin_tree.configure(yscrollcommand=admin_scroll.set)
        self.admin_tree.grid(row=1, column=0, sticky="nsew")
        admin_scroll.grid(row=1, column=1, sticky="ns")
        self.admin_tree.bind("<<TreeviewSelect>>", self._on_admin_select)

        # Panel Kontrol Produk Terpilih
        control_frame = ttk.LabelFrame(
            parent, text="Ubah Stok & Harga Produk Terpilih", padding=10
        )
        control_frame.grid(row=2, column=0, sticky="ew", pady=(10, 0))

        header_row = ttk.Frame(control_frame)
        header_row.pack(fill=tk.X, pady=(0, 8))
        self.admin_preview_label = ttk.Label(header_row)
        self.admin_preview_label.pack(side=tk.LEFT, padx=(0, 10))
        self.selected_product_label = ttk.Label(
            header_row,
            text="Pilih produk pada tabel di atas",
            font=("Segoe UI", 10, "bold"),
        )
        self.selected_product_label.pack(side=tk.LEFT)

        quick_frame = ttk.Frame(control_frame)
        quick_frame.pack(fill=tk.X, pady=(0, 6))
        ttk.Label(quick_frame, text="Stok Cepat:").pack(side=tk.LEFT, padx=(0, 8))
        self.quick_stock_buttons: dict[int, ttk.Button] = {}
        for delta, label in ((-5, "-5"), (-1, "-1"), (1, "+1"), (5, "+5")):
            btn = ttk.Button(
                quick_frame,
                text=label,
                width=6,
                command=lambda d=delta: self._admin_adjust_stock(d),
            )
            btn.pack(side=tk.LEFT, padx=3)
            self.quick_stock_buttons[delta] = btn

        custom_frame = ttk.Frame(control_frame)
        custom_frame.pack(fill=tk.X, pady=(0, 6))
        ttk.Label(custom_frame, text="Jumlah Custom:").pack(side=tk.LEFT, padx=(0, 8))
        self.stock_amount_entry = ttk.Entry(custom_frame, width=12)
        self.stock_amount_entry.pack(side=tk.LEFT, padx=(0, 8))
        self.add_custom_btn = ttk.Button(
            custom_frame,
            text="Tambah Stok",
            command=lambda: self._admin_adjust_custom(1),
        )
        self.add_custom_btn.pack(side=tk.LEFT, padx=(0, 4))
        self.reduce_custom_btn = ttk.Button(
            custom_frame,
            text="Kurangi Stok",
            command=lambda: self._admin_adjust_custom(-1),
        )
        self.reduce_custom_btn.pack(side=tk.LEFT)

        price_frame = ttk.Frame(control_frame)
        price_frame.pack(fill=tk.X, pady=(0, 6))
        ttk.Label(price_frame, text="Update Harga (Rp):").pack(side=tk.LEFT, padx=(0, 8))
        self.price_update_entry = ttk.Entry(price_frame, width=15)
        self.price_update_entry.pack(side=tk.LEFT, padx=(0, 8))
        ttk.Button(
            price_frame, text="Simpan Harga", command=self._admin_update_price
        ).pack(side=tk.LEFT)

        name_frame = ttk.Frame(control_frame)
        name_frame.pack(fill=tk.X)
        ttk.Label(name_frame, text="Update Nama:").pack(side=tk.LEFT, padx=(0, 8))
        self.name_update_entry = ttk.Entry(name_frame, width=22)
        self.name_update_entry.pack(side=tk.LEFT, padx=(0, 8))
        ttk.Button(
            name_frame, text="Simpan Nama", command=self._admin_update_name
        ).pack(side=tk.LEFT)

        self._refresh_admin_table()

    def _build_admin_history_tab(self, parent: ttk.Frame) -> None:
        parent.rowconfigure(0, weight=1)
        parent.columnconfigure(0, weight=1)

        columns = ("id", "waktu", "items", "total", "bayar", "kembalian")
        self.history_tree = ttk.Treeview(
            parent, columns=columns, show="headings", height=12
        )
        self.history_tree.heading("id", text="ID")
        self.history_tree.heading("waktu", text="Waktu")
        self.history_tree.heading("items", text="Item Dibeli")
        self.history_tree.heading("total", text="Total")
        self.history_tree.heading("bayar", text="Bayar")
        self.history_tree.heading("kembalian", text="Kembalian")

        self.history_tree.column("id", width=85, anchor=tk.CENTER)
        self.history_tree.column("waktu", width=135, anchor=tk.CENTER)
        self.history_tree.column("items", width=260, anchor=tk.W)
        self.history_tree.column("total", width=100, anchor=tk.E)
        self.history_tree.column("bayar", width=100, anchor=tk.E)
        self.history_tree.column("kembalian", width=100, anchor=tk.E)
        history_scroll = ttk.Scrollbar(
            parent, orient=tk.VERTICAL, command=self.history_tree.yview
        )
        self.history_tree.configure(yscrollcommand=history_scroll.set)
        self.history_tree.grid(row=0, column=0, sticky="nsew")
        history_scroll.grid(row=0, column=1, sticky="ns")
        self.history_tree.bind("<<TreeviewSelect>>", self._on_history_select)

        self.history_detail_label = ttk.Label(
            parent,
            text="Pilih transaksi di atas untuk melihat detail item.",
            wraplength=760,
            justify=tk.LEFT,
        )
        self.history_detail_label.grid(row=1, column=0, columnspan=2, sticky="w", pady=(8, 4))

        self.history_summary_label = ttk.Label(
            parent, text="Total Transaksi: 0", font=("Segoe UI", 10, "bold")
        )
        self.history_summary_label.grid(row=2, column=0, sticky="w", pady=(0, 0))

        self._refresh_history_table()

    def _refresh_balance_label(self) -> None:
        saldo = storage.load_data().get("saldo", 0)
        self.saldo_label.config(text=f"Saldo: {format_rupiah(saldo)}")

        for nominal, btn in self.quick_withdraw_buttons.items():
            btn.config(state=tk.NORMAL if saldo >= nominal else tk.DISABLED)

        has_saldo = tk.NORMAL if saldo > 0 else tk.DISABLED
        self.withdraw_all_btn.config(state=has_saldo)
        self.withdraw_custom_btn.config(state=has_saldo)

    def _admin_deposit(self, amount: int) -> None:
        ok, msg = storage.deposit_balance(amount)
        messagebox.showinfo("Berhasil", msg) if ok else messagebox.showwarning("Gagal", msg)
        self._refresh_balance_label()

    def _admin_deposit_custom(self) -> None:
        raw = self.deposit_entry.get().strip()
        if not raw.isdigit() or int(raw) <= 0:
            messagebox.showerror(
                "Input Tidak Valid", "Masukkan nominal deposit berupa angka bulat > 0."
            )
            return
        self.deposit_entry.delete(0, tk.END)
        self._admin_deposit(int(raw))

    def _admin_withdraw(self, amount: int) -> None:
        if not messagebox.askyesno(
            "Konfirmasi Tarik Saldo",
            f"Tarik saldo sebesar {format_rupiah(amount)}?",
        ):
            return
        ok, msg = storage.withdraw_balance(amount)
        messagebox.showinfo("Berhasil", msg) if ok else messagebox.showwarning("Gagal", msg)
        self._refresh_balance_label()

    def _admin_withdraw_custom(self) -> None:
        raw = self.withdraw_entry.get().strip()
        if not raw.isdigit() or int(raw) <= 0:
            messagebox.showerror(
                "Input Tidak Valid", "Masukkan nominal penarikan berupa angka bulat > 0."
            )
            return
        amount = int(raw)
        self.withdraw_entry.delete(0, tk.END)
        self._admin_withdraw(amount)

    def _withdraw_all_balance(self) -> None:
        saldo = storage.load_data().get("saldo", 0)
        if saldo <= 0:
            messagebox.showinfo("Info", "Saldo vending machine masih Rp0.")
            return
        if not messagebox.askyesno(
            "Konfirmasi Tarik Saldo",
            f"Tarik seluruh saldo sebesar {format_rupiah(saldo)}?",
        ):
            return
        ok, msg = storage.withdraw_balance()
        messagebox.showinfo("Info", msg) if ok else messagebox.showwarning("Gagal", msg)
        self._refresh_balance_label()

    def _refresh_history_table(self) -> None:
        for row in self.history_tree.get_children():
            self.history_tree.delete(row)

        transaksi = storage.load_history()
        for trx in reversed(transaksi):
            items_summary = ", ".join(
                f"{item['nama']} x{item['qty']}" for item in trx.get("items", [])
            )
            self.history_tree.insert(
                "",
                tk.END,
                iid=trx["id"],
                values=(
                    trx["id"],
                    trx["waktu"],
                    items_summary,
                    format_rupiah(trx["total"]),
                    format_rupiah(trx["bayar"]),
                    format_rupiah(trx["kembalian"]),
                ),
            )
        self.history_summary_label.config(text=f"Total Transaksi: {len(transaksi)}")

    def _on_history_select(self, _event=None) -> None:
        selection = self.history_tree.selection()
        if not selection:
            return
        trx_id = selection[0]
        transaksi = storage.load_history()
        trx = next((t for t in transaksi if t["id"] == trx_id), None)
        if not trx:
            return
        detail = ", ".join(
            f"{i['nama']} x{i['qty']} ({format_rupiah(i['subtotal'])})"
            for i in trx.get("items", [])
        )
        self.history_detail_label.config(
            text=f"Detail {trx['id']} ({trx['waktu']}): {detail}"
        )

    def _refresh_admin_table(self, select_id: str | None = None) -> None:
        self._load_products()
        for row in self.admin_tree.get_children():
            self.admin_tree.delete(row)

        for item in self.products:
            has_image = "Ada" if storage.resolve_image_path(item.get("gambar", "")) else "-"
            self.admin_tree.insert(
                "",
                tk.END,
                iid=item["id"],
                values=(
                    item["id"],
                    item["nama"],
                    format_rupiah(item["harga"]),
                    item["stok"],
                    has_image,
                ),
            )

        if select_id and self.admin_tree.exists(select_id):
            self.admin_tree.selection_set(select_id)

        count = len(self.products)
        self.product_count_label.config(text=f"Barang: {count}/{storage.MAX_PRODUCTS}")
        self.add_product_btn.config(
            state=tk.NORMAL if count < storage.MAX_PRODUCTS else tk.DISABLED
        )
        self._on_admin_select()

    def _on_admin_select(self, _event=None) -> None:
        selection = self.admin_tree.selection()
        if not selection:
            self.selected_product_label.config(text="Pilih produk pada tabel di atas")
            self.admin_preview_label.config(image="", text="")
            self.remove_image_btn.config(state=tk.DISABLED)
            self._update_admin_stock_buttons(None)
            return
        item = self._get_product(selection[0])
        if item:
            self.selected_product_label.config(
                text=f"Terpilih: [{item['id']}] {item['nama']} | Harga: {format_rupiah(item['harga'])} | Stok: {item['stok']}"
            )
            thumb = self._load_thumbnail(item.get("gambar", ""), size=(42, 42))
            if thumb:
                self.admin_preview_label.config(image=thumb, text="")
                self.remove_image_btn.config(state=tk.NORMAL)
            else:
                self.admin_preview_label.config(image="", text="")
                self.remove_image_btn.config(state=tk.DISABLED)
            self._update_admin_stock_buttons(item["stok"])

    def _update_admin_stock_buttons(self, current_stock: int | None) -> None:
        """Menonaktifkan tombol stok jika hasilnya < 0 atau > MAX_STOCK."""
        for delta, btn in self.quick_stock_buttons.items():
            if current_stock is None:
                btn.config(state=tk.DISABLED)
            elif delta < 0 and current_stock + delta < 0:
                btn.config(state=tk.DISABLED)
            elif delta > 0 and current_stock + delta > storage.MAX_STOCK:
                btn.config(state=tk.DISABLED)
            else:
                btn.config(state=tk.NORMAL)

        add_state = (
            tk.NORMAL
            if current_stock is not None and current_stock < storage.MAX_STOCK
            else tk.DISABLED
        )
        reduce_state = (
            tk.NORMAL if current_stock is not None and current_stock > 0 else tk.DISABLED
        )
        self.add_custom_btn.config(state=add_state)
        self.reduce_custom_btn.config(state=reduce_state)

    def _open_add_product_dialog(self) -> None:
        if len(self.products) >= storage.MAX_PRODUCTS:
            messagebox.showwarning(
                "Batas Maksimal",
                f"Maksimal hanya {storage.MAX_PRODUCTS} barang yang diperbolehkan.",
            )
            return
        AddProductDialog(
            self, on_added=lambda pid: self._refresh_admin_table(select_id=pid)
        )

    def _admin_change_image(self) -> None:
        selection = self.admin_tree.selection()
        if not selection:
            messagebox.showinfo("Info", "Pilih produk pada tabel terlebih dahulu.")
            return

        path = filedialog.askopenfilename(
            parent=self,
            title="Pilih Gambar Produk",
            filetypes=[("Image Files", "*.png *.jpg *.jpeg *.gif *.webp")],
        )
        if not path:
            return

        product_id = selection[0]
        ok, msg = storage.update_product_image(product_id, path)
        messagebox.showinfo("Berhasil", msg) if ok else messagebox.showerror("Gagal", msg)
        self._refresh_admin_table(select_id=product_id)

    def _admin_remove_image(self) -> None:
        selection = self.admin_tree.selection()
        if not selection:
            messagebox.showinfo("Info", "Pilih produk pada tabel terlebih dahulu.")
            return

        product_id = selection[0]
        item = self._get_product(product_id)
        if not item or not item.get("gambar"):
            messagebox.showinfo("Info", "Produk ini belum memiliki gambar.")
            return

        if not messagebox.askyesno(
            "Konfirmasi Hapus Gambar", f"Hapus gambar untuk produk '{item['nama']}'?"
        ):
            return

        ok, msg = storage.remove_product_image(product_id)
        messagebox.showinfo("Berhasil", msg) if ok else messagebox.showerror("Gagal", msg)
        self._refresh_admin_table(select_id=product_id)

    def _admin_delete_product(self) -> None:
        selection = self.admin_tree.selection()
        if not selection:
            messagebox.showinfo("Info", "Pilih produk yang ingin dihapus.")
            return

        product_id = selection[0]
        item = self._get_product(product_id)
        nama = item["nama"] if item else product_id
        if not messagebox.askyesno(
            "Konfirmasi Hapus", f"Hapus produk '{nama}' ({product_id})?"
        ):
            return

        ok, msg = storage.delete_product(product_id)
        messagebox.showinfo("Berhasil", msg) if ok else messagebox.showerror("Gagal", msg)
        self.cart.pop(product_id, None)
        self._refresh_admin_table()

    def _admin_adjust_stock(self, delta: int) -> None:
        selection = self.admin_tree.selection()
        if not selection:
            messagebox.showinfo("Info", "Pilih produk pada tabel terlebih dahulu.")
            return

        product_id = selection[0]
        ok, msg = storage.adjust_stock(product_id, delta)
        if not ok:
            messagebox.showwarning("Gagal", msg)
        self._refresh_admin_table(select_id=product_id)

    def _admin_adjust_custom(self, sign: int) -> None:
        raw = self.stock_amount_entry.get().strip()
        if not raw.isdigit() or int(raw) <= 0:
            messagebox.showerror(
                "Input Tidak Valid", "Masukkan jumlah stok berupa angka bulat > 0."
            )
            return
        self._admin_adjust_stock(sign * int(raw))
        self.stock_amount_entry.delete(0, tk.END)

    def _admin_update_price(self) -> None:
        selection = self.admin_tree.selection()
        if not selection:
            messagebox.showinfo("Info", "Pilih produk pada tabel terlebih dahulu.")
            return

        raw = self.price_update_entry.get().strip()
        if not raw.isdigit() or int(raw) <= 0:
            messagebox.showerror(
                "Input Tidak Valid", "Masukkan harga baru berupa angka bulat > 0."
            )
            return

        product_id = selection[0]
        ok, msg = storage.update_price(product_id, int(raw))
        if ok:
            self.price_update_entry.delete(0, tk.END)
            messagebox.showinfo("Berhasil", msg)
        else:
            messagebox.showerror("Gagal", msg)
        self._refresh_admin_table(select_id=product_id)

    def _admin_update_name(self) -> None:
        selection = self.admin_tree.selection()
        if not selection:
            messagebox.showinfo("Info", "Pilih produk pada tabel terlebih dahulu.")
            return

        new_name = self.name_update_entry.get().strip()
        if not new_name:
            messagebox.showerror("Input Tidak Valid", "Nama produk tidak boleh kosong.")
            return

        product_id = selection[0]
        ok, msg = storage.update_product_name(product_id, new_name)
        if ok:
            self.name_update_entry.delete(0, tk.END)
            messagebox.showinfo("Berhasil", msg)
        else:
            messagebox.showerror("Gagal", msg)
        self._refresh_admin_table(select_id=product_id)


if __name__ == "__main__":
    app = VendingMachineApp()
    app.mainloop()
