"""Minimal model registry (governance.model_registry) with controlled activation.

Lifecycle: CANDIDATE (trained + evaluated) → ACTIVE (explicit, audited activation) → RETIRED.
Exactly one ACTIVE version per model_name. Inference always loads the ACTIVE version and verifies the
artifact SHA-256 against the registry before unpickling (tamper detection; joblib/pickle must only
ever load trusted artifacts).
"""
from __future__ import annotations

import getpass
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

import joblib
from sqlalchemy import text

from .config import PATHS
from .db import get_engine


def sha256_file(path: Path) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def save_and_register(model_name: str, model_obj, metadata: dict, model_type: str, training_window: str,
                      features: list[str], params: dict, metrics: dict, notes: str = "") -> dict:
    version = datetime.now(timezone.utc).strftime("v%Y%m%d%H%M%S")
    folder = PATHS.models / model_name / version
    folder.mkdir(parents=True, exist_ok=True)
    artifact = folder / "model.joblib"
    joblib.dump(model_obj, artifact)
    digest = sha256_file(artifact)
    meta = {**metadata, "model_name": model_name, "model_version": version, "artifact_sha256": digest,
            "features": features, "params": params, "metrics": metrics, "training_window": training_window,
            "trained_at": datetime.now(timezone.utc).isoformat(), "educational_disclaimer":
            "Educational model trained on SYNTHETIC data. Not validated for production decisions."}
    (folder / "metadata.json").write_text(json.dumps(meta, indent=2, default=str))
    with get_engine().begin() as c:
        c.execute(text("""INSERT INTO governance.model_registry (model_name, model_version, model_type, artifact_path,
            artifact_sha256, trained_at, training_window, feature_list, params, metrics, status, notes)
            VALUES (:n, :v, :t, :p, :h, now(), :w, CAST(:f AS JSONB), CAST(:pa AS JSONB), CAST(:m AS JSONB),
                    'CANDIDATE', :no)"""),
            {"n": model_name, "v": version, "t": model_type, "p": str(artifact.relative_to(PATHS.root)), "h": digest,
             "w": training_window, "f": json.dumps(features), "pa": json.dumps(params, default=str),
             "m": json.dumps(metrics, default=str), "no": notes})
    return {"model_name": model_name, "model_version": version, "artifact": str(artifact), "sha256": digest}


def activate(model_name: str, version: str, actor: str | None = None) -> None:
    actor = actor or getpass.getuser()
    with get_engine().begin() as c:
        exists = c.execute(text("SELECT 1 FROM governance.model_registry WHERE model_name = :n AND model_version = :v"),
                           {"n": model_name, "v": version}).scalar()
        if not exists:
            raise ValueError(f"{model_name}:{version} not registered")
        c.execute(text("UPDATE governance.model_registry SET status = 'RETIRED' WHERE model_name = :n AND status = 'ACTIVE'"),
                  {"n": model_name})
        c.execute(text("""UPDATE governance.model_registry SET status = 'ACTIVE', activated_at = now(), activated_by = :a
                          WHERE model_name = :n AND model_version = :v"""), {"n": model_name, "v": version, "a": actor})
        c.execute(text("""INSERT INTO governance.audit_log (actor, db_role, action, object_name, outcome, details)
                          VALUES (:a, current_user, 'MODEL_ACTIVATE', :o, 'ALLOWED', CAST(:d AS JSONB))"""),
                  {"a": actor, "o": f"{model_name}:{version}", "d": json.dumps({"controlled_activation": True})})


def load_active(model_name: str):
    """Return (model, metadata) for the ACTIVE version, or (None, None) when no model is active."""
    with get_engine().connect() as c:
        row = c.execute(text("""SELECT model_version, artifact_path, artifact_sha256 FROM governance.model_registry
                                WHERE model_name = :n AND status = 'ACTIVE'"""), {"n": model_name}).fetchone()
    if not row:
        return None, None
    path = PATHS.root / row[1]
    if sha256_file(path) != row[2]:
        raise RuntimeError(f"Artifact hash mismatch for {model_name}:{row[0]} — refusing to load")
    meta = json.loads((path.parent / "metadata.json").read_text())
    return joblib.load(path), meta
