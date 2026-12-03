"""Page 8 — AI-enriched claims (advisory only)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pandas as pd  # noqa: E402
import streamlit as st  # noqa: E402

from app_common import page_header, read_json, safe_df  # noqa: E402

page_header("Klaim Ter-enrich AI", "")
st.error("**ADVISORY ONLY** — claim_risk_score adalah model edukasi pada data sintetis. "
         "Tidak pernah dipakai untuk approve/reject klaim otomatis; bukan fraud detection tervalidasi.")
dist = safe_df("""SELECT COALESCE(claim_risk_category, 'NOT_SCORED') AS category, count(*) AS claims,
                         round(avg(claim_risk_score)::numeric, 4) AS mean_score
                  FROM warehouse.fact_claim GROUP BY 1 ORDER BY 1""", role="msig_analyst")
if dist is not None and not dist.empty:
    c1, c2 = st.columns([1, 2])
    c1.dataframe(dist, hide_index=True)
    c2.bar_chart(dist.set_index("category")["claims"])
st.subheader("Klaim HIGH risk terbaru (customer dipseudonimkan)")
top = safe_df("""SELECT f.claim_number, c.customer_pseudo_id, p.product_code, f.claim_type, f.claimed_amount,
                        f.claim_risk_score, f.risk_model_version, f.risk_inference_timestamp
                 FROM warehouse.fact_claim f JOIN warehouse.dim_customer c ON c.customer_key = f.customer_key
                 JOIN warehouse.dim_product p ON p.product_key = f.product_key
                 WHERE f.claim_risk_category = 'HIGH' ORDER BY f.risk_inference_timestamp DESC NULLS LAST,
                 f.claim_risk_score DESC LIMIT 25""", role="msig_analyst")
if top is not None and not top.empty:
    st.dataframe(top, hide_index=True, width="stretch")
ev = read_json("08_AI_Integration/outputs/claim_risk/claim_risk_model_evaluation.json")
if ev:
    st.subheader(f"Perbandingan model (terpilih: {ev.get('selected')})")
    rows = []
    for m, v in ev.get("comparison", {}).items():
        t = v["test"]
        rows.append({"model": m, "roc_auc": t["roc_auc"], "pr_auc": t["pr_auc"], "brier": t["brier"],
                     "base_rate": t["base_rate"], "precision@medium": t["medium_threshold"]["precision"],
                     "recall@medium": t["medium_threshold"]["recall"], "precision@high": t["high_threshold"]["precision"],
                     "recall@high": t["high_threshold"]["recall"]})
    st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch")
    st.caption(f"Train rows {ev.get('train_rows')} / test rows {ev.get('test_rows')}; label cutoff "
               f"{ev.get('label_cutoff')}; split {ev.get('split_date')}. Fitur dihitung AS-OF tanggal submission "
               "(tanpa leakage dari assessment/settlement/outcome).")
    if ev.get("rf_feature_importance"):
        st.bar_chart(pd.Series(ev["rf_feature_importance"], name="importance"))
else:
    st.info("Model belum dilatih (08_AI_Integration/step13_train_claim_risk_model.py).")
