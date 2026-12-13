"""Page 7 — Anomalies & baseline (batch metrics, detectors, model registry, guarded review)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pandas as pd  # noqa: E402
import streamlit as st  # noqa: E402
from sqlalchemy import text  # noqa: E402

from app_common import ROOT, confirm_button, page_header, query, read_json, safe_df  # noqa: E402
from msig_de.db import role_session  # noqa: E402

page_header("Anomali & Baseline", "Batch = klaim yang tiba pada hari kalender (created_at, Asia/Jakarta). "
            "Anomali memicu investigasi + human review, tidak pernah auto-reject.")
bm = safe_df("""SELECT b.batch_date, b.claim_count, (a.details->>'seasonal_baseline')::float AS seasonal_baseline,
                       b.median_claimed_amount, b.duplicate_rate, b.invalid_rate
                FROM monitoring.batch_metrics b LEFT JOIN monitoring.anomaly_results a
                  ON a.batch_date = b.batch_date AND a.detector = 'robust_seasonal' ORDER BY 1""")
an = safe_df("SELECT batch_date, detector, model_version, anomaly_score, threshold, is_anomaly, review_status, "
             "anomaly_id FROM monitoring.anomaly_results ORDER BY batch_date DESC")
if bm is not None and not bm.empty:
    bm["batch_date"] = pd.to_datetime(bm["batch_date"])
    flagged = set(pd.to_datetime(an[an["is_anomaly"]]["batch_date"])) if an is not None and not an.empty else set()
    bm["flagged_count"] = bm["claim_count"].where(bm["batch_date"].isin(flagged))
    st.subheader("Volume harian vs same-weekday baseline (titik = flagged)")
    st.line_chart(bm.set_index("batch_date")[["claim_count", "seasonal_baseline"]])
    st.scatter_chart(bm.set_index("batch_date")[["flagged_count"]].dropna())
    st.subheader("Median claimed amount (robust terhadap klaim DEATH/CI yang sangat besar)")
    st.line_chart(bm.set_index("batch_date")[["median_claimed_amount"]])
if an is not None and not an.empty:
    det = st.multiselect("Detector", sorted(an["detector"].unique()), default=sorted(an["detector"].unique()))
    only = st.checkbox("Hanya yang anomalous", value=True)
    view = an[an["detector"].isin(det) & (an["is_anomaly"] if only else True)]
    st.dataframe(view.head(200), hide_index=True, width="stretch")
    st.subheader("Review (peran governance reviewer)")
    pend = an[an["review_status"] == "PENDING_REVIEW"]
    if not pend.empty:
        aid = st.selectbox("anomaly_id", pend["anomaly_id"].head(100))
        decision = st.selectbox("Keputusan", ["CONFIRMED_ANOMALY", "FALSE_POSITIVE", "EXPECTED_BUSINESS_EVENT"])
        if confirm_button("Simpan review", "anom_review"):
            with role_session("msig_governance_reviewer") as conn:
                conn.execute(text("UPDATE monitoring.anomaly_results SET review_status = :s WHERE anomaly_id = :i"),
                             {"s": decision, "i": int(aid)})
                conn.execute(text("INSERT INTO governance.audit_log (actor, db_role, action, object_name, outcome, details) "
                                  "VALUES ('streamlit_ui', current_user, 'ANOMALY_REVIEW', :o, 'ALLOWED', "
                                  "CAST(:d AS JSONB))"), {"o": f"anomaly:{aid}", "d": f'{{"decision": "{decision}"}}'})
            query.clear()
            st.success("Review tersimpan + audit log.")
st.subheader("Model registry (anomaly)")
reg = safe_df("SELECT model_name, model_version, status, trained_at, activated_at, activated_by FROM "
              "governance.model_registry WHERE model_name = 'batch_anomaly_iforest' ORDER BY trained_at DESC",
              role="msig_governance_reviewer")
if reg is not None and not reg.empty:
    st.dataframe(reg, hide_index=True, width="stretch")
ev = read_json("06_Data_Quality_Anomaly_Detection/outputs/anomaly/anomaly_model_evaluation.json")
from learning.auth import is_trainer  # noqa: E402
if ev and not is_trainer():
    st.caption("🔒 Evaluasi detector vs ground truth (trainer_only) hanya di Trainer Mode.")
if ev and is_trainer():
    rows = [{"detector": k, **{f"test_{m}": v["test_period"][m] for m in ("precision", "recall", "f1")},
             **{f"full_{m}": v["full_period"][m] for m in ("precision", "recall", "f1")},
             "drift_days_flagged": v.get("gradual_drift_days_flagged")}
            for k, v in ev.get("evaluation", {}).items() if k != "note"]
    st.subheader("Evaluasi detector vs ground truth (trainer-only)")
    st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch")
    st.caption(ev.get("evaluation", {}).get("note", ""))
plot = ROOT / "06_Data_Quality_Anomaly_Detection/outputs/anomaly/anomaly_detection_plot.png"
if plot.exists():
    st.image(str(plot))
