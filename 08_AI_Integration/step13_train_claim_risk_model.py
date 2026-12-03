"""step13_train_claim_risk_model.py — Train + compare educational claim-risk classifiers (LR vs RF).

Objective : Leakage-safe, as-of features; chronological split; label-cutoff (only labels known at training
            time); model comparison (ROC-AUC, PR-AUC, Brier, precision/recall/F1 at thresholds);
            parsimony-based selection; registry + optional controlled activation.
DISCLAIMER: Educational model on SYNTHETIC data. Advisory only — never approves or rejects claims.
Output    : 08_AI_Integration/models/claim_risk_classifier/<version>/, outputs/claim_risk/claim_risk_model_evaluation.json
Command   : python 08_AI_Integration/step13_train_claim_risk_model.py --activate
"""
from __future__ import annotations

import argparse
import json

from msig_de.risk import train

ap = argparse.ArgumentParser()
ap.add_argument("--activate", action="store_true")
res = train(activate_model=ap.parse_args().activate)
print(json.dumps({k: res[k] for k in ("registry", "selected", "comparison", "trainer_only_eval", "train_rows",
                                      "test_rows", "label_cutoff")}, indent=2, default=str))
