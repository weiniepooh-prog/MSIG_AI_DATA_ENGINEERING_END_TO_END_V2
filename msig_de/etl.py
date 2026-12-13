"""Extract → raw staging → typed transform (ETL in Python/pandas).

Watermark strategy (incremental)
--------------------------------
Timestamp-only (`updated_at > last_ts`) has known failure modes:
  1. ties: many rows share the same updated_at; a batch boundary inside a tie loses rows
  2. late commits: a transaction that started earlier commits after extraction with an older timestamp
  3. clock skew between app servers
We use a COMPOSITE checkpoint (updated_at, pk) > (last_ts, last_pk) which fixes (1), and an upper
bound `now() - safety_lag` which mitigates (2). The alternative `overlap` strategy re-reads a window
(`updated_at > last_ts - overlap`) and relies on idempotent upserts/dedup — simpler, costs re-reads.
CDC (Debezium, see 04_.../streaming) removes these issues by reading the WAL instead.
The watermark is only *proposed* here (monitoring.watermark_pending); it is COMMITTED after
successful publication + reconciliation (see warehouse.commit_watermark).
"""
from __future__ import annotations

import os
import re

import numpy as np
import pandas as pd
from sqlalchemy import text

from .config import CFG
from .contracts import LOAD_ORDER, TABLES, column_names, column_types
from .db import copy_dataframe, get_engine, role_session
from .runtime import run_dir

STATUS_SYNONYMS = {
    "policy_status": {"ACTV": "ACTIVE", "LAPSE": "LAPSED", "TERMINATE": "TERMINATED"},
    "claim_status": {"APPRVD": "APPROVED", "APPROVE": "APPROVED", "SETTLE": "SETTLED"},
}


# ------------------------------------------------------------------------------------------- extract
def get_watermark(conn, table: str):
    """Ambil watermark yang sudah COMMITTED untuk satu tabel dari monitoring.watermarks.

    Memakai koneksi `conn` dari pemanggil (di extract(): role msig_staging_processor).

    Returns:
        Tuple (last_updated_at, last_pk). (None, None) bila tabel belum pernah di-commit;
        extract() lalu membaca seluruh tabel (seperti mode FULL).
    """
    row = conn.execute(text("SELECT last_updated_at, last_pk FROM monitoring.watermarks WHERE table_name = :t"),
                       {"t": table}).fetchone()
    return (row[0], row[1]) if row else (None, None)


def extract(run_id: str, mode: str = "INCREMENTAL", tables: list[str] | None = None,
            strategy: str | None = None) -> dict:
    """Extract changed rows into run-scoped landing Parquet files and propose new watermarks.

    Berjalan dengan role msig_staging_processor. Per tabel di `tables`, baris source.<tabel> dibaca dengan
    batas atas `now() - safety_lag_seconds` dan filter sesuai mode/strategy:
      * FULL, atau belum ada watermark -> semua baris s.d. batas atas
      * strategy "overlap"             -> updated_at > last_ts - overlap_minutes (baca ulang satu jendela)
      * selain itu (composite)         -> (updated_at, pk) > (last_ts, last_pk)
    Hasil ditulis ke <run_dir>/landing/<tabel>.parquet dengan semua nilai sebagai teks (schema-on-read), lalu
    usulan watermark (baris terakhir menurut updated_at, pk) dicatat di monitoring.watermark_pending.
    Idempotent per run_id: baris pending lama untuk run ini dihapus dulu.

    Returns:
        dict berisi mode, strategy, upper_bound, jumlah baris per tabel (`rows`) dan total `rows_out`.
    """
    strategy = strategy or os.getenv("WATERMARK_STRATEGY") or CFG["pipeline"]["watermark_strategy"]
    tables = tables or CFG["pipeline"]["incremental_tables"]
    land = run_dir(run_id) / "landing"
    land.mkdir(exist_ok=True)
    summary = {}
    with role_session("msig_staging_processor") as conn:
        upper = conn.execute(text("SELECT now() - make_interval(secs => :s)"),
                             {"s": CFG["pipeline"]["safety_lag_seconds"]}).scalar()
        conn.execute(text("DELETE FROM monitoring.watermark_pending WHERE run_id = :r"), {"r": run_id})
        for t in tables:
            pk = TABLES[t]["pk"][0]
            cols = ", ".join(column_names(t))
            wm_ts, wm_pk = get_watermark(conn, t)
            params = {"upper": upper}
            if mode == "FULL" or wm_ts is None:
                where = "updated_at <= :upper"
            elif strategy == "overlap":
                where = "updated_at > :wm_ts - make_interval(mins => :ov) AND updated_at <= :upper"
                params.update(wm_ts=wm_ts, ov=CFG["pipeline"]["overlap_minutes"])
            else:
                where = f"(updated_at, {pk}) > (:wm_ts, :wm_pk) AND updated_at <= :upper"
                params.update(wm_ts=wm_ts, wm_pk=wm_pk)
            df = pd.read_sql(text(f"SELECT {cols} FROM source.{t} WHERE {where} ORDER BY updated_at, {pk}"),
                             conn, params=params)
            if len(df):
                last = df.iloc[-1]
                new_ts, new_pk = last["updated_at"], int(last[pk])
            else:
                new_ts, new_pk = wm_ts, wm_pk
            raw = df.astype(object).where(df.notna(), None)
            for c in raw.columns:  # raw zone keeps everything as text (schema-on-read)
                raw[c] = raw[c].map(lambda v: None if v is None else (v.isoformat() if hasattr(v, "isoformat") else str(v)))
            raw.to_parquet(land / f"{t}.parquet", index=False)
            conn.execute(text("""INSERT INTO monitoring.watermark_pending
                (run_id, table_name, low_updated_at, low_pk, new_updated_at, new_pk, upper_bound, rows_extracted)
                VALUES (:r, :t, :lts, :lpk, :nts, :npk, :ub, :n)"""),
                {"r": run_id, "t": t, "lts": wm_ts, "lpk": wm_pk, "nts": new_ts, "npk": new_pk, "ub": upper,
                 "n": len(df)})
            summary[t] = len(df)
    return {"mode": mode, "strategy": strategy, "upper_bound": str(upper), "rows": summary,
            "rows_out": int(sum(summary.values()))}


def source_availability() -> dict:
    """Check source reachability, contract tables present and recent activity (freshness).

    Pengecekan awal sebelum extract, memakai role read-only msig_source_reader.
    Raise RuntimeError bila ada tabel di LOAD_ORDER yang tidak ada di schema source. Freshness dihitung
    dari max(updated_at) source.claims, dalam jam (dibulatkan 2 desimal; 0 bila tabel kosong), lalu
    dibandingkan dengan config pipeline.freshness_sla_hours. Pelanggaran SLA hanya DILAPORKAN
    (`freshness_sla_breached`), tidak menggagalkan task: alert Prometheus FreshnessLag yang menindaklanjutinya.
    """
    with role_session("msig_source_reader") as conn:
        present = set(conn.execute(text(
            "SELECT table_name FROM information_schema.tables WHERE table_schema = 'source'")).scalars())
        missing = [t for t in LOAD_ORDER if t not in present]
        latest = conn.execute(text("SELECT max(updated_at) FROM source.claims")).scalar()
        lag_h = conn.execute(text("SELECT EXTRACT(EPOCH FROM now() - max(updated_at))/3600 FROM source.claims")).scalar()
    if missing:
        raise RuntimeError(f"Source tables missing: {missing}")
    sla_h = float(CFG["pipeline"]["freshness_sla_hours"])
    fresh_h = round(float(lag_h or 0), 2)
    return {"tables_present": len(present), "latest_claim_update": str(latest),
            "source_freshness_hours": fresh_h, "freshness_sla_hours": sla_h,
            "freshness_sla_breached": fresh_h > sla_h}


# ------------------------------------------------------------------------------------------- raw staging
def load_raw(run_id: str, tables: list[str] | None = None) -> dict:
    """Landing Parquet → staging.raw_* (all TEXT). Idempotent per run (delete-then-insert).

    Membaca Parquet hasil extract() dari folder landing run ini, menghapus baris staging.raw_<tabel> dengan
    _run_id yang sama, lalu bulk load lewat COPY (role msig_staging_processor). Kolom _run_id menandai batch.
    Tabel tanpa baris dilewati (count 0).
    """
    tables = tables or CFG["pipeline"]["incremental_tables"]
    land = run_dir(run_id) / "landing"
    counts = {}
    with role_session("msig_staging_processor") as conn:
        for t in tables:
            df = pd.read_parquet(land / f"{t}.parquet")
            conn.execute(text(f"DELETE FROM staging.raw_{t} WHERE _run_id = :r"), {"r": run_id})
            cols = [c for c in column_names(t) if c in df.columns]
            df["_run_id"] = run_id
            counts[t] = copy_dataframe(df, f"staging.raw_{t}", conn, cols + ["_run_id"]) if len(df) else 0
    return {"rows": counts, "rows_out": int(sum(counts.values()))}


# ------------------------------------------------------------------------------------------- transform
def _cast(df: pd.DataFrame, table: str) -> tuple[pd.DataFrame, dict]:
    """Cast kolom raw_* (semua TEXT) ke tipe sesuai data contract (`column_types`).

    Nilai yang tidak bisa di-cast menjadi NULL (errors="coerce"), bukan exception; jumlahnya dicatat per kolom
    sebagai cast failure (hanya untuk kolom non-VARCHAR/TEXT). Kolom teks di-strip dan string kosong jadi None.
    Kolom contract yang tidak ada di `df` diisi None; kolom teknis seperti _run_id tidak ikut ke output.

    Returns:
        (DataFrame bertipe berisi kolom contract saja, dict {kolom: jumlah nilai yang gagal di-cast}).
    """
    out, cast_failures = pd.DataFrame(index=df.index), {}
    for col, typ in column_types(table).items():
        s = df[col] if col in df.columns else pd.Series(None, index=df.index, dtype=object)
        t = typ.upper()
        if t.startswith(("INTEGER", "SMALLINT", "BIGINT")):
            v = pd.to_numeric(s, errors="coerce").astype("Int64")
        elif t.startswith("NUMERIC"):
            v = pd.to_numeric(s, errors="coerce")
        elif t.startswith("DATE"):
            v = pd.to_datetime(s, errors="coerce").dt.date
        elif t.startswith("TIMESTAMP"):
            v = pd.to_datetime(s, errors="coerce", utc=True, format="mixed")
        else:
            v = s.astype(object).where(s.notna(), None)
            v = v.map(lambda x: x.strip() if isinstance(x, str) else x)
            v = v.map(lambda x: None if x == "" else x)
        failed = int((s.notna() & pd.isna(v)).sum()) if not t.startswith(("VARCHAR", "TEXT")) else 0
        if failed:
            cast_failures[col] = failed
        out[col] = v
    return out, cast_failures


def _normalize_phone(v):
    """Normalisasi nomor telepon: buang semua karakter non-digit, prefix negara 62 diganti 0.

    Contoh: "+62 812-3456" -> "08123456". Nilai non-string (mis. None) dikembalikan apa adanya.
    Validasi format akhirnya (08 + 8-12 digit) dilakukan oleh rule CUS_PHONE_FORMAT di quality.py.
    """
    if not isinstance(v, str):
        return v
    d = re.sub(r"\D", "", v)
    if d.startswith("62"):
        d = "0" + d[2:]
    return d


def cleanse(table: str, df: pd.DataFrame) -> pd.DataFrame:
    """Standardize formats & codes. Cleansing FIXES unambiguous problems; ambiguous ones go to DQ rules.

    Yang diperbaiki di sini: kode/status di-trim + UPPERCASE, sinonim status (STATUS_SYNONYMS, mis. ACTV ->
    ACTIVE), email di-trim + lowercase, nomor telepon dinormalisasi, full_name jadi Title Case per kata.
    Nilai yang tetap tidak valid setelah ini (mis. status di luar domain) ditangani rule DQ di quality.py.
    Argumen `table` saat ini tidak dipakai; pemilihan kolom berdasarkan nama kolom yang ada di `df`.
    """
    df = df.copy()
    for col in ("policy_status", "claim_status", "payment_status", "decision", "claim_type", "payment_frequency",
                "product_code", "gender", "agent_status", "schedule_status"):
        if col in df.columns:
            df[col] = df[col].map(lambda x: x.strip().upper() if isinstance(x, str) else x)
    for col, mapping in STATUS_SYNONYMS.items():
        if col in df.columns:
            df[col] = df[col].map(lambda x: mapping.get(x, x) if isinstance(x, str) else x)
    if "email" in df.columns:
        df["email"] = df["email"].map(lambda x: x.strip().lower() if isinstance(x, str) else x)
    if "phone_number" in df.columns:
        df["phone_number"] = df["phone_number"].map(_normalize_phone)
    if "full_name" in df.columns:
        df["full_name"] = df["full_name"].map(lambda x: " ".join(w.capitalize() for w in x.split())
                                              if isinstance(x, str) else x)
    return df


def transform(run_id: str, tables: list[str] | None = None) -> dict:
    """staging.raw_* → staging.stg_* : type casting, cleansing, in-batch PK dedup (latest version wins).

    Per tabel (role msig_staging_processor): baca raw_* untuk run_id ini -> _cast() -> cleanse() ->
    urutkan per updated_at dan sisakan versi terakhir per PK -> buang baris yang PK-nya NULL. Kolom DQ diisi
    default (_dq_status='VALID', _dq_issues=NULL, _is_duplicate=False); statusnya diperbarui nanti oleh
    quality.evaluate(). Tulis ke staging.stg_<tabel> secara delete-then-insert per run_id (idempotent).

    Returns:
        dict `tables` (jumlah raw, typed, pk_versions_collapsed, cast_failures per tabel) dan total `rows_out`.
    """
    tables = tables or CFG["pipeline"]["incremental_tables"]
    summary = {}
    with role_session("msig_staging_processor") as conn:
        for t in tables:
            pk = TABLES[t]["pk"][0]
            raw = pd.read_sql(text(f"SELECT * FROM staging.raw_{t} WHERE _run_id = :r"), conn, params={"r": run_id})
            typed, cast_fail = _cast(raw, t)
            typed = cleanse(t, typed)
            before = len(typed)
            typed = typed.sort_values("updated_at").drop_duplicates(subset=[pk], keep="last")
            typed = typed[typed[pk].notna()]
            typed["_run_id"] = run_id
            typed["_dq_status"] = "VALID"
            typed["_dq_issues"] = None
            typed["_is_duplicate"] = False
            conn.execute(text(f"DELETE FROM staging.stg_{t} WHERE _run_id = :r"), {"r": run_id})
            cols = column_names(t) + ["_run_id", "_dq_status", "_dq_issues", "_is_duplicate"]
            if len(typed):
                copy_dataframe(_for_copy(typed), f"staging.stg_{t}", conn, cols)
            summary[t] = {"raw": before, "typed": len(typed), "pk_versions_collapsed": before - len(typed),
                          "cast_failures": cast_fail}
    return {"tables": summary, "rows_out": int(sum(v["typed"] for v in summary.values()))}


def _for_copy(df: pd.DataFrame) -> pd.DataFrame:
    """Render values for COPY: Int64 without '.0', timestamps ISO, booleans lowercase."""
    out = df.copy()
    for c in out.columns:
        s = out[c]
        if str(s.dtype) == "Int64":
            out[c] = s.astype(object).where(s.notna(), None)
        elif pd.api.types.is_datetime64_any_dtype(s):
            out[c] = s.map(lambda x: None if pd.isna(x) else x.isoformat())
        elif s.dtype == bool:
            out[c] = s.map({True: "true", False: "false"})
        elif pd.api.types.is_float_dtype(s):
            out[c] = s.map(lambda x: None if pd.isna(x) else repr(float(x)))
    return out.replace({np.nan: None})


def read_stg(conn, table: str, run_id: str) -> pd.DataFrame:
    """Baca seluruh baris staging.stg_<table> milik satu run_id sebagai DataFrame.

    Dipakai quality.py dan gx_suite.py; role database mengikuti `conn` dari pemanggil.
    Hasilnya termasuk kolom teknis (_run_id, _dq_status, _dq_issues, _is_duplicate).
    """
    return pd.read_sql(text(f"SELECT * FROM staging.stg_{table} WHERE _run_id = :r"), conn, params={"r": run_id})
