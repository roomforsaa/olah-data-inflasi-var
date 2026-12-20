# Verifikasi Akhir — Proyeksi IHK dengan VAR

Dokumen ini mencatat hasil verifikasi akhir proyek
`olah-data-inflasi-var` pada 21 Desember 2026 (WIB). Semua perintah dijalankan
dari root proyek dengan interpreter
`/home/syntropy/Documents/skripsi-kan/.venv/bin/python`.

## 1. Uji dan linter

```bash
cd olah-data-inflasi-var
/home/syntropy/Documents/skripsi-kan/.venv/bin/python -m pytest -q
/home/syntropy/Documents/skripsi-kan/.venv/bin/python -m ruff check .
```

Hasil yang diamati:

- `pytest -q`: **18 passed**, 0 failed.
- `ruff check .`: **All checks passed!**

## 2. Entry point eksperimen

```bash
/home/syntropy/Documents/skripsi-kan/.venv/bin/python scripts/run_experiment.py
```

Keluaran ringkas:

```text
Ordo VAR terpilih: 1

Ringkasan metrik level IHK (uji 12 bulan):
model    target    mae   rmse  mape  skill_vs_naive
VAR ihk_level 0.6862 0.8560 0.4894           0.702
Naive ihk_level 2.3429 2.8728 1.6672           0.000
```

Ordo 1 dipilih berdasarkan protokol pada data latih; ordo 6 memiliki error
lebih kecil pada uji tetapi tidak dipilih karena pemilihan harus dilakukan
tanpa melihat data uji.

## 3. Rekomputasi metrik secara independen

`results/tables/forecasts_holdout.csv` berisi 72 baris (12 bulan x 6 kota).
Dengan Python stdlib (`csv`, `math`) tanpa memanggil `evaluation.py`, metrik
dihitung ulang:

| Model | MAE | RMSE | MAPE | Skill |
|---|---:|---:|---:|---:|
| VAR(1) | 0.6861979135828022 | 0.8559632819377109 | 0.4893993276051858 | 0.7020418020400641 |
| Naive | 2.342918538651924 | 2.872762984198224 | 1.6671595593675284 | 0 |

Jumlah bantu untuk VAR: `sum|e| = 49.40624977796176`,
`sum e^2 = 52.75246608184155`, `sum |e|/y = 0.3523675158757338`.
Untuk naive: `168.69013478293854`, `594.199235763323`, dan
`1.2003548827446204`. Hasil ini cocok dengan
`results/tables/metrik_summary.csv` dan baris `ALL` pada
`results/tables/metrik_holdout.csv`.

Skill dihitung dari RMSE, bukan MAE:
`1 - 0.8559632819377109 / 2.872762984198224 = 0.7020418020400641`.

## 4. Bukti perhitungan

Bukti utuh untuk rekomputasi ini tersedia di
`CALC-011-metrik-out-of-sample-12-bulan-var-1-dan-naive-pada-enam-kota/proof.pdf`
dalam workspace skripsi, dengan metadata `CALC-011` dan status `verified`.

## 5. Keterbatasan

- Hanya satu split uji 12 bulan (2023); tidak ada rolling-origin atau interval
  kredibilitas.
- MAPE perubahan dilaporkan tetapi tidak menjadi metrik utama karena banyak
  nilai nol/sangat kecil.
- Hasil ramalan Maret 2026–Februari 2027 tidak dievaluasi dan tanpa interval.
