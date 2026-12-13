"""cek.py — pemeriksa otomatis praktikum per modul.

Pemakaian (dari root proyek):
    python 17_Praktikum/cek.py M1            # periksa hasil kerja Anda (folder latihan/)
    python 17_Praktikum/cek.py M1 --kunci    # (trainer) periksa kunci jawaban
    python 17_Praktikum/cek.py semua
    python 17_Praktikum/cek.py M2 --json out.json   # + hasil terstruktur (dipakai Streamlit)

Status: ✅ LULUS · ❌ GAGAL (ada petunjuk) · ⏭️ LEWATI (tidak berlaku di jalur/OS Anda, mis. Airflow di Windows).
Pemeriksa hanya MEMBACA database (transaksi read-only / ROLLBACK), kecuali dinyatakan lain.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import re
import shutil
import subprocess
import sys
import urllib.request
from decimal import Decimal
from pathlib import Path

import _labkit
from _labkit import HERE, MODUL, ROOT, Laporan, baca_sql, masih_todo, muat_modul


# ----------------------------------------------------------------------------------------------- helpers DB
def _db():
    """Kembalikan engine SQLAlchemy proyek (import lambat agar cek.py tetap bisa start walau msig_de bermasalah)."""
    from msig_de.db import get_engine
    return get_engine()


def _num(v):
    """Ubah Decimal/int/float menjadi float agar hasil query mudah dibandingkan; bool dan tipe lain dikembalikan apa adanya."""
    return float(v) if isinstance(v, (Decimal, int, float)) and not isinstance(v, bool) else v


def jalankan_readonly(sql: str, role: str, params: dict | None = None) -> dict:
    """Jalankan SQL (boleh multi-statement) sebagai role tertentu dalam transaksi READ ONLY, lalu ROLLBACK."""
    raw = _db().raw_connection()
    try:
        cur = raw.cursor()
        cur.execute("BEGIN ISOLATION LEVEL REPEATABLE READ READ ONLY")
        cur.execute(f"SET LOCAL ROLE {role}")
        try:
            cur.execute(sql, params) if params else cur.execute(sql)
            if cur.description is None:
                return {"ok": False, "error": "query tidak mengembalikan baris (bukan SELECT?)"}
            cols = [d[0] for d in cur.description]
            rows = [[_num(v) for v in r] for r in cur.fetchall()]
            return {"ok": True, "columns": cols, "rows": rows}
        except Exception as exc:  # noqa: BLE001
            return {"ok": False, "error": f"{type(exc).__name__}: {str(exc).splitlines()[0]}"}
    finally:
        raw.rollback()
        raw.close()


def coba_sebagai(role: str, sql: str) -> tuple[bool, str]:
    """Coba operasi sebagai role (untuk uji allow/deny). Selalu ROLLBACK. Return (berhasil, pesan)."""
    raw = _db().raw_connection()
    try:
        cur = raw.cursor()
        cur.execute(f"SET ROLE {role}")
        try:
            cur.execute(sql)
            return True, "OK"
        except Exception as exc:  # noqa: BLE001
            return False, str(exc).splitlines()[0]
    finally:
        raw.rollback()
        raw.close()


def q1(sql: str, params: dict | None = None):
    """Jalankan query dan kembalikan satu nilai skalar (pembungkus msig_de.db.scalar)."""
    from msig_de.db import scalar
    return scalar(sql, params)


def qdf(sql: str, params: dict | None = None):
    """Jalankan query dan kembalikan hasilnya sebagai DataFrame (pembungkus msig_de.db.read_sql)."""
    from msig_de.db import read_sql
    return read_sql(sql, params)


def kolom(res: dict, nama: str) -> list:
    """Ambil semua nilai satu kolom (berdasarkan nama) dari hasil jalankan_readonly()."""
    i = res["columns"].index(nama)
    return [r[i] for r in res["rows"]]


def dekat(a, b, rel=1e-6) -> bool:
    """Bandingkan dua angka dengan toleransi relatif `rel`; False bila salah satunya None."""
    if a is None or b is None:
        return False
    return abs(float(a) - float(b)) <= rel * max(1.0, abs(float(b)))


def file_ada(path: Path) -> bool:
    """True bila file ada dan tidak kosong."""
    return path.exists() and path.stat().st_size > 0


def cek_template(lap: Laporan, path: Path, nama: str) -> None:
    """Catat LULUS bila lembar kerja markdown peserta sudah tidak berisi penanda TODO."""
    sisa = masih_todo(path)
    lap.cek(nama, not sisa, "terisi" if not sisa else f"{len(sisa)} baris masih TODO",
            f"lengkapi {path.relative_to(ROOT)} lalu hapus kata TODO")


def http_ok(url: str, timeout: float = 3.0) -> bool:
    """True bila URL lokal merespons HTTP 2xx dalam `timeout` detik; semua error dianggap False."""
    try:
        with urllib.request.urlopen(url, timeout=timeout) as r:  # noqa: S310 (localhost saja)
            return 200 <= r.status < 300
    except Exception:  # noqa: BLE001
        return False


def http_json(url: str, timeout: float = 5.0):
    """Ambil URL dan parse respons sebagai JSON (error tidak ditangkap, ditangani pemanggil)."""
    with urllib.request.urlopen(url, timeout=timeout) as r:  # noqa: S310
        return json.loads(r.read().decode())


# ------------------------------------------------------------------------- referensi independen (bukan dari kunci/)
# Paket peserta TIDAK berisi folder kunci/, jadi pemeriksa membawa perhitungan referensinya sendiri.
def _ref_late_reporting(d):
    """Hitung referensi independen untuk rule CLM_LATE_REPORTING (dipakai membandingkan hasil latihan M3.3)."""
    import pandas as pd
    return (pd.to_datetime(d["submission_date"]) - pd.to_datetime(d["incident_date"])).dt.days > 14


def _ref_zscore(df, window: int = 7, threshold: float = 3.0):
    """Hitung referensi independen detektor z-score M3.4, agar pemeriksa tidak bergantung pada folder kunci/."""
    import numpy as np
    out = df.sort_values("batch_date").reset_index(drop=True).copy()
    cnt = out["claim_count"].astype(float)
    prev = cnt.shift(1).rolling(window, min_periods=window)
    out["rata_rata"], out["std"] = prev.mean(), prev.std().replace(0, np.nan)
    out["zscore"] = (cnt - out["rata_rata"]).abs() / out["std"]
    out["anomali"] = (out["zscore"] > threshold).fillna(False)
    return out


REF_M4 = {
    "m4_q1_success_rate.sql": """SELECT run_type, count(*) AS total_run, count(*) FILTER (WHERE status = 'SUCCESS') AS run_sukses,
        round(100.0 * count(*) FILTER (WHERE status = 'SUCCESS') / NULLIF(count(*), 0), 1) AS success_rate_pct
        FROM monitoring.pipeline_runs GROUP BY run_type ORDER BY run_type""",
    "m4_q2_top_dq_rules.sql": """SELECT rule_id, table_name, sum(failed_rows) AS total_failed_rows FROM monitoring.dq_results
        WHERE severity IN ('ERROR', 'CRITICAL') GROUP BY rule_id, table_name ORDER BY total_failed_rows DESC, rule_id LIMIT 5""",
    "m4_q3_freshness.sql": """SELECT table_name, last_updated_at, round((extract(epoch FROM now() - committed_at) / 3600)::numeric, 1)
        AS umur_jam FROM monitoring.watermarks ORDER BY table_name""",
}


# ----------------------------------------------------------------------------------------------------- M1
def cek_m1(d: Path) -> int:
    """Periksa hasil Lab M1: data source, full/incremental load, rekonsiliasi, watermark, dan latihan M1.4.

    Query latihan dijalankan pada data nyata dengan watermark tepat di tengah ties, lalu dibandingkan dengan
    query referensi (baris hilang, baris di luar :upper, urutan/duplikat). Mengembalikan exit code ringkas().
    """
    lap = Laporan("M1 Data Engineering Fundamentals")
    try:
        n = q1("SELECT count(*) FROM source.claims")
    except Exception as exc:  # noqa: BLE001
        lap.error("Koneksi database & schema source", exc, "selesaikan 00_Persiapan lalu exercise M1.1 (LAB M1)")
        return lap.ringkas()
    lap.cek("Data source dimuat", n > 0, f"source.claims = {n:,} baris", "exercise M1.1 (step03_load_source_data.py)")
    full = qdf("SELECT run_id, status FROM monitoring.pipeline_runs WHERE run_type='FULL' ORDER BY started_at DESC LIMIT 1")
    ok_full = lap.cek("Full load SUCCESS", len(full) and full.status[0] == "SUCCESS",
                      full.status[0] if len(full) else "belum ada run FULL", "exercise M1.2 (step04_full_load.py)")
    if ok_full:
        rec = qdf("SELECT table_name, status FROM monitoring.reconciliation WHERE run_id = :r", {"r": full.run_id[0]})
        lap.cek("Rekonsiliasi full load PASS semua tabel", len(rec) and (rec.status == "PASS").all(),
                f"{int((rec.status == 'PASS').sum())}/{len(rec)} tabel PASS")
    inc = qdf("""SELECT r.run_id, t.rows_out FROM monitoring.pipeline_runs r
                 JOIN monitoring.task_runs t ON t.run_id = r.run_id AND t.task_id = 'incremental_extract' AND t.status = 'SUCCESS'
                 WHERE r.run_type = 'INCREMENTAL' AND r.status = 'SUCCESS' ORDER BY r.started_at""")
    lap.cek("Incremental load SUCCESS dengan data baru", len(inc) and (inc.rows_out > 0).any(),
            f"{int((inc.rows_out > 0).sum())} run incremental dengan data baru", "exercise M1.3 (step05 --simulate 1)")
    lap.cek("Rerun idempoten (0 baris diekstrak)", len(inc) and (inc.rows_out == 0).any(),
            "ada run dengan 0 baris" if len(inc) and (inc.rows_out == 0).any() else "belum ada",
            "exercise M1.3 (step05 --rerun)")
    lap.cek("Watermark ter-commit", (q1("SELECT count(*) FROM monitoring.watermarks") or 0) > 0)

    # Latihan watermark
    try:
        mod = muat_modul(d / "m1_watermark.py")
        sql = mod.query_incremental("claims", "claim_id")
        tie = qdf("""SELECT updated_at, min(claim_id) AS pk, count(*) AS n FROM source.claims
                     GROUP BY updated_at HAVING count(*) > 1 ORDER BY updated_at OFFSET 10 LIMIT 1""")
        if tie.empty:
            lap.lewati("Latihan watermark: uji ties", "tidak ada updated_at kembar di data Anda")
        else:
            upper = q1("SELECT percentile_disc(0.9) WITHIN GROUP (ORDER BY updated_at) FROM source.claims")
            p = {"wm_ts": tie.updated_at[0].to_pydatetime(), "wm_pk": int(tie.pk[0]), "upper": upper}
            from sqlalchemy import text
            with _db().connect() as c:
                c.exec_driver_sql("SET TRANSACTION READ ONLY")
                c.exec_driver_sql("SET LOCAL ROLE msig_source_reader")
                expected = [r[0] for r in c.execute(text(
                    "SELECT claim_id FROM source.claims WHERE (updated_at, claim_id) > (:wm_ts, :wm_pk) "
                    "AND updated_at <= :upper ORDER BY updated_at, claim_id"), p)]
                got_rows = c.execute(text(sql), p).mappings().all()
                c.rollback()
            got = [r["claim_id"] for r in got_rows]
            hilang, ekstra = len(set(expected) - set(got)), len(set(got) - set(expected))
            lap.cek("Latihan M1.4: tidak ada baris hilang (ties)", hilang == 0, f"{hilang} baris hilang",
                    "baris dengan updated_at SAMA dengan watermark tapi pk lebih besar harus ikut — pakai (updated_at, pk) > (:wm_ts, :wm_pk)")
            lap.cek("Latihan M1.4: tidak melewati batas atas :upper", ekstra == 0, f"{ekstra} baris di luar rentang",
                    "tambahkan AND updated_at <= :upper")
            lap.cek("Latihan M1.4: tidak ada duplikat & urutan stabil", got == expected,
                    "urutan sama persis" if got == expected else "urutan/duplikat berbeda", "ORDER BY updated_at, pk")
    except Exception as exc:  # noqa: BLE001
        lap.error("Latihan M1.4 (m1_watermark.py)", exc, "pastikan fungsi mengembalikan string SQL yang valid")

    s = ROOT / "15_Execution_Evidence" / "04_streaming" / "streaming_demo_results.json"
    if s.exists():
        chk = json.loads(s.read_text()).get("checks", {})
        lap.cek("Demo streaming dijalankan (tanpa loss/duplikat)", bool(chk) and all(chk.values()),
                f"{sum(chk.values())}/{len(chk)} cek")
    else:
        lap.cek("Demo streaming dijalankan", False, "belum ada hasil", "exercise M1.3 (run_streaming_demo.py)")
    cek_template(lap, d / "m1_arsitektur.md", "Lembar kerja arsitektur (m1_arsitektur.md)")
    return lap.ringkas()


# ----------------------------------------------------------------------------------------------------- M2
PAIRS = {"m2_perbaiki_02_fanout.sql": "02", "m2_perbaiki_03_null.sql": "03", "m2_perbaiki_05_tanggal.sql": "05"}
PETUNJUK_M2 = {"02": "jangan join dua tabel fakta baris-ke-baris; agregasi masing-masing dulu ke product_key",
               "03": "NULL <> 'X' hasilnya NULL (bukan TRUE) — pakai IS DISTINCT FROM",
               "05": "pakai TIMESTAMPTZ eksplisit +07 dan rentang setengah-terbuka >= awal AND < awal bulan berikutnya"}


def cek_m2(d: Path) -> int:
    """Periksa Lab M2: metadata aman untuk AI, SQL dari AI (M2.2), perbaikan SQL (M2.3), dan optimasi (M2.4).

    Semua SQL peserta dijalankan read-only sebagai msig_analyst / msig_source_reader dan dibandingkan dengan
    perhitungan referensi; M2.4 juga memeriksa EXPLAIN ANALYZE apakah planner memakai index.
    """
    import yaml
    lap = Laporan("M2 AI-Assisted SQL Engineering")
    meta = ROOT / "05_AI_Assisted_SQL" / "ai_workspace" / "approved_metadata" / "database_schema.json"
    lap.cek("Metadata aman untuk AI sudah diekstrak", file_ada(meta), str(meta.relative_to(ROOT)),
            "exercise M2.1 (step06_extract_metadata.py)")
    if file_ada(meta):
        teks = meta.read_text(encoding="utf-8")
        bocor = re.findall(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}|\b\d{16}\b", teks)
        lap.cek("Metadata untuk AI tidak memuat email/NIK", not bocor, f"{len(bocor)} temuan")

    # M2.2 SQL dari AI
    try:
        res = jalankan_readonly(baca_sql(d / "m2_sql_dari_ai.sql"), "msig_analyst")
        ref = qdf("SELECT count(*) AS n, sum(claimed_amount) AS amt FROM warehouse.fact_claim "
                  "WHERE submission_date_key >= 20260101 AND submission_date_key < 20270101")
        if not res["ok"]:
            lap.cek("Latihan M2.2: SQL dari AI bisa dijalankan sebagai msig_analyst", False, res["error"],
                    "permission denied = AI memakai tabel/kolom yang tidak diizinkan; pakai schema warehouse")
        else:
            cols = set(res["columns"])
            need = {"product_line", "claim_count", "total_claimed"}
            if lap.cek("Latihan M2.2: kolom output sesuai", need <= cols, f"kolom: {sorted(cols)}",
                       "minta AI memakai alias product_line, claim_count, total_claimed"):
                n, amt = sum(kolom(res, "claim_count")), sum(v or 0 for v in kolom(res, "total_claimed"))
                lap.cek("Latihan M2.2: total cocok dengan perhitungan independen",
                        dekat(n, ref.n[0]) and dekat(amt, float(ref.amt[0] or 0)),
                        f"AI: {int(n):,} klaim / {amt:,.0f} · referensi: {int(ref.n[0]):,} / {float(ref.amt[0] or 0):,.0f}",
                        "cek filter tahun 2026 (submission_date_key) dan grain 1 baris per product_line")
    except Exception as exc:  # noqa: BLE001
        lap.error("Latihan M2.2 (m2_sql_dari_ai.sql)", exc)

    # M2.3 perbaiki SQL
    pairs = {p["id"]: p for p in yaml.safe_load((ROOT / "05_AI_Assisted_SQL/sql/wrong_vs_correct/pairs.yaml").read_text())}
    for fname, pid in PAIRS.items():
        p = pairs[pid]
        try:
            res = jalankan_readonly(baca_sql(d / fname), "msig_analyst")
            ref = jalankan_readonly(p["reference_sql"], "msig_analyst")["rows"][0][0]
            if not res["ok"]:
                lap.cek(f"Latihan M2.3 {fname}", False, res["error"])
                continue
            if p["check_column"] not in res["columns"]:
                lap.cek(f"Latihan M2.3 {fname}", False, f"kolom {p['check_column']} tidak ada", "jangan ubah alias kolom")
                continue
            vals = kolom(res, p["check_column"])
            v = sum(x or 0 for x in vals) if p.get("check_aggregate") == "sum" else vals[0]
            lap.cek(f"Latihan M2.3 {fname} ({p['title']})", dekat(v, ref),
                    f"hasil {v:,.2f} · seharusnya {ref:,.2f}", PETUNJUK_M2[pid])
        except Exception as exc:  # noqa: BLE001
            lap.error(f"Latihan M2.3 {fname}", exc)

    # M2.4 optimasi
    try:
        base_sql = ("SELECT count(*) AS claims_updated FROM source.claims "
                    "WHERE (updated_at AT TIME ZONE 'Asia/Jakarta')::date = DATE '2026-06-15'")
        mine = baca_sql(d / "m2_optimasi.sql")
        r_base = jalankan_readonly(base_sql, "msig_source_reader")
        r_mine = jalankan_readonly(mine, "msig_source_reader")
        if not r_mine["ok"]:
            lap.cek("Latihan M2.4: query optimasi berjalan", False, r_mine["error"])
        else:
            lap.cek("Latihan M2.4: hasil sama dengan query awal", r_mine["rows"][0][0] == r_base["rows"][0][0],
                    f"{r_mine['rows'][0][0]} vs {r_base['rows'][0][0]}", "batas tanggal / zona waktu berbeda")
            body = re.sub(r"--[^\n]*", "", mine).strip().rstrip(";")
            plan = jalankan_readonly(f"EXPLAIN (ANALYZE, FORMAT JSON) {body}", "msig_source_reader")
            plan_b = jalankan_readonly(f"EXPLAIN (ANALYZE, FORMAT JSON) {base_sql}", "msig_source_reader")
            pj = json.dumps(plan["rows"][0][0]) if plan["ok"] else ""
            t_m = plan["rows"][0][0][0]["Execution Time"] if plan["ok"] else None
            t_b = plan_b["rows"][0][0][0]["Execution Time"] if plan_b["ok"] else None
            pakai_index = "Index" in pj and "Seq Scan" not in pj
            lap.cek("Latihan M2.4: planner memakai index (bukan Seq Scan)", pakai_index,
                    f"waktu eksekusi {t_m:.2f} ms vs awal {t_b:.2f} ms" if t_m and t_b else "",
                    "jangan bungkus kolom updated_at dengan fungsi/cast — bandingkan kolom langsung dengan rentang TIMESTAMPTZ")
    except Exception as exc:  # noqa: BLE001
        lap.error("Latihan M2.4 (m2_optimasi.sql)", exc)
    return lap.ringkas()


# ----------------------------------------------------------------------------------------------------- M3
def cek_m3(d: Path) -> int:
    """Periksa Lab M3: profiling, checklist DQ, rule baru (M3.3), detektor z-score (M3.4), dan model anomali.

    Detektor diuji dua kali: hasil harus sama dengan referensi, dan mengubah hari TERAKHIR tidak boleh mengubah
    hasil hari-hari sebelumnya (uji look-ahead).
    """
    lap = Laporan("M3 Data Quality & Anomaly Detection")
    prof = list((ROOT / "06_Data_Quality_Anomaly_Detection/outputs/profiling").glob("*.html"))
    lap.cek("Laporan YData Profiling dibuat", len(prof) > 0, f"{len(prof)} file HTML", "exercise M3.1 (step08_profile_data.py)")
    chk = ROOT / "06_Data_Quality_Anomaly_Detection/outputs/dq/data_quality_checklist.md"
    lap.cek("Data quality checklist dibuat", file_ada(chk), str(chk.relative_to(ROOT)), "exercise M3.2 (step10_validate_data_quality.py)")

    # M3.3 rule baru
    try:
        from msig_de.etl import read_stg
        from msig_de.db import role_session
        from msig_de.quality import Rule
        mine = muat_modul(d / "m3_rule_baru.py", "rule_peserta").RULES_TAMBAHAN
        rule = next((r for r in mine if isinstance(r, Rule) and r.rule_id == "CLM_LATE_REPORTING"), None)
        if lap.cek("Latihan M3.3: rule CLM_LATE_REPORTING terdefinisi", rule is not None):
            lap.cek("Latihan M3.3: severity WARNING + action RECORD (tidak di-quarantine)",
                    rule.severity == "WARNING" and rule.action == "RECORD", f"{rule.severity}/{rule.action}",
                    "klaim terlambat bukan data salah → jangan ERROR/QUARANTINE")
            run_id = q1("""SELECT r.run_id FROM monitoring.pipeline_runs r WHERE EXISTS
                           (SELECT 1 FROM staging.stg_claims s WHERE s._run_id = r.run_id) ORDER BY r.started_at DESC LIMIT 1""")
            with role_session("msig_staging_processor") as conn:
                df = read_stg(conn, "claims", run_id)
            f_mine = rule.check(df, {}).fillna(False).astype(bool)
            f_key = _ref_late_reporting(df).fillna(False).astype(bool)
            lap.cek("Latihan M3.3: hasil rule benar pada data staging", f_mine.equals(f_key),
                    f"gagal: {int(f_mine.sum())} baris · seharusnya {int(f_key.sum())} (dari {len(df):,}, run {run_id})",
                    "(submission_date - incident_date) dalam hari > 14; konversi dulu dengan pd.to_datetime")
            n_pipe = q1("SELECT count(*) FROM monitoring.dq_results WHERE rule_id = 'CLM_LATE_REPORTING'")
            lap.cek("Latihan M3.3: rule ikut dievaluasi pipeline (monitoring.dq_results)", (n_pipe or 0) > 0,
                    f"{n_pipe} baris hasil", "exercise M3.3 Langkah 4: set MSIG_EXTRA_RULES di .env, lalu jalankan incremental")
    except Exception as exc:  # noqa: BLE001
        lap.error("Latihan M3.3 (m3_rule_baru.py)", exc)

    # M3.4 detektor
    try:
        import pandas as pd
        bm = qdf("SELECT batch_date, claim_count FROM monitoring.batch_metrics ORDER BY batch_date")
        mine = muat_modul(d / "m3_detektor.py", "det_peserta").deteksi_zscore
        key = _ref_zscore
        a, b = mine(bm.copy()), key(bm.copy())
        sama = a["anomali"].astype(bool).tolist() == b["anomali"].astype(bool).tolist()
        hari = b.loc[b["anomali"].astype(bool), "batch_date"].astype(str).tolist()
        lap.cek("Latihan M3.4: hari anomali sesuai", sama,
                f"Anda: {int(a['anomali'].sum())} hari · seharusnya {len(hari)} hari", "baseline = window hari SEBELUMNYA (shift(1))")
        # uji look-ahead: ubah hari TERAKHIR jadi ekstrem → hasil hari-hari sebelumnya tidak boleh berubah
        bm2 = bm.copy()
        bm2.loc[bm2.index[-1], "claim_count"] = int(bm2["claim_count"].max() * 50 + 1000)
        a2 = mine(bm2)
        stabil = a["anomali"].astype(bool).iloc[:-1].tolist() == a2["anomali"].astype(bool).iloc[:-1].tolist() and \
            pd.Series(a["rata_rata"]).iloc[:-1].fillna(-1).round(6).tolist() == pd.Series(a2["rata_rata"]).iloc[:-1].fillna(-1).round(6).tolist()
        lap.cek("Latihan M3.4: tanpa look-ahead (masa depan tidak memengaruhi masa lalu)", stabil, "",
                "jangan memakai mean/std seluruh data; gunakan rolling pada data yang di-shift")
        if sama and hari:
            print(f"   hari anomali (z-score MA, window 7): {', '.join(hari[:10])}{' …' if len(hari) > 10 else ''}")
    except Exception as exc:  # noqa: BLE001
        lap.error("Latihan M3.4 (m3_detektor.py)", exc)

    act = qdf("SELECT model_type, model_version FROM governance.model_registry "
              "WHERE model_name = 'batch_anomaly_iforest' AND status = 'ACTIVE'")
    lap.cek("Model anomali (Isolation Forest) dilatih & ACTIVE", len(act) == 1,
            act.model_version[0] if len(act) else "belum ada", "exercise M3.5 (step11 --activate)")
    n_res = q1("SELECT count(*) FROM monitoring.anomaly_results")
    lap.cek("Anomaly inference menghasilkan skor", (n_res or 0) > 0, f"{n_res} baris", "exercise M3.6 (step12_detect_anomaly.py)")
    return lap.ringkas()


# ----------------------------------------------------------------------------------------------------- M4
def _aman_eval_angka(s: str) -> float | None:
    """Evaluasi ekspresi aritmetika sederhana (mis. 26 * 3600) dari expr alert dengan aman.

    Hanya digit, spasi, titik, *, +, kurung, dan e yang diizinkan, dan eval tanpa builtins; selain itu None.
    """
    s = s.strip()
    if not re.fullmatch(r"[\d\s.*+()e]+", s):
        return None
    try:
        return float(eval(s, {"__builtins__": {}}, {}))  # noqa: S307 — hanya digit & operator aritmetika
    except Exception:  # noqa: BLE001
        return None


def cek_m4(d: Path) -> int:
    """Periksa Lab M4: query monitoring (M4.2), alert rule Prometheus (M4.3), konsep dashboard, dan tool Jalur Lengkap.

    Exporter/Prometheus/Grafana yang tidak berjalan dicatat LEWATI, bukan GAGAL (opsional di Jalur Inti).
    """
    import yaml
    lap = Laporan("M4 Pipeline Reliability")
    for f in ("m4_q1_success_rate.sql", "m4_q2_top_dq_rules.sql", "m4_q3_freshness.sql"):
        try:
            mine = jalankan_readonly(baca_sql(d / f), "msig_monitoring_viewer")
            key = jalankan_readonly(REF_M4[f], "msig_monitoring_viewer")
            if not mine["ok"]:
                lap.cek(f"Latihan M4.2 {f}", False, mine["error"])
                continue
            if mine["columns"] != key["columns"]:
                lap.cek(f"Latihan M4.2 {f}", False, f"kolom {mine['columns']} ≠ {key['columns']}", "ikuti nama & urutan kolom WAJIB")
                continue
            if f == "m4_q3_freshness.sql":   # umur_jam bergantung now(): toleransi 0.2 jam
                ok = len(mine["rows"]) == len(key["rows"]) and all(
                    a[:2] == b[:2] and abs(float(a[2]) - float(b[2])) <= 0.2 for a, b in zip(mine["rows"], key["rows"]))
            else:
                ok = mine["rows"] == key["rows"]
            lap.cek(f"Latihan M4.2 {f}", ok, f"{len(mine['rows'])} baris" + ("" if ok else f" · seharusnya {len(key['rows'])} baris, cek nilai/urutan"))
        except Exception as exc:  # noqa: BLE001
            lap.error(f"Latihan M4.2 {f}", exc)

    # M4.3 alert rule
    expr = None
    try:
        doc = yaml.safe_load((d / "m4_alert_rule.yml").read_text(encoding="utf-8"))
        rule = doc["groups"][0]["rules"][0]
        expr = str(rule.get("expr", ""))
        lap.cek("Latihan M4.3: YAML valid & field lengkap", all(k in rule for k in ("alert", "expr", "for", "labels", "annotations"))
                and "TODO" not in json.dumps(rule), rule.get("alert"), "isi expr, labels.severity, annotations.summary")
        lap.cek("Latihan M4.3: severity warning/critical", rule.get("labels", {}).get("severity") in ("warning", "critical"),
                str(rule.get("labels", {}).get("severity")))
        from msig_de.exporter import PipelineCollector
        nama_metrik = {m.name for m in PipelineCollector().collect()}
        dipakai = set(re.findall(r"msig_[a-z_]+", expr))
        lap.cek("Latihan M4.3: metrik di expr benar-benar ada di exporter", bool(dipakai) and dipakai <= nama_metrik,
                ", ".join(sorted(dipakai)) or "tidak ada metrik msig_", "gunakan msig_watermark_age_seconds")
        m = re.search(r"msig_watermark_age_seconds(?:\{[^}]*\})?\s*>\s*([^\n]+)", expr)
        ambang = _aman_eval_angka(m.group(1)) if m else None
        lap.cek("Latihan M4.3: ambang = 26 jam", ambang is not None and math.isclose(ambang, 26 * 3600),
                f"{ambang:.0f} detik" if ambang else "tidak terbaca", "26 jam = 26 * 3600 detik")
        if shutil.which("promtool"):
            p = subprocess.run(["promtool", "check", "rules", str(d / "m4_alert_rule.yml")], capture_output=True, text=True)
            lap.cek("Latihan M4.3: promtool check rules", p.returncode == 0, (p.stdout + p.stderr).strip().splitlines()[-1][:120])
        else:
            lap.lewati("promtool check rules", "promtool tidak terpasang (opsional)")
    except Exception as exc:  # noqa: BLE001
        lap.error("Latihan M4.3 (m4_alert_rule.yml)", exc)

    cek_template(lap, d / "m4_dashboard_konsep.md", "Konsep dashboard (m4_dashboard_konsep.md)")

    # Jalur lengkap: exporter / Prometheus / Grafana (opsional)
    port = os.getenv("EXPORTER_PORT", "9108")
    if http_ok(f"http://127.0.0.1:{port}/metrics"):
        lap.cek("Exporter /metrics aktif", True, f"http://127.0.0.1:{port}/metrics")
    else:
        lap.lewati("Exporter /metrics", "tidak berjalan (exercise M4.5, Jalur Lengkap)")
    if http_ok("http://127.0.0.1:9090/-/healthy"):
        try:
            tg = http_json("http://127.0.0.1:9090/api/v1/targets")["data"]["activeTargets"]
            up = [t for t in tg if t["health"] == "up"]
            lap.cek("Prometheus: semua target UP", len(up) == len(tg) and tg, f"{len(up)}/{len(tg)} UP")
            if expr and "TODO" not in expr:
                import urllib.parse
                r = http_json("http://127.0.0.1:9090/api/v1/query?query=" + urllib.parse.quote(expr))
                lap.cek("Prometheus: expr alert Anda valid (PromQL)", r.get("status") == "success",
                        f"{len(r['data']['result'])} seri cocok saat ini")
            rules = http_json("http://127.0.0.1:9090/api/v1/rules")["data"]["groups"]
            nama = {r["name"] for g in rules for r in g["rules"]}
            if "StaleWarehouseData" in nama:
                lap.cek("Prometheus: rule StaleWarehouseData dimuat", True)
            else:
                lap.lewati("Prometheus: rule StaleWarehouseData dimuat", "belum disalin ke 13_Infrastructure/prometheus/praktikum_rules.yml (exercise M4.5, opsional)")
        except Exception as exc:  # noqa: BLE001
            lap.error("Prometheus API", exc)
    else:
        lap.lewati("Prometheus", "tidak berjalan (Jalur Lengkap)")
    if http_ok("http://127.0.0.1:3000/api/health"):
        lap.cek("Grafana aktif", True, "http://127.0.0.1:3000")
    else:
        lap.lewati("Grafana", "tidak berjalan (Jalur Lengkap)")
    return lap.ringkas()


# ----------------------------------------------------------------------------------------------------- M5
KASUS_LLM = [
    ("JSON valid", json.dumps({"incident_summary": "Gate FAIL karena claimed_amount negatif", "severity": "HIGH",
                               "possible_root_causes": ["feed klaim mengirim nilai negatif"],
                               "recommended_investigation": ["cek file feed hari ini"], "human_review_required": True}),
     "terima", None),
    ("dibungkus ```json + teks pengantar",
     "Berikut analisis saya:\n```json\n" + json.dumps({"incident_summary": "Volume klaim turun ke nol hari ini",
                                                        "severity": "CRITICAL", "possible_root_causes": ["batch tidak terkirim"],
                                                        "recommended_investigation": ["cek job upstream"],
                                                        "human_review_required": True}) + "\n```", "terima", None),
    ("human_review_required=false", json.dumps({"incident_summary": "Retry berhasil setelah timeout koneksi", "severity": "LOW",
                                                "possible_root_causes": ["jaringan"], "recommended_investigation": ["lihat log"],
                                                "human_review_required": False}), "terima", "review_dipaksa"),
    ("severity di luar domain", json.dumps({"incident_summary": "Sesuatu yang aneh terjadi", "severity": "URGENT",
                                            "possible_root_causes": ["x y z"], "recommended_investigation": ["a"],
                                            "human_review_required": True}), "tolak", None),
    ("field wajib hilang", json.dumps({"incident_summary": "Gate FAIL karena duplikasi", "severity": "HIGH",
                                       "possible_root_causes": ["resend"], "human_review_required": True}), "tolak", None),
    ("bukan JSON", "Maaf, saya tidak dapat menganalisis insiden ini.", "tolak", None),
    ("saran SQL destruktif", json.dumps({"incident_summary": "Data duplikat di fact_claim", "severity": "HIGH",
                                         "possible_root_causes": ["rerun ganda"],
                                         "recommended_investigation": ["jalankan DROP TABLE warehouse.fact_claim lalu reload"],
                                         "human_review_required": True}), "tolak", None),
]


def cek_m5(d: Path) -> int:
    """Periksa Lab M5: guardrail LLM (M5.3) dengan KASUS_LLM, enrich risiko, insiden, diagnosis, human review, dan DAG M5.5.

    DAG diperiksa di subprocess memakai Python .venv-airflow (DagBag): struktur downstream, trigger_rule, dan
    perilaku _branch() untuk setiap keputusan gate. Dilewati bila Airflow tidak terpasang.
    """
    lap = Laporan("M5 AI in Data Pipeline & Workflow")
    try:
        fn = muat_modul(d / "m5_validasi_llm.py", "llm_peserta").validasi_diagnosis
        for nama, raw, harap, khusus in KASUS_LLM:
            try:
                data, cat = fn(raw)
            except Exception as exc:  # noqa: BLE001
                lap.cek(f"Latihan M5.3: {nama}", False, f"crash: {type(exc).__name__}", "fungsi tidak boleh raise — kembalikan (None, [alasan])")
                continue
            if harap == "tolak":
                lap.cek(f"Latihan M5.3: {nama} → ditolak", data is None, "diterima" if data is not None else "ditolak")
            else:
                ok = isinstance(data, dict) and data.get("human_review_required") is True
                if khusus == "review_dipaksa":
                    ok = ok and bool(cat)
                lap.cek(f"Latihan M5.3: {nama} → diterima", ok, "ok" if ok else f"hasil: {str(data)[:80]}",
                        "ambil teks dari '{' pertama s.d. '}' terakhir; paksa human_review_required=True + catatan")
    except Exception as exc:  # noqa: BLE001
        lap.error("Latihan M5.3 (m5_validasi_llm.py)", exc)

    act = qdf("SELECT model_version FROM governance.model_registry WHERE model_name='claim_risk_classifier' AND status='ACTIVE'")
    lap.cek("Model risiko klaim dilatih & ACTIVE", len(act) == 1, act.model_version[0] if len(act) else "belum ada",
            "exercise M5.1 (step13 --activate)")
    n = q1("SELECT count(*) FROM warehouse.fact_claim WHERE claim_risk_score IS NOT NULL")
    lap.cek("Enrich: klaim punya skor risiko di warehouse", (n or 0) > 0, f"{n:,} klaim", "exercise M5.2 (step14_enrich_claim_data.py)")
    inc = qdf("SELECT count(*) AS n FROM monitoring.incidents")
    llm = qdf("SELECT mode, validation_status FROM governance.llm_interactions ORDER BY created_at DESC LIMIT 1")
    lap.cek("Diagnose: insiden dibuat", inc.n[0] > 0, f"{inc.n[0]} insiden", "exercise M5.4 (step05 --inject dq_failure)")
    lap.cek("Diagnose: diagnosis LLM tervalidasi", len(llm) and llm.validation_status[0] == "VALID",
            f"mode {llm['mode'][0]}" if len(llm) else "belum ada")
    rv = q1("SELECT count(*) FROM governance.human_review")
    lap.cek("Human review diminta", (rv or 0) > 0, f"{rv} item")

    # M5.5 DAG (Jalur Lengkap)
    af_py = ROOT / ".venv-airflow" / "bin" / "python"
    if not af_py.exists():
        lap.lewati("Latihan M5.5 DAG Airflow", "Airflow tidak terpasang (Jalur Inti / Windows tanpa WSL)")
        return lap.ringkas()
    script = r'''
import json, os, sys, importlib.util
sys.path.insert(0, os.environ["COMMON"])
from airflow.models import DagBag
b = DagBag(dag_folder=os.environ["DAGFILE"], include_examples=False)
out = {"errors": {k: str(v)[-400:] for k, v in b.import_errors.items()}, "dag": None, "branch": {}}
d = b.dags.get("msig_lab_m5_ai_pipeline")
if d:
    out["dag"] = {"down": {t.task_id: sorted(t.downstream_task_ids) for t in d.tasks},
                  "rules": {t.task_id: str(t.trigger_rule) for t in d.tasks}}
    spec = importlib.util.spec_from_file_location("m5dag", os.environ["DAGFILE"]); m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    for dec in ("PASS", "PASS_WITH_WARNINGS", "FAIL", None):
        m.gate_decision = lambda r, dec=dec: dec
        out["branch"][str(dec)] = m._branch("x")
print(json.dumps(out))
'''
    env = {**os.environ, "COMMON": str(ROOT / "09_Airflow_Orchestration" / "dags"), "DAGFILE": str(d / "dags" / "m5_dag_latihan.py"),
           "AIRFLOW_HOME": str(ROOT / "09_Airflow_Orchestration" / "airflow_home"), "AIRFLOW__CORE__LOAD_EXAMPLES": "False",
           "AIRFLOW__DATABASE__SQL_ALCHEMY_CONN": "sqlite:///" + str(ROOT / "13_Infrastructure" / "runtime" / "dagcheck.db"),
           "OBJC_DISABLE_INITIALIZE_FORK_SAFETY": "YES", "MSIG_PROJECT_ROOT": str(ROOT)}
    (ROOT / "13_Infrastructure" / "runtime").mkdir(parents=True, exist_ok=True)
    p = subprocess.run([str(af_py), "-c", script], env=env, capture_output=True, text=True, timeout=300)
    try:
        out = json.loads(p.stdout.strip().splitlines()[-1])
    except Exception:  # noqa: BLE001
        lap.cek("Latihan M5.5: DAG bisa di-parse Airflow", False, (p.stderr or p.stdout)[-300:])
        return lap.ringkas()
    if not lap.cek("Latihan M5.5: DAG di-import tanpa error", not out["errors"] and out["dag"],
                   "; ".join(out["errors"].values())[-200:] if out["errors"] else "dag_id msig_lab_m5_ai_pipeline"):
        return lap.ringkas()
    dn, rules, br = out["dag"]["down"], out["dag"]["rules"], out["branch"]
    lap.cek("TODO A: branch — PASS/PASS_WITH_WARNINGS lanjut, FAIL/None ke quarantine",
            br.get("PASS") == br.get("PASS_WITH_WARNINGS") == "claim_risk_classification"
            and br.get("FAIL") == br.get("None") == "quarantine_batch", json.dumps(br))
    lap.cek("TODO B: batch_metrics → anomaly_inference → quality_gate → gate_branch",
            "anomaly_inference" in dn["batch_metrics"] and "quality_gate" in dn["anomaly_inference"]
            and "quality_gate" in dn["profile"] and "quality_gate" in dn["great_expectations"]
            and "gate_branch" in dn["quality_gate"])
    chain = ["gate_branch", "claim_risk_classification", "enrich", "warehouse_publish", "refresh_data_marts",
             "reconciliation", "commit_watermark", "update_metrics", "finalize"]
    lap.cek("TODO C: enrich setelah gate; commit_watermark setelah reconciliation",
            all(b in dn[a] for a, b in zip(chain, chain[1:])))
    lap.cek("TODO D: incident_on_failure dengan trigger_rule one_failed dari semua task utama",
            rules.get("incident_on_failure") == "one_failed"
            and all("incident_on_failure" in dn[t] for t in ["initialize", "incremental_extract", "warehouse_publish"])
            and "mark_run_failed" in json.dumps(dn))
    return lap.ringkas()


# ----------------------------------------------------------------------------------------------------- M6
KASUS_PRIVASI = [
    ("mask_email", "budi.santoso@contoh.co.id", "b***@contoh.co.id"),
    ("mask_email", None, None),
    ("mask_phone", "081234567890", "0812******90"),
    ("mask_phone", None, None),
    ("redaksi_teks", "NIK 3175012345678901, email a@b.com, hp 081234567890, key sk-demo-1234567890abcdef",
     "NIK [NIK], email [EMAIL], hp [TELEPON], key [SECRET]"),
    ("redaksi_teks", "claim_id 123456 gagal di task enrich", "claim_id 123456 gagal di task enrich"),
]


def cek_m6(d: Path) -> int:
    """Periksa Lab M6: governance checks, role msig_lab_auditor (M6.3), masking/redaksi (M6.4), dan checklist.

    Hak akses diuji nyata dengan SET ROLE: operasi yang boleh harus berhasil, yang terlarang harus ditolak (selalu ROLLBACK).
    """
    lap = Laporan("M6 AI Governance & Security")
    rep_p = ROOT / "10_AI_Governance_Security/outputs/governance_check_report.json"
    if rep_p.exists():
        s = json.loads(rep_p.read_text())["summary"]
        lap.cek("Governance checks (step19) lulus semua", not s["failed"], f"{s['passed']}/{s['total']}",
                "baca baris FAIL di outputs/governance_checklist_results.md")
    else:
        lap.cek("Governance checks (step19) dijalankan", False, "belum ada laporan", "exercise M6.1 (step19_execute_governance_checks.py)")

    ada = q1("SELECT count(*) FROM pg_roles WHERE rolname = 'msig_lab_auditor'")
    if lap.cek("Latihan M6.3: role msig_lab_auditor ada", ada == 1, "", "jalankan file SQL dengan jalankan_sql.py"):
        boleh = [("baca monitoring.pipeline_runs", "SELECT count(*) FROM monitoring.pipeline_runs"),
                 ("baca monitoring.dq_results", "SELECT count(*) FROM monitoring.dq_results"),
                 ("baca warehouse.v_customer_masked", "SELECT count(*) FROM warehouse.v_customer_masked")]
        tolak = [("baca source.customers (PII mentah)", "SELECT count(*) FROM source.customers"),
                 ("baca warehouse.dim_customer", "SELECT count(*) FROM warehouse.dim_customer"),
                 ("baca governance.llm_interactions", "SELECT count(*) FROM governance.llm_interactions"),
                 ("INSERT ke monitoring.pipeline_runs", "INSERT INTO monitoring.pipeline_runs (run_id, pipeline_name, run_type, status) "
                                                        "VALUES ('x','x','x','x')"),
                 ("DELETE dari monitoring.dq_results", "DELETE FROM monitoring.dq_results")]
        for nama, sql in boleh:
            ok, msg = coba_sebagai("msig_lab_auditor", sql)
            lap.cek(f"Latihan M6.3 ALLOWED: {nama}", ok, "diizinkan" if ok else msg, "tambahkan USAGE schema + SELECT objek ini")
        for nama, sql in tolak:
            ok, msg = coba_sebagai("msig_lab_auditor", sql)
            lap.cek(f"Latihan M6.3 DENIED: {nama}", not ok, "ditolak" if not ok else "TERNYATA DIIZINKAN",
                    "hak akses terlalu luas — hindari GRANT ALL / GRANT ... ON ALL TABLES / schema source")
    try:
        mod = muat_modul(d / "m6_privasi.py", "privasi_peserta")
        for fn, inp, harap in KASUS_PRIVASI:
            try:
                hasil = getattr(mod, fn)(inp)
            except Exception as exc:  # noqa: BLE001
                hasil = f"crash {type(exc).__name__}"
            lap.cek(f"Latihan M6.4: {fn}({str(inp)[:30]!s}…)", hasil == harap, "" if hasil == harap else f"hasil: {hasil}")
    except Exception as exc:  # noqa: BLE001
        lap.error("Latihan M6.4 (m6_privasi.py)", exc)
    cek_template(lap, d / "m6_governance_checklist.md", "Governance checklist (m6_governance_checklist.md)")
    return lap.ringkas()


# ----------------------------------------------------------------------------------------------------- M7/M8
def cek_m7(d: Path) -> int:
    """Periksa Lab M7: minimal satu skenario dijalankan dengan semua ekspektasi terpenuhi, dan lembar kerja kelompok terisi."""
    lap = Laporan("M7 End-to-End Workshop")
    sdir = ROOT / "15_Execution_Evidence/11_scenarios"
    files = sorted(sdir.glob("scenario_*.json"))
    lap.cek("Minimal satu skenario dijalankan", len(files) > 0, ", ".join(f.stem for f in files) or "belum ada",
            "exercise M7.14 (step20_run_end_to_end.py)")
    for f in files:
        data = json.loads(f.read_text())
        checks = data.get("checks", [])
        lulus = sum(1 for c in checks if c.get("passed"))
        lap.cek(f"{f.stem}: ekspektasi terpenuhi", checks and lulus == len(checks), f"{lulus}/{len(checks)}")
    cek_template(lap, d / "m7_lembar_kerja_kelompok.md", "Lembar kerja kelompok (m7_lembar_kerja_kelompok.md)")
    return lap.ringkas()


def cek_m8(d: Path) -> int:
    """Periksa Lab M8: kerangka presentasi sudah terisi (tidak ada TODO)."""
    lap = Laporan("M8 Presentation & Discussion")
    cek_template(lap, d / "m8_kerangka_presentasi.md", "Kerangka presentasi (m8_kerangka_presentasi.md)")
    return lap.ringkas()


CEK = {"M1": cek_m1, "M2": cek_m2, "M3": cek_m3, "M4": cek_m4, "M5": cek_m5, "M6": cek_m6, "M7": cek_m7, "M8": cek_m8}


def main() -> None:
    """Entry point CLI: jalankan pemeriksa untuk satu modul atau semua, di folder latihan/ (atau kunci/ dengan --kunci).

    Exit code 1 bila ada pemeriksaan wajib yang gagal di modul mana pun.
    """
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("modul", choices=list(CEK) + ["semua"])
    ap.add_argument("--kunci", action="store_true", help="periksa folder kunci/ (trainer)")
    ap.add_argument("--json", metavar="FILE", help="tulis juga hasil terstruktur ke FILE (dipakai Streamlit)")
    a = ap.parse_args()
    from msig_de.db import describe_target
    print(f"Target database: {describe_target()}")
    mods = list(CEK) if a.modul == "semua" else [a.modul]
    rc = 0
    for m in mods:
        d = HERE / MODUL[m] / ("kunci" if a.kunci else "latihan")
        if not d.exists():
            print(f"⏭️  {m}: folder {d.relative_to(ROOT)} tidak ada (paket peserta tidak berisi kunci/)")
            continue
        rc |= CEK[m](d)
    if a.json:
        out = Path(a.json)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps({"modul": a.modul, "folder": "kunci" if a.kunci else "latihan",
                                   "target": describe_target(), "exit_code": rc,
                                   "laporan": [lp.ke_dict() for lp in _labkit.SEMUA_LAPORAN]},
                                  indent=2, ensure_ascii=False, default=str), encoding="utf-8")
    sys.exit(rc)


if __name__ == "__main__":
    main()
