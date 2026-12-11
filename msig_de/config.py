"""Central configuration loader.

Context : Every stage script needs the same paths, dataset settings and thresholds.
Logic   : Non-secret settings come from 00_Project_Configuration/config.yaml;
          secrets come only from environment variables / .env (never from YAML).
Usage   : from msig_de.config import CFG, PATHS, env
"""
from __future__ import annotations

import os
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

import yaml
from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env", override=False)


@dataclass(frozen=True)
class Paths:
    """Kumpulan path folder proyek (immutable), semuanya relatif terhadap PROJECT_ROOT.

    Dipakai lewat instance global `PATHS` agar script tidak menulis path secara hard-code. `runtime` menampung
    log, state run, dan notifikasi; `models` menampung artefak model yang terdaftar di model registry.
    """
    root: Path = PROJECT_ROOT
    config: Path = PROJECT_ROOT / "00_Project_Configuration"
    architecture: Path = PROJECT_ROOT / "01_Architecture"
    synthetic: Path = PROJECT_ROOT / "02_Synthetic_Data"
    db_setup: Path = PROJECT_ROOT / "03_Database_Setup"
    fundamentals: Path = PROJECT_ROOT / "04_Data_Engineering_Fundamentals"
    sql: Path = PROJECT_ROOT / "05_AI_Assisted_SQL"
    dq: Path = PROJECT_ROOT / "06_Data_Quality_Anomaly_Detection"
    reliability: Path = PROJECT_ROOT / "07_Pipeline_Reliability"
    ai: Path = PROJECT_ROOT / "08_AI_Integration"
    airflow: Path = PROJECT_ROOT / "09_Airflow_Orchestration"
    governance: Path = PROJECT_ROOT / "10_AI_Governance_Security"
    workshop: Path = PROJECT_ROOT / "11_End_To_End_Workshop"
    app: Path = PROJECT_ROOT / "12_Application"
    infra: Path = PROJECT_ROOT / "13_Infrastructure"
    testing: Path = PROJECT_ROOT / "14_Testing"
    evidence: Path = PROJECT_ROOT / "15_Execution_Evidence"
    docs: Path = PROJECT_ROOT / "16_Technical_Documentation"
    runtime: Path = PROJECT_ROOT / "13_Infrastructure" / "runtime"
    models: Path = PROJECT_ROOT / "08_AI_Integration" / "models"

    def dataset_dir(self, version: str, size: str) -> Path:
        """Folder output dataset sintetis untuk kombinasi version/size, mis. 02_Synthetic_Data/output/v1/small."""
        return self.synthetic / "output" / version / size

    def trainer_dir(self, version: str, size: str) -> Path:
        """Trainer-only ground truth. Never used as model input or shown to participants.

        Folder ground truth khusus trainer: tidak boleh dipakai sebagai input model atau diperlihatkan ke peserta.
        """
        return self.synthetic / "trainer_only" / version / size


PATHS = Paths()


@lru_cache(maxsize=1)
def load_config() -> dict:
    """Membaca 00_Project_Configuration/config.yaml dan mengembalikannya sebagai dict.

    Hasilnya di-cache (lru_cache), jadi file hanya dibaca sekali per proses; perubahan YAML baru terlihat
    setelah proses di-restart. Nilai inilah yang diekspos sebagai `CFG`.
    """
    with open(PATHS.config / "config.yaml", "r", encoding="utf-8") as fh:
        return yaml.safe_load(fh)


CFG = load_config()


def env(name: str, default: str | None = None, required: bool = False) -> str | None:
    """Read an environment variable. Values are never logged by this helper.

    Membaca variabel environment (termasuk yang dimuat dari .env). Bila `required=True` dan nilainya kosong,
    melempar RuntimeError. Nilainya tidak pernah di-log.
    """
    value = os.getenv(name, default)
    if required and not value:
        raise RuntimeError(f"Required environment variable {name} is not set (see .env.example)")
    return value


def dataset_selection(version: str | None = None, size: str | None = None) -> tuple[str, str]:
    """Resolve dataset version/size from CLI > env > config.yaml.

    Prioritas: argumen CLI > env DATASET_VERSION/DATASET_SIZE > config.yaml. Nilai di luar daftar
    dataset.versions/dataset.sizes di config memicu ValueError. Returns: (version, size).
    """
    v = version or os.getenv("DATASET_VERSION") or CFG["dataset"]["version"]
    s = size or os.getenv("DATASET_SIZE") or CFG["dataset"]["size"]
    if v not in CFG["dataset"]["versions"]:
        raise ValueError(f"Unknown dataset version {v}")
    if s not in CFG["dataset"]["sizes"]:
        raise ValueError(f"Unknown dataset size {s}")
    return v, s
