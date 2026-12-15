"""Praktik 5 - Analisis time-series data transaksi harian (Tanggal,
Jumlah_Transaksi, Total_Nilai): resampling ke frekuensi mingguan dan
bulanan, moving average 7-hari, dan visualisasi tren dengan line plot
beserta confidence interval.

Jalankan dari direktori repositori ini:
    python praktik5_time_series.py
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

FOLDER_GRAFIK = Path("grafik")
FILE_GRAFIK = FOLDER_GRAFIK / "praktik5_time_series.png"
FILE_CSV = Path("data_transaksi_harian.csv")

# Alias frekuensi bulanan: "ME" di Pandas >= 2.2, "M" di versi sebelumnya
FREK_BULANAN = ("ME" if tuple(int(x) for x in pd.__version__.split(".")[:2])
                >= (2, 2) else "M")


def buat_data_demo(path):
    """Buat data transaksi harian 2025: tren naik + pola akhir pekan."""
    if path.exists():
        return
    rng = np.random.default_rng(seed=42)
    tanggal = pd.date_range("2025-01-01", "2025-12-31", freq="D")

    tren = 200 + np.arange(len(tanggal)) * 0.35       # pertumbuhan harian
    akhir_pekan = np.where(tanggal.dayofweek >= 5, 60, 0)
    jumlah = (tren + akhir_pekan
              + rng.normal(0, 25, len(tanggal))).round().astype(int)
    total_nilai = (jumlah * rng.normal(150_000, 15_000, len(tanggal))
                   ).round().astype(int)

    pd.DataFrame({
        "Tanggal": tanggal.strftime("%Y-%m-%d"),
        "Jumlah_Transaksi": jumlah,
        "Total_Nilai": total_nilai,
    }).to_csv(path, index=False)


def format_rupiah(nilai):
    return f"Rp {nilai:,.0f}".replace(",", ".")


def main():
    buat_data_demo(FILE_CSV)
    df = pd.read_csv(FILE_CSV, parse_dates=["Tanggal"],
                     index_col="Tanggal")

    # Resampling: harian -> mingguan dan bulanan
    mingguan = df.resample("W").sum(numeric_only=True)
    bulanan = df.resample(FREK_BULANAN).sum(numeric_only=True)

    # Moving average 7-hari + confidence interval (mean +/- 1 std)
    ma7 = df["Jumlah_Transaksi"].rolling(7).mean()
    std7 = df["Jumlah_Transaksi"].rolling(7).std()

    nama_bulan = ["Januari", "Februari", "Maret", "April", "Mei", "Juni",
                  "Juli", "Agustus", "September", "Oktober", "November",
                  "Desember"]
    print("=== Analisis Time-Series Transaksi Harian 2025 ===")
    print(f"Total transaksi setahun : {df['Jumlah_Transaksi'].sum():,}"
          .replace(",", "."))
    print(f"Total nilai setahun     : "
          f"{format_rupiah(df['Total_Nilai'].sum())}")
    print(f"Rata-rata transaksi/hari: {df['Jumlah_Transaksi'].mean():.1f}")
    hari_tersibuk = df["Jumlah_Transaksi"].idxmax()
    print(f"Hari tersibuk           : {hari_tersibuk.day} "
          f"{nama_bulan[hari_tersibuk.month - 1]} {hari_tersibuk.year} "
          f"({df['Jumlah_Transaksi'].max()} transaksi)")
    print()
    print(f"Resampling mingguan : {len(mingguan)} minggu, "
          f"tertinggi {mingguan['Jumlah_Transaksi'].max():,} transaksi"
          .replace(",", "."))
    bulan_tertinggi = bulanan["Jumlah_Transaksi"].idxmax()
    print(f"Resampling bulanan  : {len(bulanan)} bulan, tertinggi "
          f"{nama_bulan[bulan_tertinggi.month - 1]} {bulan_tertinggi.year} "
          f"({bulanan['Jumlah_Transaksi'].max():,} transaksi)"
          .replace(",", "."))
    print(f"Moving average 7-hari terakhir: {ma7.iloc[-1]:.1f} transaksi")

    # Visualisasi tren + confidence interval, dan hasil resampling
    FOLDER_GRAFIK.mkdir(exist_ok=True)
    fig, axes = plt.subplots(2, 1, figsize=(11, 8))

    axes[0].plot(df.index, df["Jumlah_Transaksi"], color="lightsteelblue",
                 linewidth=0.8, label="Transaksi harian")
    axes[0].plot(ma7.index, ma7, color="darkblue", linewidth=2,
                 label="Moving average 7-hari")
    axes[0].fill_between(ma7.index, ma7 - std7, ma7 + std7,
                         color="darkblue", alpha=0.15,
                         label="Confidence interval (+/- 1 std)")
    axes[0].set_title("Tren Transaksi Harian 2025")
    axes[0].set_ylabel("Jumlah Transaksi")
    axes[0].legend(loc="upper left")

    axes[1].bar(bulanan.index, bulanan["Jumlah_Transaksi"], width=20,
                color="steelblue", alpha=0.6, label="Total bulanan")
    sumbu2 = axes[1].twinx()
    sumbu2.plot(mingguan.index, mingguan["Jumlah_Transaksi"],
                color="darkorange", linewidth=1.5, label="Total mingguan")
    axes[1].set_title("Resampling Mingguan dan Bulanan")
    axes[1].set_ylabel("Transaksi per Bulan")
    sumbu2.set_ylabel("Transaksi per Minggu")

    fig.tight_layout()
    fig.savefig(FILE_GRAFIK, dpi=100)
    plt.close(fig)
    print()
    print(f"Grafik disimpan ke {FILE_GRAFIK}")


if __name__ == "__main__":
    main()
