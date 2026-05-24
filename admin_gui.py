import customtkinter as ctk
from tkinter import messagebox, ttk

class AdminGUI:
    def __init__(self, parent, db):
        self.parent = parent
        self.db = db
        
        self.admin_window = ctk.CTkToplevel(parent)
        self.admin_window.title("Admin Panel - TokoKu")
        self.admin_window.geometry("1200x700")
        
        self.setup_ui()
        self.load_products_admin()
    
    def setup_ui(self):
        # Tab view
        self.tabview = ctk.CTkTabview(self.admin_window)
        self.tabview.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Tabs
        self.tabview.add("📦 Kelola Produk")
        self.tabview.add("👥 Kelola User")
        self.tabview.add("📊 Laporan")
        
        self.setup_products_tab()
        self.setup_users_tab()
        self.setup_reports_tab()
    
    def setup_products_tab(self):
        products_tab = self.tabview.tab("📦 Kelola Produk")
        products_tab.grid_columnconfigure(0, weight=1)
        
        # Add product form
        form_frame = ctk.CTkFrame(products_tab)
        form_frame.grid(row=0, column=0, padx=20, pady=20, sticky="ew")
        
        ctk.CTkLabel(form_frame, text="Tambah Produk Baru", 
                    font=ctk.CTkFont(size=18, weight="bold")).grid(row=0, column=0, columnspan=2, pady=10)
        
        fields = [
            ("Nama Produk:", "name"),
            ("Kategori:", "category"),
            ("Harga (Rp):", "price"),
            ("Stok:", "stock"),
            ("Deskripsi:", "description")
        ]
        
        self.product_entries = {}
        
        for i, (label_text, field_name) in enumerate(fields, start=1):
            ctk.CTkLabel(form_frame, text=label_text).grid(row=i, column=0, padx=10, pady=5, sticky="w")
            
            if field_name == "description":
                entry = ctk.CTkTextbox(form_frame, height=80, width=300)
            else:
                entry = ctk.CTkEntry(form_frame, width=300)
            
            entry.grid(row=i, column=1, padx=10, pady=5)
            self.product_entries[field_name] = entry
        
        add_btn = ctk.CTkButton(form_frame, text="Tambah Produk", 
                               command=self.add_product)
        add_btn.grid(row=6, column=0, columnspan=2, pady=20)
        
        # Products list
        self.products_tree = ttk.Treeview(products_tab, height=15)
        self.products_tree.grid(row=1, column=0, padx=20, pady=10, sticky="nsew")
        
        columns = ("ID", "Nama", "Kategori", "Harga", "Stok", "Rating")
        self.products_tree['columns'] = columns
        self.products_tree['show'] = 'headings'
        
        for col in columns:
            self.products_tree.heading(col, text=col)
            self.products_tree.column(col, width=100)
        
        scrollbar = ttk.Scrollbar(products_tab, orient="vertical", command=self.products_tree.yview)
        scrollbar.grid(row=1, column=1, sticky="ns")
        self.products_tree.configure(yscrollcommand=scrollbar.set)
    
    def load_products_admin(self):
        for item in self.products_tree.get_children():
            self.products_tree.delete(item)
        
        products = self.db.get_products()
        for product in products:
            self.products_tree.insert("", "end", values=(
                product[0], product[1], product[2], 
                f"Rp {product[3]:,.0f}", product[4], f"⭐ {product[7]}"
            ))
    
    def add_product(self):
        name = self.product_entries['name'].get()
        category = self.product_entries['category'].get()
        
        try:
            price = float(self.product_entries['price'].get())
            stock = int(self.product_entries['stock'].get())
        except:
            messagebox.showerror("Error", "Harga dan stok harus angka")
            return
        
        description = self.product_entries['description'].get("1.0", "end-1c")
        
        self.db.cursor.execute('''
            INSERT INTO products (name, category, price, stock, description, seller_id, rating, created_at)
            VALUES (?, ?, ?, ?, ?, 1, 0, datetime('now'))
        ''', (name, category, price, stock, description))
        
        self.db.conn.commit()
        messagebox.showinfo("Berhasil", "Produk berhasil ditambahkan")
        self.load_products_admin()
        
        # Clear form
        for entry in self.product_entries.values():
            if isinstance(entry, ctk.CTkEntry):
                entry.delete(0, 'end')
            else:
                entry.delete("1.0", "end")
    
    def setup_users_tab(self):
        users_tab = self.tabview.tab("👥 Kelola User")
        
        # Users list
        self.users_tree = ttk.Treeview(users_tab, height=20)
        self.users_tree.pack(fill="both", expand=True, padx=20, pady=20)
        
        columns = ("ID", "Username", "Nama", "Email", "Telepon", "Saldo")
        self.users_tree['columns'] = columns
        self.users_tree['show'] = 'headings'
        
        for col in columns:
            self.users_tree.heading(col, text=col)
            self.users_tree.column(col, width=120)
        
        # Load users
        self.db.cursor.execute("SELECT id, username, full_name, email, phone, balance FROM users")
        users = self.db.cursor.fetchall()
        
        for user in users:
            self.users_tree.insert("", "end", values=user)
    
    def setup_reports_tab(self):
        reports_tab = self.tabview.tab("📊 Laporan")
        
        # Stats
        stats_frame = ctk.CTkFrame(reports_tab)
        stats_frame.pack(pady=20, padx=20, fill="x")
        
        # Total products
        self.db.cursor.execute("SELECT COUNT(*) FROM products")
        total_products = self.db.cursor.fetchone()[0]
        
        # Total users
        self.db.cursor.execute("SELECT COUNT(*) FROM users WHERE user_type = 'customer'")
        total_users = self.db.cursor.fetchone()[0]
        
        # Total orders
        self.db.cursor.execute("SELECT COUNT(*) FROM orders")
        total_orders = self.db.cursor.fetchone()[0]
        
        # Total revenue
        self.db.cursor.execute("SELECT SUM(total_amount) FROM orders WHERE status = 'pending'")
        total_revenue = self.db.cursor.fetchone()[0] or 0
        
        stats = [
            (f"📦 Total Produk", total_products),
            (f"👥 Total User", total_users),
            (f"📝 Total Pesanan", total_orders),
            (f"💰 Total Pendapatan", f"Rp {total_revenue:,.0f}")
        ]
        
        for i, (label, value) in enumerate(stats):
            frame = ctk.CTkFrame(stats_frame)
            frame.grid(row=i//2, column=i%2, padx=10, pady=10, sticky="nsew")
            
            ctk.CTkLabel(frame, text=label, font=ctk.CTkFont(size=14)).pack(pady=(10,5))
            ctk.CTkLabel(frame, text=str(value), 
                        font=ctk.CTkFont(size=20, weight="bold"),
                        text_color="green").pack(pady=(0,10))
        
        stats_frame.grid_columnconfigure((0,1), weight=1)
        
        # Export button
        export_btn = ctk.CTkButton(reports_tab, text="Export Laporan ke CSV", 
                                  command=self.export_report)
        export_btn.pack(pady=20)
    
    def export_report(self):
        import csv
        from datetime import datetime
        
        filename = f"laporan_tokoku_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        
        with open(filename, 'w', newline='', encoding='utf-8') as file:
            writer = csv.writer(file)
            writer.writerow(['Laporan TokoKu', datetime.now().strftime('%Y-%m-%d %H:%M:%S')])
            writer.writerow([])
            
            writer.writerow(['PRODUK TERLARIS'])
            writer.writerow(['ID', 'Nama', 'Terjual', 'Pendapatan'])
            
            self.db.cursor.execute('''
                SELECT p.id, p.name, SUM(oi.quantity), SUM(oi.quantity * oi.price)
                FROM order_items oi
                JOIN products p ON oi.product_id = p.id
                GROUP BY p.id
                ORDER BY SUM(oi.quantity) DESC
                LIMIT 10
            ''')
            
            for row in self.db.cursor.fetchall():
                writer.writerow(row)
        
        messagebox.showinfo("Berhasil", f"Laporan disimpan sebagai {filename}")