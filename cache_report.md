# Cache Report — Redis Caching Exercise
**Pemrograman Sisi Server**

---

## 1. Cara Menjalankan

### Prasyarat
- Python 3.8+
- Docker Desktop (untuk menjalankan Redis)

### Langkah-langkah

```bash
# 1. Jalankan Redis via Docker
docker compose up -d

# 2. Install dependencies Python
pip install -r requirements.txt

# 3. Jalankan testing
python test_cache.py
```

---

## 2. Kode yang Dimodifikasi

### Sebelum (tanpa cache):
```python
def get_weather(city):
    """Simulasi API call yang lambat"""
    time.sleep(2)  # Simulate slow API
    response = requests.get(f"https://api.example.com/weather/{city}")
    return response.json()
```
**Masalah:** Setiap pemanggilan selalu membutuhkan 2 detik, tidak peduli apakah data sudah pernah diambil sebelumnya.

### Sesudah (dengan Redis cache):
```python
def get_weather(city):
    cache_key = f"weather:{city.lower()}"

    # Step 1: Cek cache (operasi GET)
    cached_data = r.get(cache_key)
    if cached_data:
        return json.loads(cached_data)   # Cache HIT → langsung return

    # Step 2: Cache MISS → panggil API
    time.sleep(2)
    api_data = { "city": city, "temperature": 28, ... }

    # Step 3: Simpan ke Redis (operasi SET + EXPIRE)
    r.set(cache_key, json.dumps(api_data))
    r.expire(cache_key, 300)            # Expire setelah 5 menit

    return api_data
```

---

## 3. Hasil Testing

### Skenario dari Soal

```
======================================================
  TEST 2: Skenario dari Soal
======================================================

🔄 First call (CACHE MISS - memanggil API):
  [CACHE MISS] Memanggil API untuk 'Jakarta'...
  [CACHE SET]  Data 'Jakarta' disimpan di Redis selama 300 detik
  ⏱️  First call: 2.00s

  📊 Cache Status untuk 'Jakarta':
     Key    : weather:jakarta
     Exists : Ya
     TTL    : 299 detik (4 menit 59 detik)

⚡ Second call (CACHE HIT - dari Redis):
  [CACHE HIT] Data 'Jakarta' diambil dari Redis
  ⏱️  Second call (cached): 0.0012s

  📊 Cache Status untuk 'Jakarta':
     Key    : weather:jakarta
     Exists : Ya
     TTL    : 298 detik (4 menit 58 detik)

📊 Hasil Perbandingan:
   First call  : 2.00 detik  (API call + 2s delay)
   Second call : 0.0012 detik (dari Redis cache)
   Speedup     : 1667x lebih cepat!
```

### Perbandingan Tanpa Cache vs Dengan Cache

```
======================================================
  TEST 1: Tanpa Cache vs Dengan Cache
======================================================

📍 TANPA CACHE:
  Call #1: 2.001s → Berawan
  Call #2: 2.001s → Berawan   ← tetap lambat!

📍 DENGAN CACHE:
  [CACHE MISS] Memanggil API untuk 'Jakarta'...
  Call #1: 2.001s → source: API (fresh)
  [CACHE HIT] Data 'Jakarta' diambil dari Redis
  Call #2: 0.001s → source: Redis Cache   ← sangat cepat!

📊 Ringkasan:
  Tanpa cache  - Call #1: 2.001s | Call #2: 2.001s
  Dengan cache - Call #1: 2.001s | Call #2: 0.001s
  ⚡ Speedup: 2000x lebih cepat pada call ke-2!
```

### Multiple Cities

```
======================================================
  TEST 3: Multiple Cities
======================================================

  Surabaya   → 2.001s  [API (fresh)]
  Bandung    → 2.001s  [API (fresh)]
  Medan      → 2.001s  [API (fresh)]
  Surabaya   → 0.001s  [Redis Cache]   ← cache hit!
  Bandung    → 0.001s  [Redis Cache]   ← cache hit!

📊 Ringkasan:
  Total calls  : 5
  Cache MISS   : 3 calls (lambat, ~2 detik)
  Cache HIT    : 2 calls (cepat, <0.01 detik)
  Waktu hemat  : ~4 detik!
```

---

## 4. Redis Commands yang Digunakan

| Command | Syntax | Fungsi |
|---------|--------|--------|
| `SET` | `SET key value` | Menyimpan data ke Redis |
| `GET` | `GET key` | Mengambil data dari Redis |
| `EXPIRE` | `EXPIRE key seconds` | Set waktu kedaluwarsa key |
| `SETEX` | `SETEX key seconds value` | SET + EXPIRE dalam satu perintah |
| `TTL` | `TTL key` | Cek sisa waktu hidup key (detik) |
| `EXISTS` | `EXISTS key` | Cek apakah key ada (1=ya, 0=tidak) |
| `DEL` | `DEL key` | Hapus key dari Redis |
| `KEYS` | `KEYS pattern` | List semua key yang cocok pattern |

### Demonstrasi via Redis CLI:
```bash
# Masuk ke Redis CLI
docker exec -it redis_cache_exercise redis-cli

# Simpan data cuaca
SET weather:jakarta '{"city":"Jakarta","temperature":28}'
# → OK

# Set expire 5 menit
EXPIRE weather:jakarta 300
# → (integer) 1

# Ambil data
GET weather:jakarta
# → "{\"city\":\"Jakarta\",\"temperature\":28}"

# Cek TTL
TTL weather:jakarta
# → (integer) 297

# Cek apakah ada
EXISTS weather:jakarta
# → (integer) 1

# List semua weather cache
KEYS weather:*
# → 1) "weather:jakarta"
#    2) "weather:surabaya"

# Hapus cache
DEL weather:jakarta
# → (integer) 1
```

---

## 5. Jawaban Pertanyaan

### ❓ Kenapa response time berbeda?

**First call (tanpa cache):** Fungsi harus melakukan **HTTP request ke server eksternal** yang membutuhkan:
- Network round-trip ke server API
- Server memproses request
- Data dikirim balik melalui network
- Dalam simulasi ini, ditambah delay buatan 2 detik

**Second call (dengan cache):** Data sudah tersimpan di **Redis yang berjalan di memory (RAM) lokal**. Redis adalah in-memory database yang:
- Tidak perlu network request ke luar
- Akses data langsung dari RAM (nanosecond latency)
- Tidak ada pemrosesan ulang di server API

**Perbandingan latency:**
| Sumber Data | Latency Khas |
|-------------|--------------|
| Eksternal API (internet) | 100ms – 2000ms |
| Database (disk) | 1ms – 100ms |
| Redis (RAM lokal) | 0.1ms – 1ms |
| RAM aplikasi langsung | < 0.01ms |

---

### ❓ Apa keuntungan caching?

**1. Performa lebih cepat**
Response time turun drastis dari ~2 detik menjadi ~0.001 detik. Pengguna mendapat pengalaman yang jauh lebih responsif.

**2. Mengurangi beban server API eksternal**
Jika 1000 user mengakses data cuaca Jakarta dalam 5 menit, tanpa cache = 1000 request ke API eksternal. Dengan cache = hanya 1 request, sisanya dari Redis.

**3. Menghemat biaya**
Banyak API eksternal menerapkan rate limit dan biaya per request. Cache mengurangi jumlah request berbayar secara signifikan.

**4. Meningkatkan ketersediaan (availability)**
Jika server API eksternal sedang down, sistem tetap bisa melayani request menggunakan data dari cache (stale cache).

**5. Skalabilitas lebih baik**
Dengan cache, sistem bisa melayani jauh lebih banyak concurrent user tanpa meningkatkan load ke database atau API eksternal.

---

### ❓ Kapan sebaiknya TIDAK menggunakan cache?

**1. Data yang berubah sangat sering (real-time)**
Contoh: harga saham detik per detik, posisi GPS real-time, jumlah stok yang terus berubah. Cache akan menyajikan data yang sudah usang (stale).

**2. Data yang harus selalu akurat 100%**
Contoh: saldo rekening bank, hasil transaksi keuangan. Jika user melihat saldo cache yang sudah usang, bisa menyebabkan masalah serius.

**3. Data yang sangat personal/sensitif**
Contoh: data medis, informasi pribadi. Risiko cache poisoning atau data bocor ke user lain jika key tidak dibuat dengan benar.

**4. Data dengan TTL yang sulit ditentukan**
Jika tidak tahu kapan data berubah, sulit menentukan TTL yang tepat. TTL terlalu pendek → cache tidak efektif. TTL terlalu panjang → data stale.

**5. Sistem dengan storage terbatas**
Redis menyimpan data di RAM. Jika data yang di-cache sangat banyak dan besar, bisa menghabiskan memori server.

**6. Operasi write-heavy**
Jika data lebih sering ditulis daripada dibaca, overhead maintenance cache (invalidasi, update) bisa lebih besar dari manfaatnya.

---

## 6. Diagram Alur Caching

```
get_weather("Jakarta") dipanggil
         │
         ▼
  Buat cache_key = "weather:jakarta"
         │
         ▼
  Redis GET "weather:jakarta"
         │
    ┌────┴────┐
    │         │
  Ada?       Tidak ada?
 (HIT)       (MISS)
    │         │
    ▼         ▼
 Return     Panggil API
 dari       (2 detik)
 cache          │
    │           ▼
    │       Redis SET "weather:jakarta" data
    │       Redis EXPIRE "weather:jakarta" 300
    │           │
    └─────┬─────┘
          │
          ▼
     Return data
```

---

## 7. Struktur File

```
redis_cache_exercise/
├── weather_api.py      # Implementasi caching (kode utama)
├── test_cache.py       # Script testing & demonstrasi
├── cache_report.md     # Dokumentasi ini
├── docker-compose.yml  # Redis via Docker
└── requirements.txt    # Python dependencies
```
