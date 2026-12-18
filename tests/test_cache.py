"""Uji fungsional. Jalankan:  python -m unittest discover -s tests -v"""
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from cache_sim import Cache

# Cache kecil agar mudah dihitung: 64 B, blok 16 B -> 4 blok
# direct-mapped: 4 set; 2-way: 2 set


class TestCache(unittest.TestCase):
    def test_1_cache_kosong_miss_pertama(self):
        c = Cache(64, 16, ways=1)
        self.assertFalse(c.access(0))
        self.assertEqual((c.hits, c.misses), (0, 1))

    def test_2_alamat_sama_dua_kali(self):
        c = Cache(64, 16, ways=1)
        self.assertFalse(c.access(8))
        self.assertTrue(c.access(8))
        self.assertEqual((c.hits, c.misses), (1, 1))

    def test_3_konflik_direct_vs_2way(self):
        # blok 0 dan blok 4 jatuh di set yang sama pada direct-mapped (4 set)
        a, b = 0, 4 * 16
        dm = Cache(64, 16, ways=1)
        for _ in range(3):
            dm.access(a); dm.access(b)
        self.assertEqual(dm.hits, 0)            # saling menggusur terus
        tw = Cache(64, 16, ways=2)              # 2 set; blok 0 dan 4 set yang sama, muat 2
        for _ in range(3):
            tw.access(a); tw.access(b)
        self.assertEqual(tw.misses, 2)          # hanya miss awal
        self.assertEqual(tw.hits, 4)

    def test_4_penuh_lalu_penggantian_lru(self):
        c = Cache(64, 16, ways=2)               # 2 set x 2 way
        a, b, d = 0, 2 * 16, 4 * 16             # blok 0,2,4 -> set 0
        c.access(a); c.access(b)                # set 0 penuh
        c.access(d)                             # gusur a (LRU)
        self.assertTrue(c.access(b))            # b masih ada
        self.assertFalse(c.access(a))           # a sudah tergusur

    def test_5_batas_blok(self):
        c = Cache(64, 16, ways=1)
        c.access(0)
        self.assertTrue(c.access(15))           # byte terakhir blok yang sama
        self.assertFalse(c.access(16))          # byte pertama blok berikutnya

    def test_6_alamat_terakhir_dan_di_luar_ruang(self):
        c = Cache(64, 16, ways=1)
        self.assertFalse(c.access(2**32 - 1))   # alamat valid terakhir
        self.assertTrue(c.access(2**32 - 1))
        with self.assertRaises(ValueError):
            c.access(2**32)                     # di luar ruang memori

    def test_7_prefetch_blok_berikutnya(self):
        c = Cache(64, 16, ways=2, prefetch=True)
        self.assertFalse(c.access(0))           # miss -> prefetch blok 1
        self.assertTrue(c.access(16))           # blok 1 sudah ada (hit)
        self.assertEqual(c.accesses, 2)         # prefetch tidak dihitung sebagai akses
        self.assertEqual(c.useful_prefetches, 1)

    def test_8_konfigurasi_tidak_valid(self):
        with self.assertRaises(ValueError):
            Cache(100, 16, ways=1)              # bukan pangkat 2


if __name__ == "__main__":
    unittest.main()
