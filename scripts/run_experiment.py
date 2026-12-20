#!/usr/bin/env python3
"""Eksekusi eksperimen proyeksi IHK dengan VAR.

Contoh penggunaan:
    python scripts/run_experiment.py \
        --data data/raw/inflation_changes.csv \
        --output results
"""

from __future__ import annotations

import argparse
from pathlib import Path

from inflation_var.config import Config
from inflation_var.pipeline import run_experiment


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Evaluasi dan proyeksi indeks IHK dengan model VAR."
    )
    parser.add_argument(
        "--data",
        default="data/raw/inflation_changes.csv",
        help="Jalur file CSV perubahan inflasi bulanan.",
    )
    parser.add_argument(
        "--output",
        default="results",
        help="Direktori hasil (default: results).",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    result = run_experiment(
        data_path=Path(args.data),
        output_dir=Path(args.output),
        config=Config(),
    )

    print(f"Ordo VAR terpilih: {result['order']}")
    print("\nRingkasan metrik level IHK (uji 12 bulan):")
    print(result["summary"].round(4).to_string(index=False))

    print("\nPeramalan 12 bulan setelah data terakhir:")
    print(result["forecast"].round(3).to_string())


if __name__ == "__main__":
    main()
