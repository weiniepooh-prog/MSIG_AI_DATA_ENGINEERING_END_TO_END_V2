# 11_End_To_End_Workshop (M7)

`step20_run_end_to_end.py` menjalankan skenario reproducible dengan expected vs actual:

| Skenario | Isi | Hasil |
|---|---|---|
| A | batch normal → publish + watermark | 4/4 |
| B | DQ failure → quarantine/block, incident, LLM, review; upstream fix → rerun | 9/9 |
| C | volume spike & missing batch → alert & review (tidak diblokir) | 8/8 |
| D | transient retry; fatal publish → FAILED, diagnosis, rerun aman | 10/10 |
| E | AI risk enrichment advisory | 2/2 |
| F | security denial, masking, payload, audit | 3/3 |
| G | V2 capstone di DB terpisah `msig_ai_de_v2` dengan pipeline yang sama | 2/2 |
| V3 | schema drift ditolak | 1/1 |

```bash
.venv/bin/python 11_End_To_End_Workshop/step20_run_end_to_end.py --scenarios A B C D E F G V3
```
**Prasyarat**: bootstrap V1 (step02 → step03 → step04 → step11 `--activate` → step13 `--activate`). Skenario mengubah data sintetis (simulasi hari bisnis baru). Mode LLM dari `.env` (B dan D memakai REAL_API bila dikonfigurasi; ±1–2 menit per diagnosis).
**Output**: `15_Execution_Evidence/11_scenarios/scenario_<X>.json` + `scenario_summary.md` (summary hanya memuat invocation terakhir). Exit 6 bila ada ekspektasi yang gagal.
Validasi lengkap: [../16_Technical_Documentation/technical_validation_report.md](../16_Technical_Documentation/technical_validation_report.md).
