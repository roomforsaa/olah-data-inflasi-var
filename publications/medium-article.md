# Meramal Harga di Enam Kota dengan Model VAR: Naïve sebagai Pembanding yang Jujur

Saat berbicara soal inflasi, sering kita hanya memperhatikan angka nasional.
Padahal harga di Cilacap, Purwokerto, Kudus, Surakarta, Semarang, dan Tegal bisa
bergerak berbeda. Dalam proyek ini, saya mencoba meramal indeks harga kebutuhan
(IHK) enam kota itu memakai model VAR — *vector autoregression* — yang dapat
memanfaatkan keterkorelasi antar kota, bukan hanya riwayat masing-masing kota.

Data yang saya pakai berisi 146 bulan, Januari 2014–Februari 2026. Yang
diberikan bukan level indeks, melainkan persentase perubahan bulanan. Ini
penting: sebelum meramal, saya harus membentuk levelnya dulu dengan basis
Januari 2014 = 100.

## Masalahnya: level atau perubahan?

Kalau hanya melihat perubahan bulanan, mudah untuk meramal. Tapi pertanyaan
sebenarnya adalah "berapa indeksnya bulan depan?" Jawabannya perlu
dikompounding:

$$I_t = I_{t-1} \times \left(1 + \frac{r_t}{100}\right).$$

Januari 2014 dijadikan basis 100. Perubahan pada bulan pertama tidak
dikompounding ulang. Langkah sederhana ini tampak sepele, tetapi menentukan
seluruh skala hasil: kalau basis salah, semua ramalan bergeser.

Setelah level terbentuk, model VAR dioperasikan pada perubahan, bukan level.
Level biasanya tidak stasioner, sedangkan perubahan biasanya lebih stasioner.
Ini alasan umum membedakan antara model pada level dan model pada diferens.

## Apa itu VAR?

VAR modelkan beberapa seri time series yang saling memengaruhi. Untuk enam kota,
bentuk umumnya:

$$r_t = c + A_1 r_{t-1} + \cdots + A_p r_{t-p} + \varepsilon_t.$$

Setiap kota punya konstanta dan koefisien terhadap perubahan kota lain pada
beberapa bulan sebelumnya. Model ini dapat menangkap hubungan timbal balik:
harga di satu kota memengaruhi kota lain, dan sebaliknya. Yang dibicarakan
di sini adalah prediksi, bukan sebab. VAR tidak memberi bukti kausal otomatis.

Saya memakai ordo satu. Batas lag diuji sampai sembilan karena 108 observasi
latih dan enam variabel membuat lag lebih besar menjadi mahal secara statistik.
Tabel AIC, BIC, FPE, dan HQIC berpuncat pada ordo nol. Karena VAR(0) bukan model
autoregresi multivariat, saya memakai batas minimum satu. Hasilnya: VAR(1).

## Bagaimana evaluasinya?

Ini bagian yang sering dilewatkan. Saya memakai data latih Januari 2014–Desember
2022 (108 bulan) dan data uji Januari–Desember 2023 (12 bulan). Model hanya
dilatih pada data latih. Setelah itu, model meramal 12 bulan dan dibandingkan
dengan aktual.

Pembanding saya adalah naive: mengulang perubahan terakhir bulan Desember 2022
selama 12 bulan. Naive bukan model canggih, tetapi ia pembanding yang jujur.
Kalau VAR tidak mengalahkan naive, keunggulan kompleksitas VAR tidak ada.

Metrik utama saya adalah MAE, RMSE, MAPE, $R^2$, dan bias pada level IHK. MAPE
perubahan bulanan sengaja tidak dipakai sebagai metrik utama, karena banyak
perubahan nol atau sangat kecil sehingga nilai MAPE bisa meledak.

## Hasilnya

Pada uji 2023, VAR(1) mendapatkan:

| Metrik | VAR(1) | Naive |
|---|---:|---:|
| MAE | 0,6862 | 2,3429 |
| RMSE | 0,8560 | 2,8728 |
| MAPE | 0,4894% | 1,6672% |
| $R^2$ | 0,8540 | -0,6449 |

Skor keahlian VAR terhadap naive adalah 0,7020. Artinya, RMSE VAR lebih rendah
sekitar 70,2% daripada naive. Ini bukan perbedaan kecil.

Setiap kota juga mengalami perbaikan. Kota Surakarta punya error terkecil
(MAE 0,3787), Cilacap error terbesar (MAE 0,9526). Semua kota punya skill
positif, tetapi Kudus terendah pada 0,5183. Ada bias positif sekitar 0,6675
tingkat, jadi VAR cenderung melebih-lebihkan level secara keseluruhan, meski
error-nya tetap kecil.

Saya juga menguji ordo 2, 3, dan 6 pada data uji yang sama. Ordo 6 memang
memberikan RMSE lebih rendah (0,5444) daripada ordo 1 (0,8560). Tapi saya tidak
memilih ordo itu berdasarkan data uji. Memilih model berdasarkan hasil uji sama
dengan membocorkan data uji ke proses pemodelan. Ordo 1 tetap dipakai karena
BIC pada data latih memilih nol dan batas minimum satu. Tabel sensitivitas
tetap saya sajikan sebagai eksplorasi, bukan sebagai alasan pemilihan.

Setelah evaluasi selesai, model VAR(1) dilatih ulang pada seluruh data sampai
Februari 2026 dan meramal Maret 2026–Februari 2027. Ini ramalan, bukan hasil
uji. Saya tidak memberi interval kredibilitas, sehingga rentang ketidakpastian
belum terkuantifikasi.

## Yang perlu dijaga kejujuran ilmiah

Ada beberapa keterbatasan. Pertama, data adalah perubahan bulanan, bukan level
IHK resmi. Jika definisinya berbeda, seluruh kompounding dan tafsiran perlu
diulang. Kedua, model linear dan tanpa variabel eksternal seperti suku bunga,
harga komoditas, atau musiman. Ketiga, hanya ada satu split uji 12 bulan; belum
rolling-origin atau interval kredibilitas. Keempat, seleksi ordo masih
ketergantungan kriteria informasi, dan sensitivitas menunjukkan ordo 6 lebih
baik pada 2023.

Notebook asli proyek ini juga punya kelemahan: model VAR dilatih pada seluruh
seri yang sudah memuat data uji, ramalan 7 langkah dipakai untuk uji 12 langkah,
dan ordo 1 dihardcode. Notebook bersih ini memperbaiki hal itu: fit pada data
latih saja, uji 12 langkah konsisten, ordo dipilih dengan kriteria informasi,
dan ada pembanding naive.

## Kesimpulan

VAR(1) pada perubahan inflasi menghasilkan proyeksi level IHK yang jauh lebih
baik daripada naive pada uji 2023, dengan skill 0,7020. Ini menunjukkan bahwa
memanfaatkan keterkorelasi antarkota bisa memberi manfaat. Namun, hasil ini
belum bukti bahwa model siap untuk keputusan tunggal. Validasi lebih panjang,
interval ketidakpastian, dan uji spesifikasi masih diperlukan.

Kode, notebook, tabel, dan figur tersedia di
[olah-data-inflasi-var](https://github.com/roomforsaa/olah-data-inflasi-var).
Jalankan `python scripts/run_experiment.py` untuk memulihkan hasil, lalu `pytest -q`
untuk memeriksa uji.
