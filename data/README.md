# Data: perubahan inflasi bulanan enam kota

## File

- `inflation_changes.csv` — 146 baris bulanan, Januari 2014–Februari 2026,
  dengan kolom `datetime` dan enam kota.
- `df_flipped.xlsx` — berkas kerja dari data IHK yang dikumpulkan dari website
  BPS Jawa Tengah, dipertahankan untuk audit.

## Isi

Setiap sel adalah persentase perubahan bulan terhadap bulan sebelumnya
(month-on-month), bukan level indeks. Contoh: `0.79` berarti kenaikan 0,79%
tersebut bulan.

Kota: Cilacap, Purwokerto, Kudus, Kota Surakarta, Kota Semarang, dan Kota
Tegal. Data tidak memiliki nilai hilang.

## Pembuatan indeks

Indeks IHK dibangun dengan basis Januari 2014 = 100. Periode pertama dianggap
basis; untuk bulan berikutnya:

`I_t = I_{t-1} * (1 + r_t / 100)`

dengan `r_t` persentase perubahan bulan `t`. Perubahan Januari 2014 tidak
dikompounding ulang karena itu periode basis.

## Sumber

Data IHK dikumpulkan dari website BPS Jawa Tengah. `df_flipped.xlsx` adalah
workbook kerja yang dipertahankan untuk audit. Berkas CSV dibuat dari workbook
tersebut dengan menambahkan kolom `datetime` berulang tanggal awal bulan
sejak 2014-01-01.

## Lisensi

Sumber data adalah unggahan publik; lisensi eksplisit tidak tercantum.
Pengguna perlu memverifikasi kelayakan lisensi sebelum redistribusi. Berkas
kecil (sekitar 6 KB untuk CSV) dan disertakan untuk reproduksi.
