# Proyeksi Indeks Harga Kebutuhan Enam Kota dengan Model VAR

**Draf laporan skripsi** — bukan artikel jurnal terbitan.

## Abstrak

Penelitian ini meramal indeks harga kebutuhan (IHK) enam kota Indonesia —
Cilacap, Purwokerto, Kudus, Kota Surakarta, Kota Semarang, dan Kota Tegal —
memakai model vector autoregression (VAR) pada perubahan inflasi bulanan. Data
memuat 146 bulan, Januari 2014–Februari 2026. Level IHK dibentuk dengan basis
Januari 2014 = 100 melalui kompounding persentase perubahan bulanan. Model VAR
dipilih pada data latih Januari 2014–Desember 2022 dengan kriteria BIC dan
batas minimum ordo satu; ordo terpilih adalah satu. Evaluasi out-of-sample
memakai 12 bulan Januari–Desember 2023. VAR(1) menghasilkan MAE 0,6862, RMSE
0,8560, MAPE 0,4894%, dan $R^2$ 0,8540 pada level IHK, sedangkan pembanding
naive yang mengulang perubahan terakhir menghasilkan MAE 2,3429, RMSE 2,8728,
dan $R^2$ -0,6449. Skor keahlian VAR terhadap naive adalah 0,7020. Model
dilatih ulang pada seluruh data dan meramal Maret 2026–Februari 2027; ramalan
ini belum dievaluasi. Penelitian ini menyimpulkan bahwa VAR(1) lebih baik
daripada naive pada uji 2023, tetapi hasilnya bukan dasar keputusan tunggal
karena keterbatasan data, spesifikasi, dan ketidakpastian ordo.

**Kata kunci:** indeks harga kebutuhan, varians autoregression, inflasi,
peramalan, time series

## 1. Pendahuluan

### 1.1 Latar belakang

IHK mencerminkan perubahan harga barang dan jasa yang dikonsumsi rumah tangga.
Perubahan IHK bulanan berkontribusi pada inflasi dan menjadi bagian dari
analisis kebijakan moneter. Enam kota dalam penelitian ini memiliki pola
harga yang saling berhubungan melalui komoditas, upah, dan faktor nasional.
Model univariate per kota dapat mengabaikan keterkorelasi antarkota. VAR
merupakan model multivariate yang dirancang untuk seri time series yang saling
memengaruhi secara temporal.

### 1.2 Rumusan masalah

1. Bagaimana level IHK dibentuk dari persentase perubahan bulanan dengan basis
   Januari 2014 = 100?
2. Ordo VAR berapa yang sesuai dengan data latih menurut kriteria informasi?
3. Seberapa baik VAR memprediksi level IHK pada 12 bulan uji dibandingkan
   pembanding naive?
4. Bagaimana ramalan 12 bulan setelah Februari 2026?

### 1.3 Tujuan dan kontribusi

Tujuan penelitian ini adalah membangun level IHK, memilih ordo VAR pada data
latih, mengevaluasi model pada data uji, dan menyajikan ramalan prognostik.
Kontribusi metodologis adalah pemisahan yang tegas antara latih, uji, dan
ramalan akhir, serta penggunaan pembanding naive dan tabel per kota. Kontribusi
praktis adalah pipeline reproducible yang dapat dijalankan ulang.

### 1.4 Batasan

Data adalah perubahan bulanan, bukan level IHK resmi. Model linear, tanpa
variabel eksternal, dan tanpa struktur sempit. Uji menggunakan satu split 12
bulan. Penelitian ini tidak mengklaim kausalitas.

## 2. Landasan teori

### 2.1 Indeks harga kebutuhan

Untuk bulan $t$ dan kota $i$, perubahan bulanan $r_{t,i}$ dalam persen menghasilkan
level:

$$
I_{t,i}=I_{t-1,i}\left(1+\frac{r_{t,i}}{100}\right),
\qquad I_{2014-01,i}=100.
$$

Periode basis tidak dikompounding ulang. Kompounding ini asumsikan bahwa
$r_{t,i}$ memang persentase perubahan bulan-ke-bulan.

### 2.2 Vector autoregression

Model VAR(p) untuk matriks perubahan $r_t$ berdimensi enam:

$$
r_t=c+A_1r_{t-1}+\cdots+A_pr_{t-p}+\varepsilon_t,
$$

dengan $\varepsilon_t$ vektor error. Model mengasumsikan stasioneritas, linearitas,
dan stabilitas. Uji ADF dan pemeriksaan residual digunakan sebagai diagnostik,
bukan pengganti asumsi teoretis.

### 2.3 Seleksi ordo dan kriteria informasi

Ordo dipilih dengan kriteria AIC, BIC, FPE, dan HQIC. BIC lebih kuat
menghukum kompleksitas. Karena VAR(0) bukan model autoregresi multivariat,
ordo minimum diambil satu. Batas lag praktis ditentukan oleh jumlah observasi
dan jumlah variabel.

### 2.4 Metrik evaluasi

MAE, RMSE, MSE, MAPE, $R^2$, dan bias rata-rata dihitung pada level IHK dan
perubahan. Skor keahlian dibandingkan dengan naive:

$$
\text{Skill}=1-\frac{\text{RMSE}_{\text{VAR}}}{\text{RMSE}_{\text{Naive}}}.
$$

MAPE pada perubahan bulanan tidak selalu bermakna karena nilai nol/sangat
kecil membuat pembagian besar; laporan utama memakai level IHK.

## 3. Metodologi

### 3.1 Data dan preprocessing

Data 146 bulan enam kota, tanpa nilai hilang, diambil dari workbook
`df_flipped.xlsx` dan dibuat menjadi `inflation_changes.csv`. Level IHK dibangun
dengan `build_ihk`; data dibagi menjadi latih (108 bulan) dan uji (12 bulan).
Data uji tidak dipakai memilih ordo atau menyesuaikan model.

### 3.2 Model dan peramalan

VAR(1) dilatih pada perubahan bulanan. Ramalan 12 bulan dihitung secara
berurutan, lalu dikompounding menjadi level IHK. Naive mengulang perubahan
terakhir bulan Desember 2022. Model final dipasang ulang pada seluruh data
Februari 2026 untuk meramal Maret 2026–Februari 2027.

### 3.3 Evaluasi dan reproduksi

Metrik dihitung per kota dan keseluruhan. Uji unit mencakup pemuatan data,
pembentukan IHK, pembagian data, seleksi ordo, konversi level, metrik, dan
pipeline end-to-end. Notebook bersih dan skrip menghasilkan tabel/figur yang
sama. Perangkat lunak yang dipakai antara lain Python 3.14, pandas, NumPy,
statsmodels, matplotlib, pytest, dan Ruff.

## 4. Hasil

### 4.1 Gambaran data dan pemeriksaan awal

Data memuat 146 observasi, enam kota, tanpa missing. Level IHK naik dari 100
pada Januari 2014 ke kisaran 145–152 pada Februari 2026, tergantung kota.
Uji ADF pada level dan perubahan disediakan di notebook; hasilnya digunakan
untuk menjelaskan alasan model dioperasikan pada perubahan.

### 4.2 Seleksi ordo

Tabel AIC/BIC/FPE/HQIC diuji sampai lag 9. Ketiga kriteria utama berpuncat pada
ordo 0. Karena VAR(0) bukan model autoregresi multivariat, ordo minimum 1
digunakan; ordo terpilih adalah 1. Tabel lengkap ada di
`results/tables/order_selection.txt`.

### 4.3 Evaluasi 2023

| Model | MAE | RMSE | MAPE | $R^2$ | Skill vs naive |
|---|---:|---:|---:|---:|---:|
| VAR(1) | 0,6862 | 0,8560 | 0,4894% | 0,8540 | 0,7020 |
| Naive | 2,3429 | 2,8728 | 1,6672% | -0,6449 | — |

Per kota, Kota Surakarta paling rendah error (MAE 0,3787), Cilacap paling tinggi
(0,9526). Semua kota memiliki skill positif; Kudus terendah (0,5183). Bias
rata-rata VAR +0,6675 menunjukkan overprediction keseluruhan.

Metrik perubahan bulanan: VAR MAE 0,1298 dan RMSE 0,1582; naive MAE 0,2642 dan
RMSE 0,3070. MAPE perubahan sangat besar karena nilai nol/sangat kecil, sehingga
tidak menjadi metrik utama.

### 4.4 Sensitivitas ordo

| Ordo | MAE VAR | RMSE VAR | Skill vs naive |
|---:|---:|---:|---:|
| 1 | 0,6862 | 0,8560 | 0,7020 |
| 2 | 0,6543 | 0,8187 | 0,7150 |
| 3 | 0,5787 | 0,7459 | 0,7403 |
| 6 | 0,4605 | 0,5444 | 0,8105 |

Ordo 6 lebih baik pada 2023, tetapi tidak dipilih karena BIC pada data latih
memilih 0 dan batas minimum 1. Memilih ordo dari data uji akan mengubah proses
pemodelan menjadi pembocoran data.

### 4.5 Ramalan akhir

Model VAR(1) dilatih ulang pada seluruh data. Ramalan Maret 2026–Februari 2027
ditampilkan di `results/tables/forecast_terakhir.csv`. Nilai 2026-03 dan
2027-02: Cilacap 151,488→156,420; Purwokerto 148,053→152,618; Kudus
148,944→153,610; Surakarta 148,162→152,740; Semarang 145,357→149,615; Tegal
152,703→157,780. Ini ramalan, bukan evaluasi.

## 5. Pembahasan

VAR(1) mengalahkan naive secara besar pada level IHK, dengan skill 0,7020. Ini
konsisten dengan memori temporal dan keterkorelasi antarkota. Namun, beberapa
catatan penting:

1. Bias positif menunjukkan overprediction rata-rata; error terkecil tidak
   berarti model terbaik untuk semua kota.
2. Sensitivitas ordo menunjukkan ordo 6 lebih baik pada 2023, tetapi ini bukan
   bukti generalisasi. Ketidakpastian ordo nyata.
3. Satu split uji belum mengindentifikasi varians kinerja; diperlukan
   rolling-origin dan interval kredibilitas.
4. Model tidak memasukkan musiman, variabel eksternal, atau struktur sempit.
5. Notebook asli melatih VAR pada data yang memuat uji, memakai ramalan 7
   langkah untuk uji 12 langkah, dan menghardcode ordo 1. Perbaikan ini penting
   agar metrik tidak dipengaruhi kebocoran data atau ukuran sampel yang tidak
   sebanding.

## 6. Keterbatasan dan pengembangan selanjutnya

Keterbatasan: definisi data, asumsi linear/stasioner, satu split uji, ketidakpastian
ordo, dan tidak ada interval kredibilitas. Pengembangan: rolling-origin evaluation,
bootstrap residual, uji residual dan stabilitas, variabel eksternal, perbandingan
dengan model univariate/state-space, dan validasi terhadap publikasi resmi BPS.

## 7. Kesimpulan

VAR(1) pada perubahan inflasi menghasilkan proyeksi level IHK yang lebih baik
daripada naive pada uji 2023, dengan skill 0,7020. Model ini layak sebagai
baseline prognosticasi, tetapi memerlukan validasi lanjutan sebelum digunakan
untuk keputusan. Ramalan 2026–2027 adalah output model, bukan bukti kinerja
out-of-sample.

## Daftar pustaka

1. Sims, C. A. (1980). Macroeconomics and reality. *Econometrica*, 48(1), 1–48.
2. Lütkepohl, H. (2005). *New Introduction to Multiple Time Series Analysis*.
   Springer.
3. Hamilton, J. D. (1994). *Time Series Analysis*. Princeton University Press.
4. Enders, W. (2015). *Applied Econometric Time Series* (4th ed.). Wiley.
5. Seabold, S., & Perktold, J. (2010). Statsmodels: Econometric and statistical
   modeling with Python. *Proceedings of the 9th Python in Science Conference*,
   92–96.
