"""
weather_api.py
Implementasi Redis Caching untuk Weather API
Pemrograman Sisi Server - Redis Caching Exercise
"""

import json
import time
import redis
import requests

# ============================================================
# KONEKSI REDIS
# ============================================================
r = redis.Redis(
    host='localhost',
    port=6379,
    db=0,
    decode_responses=True  # otomatis decode bytes ke string
)

CACHE_EXPIRY = 300  # 5 menit dalam detik


# ============================================================
# KODE ASLI (TANPA CACHE) - diberikan oleh dosen
# ============================================================
def get_weather_no_cache(city):
    """Simulasi API call yang lambat - TANPA cache"""
    time.sleep(2)  # Simulate slow API
    # Simulasi response karena api.example.com tidak nyata
    return {
        "city": city,
        "temperature": 28,
        "humidity": 75,
        "condition": "Berawan",
        "source": "API (no cache)"
    }


# ============================================================
# KODE YANG DIMODIFIKASI - DENGAN REDIS CACHE
# ============================================================
def get_weather(city):
    """
    Fungsi get_weather dengan Redis caching.

    Flow:
    1. Buat cache key dari nama kota
    2. Cek apakah data ada di cache (GET)
    3. Cache HIT  → langsung return data dari cache
    4. Cache MISS → panggil API, simpan ke cache (SET + EXPIRE), return data
    """

    # Step 1: Buat cache key unik per kota
    cache_key = f"weather:{city.lower()}"

    # Step 2: Cek cache terlebih dahulu (operasi GET)
    cached_data = r.get(cache_key)

    if cached_data:
        # ✅ CACHE HIT - data ditemukan di Redis
        print(f"  [CACHE HIT] Data '{city}' diambil dari Redis")
        data = json.loads(cached_data)
        data["source"] = "Redis Cache"
        return data

    # ❌ CACHE MISS - data tidak ada di cache, panggil API
    print(f"  [CACHE MISS] Memanggil API untuk '{city}'...")
    time.sleep(2)  # Simulate slow API call

    # Simulasi response API
    api_data = {
        "city": city,
        "temperature": 28,
        "humidity": 75,
        "condition": "Berawan",
        "source": "API (fresh)"
    }

    # Step 3: Simpan hasil ke Redis dengan EXPIRE 5 menit
    # Operasi SET - menyimpan data (dikonversi ke JSON string)
    r.set(cache_key, json.dumps(api_data))

    # Operasi EXPIRE - set waktu kedaluwarsa 300 detik (5 menit)
    r.expire(cache_key, CACHE_EXPIRY)

    # Atau bisa digabung dalam satu perintah SETEX:
    # r.setex(cache_key, CACHE_EXPIRY, json.dumps(api_data))

    print(f"  [CACHE SET] Data '{city}' disimpan di Redis selama {CACHE_EXPIRY} detik")
    return api_data


# ============================================================
# FUNGSI HELPER - untuk demonstrasi Redis commands
# ============================================================
def check_cache_status(city):
    """Tampilkan informasi cache untuk kota tertentu."""
    cache_key = f"weather:{city.lower()}"
    ttl = r.ttl(cache_key)
    exists = r.exists(cache_key)

    print(f"\n  📊 Cache Status untuk '{city}':")
    print(f"     Key    : {cache_key}")
    print(f"     Exists : {'Ya' if exists else 'Tidak'}")
    if ttl > 0:
        print(f"     TTL    : {ttl} detik ({ttl//60} menit {ttl%60} detik)")
    elif ttl == -1:
        print(f"     TTL    : Tidak ada expiry (permanent)")
    else:
        print(f"     TTL    : Key sudah expired atau tidak ada")


def clear_cache(city=None):
    """Hapus cache untuk kota tertentu atau semua cache weather."""
    if city:
        cache_key = f"weather:{city.lower()}"
        r.delete(cache_key)
        print(f"  [CACHE CLEAR] Cache '{city}' dihapus")
    else:
        keys = r.keys("weather:*")
        if keys:
            r.delete(*keys)
            print(f"  [CACHE CLEAR] {len(keys)} cache dihapus")
        else:
            print(f"  [CACHE CLEAR] Tidak ada cache yang perlu dihapus")
