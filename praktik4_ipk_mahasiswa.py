"""Praktik 4 - Merge dua file CSV: data_mahasiswa.csv (NIM, Nama, Prodi)
dan data_nilai.csv (NIM, Kode_MK, Nilai). Menghitung IPK per mahasiswa
(bobot setiap mata kuliah sama), mengidentifikasi top-10 mahasiswa, dan
memvisualisasikan distribusi IPK per prodi menggunakan Seaborn.

Konversi nilai ke bobot: A (>=85) = 4, B (>=70) = 3, C (>=55) = 2,
D (>=40) = 1, E (<40) = 0. IPK adalah rata-rata bobot semua mata kuliah.

Jalankan dari direktori repositori ini:
    python praktik4_ipk_mahasiswa.py
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

FOLDER_GRAFIK = Path("grafik")
FILE_GRAFIK = FOLDER_GRAFIK / "praktik4_distribusi_ipk.png"

MAHASISWA_AWAL = [
    ("20241320004", "Muhammad Dzikri Sagara", "Sistem Informasi"),
    ("20241320030", "Muhammad Alamsyah", "Sistem Informasi"),
    ("20241320038", "Fakhry Ahmad Fauzan", "Teknik Informatika"),
    ("20241320039", "Jilan Jalilah", "Sistem Informasi"),
    ("20241320034", "Keysha Aprilya Salsabila", "Manajemen Informatika"),
]

NAMA_LAIN = [
    "Andi Pratama", "Budi Santoso", "Citra Lestari", "Dedi Kurniawan",
    "Eka Wijaya", "Fitri Rahmawati", "Gilang Ramadhan", "Hana Pertiwi",
    "Irfan Hakim", "Joko Susilo", "Kiki Amelia", "Lukman Nulhakim",
    "Maya Anggraini", "Nina Kartika", "Oscar Fernando", "Putri Ayu",
    "Rudi Hartono", "Sari Dewi", "Tono Prasetyo", "Umar Farouk",
    "Vina Melati", "Wahyu Nugroho", "Yuni Astuti", "Zaki Mubarok",
    "Rina Marlina",
]
PRODI = ["Sistem Informasi", "Teknik Informatika", "Manajemen Informatika"]
KODE_MK = ["SI501", "SI502", "SI503", "SI504", "SI505", "SI506"]


def buat_data_demo():
    """Buat data_mahasiswa.csv (30 orang) dan data_nilai.csv (6 MK/orang)."""
    rng = np.random.default_rng(seed=42)

    mahasiswa = list(MAHASISWA_AWAL)
    for i, nama in enumerate(NAMA_LAIN):
        mahasiswa.append((f"202413200{41 + i}", nama, PRODI[i % 3]))
    df_mahasiswa = pd.DataFrame(mahasiswa, columns=["NIM", "Nama", "Prodi"])
    df_mahasiswa.to_csv("data_mahasiswa.csv", index=False)

    baris_nilai = []
    for nim, _, _ in mahasiswa:
        for kode in KODE_MK:
            nilai = int(np.clip(rng.normal(78, 9), 45, 100))
            baris_nilai.append({"NIM": nim, "Kode_MK": kode, "Nilai": nilai})
    pd.DataFrame(baris_nilai).to_csv("data_nilai.csv", index=False)


def nilai_ke_bobot(nilai):
    if nilai >= 85:
        return 4.0
    if nilai >= 70:
        return 3.0
    if nilai >= 55:
        return 2.0
    if nilai >= 40:
        return 1.0
    return 0.0


def main():
    buat_data_demo()

    df_mahasiswa = pd.read_csv("data_mahasiswa.csv", dtype={"NIM": str})
    df_nilai = pd.read_csv("data_nilai.csv", dtype={"NIM": str})
    df = pd.merge(df_mahasiswa, df_nilai, on="NIM", how="inner")
    df["Bobot"] = df["Nilai"].apply(nilai_ke_bobot)

    ipk = (df.groupby(["NIM", "Nama", "Prodi"], as_index=False)
           .agg(IPK=("Bobot", "mean"), Rata_Nilai=("Nilai", "mean")))
    ipk["IPK"] = ipk["IPK"].round(2)
    ipk = ipk.sort_values("IPK", ascending=False).reset_index(drop=True)
    ipk.to_csv("hasil_ipk.csv", index=False)

    print("=== IPK Mahasiswa (30 orang, 6 mata kuliah) ===")
    print("Top-10 mahasiswa berdasarkan IPK:")
    print(f"{'No':<4}{'NIM':<13}{'Nama':<27}{'IPK':>5}")
    print("-" * 49)
    for i, baris in ipk.head(10).iterrows():
        print(f"{i + 1:<4}{baris['NIM']:<13}{baris['Nama']:<27}"
              f"{baris['IPK']:>5.2f}")

    print()
    print("Rata-rata IPK per prodi:")
    for prodi, rata in ipk.groupby("Prodi")["IPK"].mean().items():
        print(f"  {prodi:<24} {rata:.2f}")

    FOLDER_GRAFIK.mkdir(exist_ok=True)
    plt.figure(figsize=(9, 5))
    sns.boxplot(data=ipk, x="Prodi", y="IPK")
    sns.stripplot(data=ipk, x="Prodi", y="IPK", color="black",
                  size=5, jitter=True)
    plt.title("Distribusi IPK per Program Studi")
    plt.ylim(1.8, 4.1)
    plt.tight_layout()
    plt.savefig(FILE_GRAFIK, dpi=100)
    plt.close()
    print()
    print(f"Grafik disimpan ke {FILE_GRAFIK}")
    print("Data lengkap disimpan ke hasil_ipk.csv")


if __name__ == "__main__":
    main()
