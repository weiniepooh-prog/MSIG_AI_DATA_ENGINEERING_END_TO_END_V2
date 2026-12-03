"""Latihan M3.4 — Detektor anomali volume klaim harian (moving-average z-score, tanpa look-ahead).

Konteks
  monitoring.batch_metrics berisi 1 baris per hari kedatangan data (batch_date) dengan claim_count.
  Hari yang volumenya jauh dari "normal" perlu DIINVESTIGASI (bukan otomatis dianggap salah).

Tugas
  Lengkapi deteksi_zscore():
    1. baseline = rata-rata & standar deviasi claim_count dari `window` hari SEBELUMNYA (hari ini tidak ikut!)
    2. zscore   = |claim_count - rata_rata| / std
    3. anomali  = zscore > threshold
  Hari-hari awal yang belum punya `window` hari sejarah → anomali = False.

Cek hasil:  python 17_Praktikum/cek.py M3
"""
import numpy as np  # noqa: F401 (dipakai di jawaban)
import pandas as pd


def deteksi_zscore(df: pd.DataFrame, window: int = 7, threshold: float = 3.0) -> pd.DataFrame:
    """df: kolom batch_date, claim_count (urut naik per tanggal). Kembalikan df + kolom rata_rata, std, zscore, anomali."""
    out = df.sort_values("batch_date").reset_index(drop=True).copy()
    cnt = out["claim_count"].astype(float)
    # TODO: hitung baseline dari window hari SEBELUMNYA. Petunjuk: cnt.shift(1).rolling(window, min_periods=window)
    out["rata_rata"] = cnt.mean()          # TODO: salah — ini memakai SELURUH data (termasuk masa depan = look-ahead)
    out["std"] = cnt.std()                 # TODO: salah — idem
    out["zscore"] = (cnt - out["rata_rata"]).abs() / out["std"]
    out["anomali"] = (out["zscore"] > threshold).fillna(False)
    return out
