import sqlite3
from datetime import datetime
import bcrypt

class Database:
    def __init__(self, db_name='tokoonline.db'):
        self.conn = sqlite3.connect(db_name)
        self.cursor = self.conn.cursor()
        self.create_tables()
    
    def create_tables(self):
        # ENTITAS 1: PELANGGAN (Customer)
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS pelanggan (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                nama_lengkap TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL,
                telepon TEXT,
                alamat TEXT,
                saldo REAL DEFAULT 0,
                tanggal_daftar TEXT,
                status TEXT DEFAULT 'aktif'
            )
        ''')
        
        # ENTITAS 2: BARANG (Product)
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS barang (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                kode_barang TEXT UNIQUE NOT NULL,
                nama_barang TEXT NOT NULL,
                kategori TEXT NOT NULL,
                harga REAL NOT NULL,
                stok INTEGER NOT NULL,
                deskripsi TEXT,
                gambar TEXT,
                tanggal_masuk TEXT,
                status TEXT DEFAULT 'tersedia'
            )
        ''')
        
        # ENTITAS 3: TRANSAKSI (Transaction)
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS transaksi (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                kode_transaksi TEXT UNIQUE NOT NULL,
                pelanggan_id INTEGER NOT NULL,
                tanggal_transaksi TEXT NOT NULL,
                total_belanja REAL NOT NULL,
                metode_pembayaran TEXT,
                status TEXT DEFAULT 'pending',
                FOREIGN KEY (pelanggan_id) REFERENCES pelanggan(id)
            )
        ''')
        
        # Detail Transaksi (relasi many-to-many)
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS detail_transaksi (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                transaksi_id INTEGER NOT NULL,
                barang_id INTEGER NOT NULL,
                jumlah INTEGER NOT NULL,
                harga_satuan REAL NOT NULL,
                subtotal REAL NOT NULL,
                FOREIGN KEY (transaksi_id) REFERENCES transaksi(id),
                FOREIGN KEY (barang_id) REFERENCES barang(id)
            )
        ''')
        
        self.conn.commit()
        
        # Insert sample data
        self.insert_sample_data()
    
    def insert_sample_data(self):
        # Cek apakah sudah ada data barang
        self.cursor.execute("SELECT COUNT(*) FROM barang")
        if self.cursor.fetchone()[0] == 0:
            # Sample BARANG
            sample_barang = [
                ("BRG001", "Laptop Asus ROG", "Elektronik", 15000000, 10, "Laptop gaming high performance", None),
                ("BRG002", "Smartphone Samsung", "Elektronik", 5000000, 20, "Smartphone terbaru", None),
                ("BRG003", "Kaos Polos", "Fashion", 50000, 100, "Kaos katun nyaman", None),
                ("BRG004", "Sepatu Nike", "Fashion", 850000, 50, "Sepatu olahraga original", None),
                ("BRG005", "Headphone Bluetooth", "Elektronik", 350000, 40, "Wireless headphone", None),
                ("BRG006", "Jam Tangan Casio", "Aksesoris", 450000, 25, "Jam tangan elegan", None),
                ("BRG007", "Tas Ransel", "Aksesoris", 250000, 35, "Tas multifungsi", None),
                ("BRG008", "Mouse Gaming", "Elektronik", 150000, 60, "Mouse RGB gaming", None),
                ("BRG009", "Keyboard Mechanical", "Elektronik", 450000, 30, "Keyboard mechanical", None),
                ("BRG010", "Buku Python", "Buku", 150000, 50, "Belajar Python dari dasar", None)
            ]
            
            for barang in sample_barang:
                self.cursor.execute('''
                    INSERT INTO barang (kode_barang, nama_barang, kategori, harga, stok, deskripsi, gambar, tanggal_masuk)
                    VALUES (?, ?, ?, ?, ?, ?, ?, datetime('now'))
                ''', barang)
            
            # Sample PELANGGAN (password: '123' will be hashed)
            hashed_password = bcrypt.hashpw('123'.encode('utf-8'), bcrypt.gensalt())
            self.cursor.execute('''
                INSERT INTO pelanggan (username, password, nama_lengkap, email, telepon, alamat, saldo, tanggal_daftar)
                VALUES (?, ?, ?, ?, ?, ?, ?, datetime('now'))
            ''', ('budi', hashed_password, 'Budi Santoso', 'budi@email.com', '08123456789', 'Jl. Merdeka No. 1', 500000, datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
            
            self.cursor.execute('''
                INSERT INTO pelanggan (username, password, nama_lengkap, email, telepon, alamat, saldo, tanggal_daftar)
                VALUES (?, ?, ?, ?, ?, ?, ?, datetime('now'))
            ''', ('siti', hashed_password, 'Siti Aminah', 'siti@email.com', '08198765432', 'Jl. Sudirman No. 5', 1000000, datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
            
            self.conn.commit()
    
    # ============ OPERASI PELANGGAN ============
    def register_pelanggan(self, username, password, nama_lengkap, email, telepon, alamat):
        hashed = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())
        try:
            self.cursor.execute('''
                INSERT INTO pelanggan (username, password, nama_lengkap, email, telepon, alamat, saldo, tanggal_daftar)
                VALUES (?, ?, ?, ?, ?, ?, 0, ?)
            ''', (username, hashed, nama_lengkap, email, telepon, alamat, datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
            self.conn.commit()
            return True
        except sqlite3.IntegrityError:
            return False
    
    def login_pelanggan(self, username, password):
        self.cursor.execute("SELECT * FROM pelanggan WHERE username = ? OR email = ?", (username, username))
        pelanggan = self.cursor.fetchone()
        
        if pelanggan and bcrypt.checkpw(password.encode('utf-8'), pelanggan[2]):
            return pelanggan
        return None
    
    def get_pelanggan_by_id(self, pelanggan_id):
        self.cursor.execute("SELECT * FROM pelanggan WHERE id = ?", (pelanggan_id,))
        return self.cursor.fetchone()
    
    def topup_saldo(self, pelanggan_id, jumlah):
        self.cursor.execute('''
            UPDATE pelanggan SET saldo = saldo + ? WHERE id = ?
        ''', (jumlah, pelanggan_id))
        self.conn.commit()
        return True
    
    # ============ OPERASI BARANG ============
    def get_all_barang(self, kategori=None, search=None):
        query = "SELECT * FROM barang WHERE stok > 0 AND status = 'tersedia'"
        params = []
        
        if kategori and kategori != "Semua":
            query += " AND kategori = ?"
            params.append(kategori)
        
        if search:
            query += " AND (nama_barang LIKE ? OR kode_barang LIKE ?)"
            search_pattern = f'%{search}%'
            params.extend([search_pattern, search_pattern])
        
        self.cursor.execute(query + " ORDER BY id DESC", params)
        return self.cursor.fetchall()
    
    def get_barang_by_id(self, barang_id):
        self.cursor.execute("SELECT * FROM barang WHERE id = ?", (barang_id,))
        return self.cursor.fetchone()
    
    def get_kategori_barang(self):
        self.cursor.execute("SELECT DISTINCT kategori FROM barang")
        return [row[0] for row in self.cursor.fetchall()]
    
    def tambah_barang(self, kode_barang, nama_barang, kategori, harga, stok, deskripsi):
        try:
            self.cursor.execute('''
                INSERT INTO barang (kode_barang, nama_barang, kategori, harga, stok, deskripsi, tanggal_masuk)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (kode_barang, nama_barang, kategori, harga, stok, deskripsi, datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
            self.conn.commit()
            return True
        except sqlite3.IntegrityError:
            return False
    
    def update_stok_barang(self, barang_id, jumlah_terjual):
        self.cursor.execute('''
            UPDATE barang SET stok = stok - ? WHERE id = ?
        ''', (jumlah_terjual, barang_id))
        self.conn.commit()
    
    # ============ OPERASI TRANSAKSI ============
    def create_transaksi(self, pelanggan_id, items, metode_pembayaran):
        """
        items: list of (barang_id, jumlah, harga_satuan)
        """
        # Hitung total
        total = sum(item[1] * item[2] for item in items)
        
        # Cek saldo
        self.cursor.execute("SELECT saldo FROM pelanggan WHERE id = ?", (pelanggan_id,))
        saldo = self.cursor.fetchone()[0]
        
        if saldo < total:
            return False, "Saldo tidak mencukupi"
        
        # Generate kode transaksi
        kode_transaksi = f"TRX-{datetime.now().strftime('%Y%m%d%H%M%S')}-{pelanggan_id}"
        
        # Insert transaksi
        self.cursor.execute('''
            INSERT INTO transaksi (kode_transaksi, pelanggan_id, tanggal_transaksi, total_belanja, metode_pembayaran, status)
            VALUES (?, ?, ?, ?, ?, 'selesai')
        ''', (kode_transaksi, pelanggan_id, datetime.now().strftime("%Y-%m-%d %H:%M:%S"), total, metode_pembayaran))
        
        transaksi_id = self.cursor.lastrowid
        
        # Insert detail transaksi & update stok
        for barang_id, jumlah, harga_satuan in items:
            subtotal = jumlah * harga_satuan
            self.cursor.execute('''
                INSERT INTO detail_transaksi (transaksi_id, barang_id, jumlah, harga_satuan, subtotal)
                VALUES (?, ?, ?, ?, ?)
            ''', (transaksi_id, barang_id, jumlah, harga_satuan, subtotal))
            
            # Update stok barang
            self.update_stok_barang(barang_id, jumlah)
        
        # Kurangi saldo pelanggan
        self.cursor.execute('''
            UPDATE pelanggan SET saldo = saldo - ? WHERE id = ?
        ''', (total, pelanggan_id))
        
        self.conn.commit()
        return True, kode_transaksi
    
    def get_transaksi_pelanggan(self, pelanggan_id):
        self.cursor.execute('''
            SELECT * FROM transaksi 
            WHERE pelanggan_id = ? 
            ORDER BY tanggal_transaksi DESC
        ''', (pelanggan_id,))
        return self.cursor.fetchall()
    
    def get_detail_transaksi(self, transaksi_id):
        self.cursor.execute('''
            SELECT dt.*, b.nama_barang, b.kode_barang
            FROM detail_transaksi dt
            JOIN barang b ON dt.barang_id = b.id
            WHERE dt.transaksi_id = ?
        ''', (transaksi_id,))
        return self.cursor.fetchall()
    
    def get_semua_transaksi(self):
        self.cursor.execute('''
            SELECT t.*, p.nama_lengkap 
            FROM transaksi t
            JOIN pelanggan p ON t.pelanggan_id = p.id
            ORDER BY t.tanggal_transaksi DESC
        ''')
        return self.cursor.fetchall()
    
    # ============ LAPORAN ============
    def get_laporan_penjualan(self):
        # Total transaksi per hari
        self.cursor.execute('''
            SELECT DATE(tanggal_transaksi) as tanggal, 
                   COUNT(*) as jumlah_transaksi,
                   SUM(total_belanja) as total_penjualan
            FROM transaksi
            GROUP BY DATE(tanggal_transaksi)
            ORDER BY tanggal DESC
            LIMIT 30
        ''')
        return self.cursor.fetchall()
    
    def get_barang_terlaris(self):
        self.cursor.execute('''
            SELECT b.nama_barang, b.kode_barang, 
                   SUM(dt.jumlah) as total_terjual,
                   SUM(dt.subtotal) as total_pendapatan
            FROM detail_transaksi dt
            JOIN barang b ON dt.barang_id = b.id
            GROUP BY b.id
            ORDER BY total_terjual DESC
            LIMIT 10
        ''')
        return self.cursor.fetchall()
    
    def close(self):
        self.conn.close()