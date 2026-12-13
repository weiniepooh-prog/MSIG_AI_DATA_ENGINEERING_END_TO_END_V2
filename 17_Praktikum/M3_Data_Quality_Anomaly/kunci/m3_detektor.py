"""KUNCI Latihan M3.4 — moving-average z-score tanpa look-ahead.

Mengapa benar
  cnt.shift(1) menggeser deret satu hari, sehingga jendela rolling pada baris ke-i berisi hari i-window .. i-1.
  Hari yang dinilai tidak ikut menghitung baseline-nya sendiri, dan hari sesudahnya juga tidak. Uji look-ahead di
  cek.py mengubah hari TERAKHIR menjadi ekstrem: rata_rata dan flag hari-hari sebelumnya tidak berubah.

Cara kerja
  - rolling(window, min_periods=window): baseline baru ada setelah `window` hari sejarah lengkap; sebelum itu NaN.
  - std().replace(0, np.nan): jendela dengan volume konstan (std 0) tidak menghasilkan pembagian dengan nol (inf).
  - zscore NaN → (NaN > threshold) = False → fillna(False) → hari warm-up dan hari std 0 tidak ditandai.

Alasan pendekatan
  Sama dengan pola di msig_de/anomaly.py::build_features (semua baseline memakai shift(1) sebelum rolling).
  Di produksi detektor hanya tahu masa lalu, jadi evaluasi juga harus begitu.

Kesalahan umum peserta
  - rolling tanpa shift(1): hari ini ikut baseline → lonjakan "meredam" dirinya sendiri, hari anomali berkurang.
  - shift(-1) atau center=True: memakai masa depan (look-ahead) → uji look-ahead gagal.
  - min_periods lebih kecil dari window: hari awal ikut dinilai dengan baseline pendek → jumlah hari berbeda.
  - lupa replace(0, np.nan): zscore inf → hari ber-std 0 ikut ditandai anomali.

Alternatif yang valid
  cnt.rolling(window, min_periods=window).mean().shift(1) (rolling dulu lalu geser) memberi hasil yang sama.
  Versi robust (median + MAD) atau per hari-minggu seperti robust_seasonal lebih tahan pola mingguan, tetapi
  hasilnya berbeda dari referensi pemeriksa, jadi bukan jawaban latihan ini.
"""
import numpy as np
import pandas as pd


def deteksi_zscore(df: pd.DataFrame, window: int = 7, threshold: float = 3.0) -> pd.DataFrame:
    """Tandai hari dengan claim_count anomali memakai z-score terhadap `window` hari sebelumnya.

    shift(1) sebelum rolling memastikan hari ini tidak ikut baseline (tanpa look-ahead); hari tanpa sejarah
    cukup atau std 0 menghasilkan zscore NaN → anomali False.
    """
    out = df.sort_values("batch_date").reset_index(drop=True).copy()
    cnt = out["claim_count"].astype(float)
    sebelumnya = cnt.shift(1).rolling(window, min_periods=window)   # shift(1): hari ini TIDAK ikut baseline
    out["rata_rata"] = sebelumnya.mean()
    out["std"] = sebelumnya.std().replace(0, np.nan)                  # std 0 → tidak bisa dibagi
    out["zscore"] = (cnt - out["rata_rata"]).abs() / out["std"]
    out["anomali"] = (out["zscore"] > threshold).fillna(False)
    return out
