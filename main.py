import customtkinter as ctk
from tkinter import messagebox
from database import Database

ctk.set_appearance_mode("System")
ctk.set_default_color_theme("blue")

class TokoOnlineApp:
    def __init__(self):
        self.app = ctk.CTk()
        self.app.title("Toko Online - Sistem Jual Beli")
        self.app.geometry("1200x700")
        
        self.db = Database()
        self.current_pelanggan = None
        
        self.show_login_screen()
    
    def show_login_screen(self):
        for widget in self.app.winfo_children():
            widget.destroy()
        
        # Main container
        main_frame = ctk.CTkFrame(self.app, width=500, height=600)
        main_frame.pack(expand=True, fill="both")
        
        # Title
        title = ctk.CTkLabel(main_frame, text="🏪 TOKO ONLINE", 
                            font=ctk.CTkFont(size=40, weight="bold"))
        title.pack(pady=50)
        
        subtitle = ctk.CTkLabel(main_frame, text="Sistem Belanja Online", 
                               font=ctk.CTkFont(size=16))
        subtitle.pack(pady=(0, 40))
        
        # Username
        username_frame = ctk.CTkFrame(main_frame)
        username_frame.pack(pady=10, padx=50, fill="x")
        
        ctk.CTkLabel(username_frame, text="Username / Email:").pack(anchor="w")
        self.login_username = ctk.CTkEntry(username_frame, placeholder_text="Masukkan username atau email", height=40)
        self.login_username.pack(fill="x")
        
        # Password
        password_frame = ctk.CTkFrame(main_frame)
        password_frame.pack(pady=10, padx=50, fill="x")
        
        ctk.CTkLabel(password_frame, text="Password:").pack(anchor="w")
        self.login_password = ctk.CTkEntry(password_frame, placeholder_text="Masukkan password", 
                                          show="*", height=40)
        self.login_password.pack(fill="x")
        
        # Buttons
        login_btn = ctk.CTkButton(main_frame, text="Login", command=self.login, 
                                 height=45, font=ctk.CTkFont(size=14))
        login_btn.pack(pady=20, padx=50, fill="x")
        
        register_btn = ctk.CTkButton(main_frame, text="Daftar Pelanggan Baru", 
                                    command=self.show_register_screen, 
                                    fg_color="transparent", border_width=2,
                                    height=45)
        register_btn.pack(pady=10, padx=50, fill="x")
        
        # Guest
        guest_btn = ctk.CTkButton(main_frame, text="Lanjut sebagai Tamu", 
                                 command=self.show_shop_screen,
                                 fg_color="gray", height=40)
        guest_btn.pack(pady=20, padx=50, fill="x")
    
    def show_register_screen(self):
        for widget in self.app.winfo_children():
            widget.destroy()
        
        scroll_frame = ctk.CTkScrollableFrame(self.app, width=600, height=700)
        scroll_frame.pack(expand=True, fill="both", padx=100, pady=20)
        
        title = ctk.CTkLabel(scroll_frame, text="📝 Daftar Pelanggan Baru", 
                            font=ctk.CTkFont(size=30, weight="bold"))
        title.pack(pady=20)
        
        # Form fields
        fields = [
            ("Username*", "username"),
            ("Password*", "password"),
            ("Konfirmasi Password*", "confirm_password"),
            ("Nama Lengkap*", "nama_lengkap"),
            ("Email*", "email"),
            ("Nomor Telepon", "telepon"),
            ("Alamat", "alamat")
        ]
        
        self.reg_entries = {}
        
        for label_text, field_name in fields:
            frame = ctk.CTkFrame(scroll_frame)
            frame.pack(pady=10, padx=20, fill="x")
            
            ctk.CTkLabel(frame, text=label_text, font=ctk.CTkFont(size=12)).pack(anchor="w")
            
            if "password" in field_name:
                entry = ctk.CTkEntry(frame, show="*", height=40)
            else:
                entry = ctk.CTkEntry(frame, height=40)
            
            entry.pack(fill="x", pady=(5, 0))
            self.reg_entries[field_name] = entry
        
        register_btn = ctk.CTkButton(scroll_frame, text="Daftar", command=self.register, 
                                    height=45, font=ctk.CTkFont(size=14))
        register_btn.pack(pady=20, padx=20, fill="x")
        
        back_btn = ctk.CTkButton(scroll_frame, text="Kembali ke Login", 
                                command=self.show_login_screen,
                                fg_color="transparent", height=35)
        back_btn.pack(pady=10, padx=20, fill="x")
    
    def register(self):
        username = self.reg_entries['username'].get()
        password = self.reg_entries['password'].get()
        confirm = self.reg_entries['confirm_password'].get()
        nama_lengkap = self.reg_entries['nama_lengkap'].get()
        email = self.reg_entries['email'].get()
        telepon = self.reg_entries['telepon'].get()
        alamat = self.reg_entries['alamat'].get()
        
        if not all([username, password, confirm, nama_lengkap, email]):
            messagebox.showerror("Error", "Harap isi semua field yang bertanda *")
            return
        
        if password != confirm:
            messagebox.showerror("Error", "Password dan konfirmasi password tidak cocok")
            return
        
        if len(password) < 3:
            messagebox.showerror("Error", "Password minimal 3 karakter")
            return
        
        if self.db.register_pelanggan(username, password, nama_lengkap, email, telepon, alamat):
            messagebox.showinfo("Berhasil", "Pendaftaran berhasil! Silakan login.")
            self.show_login_screen()
        else:
            messagebox.showerror("Error", "Username atau email sudah terdaftar")
    
    def login(self):
        username = self.login_username.get()
        password = self.login_password.get()
        
        if not username or not password:
            messagebox.showerror("Error", "Harap isi username/email dan password")
            return
        
        pelanggan = self.db.login_pelanggan(username, password)
        
        if pelanggan:
            self.current_pelanggan = pelanggan
            messagebox.showinfo("Berhasil", f"Selamat datang, {pelanggan[3]}!")
            self.show_shop_screen()
        else:
            messagebox.showerror("Error", "Username/email atau password salah")
    
    def show_shop_screen(self):
        from shop_gui import ShopGUI
        self.shop_gui = ShopGUI(self.app, self.db, self.current_pelanggan, self.logout)
    
    def logout(self):
        self.current_pelanggan = None
        self.show_login_screen()
    
    def run(self):
        self.app.protocol("WM_DELETE_WINDOW", self.on_closing)
        self.app.mainloop()
    
    def on_closing(self):
        self.db.close()
        self.app.destroy()

if __name__ == "__main__":
    app = TokoOnlineApp()
    app.run()