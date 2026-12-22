# Proyeksi IHK enam kota dengan model VAR

Proyek ini meramalkan Indeks Harga Kebutuhan (IHK) Cilacap, Purwokerto, Kudus,
Kota Surakarta, Kota Semarang, dan Kota Tegal dari perubahan inflasi bulanan.
Data kerja berisi 146 bulan, Januari 2014–Februari 2026. Nilai dalam data adalah
persentase perubahan bulan-ke-bulan; level IHK dibangun lagi dengan basis
Januari 2014 = 100.

Ini bagian dari laporan skripsi, bukan artikel jurnal yang terbitan. Hasil utama
adalah evaluasi out-of-sample 12 bulan (2023) dan ramalan 12 bulan setelah data
terakhir (Maret 2026–Februari 2027). Ramalan tidak dievaluasi dan tidak
disertai interval kredibilitas.

## Hasil uji 2023

| Model | MAE | RMSE | MAPE | R² | Skill vs naive |
|---|---:|---:|---:|---:|---:|
| VAR(1) | 0,6862 | 0,8560 | 0,4894% | 0,8540 | 0,7020 |
| Naive | 2,3429 | 2,8728 | 1,6672% | -0,6449 | — |

Skill dihitung sebagai `1 - RMSE_VAR / RMSE_naive`, bukan dari MAE. Nilai
0,7020 berarti RMSE VAR sekitar 70,2% lebih rendah daripada naive.

Ordo VAR terpilih adalah 1. Kriteria informasi pada data latih memilih ordo 0,
karena itu dipakai batas minimum 1. Pada data uji, ordo 6 memiliki RMSE
0,5444, lebih rendah dari ordo 1 (0,8560), tetapi ordo tidak dipilih dengan
melihat data uji. Tabel sensitivitas ada di
`results/tables/sensitivity_order.csv`.

Per kota:

| Kota | MAE VAR | RMSE VAR | MAE naive | RMSE naive | Skill |
|---|---:|---:|---:|---:|---:|
| Cilacap | 0,9526 | 1,1708 | 3,3389 | 3,9275 | 0,7019 |
| Purwokerto | 0,8929 | 1,0557 | 2,4646 | 2,8830 | 0,6338 |
| Kudus | 0,6871 | 0,8138 | 1,4285 | 1,6895 | 0,5183 |
| Kota Surakarta | 0,3787 | 0,4687 | 1,7004 | 2,0293 | 0,7690 |
| Kota Semarang | 0,6746 | 0,7628 | 2,0549 | 2,3548 | 0,6761 |
| Kota Tegal | 0,5313 | 0,6684 | 3,0702 | 3,6417 | 0,8164 |

Bias rata-rata VAR +0,6675, sehingga model cenderung melebih-lebihkan level
secara keseluruhan. MAPE perubahan dilaporkan di
`results/tables/metrik_holdout.csv`, tetapi nilainya sangat besar karena banyak
pembagi nol atau sangat kecil; metrik level jadi acuan utama.

Ramalan Maret 2026–Februari 2027 dibuat dengan model VAR(1) yang dilatih ulang
pada seluruh data. Nilai awal dan akhir per kota:

| Kota | 2026-03 | 2027-02 |
|---|---:|---:|
| Cilacap | 151,488 | 156,420 |
| Purwokerto | 148,053 | 152,618 |
| Kudus | 148,944 | 153,610 |
| Kota Surakarta | 148,162 | 152,740 |
| Kota Semarang | 145,357 | 149,615 |
| Kota Tegal | 152,703 | 157,780 |

Seluruh 12 bulan ada di `results/tables/forecast_terakhir.csv`. Ini ramalan,
bukan hasil evaluasi.

## Cara menjalankan

Prasyarat: Python 3.10+ dan Git. Dari root proyek:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

Evaluasi dan ramalan:

```bash
python scripts/run_experiment.py --data data/raw/inflation_changes.csv --output results
```

Uji dan linter:

```bash
pytest -q
ruff check .
```

Atau lewat Makefile:

```bash
make install
make run
make test
```

Notebook bersih ada di `notebooks/cleaned/01_proyeksi_ihk_var.ipynb`. Jalankan
dari root proyek dan eksekusi seluruh sel; notebook memuat package yang sama,
bukan implementasi terpisah. `notebooks/original/OLAH_DATA_PKL_asis.ipynb`
ditahan apa adanya.

Hasil ulang deterministik dengan data dan konfigurasi tetap. Lihat
`docs/verifikasi.md` untuk perintah dan keluaran verifikasi akhir.

## Data

- `data/raw/inflation_changes.csv`: 146 baris bulanan, enam kolom kota, tanpa
  nilai hilang. Sel berisi persentase perubahan bulan-ke-bulan; misalnya `0.79`
 berarti kenaikan 0,79% pada bulan tersebut.
- `data/raw/df_flipped.xlsx`: workbook sumber dari notebook asli.
- Sumber asli adalah unggahan Google Sheets yang dirujuk notebook asli. Verifikasi
  dulu apakah nilai tersebut IHK, inflasi rata-rata rumah tangga, atau besaran
  lain sebelum dipakai dalam laporan formal, serta periksa ketentuan lisensinya.
- `data/README.md` berisi rincian pembuatan indeks dan catatan lisensi.

Data perubahan bulanan ini bukan level IHK resmi. Level yang ada di hasil
adalah hasil rekonstruksi dengan basis Januari 2014 = 100.

## Cara kerja

1. **Bangun level IHK.** Untuk bulan `t` dan kota `i`:
   `I_t = I_(t-1) * (1 + r_t/100)`, dengan `I_2014-01 = 100`. Implementasi:
   `src/inflation_var/preprocessing.py` (`build_ihk`).
2. **Latih VAR.** Model `r_t = c + A1*r_(t-1) + ... + Ap*r_(t-p) + eps_t`
   dilatih pada data latih saja. Ramalan berlapis 12 bulan dihitung dari nilai
   akhir latih, lalu dikompounding menjadi level.
3. **Pilih ordo.** `select_lag_order` memakai `statsmodels` dengan batas lag
   maksimum 9 dan BIC sebagai aturan utama. Jika hasil di bawah 1, dipakai 1.
   Tabel lengkap di `results/tables/order_selection.txt`.
4. **Evaluasi.** Latih Januari 2014–Desember 2022 (108 bulan); uji Januari–
   Desember 2023 (12 bulan x 6 kota = 72 observasi). Metrik: MAE, RMSE, MSE,
   MAPE, R², bias rata-rata, dan skill terhadap naive. Naive mengulang perubahan
   bulan Desember 2022.
5. **Ramalan.** Model VAR(1) dilatih ulang pada seluruh data sampai Februari
   2026, lalu meramal 12 bulan. Ini bagian prognosticasi, bukan evaluasi.

Detail metodologi dan asumsi ada di `docs/metodologi.md`; laporan ilmiah di
`docs/laporan-ilmiah.md`; artikel Medium di `publications/medium-article.md`.

## Struktur

```text
olah-data-inflasi-var/
├── src/inflation_var/
│   ├── config.py
│   ├── data.py
│   ├── preprocessing.py
│   ├── models.py
│   ├── evaluation.py
│   ├── visualization.py
│   └── pipeline.py
├── notebooks/
│   ├── original/OLAH_DATA_PKL_asis.ipynb
│   └── cleaned/01_proyeksi_ihk_var.ipynb
├── scripts/run_experiment.py
├── tests/
├── data/raw/
├── results/tables/
├── results/figures/
├── docs/
└── publications/
```

## Uji dan verifikasi

- `pytest -q`: 18 tes pass.
- `ruff check .`: semua check lulus.
- Entry point dijalankan ulang; hasil metrik tetap sama dan tidak ada perubahan
  file hasil yang tak terduga.
- Metrik out-of-sample direkomputasi ulang dari `forecasts_holdout.csv` (72
  baris) dengan Python stdlib, tanpa memanggil fungsi metrik proyek. Hasilnya
  sama persis dengan `results/tables/metrik_summary.csv`.
- Bukti perhitungan `CALC-011` mencatat rekomputasi tersebut.

## Keterbatasan

1. Data adalah perubahan bulanan, bukan level IHK resmi; definisi dan lisensi
   sumber perlu diverifikasi.
2. Model VAR linear tanpa variabel eksternal atau musiman. Asumsi stasioneritas
   dan homoskedastisitas belum diuji secara mendalam.
3. Hanya satu split uji 12 bulan; tidak ada rolling-origin atau interval
   kredibilitas.
4. Ordo 1 dipilih dengan BIC, tetapi kriteria memilih 0 dan ordo 6 lebih baik
   pada data uji; ketidakpastian ordo nyata.
5. Model tidak mendukung klaim kausal dan bukan instrumen keputusan tanpa
   validasi lanjutan.

## Catatan notebook asli

Notebook asli melatih VAR pada seluruh seri scaled yang memuat data uji,
memakai ramalan 7 langkah untuk uji 12 langkah, dan menulis ordo 1 secara
langsung. Ia juga membuat ramalan berulang dari data terakhir tanpa evaluasi
out-of-sample.
Perbaikan di repositori ini: fit pada data latih, uji 12 langkah yang sebanding,
seleksi ordo dengan kriteria informasi, pembanding naive, dan pelaporan per kota.

## Lisensi dan sitasi

Lisensi MIT (lihat `LICENSE`). Jika memakai proyek ini, sitasi:

```
roomforsaa. (2026). olah-data-inflasi-var: Proyeksi IHK enam kota dengan VAR.
GitHub repository. https://github.com/roomforsaa/olah-data-inflasi-var
```

Data dan kekayaan intelektual sumber data tetap tunduk pada ketentuan
sumbernya.
