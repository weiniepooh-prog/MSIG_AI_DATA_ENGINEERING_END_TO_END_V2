"""Latihan M3.4 — Detektor anomali volume klaim harian (moving-average z-score, tanpa look-ahead).

Konteks
  monitoring.batch_metrics berisi 1 baris per hari kedatangan data (batch_date) dengan claim_count.
  Hari yang volumenya jauh dari "normal" perlu DIINVESTIGASI (bukan otomatis dianggap salah).
  Look-ahead = memakai data masa depan untuk menilai hari ini. Di produksi data masa depan belum ada,
  jadi detektor yang "mengintip" akan terlihat bagus saat diuji tetapi gagal saat dipakai.

Tugas
  Lengkapi deteksi_zscore() pada bagian bertanda TODO M3.4-01 dan TODO M3.4-02:
    1. baseline = rata-rata & standar deviasi claim_count dari `window` hari SEBELUMNYA (hari ini tidak ikut!)
    2. zscore   = |claim_count - rata_rata| / std          (sudah tersedia, jangan diubah)
    3. anomali  = zscore > threshold                        (sudah tersedia, jangan diubah)
  Hari-hari awal yang belum punya `window` hari sejarah → anomali = False.

Cek hasil (dari root proyek):  python 17_Praktikum/cek.py M3
"""
import numpy as np  # noqa: F401 (boleh dipakai untuk menangani std = 0)
import pandas as pd


def deteksi_zscore(df: pd.DataFrame, window: int = 7, threshold: float = 3.0) -> pd.DataFrame:
    """df: kolom batch_date, claim_count (urut naik per tanggal). Kembalikan df + kolom rata_rata, std, zscore, anomali."""
    out = df.sort_values("batch_date").reset_index(drop=True).copy()
    cnt = out["claim_count"].astype(float)

    # TODO M3.4-01
    # Tujuan: hitung rata_rata dari `window` hari SEBELUM hari yang dinilai (tanpa look-ahead).
    # Input: cnt = deret claim_count harian (float), urut naik menurut batch_date.
    # Expected behavior: rata_rata pada baris ke-i hanya bergantung pada baris i-window .. i-1;
    #                    baris yang belum punya `window` hari sejarah bernilai NaN.
    # Expected output: cek.py M3 → "hari anomali sesuai" dan "tanpa look-ahead" sama-sama ✅.
    # Constraint: jangan memakai mean seluruh data; hari ini tidak boleh ikut baseline-nya sendiri.
    # Hint: pandas punya operasi untuk menggeser deret satu baris dan untuk jendela bergulir (rolling).
    out["rata_rata"] = cnt.mean()          # TODO M3.4-01: salah — memakai SELURUH data (termasuk masa depan)

    # TODO M3.4-02
    # Tujuan: hitung std dari jendela yang SAMA dengan M3.4-01.
    # Input: cnt (sama seperti di atas).
    # Expected behavior: std baris ke-i hanya dari baris i-window .. i-1; std = 0 tidak boleh membuat
    #                    pembagian menghasilkan inf (hasil zscore harus NaN → anomali False).
    # Expected output: tidak ada hari dengan zscore = inf.
    # Constraint: jangan ubah baris zscore dan anomali di bawah; nama kolom output harus tetap.
    # Hint: pakai jendela yang sama dengan M3.4-01, lalu ganti nilai 0 dengan NaN.
    out["std"] = cnt.std()                 # TODO M3.4-02: salah — idem

    out["zscore"] = (cnt - out["rata_rata"]).abs() / out["std"]
    out["anomali"] = (out["zscore"] > threshold).fillna(False)
    return out
