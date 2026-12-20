"""Pembentukan indeks IHK dan pembagian data latih/uji."""

from __future__ import annotations

import pandas as pd


def build_ihk(rates: pd.DataFrame) -> pd.DataFrame:
    """Membangun indeks IHK dengan basis Januari 2014 = 100.

    Periode pertama dianggap basis (100). Perubahan bulan berikutnya
    dikompounding secara berurutan:

    ``I_t = I_{t-1} * (1 + r_t / 100)``

    dengan ``r_t`` persentase perubahan bulan ``t``. Perubahan pada periode
    pertama tidak diterapkan karena periode itu adalah basis.

    Parameters
    ----------
    rates:
        Matriks persentase perubahan bulanan.

    Returns
    -------
    pandas.DataFrame
        Indeks level dengan indeks dan kolom yang sama.
    """

    if rates.empty:
        raise ValueError("Data perubahan kosong.")

    levels = pd.DataFrame(index=rates.index, columns=rates.columns, dtype=float)
    levels.iloc[0] = 100.0

    for position in range(1, len(rates)):
        levels.iloc[position] = levels.iloc[position - 1] * (
            1.0 + rates.iloc[position] / 100.0
        )

    return levels


def split_train_holdout(
    rates: pd.DataFrame,
    train_end: str | pd.Timestamp,
    horizon: int,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Membagi data menjadi latih dan uji 12 bulan berturut-turut.

    Parameters
    ----------
    rates:
        Matriks perubahan bulanan.
    train_end:
        Tanggal akhir periode latih (inklusif), awal bulan.
    horizon:
        Jumlah bulan uji.

    Returns
    -------
    tuple
        ``(train, holdout)``.
    """

    train_end = pd.Timestamp(train_end)
    if train_end not in rates.index:
        raise ValueError(f"Tanggal akhir latih tidak ada: {train_end.date()}")

    train = rates.loc[:train_end]
    holdout_start = train_end + pd.offsets.MonthBegin(1)
    holdout_end = holdout_start + pd.offsets.MonthBegin(horizon - 1)
    holdout = rates.loc[holdout_start:holdout_end]

    if len(train) < 24:
        raise ValueError("Data latih terlalu sedikit untuk VAR.")
    if len(holdout) != horizon:
        raise ValueError(
            f"Data uji berisi {len(holdout)} bulan, diharapkan {horizon}."
        )

    return train, holdout


def last_level_before(ihk: pd.DataFrame, train_end: str | pd.Timestamp) -> pd.Series:
    """Mengembalikan level IHK terakhir pada periode latih."""

    train_end = pd.Timestamp(train_end)
    if train_end not in ihk.index:
        raise ValueError(f"Tanggal tidak ditemukan pada indeks IHK: {train_end.date()}")
    return ihk.loc[:train_end].iloc[-1]
