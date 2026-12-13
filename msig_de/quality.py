"""Deterministic data-quality rules, quarantine and publication gate (M3).

Severity policy (config.yaml › data_quality)
  INFO     : recorded only
  WARNING  : recorded, row published (explicit policy allow_warnings=true), may be flagged
  ERROR    : row QUARANTINED (not published); escalates to CRITICAL when failure_rate > threshold
  CRITICAL : batch publication BLOCKED (gate FAIL)
Actions: QUARANTINE (ERROR rows), DEDUP (duplicate rows removed + kept in quarantine for audit),
         FLAG (row published with a flag, e.g. suspected duplicate person for MDM review).
Profiling describes data; rules decide validity; statistical anomalies only trigger investigation.
"""
from __future__ import annotations

import importlib.util
import json
import os
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

import pandas as pd
from sqlalchemy import text

from .config import CFG
from .contracts import TABLES, VALID_VALUES
from .db import copy_dataframe, role_session
from .etl import read_stg
from .security import pseudonymize

EMAIL_RE = re.compile(r"^[a-z0-9._%+-]+@[a-z0-9.-]+\.[a-z]{2,}$")
PHONE_RE = re.compile(r"^08\d{8,12}$")


@dataclass
class Rule:
    """Definisi satu aturan data quality (DQ) deterministik untuk satu tabel staging.

    Field:
        rule_id: ID unik, juga dipakai di monitoring.dq_results, staging.quarantine dan kolom _dq_issues.
        table: nama tabel contract (tanpa prefix stg_) tempat rule dijalankan.
        severity: INFO | WARNING | ERROR | CRITICAL (ERROR bisa naik jadi CRITICAL di evaluate()).
        action: QUARANTINE | DEDUP | FLAG | RECORD - apa yang terjadi pada baris yang gagal.
        description: penjelasan singkat; disimpan sebagai `reason` di quarantine.
        check: fungsi (df, ref) -> Series boolean, True pada baris yang GAGAL; `ref` = hasil _reference_sets().
    """
    rule_id: str
    table: str
    severity: str           # INFO | WARNING | ERROR | CRITICAL
    action: str             # QUARANTINE | DEDUP | FLAG | RECORD
    description: str
    check: Callable[[pd.DataFrame, dict], pd.Series]   # returns True where the row FAILS


def _today():
    """Tanggal hari ini menurut zona waktu Asia/Jakarta (WIB).

    Dipakai rule tanggal (DOB di masa depan / > 100 tahun, submission_date di masa depan) agar batas
    "hari ini" konsisten dengan waktu bisnis lokal, bukan UTC.
    """
    return pd.Timestamp.now(tz="Asia/Jakarta").date()


def _notin(s: pd.Series, allowed) -> pd.Series:
    """Kembalikan Series boolean: True bila nilai TIDAK ada di `allowed` (artinya rule gagal).

    Catatan: NaN/None juga dianggap tidak ada di `allowed`, jadi nilai kosong ikut gagal.
    """
    return ~s.isin(list(allowed))


RULES: list[Rule] = [
    # customers
    Rule("CUS_PK_NOT_NULL", "customers", "CRITICAL", "QUARANTINE", "customer_id must be present",
         lambda d, r: d["customer_id"].isna()),
    Rule("CUS_EMAIL_FORMAT", "customers", "WARNING", "RECORD", "email must match a valid pattern when present",
         lambda d, r: d["email"].notna() & ~d["email"].fillna("").str.match(EMAIL_RE)),
    Rule("CUS_EMAIL_MISSING", "customers", "INFO", "RECORD", "email completeness",
         lambda d, r: d["email"].isna()),
    Rule("CUS_PHONE_FORMAT", "customers", "WARNING", "RECORD", "phone must be 08 + 8-12 digits",
         lambda d, r: d["phone_number"].notna() & ~d["phone_number"].fillna("").str.match(PHONE_RE)),
    Rule("CUS_DOB_VALID", "customers", "ERROR", "QUARANTINE", "date_of_birth not in future, age <= 100",
         lambda d, r: pd.to_datetime(d["date_of_birth"]).gt(pd.Timestamp(_today())) |
         pd.to_datetime(d["date_of_birth"]).lt(pd.Timestamp(_today()) - pd.DateOffset(years=100))),
    Rule("CUS_DUPLICATE_PERSON", "customers", "WARNING", "FLAG",
         "same national_id registered under another customer_id (MDM review)",
         lambda d, r: d["_person_token"].map(r["known_person_tokens"]).pipe(lambda k: k.notna() & (k != d["customer_id"])) |
         d.duplicated("_person_token", keep="first") & d["_person_token"].notna()),
    # policies
    Rule("POL_PK_NOT_NULL", "policies", "CRITICAL", "QUARANTINE", "policy_id must be present",
         lambda d, r: d["policy_id"].isna()),
    Rule("POL_PRODUCT_CODE_VALID", "policies", "ERROR", "QUARANTINE", "product_code must exist in product master",
         lambda d, r: _notin(d["product_code"], r["product_codes"])),
    Rule("POL_CUSTOMER_EXISTS", "policies", "ERROR", "QUARANTINE", "customer must exist and be valid",
         lambda d, r: _notin(d["customer_id"], r["customer_ids"])),
    Rule("POL_STATUS_VALID", "policies", "ERROR", "QUARANTINE", "policy_status within domain",
         lambda d, r: _notin(d["policy_status"], VALID_VALUES["policy_status"])),
    Rule("POL_DATES_VALID", "policies", "ERROR", "QUARANTINE", "end_date >= start_date",
         lambda d, r: pd.to_datetime(d["end_date"]) < pd.to_datetime(d["start_date"])),
    Rule("POL_SUM_ASSURED_PRESENT", "policies", "ERROR", "QUARANTINE", "sum_assured not null and > 0",
         lambda d, r: d["sum_assured"].isna() | (d["sum_assured"] <= 0)),
    Rule("POL_PREMIUM_POSITIVE", "policies", "ERROR", "QUARANTINE", "annual_premium > 0",
         lambda d, r: d["annual_premium"].isna() | (d["annual_premium"] <= 0)),
    # premium schedules
    Rule("SCH_POLICY_EXISTS", "premium_schedules", "ERROR", "QUARANTINE", "schedule policy exists",
         lambda d, r: _notin(d["policy_id"], r["policy_ids"])),
    # premium payments
    Rule("PAY_DUPLICATE_REFERENCE", "premium_payments", "WARNING", "DEDUP", "payment_reference must be unique",
         lambda d, r: d["payment_reference"].map(r["known_payment_refs"]).pipe(lambda k: k.notna() & (k != d["payment_id"])) |
         d.sort_values("payment_id").duplicated("payment_reference", keep="first").reindex(d.index)),
    Rule("PAY_AMOUNT_PRESENT", "premium_payments", "ERROR", "QUARANTINE", "paid_amount not null and > 0",
         lambda d, r: d["paid_amount"].isna() | (d["paid_amount"] <= 0)),
    Rule("PAY_SCHEDULE_EXISTS", "premium_payments", "ERROR", "QUARANTINE", "schedule_id references a schedule",
         lambda d, r: _notin(d["schedule_id"], r["schedule_ids"])),
    Rule("PAY_POLICY_EXISTS", "premium_payments", "ERROR", "QUARANTINE", "policy_id references a valid policy",
         lambda d, r: _notin(d["policy_id"], r["policy_ids"])),
    Rule("PAY_STATUS_VALID", "premium_payments", "ERROR", "QUARANTINE", "payment_status within domain",
         lambda d, r: _notin(d["payment_status"], VALID_VALUES["payment_status"])),
    # claims
    Rule("CLM_PK_NOT_NULL", "claims", "CRITICAL", "QUARANTINE", "claim_id must be present",
         lambda d, r: d["claim_id"].isna()),
    Rule("CLM_DUPLICATE_CLAIM_NUMBER", "claims", "WARNING", "DEDUP", "claim_number unique (resent records removed)",
         lambda d, r: d["claim_number"].map(r["known_claim_numbers"]).pipe(lambda k: k.notna() & (k != d["claim_id"])) |
         d.sort_values("claim_id").duplicated("claim_number", keep="first").reindex(d.index)),
    Rule("CLM_POLICY_EXISTS", "claims", "ERROR", "QUARANTINE", "claim must reference an existing valid policy",
         lambda d, r: _notin(d["policy_id"], r["policy_ids"])),
    Rule("CLM_AMOUNT_POSITIVE", "claims", "ERROR", "QUARANTINE", "claimed_amount > 0",
         lambda d, r: d["claimed_amount"].isna() | (d["claimed_amount"] <= 0)),
    Rule("CLM_AMOUNT_VS_SUM_ASSURED", "claims", "ERROR", "QUARANTINE", "claimed_amount <= 5 x sum_assured",
         lambda d, r: d["claimed_amount"] > 5 * d["policy_id"].map(r["sum_assured"]).fillna(float("inf"))),
    Rule("CLM_AMOUNT_ABOVE_SA_WARN", "claims", "WARNING", "RECORD", "claimed_amount > 1.1 x sum_assured",
         lambda d, r: d["claimed_amount"] > 1.1 * d["policy_id"].map(r["sum_assured"]).fillna(float("inf"))),
    Rule("CLM_INCIDENT_BEFORE_SUBMISSION", "claims", "ERROR", "QUARANTINE", "incident_date <= submission_date",
         lambda d, r: pd.to_datetime(d["incident_date"]) > pd.to_datetime(d["submission_date"])),
    Rule("CLM_SUBMISSION_NOT_FUTURE", "claims", "ERROR", "QUARANTINE", "submission_date not in the future",
         lambda d, r: pd.to_datetime(d["submission_date"]) > pd.Timestamp(_today())),
    Rule("CLM_STATUS_VALID", "claims", "ERROR", "QUARANTINE", "claim_status within domain",
         lambda d, r: _notin(d["claim_status"], VALID_VALUES["claim_status"])),
    Rule("CLM_TYPE_PRESENT", "claims", "WARNING", "RECORD", "claim_type present (published as UNKNOWN)",
         lambda d, r: d["claim_type"].isna()),
    # assessments / settlements
    Rule("ASM_CLAIM_EXISTS", "claim_assessments", "ERROR", "QUARANTINE", "assessment refers to a known claim",
         lambda d, r: _notin(d["claim_id"], r["claim_ids"])),
    Rule("ASM_DECISION_VALID", "claim_assessments", "ERROR", "QUARANTINE", "decision within domain",
         lambda d, r: _notin(d["decision"], VALID_VALUES["decision"])),
    Rule("SET_CLAIM_EXISTS", "claim_settlements", "ERROR", "QUARANTINE", "settlement refers to a known claim",
         lambda d, r: _notin(d["claim_id"], r["claim_ids"])),
    Rule("SET_AMOUNT_LE_ASSESSED", "claim_settlements", "ERROR", "QUARANTINE", "settled_amount <= assessed_amount",
         lambda d, r: d["settled_amount"] > d["claim_id"].map(r["assessed_amount"]).fillna(float("inf")) + 0.01),
]
RULE_ORDER = ["products", "agents", "customers", "policies", "beneficiaries", "premium_schedules",
              "premium_payments", "claims", "claim_assessments", "claim_settlements", "claim_investigation_outcomes"]


def load_extra_rules() -> list[Rule]:
    """Praktikum hook (M3): extra rules from a LOCAL, trusted Python file.

    Set MSIG_EXTRA_RULES=17_Praktikum/M3_Data_Quality_Anomaly/latihan/m3_rule_baru.py (in .env or the shell).
    The file must define RULES_TAMBAHAN = [Rule(...), ...]. Unset -> no extra rules (default behaviour).
    """
    path = os.getenv("MSIG_EXTRA_RULES")
    if not path:
        return []
    from .config import PATHS
    file = Path(path) if Path(path).is_absolute() else PATHS.root / path
    where = f"(MSIG_EXTRA_RULES={path})"
    if not file.is_file():
        raise FileNotFoundError(f"File rule tambahan tidak ditemukan: {file} {where}. Path relatif dihitung dari "
                                "root proyek; kosongkan MSIG_EXTRA_RULES bila tidak dipakai.")
    spec = importlib.util.spec_from_file_location("msig_extra_rules", file)
    mod = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(mod)
    except Exception as exc:  # noqa: BLE001 — participant file: report which file broke, keep original error
        raise RuntimeError(f"Gagal memuat file rule tambahan {file} {where}: {type(exc).__name__}: {exc}") from exc
    extra = list(getattr(mod, "RULES_TAMBAHAN", []))
    known = {r.rule_id for r in RULES}
    for r in extra:
        if not isinstance(r, Rule):
            raise TypeError(f"RULES_TAMBAHAN di {file} berisi objek bukan Rule: {r!r}")
        if r.severity not in {"INFO", "WARNING", "ERROR", "CRITICAL"} or r.table not in RULE_ORDER:
            raise ValueError(f"Rule {r.rule_id} di {file}: severity/table tidak valid")
        if r.rule_id in known:
            raise ValueError(f"Rule id {r.rule_id} di {file} sudah dipakai")
        known.add(r.rule_id)
    return extra


def active_rules() -> list[Rule]:
    """Daftar rule yang berlaku: RULES bawaan ditambah rule praktikum dari load_extra_rules() (jika di-set).

    File rule tambahan dibaca ulang setiap kali fungsi ini dipanggil.
    """
    return RULES + load_extra_rules()


def _reference_sets(conn) -> dict:
    """Muat reference data dari warehouse untuk rule lintas tabel (referential integrity, duplikat lintas batch).

    Isinya data yang SUDAH terpublikasi: product_codes, customer_ids, policy_ids, schedule_ids, claim_ids (set),
    serta mapping known_person_tokens (customer_pseudo_id -> customer_id terkecil), sum_assured per policy,
    known_payment_refs, known_claim_numbers dan assessed_amount per claim. Selama evaluate() berjalan,
    dict ini ditambah baris lolos (status VALID/WARNING) dari batch saat ini lewat _extend_refs().
    """
    q = lambda sql: pd.read_sql(text(sql), conn)  # noqa: E731
    return {
        "product_codes": set(q("SELECT product_code FROM warehouse.dim_product")["product_code"]),
        "customer_ids": set(q("SELECT customer_id FROM warehouse.dim_customer")["customer_id"]),
        "known_person_tokens": q("SELECT customer_pseudo_id, min(customer_id) AS customer_id FROM warehouse.dim_customer "
                                 "GROUP BY 1").set_index("customer_pseudo_id")["customer_id"].to_dict(),
        "policy_ids": set(q("SELECT policy_id FROM warehouse.dim_policy")["policy_id"]),
        "sum_assured": q("SELECT policy_id, sum_assured FROM warehouse.dim_policy").set_index("policy_id")["sum_assured"].astype(float).to_dict(),
        "schedule_ids": set(q("SELECT schedule_id FROM warehouse.fact_premium_schedule")["schedule_id"]),
        "known_payment_refs": q("SELECT payment_reference, payment_id FROM warehouse.fact_premium_payment").set_index("payment_reference")["payment_id"].to_dict(),
        "known_claim_numbers": q("SELECT claim_number, claim_id FROM warehouse.fact_claim").set_index("claim_number")["claim_id"].to_dict(),
        "claim_ids": set(q("SELECT claim_id FROM warehouse.fact_claim")["claim_id"]),
        "assessed_amount": q("SELECT claim_id, assessed_amount FROM warehouse.fact_claim WHERE assessed_amount IS NOT NULL")
        .set_index("claim_id")["assessed_amount"].astype(float).to_dict(),
    }


def _extend_refs(ref: dict, table: str, valid: pd.DataFrame) -> None:
    """After validating a parent table, its VALID rows become reference data for children.

    Dengan begitu child dalam batch yang sama (mis. claim untuk policy baru) tidak dianggap orphan.
    Fungsi ini mengubah `ref` secara in-place. Untuk claim_assessments, bila satu claim punya beberapa
    assessment, assessed_amount yang dipakai adalah versi dengan updated_at terakhir.
    """
    if table == "products":
        ref["product_codes"] |= set(valid["product_code"])
    elif table == "customers":
        ref["customer_ids"] |= set(valid["customer_id"].astype(int))
    elif table == "policies":
        ref["policy_ids"] |= set(valid["policy_id"].astype(int))
        ref["sum_assured"].update(valid.set_index("policy_id")["sum_assured"].astype(float).to_dict())
    elif table == "premium_schedules":
        ref["schedule_ids"] |= set(valid["schedule_id"].astype(int))
    elif table == "claims":
        ref["claim_ids"] |= set(valid["claim_id"].astype(int))
    elif table == "claim_assessments":
        ref["assessed_amount"].update(valid.sort_values("updated_at").set_index("claim_id")["assessed_amount"].astype(float).to_dict())


def evaluate(run_id: str) -> dict:
    """Run all rules, write dq_results, quarantine failing rows, update stg statuses, decide the gate.

    Berjalan dengan role msig_staging_processor, tabel diproses menurut RULE_ORDER (parent sebelum child).
    Per rule:
      * hasil (jumlah gagal, failure_rate, severity) ditulis ke monitoring.dq_results (rule_engine='CUSTOM')
      * rule ERROR dengan failure_rate > max_error_rate_before_critical DAN >= 5 baris gagal naik jadi CRITICAL
      * status baris: QUARANTINE -> QUARANTINED; DEDUP -> DUPLICATE (+ _is_duplicate); FLAG/RECORD dengan
        severity WARNING -> WARNING. Status yang lebih berat tidak ditimpa oleh yang lebih ringan.
      * baris QUARANTINE (severity di quarantine_on) dan DEDUP disalin ke staging.quarantine untuk audit
    Lalu _dq_status/_dq_issues/_is_duplicate di staging.stg_<tabel> di-update. Semua tulisan idempotent per
    run_id (delete-then-insert). Untuk customers, national_id di-pseudonymize jadi `_person_token` (kolom
    sementara, tidak disimpan) agar deteksi duplikat orang tidak memakai PII mentah.

    Returns:
        hasil decide_gate(): dict keputusan gate (PASS / PASS_WITH_WARNINGS / FAIL) beserta rinciannya.
    """
    dq_cfg = CFG["data_quality"]
    results, quarantine_rows, status_updates = [], [], {}
    rules = active_rules()
    with role_session("msig_staging_processor") as conn:
        ref = _reference_sets(conn)
        for table in RULE_ORDER:
            df = read_stg(conn, table, run_id)
            if df.empty:
                continue
            pk = TABLES[table]["pk"][0]
            if table == "customers":
                df["_person_token"] = df["national_id"].map(lambda v: pseudonymize(v, "PER") if v else None)
            status = pd.Series("VALID", index=df.index)
            issues = pd.Series([[] for _ in range(len(df))], index=df.index)
            is_dup = pd.Series(False, index=df.index)
            for rule in [r for r in rules if r.table == table]:
                fail = rule.check(df, ref).fillna(False).astype(bool)
                n_fail, n = int(fail.sum()), len(df)
                rate = n_fail / n if n else 0.0
                severity = rule.severity
                if (severity == "ERROR" and rate > dq_cfg["max_error_rate_before_critical"] and n_fail >= 5):
                    severity = "CRITICAL"  # systemic problem, not isolated bad records
                results.append({"run_id": run_id, "table_name": table, "rule_id": rule.rule_id, "rule_engine": "CUSTOM",
                                "severity": severity, "evaluated_rows": n, "failed_rows": n_fail,
                                "failure_rate": round(rate, 5), "passed": n_fail == 0,
                                "details": json.dumps({"description": rule.description, "action": rule.action,
                                                       "base_severity": rule.severity})})
                if not n_fail:
                    continue
                for i in df.index[fail]:
                    issues[i].append(rule.rule_id)
                if rule.action == "DEDUP":
                    is_dup |= fail
                    status[fail & (status == "VALID")] = "DUPLICATE"
                elif rule.action == "QUARANTINE" and severity in dq_cfg["quarantine_on"]:
                    status[fail] = "QUARANTINED"
                elif rule.action in ("FLAG", "RECORD") and severity == "WARNING":
                    status[fail & (status == "VALID")] = "WARNING"
                if rule.action in ("QUARANTINE", "DEDUP") and (severity in dq_cfg["quarantine_on"] or rule.action == "DEDUP"):
                    for _, row in df[fail].iterrows():
                        quarantine_rows.append({
                            "run_id": run_id, "table_name": table, "record_pk": int(row[pk]) if pd.notna(row[pk]) else None,
                            "rule_id": rule.rule_id, "severity": severity, "reason": rule.description,
                            "record_payload": row.drop(labels=[c for c in row.index if c.startswith("_")]).to_json(
                                date_format="iso", default_handler=str)})
            valid = df[status.isin(["VALID", "WARNING"])]
            _extend_refs(ref, table, valid)
            if table == "customers":
                for tok, cid in zip(valid["_person_token"], valid["customer_id"]):
                    if tok and tok not in ref["known_person_tokens"]:
                        ref["known_person_tokens"][tok] = cid
            status_updates[table] = pd.DataFrame({"pk": df[pk].astype("Int64"), "status": status,
                                                  "issues": issues.map(lambda x: ",".join(x) or None),
                                                  "dup": is_dup})
        # persist dq results + quarantine + statuses
        conn.execute(text("DELETE FROM monitoring.dq_results WHERE run_id = :r AND rule_engine = 'CUSTOM'"), {"r": run_id})
        if results:
            conn.execute(text("""INSERT INTO monitoring.dq_results (run_id, table_name, rule_id, rule_engine, severity,
                evaluated_rows, failed_rows, failure_rate, passed, details) VALUES (:run_id, :table_name, :rule_id,
                :rule_engine, :severity, :evaluated_rows, :failed_rows, :failure_rate, :passed, CAST(:details AS JSONB))"""),
                results)
        conn.execute(text("DELETE FROM staging.quarantine WHERE run_id = :r"), {"r": run_id})
        if quarantine_rows:
            qdf = pd.DataFrame(quarantine_rows).drop_duplicates(["table_name", "record_pk", "rule_id"])
            copy_dataframe(qdf, "staging.quarantine", conn,
                           ["run_id", "table_name", "record_pk", "rule_id", "severity", "reason", "record_payload"])
        for table, upd in status_updates.items():
            pk = TABLES[table]["pk"][0]
            conn.execute(text("CREATE TEMP TABLE IF NOT EXISTS tmp_dq (pk BIGINT, status TEXT, issues TEXT, dup BOOLEAN) "
                              "ON COMMIT DROP"))
            conn.execute(text("TRUNCATE tmp_dq"))
            copy_dataframe(upd.assign(dup=upd["dup"].map({True: "true", False: "false"})), "tmp_dq", conn)
            conn.execute(text(f"""UPDATE staging.stg_{table} s SET _dq_status = t.status, _dq_issues = t.issues,
                                  _is_duplicate = t.dup FROM tmp_dq t
                                  WHERE s._run_id = :r AND s.{pk} = t.pk"""), {"r": run_id})
    return decide_gate(run_id, results, len(quarantine_rows))


def decide_gate(run_id: str, custom_results: list[dict], quarantined: int) -> dict:
    """Combine custom-rule results with Great Expectations results into a single gate decision.

    Hasil GX dibaca dari monitoring.dq_results (rule_engine='GX'), jadi gx_suite.run_gx() harus sudah jalan
    untuk run_id ini. Aturan keputusan:
      * ada rule CRITICAL gagal (custom atau GX)                 -> FAIL (publikasi diblokir)
      * ada WARNING custom gagal dan allow_warnings = false      -> FAIL
      * ada WARNING atau ERROR custom gagal                      -> PASS_WITH_WARNINGS (baris ERROR sudah dikarantina)
      * selain itu                                               -> PASS
    Kegagalan GX dengan severity WARNING tidak memengaruhi keputusan, hanya ikut dihitung di rules_evaluated.
    "Rule CRITICAL" di atas berarti severity yang tercantum di config `data_quality.block_on` (default
    [CRITICAL]); kunci hasil tetap bernama `critical_rules` agar kompatibel dengan incident/LLM/Airflow.
    """
    with role_session("msig_staging_processor") as conn:
        gx = pd.read_sql(text("SELECT rule_id, severity, passed, failed_rows FROM monitoring.dq_results "
                              "WHERE run_id = :r AND rule_engine = 'GX'"), conn, params={"r": run_id})
    block_on = {str(s).upper() for s in (CFG["data_quality"].get("block_on") or ["CRITICAL"])}
    critical = [r["rule_id"] for r in custom_results if r["severity"] in block_on and not r["passed"]]
    critical += [f"GX:{x}" for x in gx[(gx["severity"].isin(block_on)) & (~gx["passed"])]["rule_id"]]
    warnings = [r["rule_id"] for r in custom_results
                if r["severity"] == "WARNING" and not r["passed"] and r["rule_id"] not in critical]
    errors = [r["rule_id"] for r in custom_results
              if r["severity"] == "ERROR" and not r["passed"] and r["rule_id"] not in critical]
    if critical:
        decision = "FAIL"
    elif warnings and not CFG["data_quality"]["allow_warnings"]:
        decision = "FAIL"
    elif warnings or errors:
        decision = "PASS_WITH_WARNINGS"
    else:
        decision = "PASS"
    return {"decision": decision, "critical_rules": critical, "error_rules_quarantined": errors,
            "warning_rules": warnings, "quarantined_records": quarantined,
            "rules_evaluated": len(custom_results) + len(gx), "policy": CFG["data_quality"]}
