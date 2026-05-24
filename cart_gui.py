import customtkinter as ctk
from tkinter import messagebox

class CartGUI:
    def __init__(self, parent, db, user_id, refresh_callback):
        self.parent = parent
        self.db = db
        self.user_id = user_id
        self.refresh_callback = refresh_callback
        
        self.window = ctk.CTkToplevel(parent)
        self.window.title("🛒 Keranjang Belanja")
        self.window.geometry("900x600")
        self.window.grab_set()
        
        self.setup_ui()
        self.load_cart()
    
    def setup_ui(self):
        # Title
        title = ctk.CTkLabel(self.window, text="🛒 Keranjang Belanja", 
                            font=ctk.CTkFont(size=28, weight="bold"))
        title.pack(pady=20)
        
        # Cart items container
        self.cart_frame = ctk.CTkScrollableFrame(self.window)
        self.cart_frame.pack(fill="both", expand=True, padx=20, pady=10)
        
        # Checkout section
        checkout_frame = ctk.CTkFrame(self.window)
        checkout_frame.pack(fill="x", padx=20, pady=20)
        
        self.total_label = ctk.CTkLabel(checkout_frame, text="Total: Rp 0", 
                                       font=ctk.CTkFont(size=20, weight="bold"),
                                       text_color="green")
        self.total_label.pack(side="left", padx=20)
        
        checkout_btn = ctk.CTkButton(checkout_frame, text="Checkout", 
                                    command=self.checkout, height=45, width=150)
        checkout_btn.pack(side="right", padx=20)
    
    def load_cart(self):
        # Clear frame
        for widget in self.cart_frame.winfo_children():
            widget.destroy()
        
        cart_items = self.db.get_cart(self.user_id)
        total = 0
        
        if not cart_items:
            empty_label = ctk.CTkLabel(self.cart_frame, text="Keranjang kosong", 
                                      font=ctk.CTkFont(size=16))
            empty_label.pack(expand=True, pady=50)
            return
        
        for item in cart_items:
            cart_id, product_id, product_name, price, quantity, subtotal = item
            total += subtotal
            
            item_frame = ctk.CTkFrame(self.cart_frame, corner_radius=10)
            item_frame.pack(fill="x", pady=5, padx=10)
            
            # Product info
            info_frame = ctk.CTkFrame(item_frame)
            info_frame.pack(side="left", fill="both", expand=True, padx=10, pady=10)
            
            ctk.CTkLabel(info_frame, text=product_name, 
                        font=ctk.CTkFont(size=14, weight="bold")).pack(anchor="w")
            ctk.CTkLabel(info_frame, text=f"Harga: Rp {price:,.0f}").pack(anchor="w")
            ctk.CTkLabel(info_frame, text=f"Jumlah: {quantity}").pack(anchor="w")
            ctk.CTkLabel(info_frame, text=f"Subtotal: Rp {subtotal:,.0f}", 
                        text_color="green").pack(anchor="w")
            
            # Remove button
            remove_btn = ctk.CTkButton(item_frame, text="Hapus", width=80,
                                      command=lambda cid=cart_id: self.remove_item(cid))
            remove_btn.pack(side="right", padx=10, pady=10)
        
        self.total_label.configure(text=f"Total: Rp {total:,.0f}")
        self.total_amount = total
    
    def remove_item(self, cart_id):
        if messagebox.askyesno("Konfirmasi", "Hapus item dari keranjang?"):
            self.db.remove_from_cart(cart_id)
            self.load_cart()
            self.refresh_callback()
    
    def checkout(self):
        if not hasattr(self, 'total_amount') or self.total_amount == 0:
            messagebox.showwarning("Warning", "Keranjang kosong")
            return
        
        # Show shipping address dialog
        address_window = ctk.CTkToplevel(self.window)
        address_window.title("Alamat Pengiriman")
        address_window.geometry("500x400")
        
        ctk.CTkLabel(address_window, text="Alamat Pengiriman", 
                    font=ctk.CTkFont(size=20, weight="bold")).pack(pady=20)
        
        address_entry = ctk.CTkTextbox(address_window, height=100)
        address_entry.pack(pady=10, padx=20, fill="x")
        
        # Get user address from database
        self.db.cursor.execute("SELECT address FROM users WHERE id = ?", (self.user_id,))
        user_address = self.db.cursor.fetchone()
        if user_address and user_address[0]:
            address_entry.insert("1.0", user_address[0])
        
        ctk.CTkLabel(address_window, text="Metode Pembayaran", 
                    font=ctk.CTkFont(weight="bold")).pack(pady=(10,0))
        
        payment_var = ctk.StringVar(value="Saldo")
        payment_options = ["Saldo", "Transfer Bank", "COD"]
        for option in payment_options:
            ctk.CTkRadioButton(address_window, text=option, 
                              variable=payment_var, value=option).pack()
        
        def confirm_checkout():
            address = address_entry.get("1.0", "end-1c").strip()
            if not address:
                messagebox.showerror("Error", "Harap isi alamat pengiriman")
                return
            
            success, result = self.db.create_order(self.user_id, address, payment_var.get())
            
            if success:
                messagebox.showinfo("Berhasil", f"Pesanan berhasil!\nOrder Number: {result}")
                address_window.destroy()
                self.window.destroy()
                self.refresh_callback()
            else:
                messagebox.showerror("Error", result)
        
        confirm_btn = ctk.CTkButton(address_window, text="Konfirmasi Pesanan", 
                                   command=confirm_checkout, height=40)
        confirm_btn.pack(pady=20)