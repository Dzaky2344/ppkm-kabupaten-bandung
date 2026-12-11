# PPKM KABUPATEN BANDUNG
### Perkumpulan Pengusaha Karsa Mandiri — Platform Web Terpadu (Full-Stack Django)

Platform web resmi ekosistem pemberdayaan wirausaha, pengrajin kriya, dan produsen kreatif **Kabupaten Bandung** yang dibangun menggunakan **Django Framework (Python 3)** dengan pendekatan *Server-Side Rendering (SSR)*, sinkronisasi basis data ORM terpusat, dan implementasi desain sistem editorial modern bereferensi langsung dari dokumen spesifikasi **`HIFI - PPKM.pdf`**.

---

## 🏛️ 1. Arsitektur & Teknologi

- **Backend:** Python 3.12, Django 6.1, Django ORM, Django Authentication & Session Management.
- **Frontend:** HTML5 Semantik, CSS3 murni (modular), Vanilla JavaScript, Django Templates Engine.
- **Basis Data:** SQLite (Development) — arsitektur model siap migrasi ke PostgreSQL tanpa perubahan schema.
- **Visual & Icons:**
  - **Chart.js:** Visualisasi bar chart horizontal distribusi sebaran kecamatan teratas.
  - **Lucide Icons:** Ikon antarmuka presisi tinggi.
  - **Google Fonts:**
    - `Manrope`: Heading dan judul editorial.
    - `DM Sans`: Body text, label formulir, data tabel, dan elemen antarmuka.
    - `Playfair Display Italic`: Aksen tipografi khusus pada headline hero beranda (*"menguatkan usaha lokal"*).
- **Pengolahan Gambar:** Pillow (PIL) untuk upload logo, foto produk, dan dokumentasi kegiatan.

---

## 🎨 2. Desain Sistem & Aturan Warna

| Token Warna | Nilai Hex | Peruntukan Desain Sistem |
| :--- | :--- | :--- |
| **Primary Dark Green** | `#17483C` | Warna brand utama, hero overlay, tombol utama, border aktif |
| **Deep Green** | `#12382F` | Sidebar pengurus, footer publik, latar kontras tinggi |
| **Warm Cream** | `#F5F1E8` | Latar belakang utama halaman publik (editorial & hangat) |
| **White** | `#FFFFFF` | Permukaan card, tabel data anggota, formulir input |
| **Soft Sage** | `#EAF2ED` | Latar panel dashboard, highlight data, panel misi |
| **Muted Gold** | `#C9A96E` | Aksen angka statistik hero, badge pilar, ornamen tombol |
| **Primary Text** | `#24342E` | Teks utama dengan kontras keterbacaan tinggi |
| **Secondary Text** | `#77817B` | Teks pendukung, label informasi, tanggal agenda |
| **Border Color** | `#E5E8E3` | Garis batas netral tipis untuk card dan form |
| **Error Red** | `#B84C43` | Status error, konfirmasi hapus data |

---

## 🗺️ 3. Rute & Spesifikasi 14 Halaman

### A. Sisi Publik (POV Viewer)
1. **Halaman Beranda (`/`) — Page 1 PDF:**
   - Navbar horizontal dengan logo *P | PPKM Kabupaten Bandung*, menu, dan tombol *Masuk Pengurus*.
   - Hero section foto komunitas + dark green overlay, headline *"Tumbuh bersama, menguatkan usaha lokal."*, tombol CTA, dan stat card jumlah usaha (36 Usaha).
   - Editorial Introduction *"Usaha lokal yang saling terhubung, tumbuh, dan dikenal lebih luas."*.
   - Baris 4 Card Statistik Komunitas dinamis (Total Usaha: 36, Kuliner: 27, Craft: 04, Fashion: 05).
   - Seksi Kategori *"Temukan karya anggota kami."* (Kuliner, Craft, Fashion).
   - Kegiatan Terbaru + Banner CTA *"Dukung usaha lokal Kabupaten Bandung."* + Footer hijau gelap.
2. **Direktori Usaha (`/direktori/`) — Page 2 PDF:**
   - Banner hijau gelap + jumlah usaha terdaftar.
   - Search bar (nama brand atau pemilik) + filter kategori pill (*Semua, Kuliner, Craft, Fashion*).
   - Grid 3 kolom desktop memuat foto, badge kategori, kecamatan, nama brand, nama pemilik, dan ikon panah.
   - Paginasi 12 data per halaman + empty state pencarian.
3. **Direktori Kategori (`/direktori/kuliner/`, `/direktori/craft/`, `/direktori/fashion/`) — Page 3 PDF:**
   - Memakai template direktori terpadu dengan highlight otomatis pada kategori terpilih.
4. **Profil PPKM (`/profil/`) — Page 4 PDF:**
   - Hero foto komunitas, seksi latar belakang & sejarah (2 kolom editorial).
   - Dua panel berdampingan: Panel Visi (Dark Green) & Panel Misi (Soft Sage bernomor).
   - Struktur Organisasi *"Orang-orang di balik PPKM"* (4 card pengurus: Dewi, Nur, Dede Nuryana, Siti Khalipah).
5. **Daftar Kegiatan (`/kegiatan/`) — Page 5 PDF:**
   - Hero dokumentasi + Linimasa vertikal *"Cerita dari kegiatan kami."* (nomor urut, thumbnail, tanggal, judul, panah).
6. **Detail Kegiatan (`/kegiatan/<slug>/`) — Page 6 PDF:**
   - Horizontal title banner, foto dokumentasi utama, deskripsi lengkap, rincian lokasi/mitra, dan rekomendasi agenda lain.
7. **Detail Usaha (`/usaha/<slug>/`) — Page 7 PDF:**
   - Header brand, foto utama, narasi cerita usaha, tag varian produk, galeri foto produk, wilayah kecamatan, media sosial resmi.
   - *Data nomor telepon internal dilindungi dan tidak diekspos ke publik.*

### B. Sisi Pengurus (POV Pengurus / Admin)
8. **Login Pengurus (`/pengurus/login/`) — Page 8/9 PDF:**
   - Layout 2 kolom: panel visual kiri (dark green + sage) & panel formulir kanan.
   - Otentikasi Django (email/username + password), remember me, tombol quick auto-fill demo.
9. **Dashboard Admin (`/pengurus/dashboard/`) — Page 9 PDF:**
   - Fixed Dark Green Sidebar (5 menu + profil admin + tombol logout).
   - Header *Area Pengurus / Kabupaten Bandung*.
   - 4 Card metrik statistik database real-time (Total Usaha, Kuliner, Craft, Fashion).
   - Chart.js Bar Chart horizontal *"Kecamatan teratas."*.
   - Indikator progres *"Profil usaha"* (% kelengkapan profil, jumlah lengkap, jumlah proses).
   - Tabel 5 pendaftaran anggota terkini.
10. **Manajemen Anggota (`/pengurus/anggota/`) — Page 10 (Interface 1) PDF:**
    - Search input, dropdown filter kategori & kecamatan, tabel data anggota lengkap dengan badge status profil.
    - Paginasi tabel, tombol edit, lihat di web publik, dan hapus data (dengan konfirmasi).
11. **Tambah Anggota Baru (`/pengurus/anggota/tambah/`) — Page 10 (Interface 2) PDF:**
    - Form terstruktur 2 bagian:
      - *Bagian 01 — Informasi Pemilik:* Nama pemilik, nomor telepon (WhatsApp), alamat usaha.
      - *Bagian 02 — Informasi Usaha:* Nama brand, bidang usaha, lama usaha, kecamatan, medsos, produk unggulan, deskripsi, logo.
    - Validasi Django forms + redirect otomatis ke tabel anggota.
12. **Manajemen Profil Usaha (`/pengurus/profil-usaha/`) — Pages 11 & 12 PDF:**
    - Layout 2 kolom: Panel kiri (dropdown pilih usaha + pratinjau), Panel kanan (3 Tab editor).
      - *Tab 1 — Informasi Utama:* Nama brand, kategori, varian produk, deskripsi usaha, upload logo.
      - *Tab 2 — Foto Produk:* Galeri 3 kolom foto produk, upload foto baru, aksi hapus foto per item.
      - *Tab 3 — Kontak & Media Sosial:* No. WhatsApp, Instagram, kecamatan, alamat lengkap, dan box privasi pengurus.
    - Tombol *"Simpan Perubahan"* persisten dengan notifikasi flash alert.
13. **Manajemen Kegiatan (`/pengurus/kegiatan/`) — Page 13:**
    - Daftar seluruh kegiatan, tombol tambah kegiatan baru, edit kegiatan, hapus kegiatan, dan toggle status publikasi.
14. **Manajemen Company Profile (`/pengurus/company-profile/`) — Page 14:**
    - Editor latar belakang, deskripsi PPKM, visi, misi, data sekretariat, dan manajemen susunan pengurus organisasi.

---

## 🚀 4. Panduan Menjalankan Aplikasi

### Persyaratan:
- Python 3.10+ (disarankan Python 3.12)
- Virtual environment sudah tersedia di folder `.venv/`

### Langkah-langkah Menjalankan:

1. **Buka Terminal / PowerShell di direktori project:**
   ```powershell
   cd "C:\Users\ACER\.gemini\antigravity\scratch\ppkm-kabupaten-bandung"
   ```

2. **Aktifkan Virtual Environment:**
   ```powershell
   .\.venv\Scripts\activate
   ```

3. **Jalankan Migrasi Database (Jika Diperlukan):**
   ```powershell
   python manage.py migrate
   ```

4. **Isi Data Awal Sesuai Prototype (Seeding):**
   ```powershell
   python manage.py seed_data
   ```
   *Perintah ini akan membuat:*
   - Akun Superuser Admin: `pengurus@ppkm-bandungkab.id` / `admin123`
   - Kategori: Kuliner, Craft, Fashion
   - Tepat 36 usaha sampel (*Lanoix, Lashitam, Sirahayu, Dans Snack, Batik Ciwaringin, Kopi Puntang, Tenun Majalaya, dll.*)
   - 4 Anggota Pengurus (*Dewi, Nur, Dede Nuryana, Siti Khalipah*)
   - 3 Kegiatan Komunitas (*Telkom University, Company Profile Competition, Workshop UNIBI*)

5. **Jalankan Automated Test Suite (Verifikasi Kualitas):**
   ```powershell
   python manage.py test apps.dashboard.tests
   ```
   *Hasil uji: 12 tests passed (OK).*

6. **Jalankan Development Server:**
   ```powershell
   python manage.py runserver
   ```
   Akses di browser Anda:
   - **Website Publik:** [http://127.0.0.1:8000/](http://127.0.0.1:8000/)
   - **Direktori Usaha:** [http://127.0.0.1:8000/direktori/](http://127.0.0.1:8000/direktori/)
   - **Login Pengurus:** [http://127.0.0.1:8000/pengurus/login/](http://127.0.0.1:8000/pengurus/login/)
   - **Dashboard Admin:** [http://127.0.0.1:8000/pengurus/dashboard/](http://127.0.0.1:8000/pengurus/dashboard/)

---

## 🔒 Kredensial Administrator Default

- **Email:** `pengurus@ppkm-bandungkab.id`
- **Username:** `admin`
- **Password:** `admin123`
