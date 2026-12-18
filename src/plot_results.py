"""Membuat grafik hit rate dan AMAT dari results/hasil.csv.
Pakai:  python src/plot_results.py
Butuh:  pip install matplotlib
"""
import csv
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(__file__)
CSV_PATH = os.path.join(HERE, "..", "results", "hasil.csv")
OUT_DIR = os.path.join(HERE, "..", "results")


def load():
    with open(CSV_PATH, newline="") as f:
        return list(csv.DictReader(f))


def grouped_bar(rows, metric, ylabel, title, filename):
    workloads = list(dict.fromkeys(r["workload"] for r in rows))
    designs = list(dict.fromkeys(r["design"] for r in rows))
    colors = ["#1565c0", "#ef6c00", "#2e7d32"]
    width = 0.26
    fig, ax = plt.subplots(figsize=(9, 5))
    for i, d in enumerate(designs):
        vals = [float(next(r[metric] for r in rows
                           if r["workload"] == w and r["design"] == d))
                for w in workloads]
        xs = [j + (i - 1) * width for j in range(len(workloads))]
        bars = ax.bar(xs, vals, width, label=d, color=colors[i % 3])
        for b, v in zip(bars, vals):
            ax.text(b.get_x() + b.get_width() / 2, b.get_height(),
                    f"{v:.2f}" if metric == "amat" else f"{v*100:.1f}%",
                    ha="center", va="bottom", fontsize=8)
    ax.set_xticks(range(len(workloads)))
    ax.set_xticklabels(workloads)
    ax.set_ylabel(ylabel)
    ax.set_title(title)
    ax.legend(fontsize=9)
    ax.grid(axis="y", alpha=0.3)
    fig.text(0.5, 0.01,
             "Cache 1 KB, blok 16 B, hit 1 siklus, miss penalty 100 siklus (asumsi model)",
             ha="center", fontsize=8, color="#555")
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    path = os.path.join(OUT_DIR, filename)
    fig.savefig(path, dpi=200)
    plt.close(fig)
    print("Disimpan:", os.path.normpath(path))


def main():
    rows = load()
    grouped_bar(rows, "hit_rate", "Hit rate",
                "Perbandingan hit rate tiga desain cache", "grafik_hit_rate.png")
    grouped_bar(rows, "amat", "AMAT (siklus, lebih kecil lebih baik)",
                "Perbandingan AMAT tiga desain cache", "grafik_amat.png")


if __name__ == "__main__":
    main()
