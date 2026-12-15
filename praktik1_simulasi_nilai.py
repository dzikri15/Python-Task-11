"""Praktik 1 - Simulasi 10.000 nilai ujian berdistribusi normal
(mean=75, std=10) menggunakan NumPy. Menghitung persentase mahasiswa
yang mendapat nilai A (>85), B (70-85), C (55-70), dan D (<55), lalu
memvisualisasikan distribusinya dengan histogram Matplotlib.

Jalankan dari direktori repositori ini:
    python praktik1_simulasi_nilai.py
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # backend non-interaktif, grafik disimpan ke file
import matplotlib.pyplot as plt
import numpy as np

FOLDER_GRAFIK = Path("grafik")
FILE_GRAFIK = FOLDER_GRAFIK / "praktik1_histogram_nilai.png"


def main():
    rng = np.random.default_rng(seed=42)  # seed tetap agar hasil konsisten
    nilai = rng.normal(loc=75, scale=10, size=10_000)
    nilai = np.clip(nilai, 0, 100)  # nilai ujian dibatasi rentang 0-100

    # Pengelompokan grade dengan operasi vektor (tanpa loop)
    grade = {
        "A (>85)": np.sum(nilai > 85),
        "B (70-85)": np.sum((nilai > 70) & (nilai <= 85)),
        "C (55-70)": np.sum((nilai >= 55) & (nilai <= 70)),
        "D (<55)": np.sum(nilai < 55),
    }

    print("=== Simulasi 10.000 Nilai Ujian (Normal, mean=75, std=10) ===")
    print(f"Rata-rata : {nilai.mean():.2f}")
    print(f"Median    : {np.median(nilai):.2f}")
    print(f"Std dev   : {nilai.std():.2f}")
    print(f"Minimum   : {nilai.min():.2f}")
    print(f"Maksimum  : {nilai.max():.2f}")
    print()
    print(f"{'Grade':<10}{'Jumlah':>8}  {'Persentase':>10}")
    print("-" * 32)
    for nama, jumlah in grade.items():
        print(f"{nama:<10}{jumlah:>8,}  {jumlah / len(nilai) * 100:>9.2f}%"
              .replace(",", "."))

    # Histogram distribusi nilai + garis batas grade
    FOLDER_GRAFIK.mkdir(exist_ok=True)
    plt.figure(figsize=(8, 5))
    plt.hist(nilai, bins=40, color="steelblue", edgecolor="white")
    for batas, label in [(55, "D/C (55)"), (70, "C/B (70)"), (85, "B/A (85)")]:
        plt.axvline(batas, color="red", linestyle="--", linewidth=1)
        plt.text(batas + 0.5, plt.ylim()[1] * 0.92, label,
                 color="red", fontsize=9)
    plt.title("Distribusi 10.000 Nilai Ujian (Normal, mean=75, std=10)")
    plt.xlabel("Nilai")
    plt.ylabel("Frekuensi")
    plt.tight_layout()
    plt.savefig(FILE_GRAFIK, dpi=100)
    plt.close()

    print()
    print(f"Histogram disimpan ke {FILE_GRAFIK}")


if __name__ == "__main__":
    main()
