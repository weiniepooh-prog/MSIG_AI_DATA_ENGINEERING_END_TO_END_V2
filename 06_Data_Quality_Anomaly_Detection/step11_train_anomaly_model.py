"""step11_train_anomaly_model.py — Train + evaluate the Isolation Forest batch anomaly model (offline).

Objective : Fit on historical batch metrics (chronological split, fixed seed), calibrate the threshold on
            training scores, compare against statistical detectors using trainer-only ground truth.
Input     : monitoring.batch_metrics (computed by the pipeline's batch_metrics task)
Config    : config.yaml › anomaly.* ; --activate promotes the new version to ACTIVE (controlled activation)
Output    : 08_AI_Integration/models/batch_anomaly_iforest/<version>/ (model.joblib + metadata.json),
            governance.model_registry, outputs/anomaly/{anomaly_model_evaluation.json, anomaly_training_scores.csv,
            anomaly_detection_plot.png}
Command   : python 06_Data_Quality_Anomaly_Detection/step11_train_anomaly_model.py --activate
"""
from __future__ import annotations

import argparse
import json

from msig_de.anomaly_model import train

ap = argparse.ArgumentParser()
ap.add_argument("--activate", action="store_true")
res = train(activate_model=ap.parse_args().activate)
print(json.dumps({"model": res["registry"], "threshold": res["threshold"],
                  "evaluation": {k: v for k, v in res["evaluation"].items() if k != "note"}}, indent=2, default=str))
