# Simulasi Cache Memory: Direct-Mapped vs 2-Way LRU + Prefetch

Project Akhir Organisasi dan Arsitektur Komputer (Informatika, Universitas Bengkulu).

## Isi
- `src/cache_sim.py`   : simulator cache (direct-mapped / set associative, LRU, prefetch next-block)
- `src/workloads.py`   : generator 3 workload (sekuensial, acak, perkalian matriks)
- `src/run_experiments.py` : membandingkan 3 desain pada 3 workload, hasil ke `results/hasil.csv`
- `src/plot_results.py` : membuat grafik hit rate dan AMAT dari `results/hasil.csv` (butuh `pip install matplotlib`)
- `tests/test_cache.py` : uji fungsional (termasuk kasus batas)
- `docs/`, `workloads/` : tempat diagram blok dan data workload tambahan

## Cara menjalankan (butuh Python 3, tanpa library tambahan)
```
python -m unittest discover -s tests -v
python src/run_experiments.py
pip install matplotlib
python src/plot_results.py
```

## Asumsi dan batas model
- Hanya membaca (tanpa penulisan), satu level cache, alamat 32 bit.
- Waktu (hit 1 siklus, miss penalty 100 siklus) adalah asumsi model, bukan waktu fisik.
- Prefetch: saat miss, blok berikutnya ikut dimasukkan; tidak dihitung sebagai akses.
- Parameter tetap untuk semua desain: cache 1 KB, blok 16 B.

## Desain
- A (baseline): direct-mapped
- B: 2-way set associative, penggantian LRU
- C (usulan + kontribusi): B + prefetch next-block

## Catatan penggunaan AI
Kerangka kode awal dibantu AI (Claude). Isi dicek, diuji, dan dijalankan ulang oleh kelompok.
Catat di logbook bagian mana yang diubah/diverifikasi anggota.
