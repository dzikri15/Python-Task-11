"""Praktik 2 - DataFrame Pandas berisi data 50 karyawan (NIP, Nama,
Departemen, Gaji, Tahun_Masuk). Analisis: rata-rata gaji per departemen,
karyawan dengan gaji tertinggi, dan distribusi masa kerja. Visualisasi
bar plot dan box plot menggunakan Seaborn.

Jalankan dari direktori repositori ini:
    python praktik2_analisis_karyawan.py
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

FOLDER_GRAFIK = Path("grafik")
FILE_GRAFIK = FOLDER_GRAFIK / "praktik2_gaji_departemen.png"
TAHUN_SEKARANG = 2026

NAMA_DEPAN = ["Andi", "Budi", "Citra", "Dedi", "Eka", "Fitri", "Gilang",
              "Hana", "Irfan", "Joko", "Kiki", "Lukman", "Maya", "Nina",
              "Oscar", "Putri", "Rudi", "Sari", "Tono", "Umar"]
NAMA_BELAKANG = ["Pratama", "Santoso", "Lestari", "Kurniawan", "Wijaya",
                 "Rahmawati", "Ramadhan", "Pertiwi", "Hakim", "Susilo"]

# Gaji pokok rata-rata per departemen (rupiah)
GAJI_DASAR = {
    "IT": 9_500_000,
    "Keuangan": 8_200_000,
    "SDM": 7_500_000,
    "Operasional": 6_800_000,
    "Pemasaran": 7_800_000,
}


def buat_dataframe_karyawan():
    """Buat DataFrame 50 karyawan dengan seed tetap (hasil konsisten)."""
    rng = np.random.default_rng(seed=42)
    departemen = list(GAJI_DASAR)

    data = []
    for i in range(50):
        dept = departemen[i % len(departemen)]
        gaji = int(rng.normal(GAJI_DASAR[dept], 1_200_000))
        gaji = max(gaji, 4_500_000)
        data.append({
            "NIP": f"19{85 + i % 20:02d}0101{2010 + i % 15}011{i + 1:03d}",
            "Nama": f"{NAMA_DEPAN[i % 20]} {NAMA_BELAKANG[i // 20 % 10]}",
            "Departemen": dept,
            "Gaji": gaji,
            "Tahun_Masuk": int(rng.integers(2015, 2026)),
        })
    return pd.DataFrame(data)


def format_rupiah(nilai):
    return f"Rp {nilai:,.0f}".replace(",", ".")


def main():
    df = buat_dataframe_karyawan()
    df["Masa_Kerja"] = TAHUN_SEKARANG - df["Tahun_Masuk"]
    df.to_csv("data_karyawan_50.csv", index=False)

    print("=== Analisis 50 Karyawan ===")
    print(f"Data disimpan ke data_karyawan_50.csv ({len(df)} baris)")
    print()
    print("Rata-rata gaji per departemen:")
    ringkasan = df.groupby("Departemen")["Gaji"].agg(["count", "mean"])
    for dept, baris in ringkasan.iterrows():
        print(f"  {dept:<13} {int(baris['count']):>2} orang  "
              f"{format_rupiah(baris['mean']):>13}")

    tertinggi = df.loc[df["Gaji"].idxmax()]
    print()
    print(f"Gaji tertinggi: {tertinggi['Nama']} ({tertinggi['Departemen']})"
          f" - {format_rupiah(tertinggi['Gaji'])}")

    masa = df["Masa_Kerja"]
    print()
    print("Distribusi masa kerja (tahun):")
    print(f"  rata-rata {masa.mean():.1f} | median {masa.median():.0f} | "
          f"min {masa.min()} | maks {masa.max()}")

    # Visualisasi: bar plot rata-rata + box plot sebaran gaji
    FOLDER_GRAFIK.mkdir(exist_ok=True)
    fig, axes = plt.subplots(1, 2, figsize=(11, 5))
    sns.barplot(data=df, x="Departemen", y="Gaji", estimator="mean",
                errorbar=None, ax=axes[0])
    axes[0].set_title("Rata-rata Gaji per Departemen")
    axes[0].set_ylabel("Gaji (Rp)")
    axes[0].tick_params(axis="x", rotation=20)

    sns.boxplot(data=df, x="Departemen", y="Gaji", ax=axes[1])
    axes[1].set_title("Sebaran Gaji per Departemen")
    axes[1].set_ylabel("Gaji (Rp)")
    axes[1].tick_params(axis="x", rotation=20)

    fig.tight_layout()
    fig.savefig(FILE_GRAFIK, dpi=100)
    plt.close(fig)
    print()
    print(f"Grafik disimpan ke {FILE_GRAFIK}")


if __name__ == "__main__":
    main()
