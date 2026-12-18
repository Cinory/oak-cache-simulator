"""Menjalankan perbandingan desain pada 3 workload dengan parameter tetap.
Pakai:  python src/run_experiments.py
"""
import csv
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from cache_sim import Cache
from workloads import WORKLOADS

# Parameter tetap (kontrol): sama untuk semua desain
SIZE = 1024        # kapasitas cache 1 KB
BLOCK = 16         # ukuran blok 16 byte
HIT_TIME = 1       # siklus (asumsi model)
MISS_PENALTY = 100 # siklus (asumsi model)

DESIGNS = {
    "A baseline (direct-mapped)":   dict(ways=1, prefetch=False),
    "B 2-way LRU":                  dict(ways=2, prefetch=False),
    "C 2-way LRU + prefetch":       dict(ways=2, prefetch=True),
}


def main():
    rows = []
    for wname, gen in WORKLOADS.items():
        trace = gen()
        for dname, cfg in DESIGNS.items():
            c = Cache(SIZE, BLOCK, hit_time=HIT_TIME,
                      miss_penalty=MISS_PENALTY, **cfg)
            st = c.run(trace)
            cost = c.relative_cost()
            rows.append({
                "workload": wname, "design": dname,
                "accesses": st["accesses"],
                "hit_rate": round(st["hit_rate"], 4),
                "miss_rate": round(st["miss_rate"], 4),
                "amat": round(st["amat"], 2),
                "prefetch_fills": st["prefetch_fills"],
                "useful_prefetches": st["useful_prefetches"],
                "comparators": cost["comparators"],
                "metadata_bits": cost["metadata_bits"],
            })

    print(f"Cache {SIZE} B, blok {BLOCK} B, hit {HIT_TIME} siklus, "
          f"miss penalty {MISS_PENALTY} siklus (asumsi model)\n")
    hdr = f"{'workload':<15}{'desain':<30}{'hit rate':>9}{'AMAT':>8}{'pf fill':>9}{'pf guna':>9}{'meta bit':>10}"
    print(hdr)
    print("-" * len(hdr))
    for r in rows:
        print(f"{r['workload']:<15}{r['design']:<30}{r['hit_rate']:>9.4f}"
              f"{r['amat']:>8.2f}{r['prefetch_fills']:>9}{r['useful_prefetches']:>9}"
              f"{r['metadata_bits']:>10}")

    out = os.path.join(os.path.dirname(__file__), "..", "results", "hasil.csv")
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print(f"\nHasil disimpan ke {os.path.normpath(out)}")


if __name__ == "__main__":
    main()
