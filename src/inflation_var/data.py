"""Pemuatan data perubahan inflasi bulanan."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

REQUIRED_COLUMNS: tuple = ("datetime",)


def load_changes(path: str | Path) -> pd.DataFrame:
    """Memuat matriks perubahan inflasi bulanan.

    Parameters
    ----------
    path:
        Jalur file CSV atau XLSX. Kolom ``datetime`` wajib ada dan akan
        dijadikan indeks tanggal awal bulan.

    Returns
    -------
    pandas.DataFrame
        Data berindex tanggal, kolom kota, berupa float, tanpa missing,
        urut tanggal, dan tidak ada duplikat.

    Raises
    ------
    FileNotFoundError
        Jika file tidak ditemukan.
    ValueError
        Jika struktur atau isi data tidak valid.
    """

    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"File data tidak ditemukan: {path}")

    if path.suffix.lower() in {".xlsx", ".xls"}:
        frame = pd.read_excel(path, sheet_name=0)
    else:
        frame = pd.read_csv(path)

    frame.columns = [str(column) for column in frame.columns]

    if "datetime" not in frame.columns:
        raise ValueError("Kolom 'datetime' tidak ditemukan.")

    frame["datetime"] = pd.to_datetime(frame["datetime"], errors="coerce")
    if frame["datetime"].isna().any():
        raise ValueError("Ada nilai tanggal yang tidak valid.")

    dates = pd.to_datetime(frame["datetime"], errors="coerce")
    if dates.isna().any():
        raise ValueError("Ada nilai tanggal yang tidak valid.")

    frame = frame.drop(columns=["datetime"])
    frame.index = pd.DatetimeIndex(dates, freq="MS")
    frame = frame.sort_index()

    if frame.index.has_duplicates:
        raise ValueError("Ada tanggal duplikat.")

    try:
        frame = frame.astype(float)
    except (TypeError, ValueError) as exc:
        raise ValueError(
            "Selain kolom tanggal, semua sel harus berupa angka."
        ) from exc

    if frame.isna().any().any():
        raise ValueError("Data mengandung nilai hilang.")
    if frame.empty:
        raise ValueError("Data kosong.")

    return frame
