"""Visualisasi output AKTUAL per step (Step 1–15). Semua angka dibaca dari database/file saat halaman dibuka.

Konvensi: evidence_label('run') = difilter ke Run ID; evidence_label('current') = current state.
Tidak ada nilai yang di-hardcode sebagai hasil. Data pribadi: hanya agregat / view ter-masking / tabel PUBLIC.
"""
from __future__ import annotations

import json
import re
import urllib.request

import pandas as pd
import streamlit as st

from app_common import ROOT, query, read_json

from learning import evidence as E
from learning import status as S
from learning.render import evidence_label, function_source

OWNER = None   # koneksi aplikasi — hanya untuk catalog/agregat


def _df(df: pd.DataFrame | None, empty: str = "Tidak ada baris.", height: int | None = None) -> None:
    if df is None or df.empty:
        st.info(empty)
    else:
        kw = {"height": height} if height else {}
        st.dataframe(df, hide_index=True, width="stretch", **kw)


def _safe(fn, *a):
    """Jalankan satu visualisasi; error → pesan singkat (nama tipe exception), halaman tetap hidup."""
    try:
        fn(*a)
    except Exception as exc:  # noqa: BLE001
        st.error(f"Evidence tidak bisa dibaca: {type(exc).__name__}: {str(exc).splitlines()[0][:200]}")


def _no_run() -> None:
    st.info(f"Pilih Run ID untuk melihat evidence historis. Status tanpa run: {S.NO_EVIDENCE}.")


# ---------------------------------------------------------------------------------------------- Step 1
def _config_usage() -> dict[str, list[str]]:
    """Scan statis: file mana yang membaca CFG['<section>']."""
    use: dict[str, set] = {}
    for p in list((ROOT / "msig_de").glob("*.py")) + list(ROOT.glob("[01]*/*.py")) + list(ROOT.glob("[01]*/dags/*.py")):
        try:
            txt = p.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue
        for sec in set(re.findall(r'CFG\[["\'](\w+)["\']\]', txt)):
            use.setdefault(sec, set()).add(str(p.relative_to(ROOT)))
    return {k: sorted(v) for k, v in use.items()}


def step1(_run=None):
    from msig_de.config import CFG, env
    evidence_label("current")
    st.caption("Nilai dibaca dari CFG di proses Streamlit ini (msig_de.config.load_config).")
    usage = _config_usage()
    hidden = {"database"}  # host/port/nama DB tidak perlu ditampilkan
    for sec, val in CFG.items():
        with st.expander(f"`{sec}` — dipakai oleh {len(usage.get(sec, []))} file", expanded=sec in ("pipeline", "data_quality")):
            if sec in hidden:
                st.write({k: "•••" for k in (val or {})})
            else:
                st.json(val, expanded=True)
            st.caption("Pemakai: " + (", ".join(f"`{u}`" for u in usage.get(sec, [])) or "—"))
    st.markdown("**Environment (nama variabel; nilai secret tidak pernah ditampilkan)**")
    rows = []
    for name, secret in [("LLM_MODE", False), ("LLM_PROVIDER", False), ("DATASET_VERSION", False),
                         ("DATASET_SIZE", False), ("MSIG_EXTRA_RULES", False), ("PSEUDONYM_SALT", True),
                         ("OPENROUTER_API_KEY", True), ("ANTHROPIC_API_KEY", True), ("LOCAL_DB_PASSWORD", True)]:
        v = env(name)
        rows.append({"variable": name, "set": bool(v), "value": ("(secret, disembunyikan)" if secret and v else (v or "—"))})
    _df(pd.DataFrame(rows))


# ---------------------------------------------------------------------------------------------- Step 2
def step2(_run=None):
    from msig_de import contracts as K
    evidence_label("current")
    t = st.selectbox("Tabel contract", K.LOAD_ORDER, index=K.LOAD_ORDER.index("claims"), key="contract_tbl")
    spec = K.TABLES[t]
    st.caption(spec["description"])
    valid = {c: ", ".join(sorted(v)) for c, v in K.VALID_VALUES.items()}
    rows = [{"column": n, "type": ty, "nullable": nu, "classification": cl, "PK": n in spec["pk"],
             "FK": spec["fks"].get(n, ""), "valid values": valid.get(n, ""), "description": d}
            for n, ty, nu, cl, d in spec["columns"]]
    _df(pd.DataFrame(rows))
    st.markdown("**Contract dipakai untuk:** DDL generation (`generate_source_ddl`) · schema validation "
                "(`schema_validation.validate_columns/validate_dataframe`) · metadata extraction "
                "(`05_AI_Assisted_SQL/step06_extract_metadata.py`) · security classification "
                "(`register_classification` → `governance.column_classification`).")
    ddl = K.generate_source_ddl()
    m = re.search(rf"CREATE TABLE IF NOT EXISTS source\.{t} \(.*?\);", ddl, re.S)
    st.markdown("**Generated DDL** (string dari `generate_source_ddl()`, tidak dieksekusi):")
    st.code(m.group(0) if m else ddl[:4000], language="sql")


# ---------------------------------------------------------------------------------------------- Step 3
def step3(_run=None):
    from msig_de import contracts as K
    evidence_label("current")
    tabs = query("SELECT table_schema, count(*) FILTER (WHERE table_type='BASE TABLE') AS tables, "
                 "count(*) FILTER (WHERE table_type='VIEW') AS views FROM information_schema.tables "
                 "WHERE table_schema IN ('source','staging','warehouse','monitoring','governance') GROUP BY 1 ORDER BY 1",
                 None, OWNER)
    c = st.columns(len(tabs) or 1)
    for i, r in enumerate(tabs.itertuples()):
        c[i].metric(r.table_schema, f"{r.tables} tabel", f"{r.views} view", delta_color="off")
    t1, t2, t3, t4 = st.tabs(["Contract vs actual (source)", "PK / FK", "Indexes", "Roles"])
    with t1:
        act = query("SELECT table_name, column_name, data_type FROM information_schema.columns WHERE table_schema='source'",
                    None, OWNER)
        rows = []
        for t in K.LOAD_ORDER:
            exp = set(K.column_names(t))
            got = set(act.loc[act.table_name == t, "column_name"])
            st_ = S.SUCCESS if exp == got else (S.FAILED if not got else S.BLOCKED)
            rows.append({"table": t, "status": st_, "expected_cols": len(exp), "actual_cols": len(got),
                         "missing": ", ".join(sorted(exp - got)), "unexpected": ", ".join(sorted(got - exp))})
        _df(pd.DataFrame(rows))
        st.caption("SUCCESS = kolom identik dengan contract; BLOCKED = ada selisih; FAILED = tabel tidak ada.")
    with t2:
        _df(query("SELECT tc.table_schema, tc.table_name, tc.constraint_type, tc.constraint_name, "
                  "string_agg(kcu.column_name, ', ') AS columns FROM information_schema.table_constraints tc "
                  "JOIN information_schema.key_column_usage kcu USING (constraint_schema, constraint_name) "
                  "WHERE tc.table_schema IN ('source','warehouse') AND tc.constraint_type IN ('PRIMARY KEY','FOREIGN KEY') "
                  "GROUP BY 1,2,3,4 ORDER BY 1,2,3", None, OWNER), height=320)
    with t3:
        _df(query("SELECT schemaname, tablename, indexname, indexdef FROM pg_indexes "
                  "WHERE schemaname IN ('source','staging','warehouse','monitoring') ORDER BY 1,2,3", None, OWNER), height=320)
    with t4:
        _df(query("SELECT rolname, rolcanlogin, rolinherit FROM pg_roles WHERE rolname LIKE 'msig%' ORDER BY 1", None, OWNER))


# ---------------------------------------------------------------------------------------------- Step 4
def step4(_run=None):
    from msig_de import contracts as K
    evidence_label("current")
    parts = " UNION ALL ".join(f"SELECT '{t}' AS table_name, count(*) AS rows FROM source.{t}" for t in K.LOAD_ORDER)
    cnt = query(parts, None, OWNER)
    st.bar_chart(cnt.set_index("table_name")["rows"])
    _df(cnt)
    st.markdown("**Relasi (FK di contract)**")
    rel = [{"from": f"{t}.{c}", "to": ref} for t in K.LOAD_ORDER for c, ref in K.TABLES[t]["fks"].items()]
    _df(pd.DataFrame(rel), "Tidak ada FK terdaftar.")
    st.caption("Feed transaksional (claims, payments, assessments, settlements) sengaja TANPA FK — integritas "
               "referensial dicek oleh rule DQ (mis. CLM_POLICY_EXISTS).")
    st.markdown("**Sample aman** — `source.products` (klasifikasi PUBLIC) dan `warehouse.v_customer_masked`:")
    _df(query("SELECT product_code, product_name, product_line, coverage_type FROM source.products ORDER BY 1 LIMIT 5",
              None, "msig_source_reader"))
    _df(query("SELECT customer_pseudo_id, full_name_masked, email_masked, age_band, city FROM warehouse.v_customer_masked "
              "LIMIT 5", None, "msig_analyst"), "View masking belum terisi (jalankan full load).")
    reps = sorted((ROOT / "15_Execution_Evidence/03_database").glob("load_report_*.json"))
    if reps:
        sel = st.selectbox("Load report (evidence)", [p.name for p in reps], key="load_rep")
        st.json(read_json(f"15_Execution_Evidence/03_database/{sel}"), expanded=False)


# ---------------------------------------------------------------------------------------------- Step 5
def step5(run):
    if not run:
        return _no_run()
    ctx = E.run_file(run, "context") or {}
    c = st.columns(3)
    c[0].metric("Mode", ctx.get("mode", "?"))
    c[1].metric("Dataset", ctx.get("dataset_version", "?"))
    met = E.metrics(run)
    rx = met.loc[met.metric_name == "rows_extracted", "metric_value"]
    c[2].metric("rows_extracted", f"{int(rx.iloc[0]):,}" if len(rx) else "—")
    evidence_label("run")
    st.markdown("**Watermark pending (dicatat incremental_extract)** — low = committed sebelumnya, new = kandidat commit")
    _df(E.watermark_pending(run), "Tidak ada watermark_pending untuk run ini.")
    st.markdown("**Watermark yang di-commit oleh run ini** (masih tercatat di monitoring.watermarks)")
    _df(E.watermark_committed_by(run), "Run ini tidak (lagi) menjadi committed_run_id — run gagal/terblokir, atau run "
                                       "lain sudah meng-commit sesudahnya.")
    st.markdown("**Staging (raw_/stg_) ber-_run_id = run ini**")
    _df(E.staging_counts(run))
    evidence_label("current")
    with st.expander("Watermark saat ini (semua tabel)"):
        _df(E.watermarks_current())
    with st.expander("Query template extraction (source aktual etl.extract / get_watermark)"):
        for fn in ("get_watermark", "extract"):
            r = function_source("msig_de/etl.py", fn)
            if r:
                st.code(r[0][:6000], language="python")


# ---------------------------------------------------------------------------------------------- Step 6
def step6(run):
    from msig_de import contracts as K
    if run:
        sv = E.run_file(run, "schema_validation")
        evidence_label("run")
        if sv:
            rows = [{"table": k, "compatible": v.get("compatible"), "severity": v.get("severity"),
                     "missing_columns": ", ".join(v.get("missing_columns", [])),
                     "unexpected_columns": ", ".join(v.get("added_columns", [])),
                     "type_violations": json.dumps(v.get("type_violations", {})) if v.get("type_violations") else "",
                     "row_count": v.get("row_count")} for k, v in sv.items()]
            df = pd.DataFrame(rows)
            bad = df[df["compatible"] == False]  # noqa: E712
            (st.error if len(bad) else st.success)(
                f"{len(bad)} tabel tidak compatible → task gagal, data tidak masuk staging." if len(bad)
                else "Semua tabel compatible → lanjut raw_staging.")
            _df(df)
        else:
            st.info(f"schema_validation.json tidak ada untuk run ini ({S.NO_EVIDENCE}) — run berhenti sebelum task "
                    "ini, atau folder run sudah dipurge retensi.")
    else:
        _no_run()
    evidence_label("current")
    with st.expander("Expected (contract) vs actual (information_schema) — tipe data"):
        t = st.selectbox("Tabel", K.LOAD_ORDER, key="sv_tbl")
        act = query("SELECT column_name, data_type, is_nullable FROM information_schema.columns "
                    "WHERE table_schema='source' AND table_name=:t", {"t": t}, OWNER)
        exp = pd.DataFrame([{"column_name": n, "contract_type": ty, "contract_nullable": nu}
                            for n, ty, nu, _c, _d in K.TABLES[t]["columns"]])
        _df(exp.merge(act, on="column_name", how="outer"))


# ---------------------------------------------------------------------------------------------- Step 7
def step7(run):
    if not run:
        return _no_run()
    prof = E.run_file(run, "profile")
    evidence_label("run")
    if not prof:
        return st.info(f"profile.json tidak ada ({S.NO_EVIDENCE}).")
    st.caption("Profiling = DESKRIPSI untuk manusia (tidak memblokir). Validation (Step 8) = aturan lulus/gagal.")
    c = st.columns(len(prof))
    for i, (t, p) in enumerate(prof.items()):
        c[i].metric(t, f"{p['rows']:,} rows", f"completeness {p['completeness']:.2%}", delta_color="off")
    t = st.selectbox("Tabel", list(prof), key="prof_tbl")
    nr = pd.Series(prof[t]["null_rate"], name="null_rate").sort_values(ascending=False)
    st.bar_chart(nr)
    _df(pd.DataFrame({"column": list(prof[t]["distinct"]), "distinct": list(prof[t]["distinct"].values())}))
    st.caption("Laporan YData lengkap (distribusi, korelasi): `06_Data_Quality_Anomaly_Detection/step08_profile_data.py` "
               "— lihat halaman 'Profiling & Data Quality'.")


# ---------------------------------------------------------------------------------------------- Step 8
def step8(run):
    from msig_de.config import CFG
    from msig_de.quality import RULES
    st.markdown("**Policy aktif** (`config.yaml → data_quality`, dibaca `quality.decide_gate`):")
    st.json(CFG["data_quality"], expanded=False)
    if run:
        evidence_label("run")
        dq = E.dq(run)
        if dq.empty:
            st.info(f"Tidak ada dq_results untuk run ini ({S.NO_EVIDENCE}).")
        else:
            g, cst = dq[dq.rule_engine == "GX"], dq[dq.rule_engine == "CUSTOM"]
            c = st.columns(4)
            c[0].metric("GX expectations", len(g), f"{(~g.passed).sum()} gagal", delta_color="inverse")
            c[1].metric("Custom rules", len(cst), f"{(~cst.passed).sum()} gagal", delta_color="inverse")
            c[2].metric("Failed rows (custom)", f"{int(cst.failed_rows.sum()):,}")
            c[3].metric("CRITICAL gagal", int(((dq.severity == "CRITICAL") & ~dq.passed).sum()))
            meta = {r.rule_id: (r.description, r.action) for r in RULES}
            cst = cst.assign(description=cst.rule_id.map(lambda r: meta.get(r, ("", ""))[0]),
                             action=cst.rule_id.map(lambda r: meta.get(r, ("", ""))[1]))
            t1, t2, t3 = st.tabs(["Custom row-level (quality.py)", "Great Expectations batch (gx_suite.py)",
                                  "Quarantine (agregat)"])
            with t1:
                only = st.checkbox("Hanya yang gagal", value=True, key="dq_only")
                _df(cst[~cst.passed] if only else cst, height=360)
            with t2:
                _df(g, height=360)
            with t3:
                _df(E.quarantine_summary(run), "Tidak ada baris dikarantina pada run ini.")
                st.caption("Payload quarantine berisi PII → hanya agregat yang ditampilkan.")
    else:
        _no_run()
    with st.expander("Katalog custom rules (quality.RULES — kode aktual)"):
        _df(pd.DataFrame([{"rule_id": r.rule_id, "table": r.table, "severity": r.severity, "action": r.action,
                           "description": r.description} for r in RULES]), height=300)


# ---------------------------------------------------------------------------------------------- Step 9
def step9(run):
    st.info("Anomaly score BUKAN probabilitas. Isolation Forest: score = −decision_function(X) (tanda dibalik agar "
            "nilai tinggi = lebih aneh); anomali bila score > threshold (kuantil 0.95 skor training). Flag anomali "
            "memicu alert & review, TIDAK menggagalkan quality gate.")
    if run:
        evidence_label("run")
        an = E.anomalies(run)
        if an.empty:
            st.info(f"Tidak ada anomaly_results yang dihitung pada run ini ({S.NO_EVIDENCE}).")
        else:
            c = st.columns(3)
            c[0].metric("Batch dinilai", an.batch_date.nunique())
            c[1].metric("Flag anomali", int(an.is_anomaly.sum()))
            c[2].metric("Model version", str(an.model_version.iloc[0]))
            _df(an, height=300)
    else:
        _no_run()
    evidence_label("current")
    bm = query("SELECT batch_date, claim_count, round(mean_claimed_amount::numeric,0) AS mean_claimed, missing_rate, "
               "duplicate_rate, invalid_rate, late_arrival_rate FROM monitoring.batch_metrics ORDER BY batch_date DESC "
               "LIMIT 120", None, "msig_monitoring_viewer")
    if not bm.empty:
        st.line_chart(bm.set_index("batch_date")[["claim_count"]].sort_index())
        with st.expander("Batch metrics (120 hari terakhir)"):
            _df(bm)
    reg = query("SELECT model_name, model_version, status, trained_at, activated_at FROM governance.model_registry "
                "WHERE status = 'ACTIVE' ORDER BY model_name", None, "msig_governance_reviewer")
    st.markdown("**Model aktif (registry)**")
    _df(reg, "Belum ada model aktif → anomaly_inference memakai NO_ACTIVE_MODEL.")


# ---------------------------------------------------------------------------------------------- Step 10
def step10(run):
    if not run:
        return _no_run()
    gate = E.run_file(run, "gate")
    evidence_label("run")
    if not gate:
        return st.info(f"gate.json tidak ada ({S.NO_EVIDENCE}) — run berhenti sebelum quality_gate.")
    d = gate.get("decision")
    color = {"PASS": st.success, "PASS_WITH_WARNINGS": st.warning, "FAIL": st.error}.get(d, st.info)
    color(f"Decision: **{d}** · rules dievaluasi: {gate.get('rules_evaluated')} · quarantined: {gate.get('quarantined_records')}")
    st_map = E.task_status_map(run, ["warehouse_publish", "commit_watermark", "claim_risk_classification", "quarantine_batch"])
    c = st.columns(3)
    c[0].markdown("**Next branch**<br>" + ("claim_risk_classification" if d != "FAIL" else "quarantine_batch → incident"),
                  unsafe_allow_html=True)
    c[1].markdown("**Publication**<br>" + S.label(st_map["warehouse_publish"]), unsafe_allow_html=True)
    c[2].markdown("**Watermark commit**<br>" + S.label(st_map["commit_watermark"]), unsafe_allow_html=True)
    dq = E.dq(run)
    crit = dq[(dq.severity == "CRITICAL") & ~dq.passed] if not dq.empty else dq
    st.markdown("**Rule yang memengaruhi decision**")
    t1, t2, t3 = st.tabs([f"CRITICAL gagal ({len(gate.get('critical_rules', []))})",
                          f"ERROR → quarantine ({len(gate.get('error_rules_quarantined', []))})",
                          f"WARNING ({len(gate.get('warning_rules', []))})"])
    with t1:
        _df(crit, "Tidak ada rule CRITICAL yang gagal → tidak ada blokir.")
    with t2:
        st.write(", ".join(gate.get("error_rules_quarantined", [])) or "—")
    with t3:
        st.write(", ".join(gate.get("warning_rules", [])) or "—")
    st.caption(f"Policy saat run: {gate.get('policy')}")


# ---------------------------------------------------------------------------------------------- Step 11
def step11(run):
    from msig_de.config import CFG
    th = CFG["risk_model"]["thresholds"]
    st.markdown(f"**Threshold kategori** (config): LOW < {th['low']} ≤ MEDIUM < {th['high']} ≤ HIGH. "
                "Batch anomaly (Step 9) menilai satu HARI; risk classification menilai SETIAP KLAIM.")
    reg = query("SELECT model_version, status, trained_at, feature_list, metrics FROM governance.model_registry "
                "WHERE model_name LIKE '%risk%' AND status = 'ACTIVE'", None, "msig_governance_reviewer")
    if reg.empty:
        st.warning("Tidak ada model risiko ACTIVE → claim_risk_classification mengembalikan NO_ACTIVE_MODEL.")
    else:
        r = reg.iloc[0]
        st.metric("Model aktif", str(r.model_version))
        with st.expander("Feature list & metrics (registry)"):
            from learning.auth import is_trainer
            st.write(r.feature_list)
            m = r.metrics if isinstance(r.metrics, dict) else {}
            st.write(m if is_trainer() else {k: v for k, v in m.items() if "trainer_only" not in k})
            if not is_trainer():
                st.caption("Evaluasi vs ground truth trainer_only hanya tampil di Trainer Mode.")
    if run:
        evidence_label("run")
        en = E.enriched_summary(run)
        _df(en, f"Tidak ada staging.enriched_claims untuk run ini ({S.NO_EVIDENCE}) — gate FAIL, tanpa model, "
                "atau tidak ada klaim baru.")
        if not en.empty:
            st.bar_chart(en.set_index("claim_risk_category")["claims"])
    else:
        _no_run()
    evidence_label("current")
    with st.expander("Contoh inference di warehouse (pseudonim, view analyst)"):
        _df(query("SELECT claim_number, customer_pseudo_id, product_line, claimed_amount, claim_risk_category "
                  "FROM warehouse.v_claims_analyst WHERE claim_risk_category IS NOT NULL LIMIT 10", None, "msig_analyst"))


# ---------------------------------------------------------------------------------------------- Step 12
MAPPING = [
    ("source.customers", "staging.stg_customers", "warehouse.dim_customer", "customer_id", "1 baris / nasabah; "
     "national_id → customer_pseudo_id (HMAC), dob → birth_year/age_band"),
    ("source.products", "staging.stg_products", "warehouse.dim_product", "product_id", "1 baris / produk"),
    ("source.agents", "staging.stg_agents", "warehouse.dim_agent", "agent_id", "1 baris / agen"),
    ("source.policies", "staging.stg_policies", "warehouse.dim_policy", "policy_id → customer/product/agent_key",
     "1 baris / polis"),
    ("source.premium_schedules", "staging.stg_premium_schedules", "warehouse.fact_premium_schedule", "schedule_id",
     "1 baris / cicilan"),
    ("source.premium_payments", "staging.stg_premium_payments", "warehouse.fact_premium_payment", "payment_id",
     "1 baris / pembayaran"),
    ("source.claims (+assessments, settlements, risk)", "staging.stg_claims + enriched_claims", "warehouse.fact_claim",
     "claim_id → policy/customer/product/agent_key, date keys", "1 baris / klaim"),
]


def step12(run):
    _df(pd.DataFrame(MAPPING, columns=["source", "staging", "target", "join key", "grain / transformasi"]))
    from msig_de import warehouse as W
    names = [n for n, _ in W.UPSERTS]
    sel = st.selectbox("SQL UPSERT aktual (warehouse.UPSERTS)", names, key="ups")
    st.code(dict(W.UPSERTS)[sel].strip()[:6000], language="sql")
    if run:
        evidence_label("run")
        tk = E.tasks(run)
        _df(tk[tk.task_id.isin(["transform", "warehouse_publish", "refresh_data_marts"])] if not tk.empty else tk,
            "Task transform/publish tidak tercatat pada run ini.")
        evidence_label("current")
        st.markdown("**Baris warehouse dengan loaded_run_id = run ini** (current state; upsert run berikutnya menimpa)")
        _df(E.warehouse_counts(run))
    else:
        _no_run()


# ---------------------------------------------------------------------------------------------- Step 13
def step13(run):
    st.info("Watermark hanya di-commit setelah publish DAN reconciliation SUCCESS. Bila pipeline gagal, watermark "
            "tetap di posisi lama sehingga run berikutnya mengambil ulang perubahan yang sama — tidak ada data "
            "terlewat; dedup/upsert mencegah duplikasi. Catatan: reconcile hanya 4 tabel dan source_count "
            "dicatat tetapi tidak dibandingkan (gap terdokumentasi).")
    if not run:
        return _no_run()
    evidence_label("run")
    rec = E.reconciliation(run)
    _df(rec, f"Tidak ada reconciliation untuk run ini ({S.NO_EVIDENCE}) — run berhenti sebelum tahap ini.")
    pend, comm = E.watermark_pending(run), E.watermark_committed_by(run)
    st.markdown("**Previous → pending → committed**")
    if pend.empty:
        st.info("Tidak ada watermark_pending.")
    else:
        m = pend[["table_name", "low_updated_at", "low_pk", "new_updated_at", "new_pk"]].merge(
            comm.rename(columns={"last_updated_at": "committed_updated_at", "last_pk": "committed_pk"}),
            on="table_name", how="left")
        m["status"] = [S.SUCCESS if pd.notna(c) else S.NOT_RUN for c in m["committed_updated_at"]]
        _df(m)
        st.caption("NOT RUN pada status = watermark dari run ini tidak (atau tidak lagi) tercatat sebagai committed.")


# ---------------------------------------------------------------------------------------------- Step 14
def step14(run):
    st.markdown("Alur: **failure → incident → evidence → sanitization → LLM → output validation → human review**")
    if not run:
        return _no_run()
    evidence_label("run")
    inc = E.incidents(run)
    if inc.empty:
        return st.info("Tidak ada incident untuk run ini (run sukses tidak membuat incident).")
    _df(inc)
    llm = E.llm(run)
    if llm.empty:
        st.info(f"Belum ada diagnosis LLM untuk run ini ({S.NO_EVIDENCE}).")
    for r in llm.itertuples():
        mode = str(r.mode)
        actual = "Panggilan LLM nyata (REAL_API)" if mode == "REAL_API" else (
            "Fallback ke mock setelah REAL_API gagal" if "FALLBACK" in mode else "Mock offline (tidak ada panggilan LLM)")
        with st.container(border=True):
            c = st.columns(4)
            c[0].metric("Mode aktual", mode)
            c[1].metric("Validasi", str(r.validation_status))
            c[2].metric("Latency ms", f"{r.latency_ms or 0}")
            c[3].metric("Attempts", f"{r.attempts or 0}")
            st.caption(f"{actual} · provider={r.provider or '-'} · model={r.model or '-'} · "
                       f"injection_flags={r.injection_flags or '-'}")
            po = r.parsed_output if isinstance(r.parsed_output, dict) else _maybe_json(r.parsed_output)
            if po:
                st.markdown(f"**Ringkasan ({po.get('severity', '?')}):** {po.get('incident_summary', '')}")
                st.markdown("**Possible root causes:**")
                for x in po.get("possible_root_causes") or []:
                    st.markdown(f"- {x if isinstance(x, str) else json.dumps(x, ensure_ascii=False)}")
                st.markdown("**Recommended investigation:**")
                for x in po.get("recommended_investigation") or []:
                    st.markdown(f"- {x}")
                st.caption(f"Uncertainty: {po.get('uncertainty', '')} · human_review_required="
                           f"{po.get('human_review_required')}")
                with st.expander("Output terparse lengkap (tervalidasi DiagnosisModel)"):
                    st.json(po)
            with st.expander("Data yang dikirim ke LLM (sanitized_input — sudah disanitasi saat disimpan)"):
                st.code(str(r.sanitized_input or "")[:8000], language="json")
    st.markdown("**Human review**")
    _df(E.reviews(run), "Belum ada item review.")


def _maybe_json(v):
    try:
        return json.loads(v) if isinstance(v, str) else None
    except ValueError:
        return None


# ---------------------------------------------------------------------------------------------- Step 15
def _http(url: str, timeout: float = 2.0) -> tuple[bool, str]:
    try:
        with urllib.request.urlopen(url, timeout=timeout) as r:  # noqa: S310 — localhost
            return 200 <= r.status < 300, f"HTTP {r.status}"
    except Exception as exc:  # noqa: BLE001
        return False, type(exc).__name__


def step15(run):
    from msig_de.config import CFG
    o = CFG["observability"]
    st.info("Exporter, Prometheus, dan Grafana adalah PERSISTENT SERVICES (start sekali), bukan task Airflow yang "
            "diulang tiap run. Pipeline hanya menulis tabel monitoring; exporter membacanya saat di-scrape.")
    st.code("monitoring.* (DB) → exporter :%s/metrics (pull) → Prometheus :%s (scrape 15s, alert rules) → Grafana :%s"
            % (o["exporter_port"], o["prometheus_port"], o["grafana_port"]), language="text")
    evidence_label("current")
    checks = [("Exporter", f"http://127.0.0.1:{o['exporter_port']}/metrics"),
              ("Prometheus", f"http://127.0.0.1:{o['prometheus_port']}/-/healthy"),
              ("Grafana", f"http://127.0.0.1:{o['grafana_port']}/api/health")]
    c = st.columns(3)
    for i, (n, u) in enumerate(checks):
        ok, msg = _http(u)
        c[i].markdown(f"**{n}**<br>{S.label(S.SUCCESS if ok else S.NO_EVIDENCE)}<br><small>{msg}</small>",
                      unsafe_allow_html=True)
    ok, _ = _http(checks[1][1])
    if ok:
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{o['prometheus_port']}/api/v1/targets", timeout=3) as r:  # noqa: S310
                tg = json.loads(r.read().decode())["data"]["activeTargets"]
            _df(pd.DataFrame([{"job": t["labels"].get("job"), "health": t["health"], "lastScrape": t.get("lastScrape")}
                              for t in tg]))
        except Exception as exc:  # noqa: BLE001
            st.caption(f"Target Prometheus tidak terbaca: {type(exc).__name__}")
    else:
        st.caption("Stack tidak hidup → status EVIDENCE NOT AVAILABLE (bukan FAILED pipeline). "
                   "Start di luar Streamlit: bash 13_Infrastructure/native/observability.sh start")
    ev = read_json("15_Execution_Evidence/07_reliability/observability_verification.json")
    if ev:
        with st.expander("Evidence verifikasi terakhir (step15_collect_pipeline_metrics.py)"):
            st.json(ev, expanded=False)
    st.markdown("**Active alerts (monitoring.alerts, status OPEN)**")
    _df(query("SELECT alert_name, severity, message, run_id, created_at FROM monitoring.alerts WHERE status = 'OPEN' "
              "ORDER BY created_at DESC LIMIT 20", None, "msig_monitoring_viewer"), "Tidak ada alert OPEN.")
    if run:
        evidence_label("run")
        st.markdown("**Metrik yang dicatat run ini (monitoring.metrics)**")
        _df(E.metrics(run), height=280)
        tk = E.tasks(run)
        if not tk.empty:
            st.bar_chart(tk.groupby("task_id", sort=False)["duration_s"].sum())


VIZ = {i: globals()[f"step{i}"] for i in range(1, 16)}


def show(step_id: int, run_id: str | None) -> None:
    """Render visualisasi step dengan pengamanan error."""
    _safe(VIZ[step_id], run_id)
