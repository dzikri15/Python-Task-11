"""Praktik 6 - Fungsi generate_report(data_path, output_dir) yang
menjalankan pipeline data lengkap: baca data, bersihkan (missing values,
duplikat, tipe data), analisis (deskriptif, korelasi, grouping), dan
hasilkan laporan visual (heatmap korelasi, pairplot, bar plot agregasi)
yang disimpan ke output_dir. Fungsi menangani error dan menghasilkan
summary text.

Jalankan dari direktori repositori ini:
    python praktik6_generate_report.py
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

FILE_CSV = Path("data_operasional.csv")
FOLDER_LAPORAN = Path("laporan")
KOLOM_NUMERIK = ["Jumlah_Transaksi", "Total_Pendapatan", "Biaya_Operasional",
                 "Jumlah_Karyawan", "Kepuasan_Pelanggan"]


def buat_data_demo(path):
    """Buat data operasional 3 cabang selama 2025 (ada missing + duplikat)."""
    if path.exists():
        return
    rng = np.random.default_rng(seed=42)
    cabang = ["Cabang Bandung", "Cabang Jakarta", "Cabang Surabaya"]

    baris = []
    for nama_cabang in cabang:
        for hari in range(120):  # 120 hari operasional per cabang
            transaksi = int(rng.normal(220, 40))
            karyawan = int(rng.normal(18, 3))
            baris.append({
                "Tanggal": (pd.Timestamp("2025-01-01")
                            + pd.Timedelta(days=hari)).strftime("%Y-%m-%d"),
                "Cabang": nama_cabang,
                "Jumlah_Transaksi": transaksi,
                "Total_Pendapatan": int(transaksi
                                        * rng.normal(150_000, 12_000)),
                "Biaya_Operasional": int(rng.normal(9_000_000, 1_500_000)),
                "Jumlah_Karyawan": karyawan,
                "Kepuasan_Pelanggan": round(
                    float(np.clip(3.4 + karyawan * 0.05
                                  + rng.normal(0, 0.25), 1, 5)), 2),
            })
    df = pd.DataFrame(baris)

    # Suntikkan masalah data: missing values dan duplikat
    for kolom in ["Total_Pendapatan", "Kepuasan_Pelanggan"]:
        df.loc[rng.choice(df.index, 12, replace=False), kolom] = np.nan
    df = pd.concat([df, df.sample(10, random_state=42)], ignore_index=True)
    df.to_csv(path, index=False)


def generate_report(data_path, output_dir):
    """Pipeline lengkap: baca -> bersihkan -> analisis -> laporan visual.

    Mengembalikan dict ringkasan, atau None jika terjadi error.
    """
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    try:
        df = pd.read_csv(data_path)
    except FileNotFoundError:
        print(f"[ERROR] File data tidak ditemukan: {data_path}")
        return None
    except pd.errors.ParserError as e:
        print(f"[ERROR] Format CSV rusak: {e}")
        return None

    print(f"[1] Baca data      : {len(df)} baris dari {data_path}")

    # --- Pembersihan: duplikat, tipe data, missing values ---
    sebelum = len(df)
    df = df.drop_duplicates()
    duplikat = sebelum - len(df)

    for kolom in KOLOM_NUMERIK:
        df[kolom] = pd.to_numeric(df[kolom], errors="coerce")
    missing = int(df[KOLOM_NUMERIK].isna().sum().sum())
    for kolom in KOLOM_NUMERIK:
        df[kolom] = df[kolom].fillna(df[kolom].median())
    print(f"[2] Bersihkan data : {duplikat} duplikat dibuang, "
          f"{missing} missing values diisi median")

    # --- Analisis: deskriptif, korelasi, grouping ---
    deskriptif = df[KOLOM_NUMERIK].describe().loc[["mean", "std", "min",
                                                   "max"]]
    korelasi = df[KOLOM_NUMERIK].corr()
    per_cabang = (df.groupby("Cabang")["Total_Pendapatan"]
                  .sum().sort_values(ascending=False))
    print(f"[3] Analisis       : deskriptif, korelasi, "
          f"grouping {df['Cabang'].nunique()} cabang")

    # Pasangan variabel dengan korelasi terkuat (di luar diagonal)
    mask = np.triu(np.ones(korelasi.shape, dtype=bool), k=1)
    pasangan = korelasi.where(mask).stack()
    terkuat = pasangan.abs().idxmax()
    print(f"    Korelasi terkuat: {terkuat[0]} vs {terkuat[1]} "
          f"= {pasangan[terkuat]:.2f}")

    # --- Laporan visual ---
    plt.figure(figsize=(8, 6))
    sns.heatmap(korelasi, annot=True, cmap="coolwarm", vmin=-1, vmax=1,
                fmt=".2f")
    plt.title("Heatmap Korelasi Data Operasional")
    plt.tight_layout()
    plt.savefig(output_dir / "heatmap_korelasi.png", dpi=100)
    plt.close()

    pairplot = sns.pairplot(df, vars=KOLOM_NUMERIK, hue="Cabang",
                            height=2.2)
    pairplot.figure.suptitle("Pairplot Data Operasional per Cabang", y=1.02)
    pairplot.savefig(output_dir / "pairplot.png", dpi=100)
    plt.close("all")

    plt.figure(figsize=(8, 5))
    sns.barplot(x=per_cabang.values, y=per_cabang.index)
    plt.title("Total Pendapatan per Cabang")
    plt.xlabel("Rupiah")
    plt.tight_layout()
    plt.savefig(output_dir / "bar_agregasi.png", dpi=100)
    plt.close()
    print(f"[4] Laporan visual : heatmap, pairplot, bar plot "
          f"-> {output_dir}/")

    # --- Summary text ---
    baris_summary = [
        "LAPORAN ANALISIS DATA OPERASIONAL",
        "=" * 40,
        f"Sumber data      : {data_path}",
        f"Baris awal       : {sebelum}",
        f"Duplikat dibuang : {duplikat}",
        f"Missing diisi    : {missing} (median)",
        f"Baris bersih     : {len(df)}",
        "",
        "Statistik deskriptif (rata-rata):",
    ]
    for kolom in KOLOM_NUMERIK:
        baris_summary.append(
            f"  {kolom:<22} {deskriptif.loc['mean', kolom]:>14,.2f}"
            .replace(",", "."))
    baris_summary += [
        "",
        f"Korelasi terkuat : {terkuat[0]} vs {terkuat[1]} "
        f"= {pasangan[terkuat]:.2f}",
        "",
        "Total pendapatan per cabang:",
    ]
    for cabang, nilai in per_cabang.items():
        baris_summary.append(
            f"  {cabang:<22} Rp {nilai:>14,.0f}".replace(",", "."))

    (output_dir / "summary.txt").write_text(
        "\n".join(baris_summary) + "\n", encoding="utf-8")
    print(f"[5] Summary text   : {output_dir}/summary.txt")

    return {"baris_bersih": len(df), "korelasi_terkuat": terkuat,
            "per_cabang": per_cabang}


def main():
    buat_data_demo(FILE_CSV)
    print("=== Generate Report Data Operasional ===")
    hasil = generate_report(FILE_CSV, FOLDER_LAPORAN)
    if hasil:
        print()
        print("Pipeline selesai. Isi folder laporan/:")
        for file in sorted(FOLDER_LAPORAN.iterdir()):
            print(f"  - {file.name}")


if __name__ == "__main__":
    main()
