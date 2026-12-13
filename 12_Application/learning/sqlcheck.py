"""Runner SQL read-only untuk validasi M2 di Streamlit + enhanced validation (fitur terpisah dari cek.py).

Kontrol untuk SQL buatan AI/peserta:
  * READ ONLY transaction + SET LOCAL ROLE <role terbatas> + statement_timeout, selalu ROLLBACK;
  * satu statement SELECT/WITH saja (preamble yang diizinkan hanya SET LOCAL TIME ZONE '<zona>');
  * kata kunci yang bisa keluar dari role terbatas ditolak sebelum eksekusi (RESET ROLE / SET ROLE /
    SESSION AUTHORIZATION / set_config) — tanpa guard ini, SQL bisa 'RESET ROLE' kembali ke koneksi pemilik.
  * hasil dibatasi max_rows.
Catatan: koneksi aplikasi tetap login sebagai pemilik DB lalu turun ke role terbatas (SET LOCAL ROLE), karena
roles praktikum NOLOGIN. Guard kata kunci di atas menutup jalur RESET ROLE; ini dicatat sebagai gap di
STREAMLIT_END_TO_END_TRACEABILITY.md (solusi ideal: login role read-only terpisah).
"""
from __future__ import annotations

import re
from decimal import Decimal

ROLE_ANALYST = "msig_analyst"
ROLE_SOURCE = "msig_source_reader"
ALLOWED_ROLES = {ROLE_ANALYST, ROLE_SOURCE}
_SAFE = re.compile(r"^\s*(SELECT|WITH|EXPLAIN)\b", re.IGNORECASE)
_FORBIDDEN = re.compile(r"\b(INSERT|UPDATE|DELETE|DROP|ALTER|GRANT|REVOKE|TRUNCATE|CREATE|COPY|CALL|DO|VACUUM|"
                        r"ROLE|AUTHORIZATION|SET_CONFIG|PG_READ_FILE|PG_READ_BINARY_FILE|LO_IMPORT|DBLINK|"
                        r"PG_SLEEP|LISTEN|NOTIFY)\b", re.IGNORECASE)
_TZ = re.compile(r"^SET LOCAL TIME ZONE '([A-Za-z_/]+)';\s*", re.IGNORECASE)


def _num(v):
    return float(v) if isinstance(v, (Decimal, int, float)) and not isinstance(v, bool) else v


def strip_comments(sql: str) -> str:
    """Hapus komentar baris '--' dan blok '/* */', lalu trim dan buang ';' penutup."""
    sql = re.sub(r"/\*.*?\*/", " ", sql, flags=re.S)
    sql = re.sub(r"--[^\n]*", "", sql)
    return sql.strip().rstrip(";").strip()


def guard(sql: str) -> tuple[str | None, str | None, str | None]:
    """Validasi SQL. Return (body, timezone, error). error ≠ None → SQL ditolak sebelum dieksekusi."""
    body = strip_comments(sql)
    tz = None
    m = _TZ.match(body)
    if m:
        tz, body = m.group(1), body[m.end():]
    if not body:
        return None, None, "SQL kosong"
    if ";" in body:
        return None, None, "Hanya satu statement yang diizinkan"
    if not _SAFE.match(body):
        return None, None, "Hanya SELECT / WITH yang diizinkan"
    bad = _FORBIDDEN.search(body)
    if bad:
        return None, None, f"Kata kunci tidak diizinkan: {bad.group(1).upper()}"
    return body, tz, None


def run_readonly(sql: str, role: str = ROLE_ANALYST, timeout_ms: int = 15_000, max_rows: int = 200) -> dict:
    """Jalankan SQL ter-guard sebagai `role` dalam transaksi READ ONLY + timeout; selalu ROLLBACK.

    Return {'ok', 'columns', 'rows', 'truncated'} atau {'ok': False, 'error', 'stage': 'guard'|'db'}.
    """
    if role not in ALLOWED_ROLES:
        return {"ok": False, "error": f"Role tidak diizinkan: {role}", "stage": "guard"}
    body, tz, err = guard(sql)
    if err:
        return {"ok": False, "error": err, "stage": "guard"}
    from msig_de.db import get_engine
    raw = get_engine().raw_connection()
    try:
        cur = raw.cursor()
        cur.execute("BEGIN ISOLATION LEVEL REPEATABLE READ READ ONLY")
        cur.execute(f"SET LOCAL ROLE {role}")
        cur.execute("SELECT set_config('statement_timeout', %s, true)", (str(int(timeout_ms)),))
        if tz:
            cur.execute("SELECT set_config('TimeZone', %s, true)", (tz,))
        try:
            cur.execute(body)
            if cur.description is None:
                return {"ok": False, "error": "query tidak mengembalikan baris", "stage": "db"}
            cols = [d[0] for d in cur.description]
            rows = cur.fetchmany(max_rows + 1)
            return {"ok": True, "columns": cols, "rows": [[_num(v) for v in r] for r in rows[:max_rows]],
                    "truncated": len(rows) > max_rows}
        except Exception as exc:  # noqa: BLE001 — permission denied adalah hasil belajar yang diharapkan
            return {"ok": False, "error": f"{type(exc).__name__}: {str(exc).splitlines()[0]}", "stage": "db"}
    finally:
        raw.rollback()
        raw.close()


def to_df(res: dict):
    """Hasil run_readonly → DataFrame (kosong bila gagal)."""
    import pandas as pd
    if not res.get("ok"):
        return pd.DataFrame()
    return pd.DataFrame(res["rows"], columns=res["columns"])


def near(a, b, rel: float = 1e-6) -> bool:
    """Perbandingan angka dengan toleransi relatif (sama dengan cek.dekat)."""
    if a is None or b is None:
        return False
    return abs(float(a) - float(b)) <= rel * max(1.0, abs(float(b)))


# ------------------------------------------------------------------------------------- M2.2 (grand total)
M22_REQUIRED = {"product_line", "claim_count", "total_claimed"}
M22_REFERENCE_TOTAL = ("SELECT count(*) AS n, sum(claimed_amount) AS amt FROM warehouse.fact_claim "
                       "WHERE submission_date_key >= 20260101 AND submission_date_key < 20270101")
# Enhanced validation: expected per product_line, diturunkan langsung dari business requirement
# ("klaim yang diajukan tahun 2026, per product_line"). LEFT JOIN agar klaim tanpa produk valid tetap terlihat
# sebagai grup NULL, bukan hilang diam-diam.
M22_REFERENCE_GROUPS = ("SELECT pr.product_line, count(*) AS claim_count, sum(f.claimed_amount) AS total_claimed "
                        "FROM warehouse.fact_claim f LEFT JOIN warehouse.dim_product pr ON pr.product_key = f.product_key "
                        "WHERE f.submission_date_key >= 20260101 AND f.submission_date_key < 20270101 "
                        "GROUP BY pr.product_line")


def m22_basic(res: dict) -> list[dict]:
    """Tiga baris tabel perbandingan yang SAMA logikanya dengan cek_m2 (kolom output, jumlah klaim, total)."""
    ref = run_readonly(M22_REFERENCE_TOTAL)
    ref_n, ref_amt = (ref["rows"][0] if ref.get("ok") else (None, None))
    rows = []
    cols = set(res.get("columns", [])) if res.get("ok") else set()
    rows.append({"Validation": "Output columns", "AI Result": ", ".join(sorted(cols)) or "—",
                 "Reference Result": ", ".join(sorted(M22_REQUIRED)),
                 "Status": "PASS" if M22_REQUIRED <= cols else "FAIL"})
    if res.get("ok") and M22_REQUIRED <= cols:
        df = to_df(res)
        n, amt = float(df["claim_count"].fillna(0).sum()), float(df["total_claimed"].fillna(0).sum())
    else:
        n = amt = None
    rows.append({"Validation": "Claim count (grand total)", "AI Result": n, "Reference Result": ref_n,
                 "Status": "PASS" if near(n, ref_n) else "FAIL"})
    rows.append({"Validation": "Total claimed amount (grand total)", "AI Result": amt,
                 "Reference Result": float(ref_amt or 0) if ref_amt is not None else None,
                 "Status": "PASS" if near(amt, float(ref_amt or 0)) else "FAIL"})
    return rows


def m22_enhanced(res: dict) -> dict:
    """Enhanced validation (BUKAN bagian cek.py): per-group reconciliation, grup hilang/ekstra/duplikat,
    kardinalitas, dan grup NULL. Return dict berisi tabel per grup dan daftar pemeriksaan."""
    import pandas as pd
    exp = to_df(run_readonly(M22_REFERENCE_GROUPS))
    checks = []
    if not res.get("ok") or not M22_REQUIRED <= set(res["columns"]):
        return {"checks": [{"check": "Prasyarat", "status": "FAIL",
                            "detail": "SQL gagal atau kolom wajib tidak ada — enhanced validation tidak dijalankan"}],
                "per_group": pd.DataFrame()}
    act = to_df(res)[["product_line", "claim_count", "total_claimed"]]
    dup = act["product_line"].duplicated(keep=False)
    checks.append({"check": "Tidak ada grup duplikat (grain 1 baris per product_line)",
                   "status": "PASS" if not dup.any() else "FAIL",
                   "detail": f"duplikat: {sorted(act.loc[dup, 'product_line'].astype(str).unique())}" if dup.any() else ""})
    e_keys = set(exp["product_line"].astype(str)) if not exp.empty else set()
    a_keys = set(act["product_line"].astype(str))
    missing, extra = sorted(e_keys - a_keys), sorted(a_keys - e_keys)
    checks.append({"check": "Tidak ada grup yang hilang", "status": "PASS" if not missing else "FAIL",
                   "detail": ", ".join(missing)})
    checks.append({"check": "Tidak ada grup ekstra", "status": "PASS" if not extra else "FAIL",
                   "detail": ", ".join(extra)})
    checks.append({"check": "Kardinalitas (jumlah baris = jumlah grup expected)",
                   "status": "PASS" if len(act) == len(exp) else "FAIL", "detail": f"{len(act)} vs {len(exp)}"})
    g_act = act.assign(product_line=act["product_line"].astype(str)).groupby("product_line", dropna=False).sum()
    g_exp = exp.assign(product_line=exp["product_line"].astype(str)).set_index("product_line")
    per = g_exp.join(g_act, how="outer", lsuffix="_expected", rsuffix="_ai").reset_index()
    per["status"] = [
        "PASS" if near(r.claim_count_ai, r.claim_count_expected) and near(r.total_claimed_ai, r.total_claimed_expected)
        else "FAIL" for r in per.itertuples()]
    checks.append({"check": "Per-group reconciliation (count & amount per product_line)",
                   "status": "PASS" if (per["status"] == "PASS").all() else "FAIL",
                   "detail": f"{(per['status'] == 'FAIL').sum()} grup tidak cocok"})
    return {"checks": checks, "per_group": per}


def load_pairs() -> list[dict]:
    """Manifest wrong_vs_correct/pairs.yaml + isi file SQL salah/benar."""
    import yaml
    from app_common import ROOT
    d = ROOT / "05_AI_Assisted_SQL" / "sql" / "wrong_vs_correct"
    pairs = yaml.safe_load((d / "pairs.yaml").read_text(encoding="utf-8")) or []
    for p in pairs:
        for k in ("wrong", "correct"):
            f = d / p[k]
            p[f"{k}_sql"] = f.read_text(encoding="utf-8") if f.exists() else ""
    return pairs


def check_value(res: dict, pair: dict):
    """Nilai yang dibandingkan untuk satu pasangan (check_column, opsional check_aggregate=sum)."""
    if not res.get("ok") or pair.get("check_column") not in res["columns"]:
        return None
    i = res["columns"].index(pair["check_column"])
    vals = [r[i] for r in res["rows"]]
    if pair.get("check_aggregate") == "sum":
        return sum(v or 0 for v in vals)
    return vals[0] if vals else None
