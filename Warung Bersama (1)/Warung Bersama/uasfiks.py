# Step 1: Mengimpor modul standar Python (tkinter, datetime, json, os, winsound)
# serta Pillow (PIL) untuk memuat, mengubah ukuran, dan menampilkan gambar/background.
import tkinter as tk
from tkinter import messagebox, ttk
from datetime import datetime
import json
import os
import winsound
from PIL import Image, ImageTk, ImageDraw

# ==========================================
# 1. DATA BARANG, STOK, & KONSTANTA
# ==========================================

# Step 2: Katalog menu awal (harga, stok bawaan, tipe varian, dan nama file gambar).
MENU_AWAL = {
    "Nasi Ayam Geprek":       {"harga": 15000, "stok": 30, "tipe": "ayam_sambal", "gambar": "geprek.jpeg"},
    "Nasi Kulit Ayam Krispi": {"harga": 18000, "stok": 15, "tipe": "kulit_sambal", "gambar": "kulit.jpeg"},
    "Nasi Ayam Katsu":        {"harga": 15000, "stok": 15, "tipe": "katsu", "gambar": "katsu.jpeg"},
    "Nasi Ayam Bakar":        {"harga": 20000, "stok": 15, "tipe": "ayam_bakar", "gambar": "bakar.jpeg"},
    "Nasi Ayam Celup Krispi": {"harga": 18000, "stok": 25, "tipe": "ayam_mandi", "gambar": "celup.jpeg"},
    "Es Teh Manis":           {"harga": 5000,  "stok": 50, "tipe": "es", "gambar": "teh.jpeg"},
    "Es Lemon Tea":           {"harga": 7000,  "stok": 20, "tipe": "es", "gambar": "lemon.jpeg"},
    "Es Jeruk":               {"harga": 8000,  "stok": 20, "tipe": "es", "gambar": "jeruk.jpeg"},
    "Air Mineral":            {"harga": 4000,  "stok": 40, "tipe": "polos", "gambar": "air.jpeg"}
}

# Step 3: Aturan tambahan harga dan pilihan varian (bagian ayam, sambal, saus, ukuran).
SELISIH_HARGA_AYAM = {
    "Sayap": 0,
    "Paha Bawah": 0,
    "Paha Atas": 2000,
    "Dada": 2000
}

# Daftar pilihan varian menu
OPSI_SAMBAL = ["Sambal Bawang", "Sambal Matah", "Sambal Ijo"]
OPSI_SAUS_MANDI = ["Spicy", "Black Pepper", "Cheese", "Barbeque"]
OPSI_SAUS_KATSU = ["Saus Teriyaki", "Saus Lada Hitam", "Saus Keju"]
TAMBAHAN_HARGA_JUMBO = 2000
JUMLAH_KOLOM = 4

# Step 4: Menentukan path folder utama, folder gambar menu, file JSON, background, QRIS, dan audio
# agar mudah dipanggil di kode berikutnya.
BASE_DIR = os.path.dirname(os.path.abspath(__file__)) if "__file__" in globals() else os.getcwd()
FILE_DATA = os.path.join(BASE_DIR, "data_kasir.json")
FOLDER_GAMBAR = os.path.join(BASE_DIR, "gambar_menu")
FILE_BG_LOGIN = os.path.join(BASE_DIR, "bg login.jpeg")
FILE_BG_KASIR = os.path.join(BASE_DIR, "bg kasir.jpeg")
FILE_QRIS = os.path.join(BASE_DIR, "qris.jpeg")
FILE_SUARA_QRIS = os.path.join(BASE_DIR, "suara qris.wav")


# ==========================================
# 2. CLASS PENGELOLA DATA & LOGIKA LAPORAN
# ==========================================

# Step 5: Kelas khusus untuk mengelola penyimpanan JSON, pembaruan stok,
# pencatatan transaksi & shift, serta perhitungan laporan harian.
class PengelolaDataKasir:
    """Mengelola data persisten JSON, mutasi stok, riwayat transaksi, shift, dan laporan."""

    # Step 6: Menginisialisasi path file JSON, katalog menu, dan memuat data tersimpan.
    def __init__(self, path_file, katalog_menu):
        self.path_file = path_file
        self.katalog_menu = katalog_menu
        self.data = self.muat_data()

    # Step 7: Memuat data tersimpan dari JSON jika ada, atau membuat struktur awal bila belum ada
    # (stok, penjualan, tambah_stok, riwayat_shift).
    def muat_data(self):
        if os.path.exists(self.path_file):
            try:
                with open(self.path_file, "r", encoding="utf-8") as f:
                    data = json.load(f)
                for nama, info in self.katalog_menu.items():
                    data["stok"].setdefault(nama, info["stok"])
                data.setdefault("penjualan", [])
                data.setdefault("tambah_stok", [])
                data.setdefault("riwayat_shift", [])
                return data
            except (json.JSONDecodeError, KeyError):
                pass
        return {
            "stok": {nama: info["stok"] for nama, info in self.katalog_menu.items()},
            "penjualan": [],
            "tambah_stok": [],
            "riwayat_shift": []
        }

    # Step 8: Menyimpan perubahan data (stok, transaksi, penambahan stok, dan shift) ke file JSON.
    def simpan_data(self):
        """Menyimpan seluruh data ke file JSON."""
        with open(self.path_file, "w", encoding="utf-8") as f:
            json.dump(self.data, f, indent=2, ensure_ascii=False)

    # Mengambil jumlah stok terkini dari menu tertentu
    def ambil_stok(self, nama_menu):
        return self.data["stok"].get(nama_menu, 0)

    # Step 9: Menambah stok barang dan mencatat riwayat penambahan stok ke JSON.
    def tambah_stok_barang(self, nama_barang, jumlah, nama_kasir):
        sekarang = datetime.now()
        self.data["stok"][nama_barang] = self.ambil_stok(nama_barang) + jumlah
        self.data["tambah_stok"].append({
            "tanggal": sekarang.strftime("%Y-%m-%d"),
            "waktu": sekarang.strftime("%H:%M"),
            "kasir": nama_kasir,
            "barang": nama_barang,
            "jumlah": jumlah
        })
        self.simpan_data()

    # Step 10: Mencatat transaksi penjualan ke riwayat dan mengurangi stok barang terjual.
    def catat_transaksi(self, nama_kasir, metode, keranjang, total_harga):
        sekarang = datetime.now()
        transaksi = {
            "tanggal": sekarang.strftime("%Y-%m-%d"),
            "waktu": sekarang.strftime("%H:%M"),
            "kasir": nama_kasir,
            "metode": metode,
            "items": {
                label: {
                    "menu_dasar": item["menu_dasar"],
                    "jumlah": item["jumlah"],
                    "harga": item["harga"]
                }
                for label, item in keranjang.items()
            },
            "total": total_harga
        }
        self.data["penjualan"].append(transaksi)
        # Mengurangi stok menu sesuai jumlah item yang terjual
        for item in keranjang.values():
            self.data["stok"][item["menu_dasar"]] -= item["jumlah"]
        self.simpan_data()

    # Menyimpan rekapitulasi sesi shift kasir ke riwayat shift pada file JSON
    def simpan_rekap_shift(self, rekap):
        self.data["riwayat_shift"].append(rekap)
        self.simpan_data()

    # Step 11: Menghitung stok awal, penambahan stok, terjual, stok akhir, dan pendapatan per tanggal.
    def hitung_laporan(self, tanggal):
        terjual = {n: 0 for n in self.katalog_menu}
        tambah = {n: 0 for n in self.katalog_menu}
        terjual_setelah = {n: 0 for n in self.katalog_menu}
        tambah_setelah = {n: 0 for n in self.katalog_menu}
        pendapatan_per_menu = {n: 0 for n in self.katalog_menu}
        omzet = 0
        jumlah_transaksi = 0

        # Mengelompokkan data penjualan pada tanggal terpilih dan setelah tanggal terpilih
        for p in self.data["penjualan"]:
            if p["tanggal"] == tanggal:
                jumlah_transaksi += 1
                omzet += p["total"]
            for label, item in p["items"].items():
                nama_dasar = item.get("menu_dasar", label)
                if nama_dasar not in terjual:
                    continue
                if p["tanggal"] == tanggal:
                    terjual[nama_dasar] += item["jumlah"]
                    pendapatan_per_menu[nama_dasar] += item["jumlah"] * item["harga"]
                elif p["tanggal"] > tanggal:
                    terjual_setelah[nama_dasar] += item["jumlah"]

        # Mengelompokkan data penambahan stok pada tanggal terpilih dan setelah tanggal terpilih
        for t in self.data["tambah_stok"]:
            nama = t["barang"]
            if nama not in tambah:
                continue
            if t["tanggal"] == tanggal:
                tambah[nama] += t["jumlah"]
            elif t["tanggal"] > tanggal:
                tambah_setelah[nama] += t["jumlah"]

        # Menghitung balik dari stok sekarang untuk mencari stok awal dan akhir pada tanggal yang dipilih
        baris = []
        for nama in self.katalog_menu:
            akhir = self.ambil_stok(nama) + terjual_setelah[nama] - tambah_setelah[nama]
            awal = akhir - tambah[nama] + terjual[nama]
            baris.append((nama, awal, tambah[nama], terjual[nama], akhir, pendapatan_per_menu[nama]))

        return baris, omzet, jumlah_transaksi


# ==========================================
# 3. CLASS APLIKASI KASIR (GUI TKINTER)
# ==========================================

# Step 12: Kelas utama antarmuka kasir berbasis Tkinter yang menghubungkan tampilan GUI
# dengan objek PengelolaDataKasir.
class AplikasiKasir:
    """Kelas utama Aplikasi Kasir Warung Bersama berbasis Tkinter."""

    # Step 13: Menginisialisasi jendela utama, data awal, state keranjang & shift,
    # serta membangun halaman login dan halaman utama kasir.
    def __init__(self, root):
        self.root = root
        self.root.title("Aplikasi Kasir - Warung Bersama")
        self.root.geometry("1020x680")
        self.root.configure(bg="#FFF3DF")

        # Mengatur agar jendela tampil di depan saat pertama kali dibuka
        self.root.lift()
        self.root.attributes("-topmost", True)
        self.root.after_idle(self.root.attributes, "-topmost", False)

        # Menyiapkan pengelola data serta tempat penyimpanan sementara saat aplikasi jalan:
        # keranjang & total_harga untuk mencatat pesanan dan total belanja,
        # kartu_menu_widgets untuk update stok/tombol di kartu menu,
        # serta referensi_gambar, referensi_bg, dan referensi_qris agar gambar tidak hilang dari layar.
        self.pengelola = PengelolaDataKasir(FILE_DATA, MENU_AWAL)
        self.keranjang = {}
        self.total_harga = 0
        self.kartu_menu_widgets = {}
        self.referensi_gambar = {}
        self.referensi_bg = {}
        self.referensi_qris = {}

        # Menyimpan informasi sesi shift kasir yang sedang aktif
        self.shift_aktif = {
            "kasir": "",
            "mulai": "",
            "transaksi_shift": 0,
            "omzet_shift": 0
        }

        self._bangun_halaman_login()
        self._bangun_halaman_kasir()
        self.buka_layar_login()

    # ------------------------------------------
    # UTILITAS MEDIA & TANGGAL
    # ------------------------------------------

    # Step 14: Mengambil dan mengatur ukuran foto menu,
    # serta membuat gambar cadangan bertuliskan "No Image" jika file fotonya tidak ditemukan.
    def muat_foto_menu(self, nama_file, ukuran=(135, 102)):
        path_lengkap = os.path.join(FOLDER_GAMBAR, nama_file)
        try:
            img = Image.open(path_lengkap)
            img = img.resize(ukuran, Image.Resampling.LANCZOS)
        except Exception:
            img = Image.new("RGB", ukuran, color="#FFFDF9")
            draw = ImageDraw.Draw(img)
            draw.text((28, 42), "No Image", fill="#5C2812")
        return ImageTk.PhotoImage(img)

    # Step 15: Menyiapkan gambar QRIS dari qris.jpeg,
    # atau menampilkan gambar placeholder jika file belum tersedia.
    def buat_gambar_qris(self, ukuran=(150, 150)):
        try:
            img = Image.open(FILE_QRIS)
            img = img.resize(ukuran, Image.Resampling.LANCZOS)
        except Exception:
            img = Image.new("RGB", ukuran, color="#FFFDF9")
            draw = ImageDraw.Draw(img)
            draw.text((30, 68), "qris.jpeg\ntidak ditemukan", fill="#5C2812")
        return ImageTk.PhotoImage(img)

    # Step 16: Memutar suara konfirmasi QRIS secara asinkron menggunakan winsound
    # saat pembayaran QRIS dikonfirmasi.
    def bunyi_konfirmasi_qris(self):
        try:
            if os.path.exists(FILE_SUARA_QRIS):
                winsound.PlaySound(FILE_SUARA_QRIS, winsound.SND_FILENAME | winsound.SND_ASYNC)
        except Exception:
            pass

    # Step 17: Memasang gambar latar belakang yang otomatis menyesuaikan ukuran wadah.
    def pasang_background(self, parent, path_bg, key_simpan):
        if not os.path.exists(path_bg):
            return None

        img_asli = Image.open(path_bg)
        lbl_bg = tk.Label(parent, bd=0)
        lbl_bg.place(x=0, y=0, relwidth=1, relheight=1)
        # Menempatkan background di lapisan paling bawah saat pertama kali dibuat
        lbl_bg.lower()

        # Mengatur ulang ukuran gambar background setiap ukuran jendela berubah
        def _resize_bg(event):
            lebar = max(event.width, 1)
            tinggi = max(event.height, 1)
            img_baru = img_asli.resize((lebar, tinggi), Image.Resampling.LANCZOS)
            foto_baru = ImageTk.PhotoImage(img_baru)
            self.referensi_bg[key_simpan] = foto_baru
            lbl_bg.config(image=foto_baru)
            # Memastikan background tetap di lapisan paling bawah setelah diubah ukurannya
            lbl_bg.lower()

        parent.bind("<Configure>", _resize_bg, add="+")
        return lbl_bg

    # Mengambil tanggal hari ini dengan format YYYY-MM-DD
    def tanggal_hari_ini(self):
        return datetime.now().strftime("%Y-%m-%d")

    # Menghitung total jumlah item dari menu dasar tertentu yang sedang berada di keranjang
    def hitung_di_keranjang(self, nama_dasar):
        return sum(
            item["jumlah"]
            for item in self.keranjang.values()
            if item["menu_dasar"] == nama_dasar
        )

    # ------------------------------------------
    # LOGIKA LOGIN & TUTUP SHIFT KASIR
    # ------------------------------------------

    # Step 18: Memulai shift baru saat kasir login, mencatat nama dan jam mulai,
    # mereset keranjang, lalu membuka halaman utama kasir.
    def mulai_shift_kasir(self, nama_kasir):
        # Mengisi data awal shift kasir
        self.shift_aktif["kasir"] = nama_kasir
        self.shift_aktif["mulai"] = datetime.now().strftime("%Y-%m-%d %H:%M")
        self.shift_aktif["transaksi_shift"] = 0
        self.shift_aktif["omzet_shift"] = 0

        # Menampilkan nama kasir dan jam mulai shift
        self.label_kasir_aktif.config(
            text=f"Kasir: {nama_kasir}  |  Mulai: {self.shift_aktif['mulai'].split(' ')[1]}"
        )
        # Mereset keranjang saat shift kasir baru dimulai
        self.reset_keranjang()
        self.tampilkan_halaman_kasir()

    # Step 19: Mengatur perpindahan tampilan antara halaman login kasir dan halaman utama kasir.
    # Menampilkan halaman login kasir
    def buka_layar_login(self):
        self.frame_kasir.pack_forget()
        self.entry_nama_kasir.delete(0, tk.END)
        self.frame_login.pack(fill="both", expand=True)
        self.entry_nama_kasir.focus_set()

    # Menutup halaman login, lalu menampilkan halaman utama kasir
    def tampilkan_halaman_kasir(self):
        self.frame_login.pack_forget()
        self.frame_kasir.pack(fill="both", expand=True)

    # Step 20: Memvalidasi input nama kasir saat tombol login atau Enter ditekan.
    # Kasir wajib mengisi nama agar bisa masuk ke shift
    def proses_login(self, event=None):
        nama = self.entry_nama_kasir.get().strip()
        if not nama:
            messagebox.showwarning("Nama Kosong", "Masukkan nama kasir yang bertugas!")
            self.entry_nama_kasir.focus_set()
            return
        self.mulai_shift_kasir(nama.title())

    # Step 21: Mengakhiri shift kasir, menyimpan rekap shift ke JSON,
    # menampilkan ringkasan shift, lalu kembali ke halaman login.
    def konfirmasi_tutup_shift(self):
        # Mencegah tutup shift jika masih ada pesanan di keranjang
        if self.keranjang:
            messagebox.showwarning(
                "Keranjang Belum Kosong",
                "Selesaikan atau reset keranjang belanja terlebih dahulu sebelum menutup shift!"
            )
            return

        # Meminta konfirmasi sebelum menutup shift
        tanya = messagebox.askyesno(
            "Konfirmasi Tutup Shift",
            f"{self.shift_aktif['kasir']} yakin ingin mengakhiri shift sekarang?"
        )
        if not tanya:
            return

        # Menyusun rekap akhir shift dan menyimpannya ke riwayat pada file JSON
        waktu_selesai = datetime.now().strftime("%Y-%m-%d %H:%M")
        rekap = {
            "kasir": self.shift_aktif["kasir"],
            "mulai": self.shift_aktif["mulai"],
            "selesai": waktu_selesai,
            "jumlah_transaksi": self.shift_aktif["transaksi_shift"],
            "total_omzet": self.shift_aktif["omzet_shift"]
        }
        self.pengelola.simpan_rekap_shift(rekap)

        # Membuka jendela pop-up untuk menampilkan ringkasan penjualan selama shift
        win_shift = tk.Toplevel(self.root)
        win_shift.title("Laporan Selesai Shift")
        win_shift.geometry("360x340")
        win_shift.configure(bg="#FFF3DF")
        win_shift.transient(self.root)
        win_shift.grab_set()

        tk.Label(
            win_shift, text="SHIFT KASIR SELESAI", bg="#D52B27", fg="#FFF9EF",
            font=("Arial", 12, "bold"), pady=10
        ).pack(fill="x")

        # Menyusun teks ringkasan transaksi dan omzet selama shift berlangsung
        teks_rekap = (
            f"Nama Kasir       : {rekap['kasir']}\n"
            f"Waktu Mulai      : {rekap['mulai']}\n"
            f"Waktu Selesai    : {rekap['selesai']}\n"
            f"-------------------------------------\n"
            f"Total Transaksi  : {rekap['jumlah_transaksi']} transaksi\n"
            f"Total Pemasukan  : Rp {rekap['total_omzet']:,}\n"
            f"-------------------------------------\n"
            f"Status           : SHIFT DITUTUP\n"
        )

        # Menampilkan teks ringkasan shift pada kotak teks yang dikunci
        kotak = tk.Text(
            win_shift, font=("Courier", 10), bg="#FFF9EF", fg="#5C2812",
            height=10, padx=12, pady=12, relief="flat"
        )
        kotak.pack(fill="both", expand=True, padx=15, pady=12)
        kotak.insert("1.0", teks_rekap)
        kotak.config(state="disabled")

        # Menutup pop-up rekap shift lalu kembali ke halaman login
        def lanjut_login():
            win_shift.destroy()
            self.buka_layar_login()

        win_shift.protocol("WM_DELETE_WINDOW", lanjut_login)
        tk.Button(
            win_shift, text="Kembali ke Login Kasir", bg="#D52B27", fg="#FFF9EF",
            activebackground="#A91F1B", activeforeground="#FFF9EF",
            font=("Arial", 10, "bold"), pady=8, command=lanjut_login
        ).pack(fill="x", padx=15, pady=(0, 15))

    # ------------------------------------------
    # LOGIKA KASIR, VARIAN, & CHECKOUT
    # ------------------------------------------

    # Step 22: Memperbarui teks sisa stok dan status tombol "+ Pilih" pada setiap kartu menu.
    def refresh_tombol_menu(self):
        for nama, widgets in self.kartu_menu_widgets.items():
            # Menghitung sisa stok setelah dikurangi item yang masuk keranjang
            stok = self.pengelola.ambil_stok(nama)
            sisa = stok - self.hitung_di_keranjang(nama)

            # Memperbarui label sisa stok atau status habis
            widgets["lbl_stok"].config(
                text=f"Stok: {sisa}" if sisa > 0 else "HABIS",
                fg="#5C2812" if sisa > 0 else "#D52B27"
            )

            # Mengaktifkan atau menonaktifkan tombol pilih sesuai ketersediaan stok
            widgets["btn_pilih"].config(
                text="+ Pilih" if sisa > 0 else "Habis",
                state="normal" if sisa > 0 else "disabled",
                bg="#D52B27" if sisa > 0 else "#F1D6B8",
                fg="#FFF9EF" if sisa > 0 else "#5C2812"
            )

    # Step 23: Mencatat item (beserta variannya) ke keranjang,
    # lalu memperbarui tampilan keranjang di layar.
    def masukkan_ke_keranjang(self, nama_dasar, label_tampil, harga_satuan):
        stok = self.pengelola.ambil_stok(nama_dasar)
        if self.hitung_di_keranjang(nama_dasar) + 1 > stok:
            messagebox.showwarning("Stok Habis", f"Stok {nama_dasar} tidak cukup!")
            return

        # Menambah jumlah jika item sudah ada di keranjang, atau membuat entri baru jika belum ada
        if label_tampil in self.keranjang:
            self.keranjang[label_tampil]["jumlah"] += 1
        else:
            self.keranjang[label_tampil] = {
                "menu_dasar": nama_dasar,
                "harga": harga_satuan,
                "jumlah": 1
            }
        self.update_tampilan_keranjang()

    # Step 24: Mengubah jumlah item di keranjang (+ / -) dan menghapus item jika jumlahnya menjadi 0.
    def ubah_jumlah_item(self, label_tampil, delta):
        if label_tampil not in self.keranjang:
            return

        item = self.keranjang[label_tampil]
        nama_dasar = item["menu_dasar"]

        if delta > 0:
            # Memastikan penambahan item tidak melebihi stok tersedia
            stok = self.pengelola.ambil_stok(nama_dasar)
            if self.hitung_di_keranjang(nama_dasar) + 1 > stok:
                messagebox.showwarning("Stok Habis", f"Stok {nama_dasar} sudah mencapai batas!")
                return
            item["jumlah"] += 1
        else:
            # Mengurangi jumlah item dan menghapusnya dari keranjang jika jumlahnya menjadi 0
            item["jumlah"] -= 1
            if item["jumlah"] <= 0:
                del self.keranjang[label_tampil]

        self.update_tampilan_keranjang()

    # Step 25: Membuka jendela pop-up pemilihan varian sesuai tipe menu.
    def buka_popup_varian(self, nama_barang):
        info = MENU_AWAL[nama_barang]
        tipe = info["tipe"]
        harga_dasar = info["harga"]

        # Menu tanpa varian langsung masuk keranjang tanpa membuka pop-up
        if tipe == "polos":
            self.masukkan_ke_keranjang(nama_barang, nama_barang, harga_dasar)
            return

        # Membuat jendela pop-up untuk memilih varian
        popup = tk.Toplevel(self.root)
        popup.title(f"Pilih Varian - {nama_barang}")
        popup.geometry("390x380")
        popup.configure(bg="#FFFDF9")
        popup.transient(self.root)
        popup.grab_set()

        tk.Label(
            popup, text=nama_barang.upper(), bg="#D52B27", fg="#FFF9EF",
            font=("Arial", 11, "bold"), pady=8
        ).pack(fill="x")

        konten = tk.Frame(popup, bg="#FFFDF9", padx=18, pady=12)
        konten.pack(fill="both", expand=True)

        # Menyimpan pilihan awal tiap opsi varian di pop-up
        var_bagian = tk.StringVar(value=list(SELISIH_HARGA_AYAM.keys())[0])
        var_sambal = tk.StringVar(value=OPSI_SAMBAL[0])
        var_saus_mandi = tk.StringVar(value=OPSI_SAUS_MANDI[0])
        var_saus_katsu = tk.StringVar(value=OPSI_SAUS_KATSU[0])
        var_ukuran = tk.StringVar(value="Reguler")

        # Menampilkan opsi bagian ayam untuk kategori menu ayam
        if tipe in ("ayam_sambal", "ayam_mandi", "ayam_bakar"):
            tk.Label(
                konten, text="1. Pilih Bagian Ayam:", bg="#FFFDF9", fg="#5C2812",
                font=("Arial", 10, "bold")
            ).pack(anchor="w")
            frame_ayam = tk.Frame(konten, bg="#FFFDF9")
            frame_ayam.pack(fill="x", pady=(2, 10))
            for i, (bagian, selisih) in enumerate(SELISIH_HARGA_AYAM.items()):
                teks_opsi = bagian if selisih == 0 else f"{bagian} (+Rp {selisih:,})"
                tk.Radiobutton(
                    frame_ayam, text=teks_opsi, variable=var_bagian, value=bagian,
                    bg="#FFFDF9", fg="#5C2812", selectcolor="#FFF3DF", font=("Arial", 9, "bold")
                ).grid(row=i // 2, column=i % 2, sticky="w", padx=(0, 12))

        # Menampilkan opsi sambal untuk menu yang memerlukan pilihan sambal
        if tipe in ("ayam_sambal", "kulit_sambal"):
            judul_sambal = "2. Pilih Sambal:" if tipe == "ayam_sambal" else "Pilih Sambal:"
            tk.Label(
                konten, text=judul_sambal, bg="#FFFDF9", fg="#5C2812",
                font=("Arial", 10, "bold")
            ).pack(anchor="w")
            frame_sambal = tk.Frame(konten, bg="#FFFDF9")
            frame_sambal.pack(fill="x", pady=(2, 10))
            for i, sambal in enumerate(OPSI_SAMBAL):
                tk.Radiobutton(
                    frame_sambal, text=sambal, variable=var_sambal, value=sambal,
                    bg="#FFFDF9", fg="#5C2812", selectcolor="#FFF3DF", font=("Arial", 9, "bold")
                ).grid(row=i // 2, column=i % 2, sticky="w", padx=(0, 15))

        # Menampilkan opsi saus untuk menu ayam celup krispi (ayam_mandi)
        if tipe == "ayam_mandi":
            tk.Label(
                konten, text="2. Pilih Saus:", bg="#FFFDF9", fg="#5C2812",
                font=("Arial", 10, "bold")
            ).pack(anchor="w")
            frame_mandi = tk.Frame(konten, bg="#FFFDF9")
            frame_mandi.pack(fill="x", pady=(2, 10))
            for i, saus in enumerate(OPSI_SAUS_MANDI):
                tk.Radiobutton(
                    frame_mandi, text=saus, variable=var_saus_mandi, value=saus,
                    bg="#FFFDF9", fg="#5C2812", selectcolor="#FFF3DF", font=("Arial", 9, "bold")
                ).grid(row=i // 2, column=i % 2, sticky="w", padx=(0, 20))

        # Menampilkan opsi saus untuk menu ayam katsu
        if tipe == "katsu":
            tk.Label(
                konten, text="Pilih Saus Katsu:", bg="#FFFDF9", fg="#5C2812",
                font=("Arial", 10, "bold")
            ).pack(anchor="w")
            for saus in OPSI_SAUS_KATSU:
                tk.Radiobutton(
                    konten, text=saus, variable=var_saus_katsu, value=saus,
                    bg="#FFFDF9", fg="#5C2812", selectcolor="#FFF3DF", font=("Arial", 9, "bold")
                ).pack(anchor="w")

        # Menampilkan opsi ukuran gelas (Reguler/Jumbo) untuk menu es
        if tipe == "es":
            tk.Label(
                konten, text="Pilih Ukuran Gelas:", bg="#FFFDF9", fg="#5C2812",
                font=("Arial", 10, "bold")
            ).pack(anchor="w")
            tk.Radiobutton(
                konten, text=f"Reguler (Rp {harga_dasar:,})",
                variable=var_ukuran, value="Reguler", bg="#FFFDF9", fg="#5C2812",
                selectcolor="#FFF3DF", font=("Arial", 9, "bold")
            ).pack(anchor="w", pady=2)
            tk.Radiobutton(
                konten, text=f"Jumbo (+Rp {TAMBAHAN_HARGA_JUMBO:,})",
                variable=var_ukuran, value="Jumbo", bg="#FFFDF9", fg="#5C2812",
                selectcolor="#FFF3DF", font=("Arial", 9, "bold")
            ).pack(anchor="w", pady=2)

        # Menghitung harga akhir dan label varian, menutup pop-up, lalu memasukkan item ke keranjang
        def konfirmasi():
            harga_final = harga_dasar
            if tipe in ("ayam_sambal", "ayam_mandi", "ayam_bakar"):
                harga_final += SELISIH_HARGA_AYAM[var_bagian.get()]

            if tipe == "ayam_sambal":
                label = f"{nama_barang} ({var_bagian.get()}, {var_sambal.get()})"
            elif tipe == "kulit_sambal":
                label = f"{nama_barang} ({var_sambal.get()})"
            elif tipe == "ayam_mandi":
                label = f"{nama_barang} ({var_bagian.get()}, Saus {var_saus_mandi.get()})"
            elif tipe == "ayam_bakar":
                label = f"{nama_barang} ({var_bagian.get()})"
            elif tipe == "katsu":
                label = f"{nama_barang} ({var_saus_katsu.get()})"
            elif tipe == "es":
                ukuran = var_ukuran.get()
                if ukuran == "Jumbo":
                    harga_final += TAMBAHAN_HARGA_JUMBO
                label = f"{nama_barang} ({ukuran})"
            else:
                label = nama_barang

            popup.destroy()
            self.masukkan_ke_keranjang(nama_barang, label, harga_final)

        tk.Button(
            popup, text="Tambahkan ke Keranjang", bg="#D52B27", fg="#FFF9EF",
            activebackground="#A91F1B", activeforeground="#FFF9EF",
            font=("Arial", 10, "bold"), pady=8, command=konfirmasi
        ).pack(fill="x", padx=18, pady=(0, 14))

    # Step 26: Memastikan masih ada sisa stok sebelum menampilkan pop-up pilihan varian.
    def tambah_barang(self, nama_barang):
        stok = self.pengelola.ambil_stok(nama_barang)
        if self.hitung_di_keranjang(nama_barang) + 1 > stok:
            messagebox.showwarning("Stok Habis", f"Stok {nama_barang} tidak cukup!")
            return
        self.buka_popup_varian(nama_barang)

    # Step 27: Mengosongkan keranjang dan mengembalikan input pembayaran ke kondisi awal.
    def reset_keranjang(self):
        self.keranjang.clear()
        self.entry_bayar.config(state="normal")
        self.entry_bayar.delete(0, tk.END)
        self.metode_bayar.set("Tunai")
        self.ubah_metode_bayar()
        self.update_tampilan_keranjang()

    # Step 28: Mengatur kolom uang pembeli agar otomatis terisi dan terkunci saat QRIS dipilih,
    # atau kembali bisa diketik saat metode bayar Tunai.
    def ubah_metode_bayar(self):
        if self.metode_bayar.get() == "QRIS":
            self.entry_bayar.config(state="normal")
            self.entry_bayar.delete(0, tk.END)
            self.entry_bayar.insert(0, str(self.total_harga))
            self.entry_bayar.config(state="readonly")
        else:
            self.entry_bayar.config(state="normal")
            if self.entry_bayar.get().strip() == str(self.total_harga) and self.total_harga > 0:
                self.entry_bayar.delete(0, tk.END)

    # Step 29: Memperbarui daftar item di keranjang, menghitung total harga,
    # menyamakan nominal QRIS, serta memperbarui sisa stok dan status tombol pilih pada menu.
    def update_tampilan_keranjang(self):
        self.total_harga = 0

        for widget in self.frame_isi_keranjang.winfo_children():
            widget.destroy()

        # Menampilkan teks kosong jika belum ada item di keranjang
        if not self.keranjang:
            tk.Label(
                self.frame_isi_keranjang, text="Belum ada pesanan di keranjang",
                bg="#FFFDF9", fg="#5C2812", font=("Arial", 9, "italic"), pady=40
            ).pack(fill="x")
        else:
            # Membuat baris item beserta tombol kurang (-), jumlah, dan tambah (+)
            for label, item in self.keranjang.items():
                subtotal = item["harga"] * item["jumlah"]
                self.total_harga += subtotal

                baris = tk.Frame(
                    self.frame_isi_keranjang, bg="#FFF8EC", bd=1,
                    relief="solid", padx=8, pady=6
                )
                baris.pack(fill="x", pady=3, padx=2)

                info_kiri = tk.Frame(baris, bg="#FFF8EC")
                info_kiri.pack(side="left", fill="x", expand=True)

                tk.Label(
                    info_kiri, text=label, bg="#FFF8EC", fg="#5C2812",
                    font=("Arial", 9, "bold"), anchor="w", justify="left", wraplength=240
                ).pack(anchor="w")

                tk.Label(
                    info_kiri, text=f"@ Rp {item['harga']:,}  •  Rp {subtotal:,}",
                    bg="#FFF8EC", fg="#C9362E", font=("Arial", 8, "bold"), anchor="w"
                ).pack(anchor="w")

                kontrol_kanan = tk.Frame(baris, bg="#FFF8EC")
                kontrol_kanan.pack(side="right", padx=(6, 0))

                tk.Button(
                    kontrol_kanan, text="-", width=2, bg="#FFD36E", fg="#5C2812",
                    activebackground="#FFC64A", activeforeground="#5C2812",
                    font=("Arial", 9, "bold"), relief="flat", cursor="hand2",
                    command=lambda lbl=label: self.ubah_jumlah_item(lbl, -1)
                ).pack(side="left")

                tk.Label(
                    kontrol_kanan, text=str(item["jumlah"]), width=3,
                    bg="#FFF8EC", fg="#5C2812", font=("Arial", 9, "bold")
                ).pack(side="left")

                tk.Button(
                    kontrol_kanan, text="+", width=2, bg="#F8B45A", fg="#5C2812",
                    activebackground="#F5A33B", activeforeground="#5C2812",
                    font=("Arial", 9, "bold"), relief="flat", cursor="hand2",
                    command=lambda lbl=label: self.ubah_jumlah_item(lbl, 1)
                ).pack(side="left")

        # Memperbarui area scroll keranjang setelah seluruh item ditampilkan
        self.frame_isi_keranjang.update_idletasks()
        self.canvas_keranjang.configure(scrollregion=self.canvas_keranjang.bbox("all"))

        # Memperbarui label total belanja dan menyamakan nominal jika metode QRIS aktif
        self.label_total.config(text=f"Total: Rp {self.total_harga:,}")
        if self.metode_bayar.get() == "QRIS":
            self.entry_bayar.config(state="normal")
            self.entry_bayar.delete(0, tk.END)
            self.entry_bayar.insert(0, str(self.total_harga))
            self.entry_bayar.config(state="readonly")
        self.refresh_tombol_menu()

    # Step 30: Mencatat transaksi ke riwayat penjualan, memperbarui statistik shift,
    # menyimpan ke JSON, mereset keranjang, lalu menampilkan struk.
    def selesaikan_transaksi(self, uang_bayar, kembalian, metode):
        nama_kasir = self.shift_aktif["kasir"]
        self.pengelola.catat_transaksi(nama_kasir, metode, self.keranjang, self.total_harga)

        # Menambah jumlah transaksi dan omzet pada sesi shift yang sedang berjalan
        self.shift_aktif["transaksi_shift"] += 1
        self.shift_aktif["omzet_shift"] += self.total_harga

        # Menyimpan salinan keranjang dan total sebelum direset untuk dicetak ke struk
        salinan_keranjang = {k: dict(v) for k, v in self.keranjang.items()}
        salinan_total = self.total_harga
        self.reset_keranjang()

        self.tampilkan_struk(salinan_keranjang, salinan_total, uang_bayar, kembalian, nama_kasir, metode)

    # Step 31: Menampilkan pop-up QRIS, memutar suara konfirmasi saat dikonfirmasi, lalu menyelesaikan transaksi.
    def buka_popup_qris(self, nominal_tagihan):
        win_qris = tk.Toplevel(self.root)
        win_qris.title("Pembayaran QRIS - Warung Bersama")
        win_qris.geometry("350x490")
        win_qris.configure(bg="#FFF3DF")
        win_qris.transient(self.root)
        win_qris.grab_set()

        tk.Label(
            win_qris, text="PEMBAYARAN QRIS", bg="#D52B27", fg="#FFF9EF",
            font=("Arial", 12, "bold"), pady=8
        ).pack(fill="x")

        kartu_qris = tk.Frame(win_qris, bg="#FFFDF9", bd=1, relief="solid", padx=14, pady=10)
        kartu_qris.pack(fill="both", expand=True, padx=16, pady=12)

        tk.Label(
            kartu_qris, text="WARUNG BERSAMA", bg="#FFFDF9", fg="#5C2812",
            font=("Arial", 10, "bold")
        ).pack()

        tk.Label(
            kartu_qris, text=f"Total Tagihan: Rp {nominal_tagihan:,}", bg="#FFFDF9",
            fg="#D52B27", font=("Arial", 11, "bold"), pady=3
        ).pack()

        # Memuat gambar QRIS dan menyimpannya di referensi_qris agar tidak terhapus garbage collector
        foto_qris = self.buat_gambar_qris((150, 150))
        self.referensi_qris["aktif"] = foto_qris
        tk.Label(kartu_qris, image=foto_qris, bg="#FFFDF9", bd=1, relief="solid").pack(pady=6)

        tk.Label(
            kartu_qris, text="Scan QR pada aplikasi e-wallet / m-Banking",
            bg="#FFFDF9", fg="#5C2812", font=("Arial", 8), justify="center"
        ).pack(pady=(2, 8))

        # Menjalankan bunyi konfirmasi, menutup pop-up QRIS, lalu memproses transaksi
        def konfirmasi_qris():
            self.bunyi_konfirmasi_qris()
            win_qris.destroy()
            self.selesaikan_transaksi(nominal_tagihan, 0, "QRIS")

        tk.Button(
            kartu_qris, text="Konfirmasi Pembayaran QRIS", bg="#ebb92e", fg="white",
            activebackground="#e4b123", activeforeground="white",
            font=("Arial", 9, "bold"), pady=7, cursor="hand2", command=konfirmasi_qris
        ).pack(fill="x", pady=(0, 5))

        tk.Button(
            kartu_qris, text="Batal", bg="#ef4444", fg="white",
            activebackground="#dc2626", activeforeground="white",
            font=("Arial", 9, "bold"), pady=6, cursor="hand2", command=win_qris.destroy
        ).pack(fill="x")

    # Step 32: Memastikan keranjang terisi dan nominal pembayaran valid sebelum memproses Tunai atau QRIS.
    def proses_checkout(self):
        if not self.keranjang:
            messagebox.showwarning("Peringatan", "Keranjang masih kosong!")
            return

        metode = self.metode_bayar.get()

        if metode == "QRIS":
            self.buka_popup_qris(self.total_harga)
            return

        # Memastikan input uang tunai berupa angka dan mencukupi total belanja
        try:
            uang_bayar = int(self.entry_bayar.get().replace(".", "").replace(",", "").strip())
        except ValueError:
            messagebox.showerror("Error", "Masukkan nominal uang bayar berupa angka!")
            return

        if uang_bayar < self.total_harga:
            messagebox.showerror("Uang Kurang", "Uang kurang dari total belanja!")
            return

        kembalian = uang_bayar - self.total_harga
        self.selesaikan_transaksi(uang_bayar, kembalian, "Tunai")

    # Step 33: Membuka jendela struk pembayaran berisi rincian pesanan, total, bayar, dan kembalian.
    def tampilkan_struk(self, isi_keranjang, total, uang_bayar, kembalian, nama_kasir, metode="Tunai"):
        jendela_struk = tk.Toplevel(self.root)
        jendela_struk.title("Struk Pembayaran")
        jendela_struk.geometry("360x480")
        jendela_struk.configure(bg="#FFF3DF")

        waktu_sekarang = datetime.now().strftime("%d-%m-%Y %H:%M")

        # Menyusun format teks struk belanja
        isi_struk = "======================================\n"
        isi_struk += "            WARUNG BERSAMA \n\n"
        isi_struk += f"Waktu  : {waktu_sekarang}\n"
        isi_struk += f"Kasir  : {nama_kasir}\n"
        isi_struk += f"Metode : {metode.upper()}\n\n"
        isi_struk += "======================================\n\n"

        for label, item in isi_keranjang.items():
            harga = item["harga"]
            jumlah = item["jumlah"]
            isi_struk += f"{label}\n"
            isi_struk += f"  {jumlah} x Rp {harga:,} = Rp {harga * jumlah:,}\n\n"

        isi_struk += "--------------------------------------\n\n"
        isi_struk += f"TOTAL     : Rp {total:,}\n"
        isi_struk += f"BAYAR     : Rp {uang_bayar:,}\n"
        isi_struk += f"KEMBALIAN : Rp {kembalian:,}\n\n"
        isi_struk += "======================================\n\n\n"
        isi_struk += "    Terima Kasih Sudah Berbelanja!    \n"

        # Menampilkan teks struk dalam kotak teks yang dikunci agar tidak bisa diedit
        kotak_teks = tk.Text(
            jendela_struk, font=("Courier", 10), bg="#FFFDF9",
            fg="#000000", padx=10, pady=10
        )
        kotak_teks.pack(fill="both", expand=True)
        kotak_teks.insert("1.0", isi_struk)
        kotak_teks.config(state="disabled")

        tk.Button(
            jendela_struk, text="Transaksi Baru", bg="#D52B27", fg="#FFF9EF",
            activebackground="#A91F1B", activeforeground="#FFF9EF",
            font=("Arial", 10, "bold"), pady=8, command=jendela_struk.destroy
        ).pack(fill="x")

    # ------------------------------------------
    # FITUR KELOLA STOK & LAPORAN HARIAN
    # ------------------------------------------

    # Step 34: Membuka jendela kelola stok untuk melihat stok, menambah stok,
    # dan mencatat riwayat penambahan stok ke JSON.
    def buka_kelola_stok(self):
        win = tk.Toplevel(self.root)
        win.title("Kelola Stok")
        win.geometry("420x440")
        win.configure(bg="#FFF3DF")

        tk.Label(
            win, text="TAMBAH STOK", bg="#D52B27", fg="#FFF9EF",
            font=("Arial", 12, "bold"), pady=8
        ).pack(fill="x")

        # Membuat tabel daftar barang dan jumlah stok saat ini
        tree = ttk.Treeview(win, columns=("barang", "stok"), show="headings", height=7)
        tree.heading("barang", text="Barang")
        tree.heading("stok", text="Stok Sekarang")
        tree.column("barang", width=220)
        tree.column("stok", width=120, anchor="center")
        tree.pack(fill="x", padx=15, pady=(12, 8))

        # Memuat ulang isi tabel stok dari data tersimpan
        def isi_tabel():
            tree.delete(*tree.get_children())
            for nama in MENU_AWAL:
                tree.insert("", tk.END, values=(nama, self.pengelola.ambil_stok(nama)))

        isi_tabel()

        # Membuat form pemilihan barang dan input jumlah tambahan stok
        form = tk.Frame(win, bg="#FFF3DF")
        form.pack(fill="x", padx=15, pady=5)

        tk.Label(form, text="Barang:", bg="#FFF3DF", fg="#5C2812", font=("Arial", 10)).grid(row=0, column=0, sticky="w", pady=4)
        combo = ttk.Combobox(form, values=list(MENU_AWAL.keys()), state="readonly", width=22)
        combo.grid(row=0, column=1, padx=8, pady=4)
        combo.current(0)

        tk.Label(form, text="Jumlah tambah:", bg="#FFF3DF", fg="#5C2812", font=("Arial", 10)).grid(row=1, column=0, sticky="w", pady=4)
        entry_jumlah = tk.Entry(form, font=("Arial", 11), width=10, bg="#FFF9EF", fg="#5C2812")
        entry_jumlah.grid(row=1, column=1, padx=8, pady=4, sticky="w")

        # Memvalidasi input jumlah, memperbarui stok & log tambah_stok, lalu memperbarui tampilan
        def simpan_tambahan():
            nama = combo.get()
            try:
                jumlah = int(entry_jumlah.get())
            except ValueError:
                messagebox.showerror("Error", "Jumlah harus berupa angka!", parent=win)
                return
            if jumlah <= 0:
                messagebox.showerror("Error", "Jumlah harus lebih dari 0!", parent=win)
                return

            self.pengelola.tambah_stok_barang(nama, jumlah, self.shift_aktif["kasir"])

            entry_jumlah.delete(0, tk.END)
            isi_tabel()
            self.refresh_tombol_menu()
            messagebox.showinfo("Berhasil", f"Stok {nama} bertambah {jumlah}.", parent=win)

        tk.Button(
            win, text="Tambah Stok", bg="#D52B27", fg="#FFF9EF",
            activebackground="#A91F1B", activeforeground="#FFF9EF",
            font=("Arial", 10, "bold"), pady=7, command=simpan_tambahan
        ).pack(fill="x", padx=15, pady=10)

    # Step 35: Membuka jendela laporan harian berisi filter tanggal, tabel stok & pendapatan,
    # ringkasan omzet, serta rincian log transaksi, penambahan stok, dan tutup shift.
    def buka_laporan(self):
        win = tk.Toplevel(self.root)
        win.title("Laporan Harian")
        win.geometry("780x540")
        win.configure(bg="#FFF3DF")

        tk.Label(
            win, text="LAPORAN HARIAN", bg="#D52B27", fg="#FFF9EF",
            font=("Arial", 12, "bold"), pady=8
        ).pack(fill="x")

        # Membuat baris input tanggal dan tombol tampilkan / hari ini
        atas = tk.Frame(win, bg="#FFF3DF")
        atas.pack(fill="x", padx=15, pady=10)

        tk.Label(atas, text="Tanggal (YYYY-MM-DD):", bg="#FFF3DF", fg="#5C2812", font=("Arial", 10)).pack(side="left")
        entry_tgl = tk.Entry(atas, font=("Arial", 11), width=12, bg="#FFF9EF", fg="#5C2812")
        entry_tgl.pack(side="left", padx=8)
        entry_tgl.insert(0, self.tanggal_hari_ini())

        # Membuat tabel rekap stok dan pendapatan per barang
        kolom = ("barang", "awal", "tambah", "terjual", "akhir", "pendapatan")
        tree = ttk.Treeview(win, columns=kolom, show="headings", height=7)
        judul = {
            "barang": "Barang", "awal": "Stok Awal", "tambah": "Tambah Stok",
            "terjual": "Terjual", "akhir": "Stok Akhir", "pendapatan": "Pendapatan"
        }
        for k in kolom:
            tree.heading(k, text=judul[k])
            tree.column(k, width=110, anchor="center")
        tree.column("barang", width=170, anchor="w")
        tree.column("pendapatan", width=130, anchor="e")
        tree.pack(fill="x", padx=15)

        label_ringkas = tk.Label(
            win, text="", bg="#FFF3DF", fg="#D52B27",
            font=("Arial", 11, "bold"), anchor="w", justify="left"
        )
        label_ringkas.pack(fill="x", padx=15, pady=8)

        tk.Label(
            win, text="Rincian Transaksi, Penambahan Stok & Shift:", bg="#FFF3DF",
            fg="#5C2812", font=("Arial", 10, "bold"), anchor="w"
        ).pack(fill="x", padx=15)

        kotak = tk.Text(win, font=("Courier", 9), height=10, bg="#FFF9EF", fg="#5C2812")
        kotak.pack(fill="both", expand=True, padx=15, pady=(2, 12))

        # Memvalidasi format tanggal lalu mengisi tabel, ringkasan, dan rincian log harian
        def tampilkan():
            tanggal = entry_tgl.get().strip()
            try:
                datetime.strptime(tanggal, "%Y-%m-%d")
            except ValueError:
                messagebox.showerror("Error", "Format tanggal harus YYYY-MM-DD, contoh: 2026-12-01", parent=win)
                return

            baris, omzet, jml_transaksi = self.pengelola.hitung_laporan(tanggal)

            tree.delete(*tree.get_children())
            for nama, awal, tambah, terjual, akhir, pendapatan in baris:
                tree.insert("", tk.END, values=(nama, awal, tambah, terjual, akhir, f"Rp {pendapatan:,}"))

            total_item = sum(b[3] for b in baris)
            label_ringkas.config(
                text=f"Transaksi: {jml_transaksi}   |   Item terjual: {total_item}   |   Total Pendapatan: Rp {omzet:,}"
            )

            kotak.config(state="normal")
            kotak.delete("1.0", tk.END)

            # Menampilkan log transaksi pada tanggal yang dipilih
            kotak.insert(tk.END, "-- TRANSAKSI --\n")
            ada = False
            for p in self.pengelola.data["penjualan"]:
                if p["tanggal"] == tanggal:
                    ada = True
                    kasir_tx = p.get("kasir", "-")
                    metode_tx = p.get("metode", "Tunai").upper()
                    daftar = ", ".join(f"{n} x{i['jumlah']}" for n, i in p["items"].items())
                    kotak.insert(tk.END, f"{p['waktu']} [{kasir_tx}] ({metode_tx})  Rp {p['total']:>9,}  {daftar}\n")
            if not ada:
                kotak.insert(tk.END, "(tidak ada transaksi)\n")

            # Menampilkan log penambahan stok pada tanggal yang dipilih
            kotak.insert(tk.END, "\n-- PENAMBAHAN STOK --\n")
            ada = False
            for t in self.pengelola.data["tambah_stok"]:
                if t["tanggal"] == tanggal:
                    ada = True
                    kasir_st = t.get("kasir", "-")
                    kotak.insert(tk.END, f"{t['waktu']} [{kasir_st}]  {t['barang']} +{t['jumlah']}\n")
            if not ada:
                kotak.insert(tk.END, "(tidak ada penambahan stok)\n")

            # Menampilkan riwayat tutup shift pada tanggal yang dipilih
            kotak.insert(tk.END, "\n-- RIWAYAT TUTUP SHIFT --\n")
            ada = False
            for s in self.pengelola.data.get("riwayat_shift", []):
                if s["mulai"].startswith(tanggal):
                    ada = True
                    kotak.insert(
                        tk.END,
                        f"{s['kasir']} ({s['mulai'].split(' ')[1]} - {s['selesai'].split(' ')[1]}) | "
                        f"{s['jumlah_transaksi']} trx | Rp {s['total_omzet']:,}\n"
                    )
            if not ada:
                kotak.insert(tk.END, "(belum ada shift yang ditutup pada tanggal ini)\n")

            kotak.config(state="disabled")

        # Mengembalikan kolom tanggal ke hari ini dan langsung memuat ulang laporan
        def hari_ini():
            entry_tgl.delete(0, tk.END)
            entry_tgl.insert(0, self.tanggal_hari_ini())
            tampilkan()

        tk.Button(
            atas, text="Tampilkan", bg="#D52B27", fg="#FFF9EF",
            activebackground="#A91F1B", activeforeground="#FFF9EF",
            font=("Arial", 9, "bold"), command=tampilkan
        ).pack(side="left", padx=4)
        tk.Button(
            atas, text="Hari Ini", bg="#FFC64A", fg="#5C2812",
            font=("Arial", 9, "bold"), command=hari_ini
        ).pack(side="left")

        tampilkan()

    # ------------------------------------------
    # PEMBANGUNAN TAMPILAN GUI TKINTER
    # ------------------------------------------

    # Step 36: Membuat halaman login shift kasir dengan background dan kartu input nama kasir.
    def _bangun_halaman_login(self):
        self.frame_login = tk.Frame(self.root, bg="#FFF3DF")
        self.pasang_background(self.frame_login, FILE_BG_LOGIN, "login")

        kartu_login = tk.Frame(
            self.frame_login, bg="#FFF9EF", bd=2,
            relief="solid", padx=35, pady=30
        )
        kartu_login.place(relx=0.5, rely=0.5, anchor="center")

        tk.Label(
            kartu_login, text="WARUNG BERSAMA", bg="#FFF9EF", fg="#D52B27",
            font=("Arial", 16, "bold")
        ).pack(pady=(0, 4))

        tk.Label(
            kartu_login, text="Kasir yang Bertugas", bg="#FFF9EF", fg="#5C2812",
            font=("Arial", 10)
        ).pack(pady=(0, 20))

        tk.Label(
            kartu_login, text="Nama Kasir:", bg="#FFF9EF", fg="#5C2812",
            font=("Arial", 10, "bold"), anchor="w"
        ).pack(fill="x", pady=(0, 5))

        # Kolom input nama kasir (mendukung tekan Enter untuk langsung mulai shift)
        self.entry_nama_kasir = tk.Entry(
            kartu_login, font=("Arial", 12), width=26, bd=2,
            relief="groove", bg="#FFF3DF", fg="#5C2812"
        )
        self.entry_nama_kasir.pack(pady=(0, 18), ipady=4)
        self.entry_nama_kasir.bind("<Return>", self.proses_login)

        tk.Button(
            kartu_login, text="Mulai Shift Kasir", bg="#D52B27", fg="#FFF9EF",
            activebackground="#A91F1B", activeforeground="#FFF9EF",
            font=("Arial", 11, "bold"), pady=8, cursor="hand2", command=self.proses_login
        ).pack(fill="x")

    # Step 37: Membangun halaman utama kasir (header, grid kartu menu, dan keranjang pembayaran).
    def _bangun_halaman_kasir(self):
        self.frame_kasir = tk.Frame(self.root, bg="#FFF3DF")
        self.pasang_background(self.frame_kasir, FILE_BG_KASIR, "kasir")

        # Bagian atas layar: info kasir aktif, menu kelola/laporan, dan tombol tutup shift
        header_bar = tk.Frame(self.frame_kasir, bg="#D52B27", padx=15, pady=8)
        header_bar.pack(fill="x")

        tk.Label(
            header_bar, text="KASIR WARUNG BERSAMA", bg="#D52B27", fg="#FFF9EF",
            font=("Arial", 13, "bold")
        ).pack(side="left")

        panel_header_kanan = tk.Frame(header_bar, bg="#D52B27")
        panel_header_kanan.pack(side="right")

        self.label_kasir_aktif = tk.Label(
            panel_header_kanan, text="Kasir: -", bg="#FFF9EF", fg="#5C2812",
            font=("Arial", 9, "bold"), padx=10, pady=5
        )
        self.label_kasir_aktif.pack(side="left", padx=(0, 8))

        # Membuat tombol dropdown untuk akses kelola stok dan laporan harian
        btn_opsi_admin = tk.Menubutton(
            panel_header_kanan, text="⚙ Kelola & Laporan ▾", bg="#FFC64A", fg="#5C2812",
            activebackground="#F5A33B", activeforeground="#5C2812",
            font=("Arial", 9, "bold"), padx=10, pady=5, relief="raised", cursor="hand2"
        )
        menu_dropdown_admin = tk.Menu(
            btn_opsi_admin, tearoff=0, font=("Arial", 10),
            bg="#FFF9EF", fg="#5C2812",
            activebackground="#FFC64A", activeforeground="#5C2812"
        )
        menu_dropdown_admin.add_command(label="📦 Kelola Stok Barang", command=self.buka_kelola_stok)
        menu_dropdown_admin.add_command(label="📊 Laporan Penjualan Harian", command=self.buka_laporan)
        btn_opsi_admin.config(menu=menu_dropdown_admin)
        btn_opsi_admin.pack(side="left", padx=(0, 8))

        btn_tutup_shift = tk.Button(
            panel_header_kanan, text="⏹ Tutup Shift", bg="#F5A33B", fg="#5C2812",
            activebackground="#FFC64A", activeforeground="#5C2812",
            font=("Arial", 9, "bold"), padx=10, pady=4, cursor="hand2",
            command=self.konfirmasi_tutup_shift
        )
        btn_tutup_shift.pack(side="left")

        frame_utama = tk.Frame(self.frame_kasir, bg="#FFF3DF", padx=12, pady=10)
        frame_utama.pack(fill="both", expand=True, padx=18, pady=10)

        # --- BAGIAN KIRI: GRID KARTU MENU + FOTO ---
        frame_kiri = tk.LabelFrame(
            frame_utama, text=" Pilih Menu ", font=("Arial", 10, "bold"),
            bg="#FFFDF9", fg="#5C2812", padx=8, pady=8, height=540
        )
        frame_kiri.pack(side="left", fill="both", expand=True, padx=(0, 12))
        frame_kiri.pack_propagate(False)

        wadah_canvas_menu = tk.Frame(frame_kiri, bg="#FFFDF9")
        wadah_canvas_menu.pack(fill="both", expand=True)

        # Menyiapkan canvas dan scrollbar untuk daftar menu
        canvas_menu = tk.Canvas(wadah_canvas_menu, bg="#FFFDF9", highlightthickness=0)
        scrollbar_menu_y = ttk.Scrollbar(wadah_canvas_menu, orient="vertical", command=canvas_menu.yview)
        scrollbar_menu_x = ttk.Scrollbar(wadah_canvas_menu, orient="horizontal", command=canvas_menu.xview)
        frame_grid_menu = tk.Frame(canvas_menu, bg="#FFFDF9")

        canvas_menu.create_window((0, 0), window=frame_grid_menu, anchor="nw")
        canvas_menu.configure(
            yscrollcommand=scrollbar_menu_y.set,
            xscrollcommand=scrollbar_menu_x.set
        )

        scrollbar_menu_y.pack(side="right", fill="y")
        scrollbar_menu_x.pack(side="bottom", fill="x")
        canvas_menu.pack(side="left", fill="both", expand=True)

        # Membuat kartu menu per item (foto, nama, harga, stok, dan tombol + Pilih)
        for idx, (nama, info) in enumerate(MENU_AWAL.items()):
            baris = idx // JUMLAH_KOLOM
            kolom = idx % JUMLAH_KOLOM

            card = tk.Frame(
                frame_grid_menu, bg="#FFFDF9", bd=1,
                relief="solid", padx=8, pady=6, width=155, height=222
            )
            card.grid(row=baris, column=kolom, padx=6, pady=6, sticky="nsew")
            card.grid_propagate(False)

            foto = self.muat_foto_menu(info["gambar"], ukuran=(135, 102))
            self.referensi_gambar[nama] = foto
            lbl_foto = tk.Label(card, image=foto, bg="#FFFDF9", bd=0, cursor="hand2")
            lbl_foto.pack(pady=(0, 4))
            lbl_foto.bind("<Button-1>", lambda e, n=nama: self.tambah_barang(n))

            tk.Label(
                card, text=nama, bg="#FFFDF9", fg="#5C2812",
                font=("Arial", 9, "bold"), wraplength=138, justify="center", height=2
            ).pack()

            tk.Label(
                card, text=f"Rp {info['harga']:,}", bg="#FFFDF9",
                fg="#D52B27", font=("Arial", 9, "bold")
            ).pack()
            lbl_stok = tk.Label(
                card, text=f"Stok: {info['stok']}", bg="#FFFDF9",
                fg="#5C2812", font=("Arial", 8)
            )
            lbl_stok.pack(pady=(0, 2))

            btn_pilih = tk.Button(
                card, text="+ Pilih", bg="#D52B27", fg="#FFF9EF",
                activebackground="#A91F1B", activeforeground="#FFF9EF",
                font=("Arial", 8, "bold"), relief="flat", cursor="hand2",
                command=lambda n=nama: self.tambah_barang(n)
            )
            btn_pilih.pack(fill="x", side="bottom")

            self.kartu_menu_widgets[nama] = {"lbl_stok": lbl_stok, "btn_pilih": btn_pilih}

        # Menyesuaikan batas area scroll canvas menu setelah semua kartu terbentuk
        frame_grid_menu.update_idletasks()
        canvas_menu.configure(scrollregion=canvas_menu.bbox("all"))

        # --- BAGIAN KANAN: KERANJANG & PEMBAYARAN ---
        frame_kanan = tk.LabelFrame(
            frame_utama, text=" Keranjang Belanja ", font=("Arial", 10, "bold"),
            bg="#FFF9EF", fg="#5C2812", padx=10, pady=8, width=410, height=540
        )
        frame_kanan.pack(side="right", fill="y")
        frame_kanan.pack_propagate(False)

        # Membuat area daftar item keranjang yang dapat di-scroll secara vertikal
        wadah_scroll = tk.Frame(frame_kanan, bg="#FFFDF9", bd=1, relief="sunken", height=300)
        wadah_scroll.pack(fill="x", pady=(0, 5))
        wadah_scroll.pack_propagate(False)

        self.canvas_keranjang = tk.Canvas(wadah_scroll, bg="#FFFDF9", highlightthickness=0)
        scrollbar_keranjang = ttk.Scrollbar(wadah_scroll, orient="vertical", command=self.canvas_keranjang.yview)
        self.frame_isi_keranjang = tk.Frame(self.canvas_keranjang, bg="#FFFDF9")

        window_keranjang = self.canvas_keranjang.create_window((0, 0), window=self.frame_isi_keranjang, anchor="nw")
        self.canvas_keranjang.configure(yscrollcommand=scrollbar_keranjang.set)

        # Menyamakan lebar frame item keranjang dengan lebar canvas saat ukuran berubah
        self.canvas_keranjang.bind(
            "<Configure>",
            lambda e: self.canvas_keranjang.itemconfig(window_keranjang, width=e.width)
        )

        scrollbar_keranjang.pack(side="right", fill="y")
        self.canvas_keranjang.pack(side="left", fill="both", expand=True)

        # Menggulir isi keranjang saat isinya melebihi tinggi kotak
        def _scroll_keranjang(event):
            bbox = self.canvas_keranjang.bbox("all")
            if bbox and bbox[3] > self.canvas_keranjang.winfo_height():
                if getattr(event, "num", None) == 4:
                    self.canvas_keranjang.yview_scroll(-1, "units")
                elif getattr(event, "num", None) == 5:
                    self.canvas_keranjang.yview_scroll(1, "units")
                elif event.delta:
                    self.canvas_keranjang.yview_scroll(int(-1 * (event.delta / 120)), "units")

        # Mengaktifkan scroll roda mouse hanya saat kursor berada di area keranjang
        def _aktif_scroll_keranjang(event):
            self.canvas_keranjang.bind_all("<MouseWheel>", _scroll_keranjang)
            self.canvas_keranjang.bind_all("<Button-4>", _scroll_keranjang)
            self.canvas_keranjang.bind_all("<Button-5>", _scroll_keranjang)

        # Menonaktifkan scroll roda mouse keranjang saat kursor keluar dari area keranjang
        def _nonaktif_scroll_keranjang(event):
            self.canvas_keranjang.unbind_all("<MouseWheel>")
            self.canvas_keranjang.unbind_all("<Button-4>")
            self.canvas_keranjang.unbind_all("<Button-5>")

        wadah_scroll.bind("<Enter>", _aktif_scroll_keranjang)
        wadah_scroll.bind("<Leave>", _nonaktif_scroll_keranjang)

        self.label_total = tk.Label(
            frame_kanan, text="Total: Rp 0", font=("Arial", 11, "bold"),
            fg="#D52B27", bg="#FFF9EF"
        )
        self.label_total.pack(anchor="w", pady=(1, 3))

        # Pilihan metode pembayaran (Tunai / QRIS)
        self.metode_bayar = tk.StringVar(value="Tunai")
        frame_metode = tk.Frame(frame_kanan, bg="#FFF9EF")
        frame_metode.pack(fill="x", pady=(0, 4))

        tk.Label(
            frame_metode, text="Metode Pembayaran:", font=("Arial", 9),
            fg="#5C2812", bg="#FFF9EF"
        ).pack(side="left", padx=(0, 8))

        tk.Radiobutton(
            frame_metode, text="Tunai", variable=self.metode_bayar, value="Tunai",
            bg="#FFF9EF", fg="#5C2812", selectcolor="#FFF3DF",
            font=("Arial", 9, "bold"), command=self.ubah_metode_bayar
        ).pack(side="left", padx=(0, 8))

        tk.Radiobutton(
            frame_metode, text="QRIS", variable=self.metode_bayar, value="QRIS",
            bg="#FFF9EF", fg="#5C2812", selectcolor="#FFF3DF",
            font=("Arial", 9, "bold"), command=self.ubah_metode_bayar
        ).pack(side="left")

        # Kolom input uang pembeli (mendukung tekan Enter untuk langsung checkout)
        tk.Label(
            frame_kanan, text="Uang Pembeli (Rp):", font=("Arial", 9),
            fg="#5C2812", bg="#FFF9EF"
        ).pack(anchor="w")
        self.entry_bayar = tk.Entry(frame_kanan, font=("Arial", 10), bg="#FFF3DF", fg="#5C2812")
        self.entry_bayar.pack(fill="x", pady=(2, 5), ipady=2)
        self.entry_bayar.bind("<Return>", lambda e: self.proses_checkout())

        # Tombol checkout dan reset keranjang
        tk.Button(
            frame_kanan, text="Checkout & Cetak Struk", bg="#ebb92e", fg="white",
            activebackground="#e4b123", activeforeground="white",
            font=("Arial", 10, "bold"), pady=5, cursor="hand2", command=self.proses_checkout
        ).pack(fill="x", pady=(0, 4))

        tk.Button(
            frame_kanan, text="Reset Keranjang", bg="#ef4444", fg="white",
            activebackground="#dc2626", activeforeground="white",
            font=("Arial", 10, "bold"), pady=5, cursor="hand2", command=self.reset_keranjang
        ).pack(fill="x")


# ==========================================
# 4. MENJALANKAN APLIKASI
# ==========================================

# Step 38: Membuat instance aplikasi melalui class AplikasiKasir dan menjalankan mainloop Tkinter.
if __name__ == "__main__":
    root_app = tk.Tk()
    app = AplikasiKasir(root_app)
    root_app.mainloop()