"""KUNCI Latihan M3.4 — moving-average z-score tanpa look-ahead."""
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
