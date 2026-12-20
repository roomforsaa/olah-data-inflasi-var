# Metodologi: Proyeksi IHK Enam Kota dengan VAR

Dokumen ini menjelaskan prosedur analisis dalam repositori
`olah-data-inflasi-var`. Tujuannya agar setiap angka dalam laporan dapat
dilacak dari data, kode, dan tabel hasil.

## 1. Data dan variabel

### 1.1 Sumber dan cakupan

Data berupa 146 observasi bulanan Januari 2014–Februari 2026 untuk enam kota:
Cilacap, Purwokerto, Kudus, Kota Surakarta, Kota Semarang, dan Kota Tegal.
Setiap sel adalah persentase perubahan bulan-ke-bulan, bukan level indeks.
File kerja adalah `data/raw/inflation_changes.csv`; workbook sumber adalah
`data/raw/df_flipped.xlsx`.

Validasi dasar:

- indeks tanggal awal bulan, urut, tanpa duplikat;
- tidak ada nilai hilang;
- semua sel selain tanggal berupa angka;
- 146 baris dan enam kolom kota.

Jika definisi data berbeda dari asumsi di atas (misalnya nilai merupakan
level, bukan perubahan), seluruh prosedur kompounding dan tafsiran perlu
diulang setelah sumber diverifikasi.

### 1.2 Transformasi menjadi level IHK

Untuk kota $i$ dan bulan $t$:

$$
I_{t,i}=I_{t-1,i}\left(1+\frac{r_{t,i}}{100}\right),
\qquad I_{2014-01,i}=100.
$$

Periode Januari 2014 dianggap basis; perubahan periode pertama tidak
dikompounding ulang. Fungsi `build_ihk` mengimplementasikan rumus ini secara
berurutan.

### 1.3 Variabel model

Model VAR dioperasikan pada matriks perubahan $r_t$ berdimensi enam, bukan
level IHK. Alasannya, level umumnya memiliki akar unit dan tidak stasioner,
sedangkan perubahan biasanya lebih stasioner. Uji ADF disediakan sebagai
pemeriksaan awal, tetapi keputusan specifikasi tetap perlu didukung teori dan
diuji pada residual.

## 2. Model VAR

Model VAR(p) untuk $r_t$ ditulis:

$$
r_t=c+A_1r_{t-1}+\cdots+A_pr_{t-p}+\varepsilon_t,
$$

dengan $c\in\mathbb{R}^6$, $A_j\in\mathbb{R}^{6\times6}$, dan
$\varepsilon_t\sim(0,\Sigma)$. Empat asumsi dasar: (i) $r_t$ stasioner;
(ii) $\varepsilon_t$ tidak berkorelasi otomatis dan bervarians terdefinisi;
(iii) dinamika linear; (iv) model stabil (akar karakteristik di luar unit
lingkaran). `statsmodels` memberi pengecekan stabilitas saat fitting.

Estimasi dilakukan dengan ordinary least squares bersyarat-lag pada setiap
kota, atau ekuivalen dengan pemisahan sistem dalam kasus OLS. Tidak ada
kovariat eksternal atau struktur sempit dalam model
ini.

## 3. Seleksi ordo

Ordo dipilih pada data latih dengan `VAR.select_order(maxlags=...)`. Batas
praktis dihitung dari jumlah observasi dan jumlah variabel; pada data latih
108 bulan dan enam variabel, batas yang diuji adalah 9 lag. Kriteria AIC, BIC,
FPE, dan HQIC dihitung untuk ordo 0–9. Aturan utama adalah BIC. Jika kriteria
memilih ordo 0, dipakai `min_lags=1` karena VAR(0) bukan model autoregresi
multivariat.

Pada data ini, AIC, BIC, FPE, dan HQIC berpuncat pada ordo 0. Dengan batas
minimum 1, ordo terpilih adalah 1. Tabel lengkap ada di
`results/tables/order_selection.txt`; catatan pemilihan ada di
`order_selection_note.txt`.

Seleksi ordo hanya memakai data latih. Data uji tidak dipakai memilih ordo.
Analisis sensitivitas ordo 1, 2, 3, dan 6 pada data uji bersifat eksploratif
dan tidak memengaruhi model final.

## 4. Estimasi dan peramalan

Model VAR(1) dilatih dengan `statsmodels.tsa.api.VAR`. Untuk peramalan $h$
bulan, `result.forecast` menerima $p$ observasi terakhir dan menghasilkan matriks
perubahan berukuran $h\times6$. Level IHK diperoleh dengan kompounding berurutan:

$$
\hat I_{T+h,i}=\hat I_{T+h-1,i}\left(1+\frac{\hat r_{T+h,i}}{100}\right),
\qquad \hat I_{T,i}=I_{T,i}.
$$

Pembanding naive menggunakan $\hat r_{T+h,i}=r_{T,i}$ untuk semua $h$, lalu
dikompounding dengan cara yang sama. Perbandingan ini menguji apakah VAR
memang memanfaatkan informasi lag, bukan sekadar meniru perubahan terakhir.

Model final dilatih ulang pada seluruh data Februari 2026 dengan ordo yang sama
dan meramal Maret 2026–Februari 2027. Ini merupakan prognosticasi, bukan evaluasi.

## 5. Evaluasi out-of-sample

Pembagian:

- Latih: Januari 2014–Desember 2022 (108 bulan).
- Uji: Januari–Desember 2023 (12 bulan).
- Metrik dihitung pada level IHK dan, secara terpisah, pada perubahan bulanan.

Untuk vektor aktual $y$ dan prediksi $\hat y$ dengan $n$ observasi:

$$
\text{MAE}=\frac{1}{n}\sum_{t=1}^{n}|y_t-\hat y_t|,
$$

$$
\text{RMSE}=\sqrt{\frac{1}{n}\sum_{t=1}^{n}(y_t-\hat y_t)^2},
$$

$$
\text{MAPE}=\frac{100}{n}\sum_{t=1}^{n}
\left|\frac{y_t-\hat y_t}{y_t}\right|
\quad \text{untuk } y_t\neq0,
$$

$$
R^2=1-\frac{\sum(y_t-\hat y_t)^2}{\sum(y_t-\bar y)^2},
\qquad
\text{Bias}=\frac{1}{n}\sum_{t=1}^{n}(\hat y_t-y_t).
$$

MAPE hanya dihitung pada nilai aktual yang lebih besar dari epsilon $10^{-12}$.
Pada perubahan bulanan, banyak nilai nol/sangat kecil membuat MAPE eksplosif;
karena itu laporan utama memakai level IHK, sementara metrik perubahan dilaporkan
terpisah.

Skor keahlian:

$$
\text{Skill}=1-\frac{\text{RMSE}_{\text{VAR}}}{\text{RMSE}_{\text{Naive}}}.
$$

Nilai positif berarti VAR lebih baik daripada naive; nol berarti setara; negatif
berarti lebih buruk.

## 6. Validasi dan reproduksi

- Uji unit: pemuatan data, pembentukan IHK, pembagian data, seleksi ordo,
  konversi perubahan ke level, metrik, dan pipeline end-to-end pada data
  sintetis.
- Notebook bersih dijalankan dari atas ke bawah dan menghasilkan tabel/figur
  yang sama dengan skrip.
- `scripts/run_experiment.py` memuat package, menulis tabel/figur, dan mencetak
  ringkasan.
- `pytest -q` dan `ruff check .` menjadi pemeriksaan dasar.
- Reproduksi deterministik karena data tetap dan tidak ada elemen acak pada
  model VAR OLS.

## 7. Batasan metodologis

1. Data perubahan, bukan level IHK resmi; definisi dan sumber perlu verifikasi.
2. Model linear, tanpa musiman eksplisit, tanpa variabel eksternal, dan tanpa
   struktur sempit.
3. Satu split uji 12 bulan; tidak ada rolling-origin, interval kredibilitas,
   atau analisis sensitivitas terhadap titik potong data.
4. Seleksi ordo berdasarkan kriteria informasi; AIC/BIC/FPE/HQIC berpuncat pada
   0, sementara sensitivitas menunjukkan ordo 6 lebih baik pada 2023. Ini
   menunjukkan ketidakpastian spesifikasi.
5. Tidak ada klaim kausal; hasil ini hanya prediktif.
