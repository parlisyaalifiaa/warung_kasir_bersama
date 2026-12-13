# Aplikasi Kasir Berbasis GUI: "Warung Bersama"

Aplikasi kasir desktop berbasis **Python** dan **Tkinter** yang dirancang untuk mengelola operasional transaksi penjualan harian pada usaha kuliner **Warung Bersama**. Program ini dibangun dengan pendekatan pemrograman berorientasi objek (*Object-Oriented Programming*) dan menggunakan penyimpanan data persisten berformat **JSON**.

## Fitur Utama

1. **Sistem Login & Manajemen Shift Kasir**
   - Wajib memasukkan nama kasir sebelum masuk ke halaman utama transaksi.
   - Pencatatan otomatis waktu mulai shift, jumlah transaksi, dan total omzet.
   - Fitur **Tutup Shift** untuk mengakhiri sesi kerja dan menampilkan ringkasan pemasukan shift.

2. **Katalog Menu Visual & Pemilihan Varian**
   - Menampilkan 9 menu utama (5 makanan berat dan 4 minuman) lengkap dengan gambar, harga dasar, dan sisa stok secara *real-time*.
   - Dilengkapi *scrollbar* untuk memudahkan navigasi daftar menu.
   - Jendela *pop-up* kustomisasi varian (bagian ayam, jenis sambal, saus, maupun ukuran gelas) dengan penyesuaian harga otomatis.

3. **Keranjang Belanja & Validasi Stok**
   - Pengaturan kuantitas item dengan tombol `+` dan `-`, serta tombol **Reset Keranjang**.
   - Validasi otomatis untuk mencegah transaksi melebihi stok yang tersedia (notifikasi *"Stok Habis"*).

4. **Pembayaran Tunai & QRIS + Struk Digital**
   - Mendukung metode pembayaran **Tunai** (perhitungan kembalian otomatis) dan **QRIS** (nominal pas otomatis, tampilan kode QR, serta audio konfirmasi pembayaran menggunakan modul `winsound`).
   - Pencetakan struk transaksi digital secara otomatis setelah *checkout*.

5. **Kelola Stok & Laporan Penjualan Harian**
   - Penambahan stok barang masuk melalui menu **Kelola & Laporan**.
   - Rekap laporan penjualan harian berdasarkan tanggal (`YYYY-MM-DD`) yang memuat mutasi stok (stok awal, tambah stok, terjual, stok akhir), pendapatan per menu, riwayat transaksi, dan riwayat shift.

## Arsitektur Program

Kode program dipisahkan menjadi dua *class* utama agar pengelolaan data dan tampilan antarmuka terstruktur dengan rapi:

- **`PengelolaDataKasir`**
  Bertanggung jawab atas manajemen *backend* dan data, meliputi pemuatan serta penyimpanan file `data_kasir.json`, mutasi stok, pencatatan transaksi penjualan, rekapitulasi shift, dan perhitungan laporan harian.
- **`AplikasiKasir`**
  Bertanggung jawab atas antarmuka grafis (*GUI Tkinter*) dan interaksi pengguna, mulai dari halaman login shift, katalog menu, jendela *pop-up* varian, keranjang belanja, proses pembayaran Tunai/QRIS, hingga tampilan struk dan laporan.

## Struktur Folder

```text
Warung Bersama/
├── uasplisfiks.py      # Kode utama aplikasi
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

## Struktur Menu & Varian

| Kategori | Nama Menu | Harga Dasar | Stok Awal | Pilihan Varian |
| :--- | :--- | ---: | ---: | :--- |
| **Makanan** | Nasi Ayam Geprek | Rp 15.000 | 30 | Bagian Ayam (Sayap, Paha Bawah, Paha Atas +Rp2.000, Dada +Rp2.000) & Sambal (Bawang, Matah, Ijo) |
| **Makanan** | Nasi Kulit Ayam Krispi | Rp 18.000 | 15 | Jenis Sambal (Sambal Bawang, Sambal Matah, Sambal Ijo) |
| **Makanan** | Nasi Ayam Celup Krispi | Rp 18.000 | 25 | Bagian Ayam & Jenis Saus (Spicy, Black Pepper, Cheese, Barbeque) |
| **Makanan** | Nasi Ayam Bakar | Rp 20.000 | 15 | Bagian Ayam (Sayap, Paha Bawah, Paha Atas +Rp2.000, Dada +Rp2.000) |
| **Makanan** | Nasi Ayam Katsu | Rp 15.000 | 15 | Saus Katsu (Teriyaki, Lada Hitam, Keju) |
| **Minuman** | Es Teh Manis | Rp 5.000 | 50 | Ukuran Gelas (Regular, Jumbo +Rp2.000) |
| **Minuman** | Es Lemon Tea | Rp 7.000 | 20 | Ukuran Gelas (Regular, Jumbo +Rp2.000) |
| **Minuman** | Es Jeruk | Rp 8.000 | 20 | Ukuran Gelas (Regular, Jumbo +Rp2.000) |
| **Minuman** | Air Mineral | Rp 4.000 | 40 | Tanpa varian (langsung masuk ke keranjang) |

## Prasyarat & Instalasi

### 1. Kebutuhan Sistem
- **Python 3.x** (disarankan Python 3.10 atau lebih baru).
- **Sistem Operasi Windows**: Fitur suara konfirmasi QRIS memanfaatkan modul bawaan Windows (`winsound`), sehingga fitur audio tersebut hanya berjalan di Windows dan memerlukan penyesuaian jika dijalankan di macOS atau Linux.

### 2. Pustaka yang Digunakan
- **Modul Bawaan Python:** `tkinter`, `json`, `datetime`, `os`, `winsound`
- **Pustaka Eksternal:** `Pillow` (PIL)

### 3. Instalasi Dependensi
Jalankan perintah berikut pada terminal atau *Command Prompt* untuk memasang pustaka `Pillow`:
```bash
pip install Pillow
```

## Cara Menjalankan Aplikasi

1. Pastikan seluruh aset gambar (foto menu, gambar *background*, dan gambar kode QRIS) berada di direktori yang sesuai dengan struktur folder di atas.
2. Buka terminal pada direktori utama proyek, lalu jalankan file program Python:
   ```bash
   python uasplisfiks.py
   ```
3. Masukkan **Nama Kasir** pada layar awal, lalu klik **Mulai Shift Kasir** atau tekan `Enter`.

## Struktur Penyimpanan Data

Aplikasi menyimpan seluruh data secara persisten ke dalam file **`data_kasir.json`** dengan empat kunci utama:

```json
{
  "stok": {},
  "penjualan": [],
  "tambah_stok": [],
  "riwayat_shift": []
}
```
- `stok`: Menyimpan jumlah sisa stok terkini untuk setiap menu.
- `penjualan`: Menyimpan daftar riwayat transaksi yang telah berhasil di-*checkout*.
- `tambah_stok`: Menyimpan log historis penambahan stok beserta waktu dan nama kasir.
- `riwayat_shift`: Menyimpan log waktu mulai shift, waktu selesai, total transaksi, dan total omzet per sesi kasir.

## Troubleshooting

- **Error `ModuleNotFoundError: No module named 'PIL'`**  
  Pustaka `Pillow` belum terpasang di environment Python yang aktif. Jalankan perintah `pip install Pillow` pada terminal, lalu jalankan ulang aplikasi.
- **Gambar menu, background, atau QRIS tidak muncul**  
  Pastikan terminal dijalankan dari dalam folder proyek (`Warung Bersama/`), folder `gambar_menu` berada sejajar dengan `uasplisfiks.py`, serta seluruh nama dan ekstensi file gambar sama persis dengan yang tertulis di dalam kode.
- **Error terkait modul `winsound` di luar Windows**  
  Modul `winsound` merupakan pustaka khusus Windows. Jika aplikasi dijalankan di macOS atau Linux, bagian pemanggilan `winsound` pada kode pembayaran QRIS perlu disesuaikan atau dinonaktifkan.