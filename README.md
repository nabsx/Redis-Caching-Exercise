# Redis Caching untuk API Cuaca

**Tugas Pemrograman Sisi Server — Implementasi Caching dengan Redis**

Nabhaan Auryshafa Adhigana — A11.2023.15254

---

## Tentang Proyek Ini

Latihan ini menerapkan **pola caching berbasis Redis** pada fungsi `get_weather()`. Tujuannya adalah memangkas waktu respons dari kondisi normal (sekitar 2 detik, karena harus memanggil API eksternal) menjadi kurang dari 1 milidetik saat data yang sama diminta ulang.

Topik yang dipraktikkan:

- Pola Cache-Aside (lazy loading)
- Perintah dasar Redis: `SET`, `GET`, `EXPIRE`, `TTL`, `EXISTS`, `DEL`
- Perbandingan waktu eksekusi sebelum dan sesudah caching aktif

---

## Isi Folder

| File                 | Keterangan                         |
| -------------------- | ---------------------------------- |
| `weather_api.py`     | Logika utama caching               |
| `test_cache.py`      | Skrip pengujian dan demo           |
| `cache_report.md`    | Laporan lengkap beserta pembahasan |
| `docker-compose.yml` | Konfigurasi Redis lewat Docker     |
| `requirements.txt`   | Daftar dependency Python           |
| `README.md`          | Dokumen ini                        |

---

## Langkah Menjalankan Proyek

1. Nyalakan container Redis:
   ```bash
   docker compose up -d
   ```
2. Pasang dependency Python yang dibutuhkan:
   ```bash
   pip install -r requirements.txt
   ```
3. Eksekusi pengujian:
   ```bash
   python test_cache.py
   ```

---

## Contoh Output Pengujian

```
Panggilan pertama (cache belum ada / MISS):
  [MISS] Mengambil data cuaca 'Jakarta' dari API...
  Waktu tempuh: ±2.00 detik

Panggilan kedua (data sudah tersimpan / HIT):
  [HIT] Data 'Jakarta' diambil langsung dari Redis
  Waktu tempuh: ±0.0009 detik

Kesimpulan: permintaan kedua jauh lebih cepat, sekitar ribuan kali lipat.
```

---

## Ringkasan Perintah Redis

| Perintah           | Kegunaan                                    |
| ------------------ | ------------------------------------------- |
| `SET key value`    | Menyimpan data baru ke Redis                |
| `GET key`          | Membaca data berdasarkan key                |
| `EXPIRE key detik` | Menentukan masa berlaku (TTL) data          |
| `TTL key`          | Melihat sisa waktu sebelum data kedaluwarsa |
| `EXISTS key`       | Memastikan apakah key masih ada             |
| `DEL key`          | Menghapus data dari cache                   |

---

## Poin Diskusi

**Mengapa ada selisih waktu yang begitu besar?**
Pada panggilan pertama, sistem harus menunggu proses jaringan menuju API luar. Pada panggilan berikutnya, data sudah tersedia di memori Redis sehingga tidak perlu keluar ke jaringan sama sekali — jauh lebih instan.

**Apa manfaat menerapkan caching di sini?**
Respons aplikasi jadi lebih cepat, beban ke server/API eksternal berkurang, biaya pemanggilan API bisa ditekan, dan sistem lebih siap menangani banyak permintaan sekaligus.

**Kondisi apa yang sebaiknya menghindari caching?**
Untuk data yang wajib selalu mutakhir setiap detik, misalnya nilai transaksi keuangan atau harga saham live, caching justru berisiko menyajikan data basi.

Penjelasan lebih rinci tersedia di `cache_report.md`.
