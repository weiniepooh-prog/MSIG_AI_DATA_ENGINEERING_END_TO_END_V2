# 00_Project_Configuration

**Objective**: satu sumber konfigurasi non-secret untuk semua stage. **Module**: lintas M1–M7.

| File | Isi |
|---|---|
| `config.yaml` | database, dataset (seed/size/history), pipeline (watermark, retry, SLA), data_quality policy, anomaly, risk_model thresholds, llm, governance, observability |

Secret **tidak** di sini — hanya di `.env` (root, gitignored; template `.env.example`). Loader: `msig_de/config.py` (`CFG`, `PATHS`, `env()`, `dataset_selection()`). Override: CLI `--version/--size` > env `DATASET_VERSION/DATASET_SIZE` > YAML; `WATERMARK_STRATEGY`, `LLM_MODE`.

Validasi: `.venv/bin/python -c "from msig_de.config import CFG; print(CFG['dataset'])"`.
Referensi lengkap: [../16_Technical_Documentation/configuration_reference.md](../16_Technical_Documentation/configuration_reference.md). Next: `02_Synthetic_Data`.
