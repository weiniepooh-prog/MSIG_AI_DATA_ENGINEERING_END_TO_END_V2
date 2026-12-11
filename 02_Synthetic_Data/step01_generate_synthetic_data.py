"""step01_generate_synthetic_data.py — Generate reproducible synthetic insurance datasets.

Objective : Produce relational CSVs (customers, products, agents, policies, beneficiaries, premium
            schedules/payments, claims, assessments, settlements, investigation outcomes) with
            realistic seasonality and documented data-quality problems.
Context   : Module M1/M3/M7. Feeds 03_Database_Setup (source schema) and every later stage.
Input     : 00_Project_Configuration/config.yaml (seeds, sizes, history window).
Config    : --version v1|v2|v3  --size small|medium|large  (or env DATASET_VERSION / DATASET_SIZE)
Logic     : msig_de.synthetic.Generator (vectorized numpy; deterministic per seed).
Output    : 02_Synthetic_Data/output/<version>/<size>/source/*.csv + manifest.json
            02_Synthetic_Data/trainer_only/<version>/<size>/*.csv (ground truth — trainer only)
Logging   : structured JSON log → 13_Infrastructure/runtime/logs/step01.jsonl
Errors    : invalid version/size → ValueError; disk errors propagate.
Command   : python 02_Synthetic_Data/step01_generate_synthetic_data.py --version v1 --size medium
            python 02_Synthetic_Data/step01_generate_synthetic_data.py --all
"""
from __future__ import annotations

import argparse
import time

from msig_de.config import CFG, dataset_selection
from msig_de.logging_utils import get_logger, log_event
from msig_de.synthetic import Generator

log = get_logger("step01")


def generate(version: str, size: str) -> dict:
    """Generate satu dataset sintetis (version × size) lalu tulis CSV + manifest.json ke disk.

    Deterministik per seed di config.yaml, jadi menjalankan ulang menghasilkan data yang sama.
    Returns:
        dict manifest dari Generator.write() (jumlah baris per tabel, total_rows) ditambah `seconds`.
    """
    t0 = time.time()
    gen = Generator(version, size)
    gen.run()
    manifest = gen.write()
    manifest["seconds"] = round(time.time() - t0, 1)
    log_event(log, f"Generated {version}/{size}: {manifest['total_rows']} rows in {manifest['seconds']}s",
              stage="generate", status="SUCCESS",
              data={t: v["rows"] for t, v in manifest["tables"].items()})
    return manifest


def main() -> None:
    """Entry point CLI: generate satu dataset (--version/--size) atau semua kombinasi dengan --all.

    --all membuat v1/v2/v3 × small/medium (ukuran large hanya bila diminta eksplisit).
    """
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--version", choices=list(CFG["dataset"]["versions"]))
    ap.add_argument("--size", choices=list(CFG["dataset"]["sizes"]))
    ap.add_argument("--all", action="store_true", help="v1/v2/v3 × small/medium (large only on request)")
    args = ap.parse_args()
    if args.all:
        for v in ("v1", "v2", "v3"):
            for s in ("small", "medium"):
                generate(v, s)
        return
    v, s = dataset_selection(args.version, args.size)
    m = generate(v, s)
    print(f"{v}/{s}: total_rows={m['total_rows']}")
    for t, info in m["tables"].items():
        print(f"  {t:<30} {info['rows']:>9,}")


if __name__ == "__main__":
    main()
