# 🍛 Aplikasi Kasir Warung Bersama

Aplikasi kasir desktop berbasis **Python + Tkinter** untuk warung makan. Mendukung login kasir, pemilihan menu dengan varian, pembayaran tunai/QRIS, pencetakan struk, manajemen stok, dan laporan penjualan harian.

## ✨ Fitur

- **Login & shift kasir**: kasir wajib memasukkan nama, jam mulai shift tercatat otomatis.
- **Katalog menu bergambar**: kartu menu dengan foto, harga, dan sisa stok real-time.
- **Varian menu**: pilihan bagian ayam, sambal, saus, dan ukuran jumbo (dengan tambahan harga).
- **Keranjang belanja**: tambah pesanan, total otomatis, dan tombol reset.
- **Pembayaran**: tunai (dengan input uang pembeli) dan QRIS (gambar QR + suara konfirmasi).
- **Checkout & cetak struk**.
- **Manajemen stok**: tambah stok barang dan tombol otomatis nonaktif saat stok habis.
- **Laporan harian**: stok awal, stok tambahan, terjual, stok akhir, pendapatan per menu, omzet, dan jumlah transaksi.
- **Rekap tutup shift**: ringkasan transaksi dan pemasukan selama shift.
- **Penyimpanan data** otomatis ke file JSON.

## 🛠️ Teknologi

- Python 3.10 atau lebih baru
- Tkinter (bawaan Python)
- [Pillow](https://pypi.org/project/pillow/) untuk memproses gambar
- `winsound` (bawaan Python di Windows)

> ⚠️ Aplikasi ini memakai `winsound`, jadi hanya berjalan di **Windows**.

## 📁 Struktur Folder

```
Warung Bersama/
├── uasfiks.py          # Kode utama aplikasi
├── gambar_menu/        # Foto menu
│   ├── geprek.jpeg
│   ├── kulit.jpeg
│   ├── katsu.jpeg
│   ├── bakar.jpeg
│   ├── celup.jpeg
│   ├── teh.jpeg
│   ├── lemon.jpeg
│   ├── jeruk.jpeg
│   └── air.jpeg
├── bg login.jpeg       # Background halaman login
├── bg kasir.jpeg       # Background halaman kasir
├── qris.jpeg           # Gambar QRIS
├── suara qris.wav      # Suara konfirmasi QRIS
└── data_kasir.json     # Dibuat otomatis saat aplikasi berjalan
```

## 🚀 Cara Menjalankan

1. **Clone repositori**
   ```bash
   git clone https://github.com/USERNAME/NAMA-REPO.git
   cd "NAMA-REPO/Warung Bersama"
   ```

2. **Install Pillow**
   ```bash
   pip install pillow
   ```

3. **Jalankan aplikasi** dari dalam folder yang berisi `uasfiks.py`
   ```bash
   python uasfiks.py
   ```

4. Masukkan nama kasir di halaman login, lalu mulai transaksi.

## 🍽️ Daftar Menu

| Menu | Harga | Stok Awal |
|------|------:|----------:|
| Nasi Ayam Geprek | Rp 15.000 | 30 |
| Nasi Kulit Ayam Krispi | Rp 18.000 | 15 |
| Nasi Ayam Katsu | Rp 15.000 | 15 |
| Nasi Ayam Bakar | Rp 20.000 | 15 |
| Nasi Ayam Celup Krispi | Rp 18.000 | 25 |
| Es Teh Manis | Rp 5.000 | 50 |
| Es Lemon Tea | Rp 7.000 | 20 |
| Es Jeruk | Rp 8.000 | 20 |
| Air Mineral | Rp 4.000 | 40 |

Tambahan harga: bagian ayam **Paha Atas** dan **Dada** +Rp 2.000, ukuran **Jumbo** +Rp 2.000.

## ❓ Troubleshooting

**Foto menu muncul "No Image"**
Pastikan folder `gambar_menu` berada satu folder dengan `uasfiks.py`, nama file gambar sama persis dengan yang ada di kode, dan `FOLDER_GAMBAR` di kode mengarah ke folder tersebut:

```python
FOLDER_GAMBAR = os.path.join(BASE_DIR, "gambar_menu")
```

**`ModuleNotFoundError: No module named 'PIL'`**
Jalankan `pip install pillow`.

