# Proyeksi Indeks Harga Kebutuhan Enam Kota dengan Model VAR

Repositori ini memproyeksikan indeks harga kebutuhan (IHK) enam kota Indonesia —
Cilacap, Purwokerto, Kudus, Kota Surakarta, Kota Semarang, dan Kota Tegal —
menggunakan model VAR (*vector autoregression*) pada perubahan inflasi bulanan.
Data memakai 146 bulan, Januari 2014–Februari 2026. Variabel analisis adalah
persentase perubahan bulanan, bukan level indeks; level IHK dibentuk dengan
basis Januari 2014 = 100.

Proyek ini adalah basis laporan skripsi, bukan artikel jurnal yang telah
terbitan. Hasil utama adalah evaluasi out-of-sample 12 bulan (2023) dan ramalan
12 bulan setelah data terakhir (Maret 2026–Februari 2027).

## Ringkasan hasil

Pada uji 2023, model VAR(1) mencapai MAE 0,6862, RMSE 0,8560, MAPE 0,4894%,
dan $R^2$ 0,8540 pada level IHK. Pembanding naive yang mengulang perubahan
terakhir memiliki MAE 2,3429, RMSE 2,8728, dan $R^2$ -0,6449. Skor keahlian
VAR terhadap naive adalah 0,7020, artinya RMSE VAR lebih rendah sekitar 70,2%
daripada naive.

Ordo VAR terpilih adalah 1. Tabel seleksi ordo (AIC, BIC, FPE, HQIC) berpuncat
pada ordo 0 dengan batas lag maksimum 9; karena VAR(0) bukan model autoregresi
multivariat, dipakai batas minimum 1. Sensitivitas pada data uji menunjukkan
ordo 6 lebih rendah RMSE (0,5444) daripada ordo 1 (0,8560), tetapi ordo tidak
dipilih berdasarkan data uji. Tabel sensitivitas bersifat eksploratif.

Ramalan Maret 2026–Februari 2027 adalah hasil model yang dilatih ulang pada
seluruh data. Ramalan ini belum dievaluasi dan tidak disertai interval
kredibilitas.

## Latar belakang dan rumusan masalah

IHK merupakan indikator umum harga yang dibeli dan dikonsumsi rumah tangga.
Perubahan IHK bulanan berkontribusi pada inflasi dan kebijakan moneter. Enam
kota memiliki pola yang saling terkait melalui pergerakan harga komoditas,
upah, dan faktor nasional, sehingga model univariate per kota mungkin mengabaikan
keterkorelasi antarkota. VAR dirancang untuk memodelkan seri multivariate
yang saling memengaruhi secara temporal.

Pertanyaan penelitian:

1. Bagaimana membangun level IHK dari perubahan bulanan dengan basis Januari
   2014 = 100?
2. Ordo VAR berapa yang sesuai dengan data latih menurut kriteria informasi,
   dan bagaimana kinerjanya pada uji 12 bulan berikutnya?
3. Seberapa baik VAR dibandingkan pembanding naive pada level IHK?
4. Apa ramalan 12 bulan setelah Februari 2026?

Batasan: data adalah perubahan bulanan, bukan level IHK resmi; model linear dan
tanpa variabel eksternal; satu split uji; tidak ada interval kredibilitas.

## Tujuan

1. Membangun level IHK enam kota dari perubahan bulanan dengan kompounding
   yang konsisten.
2. Memilih ordo VAR pada data latih menggunakan BIC dan membatasi ordo minimum
   pada 1.
3. Melatih VAR, meramal 12 bulan, dan mengevaluasi dengan MAE, RMSE, MSE, MAPE,
   $R^2$, bias, dan skor keahlian terhadap naive.
4. Menyajikan ramalan 12 bulan setelah data terakhir sebagai dokumen
   prognosticasi, bukan klaim kinerja out-of-sample.

## Dataset dan sumber data

- 146 baris bulanan, Januari 2014–Februari 2026.
- Enam kolom kota, semua berupa angka, tanpa nilai hilang.
- Isi sel adalah persentase perubahan bulan-ke-bulan (mis. `0.79` berarti
  kenaikan 0,79% bulan tersebut).
- Berkas: `data/raw/inflation_changes.csv` (data kerja) dan
  `data/raw/df_flipped.xlsx` (workbook sumber dari notebook asli).
- Sumber asli adalah unggahan Google Sheets yang dirujuk notebook asli.
  Pengguna perlu memverifikasi apakah nilai merupakan inflasi rata-rata rumah
  tangga, IHK, atau besaran lain sebelum dipakai dalam laporan formal.

Lihat `data/README.md` untuk rincian pembuatan indeks dan catatan lisensi.

## Metodologi

### 1. Pembentukan level IHK

Untuk bulan $t$ dan kota $i$:

$$
I_{t,i}=I_{t-1,i}\left(1+\frac{r_{t,i}}{100}\right),
\qquad I_{2014-01,i}=100.
$$

Periode basis tidak dikompounding ulang. Implementasi ada di
`src/inflation_var/preprocessing.py` (`build_ihk`).

### 2. Model VAR

Untuk matriks perubahan $r_t$ berdimensi enam:

$$
r_t=c+A_1r_{t-1}+\cdots+A_pr_{t-p}+\varepsilon_t.
$$

Model dilatih pada data latih saja. Ramalan berlapis 12 bulan dihitung dari
nilai akhir latih, lalu dikompounding menjadi level IHK. Pembanding naive
mengulang perubahan terakhir bulan Desember 2022.

### 3. Seleksi ordo

`select_lag_order` memakai `statsmodels.tsa.api.VAR.select_order` dengan batas
lag maksimum 9 (108 observasi dibagi dua kali jumlah variabel enam). Kriteria
BIC menjadi aturan utama; jika kriteria memilih ordo di bawah 1, dipakai 1.
Tabel lengkap tersimpan di `results/tables/order_selection.txt`.

### 4. Evaluasi

- Latih: Januari 2014–Desember 2022 (108 bulan).
- Uji: Januari–Desember 2023 (12 bulan).
- Metrik level IHK: MAE, RMSE, MSE, MAPE, $R^2$, bias rata-rata.
- Metrik perubahan: MAE, RMSE, dan MAPE (MAPE perubahan dilaporkan tetapi
  tidak menjadi metrik utama karena banyak nilai nol/sangat kecil).
- Skor keahlian: $1-\mathrm{RMSE_{VAR}}/\mathrm{RMSE_{Naive}}$.

Evaluasi memakai data uji yang tidak dipakai untuk memilih ordo atau
menyesuaikan model.

## Landasan matematis

Bentuk umum VAR(p) dan kompounding sudah diberikan pada metodologi. Asumsi
utama: perubahan stasioner, galat terkuantil dan tidak berkorelasi terkait,
varians homoskedastik, serta dinamika linear dan stabil. Model tidak
mendukung klaim kausal. Uji ADF pada level dan perubahan disediakan di notebook
sebagai pemeriksaan awal, bukan pengganti teori stasioneritas.

## Struktur direktori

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

`notebooks/original/` dipertahankan apa adanya. Notebook bersih memuat package
yang sama, bukan implementasi ganda.

## Instalasi dan konfigurasi

Prasyarat: Python 3.10+ dan Git. Dari root proyek:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

Atau, jika dependensi sudah tersedia:

```bash
pip install -r requirements.txt
```

Konfigurasi default ada di `Config` pada `src/inflation_var/config.py`: jalur
data, `train_end = 2022-12-01`, horizon 12, `min_lags = 1`, `max_lags = 12`
(protokol memilih lag maksimum 9 berdasarkan ukuran data), dan aturan BIC.

## Cara menjalankan

Evaluasi dan ramalan:

```bash
python scripts/run_experiment.py --data data/raw/inflation_changes.csv --output results
```

Notebook bersih:

```text
notebooks/cleaned/01_proyeksi_ihk_var.ipynb
```

Jalankan dari root proyek, lalu eksekusi seluruh sel. Notebook memuat package
yang sama dan menghasilkan tabel/figur yang sama.

Uji:

```bash
pytest -q
```

Makefile:

```bash
make install
make run
make test
```

Hasil ulang dihasilkan secara deterministik dengan data dan seed tetap.

### Verifikasi akhir

Lihat `docs/verifikasi.md` untuk detail perintah dan keluaran. Ringkasnya:
`pytest -q` meloloskan 18 tes, `ruff check .` lulus, entry point
`scripts/run_experiment.py` dijalankan ulang, dan metrik out-of-sample
direkomputasi secara independen dari `forecasts_holdout.csv` dengan hasil yang
sama persis. Bukti perhitungan `CALC-011` mencatat rekomputasi tersebut.

## Hasil eksperimen

### 10.1 Uji 2023: level IHK

| Model | MAE | RMSE | MAPE | $R^2$ | Skill vs naive |
|---|---:|---:|---:|---:|---:|
| VAR(1) | 0,6862 | 0,8560 | 0,4894% | 0,8540 | 0,7020 |
| Naive | 2,3429 | 2,8728 | 1,6672% | -0,6449 | — |

Tabel per kota tersedia di `results/tables/metrik_per_kota.csv`. Ringkasnya:

| Kota | MAE VAR | RMSE VAR | MAE naive | RMSE naive | Skill |
|---|---:|---:|---:|---:|---:|
| Cilacap | 0,9526 | 1,1708 | 3,3389 | 3,9275 | 0,7019 |
| Purwokerto | 0,8929 | 1,0557 | 2,4646 | 2,8830 | 0,6338 |
| Kudus | 0,6871 | 0,8138 | 1,4285 | 1,6895 | 0,5183 |
| Kota Surakarta | 0,3787 | 0,4687 | 1,7004 | 2,0293 | 0,7690 |
| Kota Semarang | 0,6746 | 0,7628 | 2,0549 | 2,3548 | 0,6761 |
| Kota Tegal | 0,5313 | 0,6684 | 3,0702 | 3,6417 | 0,8164 |

Bias rata-rata VAR +0,6675, sehingga model cenderung melebih-lebihkan level
secara keseluruhan. MAPE perubahan (VAR 0,1298 MAE; 0,1582 RMSE; naive
0,2642/0,3070) dilaporkan di `results/tables/metrik_holdout.csv`, tetapi MAPE
perubahan sangat besar (ratusan persen) karena pembagi nol/sangat kecil; itu
alasan metrik level dipakai sebagai utama.

### 10.2 Sensitivitas ordo (uji 2023, eksploratif)

| Ordo | MAE VAR | RMSE VAR | Skill vs naive |
|---:|---:|---:|---:|
| 1 | 0,6862 | 0,8560 | 0,7020 |
| 2 | 0,6543 | 0,8187 | 0,7150 |
| 3 | 0,5787 | 0,7459 | 0,7403 |
| 6 | 0,4605 | 0,5444 | 0,8105 |

Ordo 6 memberikan error terkecil pada 2023, tetapi tidak dipilih karena BIC
pada data latih memilih 0 dan batas minimum 1. Memilih ordo berdasarkan data
uji akan mengizinkan informasi uji masuk ke pemilihan model.

### 10.3 Ramalan Maret 2026–Februari 2027

Model VAR(1) dilatih ulang pada seluruh data sampai Februari 2026. Ramalan
dimulai Maret 2026. Nilai awal dan akhir (per kota):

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

## Visualisasi

- `results/figures/01_ihk_levels.png` — level IHK 2014–2026.
- `results/figures/02_holdout_actual_vs_forecast.png` — aktual versus VAR dan
  naive pada 2023.
- `results/figures/03_forecast_terakhir.png` — 24 bulan riwayat dan ramalan
  12 bulan.
- `results/figures/04_sensitivity_order.png` — RMSE terhadap ordo.

## Pembahasan

VAR(1) mengalahkan naive secara besar pada level IHK, dengan skill 0,702. Ini
konsisten dengan a priori: perubahan IHK punya memori, dan memakai enam kota
secara bersama-sama menangkap keterkorelasi yang hilang pada model univariate.
Kota Surakarta dan Kota Tegal menunjukkan skill tertinggi; Kudus terendah
(0,5183), meski tetap positif.

Keterbatasan interpretasi: bias positif menunjukkan overprediction rata-rata;
error terkecil tidak berarti model terbaik untuk semua kota. Sensitivitas ordo
menunjukkan bahwa ordo 6 lebih baik pada 2023, tetapi itu tidak otomatis
generalisasi. Dengan satu split 12 bulan, varians estimasi kinerja belum
terkuantifikasi. Model juga tidak memasukkan musiman, variabel eksternal, atau
struktur perkiraan; hasilnya layak sebagai baseline, bukan instrumen keputusan
tunggal.

## Perbandingan dengan notebook asli

Notebook asli melatih VAR pada seluruh seri scaled yang memuat data uji,
memakai ramalan 7 langkah untuk uji 12 langkah, dan menghardcode ordo 1.
Notebook asli juga membuat ramalan looping 12 bulan dari data terakhir tanpa
evaluasi out-of-sample. Perbaikan pada repositori ini: fit pada data latih,
uji 12 langkah konsisten, seleksi ordo dengan kriteria informasi, pembanding
naive, dan pelaporan per kota. Perbaikan ini mencegah kinerja yang dibengkak
oleh kebocoran data atau pertumbuhan sampel yang tidak sebanding.

## Keterbatasan

1. Data perubahan bulanan, bukan level IHK resmi; validasi sumber dan definisi
   wajib dilakukan.
2. Asumsi stasioneritas linear dan homoskedastisitas belum diuji secara
   mendalam; ada kemungkinan heteroskedastisitas dan efek musiman.
3. Satu split uji; tidak ada rolling-origin atau interval kredibilitas.
4. Ordo 1 dipilih dengan BIC, tetapi AIC/BIC berpuncat pada 0 dan sensitivitas
   menunjukkan ordo 6 lebih baik pada 2023; ketidakpastian ordo nyata.
5. Model tidak mendukung klaim kausal dan tidak untuk keputusan tanpa validasi
   lanjutan.

## Pengembangan selanjutnya

- Rolling-origin evaluation dengan interval kredibilitas (bootstrap atau
  residual-based).
- Uji stasioneritas, autokorelasi residual, dan stabilitas koefisien.
- Memasukkan variabel eksternal (suku bunga, harga komoditas, musiman).
- Perbandingan dengan model univariate per kota dan model state-space.
- Validasi ulang terhadap publikasi resmi BPS dan dokumentasi definisi data.

## Referensi

1. Sims, C. A. (1980). Macroeconomics and reality. *Econometrica*, 48(1), 1–48.
2. Lütkepohl, H. (2005). *New Introduction to Multiple Time Series Analysis*.
   Springer.
3. Hamilton, J. D. (1994). *Time Series Analysis*. Princeton University Press.
4. Enders, W. (2015). *Applied Econometric Time Series* (4th ed.). Wiley.
5. Seabold, S., & Perktold, J. (2010). Statsmodels: Econometric and statistical
   modeling with Python. *Proceedings of the 9th Python in Science Conference*,
   92–96.

## Lisensi dan sitasi

Lisensi: MIT (lihat `LICENSE`). Jika memakai proyek ini, sitasi:

```
roomforsaa. (2026). olah-data-inflasi-var: Proyeksi IHK enam kota dengan VAR.
GitHub repository. https://github.com/roomforsaa/olah-data-inflasi-var
```

Data dan kekayaan intelektual sumber data tetap tunduk pada ketentuan
sumbernya.
