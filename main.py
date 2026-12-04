import tkinter as tk
from tkinter import messagebox, ttk
from typing import Any

import storage


def format_rupiah(nominal: int) -> str:
    """Memformat angka menjadi string Rupiah, contoh: Rp3.000."""
    return f"Rp{nominal:,}".replace(",", ".")


def parse_angka(teks: str) -> int | None:
    """REVISI: mengubah teks input menjadi bilangan bulat >= 0 secara aman.

    - Mengizinkan pemisah ribuan titik, contoh "10.000" -> 10000.
    - Hanya menerima angka 0-9 (karakter seperti "²" atau "-5" ditolak).
    - Mengembalikan None jika input tidak valid, sehingga program tidak crash.
    """
    bersih = teks.strip().replace(".", "")
    if bersih == "" or not all(c in "0123456789" for c in bersih):
        return None
    return int(bersih)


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
        password = self.password_entry.get()  # REVISI: password tidak di-strip

        if not username or not password:
            messagebox.showwarning(
                "Data Belum Lengkap", "Username dan password wajib diisi.", parent=self
            )
            return

        if storage.verify_admin(username, password):
            self.destroy()
            self.on_success()
        else:
            messagebox.showerror(
                "Login Gagal", "Username atau password admin salah.", parent=self
            )


class VendingMachineApp(tk.Tk):
    """Aplikasi GUI Vending Machine dengan mode Pembeli dan Admin."""

    def __init__(self) -> None:
        super().__init__()
        self.title("Vending Machine")
        self.geometry("920x580")
        self.minsize(820, 520)

        self.is_admin = False
        self.cart: dict[str, int] = {}
        self.products: list[dict[str, Any]] = []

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
        for widget in self.content_frame.winfo_children():
            widget.destroy()

    def _load_products(self) -> None:
        self.products = storage.load_data()["produk"]

    def _get_product(self, product_id: str) -> dict[str, Any] | None:
        return next((item for item in self.products if item["id"] == product_id), None)

    # ==================== MODE PEMBELI ====================

    def show_buyer_view(self) -> None:
        self._clear_content()
        self._load_products()
        self.mode_label.config(text="Mode: Pembeli")
        self.auth_button.config(text="Login Admin")

        self.content_frame.columnconfigure(0, weight=3)
        self.content_frame.columnconfigure(1, weight=2)
        self.content_frame.rowconfigure(0, weight=1)

        # Panel Kiri: Daftar Produk
        left_frame = ttk.LabelFrame(self.content_frame, text="Pilih Produk", padding=10)
        left_frame.grid(row=0, column=0, sticky="nsew", padx=(0, 10))

        self.products_grid = ttk.Frame(left_frame)
        self.products_grid.pack(fill=tk.BOTH, expand=True)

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

    def _render_product_cards(self) -> None:
        for widget in self.products_grid.winfo_children():
            widget.destroy()

        cols = 2
        for c in range(cols):
            self.products_grid.columnconfigure(c, weight=1)

        for idx, item in enumerate(self.products):
            row, col = divmod(idx, cols)
            card = ttk.Frame(self.products_grid, padding=10, relief=tk.GROOVE, borderwidth=1)
            card.grid(row=row, column=col, sticky="nsew", padx=5, pady=5)

            in_cart = self.cart.get(item["id"], 0)
            remaining = item["stok"] - in_cart

            ttk.Label(
                card,
                text=f"[{item['id']}] {item['nama']}",
                font=("Segoe UI", 10, "bold"),
            ).pack(anchor=tk.W)
            ttk.Label(card, text=format_rupiah(item["harga"])).pack(anchor=tk.W, pady=2)

            # REVISI: tampilkan sisa stok yang benar-benar masih bisa dibeli
            if item["stok"] <= 0:
                stok_text = "STOK HABIS"
            elif in_cart > 0:
                stok_text = f"Sisa: {remaining} (di keranjang: {in_cart})"
            else:
                stok_text = f"Stok: {item['stok']}"
            ttk.Label(card, text=stok_text).pack(anchor=tk.W, pady=(0, 6))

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
                "", tk.END, iid=product_id, values=(item["nama"], qty, format_rupiah(subtotal))
            )

        self.total_label.config(text=f"Total: {format_rupiah(self._calculate_total())}")

    def _add_payment(self, nominal: int) -> None:
        current = parse_angka(self.payment_entry.get()) or 0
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

        paid = parse_angka(self.payment_entry.get())
        if paid is None:
            messagebox.showerror(
                "Input Tidak Valid", "Masukkan nominal uang dalam angka bulat positif."
            )
            return

        total = self._calculate_total()
        if paid < total:
            kurang = total - paid
            messagebox.showwarning(
                "Uang Kurang", f"Uang Anda masih kurang {format_rupiah(kurang)}."
            )
            return

        ok, msg = storage.process_purchase(self.cart)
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

        messagebox.showinfo("Pembelian Berhasil", "\n".join(receipt_lines))

    # ==================== MODE ADMIN ====================

    def show_admin_view(self) -> None:
        self._clear_content()
        self._load_products()
        self.mode_label.config(text="Mode: Admin")
        self.auth_button.config(text="Logout")

        admin_frame = ttk.LabelFrame(
            self.content_frame, text="Kelola Stok Produk (Admin)", padding=12
        )
        admin_frame.pack(fill=tk.BOTH, expand=True)
        admin_frame.rowconfigure(0, weight=1)
        admin_frame.columnconfigure(0, weight=1)

        columns = ("id", "nama", "harga", "stok")
        self.admin_tree = ttk.Treeview(
            admin_frame, columns=columns, show="headings", height=12
        )
        self.admin_tree.heading("id", text="Kode")
        self.admin_tree.heading("nama", text="Nama Produk")
        self.admin_tree.heading("harga", text="Harga")
        self.admin_tree.heading("stok", text="Stok Saat Ini")

        self.admin_tree.column("id", width=80, anchor=tk.CENTER)
        self.admin_tree.column("nama", width=260, anchor=tk.W)
        self.admin_tree.column("harga", width=140, anchor=tk.E)
        self.admin_tree.column("stok", width=120, anchor=tk.CENTER)
        self.admin_tree.grid(row=0, column=0, sticky="nsew")
        self.admin_tree.bind("<<TreeviewSelect>>", self._on_admin_select)

        control_frame = ttk.LabelFrame(
            admin_frame, text="Ubah Stok Produk Terpilih", padding=10
        )
        control_frame.grid(row=1, column=0, sticky="ew", pady=(12, 0))

        self.selected_product_label = ttk.Label(
            control_frame,
            text="Pilih produk pada tabel di atas",
            font=("Segoe UI", 10, "bold"),
        )
        self.selected_product_label.pack(anchor=tk.W, pady=(0, 8))

        quick_frame = ttk.Frame(control_frame)
        quick_frame.pack(fill=tk.X, pady=(0, 8))
        ttk.Label(quick_frame, text="Aksi Cepat:").pack(side=tk.LEFT, padx=(0, 8))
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
        custom_frame.pack(fill=tk.X)
        ttk.Label(custom_frame, text="Jumlah Custom:").pack(side=tk.LEFT, padx=(0, 8))
        self.stock_amount_entry = ttk.Entry(custom_frame, width=12)
        self.stock_amount_entry.pack(side=tk.LEFT, padx=(0, 8))
        ttk.Button(
            custom_frame,
            text="Tambah Stok",
            command=lambda: self._admin_adjust_custom(1),
        ).pack(side=tk.LEFT, padx=(0, 4))
        self.reduce_custom_btn = ttk.Button(
            custom_frame,
            text="Kurangi Stok",
            command=lambda: self._admin_adjust_custom(-1),
        )
        self.reduce_custom_btn.pack(side=tk.LEFT)

        self._refresh_admin_table()

    def _refresh_admin_table(self, select_id: str | None = None) -> None:
        self._load_products()
        for row in self.admin_tree.get_children():
            self.admin_tree.delete(row)

        for item in self.products:
            self.admin_tree.insert(
                "",
                tk.END,
                iid=item["id"],
                values=(
                    item["id"],
                    item["nama"],
                    format_rupiah(item["harga"]),
                    item["stok"],
                ),
            )

        if select_id and self.admin_tree.exists(select_id):
            self.admin_tree.selection_set(select_id)
            self._on_admin_select()
        else:
            self._on_admin_select()

    def _on_admin_select(self, _event=None) -> None:
        selection = self.admin_tree.selection()
        if not selection:
            self.selected_product_label.config(text="Pilih produk pada tabel di atas")
            self._update_admin_stock_buttons(None)
            return
        item = self._get_product(selection[0])
        if item:
            self.selected_product_label.config(
                text=f"Terpilih: [{item['id']}] {item['nama']} (Stok: {item['stok']})"
            )
            self._update_admin_stock_buttons(item["stok"])

    def _update_admin_stock_buttons(self, current_stock: int | None) -> None:
        """Menonaktifkan tombol pengurangan stok jika hasilnya akan kurang dari 0."""
        for delta, btn in self.quick_stock_buttons.items():
            if delta < 0 and (current_stock is None or current_stock + delta < 0):
                btn.config(state=tk.DISABLED)
            else:
                btn.config(state=tk.NORMAL)

        reduce_state = (
            tk.NORMAL if current_stock is not None and current_stock > 0 else tk.DISABLED
        )
        self.reduce_custom_btn.config(state=reduce_state)

    def _admin_adjust_stock(self, delta: int) -> bool:
        selection = self.admin_tree.selection()
        if not selection:
            messagebox.showinfo("Info", "Pilih produk pada tabel terlebih dahulu.")
            return False

        product_id = selection[0]
        ok, msg = storage.adjust_stock(product_id, delta)
        if not ok:
            messagebox.showwarning("Gagal", msg)
        self._refresh_admin_table(select_id=product_id)
        return ok

    def _admin_adjust_custom(self, sign: int) -> None:
        jumlah = parse_angka(self.stock_amount_entry.get())
        if jumlah is None or jumlah <= 0:
            messagebox.showerror(
                "Input Tidak Valid", "Masukkan jumlah stok berupa angka bulat > 0."
            )
            return
        # REVISI: input hanya dikosongkan jika perubahan stok berhasil
        if self._admin_adjust_stock(sign * jumlah):
            self.stock_amount_entry.delete(0, tk.END)


if __name__ == "__main__":
    app = VendingMachineApp()
    app.mainloop()
