"""Praktik 3 - Fungsi analisis_data(csv_path) yang membaca file CSV data
penjualan, membersihkan missing values dan duplikat, menghitung total
pendapatan per bulan dan per kategori produk, lalu menghasilkan
visualisasi dashboard 2x2 menggunakan Matplotlib/Seaborn.

Jalankan dari direktori repositori ini:
    python praktik3_analisis_penjualan.py
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

FOLDER_GRAFIK = Path("grafik")
FILE_GRAFIK = FOLDER_GRAFIK / "praktik3_dashboard_penjualan.png"
FILE_CSV = Path("data_penjualan.csv")

PRODUK = {
    "Elektronik": [("Laptop", 8_500_000), ("Mouse Wireless", 250_000),
                   ("Keyboard", 450_000)],
    "Furnitur": [("Meja Kerja", 1_750_000), ("Kursi Ergonomis", 1_250_000)],
    "Pakaian": [("Kemeja", 220_000), ("Celana Jeans", 350_000)],
    "Makanan": [("Kopi Arabika 1kg", 180_000), ("Madu Murni 500ml", 120_000)],
    "Alat Tulis": [("Buku Tulis", 15_000), ("Pulpen Gel", 12_000)],
}


def buat_data_demo(path):
    """Buat CSV penjualan demo 2025 (dengan missing values + duplikat)."""
    if path.exists():
        return
    rng = np.random.default_rng(seed=42)
    kategori_list = list(PRODUK)

    baris = []
    for bulan in range(1, 13):
        for _ in range(50):  # 50 transaksi per bulan
            kategori = kategori_list[rng.integers(len(kategori_list))]
            produk, harga = PRODUK[kategori][
                rng.integers(len(PRODUK[kategori]))]
            jumlah = int(rng.integers(1, 11))
            baris.append({
                "Tanggal": f"2025-{bulan:02d}-{rng.integers(1, 29):02d}",
                "Kategori": kategori,
                "Produk": produk,
                "Jumlah": jumlah,
                "Harga_Satuan": harga,
                "Total_Pendapatan": jumlah * harga,
            })
    df = pd.DataFrame(baris)

    # Suntikkan masalah data: missing values dan baris duplikat
    df.loc[rng.choice(df.index, 15, replace=False),
           "Total_Pendapatan"] = np.nan
    df.loc[rng.choice(df.index, 10, replace=False), "Kategori"] = np.nan
    df = pd.concat([df, df.sample(12, random_state=42)], ignore_index=True)
    df.to_csv(path, index=False)


def analisis_data(csv_path):
    """Baca CSV penjualan, bersihkan, analisis, dan buat dashboard 2x2."""
    df = pd.read_csv(csv_path, parse_dates=["Tanggal"])
    print(f"Data awal: {len(df)} baris")

    # --- Pembersihan data ---
    sebelum = len(df)
    df = df.drop_duplicates()
    print(f"Duplikat dibuang: {sebelum - len(df)} baris")

    kosong_total = df["Total_Pendapatan"].isna().sum()
    df["Total_Pendapatan"] = df["Total_Pendapatan"].fillna(
        df["Jumlah"] * df["Harga_Satuan"])
    print(f"Total_Pendapatan kosong dihitung ulang: {kosong_total} baris")

    kosong_kategori = df["Kategori"].isna().sum()
    df["Kategori"] = df["Kategori"].fillna("Tidak Diketahui")
    print(f"Kategori kosong diisi 'Tidak Diketahui': {kosong_kategori} baris")
    print(f"Data bersih: {len(df)} baris")

    # --- Analisis ---
    df["Bulan"] = df["Tanggal"].dt.to_period("M").dt.to_timestamp()
    per_bulan = df.groupby("Bulan")["Total_Pendapatan"].sum()
    per_kategori = (df.groupby("Kategori")["Total_Pendapatan"]
                    .sum().sort_values(ascending=False))

    nama_bulan = ["Januari", "Februari", "Maret", "April", "Mei", "Juni",
                  "Juli", "Agustus", "September", "Oktober", "November",
                  "Desember"]
    total = df["Total_Pendapatan"].sum()
    print()
    print(f"Total pendapatan 2025: Rp {total:,.0f}".replace(",", "."))
    bulan_tertinggi = per_bulan.idxmax()
    print(f"Bulan tertinggi: {nama_bulan[bulan_tertinggi.month - 1]} "
          f"{bulan_tertinggi.year} "
          f"(Rp {per_bulan.max():,.0f})".replace(",", "."))
    print("Total pendapatan per kategori:")
    for kategori, nilai in per_kategori.items():
        print(f"  {kategori:<16} Rp {nilai:>14,.0f}".replace(",", "."))

    # --- Dashboard 2x2 ---
    FOLDER_GRAFIK.mkdir(exist_ok=True)
    fig, axes = plt.subplots(2, 2, figsize=(12, 9))

    axes[0, 0].plot(per_bulan.index, per_bulan.values, marker="o")
    axes[0, 0].set_title("Total Pendapatan per Bulan")
    axes[0, 0].set_ylabel("Rupiah")
    axes[0, 0].tick_params(axis="x", rotation=30)

    sns.barplot(x=per_kategori.values, y=per_kategori.index, ax=axes[0, 1])
    axes[0, 1].set_title("Total Pendapatan per Kategori")
    axes[0, 1].set_xlabel("Rupiah")

    sns.boxplot(data=df, x="Kategori", y="Total_Pendapatan", ax=axes[1, 0])
    axes[1, 0].set_title("Distribusi Nilai Transaksi per Kategori")
    axes[1, 0].tick_params(axis="x", rotation=20)

    wedges, _, autotexts = axes[1, 1].pie(
        per_kategori.values, autopct="%1.1f%%", startangle=90,
        pctdistance=0.8)
    for teks in autotexts:
        teks.set_fontsize(8)
    axes[1, 1].legend(wedges, per_kategori.index, loc="center left",
                      bbox_to_anchor=(0.92, 0.5), fontsize=8)
    axes[1, 1].set_title("Pangsa Pendapatan per Kategori")

    fig.tight_layout()
    fig.savefig(FILE_GRAFIK, dpi=100)
    plt.close(fig)
    print()
    print(f"Dashboard disimpan ke {FILE_GRAFIK}")
    return df


def main():
    buat_data_demo(FILE_CSV)
    print("=== Analisis Data Penjualan 2025 ===")
    analisis_data(FILE_CSV)


if __name__ == "__main__":
    main()
