# Python Task 11 — Pengolahan dan Visualisasi Data (NumPy, Pandas, Matplotlib/Seaborn)

## Identitas

| | |
|---|---|
| Nama | Muhammad Dzikri Sagara |
| NPM | 20241320004 |
| Program Studi | Sistem Informasi A1 |
| Mata Kuliah | Pemrograman Python — Pertemuan 11 |
| Modul | Modul Bahan Ajar Python: Pengolahan dan Visualisasi Data Menggunakan NumPy, Pandas, Matplotlib/Seaborn |

## Deskripsi

Repositori ini berisi penyelesaian **Latihan Soal Pertemuan 11** dari modul bahan ajar
Pemrograman Python. Modul ini membahas pipeline pengolahan data end-to-end:
array dan operasi vektor NumPy (termasuk broadcasting), DataFrame Pandas
(seleksi `.loc`/`.iloc`, GroupBy split-apply-combine, merge/join), pembersihan
data (missing values, duplikat, tipe data), serta visualisasi dengan
Matplotlib dan Seaborn (histogram, bar plot, box plot, violin plot, heatmap
korelasi, pairplot, dashboard, dan time-series).

Soal teori dijawab pada [`soal_teori.md`](soal_teori.md), sedangkan enam soal praktik
diimplementasikan sebagai program Python yang semuanya sudah dijalankan dan hasilnya
diverifikasi:

| Soal | Program | Konsep Utama | Ringkasan |
|---|---|---|---|
| Praktik 1 | `praktik1_simulasi_nilai.py` | NumPy, distribusi normal | Simulasi 10.000 nilai, persentase grade A–D, histogram |
| Praktik 2 | `praktik2_analisis_karyawan.py` | DataFrame, GroupBy, Seaborn | 50 karyawan: rata-rata gaji per departemen, bar + box plot |
| Praktik 3 | `praktik3_analisis_penjualan.py` | Data cleaning, dashboard 2x2 | `analisis_data()`: bersihkan penjualan, total per bulan/kategori |
| Praktik 4 | `praktik4_ipk_mahasiswa.py` | `pd.merge`, agregasi | Merge mahasiswa + nilai, IPK, top-10, distribusi per prodi |
| Praktik 5 | `praktik5_time_series.py` | Resampling, moving average | Transaksi harian: mingguan/bulanan, MA 7-hari + CI |
| Praktik 6 | `praktik6_generate_report.py` | Pipeline lengkap | `generate_report()`: heatmap, pairplot, bar agregasi, summary |

## Cara Menjalankan

Install dependensi terlebih dahulu:

```bash
pip install -r requirements.txt
```

Lalu jalankan programnya:

```bash
python praktik1_simulasi_nilai.py
python praktik2_analisis_karyawan.py
python praktik3_analisis_penjualan.py
python praktik4_ipk_mahasiswa.py
python praktik5_time_series.py
python praktik6_generate_report.py
```

Semua program memakai seed acak tetap sehingga hasilnya konsisten setiap
dijalankan. File data demo (CSV) dibuat otomatis jika belum ada, grafik
disimpan ke folder `grafik/`, dan laporan Praktik 6 ke folder `laporan/`.

## Hasil Eksekusi

Screenshot di bawah ini adalah hasil eksekusi program yang sesungguhnya di
Command Prompt Windows, beserta grafik yang dihasilkan program. Output
terminal yang sama juga tersimpan sebagai teks di folder `outputs/`.

### Praktik 1 — Simulasi 10.000 Nilai Ujian

![Hasil Praktik 1](screenshots/hasil_praktik1_cmd.png)

![Histogram Nilai](grafik/praktik1_histogram_nilai.png)

### Praktik 2 — Analisis 50 Karyawan

![Hasil Praktik 2](screenshots/hasil_praktik2_cmd.png)

![Gaji per Departemen](grafik/praktik2_gaji_departemen.png)

### Praktik 3 — Analisis Data Penjualan

![Hasil Praktik 3](screenshots/hasil_praktik3_cmd.png)

![Dashboard Penjualan](grafik/praktik3_dashboard_penjualan.png)

### Praktik 4 — IPK Mahasiswa

![Hasil Praktik 4](screenshots/hasil_praktik4_cmd.png)

![Distribusi IPK](grafik/praktik4_distribusi_ipk.png)

### Praktik 5 — Time-Series Transaksi Harian

![Hasil Praktik 5](screenshots/hasil_praktik5_cmd.png)

![Time Series](grafik/praktik5_time_series.png)

### Praktik 6 — Generate Report Data Operasional

![Hasil Praktik 6](screenshots/hasil_praktik6_cmd.png)

![Heatmap Korelasi](laporan/heatmap_korelasi.png)

![Pairplot](laporan/pairplot.png)

![Bar Agregasi](laporan/bar_agregasi.png)
