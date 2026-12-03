# Lab M5 — AI in Data Pipeline & Workflow

**Topik:** mengintegrasikan AI ke orkestrasi (Airflow / Cloud Composer)
**Output yang diharapkan:** *AI-enhanced workflow*, yaitu pipeline yang menjalankan **Detect** (anomali), **Enrich**
(skor risiko klaim), dan **Diagnose** (LLM untuk insiden) dengan guardrail dan human review. Jalur Lengkap menambah
**DAG Airflow buatan sendiri**.
**Waktu:** ±90 menit · **Jalur:** Langkah 1–5 + Latihan M5.3 = Inti · Langkah 6 = **[Jalur Lengkap]**

## Tujuan

1. Menempatkan AI di titik yang tepat: **Detect sebelum gate**, **Enrich setelah gate**, **Diagnose saat gagal**.
2. Membedakan yang AI dan yang bukan: retry, branch, dan rules adalah **orkestrasi**, bukan AI.
3. Memperlakukan output LLM sebagai **teks tidak terpercaya**: validasi skema, tolak saran destruktif, wajib human review.
4. Memulihkan batch yang diblok dengan perbaikan di **sumber**, lalu rerun aman.

Prasyarat: Lab M1, M3 (model anomali ACTIVE), dan M4 Langkah 5.

```
… batch_metrics → anomaly_inference (DETECT) → quality_gate ─PASS→ claim_risk_classification → enrich (ENRICH) → publish → … → commit_watermark
                                                            └FAIL→ quarantine → create_incident → llm_diagnosis (DIAGNOSE) → human_review → notify
```

---

## Langkah 1 — Latih model risiko klaim (Enrich)

```bash
python 08_AI_Integration/step13_train_claim_risk_model.py --activate
```
Cuplikan output yang diharapkan:
```
"selected": "logistic_regression",
"comparison": {"logistic_regression": {"test": {"roc_auc": 0.6738, "pr_auc": 0.2565, "base_rate": 0.1493, ...}}, ...}
```
**Konsep:** fitur dihitung *as-of* tanggal klaim (tanpa kebocoran data masa depan). Logistic Regression dipilih
dibanding Random Forest karena selisih performanya kecil dan model yang lebih sederhana lebih mudah dijelaskan
(*parsimony*). ROC-AUC 0,67 artinya **lemah-sedang**. Skor ini hanya **saran prioritas**, tidak pernah mengubah
keputusan klaim.

## Langkah 2 — Jalankan pipeline dengan AI aktif

```bash
python 04_Data_Engineering_Fundamentals/step05_incremental_load.py --simulate 1
python 08_AI_Integration/step14_enrich_claim_data.py
```
```
"classification": {"status": "SCORED", "scored": 75, "model_version": "v20261202231554", "mean_score": 0.17},
"enrichment": {"status": "ENRICHED", "category_distribution": {"LOW": 40, "MEDIUM": 26, "HIGH": 9}, "advisory_only": true}
```
Setiap klaim di `warehouse.fact_claim` kini punya `claim_risk_score`, `claim_risk_category`, `risk_model_version`,
dan `risk_inference_timestamp`, sehingga selalu bisa dilacak model mana yang memberi skor.

## Langkah 3 — Batch rusak: quality gate memblok

Simulasikan feed klaim yang mengirim nominal negatif dan status di luar domain:
```bash
python 04_Data_Engineering_Fundamentals/step05_incremental_load.py --simulate 1 --inject-source dq_failure
```
```
"run": {"run_id": "inc_..._2e87ed", "status": "BLOCKED", ...},
"before": {"fact_claim_rows": 16810, ...},
"after":  {"fact_claim_rows": 16810, ...}
```
Rule yang gagal (dari `monitoring.dq_results`):
```
CLM_AMOUNT_POSITIVE  | CRITICAL | 7 baris | 9.5%
CLM_STATUS_VALID     | CRITICAL | 7 baris | 9.5%
```
Rule dasarnya `ERROR`, tetapi 9,5% > 5% sehingga naik menjadi **CRITICAL**. Masalahnya sistemik, jadi seluruh batch
ditahan. Tidak ada yang dipublish dan watermark tidak maju. Insiden dan diagnosis dibuat **otomatis**.

## Langkah 4 — Diagnose: baca diagnosis LLM sebagai reviewer

```bash
python 08_AI_Integration/step17_analyze_incident.py
```
Mode default `OFFLINE_MOCK` (tanpa API key, selalu diberi label):
```
"mode": "OFFLINE_MOCK", "validation_status": "VALID",
"diagnosis": {
  "incident_summary": "[OFFLINE_MOCK] Pipeline run inc_..._2e87ed did not publish; failure point: quality_gate.",
  "severity": "CRITICAL",
  "possible_root_causes": [{"hypothesis": "Systemic data-quality problem in the incoming batch ...", "likelihood": "HIGH"}],
  "suggested_remediation": ["Fix the upstream feed and re-run; watermark was not committed so the batch will be re-extracted"],
  "human_review_required": true }
```

**Jika trainer membagikan API key latihan**, isi di `.env` (`LLM_MODE=REAL_API`, `LLM_PROVIDER=openrouter`,
`OPENROUTER_API_KEY=...`) lalu jalankan `python 08_AI_Integration/step17_analyze_incident.py --mode REAL_API`.
Hasil nyata uji coba (`qwen/qwen3.8-flash`, ±49 detik, valid di percobaan pertama), cuplikan:
```
"severity": "HIGH",
"possible_root_causes": [
  {"hypothesis": "Upstream claims extract or source feed contained invalid claimed_amount and claim_status values ...", "likelihood": "HIGH"},
  {"hypothesis": "The quality gate evaluated a filtered or joined subset of rows rather than the full extracted batch ...", "likelihood": "MEDIUM",
   "supporting_evidence": "task_history shows rows_out 159.0 for transform while failed_dq_rules show evaluated_rows 74."},
  {"hypothesis": "Orchestration status mapping incorrectly marked quality_gate as SUCCESS despite a FAIL gate decision ...", "likelihood": "MEDIUM"}
]
```
**Tugas reviewer (diskusi kelompok):** hipotesis 1 benar. Hipotesis tentang "159 vs 74 baris" **keliru**: 159 adalah
total semua tabel, sedangkan 74 hanya klaim. Hipotesis "quality_gate SUCCESS padahal FAIL" juga **keliru**, karena task
gate *berhasil* membuat keputusan FAIL. LLM terdengar meyakinkan, padahal sebagian hipotesisnya salah. Itulah alasan
`human_review_required` selalu `true` dan tidak ada remediasi otomatis.

Lihat juga bagaimana guardrail menangani output LLM yang rusak:
```bash
python 08_AI_Integration/step18_validate_ai_output.py
```
```
"valid": {"accepted": true, ...},  "markdown_wrapped": {"accepted": true, ...},
"malformed_json": {"accepted": false, "errors": ["json_parse: no JSON object in model output"]},
"missing_keys": {"accepted": false, "errors": ["schema: ('severity',) Field required", ...]}, ...
```

## Langkah 5 — Perbaiki di sumber, lalu rerun aman

```bash
python 17_Praktikum/jalankan_sql.py 17_Praktikum/M5_AI_Pipeline_Workflow/perbaiki_upstream.sql --tampil
python 04_Data_Engineering_Fundamentals/step05_incremental_load.py
```
```
klaim_diperbaiki
6
✅ selesai (COMMIT)
...
"run": {"status": "SUCCESS"},  fact_claim_rows 16844 → 16867
```
Perbaikan hanya menyentuh batch yang belum ter-commit (di atas watermark). Karena watermark tidak maju saat diblok,
batch yang sama diambil ulang otomatis. Jumlah baris yang diperbaiki di laptop Anda bisa berbeda.

---

## Latihan M5.3 — Guardrail output LLM (copas)

File: `latihan/m5_validasi_llm.py`. Versi awal crash pada teks non-JSON dan menerima apa saja.

<details><summary>▶ Kode untuk ditempel (ganti isi fungsi <code>validasi_diagnosis</code>)</summary>

```python
def validasi_diagnosis(raw: str) -> tuple[dict | None, list[str]]:
    teks = str(raw or "")
    # 1) ambil objek JSON: dari '{' pertama sampai '}' terakhir (membuang ```json dan teks pengantar)
    mulai, akhir = teks.find("{"), teks.rfind("}")
    if mulai < 0 or akhir < mulai:
        return None, ["ditolak: tidak ada objek JSON"]
    try:
        data = json.loads(teks[mulai:akhir + 1])
    except json.JSONDecodeError as exc:
        return None, [f"ditolak: JSON tidak valid ({exc.msg})"]
    # 2) skema
    try:
        hasil = Diagnosis.model_validate(data)
    except ValidationError as exc:
        return None, [f"ditolak: skema {e['loc']} {e['msg']}" for e in exc.errors()]
    # 3) kebijakan: tidak ada saran SQL destruktif
    if SQL_DESTRUKTIF.search(teks):
        return None, ["ditolak: menyarankan SQL destruktif"]
    # 4) human-in-the-loop wajib
    catatan = []
    if not hasil.human_review_required:
        hasil.human_review_required = True
        catatan.append("human_review_required dipaksa True")
    return hasil.model_dump(), catatan
```
</details>

```bash
python 17_Praktikum/cek.py M5
```
Hasil uji coba (Jalur Inti):
```
✅ Latihan M5.3: JSON valid → diterima — ok
✅ Latihan M5.3: dibungkus ```json + teks pengantar → diterima — ok
✅ Latihan M5.3: human_review_required=false → diterima — ok
✅ Latihan M5.3: severity di luar domain → ditolak — ditolak
✅ Latihan M5.3: field wajib hilang → ditolak — ditolak
✅ Latihan M5.3: bukan JSON → ditolak — ditolak
✅ Latihan M5.3: saran SQL destruktif → ditolak — ditolak
✅ Model risiko klaim dilatih & ACTIVE — v20261202231554
✅ Enrich: klaim punya skor risiko di warehouse — 206 klaim
✅ Diagnose: insiden dibuat — 3 insiden
✅ Diagnose: diagnosis LLM tervalidasi — mode OFFLINE_MOCK
✅ Human review diminta — 8 item
⏭️  Latihan M5.5 DAG Airflow — dilewati: Airflow tidak terpasang (Jalur Inti / Windows tanpa WSL)
```
Bandingkan dengan versi produksi `msig_de/llm.py › validate_output`: versi produksi **menyimpan** saran destruktif
untuk dibaca reviewer (tidak pernah dieksekusi), sedangkan latihan ini langsung menolaknya. Diskusikan mana yang
lebih cocok untuk tim Anda.

---

## Langkah 6 — [Jalur Lengkap] DAG AI-enhanced buatan sendiri (Latihan M5.5, copas)

File: `latihan/dags/m5_dag_latihan.py`. Jalur data dan jalur blocked sudah jadi. Anda menyambungkan **TODO A–D**.

<details><summary>▶ Kode untuk ditempel, TODO A (ganti isi fungsi <code>_branch</code>)</summary>

```python
def _branch(run_id=None, **_):
    d = gate_decision(run_id)
    # hanya PASS / PASS_WITH_WARNINGS yang boleh dipublish; None (tidak diketahui) = aman → quarantine
    return "claim_risk_classification" if d in ("PASS", "PASS_WITH_WARNINGS") else "quarantine_batch"
```
</details>

<details><summary>▶ Kode untuk ditempel, TODO B dan C (di bawah komentar TODO B)</summary>

```python
    # B (Detect): model anomali dijalankan SEBELUM gate → hasilnya ikut menjadi bukti keputusan
    t["batch_metrics"] >> t["anomaly_inference"]
    [t["profile"], t["great_expectations"], t["anomaly_inference"]] >> t["quality_gate"] >> branch

    # C (Enrich): risk scoring hanya untuk batch yang lolos gate; watermark di-commit PALING AKHIR setelah rekonsiliasi
    branch >> t["claim_risk_classification"] >> t["enrich"] >> t["warehouse_publish"] >> t["refresh_data_marts"] \
        >> t["reconciliation"] >> t["commit_watermark"] >> t["update_metrics"] >> t["finalize"]
```
</details>

<details><summary>▶ Kode untuk ditempel, TODO D (di akhir blok <code>with DAG(...)</code>, indentasi 4 spasi)</summary>

```python
    # D (Diagnose kegagalan teknis): ONE_FAILED = jalan begitu ada SATU task upstream gagal
    inc = BashOperator(task_id="incident_on_failure", trigger_rule=TriggerRule.ONE_FAILED, retries=0,
                       bash_command=(f'cd "{PROJECT}" && "{PY}" -m msig_de.pipeline task create_incident '
                                     f'--run-id {RUN} --error "Airflow task failure"'))
    diag = BashOperator(task_id="llm_diagnosis_on_failure", retries=0,
                        bash_command=f'cd "{PROJECT}" && "{PY}" -m msig_de.pipeline task llm_diagnosis --run-id {RUN}')
    [init, *t.values()] >> inc >> diag >> _tandai("FAILED")
```
</details>

Cek struktur (pemeriksa memakai Airflow dari `.venv-airflow`):
```bash
python 17_Praktikum/cek.py M5
```
```
✅ Latihan M5.5: DAG di-import tanpa error — dag_id msig_lab_m5_ai_pipeline
✅ TODO A: branch — PASS/PASS_WITH_WARNINGS lanjut, FAIL/None ke quarantine
✅ TODO B: batch_metrics → anomaly_inference → quality_gate → gate_branch
✅ TODO C: enrich setelah gate; commit_watermark setelah reconciliation
✅ TODO D: incident_on_failure dengan trigger_rule one_failed dari semua task utama
```

Jalankan DAG Anda **sungguhan**. Salin file ke folder DAG proyek dan simulasikan 1 hari bisnis:
```bash
cp 17_Praktikum/M5_AI_Pipeline_Workflow/latihan/dags/m5_dag_latihan.py 09_Airflow_Orchestration/dags/
python -c "from msig_de.simulator import simulate_batch; print(simulate_batch())"
```
- **Pilihan A, Airflow UI:** `bash 09_Airflow_Orchestration/airflow.sh start`, buka http://127.0.0.1:8080
  (user `admin`, password `AIRFLOW_ADMIN_PASSWORD` di `.env`), aktifkan DAG `msig_lab_m5_ai_pipeline`, lalu ▶ *Trigger*.
  Lihat **Graph view**: jalur blocked dan jalur failure berstatus *skipped* bila semuanya sukses.
- **Pilihan B, tanpa UI (lebih ringan):** `bash 09_Airflow_Orchestration/airflow.sh cli dags test msig_lab_m5_ai_pipeline`

Hasil uji coba (pilihan B): 20 task `SUCCESS`, `DagRun Finished: ... state=success`. Di
`monitoring.pipeline_runs` tercatat `orchestrator=airflow`, `status=SUCCESS`, `gate_decision=PASS_WITH_WARNINGS`.

## Diskusi

1. Mengapa anomaly inference **sebelum** gate, tetapi risk scoring **setelah** gate?
2. Apa risikonya jika LLM diberi akses tulis ke database untuk "memperbaiki sendiri"?
3. Di Cloud Composer, apa yang berubah dan apa yang tetap sama? (lihat `16_Technical_Documentation/airflow_orchestration.md`)

## Troubleshooting

| Gejala | Solusi |
|---|---|
| `NO_ACTIVE_MODEL` di classification/enrich | jalankan Langkah 1 dengan `--activate` |
| `mode: OFFLINE_MOCK_FALLBACK` saat REAL_API | panggilan API gagal 3x atau output tidak valid. Pipeline tetap aman (fallback berlabel). Cek key/kuota |
| Run terus `BLOCKED` setelah Langkah 3 | jalankan Langkah 5 (perbaikan upstream). Tanpa perbaikan, batch yang sama akan terus diblok, dan itu disengaja |
| DAG tidak muncul di UI | tunggu ±30 detik (scan folder), cek `bash 09_Airflow_Orchestration/airflow.sh cli dags list-import-errors` |
