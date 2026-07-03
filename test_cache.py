"""
test_cache.py
Testing Script untuk Redis Caching Exercise
Membuktikan perbedaan response time dengan dan tanpa cache
"""

import time
import redis
from weather_api import get_weather, get_weather_no_cache, check_cache_status, clear_cache

# ============================================================
# SETUP
# ============================================================
r = redis.Redis(host='localhost', port=6379, db=0, decode_responses=True)

def separator(title=""):
    print("\n" + "="*55)
    if title:
        print(f"  {title}")
        print("="*55)

def check_redis_connection():
    """Pastikan Redis bisa diakses sebelum test."""
    try:
        r.ping()
        print("✅ Redis terkoneksi!")
        info = r.info('server')
        print(f"   Redis version : {info['redis_version']}")
        print(f"   Port          : 6379")
        return True
    except redis.ConnectionError:
        print("❌ Redis tidak bisa diakses!")
        print("   Pastikan Redis berjalan:")
        print("   - Docker: docker run -d -p 6379:6379 redis:7-alpine")
        print("   - Lokal : redis-server")
        return False


# ============================================================
# TEST 1: Perbandingan dengan dan tanpa cache
# ============================================================
def test_no_cache_vs_cache():
    separator("TEST 1: Tanpa Cache vs Dengan Cache")

    city = "Jakarta"
    clear_cache(city)  # pastikan cache bersih

    # --- Tanpa Cache ---
    print("\n📍 TANPA CACHE:")
    times_no_cache = []
    for i in range(1, 3):
        start = time.time()
        result = get_weather_no_cache(city)
        elapsed = time.time() - start
        times_no_cache.append(elapsed)
        print(f"  Call #{i}: {elapsed:.3f}s → {result['condition']}")

    # --- Dengan Cache ---
    print("\n📍 DENGAN CACHE:")
    times_with_cache = []
    for i in range(1, 3):
        start = time.time()
        result = get_weather(city)
        elapsed = time.time() - start
        times_with_cache.append(elapsed)
        print(f"  Call #{i}: {elapsed:.3f}s → source: {result['source']}")

    # Summary
    print(f"\n📊 Ringkasan:")
    print(f"  Tanpa cache  - Call #1: {times_no_cache[0]:.3f}s | Call #2: {times_no_cache[1]:.3f}s")
    print(f"  Dengan cache - Call #1: {times_with_cache[0]:.3f}s | Call #2: {times_with_cache[1]:.3f}s")
    print(f"  ⚡ Speedup: {times_with_cache[0]/times_with_cache[1]:.0f}x lebih cepat pada call ke-2!")


# ============================================================
# TEST 2: Skenario dari soal (first call vs second call)
# ============================================================
def test_scenario_soal():
    separator("TEST 2: Skenario dari Soal")

    city = "Jakarta"
    clear_cache(city)
    print()

    # First call - should be slow (2 seconds)
    print("🔄 First call (CACHE MISS - memanggil API):")
    start = time.time()
    result1 = get_weather(city)
    time1 = time.time() - start
    print(f"   ⏱️  First call: {time1:.2f}s")
    check_cache_status(city)

    print()

    # Second call - should be fast (< 0.1 second)
    print("⚡ Second call (CACHE HIT - dari Redis):")
    start = time.time()
    result2 = get_weather(city)
    time2 = time.time() - start
    print(f"   ⏱️  Second call (cached): {time2:.4f}s")
    check_cache_status(city)

    print()
    print(f"📊 Hasil Perbandingan:")
    print(f"   First call  : {time1:.2f} detik  (API call + 2s delay)")
    print(f"   Second call : {time2:.4f} detik (dari Redis cache)")
    print(f"   Speedup     : {time1/time2:.0f}x lebih cepat!")

    print()
    print("💡 Third call setelah 5 menit (TTL expired):")
    print("   → Cache akan expired setelah 300 detik")
    print("   → Redis otomatis menghapus key yang expired")
    print("   → Call ke-3 akan CACHE MISS lagi dan lambat (~2 detik)")
    print("   → Siklus berulang: MISS → cache → HIT → HIT → ... → expired → MISS")


# ============================================================
# TEST 3: Multiple cities
# ============================================================
def test_multiple_cities():
    separator("TEST 3: Multiple Cities")

    cities = ["Surabaya", "Bandung", "Medan", "Surabaya", "Bandung"]
    clear_cache()
    print()

    results = []
    for city in cities:
        start = time.time()
        result = get_weather(city)
        elapsed = time.time() - start
        results.append((city, elapsed, result['source']))
        print(f"  {city:10} → {elapsed:.3f}s  [{result['source']}]")

    print(f"\n📊 Ringkasan:")
    slow = sum(1 for _, t, _ in results if t > 1)
    fast = sum(1 for _, t, _ in results if t < 0.1)
    print(f"  Total calls  : {len(results)}")
    print(f"  Cache MISS   : {slow} calls (lambat, ~2 detik)")
    print(f"  Cache HIT    : {fast} calls (cepat, <0.01 detik)")
    print(f"  Waktu hemat  : ~{slow * 2 - sum(t for _, t, s in results if 'Cache' in s):.1f} detik!")


# ============================================================
# TEST 4: Demonstrasi Redis Commands
# ============================================================
def test_redis_commands():
    separator("TEST 4: Redis Commands Demo")

    city = "Yogyakarta"
    cache_key = f"weather:{city.lower()}"
    import json

    print("\n--- Operasi SET ---")
    data = {"city": city, "temperature": 26, "condition": "Cerah"}
    r.set(cache_key, json.dumps(data))
    print(f"  SET {cache_key} '{{...data...}}'")
    print(f"  → Data berhasil disimpan")

    print("\n--- Operasi EXPIRE ---")
    r.expire(cache_key, 300)
    ttl = r.ttl(cache_key)
    print(f"  EXPIRE {cache_key} 300")
    print(f"  → TTL sekarang: {ttl} detik")

    print("\n--- Operasi GET ---")
    cached = r.get(cache_key)
    retrieved = json.loads(cached)
    print(f"  GET {cache_key}")
    print(f"  → Data: {retrieved}")

    print("\n--- Operasi TTL ---")
    print(f"  TTL {cache_key} → {r.ttl(cache_key)} detik")

    print("\n--- Operasi EXISTS ---")
    print(f"  EXISTS {cache_key} → {r.exists(cache_key)} (1=ada, 0=tidak ada)")

    print("\n--- Operasi KEYS ---")
    # Tambah beberapa key dulu
    r.setex("weather:solo", 300, json.dumps({"city": "Solo"}))
    r.setex("weather:malang", 300, json.dumps({"city": "Malang"}))
    keys = r.keys("weather:*")
    print(f"  KEYS weather:* → {keys}")

    print("\n--- Operasi DEL ---")
    r.delete(cache_key)
    print(f"  DEL {cache_key}")
    print(f"  EXISTS setelah DEL → {r.exists(cache_key)} (sudah terhapus)")

    # Cleanup
    clear_cache()


# ============================================================
# MAIN - Jalankan semua test
# ============================================================
if __name__ == "__main__":
    print("\n" + "="*55)
    print("  REDIS CACHING EXERCISE - TEST SUITE")
    print("  Pemrograman Sisi Server")
    print("="*55)

    # Cek koneksi Redis dulu
    if not check_redis_connection():
        exit(1)

    # Jalankan semua test
    test_no_cache_vs_cache()
    test_scenario_soal()
    test_multiple_cities()
    test_redis_commands()

    separator("SEMUA TEST SELESAI ✅")
    print()
    print("  Lihat cache_report.md untuk penjelasan lengkap.")
    print()
