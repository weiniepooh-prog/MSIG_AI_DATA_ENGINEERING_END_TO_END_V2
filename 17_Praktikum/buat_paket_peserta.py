"""buat_paket_peserta.py — (TRAINER) bangun ZIP proyek yang bersih untuk dibagikan ke peserta.

Yang DIKELUARKAN dari paket:
  - secrets & environment lokal : .env, .venv/, .venv-airflow/
  - hasil generate / runtime     : data sintetis, trainer_only (ground truth), runtime/, airflow_home/,
                                   outputs/ tiap modul, metadata AI hasil ekstraksi, artefak model
  - evidence trainer             : isi 15_Execution_Evidence/ (peserta membuat evidence sendiri; README tetap)
  - kunci jawaban praktikum      : 17_Praktikum/*/kunci/  (kecuali --dengan-kunci, untuk paket trainer)
  - bahan khusus trainer         : CATATAN_TRAINER, AUDIT/QA/CHANGELOG praktikum, 18_M*_Presentation/*Trainer*,
                                   *Presentation_QA*, *Question_Bank*, *Evaluation_Scorecard*,
                                   folder "Claude outputs/"  (semuanya ikut bila --dengan-kunci)
Peserta lalu membuat ulang semuanya sendiri mengikuti 17_Praktikum (seed deterministik → angka sama).

Pemakaian:
    python 17_Praktikum/buat_paket_peserta.py                      # → dist/MSIG_AI_DE_Praktikum_peserta.zip
    python 17_Praktikum/buat_paket_peserta.py --dengan-kunci       # → dist/MSIG_AI_DE_Praktikum_trainer.zip
"""
from __future__ import annotations

import argparse
import re
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOP = ROOT.name

EXCLUDE_DIRS = [
    ".venv", ".venv-airflow", "__pycache__", ".pytest_cache", "dist", ".git", ".idea", ".vscode",
    "02_Synthetic_Data/output", "02_Synthetic_Data/trainer_only",
    "13_Infrastructure/runtime", "13_Infrastructure/local_bin", "09_Airflow_Orchestration/airflow_home",
    "05_AI_Assisted_SQL/outputs", "05_AI_Assisted_SQL/ai_workspace/approved_metadata",
    "06_Data_Quality_Anomaly_Detection/outputs", "08_AI_Integration/outputs", "10_AI_Governance_Security/outputs",
    "08_AI_Integration/models/batch_anomaly_iforest", "08_AI_Integration/models/claim_risk_classifier",
]
EXCLUDE_FILE_RE = [r"(^|/)\.env$", r"(^|/)\.env\.(?!example$)[^/]+$", r"\.pyc$", r"\.egg-info(/|$)", r"\.DS_Store$",
                   r"\.pem$", r"\.key$"]
# 15_Execution_Evidence: hanya README yang ikut
EVIDENCE_KEEP = {"15_Execution_Evidence/README.md"}
# khusus trainer (dikeluarkan dari paket peserta): catatan & laporan praktikum, serta bahan presentasi yang berisi
# panduan mengajar, jawaban Q&A, bank soal, dan scorecard. Rubrik penilaian, slide .pptx, dan materi lain tetap ikut
# (peserta boleh tahu kriteria penilaian).
TRAINER_FILES = {"17_Praktikum/CATATAN_TRAINER.md", "17_Praktikum/buat_paket_peserta.py",
                 "17_Praktikum/AUDIT_PRAKTIKUM.md", "17_Praktikum/QA_REPORT.md", "17_Praktikum/CHANGELOG_PRAKTIKUM.md"}
TRAINER_DECK_RE = (r"18_M\d_Presentation/[^/]*(Trainer|Presentation_QA|Question_Bank|"
                   r"Evaluation_Scorecard)[^/]*$")
# pola secret yang TIDAK boleh ada di paket (paket ditolak bila ditemukan)
SECRET_RE = re.compile(r"sk-or-v1-[A-Za-z0-9]{20,}|sk-ant-[A-Za-z0-9_\-]{20,}|sb_secret_[A-Za-z0-9_\-]{10,}")


def termasuk(rel: str, dengan_kunci: bool) -> bool:
    """Tentukan apakah file dengan path relatif `rel` ikut dimasukkan ke ZIP paket.

    Mengecualikan EXCLUDE_DIRS, cache, file secret/biner (EXCLUDE_FILE_RE), evidence selain README, serta folder
    kunci/, CATATAN_TRAINER.md dan skrip ini sendiri bila `dengan_kunci` False (paket peserta).
    """
    if any(rel == d or rel.startswith(d + "/") for d in EXCLUDE_DIRS):
        return False
    if any(part in ("__pycache__", ".pytest_cache") for part in rel.split("/")):
        return False
    if any(re.search(p, rel) for p in EXCLUDE_FILE_RE):
        return False
    if rel.startswith("15_Execution_Evidence/") and rel not in EVIDENCE_KEEP:
        return False
    if not dengan_kunci and (re.match(r"17_Praktikum/[^/]+/kunci(/|$)", rel)
                             or rel in TRAINER_FILES
                             or re.match(TRAINER_DECK_RE, rel)
                             or rel.startswith("Claude outputs/")):
        return False
    return True


def main() -> None:
    """Bangun ZIP paket peserta/trainer di dist/ setelah memindai semua file teks dari pola secret.

    Bila ada pola secret yang cocok, paket DITOLAK (SystemExit) sebelum ZIP ditulis — lebih baik gagal daripada
    membocorkan API key ke peserta.
    """
    ap = argparse.ArgumentParser()
    ap.add_argument("--dengan-kunci", action="store_true", help="sertakan folder kunci/ (paket trainer)")
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    nama = "MSIG_AI_DE_Praktikum_" + ("trainer" if a.dengan_kunci else "peserta") + ".zip"
    out = Path(a.out) if a.out else ROOT / "dist" / nama
    out.parent.mkdir(parents=True, exist_ok=True)
    files = sorted(p for p in ROOT.rglob("*") if p.is_file() and termasuk(p.relative_to(ROOT).as_posix(), a.dengan_kunci))
    bocor = []
    for p in files:
        if p.suffix.lower() in {".png", ".jpg", ".zip", ".joblib", ".parquet"}:
            continue
        try:
            if SECRET_RE.search(p.read_text(encoding="utf-8", errors="ignore")):
                bocor.append(p.relative_to(ROOT).as_posix())
        except OSError:
            pass
    if bocor:
        raise SystemExit(f"DITOLAK: pola secret ditemukan di {bocor}")
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for p in files:
            z.write(p, f"{TOP}/{p.relative_to(ROOT).as_posix()}")
        for d in ("15_Execution_Evidence", "13_Infrastructure/runtime"):   # folder kosong tetap ada
            z.writestr(f"{TOP}/{d}/.keep", "")
    shown = out.relative_to(ROOT) if out.resolve().is_relative_to(ROOT) else out
    print(f"✅ {shown} · {len(files)} file · {out.stat().st_size / 1e6:.1f} MB · secret scan bersih")


if __name__ == "__main__":
    main()
