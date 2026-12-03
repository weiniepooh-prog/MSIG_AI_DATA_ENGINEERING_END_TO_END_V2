"""Static validation of the Docker Compose profiles (Docker is not installed on the build machine)."""
from __future__ import annotations

import json
import re
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
DOCKER = ROOT / "13_Infrastructure" / "docker"
COMPOSE = yaml.safe_load((DOCKER / "docker-compose.yml").read_text())
SERVICES = COMPOSE["services"]
SECRET_KEY = re.compile(r"(PASSWORD|SECRET|API_KEY|FERNET|SALT|TOKEN)", re.I)


def test_profiles_present():
    profiles = {p for s in SERVICES.values() for p in s.get("profiles", [])}
    assert {"core", "airflow", "observability", "app", "streaming", "cdc"} <= profiles


def test_images_pinned_no_latest():
    for name, s in SERVICES.items():
        assert "image" in s or "build" in s, name
        if "image" in s and "/" in s["image"] or ":" in s.get("image", ""):
            tag = s["image"].rsplit(":", 1)
            assert len(tag) == 2 and tag[1] not in ("latest", ""), f"{name} image not pinned"


def test_healthchecks_on_long_running_services():
    one_shot = {"bootstrap", "airflow-init"}
    for name, s in SERVICES.items():
        if name not in one_shot:
            assert "healthcheck" in s, f"{name} lacks healthcheck"


def test_no_inline_secrets():
    for name, s in SERVICES.items():
        env = s.get("environment", {})
        if isinstance(env, dict):
            for k, v in env.items():
                if SECRET_KEY.search(k) and v not in (None, ""):
                    assert "${" in str(v), f"{name}.{k} must come from .env"
    raw = (DOCKER / "docker-compose.yml").read_text()
    assert "sk-or-" not in raw and "sb_secret" not in raw


def test_named_volumes_declared_and_ports_loopback():
    declared = set(COMPOSE["volumes"])
    for name, s in SERVICES.items():
        for v in s.get("volumes", []):
            src = str(v).split(":")[0]
            if not src.startswith((".", "/")):
                assert src in declared, f"{name}: volume {src} not declared"
        for p in s.get("ports", []):
            assert str(p).startswith("127.0.0.1:"), f"{name} exposes {p} beyond localhost"


def test_separate_airflow_metadata_db_and_mounts_exist():
    conn = SERVICES["airflow-init"]["environment"]["AIRFLOW__DATABASE__SQL_ALCHEMY_CONN"]
    assert "@airflow-db:" in conn and "msig_ai_de" not in conn
    for name, s in SERVICES.items():
        for v in s.get("volumes", []):
            src = str(v).split(":")[0]
            if src.startswith("."):
                assert (DOCKER / src).resolve().exists(), f"{name}: missing mount source {src}"


def test_docker_prometheus_targets_and_connector_json():
    prom = yaml.safe_load((DOCKER / "prometheus" / "prometheus.docker.yml").read_text())
    targets = [t for j in prom["scrape_configs"] for sc in j["static_configs"] for t in sc["targets"]]
    assert "exporter:9108" in targets
    cfg = json.loads((ROOT / "04_Data_Engineering_Fundamentals/streaming/cdc/debezium_postgres_connector.json").read_text())
    c = cfg["config"]
    assert c["plugin.name"] == "pgoutput" and "source.claims" in c["table.include.list"]
    assert c["database.password"].startswith("${file:")
