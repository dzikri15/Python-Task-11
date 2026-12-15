# Soal Teori — Pertemuan 11

## 1. Perbedaan list Python dan NumPy array

| Aspek | List Python | NumPy array |
|---|---|---|
| Tipe data | Campuran boleh (int, str, objek) dalam satu list | Homogen: semua elemen satu tipe (`dtype`) |
| Penyimpanan | Referensi ke objek Python yang tersebar di memori | Blok memori kontinu berisi nilai mentah |
| Operasi | Per elemen harus loop manual / list comprehension | Operasi vektor: `arr * 2`, `arr1 + arr2` langsung se-array |
| Performa | Lambat untuk data besar | Jauh lebih cepat, hemat memori |

Operasi vektor NumPy lebih cepat karena perhitungannya dijalankan oleh kode
C yang terkompilasi, bukan interpreter Python. Pada loop Python, setiap
elemen melewati proses interpretasi satu per satu (cek tipe, boxing/unboxing
objek). NumPy memproses seluruh array dalam satu panggilan C dengan tipe
data yang sudah pasti, sehingga bisa memanfaatkan instruksi SIMD prosesor
dan cache memori secara efisien. Untuk 10.000 elemen, selisihnya bisa
puluhan sampai ratusan kali lipat.

```python
import numpy as np

nilai = np.array([80, 90, 75, 88])
print(nilai * 1.1)          # [88. 99. 82.5 96.8] — semua elemen sekaligus
print(nilai.mean())         # 83.25
```

## 2. Broadcasting dalam NumPy

Broadcasting adalah mekanisme NumPy untuk mengoperasikan dua array yang
ukurannya berbeda dengan cara "meregangkan" array yang lebih kecil secara
virtual (tanpa benar-benar menyalin data) sampai ukurannya cocok.

```python
import numpy as np

nilai = np.array([[80, 90, 78],    # mahasiswa 1: tugas, UTS, UAS
                  [85, 88, 92],    # mahasiswa 2
                  [70, 65, 72]])   # mahasiswa 3
bonus = np.array([5, 0, 3])        # bonus per komponen nilai

print(nilai + bonus)
# [[85 90 81]
#  [90 88 95]
#  [75 65 75]]
```

Array `bonus` berbentuk `(3,)` diregangkan ke setiap baris array `nilai`
yang berbentuk `(3, 3)`. Aturan broadcasting: dimensi dibandingkan dari
kanan; dua dimensi cocok jika **sama besar** atau **salah satunya 1**.
Dimensi yang hilang dianggap 1. Jika ada dimensi yang tidak sama dan
keduanya bukan 1, NumPy melempar `ValueError`.

## 3. Perbedaan `.loc[]` dan `.iloc[]` pada DataFrame

| | `.loc[]` | `.iloc[]` |
|---|---|---|
| Dasar seleksi | Label index / nama kolom | Posisi integer (0, 1, 2, ...) |
| Irisan (slice) | Ujung kanan **ikut** (`loc[0:2]` = 3 baris berlabel 0,1,2) | Ujung kanan tidak ikut, seperti list Python |
| Contoh | `df.loc[20241320004, "Nama"]` | `df.iloc[0, 1]` |

`.loc` dipakai saat index bermakna (misalnya NIM sebagai index) atau saat
memilih kolom berdasarkan nama. `.iloc` dipakai saat yang diketahui hanya
posisinya, misalnya mengambil 10 baris pertama hasil sortir.

Risiko salah pakai: setelah DataFrame difilter, label index tidak lagi
berurutan 0,1,2,... sehingga `df.loc[0]` bisa error (label 0 sudah terbuang)
atau mengambil baris yang salah, sedangkan `df.iloc[0]` selalu baris pertama
yang tampil. Sebaliknya memakai `.iloc` dengan label NIM akan error karena
posisinya tidak sebesar itu.

## 4. Pola split-apply-combine pada GroupBy Pandas

Operasi GroupBy bekerja dalam tiga tahap:

1. **Split** — data dipecah menjadi grup-grup berdasarkan nilai kolom kunci.
2. **Apply** — fungsi agregasi/transformasi diterapkan ke tiap grup.
3. **Combine** — hasil tiap grup digabung kembali menjadi satu DataFrame.

Ini persis klausa `GROUP BY` dalam SQL:

```sql
SELECT Departemen, AVG(Gaji) AS rata_gaji
FROM karyawan
GROUP BY Departemen;
```

Ekuivalennya di Pandas:

```python
hasil = df.groupby("Departemen")["Gaji"].mean()
# Departemen
# IT          9500000.0
# Keuangan    8200000.0
# SDM         7500000.0
```

Bedanya, `apply` di Pandas lebih fleksibel daripada SQL: selain agregasi
(`mean`, `sum`, `count`), ia bisa mentransformasi (mis. mengisi nilai kosong
dengan rata-rata grupnya) atau memfilter grup utuh (mis. hanya departemen
dengan lebih dari 5 karyawan).

## 5. Empat tipe join pada `pd.merge()`

| Tipe | Baris yang dipertahankan | Kapan dipakai (konteks SI) |
|---|---|---|
| `inner` | Hanya kunci yang ada di **kedua** tabel | Laporan nilai mahasiswa yang pasti punya data nilai; baris tak lengkap dibuang |
| `left` | Semua baris tabel kiri, kanan yang cocok | Daftar semua mahasiswa + nilai jika ada; mahasiswa tanpa nilai tetap tampil (NaN) |
| `right` | Semua baris tabel kanan, kiri yang cocok | Semua transaksi + data pelanggan jika terdaftar; transaksi tamu tetap tampil |
| `outer` | Semua baris dari kedua tabel | Rekonsiliasi dua sistem: cari data yang hanya ada di satu sisi (selisih migrasi) |

Pilihan join menentukan apakah data yang tidak berpasangan hilang diam-diam
(`inner`) atau tetap terlihat sebagai NaN untuk ditindaklanjuti (`left`,
`right`, `outer`). Untuk audit dan rekonsiliasi data operasional, `outer`
paling aman karena tidak ada baris yang hilang tanpa jejak.

## 6. Tiga strategi menangani missing values

| Strategi | Cara | Kapan dipakai |
|---|---|---|
| Deletion | Baris/kolom yang kosong dibuang (`dropna()`) | Data kosong sedikit (<5%) dan acak; membuangnya tidak mengubah kesimpulan |
| Imputation | Nilai kosong diisi tebakan: mean/median/modus, atau nilai grupnya | Data kosong cukup banyak tetapi polanya bisa ditebak; median untuk data miring (gaji), modus untuk kategori |
| Flagging | Tambah kolom penanda `is_missing`, nilai dibiarkan kosong/diisi 0 | Kekosongan itu sendiri bermakna: mis. kolom "tanggal lulus" kosong berarti mahasiswa belum lulus — informasi, bukan kesalahan |

Urutan pertimbangannya: pahami dulu *kenapa* data kosong. Kalau kosong karena
belum terjadi (flagging), jangan diisi angka karangan. Kalau kosong karena
gagal input dan jumlahnya kecil, deletion paling jujur. Imputation dipakai
kalau membuang baris akan menghilangkan terlalu banyak data, dengan catatan
hasil analisis sedikit bias ke nilai tengah.

## 7. Perbedaan Matplotlib dan Seaborn

| Aspek | Matplotlib | Seaborn |
|---|---|---|
| Level abstraksi | Rendah: atur figure, axes, garis, label satu per satu | Tinggi: satu fungsi jadi grafik statistik lengkap |
| Kemudahan | Fleksibel penuh, kode lebih panjang | Cepat untuk grafik umum, terintegrasi DataFrame |
| Jenis plot | Semua jenis dasar (line, bar, scatter, hist, pie) | Plot statistik: box, violin, heatmap, pairplot, distribusi |
| Tampilan bawaan | Polos, perlu styling manual | Tema dan palet warna rapi secara default |

Seaborn dibangun di atas Matplotlib, jadi keduanya dipakai bersama: buat
grafik statistiknya dengan Seaborn, lalu poles detailnya (judul, anotasi,
subplot) dengan Matplotlib. Gunakan Matplotlib murni untuk grafik kustom
yang tidak ada padanannya di Seaborn (mis. dashboard 2x2 dengan anotasi
khusus), dan Seaborn untuk eksplorasi data tabular yang cepat.

## 8. Perbedaan box plot dan violin plot

Box plot merangkum distribusi menjadi lima angka: nilai minimum, kuartil 1
(Q1), median, kuartil 3 (Q3), dan maksimum, plus titik outlier. Bentuknya
kotak dengan garis median dan "kumis" (whisker).

Violin plot menampilkan ringkasan yang sama **ditambah** kurva kepadatan
(KDE) yang dicerminkan di kedua sisi, sehingga bentuk distribusinya terlihat:
di mana data menumpuk, apakah ada dua puncak (bimodal), dan seberapa miring
distribusinya.

Violin plot lebih informatif ketika bentuk distribusi penting. Contoh: nilai
ujian dua kelas sama-sama bermedian 75 dan IQR sama — box plotnya terlihat
identik. Padahal kelas A nilainya menumpuk di tengah, sedangkan kelas B
terbelah dua kelompok (banyak nilai 55 dan banyak nilai 95). Perbedaan itu
hanya terlihat di violin plot, dan penting untuk keputusan pengajaran.

## 9. Kegunaan heatmap korelasi dalam EDA

Heatmap korelasi menampilkan matriks korelasi antar variabel numerik sebagai
kotak-kotak berwarna, sehingga hubungan antar banyak variabel bisa dibaca
sekali pandang pada tahap eksplorasi data (EDA).

Interpretasi nilai korelasi (Pearson, -1 sampai 1):

- **Positif** (mendekati 1): dua variabel naik bersama. Contoh: jam belajar
  dan nilai ujian berkorelasi 0,8.
- **Negatif** (mendekati -1): satu naik, yang lain turun. Contoh: jumlah
  ketidakhadiran dan IPK berkorelasi -0,6.
- **Nol** (mendekati 0): tidak ada hubungan linear. Contoh: tinggi badan dan
  nilai ujian.

Contoh insight: pada data operasional SI, heatmap menunjukkan `total_nilai`
transaksi berkorelasi 0,95 dengan `jumlah_transaksi` tetapi hanya 0,1 dengan
`jumlah_karyawan_shift` — artinya pendapatan digerakkan volume transaksi,
bukan jumlah karyawan, sehingga menambah shift tidak otomatis menaikkan
pendapatan. Korelasi bukan sebab-akibat, tetapi heatmap menunjukkan variabel
mana yang layak diselidiki lebih dalam dan mana yang redundan (korelasi
sangat tinggi antar prediktor = multikolinearitas).

## 10. Tahapan pipeline pengolahan data end-to-end

| Tahap | Kegiatan | Library |
|---|---|---|
| 1. Akuisisi | Baca CSV/JSON/database | Pandas (`read_csv`), `csv`/`json` |
| 2. Pembersihan | Missing values, duplikat, tipe data, outlier | Pandas |
| 3. Transformasi | Filtering, grouping, merge, fitur baru | Pandas, NumPy |
| 4. Analisis | Statistik deskriptif, korelasi, agregasi | NumPy, Pandas |
| 5. Visualisasi | Grafik tren, distribusi, perbandingan | Matplotlib, Seaborn |
| 6. Pelaporan | Simpan grafik + ringkasan teks/CSV | Matplotlib (`savefig`), Pandas (`to_csv`) |

Contoh konkret analisis data operasional SI: data transaksi harian dibaca
dari CSV (Pandas), baris duplikat dan nilai kosong dibersihkan (Pandas),
total pendapatan diagregasi per bulan dan per kategori produk
(`groupby` Pandas, perhitungan NumPy), tren dan perbandingannya divisualkan
sebagai dashboard (Matplotlib/Seaborn), lalu grafik dan ringkasan insight
disimpan sebagai laporan untuk manajemen. Pipeline yang rapi membuat proses
ini bisa diulang setiap bulan hanya dengan mengganti file datanya.
