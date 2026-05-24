import customtkinter as ctk
from tkinter import messagebox, ttk
from datetime import datetime

class ShopGUI:
    def __init__(self, parent, db, pelanggan, logout_callback):
        self.parent = parent
        self.db = db
        self.pelanggan = pelanggan
        self.logout_callback = logout_callback
        self.cart = []  # List of (barang_id, nama, harga, jumlah)
        
        for widget in self.parent.winfo_children():
            widget.destroy()
        
        self.setup_ui()
        self.load_barang()
    
    def setup_ui(self):
        self.parent.grid_columnconfigure(1, weight=1)
        self.parent.grid_rowconfigure(0, weight=1)
        
        # Sidebar
        self.create_sidebar()
        
        # Main content
        self.create_main_content()
    
    def create_sidebar(self):
        sidebar = ctk.CTkFrame(self.parent, width=280, corner_radius=0)
        sidebar.grid(row=0, column=0, sticky="nsew")
        sidebar.grid_rowconfigure(10, weight=1)
        
        # Logo
        logo = ctk.CTkLabel(sidebar, text="🏪 TOKO ONLINE", 
                           font=ctk.CTkFont(size=24, weight="bold"))
        logo.grid(row=0, column=0, padx=20, pady=30)
        
        # Info Pelanggan
        if self.pelanggan:
            saldo = self.db.get_pelanggan_by_id(self.pelanggan[0])[7]
            info_text = f"👤 {self.pelanggan[3]}\n💰 Saldo: Rp {saldo:,.0f}"
        else:
            info_text = "👤 Tamu\n💰 Belum login"
        
        info_label = ctk.CTkLabel(sidebar, text=info_text, 
                                 font=ctk.CTkFont(size=14), justify="left")
        info_label.grid(row=1, column=0, padx=20, pady=10)
        
        # Navigation
        nav_buttons = [
            ("🛍️ Semua Barang", self.load_barang),
            ("📚 Kategori", self.show_kategori),
            ("🛒 Keranjang", self.show_cart),
            ("📜 Riwayat Transaksi", self.show_transaksi)
        ]
        
        for i, (text, cmd) in enumerate(nav_buttons, start=2):
            btn = ctk.CTkButton(sidebar, text=text, command=cmd, 
                               height=45, corner_radius=10)
            btn.grid(row=i, column=0, padx=20, pady=5, sticky="ew")
        
        # Search
        search_frame = ctk.CTkFrame(sidebar)
        search_frame.grid(row=6, column=0, padx=20, pady=20, sticky="ew")
        
        ctk.CTkLabel(search_frame, text="🔍 Cari Barang").pack(anchor="w")
        self.search_entry = ctk.CTkEntry(search_frame, placeholder_text="Nama barang...")
        self.search_entry.pack(fill="x", pady=(5, 5))
        
        search_btn = ctk.CTkButton(search_frame, text="Cari", command=self.search_barang)
        search_btn.pack(fill="x")
        
        # Top Up Saldo (if logged in)
        if self.pelanggan:
            topup_btn = ctk.CTkButton(sidebar, text="💰 Top Up Saldo", 
                                     command=self.show_topup,
                                     fg_color="green", hover_color="darkgreen",
                                     height=40)
            topup_btn.grid(row=8, column=0, padx=20, pady=10, sticky="ew")
        
        # Logout
        logout_btn = ctk.CTkButton(sidebar, text="🚪 Logout", 
                                  command=self.logout_callback,
                                  fg_color="red", hover_color="darkred",
                                  height=40)
        logout_btn.grid(row=10, column=0, padx=20, pady=20, sticky="ew")
    
    def create_main_content(self):
        self.main_frame = ctk.CTkFrame(self.parent, corner_radius=10)
        self.main_frame.grid(row=0, column=1, padx=20, pady=20, sticky="nsew")
        self.main_frame.grid_columnconfigure(0, weight=1)
        self.main_frame.grid_rowconfigure(1, weight=1)
        
        # Title
        self.title_label = ctk.CTkLabel(self.main_frame, text="🛍️ Daftar Barang", 
                                       font=ctk.CTkFont(size=28, weight="bold"))
        self.title_label.grid(row=0, column=0, pady=(0, 20), sticky="w")
        
        # Products container
        self.barang_frame = ctk.CTkScrollableFrame(self.main_frame)
        self.barang_frame.grid(row=1, column=0, sticky="nsew")
        self.barang_frame.grid_columnconfigure((0,1,2), weight=1)
    
    def load_barang(self, kategori=None, search=None):
        for widget in self.barang_frame.winfo_children():
            widget.destroy()
        
        if kategori:
            barang_list = self.db.get_all_barang(kategori=kategori)
        elif search:
            barang_list = self.db.get_all_barang(search=search)
        else:
            barang_list = self.db.get_all_barang()
        
        if not barang_list:
            empty_label = ctk.CTkLabel(self.barang_frame, 
                                      text="Tidak ada barang tersedia",
                                      font=ctk.CTkFont(size=18))
            empty_label.grid(row=0, column=0, pady=50)
            return
        
        row = 0
        col = 0
        
        for barang in barang_list:
            card = self.create_barang_card(barang)
            card.grid(row=row, column=col, padx=10, pady=10, sticky="nsew")
            
            col += 1
            if col >= 3:
                col = 0
                row += 1
    
    def create_barang_card(self, barang):
        card = ctk.CTkFrame(self.barang_frame, corner_radius=15)
        card.configure(width=300, height=380)
        card.pack_propagate(False)
        
        # Image placeholder
        image_frame = ctk.CTkFrame(card, height=180, corner_radius=10)
        image_frame.pack(fill="x", padx=10, pady=10)
        
        icon = "📦" if barang[2] == "Elektronik" else "👕" if barang[2] == "Fashion" else "📚" if barang[2] == "Buku" else "💍"
        icon_label = ctk.CTkLabel(image_frame, text=icon, font=ctk.CTkFont(size=50))
        icon_label.pack(expand=True)
        
        # Info
        ctk.CTkLabel(card, text=barang[2], font=ctk.CTkFont(size=11)).pack()
        ctk.CTkLabel(card, text=barang[1], font=ctk.CTkFont(size=16, weight="bold")).pack(pady=(0, 5))
        
        # Harga
        ctk.CTkLabel(card, text=f"Rp {barang[4]:,.0f}", 
                    font=ctk.CTkFont(size=20, weight="bold"),
                    text_color="green").pack()
        
        # Stok
        stok_text = f"Stok: {barang[5]}" if barang[5] > 0 else "Stok Habis"
        stok_color = "green" if barang[5] > 0 else "red"
        ctk.CTkLabel(card, text=stok_text, font=ctk.CTkFont(size=12), 
                    text_color=stok_color).pack(pady=(5, 10))
        
        # Kode Barang
        ctk.CTkLabel(card, text=f"Kode: {barang[1]}", font=ctk.CTkFont(size=10)).pack()
        
        # Add to cart
        if barang[5] > 0:
            qty_frame = ctk.CTkFrame(card)
            qty_frame.pack(pady=10)
            
            ctk.CTkLabel(qty_frame, text="Jml:").pack(side="left", padx=5)
            
            qty_var = ctk.StringVar(value="1")
            qty_entry = ctk.CTkEntry(qty_frame, width=50, textvariable=qty_var)
            qty_entry.pack(side="left", padx=5)
            
            buy_btn = ctk.CTkButton(card, text="➕ Tambah ke Keranjang", 
                                   command=lambda b=barang, q=qty_var: self.add_to_cart(b, q),
                                   height=35)
            buy_btn.pack(pady=(0, 10), padx=10, fill="x")
        else:
            ctk.CTkButton(card, text="Stok Habis", state="disabled",
                         height=35).pack(pady=(0, 10), padx=10, fill="x")
        
        return card
    
    def add_to_cart(self, barang, qty_var):
        if not self.pelanggan:
            messagebox.showinfo("Info", "Silakan login terlebih dahulu")
            return
        
        try:
            jumlah = int(qty_var.get())
            if jumlah <= 0:
                raise ValueError
        except:
            messagebox.showerror("Error", "Jumlah harus angka positif")
            return
        
        if jumlah > barang[5]:
            messagebox.showerror("Error", f"Stok tidak cukup. Maksimal {barang[5]}")
            return
        
        # Add to cart list
        for item in self.cart:
            if item[0] == barang[0]:
                item[3] += jumlah
                messagebox.showinfo("Berhasil", f"{barang[2]} ditambahkan ke keranjang!")
                return
        
        self.cart.append([barang[0], barang[2], barang[4], jumlah])
        messagebox.showinfo("Berhasil", f"{barang[2]} ditambahkan ke keranjang!")
    
    def show_cart(self):
        if not self.pelanggan:
            messagebox.showinfo("Info", "Silakan login untuk melihat keranjang")
            return
        
        cart_window = ctk.CTkToplevel(self.parent)
        cart_window.title("🛒 Keranjang Belanja")
        cart_window.geometry("800x600")
        cart_window.grab_set()
        
        ctk.CTkLabel(cart_window, text="🛒 Keranjang Belanja", 
                    font=ctk.CTkFont(size=24, weight="bold")).pack(pady=20)
        
        if not self.cart:
            ctk.CTkLabel(cart_window, text="Keranjang kosong", 
                        font=ctk.CTkFont(size=16)).pack(expand=True)
            return
        
        # Cart items
        cart_frame = ctk.CTkScrollableFrame(cart_window)
        cart_frame.pack(fill="both", expand=True, padx=20, pady=10)
        
        total = 0
        
        for i, item in enumerate(self.cart):
            barang_id, nama, harga, jumlah = item
            subtotal = harga * jumlah
            total += subtotal
            
            item_frame = ctk.CTkFrame(cart_frame, corner_radius=10)
            item_frame.pack(fill="x", pady=5)
            
            info_frame = ctk.CTkFrame(item_frame)
            info_frame.pack(side="left", fill="both", expand=True, padx=10, pady=10)
            
            ctk.CTkLabel(info_frame, text=nama, font=ctk.CTkFont(weight="bold")).pack(anchor="w")
            ctk.CTkLabel(info_frame, text=f"Harga: Rp {harga:,.0f}").pack(anchor="w")
            ctk.CTkLabel(info_frame, text=f"Jumlah: {jumlah}").pack(anchor="w")
            ctk.CTkLabel(info_frame, text=f"Subtotal: Rp {subtotal:,.0f}", 
                        text_color="green").pack(anchor="w")
            
            # Remove button
            remove_btn = ctk.CTkButton(item_frame, text="Hapus", width=80,
                                      command=lambda idx=i: self.remove_from_cart(idx, cart_window))
            remove_btn.pack(side="right", padx=10, pady=10)
        
        # Total and checkout
        checkout_frame = ctk.CTkFrame(cart_window)
        checkout_frame.pack(fill="x", padx=20, pady=20)
        
        ctk.CTkLabel(checkout_frame, text=f"Total: Rp {total:,.0f}", 
                    font=ctk.CTkFont(size=20, weight="bold"),
                    text_color="green").pack(side="left", padx=20)
        
        checkout_btn = ctk.CTkButton(checkout_frame, text="Checkout", 
                                    command=lambda: self.checkout(cart_window),
                                    height=45, width=150)
        checkout_btn.pack(side="right", padx=20)
    
    def remove_from_cart(self, index, window):
        del self.cart[index]
        window.destroy()
        self.show_cart()
    
    def checkout(self, cart_window):
        if not self.cart:
            messagebox.showwarning("Warning", "Keranjang kosong")
            return
        
        # Hitung total
        total = sum(item[2] * item[3] for item in self.cart)
        
        # Cek saldo
        pelanggan = self.db.get_pelanggan_by_id(self.pelanggan[0])
        if pelanggan[7] < total:
            messagebox.showerror("Error", f"Saldo tidak cukup! Saldo: Rp {pelanggan[7]:,.0f}")
            return
        
        # Konfirmasi
        if not messagebox.askyesno("Konfirmasi", f"Total belanja: Rp {total:,.0f}\nLanjutkan checkout?"):
            return
        
        # Metode pembayaran
        payment_window = ctk.CTkToplevel(cart_window)
        payment_window.title("Metode Pembayaran")
        payment_window.geometry("400x300")
        
        ctk.CTkLabel(payment_window, text="Metode Pembayaran", 
                    font=ctk.CTkFont(size=20, weight="bold")).pack(pady=30)
        
        metode_var = ctk.StringVar(value="Saldo")
        
        for metode in ["Saldo", "Transfer Bank", "COD"]:
            ctk.CTkRadioButton(payment_window, text=metode, 
                              variable=metode_var, value=metode).pack(pady=5)
        
        def process_payment():
            # Prepare items for database
            items = [(item[0], item[3], item[2]) for item in self.cart]
            
            success, result = self.db.create_transaksi(
                self.pelanggan[0], 
                items, 
                metode_var.get()
            )
            
            if success:
                messagebox.showinfo("Berhasil", f"Transaksi berhasil!\nKode Transaksi: {result}")
                self.cart = []  # Clear cart
                payment_window.destroy()
                cart_window.destroy()
                self.refresh_ui()
            else:
                messagebox.showerror("Error", result)
        
        confirm_btn = ctk.CTkButton(payment_window, text="Bayar", 
                                   command=process_payment, height=40)
        confirm_btn.pack(pady=20)
    
    def show_transaksi(self):
        if not self.pelanggan:
            messagebox.showinfo("Info", "Silakan login untuk melihat riwayat")
            return
        
        trans_window = ctk.CTkToplevel(self.parent)
        trans_window.title("📜 Riwayat Transaksi")
        trans_window.geometry("900x600")
        
        ctk.CTkLabel(trans_window, text="📜 Riwayat Transaksi", 
                    font=ctk.CTkFont(size=24, weight="bold")).pack(pady=20)
        
        transaksi_list = self.db.get_transaksi_pelanggan(self.pelanggan[0])
        
        if not transaksi_list:
            ctk.CTkLabel(trans_window, text="Belum ada transaksi", 
                        font=ctk.CTkFont(size=16)).pack(expand=True)
            return
        
        scroll_frame = ctk.CTkScrollableFrame(trans_window)
        scroll_frame.pack(fill="both", expand=True, padx=20, pady=10)
        
        for trans in transaksi_list:
            trans_frame = ctk.CTkFrame(scroll_frame, corner_radius=10)
            trans_frame.pack(fill="x", pady=10)
            
            # Header
            header = ctk.CTkFrame(trans_frame)
            header.pack(fill="x", padx=10, pady=10)
            
            ctk.CTkLabel(header, text=trans[1],  # Kode transaksi
                        font=ctk.CTkFont(weight="bold")).pack(side="left", padx=10)
            ctk.CTkLabel(header, text=trans[5],  # Status
                        text_color="green").pack(side="right", padx=10)
            
            # Details
            details = ctk.CTkFrame(trans_frame)
            details.pack(fill="x", padx=10, pady=(0, 10))
            
            ctk.CTkLabel(details, text=f"Tanggal: {trans[3]}").pack(anchor="w")
            ctk.CTkLabel(details, text=f"Total: Rp {trans[4]:,.0f}").pack(anchor="w")
            ctk.CTkLabel(details, text=f"Metode: {trans[6]}").pack(anchor="w")
            
            # Show items
            items = self.db.get_detail_transaksi(trans[0])
            if items:
                items_label = ctk.CTkLabel(details, text="Item:", font=ctk.CTkFont(weight="bold"))
                items_label.pack(anchor="w", pady=(10, 0))
                
                for item in items:
                    ctk.CTkLabel(details, text=f"  • {item[6]} x {item[3]} = Rp {item[5]:,.0f}",
                                font=ctk.CTkFont(size=12)).pack(anchor="w")
    
    def show_kategori(self):
        kategori_list = self.db.get_kategori_barang()
        
        kat_window = ctk.CTkToplevel(self.parent)
        kat_window.title("Kategori Barang")
        kat_window.geometry("300x400")
        
        ctk.CTkLabel(kat_window, text="📚 Kategori", 
                    font=ctk.CTkFont(size=20, weight="bold")).pack(pady=20)
        
        all_btn = ctk.CTkButton(kat_window, text="Semua Barang", 
                               command=lambda: [self.load_barang(), kat_window.destroy()])
        all_btn.pack(pady=10, padx=20, fill="x")
        
        for kat in kategori_list:
            btn = ctk.CTkButton(kat_window, text=kat, 
                               command=lambda k=kat: [self.load_barang(kategori=k), kat_window.destroy()])
            btn.pack(pady=5, padx=20, fill="x")
    
    def search_barang(self):
        keyword = self.search_entry.get()
        if keyword:
            self.load_barang(search=keyword)
            self.title_label.configure(text=f"🔍 Hasil: '{keyword}'")
        else:
            self.load_barang()
            self.title_label.configure(text="🛍️ Semua Barang")
    
    def show_topup(self):
        topup_window = ctk.CTkToplevel(self.parent)
        topup_window.title("Top Up Saldo")
        topup_window.geometry("400x350")
        
        ctk.CTkLabel(topup_window, text="💰 Top Up Saldo", 
                    font=ctk.CTkFont(size=24, weight="bold")).pack(pady=30)
        
        pelanggan = self.db.get_pelanggan_by_id(self.pelanggan[0])
        ctk.CTkLabel(topup_window, text=f"Saldo saat ini: Rp {pelanggan[7]:,.0f}",
                    font=ctk.CTkFont(size=14)).pack(pady=10)
        
        ctk.CTkLabel(topup_window, text="Nominal Top Up:").pack()
        amount_entry = ctk.CTkEntry(topup_window, placeholder_text="Masukkan nominal", 
                                   height=40, width=250)
        amount_entry.pack(pady=10)
        
        quick_amounts = [50000, 100000, 250000, 500000]
        quick_frame = ctk.CTkFrame(topup_window)
        quick_frame.pack(pady=10)
        
        for amt in quick_amounts:
            btn = ctk.CTkButton(quick_frame, text=f"Rp {amt:,.0f}", 
                               command=lambda a=amt: amount_entry.delete(0, 'end') or amount_entry.insert(0, str(a)),
                               width=80)
            btn.pack(side="left", padx=5)
        
        def process_topup():
            try:
                jumlah = int(amount_entry.get())
                if jumlah <= 0:
                    raise ValueError
                
                if self.db.topup_saldo(self.pelanggan[0], jumlah):
                    messagebox.showinfo("Berhasil", f"Top up Rp {jumlah:,.0f} berhasil!")
                    topup_window.destroy()
                    self.refresh_ui()
                else:
                    messagebox.showerror("Error", "Gagal top up")
            except:
                messagebox.showerror("Error", "Nominal tidak valid")
        
        confirm_btn = ctk.CTkButton(topup_window, text="Top Up", 
                                   command=process_topup, height=40, width=200)
        confirm_btn.pack(pady=20)
    
    def refresh_ui(self):
        self.setup_ui()
        self.load_barang()

    def show_transaksi(self):
        if not self.pelanggan:
            messagebox.showinfo("Info", "Silakan login untuk melihat riwayat")
            return
        
        trans_window = ctk.CTkToplevel(self.parent)
        trans_window.title("📜 Riwayat Transaksi")
        trans_window.geometry("900x600")
        
        ctk.CTkLabel(trans_window, text="📜 Riwayat Transaksi", 
                    font=ctk.CTkFont(size=24, weight="bold")).pack(pady=20)
        
        transaksi_list = self.db.get_transaksi_pelanggan(self.pelanggan[0])
        
        if not transaksi_list:
            ctk.CTkLabel(trans_window, text="Belum ada transaksi", 
                        font=ctk.CTkFont(size=16)).pack(expand=True)
            return
        
        scroll_frame = ctk.CTkScrollableFrame(trans_window)
        scroll_frame.pack(fill="both", expand=True, padx=20, pady=10)
        
        for trans in transaksi_list:
            trans_frame = ctk.CTkFrame(scroll_frame, corner_radius=10)
            trans_frame.pack(fill="x", pady=10)
            
            # Header
            header = ctk.CTkFrame(trans_frame)
            header.pack(fill="x", padx=10, pady=10)
            
            ctk.CTkLabel(header, text=trans[1],  # Kode transaksi
                        font=ctk.CTkFont(weight="bold")).pack(side="left", padx=10)
            ctk.CTkLabel(header, text=trans[5],  # Status
                        text_color="green").pack(side="right", padx=10)
            
            # Details
            details = ctk.CTkFrame(trans_frame)
            details.pack(fill="x", padx=10, pady=(0, 10))
            
            ctk.CTkLabel(details, text=f"Tanggal: {trans[3]}").pack(anchor="w")
            ctk.CTkLabel(details, text=f"Total: Rp {trans[4]:,.0f}").pack(anchor="w")
            ctk.CTkLabel(details, text=f"Metode: {trans[6]}").pack(anchor="w")
            
            # Show items
            items = self.db.get_detail_transaksi(trans[0])
            if items:
                items_label = ctk.CTkLabel(details, text="Item:", font=ctk.CTkFont(weight="bold"))
                items_label.pack(anchor="w", pady=(10, 0))
                
                for item in items:
                    ctk.CTkLabel(details, text=f"  • {item[6]} x {item[3]} = Rp {item[5]:,.0f}",
                                font=ctk.CTkFont(size=12)).pack(anchor="w")