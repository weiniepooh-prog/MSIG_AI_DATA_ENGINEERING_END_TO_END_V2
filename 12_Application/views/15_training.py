"""Page C — Model Development & Training (Lifecycle 2): Batch Anomaly Detection vs Claim Risk Classification.

Retraining/aktivasi TIDAK disediakan sebagai tombol (mengubah model registry & perilaku pipeline); entry point
ditampilkan untuk dijalankan trainer di terminal dengan persetujuan. Evaluasi vs ground truth trainer_only
hanya di Trainer Mode.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import pandas as pd  # noqa: E402
import streamlit as st  # noqa: E402

from app_common import ROOT, page_header, query, read_json  # noqa: E402
from learning.auth import is_trainer, trainer_only  # noqa: E402
from learning.catalog import TRAINING  # noqa: E402
from learning.render import evidence_label, source_viewer, walkthrough_section  # noqa: E402

page_header("C. Model Development & Training",
            "Training → evaluation → threshold → artifact → registry (CANDIDATE) → activation (ACTIVE). Dua model "
            "terpisah: anomali per HARI dan risiko per KLAIM.")
MODELS = {
    "anomaly": dict(name="batch_anomaly_iforest", title="Batch Anomaly Detection (Isolation Forest + robust seasonal)",
                    entry="python 06_Data_Quality_Anomaly_Detection/step11_train_anomaly_model.py [--activate]",
                    evidence="15_Execution_Evidence/06_dq_anomaly/step11_train_anomaly.json",
                    src=[("msig_de/anomaly_model.py", "train, _if_score"), ("msig_de/anomaly.py", "build_features, statistical_detectors"),
                         ("msig_de/model_registry.py", "save_and_register, activate, load_active")],
                    doc="STEP TRAIN-01 — Batch anomaly model training (step11)"),
    "risk": dict(name="claim_risk_classifier", title="Claim Risk Classification (Logistic Regression vs Random Forest)",
                 entry="python 08_AI_Integration/step13_train_claim_risk_model.py [--activate]",
                 evidence="15_Execution_Evidence/08_ai/step13_train_claim_risk.json",
                 src=[("msig_de/risk.py", "train, build_features, assert_no_leakage, _metrics, categorize"),
                      ("msig_de/model_registry.py", "save_and_register, activate, load_active")],
                 doc="STEP TRAIN-02 — Claim risk model training (step13)"),
}
st.markdown("**Prasyarat:** full load sudah sukses (batch_metrics & klaim berlabel tersedia). Weekly retraining: "
            "DAG 05 `msig_05_model_training` (`msig_de/training_tasks.py`: prepare_history → train_anomaly / "
            "train_risk → evaluate → activate bila disetujui).")
for key, tab in zip(MODELS, st.tabs([m["title"] for m in MODELS.values()])):
    m = MODELS[key]
    with tab:
        st.code(m["entry"], language="bash")
        st.dataframe(pd.DataFrame(TRAINING[key], columns=["Tahap", "Detail", "Function"]), hide_index=True,
                     width="stretch")
        evidence_label("current")
        try:
            reg = query("SELECT model_version, model_type, status, trained_at, activated_at, activated_by, training_window, "
                        "artifact_sha256, feature_list, params, metrics FROM governance.model_registry WHERE model_name = :n "
                        "ORDER BY trained_at DESC LIMIT 20", {"n": m["name"]}, "msig_governance_reviewer")
        except Exception as exc:  # noqa: BLE001
            reg = pd.DataFrame()
            st.error(f"Registry tidak terbaca: {type(exc).__name__}")
        if reg.empty:
            st.info("Belum ada versi model terdaftar (EVIDENCE NOT AVAILABLE).")
        else:
            st.dataframe(reg.drop(columns=["feature_list", "params", "metrics"]), hide_index=True, width="stretch")
            act = reg[reg.status == "ACTIVE"]
            row = (act if not act.empty else reg).iloc[0]
            st.markdown(f"**Versi {'ACTIVE' if not act.empty else 'terbaru'}: `{row.model_version}`**")
            c1, c2 = st.columns(2)
            c1.write({"features": row.feature_list})
            c2.write({"params": row.params})
            met = row.metrics if isinstance(row.metrics, dict) else {}
            public = {k: v for k, v in met.items() if "trainer_only" not in k} if key == "risk" else \
                {k: v for k, v in met.items() if k == "note"}
            st.markdown("**Metrics**")
            st.json(public, expanded=False)
            if is_trainer():
                with st.expander("Trainer: metrics lengkap (termasuk evaluasi vs ground truth trainer_only)"):
                    st.json(met, expanded=False)
            else:
                st.caption("Evaluasi detector/model vs ground truth trainer_only → Trainer Mode.")
        ev = read_json(m["evidence"])
        if ev:
            with st.expander(f"Evidence file: {m['evidence']}"):
                st.json(ev if is_trainer() else {k: v for k, v in ev.items() if "trainer" not in k and "evaluation" not in k},
                        expanded=False)
        if key == "anomaly":
            plot = ROOT / "06_Data_Quality_Anomaly_Detection/outputs/anomaly/anomaly_detection_plot.png"
            if plot.exists() and trainer_only("Plot anomali vs ground truth"):
                st.image(str(plot))
        with st.expander("📘 Walkthrough & source code"):
            sec = walkthrough_section(m["doc"])
            if sec and st.toggle("Tampilkan section walkthrough", key=f"tr_doc_{key}"):
                st.markdown(sec[:30000])
            source_viewer(m["src"], key=f"tr_src_{key}")
