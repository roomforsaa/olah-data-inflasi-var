"""Konfigurasi default untuk proyek proyeksi IHK dengan VAR."""

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Config:
    """Parameter dan jalur yang digunakan eksperimen."""

    data_path: Path = Path("data/raw/inflation_changes.csv")
    output_dir: Path = Path("results")

    cities: tuple = (
        "Cilacap",
        "Purwokerto",
        "Kudus",
        "Kota Surakarta",
        "Kota Semarang",
        "Kota Tegal",
    )

    # Akhir periode latih (inklusif). Uji 12 bulan berikutnya.
    train_end: str = "2022-12-01"
    horizon: int = 12

    # Selektur ordo VAR pada data latih.
    min_lags: int = 1
    max_lags: int = 12
    selection_rule: str = "bic"

    # Basis indeks: Januari 2014 = 100.
    base_year: int = 2014
    base_month: int = 1

    random_state: int = 42
