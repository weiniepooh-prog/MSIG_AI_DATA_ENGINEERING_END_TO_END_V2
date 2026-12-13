# Known Limitations

Dokumen ini mencatat secara transparan apa yang **belum**, **tidak sepenuhnya**, atau **hanya disimulasikan** di project
MSIG AI Data Engineering. Tujuannya agar trainer, peserta, dan engineer yang menerima handover tidak mengira kemampuan
demonstrasi sebagai kemampuan produksi, dan tidak mengklaim fitur yang hanya diusulkan sebagai fitur yang sudah ada.
Semua data di project ini **sintetis**.

- **Audience:** trainer, peserta (terutama untuk presentasi M8), Data Engineer/architect yang menilai kesiapan produksi.
- **Prerequisites:** sudah membaca [README.md](README.md) dan memahami lifecycle di
  [EXECUTION_LIFECYCLES.md](EXECUTION_LIFECYCLES.md).
- **Last verified:** 2026-12-13. Sumber: source code, `15_Execution_Evidence/`, query read-only pada DB lokal
  `msig_ai_de`, [MASTER walkthrough Bab 20](MASTER_END_TO_END_TECHNICAL_WALKTHROUGH.md#20-verification-status),
  [STREAMLIT_END_TO_END_TRACEABILITY.md §5](STREAMLIT_END_TO_END_TRACEABILITY.md#5-unresolved-gaps), dan audit praktikum.

> **Istilah singkat.** *Limitation* = batasan yang diketahui dan sengaja didokumentasikan. *Production* = lingkungan
> nyata dengan data asli, SLA, dan pengguna bisnis. *Workshop* = lingkungan pelatihan lokal dengan data sintetis.

---

## 1. Cara membaca klasifikasi

Setiap keterbatasan diberi **satu** klasifikasi berikut. Klasifikasi ini menjawab pertanyaan "apa yang sebenarnya ada di
repository?".

| Klasifikasi | Arti | Contoh |
|---|---|---|
| **EXISTING IMPLEMENTATION** | Fitur ada dan berjalan, tetapi punya batasan yang diketahui | Reconciliation berjalan, tetapi hanya untuk 4 dari 11 tabel |
| **DEMONSTRATION** | Ada dan berjalan untuk tujuan pembelajaran; tidak dirancang untuk beban/keamanan produksi | Streamlit dengan tombol eksekusi sinkron |
| **SIMULATION** | Menggantikan komponen nyata dengan tiruan lokal | Streaming `LOCAL_LOG` sebagai pengganti Kafka; `OFFLINE_MOCK` sebagai pengganti LLM |
| **PROPOSED ENHANCEMENT** | Belum ada di kode; hanya usulan | Validation set untuk model risiko |
| **PRODUCTION RECOMMENDATION** | Hal yang wajib ditambahkan sebelum produksi; tidak ada di kode | TLS, HA, Alertmanager receiver |

Status verifikasi memakai kosakata yang sama dengan [technical_validation_report.md](technical_validation_report.md):
EXECUTION VERIFIED, STATIC VERIFIED, FAILED, NOT TESTED, BLOCKED.

> **Aturan.** Bila sebuah baris berklasifikasi PROPOSED ENHANCEMENT atau PRODUCTION RECOMMENDATION, artinya kemampuan
> itu **tidak ada** di repository. Jangan menyebutnya sebagai fitur dalam presentasi atau dokumen lain.

---

## 2. Synthetic data limitations

| ID | Keterbatasan | Klasifikasi | Bukti / sumber | Dampak |
|---|---|---|---|---|
| SD-1 | Semua data sintetis. Pola seasonality, anomali, label risiko, dan cacat DQ dibuat oleh generator | SIMULATION | [`msig_de/synthetic.py`](../msig_de/synthetic.py), `02_Synthetic_Data/output/*/*/manifest.json` | Metrik model dan DQ tidak mewakili portofolio asuransi nyata |
| SD-2 | Label risiko diberi noise dan bergantung pada `label_cutoff_date` 2026-04-30; klaim dekat cutoff lebih sedikit punya label (bias survivorship) | SIMULATION | [`config.yaml`](../00_Project_Configuration/config.yaml) `risk_model` | Performa model pada periode terbaru bisa bias |
| SD-3 | Operasi harian memakai `simulation_clock` (business date), bukan waktu nyata | SIMULATION | [`msig_de/simulator.py`](../msig_de/simulator.py) | Freshness dan lag watermark tidak sama dengan jam dinding |
| SD-4 | Ground truth anomali dan risiko disimpan di folder `trainer_only/` dan hanya dipakai untuk evaluasi | DEMONSTRATION | `02_Synthetic_Data/trainer_only/` (tidak ikut paket peserta) | Tanpa folder ini, `evaluation` pada training kosong (model tetap terlatih) |
| SD-5 | Dataset V3 sengaja punya schema drift (`customers` tanpa `marital_status`; `claims` tanpa `claimed_amount`, plus `claim_channel` dan `claim_amount`) | DEMONSTRATION | `15_Execution_Evidence/03_database/load_report_v3_*.json` | V3 hanya untuk latihan drift; load ditolak (`SCHEMA_DRIFT`, exit 2) |

---

## 3. Model performance limitations

| ID | Keterbatasan | Klasifikasi | Bukti / sumber | Dampak |
|---|---|---|---|---|
| MP-1 | Risk model terpilih (Logistic Regression) punya test ROC-AUC **0.6738**, PR-AUC **0.2565**, base rate 0.1493 | EXISTING IMPLEMENTATION | `15_Execution_Evidence/08_ai/step13_train_claim_risk.json` (2026-12-02) | Skor hanya **advisory**; tidak mengubah `claim_status` atau keputusan |
| MP-2 | Pada threshold MEDIUM (0.15) precision test 0.2165 / recall 0.6178; pada HIGH (0.30) precision 0.3386 / recall 0.1839 | EXISTING IMPLEMENTATION | file yang sama | Banyak false positive pada MEDIUM; HIGH melewatkan sebagian besar klaim berisiko |
| MP-3 | Tidak ada validation set. Split train/test memakai `risk_model.train_test_split_date` 2026-01-01 dan pemilihan LR vs RF memakai **test** PR-AUC (RF dipilih hanya bila lebih baik > 0.01). RF test PR-AUC 0.2637 vs LR 0.2565 → LR dipertahankan | EXISTING IMPLEMENTATION | [`msig_de/risk.py`](../msig_de/risk.py) (aturan parsimony) | Estimasi performa test sedikit optimistis karena test juga dipakai untuk seleksi |
| MP-4 | Isolation Forest lebih lemah dari baseline statistik: F1 test **0.333** vs robust seasonal **0.889**; full period 0.378 vs 0.600 | EXISTING IMPLEMENTATION | `15_Execution_Evidence/06_dq_anomaly/step11_train_anomaly.json` (2026-12-02) | Pelajaran workshop: baseline statistik yang tepat bisa mengalahkan ML |
| MP-5 | Test window anomali hanya berisi **4** hari anomali (tp+fn = 4) | EXISTING IMPLEMENTATION | file yang sama | Metrik test tidak stabil; bandingkan juga full period |
| MP-6 | File evaluasi `outputs/anomaly/*.json` dan `outputs/claim_risk/*.json` (salinan `latest`) ditimpa oleh training terakhir; folder artifact `08_AI_Integration/models/` dipakai bersama oleh DB V1 dan V2 | EXISTING IMPLEMENTATION | MASTER Bab 20.2 | Angka resmi V1 diambil dari `15_Execution_Evidence/06_dq_anomaly/` dan `08_ai/` |
| MP-7 | Tidak ada monitoring drift fitur/model jangka panjang | PROPOSED ENHANCEMENT | — | Penurunan performa model tidak terdeteksi otomatis |

---

## 4. SQL validation limitations (AI-assisted SQL, M2)

| ID | Keterbatasan | Klasifikasi | Bukti / sumber | Dampak |
|---|---|---|---|---|
| SQ-1 | Checker M2.2 (`cek_m2`) hanya membandingkan grand total dan kolom wajib, bukan per grup/grain | EXISTING IMPLEMENTATION | STREAMLIT traceability G3; `test_enhanced_validation_catches_swapped_groups` membuktikan SQL dengan grup tertukar tetap LULUS di checker dasar | SQL yang salah distribusinya bisa LULUS. Validasi enhanced tersedia di Streamlit sebagai fitur terpisah |
| SQ-2 | `05_AI_Assisted_SQL/sql_safety.py` bukan validator SQL; isinya kebijakan masking per kolom | EXISTING IMPLEMENTATION | MASTER 20.3 #24 | Guard SQL read-only yang sebenarnya ada di view Streamlit SQL dan `12_Application/learning/sqlcheck.py`, ditambah eksekusi sebagai role terbatas |
| SQ-3 | Guard SQL berbasis teks (menolak `ROLE`, `AUTHORIZATION`, `set_config`, multi-statement, DML). Koneksi aplikasi login sebagai pemilik DB lalu `SET LOCAL ROLE` ke role NOLOGIN | DEMONSTRATION | STREAMLIT traceability G2; `test_sql_guard_rejects` | Kontrol berbasis teks dapat dilewati oleh pola yang belum terpikirkan |
| SQ-4 | `17_Praktikum/cek.py` (fungsi `jalankan_readonly`) tidak punya guard dan tidak punya `statement_timeout`; `17_Praktikum/jalankan_sql.py` berjalan sebagai pemilik DB dan selalu COMMIT | DEMONSTRATION | STREAMLIT traceability G2; AUDIT_PRAKTIKUM usulan #2 | Query latihan yang berat bisa berjalan lama; `jalankan_sql.py` bisa mengubah DB |
| SQ-5 | Dialek Oracle dan BigQuery hanya contoh referensi, tidak dieksekusi | DEMONSTRATION | `test_reference_dialects_are_labelled_not_executed` | Tidak ada bukti SQL tersebut valid di engine aslinya |
| SQ-6 | Benchmark optimasi diukur di satu laptop (PostgreSQL 16.14, data V1 large). Kasus B3 tidak memberi peningkatan (1.03×) | EXISTING IMPLEMENTATION | `15_Execution_Evidence/05_sql/benchmark_results.md` (2026-12-02) | Speed-up tidak dapat digeneralisasi ke hardware/volume lain |
| SQ-7 | Proses manusia + asisten AI (menulis prompt, menilai SQL) tidak dapat diverifikasi oleh kode | DEMONSTRATION | MASTER 20.2 | Kualitas SQL AI bergantung pada review manusia |

---

## 5. Anomaly detection limitations

| ID | Keterbatasan | Klasifikasi | Bukti / sumber | Dampak |
|---|---|---|---|---|
| AD-1 | Skor Isolation Forest = `-decision_function`; makin tinggi makin anomali. Skor ini **bukan probabilitas**. Threshold = kuantil 0.95 skor training (0.0475 pada model aktif) | EXISTING IMPLEMENTATION | [`msig_de/anomaly_model.py`](../msig_de/anomaly_model.py), `monitoring.anomaly_results` | Skor tidak boleh dibaca sebagai "x% kemungkinan anomali" |
| AD-2 | Gradual drift hampir tidak terdeteksi oleh detector titik: IF 4/61 hari, robust seasonal 6/61 hari | EXISTING IMPLEMENTATION | `step11_train_anomaly.json` | Butuh monitoring distribusi jangka panjang (MP-7) |
| AD-3 | Flag anomali **tidak** memblokir Quality Gate; hanya membuat alert WARNING dan item `PENDING_REVIEW` | EXISTING IMPLEMENTATION | `scenario_C.json` (run tetap SUCCESS) | Disengaja: anomali = investigasi, bukan penolakan |
| AD-4 | Pada skenario C (volume spike), Isolation Forest **tidak** menandai batch (skor −0.052), sedangkan robust seasonal menandai (13.333) | EXISTING IMPLEMENTATION | `15_Execution_Evidence/11_scenarios/scenario_C.json` (2026-12-11) | Mengandalkan satu detector saja berisiko |
| AD-5 | Plot `anomaly_detection_plot.png` di halaman Streamlit lama "Anomali & Baseline" tampil di semua mode dan dapat menandai hari anomali ground truth | DEMONSTRATION | STREAMLIT traceability G10 | Bisa membocorkan jawaban latihan M3.4 kepada peserta |
| AD-6 | Edge case `batch_metrics` kosong dan file artifact model hilang belum diuji | EXISTING IMPLEMENTATION | MASTER 20.4 | Perilaku pada kondisi tersebut NOT TESTED |

---

## 6. LLM limitations

| ID | Keterbatasan | Klasifikasi | Bukti / sumber | Dampak |
|---|---|---|---|---|
| LL-1 | Mode default `OFFLINE_MOCK` adalah heuristik deterministik (`model = rules-v1`), bukan model AI | SIMULATION | [`msig_de/llm.py`](../msig_de/llm.py) `_mock_diagnosis` | Diagnosis offline hanya memetakan pola log/gate ke template |
| LL-2 | REAL_API hanya pernah dieksekusi dengan OpenRouter `qwen/qwen3.8-flash`. Provider Anthropic diimplementasikan tetapi tidak dieksekusi | EXISTING IMPLEMENTATION | `governance.llm_interactions`: 7 baris REAL_API VALID, 12 OFFLINE_MOCK, 2 OFFLINE_MOCK_FALLBACK (2026-12-13) | Anthropic: BLOCKED (tidak ada kredensial yang dipakai saat verifikasi) |
| LL-3 | Latensi REAL_API 37–135 detik per diagnosis | EXISTING IMPLEMENTATION | `scenario_B.json` 73,466 ms; `scenario_D.json` 37,970 ms; evidence sebelumnya hingga 135 s | Tidak cocok untuk jalur sinkron yang kritis waktu |
| LL-4 | Hipotesis LLM bisa salah. Diagnosis REAL_API skenario B memuat kekeliruan dan dipakai sebagai contoh "AI bisa salah" | EXISTING IMPLEMENTATION | MASTER 20.2 | Semua diagnosis wajib human review (`human_review_required` dipaksa `true`) |
| LL-5 | Deteksi prompt injection berbasis regex | EXISTING IMPLEMENTATION | `injection_flags` di `scenario_D.json`, `step18_validate_ai_output.json` | Pola baru yang tidak ada di daftar regex tidak terdeteksi |
| LL-6 | Pada kegagalan teknis di Airflow, error yang diteruskan ke incident berupa teks tetap "Airflow task failure (see task logs)" dan `--failed-task` tidak dikirim | EXISTING IMPLEMENTATION | MASTER 20.3 #9 | Evidence untuk LLM lebih miskin dibanding runner Python |
| LL-7 | Keputusan review INCIDENT kini mengubah status (APPROVED → `RESOLVED`, REJECTED → `OPEN`), tetapi belum ada eksekusi tercatat. Pada 2026-12-13 ada 21 incident `IN_REVIEW` dengan review `PENDING`, sehingga alert `OpenCriticalIncident` terus firing | EXISTING IMPLEMENTATION | `monitoring.incidents`, `governance.human_review`; MASTER 20.6 #19 | Perbaikan STATIC VERIFIED; jalur keputusan belum EXECUTION VERIFIED |

---

## 7. Security limitations

| ID | Keterbatasan | Klasifikasi | Bukti / sumber | Dampak |
|---|---|---|---|---|
| SE-1 | `governance.column_classification` hanya registry; penegakan dilakukan oleh GRANT manual di `03_Database_Setup/sql/07_roles_and_grants.sql`. `is_sensitive()` tidak dipakai | EXISTING IMPLEMENTATION | MASTER 20.3 #23 | Perubahan klasifikasi tidak otomatis mengubah izin |
| SE-2 | `income_band` berlabel SENSITIVE di contract, tetapi di-grant ke `msig_analyst` pada `warehouse.dim_customer` | EXISTING IMPLEMENTATION | `07_roles_and_grants.sql` baris 58 | Ketidakkonsistenan klasifikasi vs izin |
| SE-3 | `step06` tetap mencantumkan **nama** kolom RESTRICTED schema `source` di approved metadata (dengan `ai_may_select: false`); `step07b` membaca kolom EXCLUDE ke memori sebelum membuangnya dari salinan untuk AI | EXISTING IMPLEMENTATION | MASTER 20.3 #25 | Nama kolom sensitif terlihat oleh asisten AI |
| SE-4 | Login Grafana native di-hardcode `msig_grafana_reader` (mengabaikan `GRAFANA_PG_USER`) dan akses anonim Viewer aktif (`GF_AUTH_ANONYMOUS_ENABLED=true`) | DEMONSTRATION | [`observability.sh`](../13_Infrastructure/native/observability.sh) | Siapa pun yang menjangkau `127.0.0.1:3000` bisa melihat dashboard |
| SE-5 | Telemetry, incident, registry, dan simulator memakai koneksi pemilik DB, bukan `role_session` | EXISTING IMPLEMENTATION | MASTER 20.2 | Least privilege tidak berlaku untuk jalur tersebut |
| SE-6 | `05_AI_Assisted_SQL/ai_workspace/.claude/settings.json` hanya daftar deny spesifik, bukan sandbox; penegakannya tidak diverifikasi | DEMONSTRATION | MASTER 20.3 #26, 20.4 | Asisten AI tidak terisolasi penuh |
| SE-7 | Evidence lama dan sebagian data DB berisi path lokal user OS (misalnya `artifact` di `step11_train_anomaly.json`/`step13_train_claim_risk.json`, `governance.model_registry.artifact_path`, `error_summary` lama). Streamlit menyembunyikannya lewat `app_common.scrub`, tetapi data asli tetap ada | EXISTING IMPLEMENTATION | STREAMLIT traceability G5 | Kebocoran nama user lokal bila file evidence dibagikan |
| SE-8 | File `05_AI_Assisted_SQL/sql/wrong_vs_correct/*_correct.sql` ikut paket peserta; pasangan 02/03/05 mirip latihan M2.3 | DEMONSTRATION | STREAMLIT traceability G1; AUDIT_PRAKTIKUM usulan #1 | Peserta bisa membaca pola jawaban dari repository |
| SE-9 | Secret disimpan di `.env` lokal (plain text); tidak ada secret manager | DEMONSTRATION | `.env.example` | Untuk produksi gunakan secret manager (PR-4) |
| SE-10 | Governance checks (36 cek) tidak menguji role `msig_grafana_reader` | EXISTING IMPLEMENTATION | MASTER 20.2 | Izin login read-only Grafana tidak tercakup cek otomatis |

---

## 8. Infrastructure limitations

| ID | Keterbatasan | Klasifikasi | Bukti / sumber | Dampak |
|---|---|---|---|---|
| IN-1 | Semua layanan single-node lokal (`127.0.0.1`); tidak ada HA, TLS, atau Alertmanager receiver | DEMONSTRATION | `prometheus.yml`, `observability.sh` | Alert hanya terlihat di UI/API Prometheus dan Grafana |
| IN-2 | Streaming dijalankan dalam mode `LOCAL_LOG` (log file lokal berpartisi), bukan Kafka | SIMULATION | `15_Execution_Evidence/04_streaming/streaming_demo_results.json` (label "local substitute for Kafka, not Kafka") | Semantik offset/dedup/DLQ didemonstrasikan, bukan performa broker |
| IN-3 | Kafka producer/consumer dan Debezium CDC hanya diuji sintaks/parser dengan sample buatan tangan | EXISTING IMPLEMENTATION | `test_streaming_debezium_parser.py`; header file `BLOCKED_BY_INFRASTRUCTURE` | Runtime broker/connector: BLOCKED |
| IN-4 | Docker Compose (`13_Infrastructure/docker/`) hanya diuji statis. Pada 2026-12-13 Docker CLI 29.8.0 terpasang, tetapi daemon tidak berjalan | EXISTING IMPLEMENTATION | `test_docker_compose_static.py` (7 passed); `docker info` gagal konek | Jalur Docker: BLOCKED; jalur native yang dieksekusi |
| IN-5 | Target Supabase tidak pernah dieksekusi | EXISTING IMPLEMENTATION | `DB_TARGET=SUPABASE` butuh `SUPABASE_DB_URL` | BLOCKED (kredensial) |
| IN-6 | Airflow di macOS butuh workaround (`setproctitle` shim, start method `fork`); Airflow tidak berjalan native di Windows | EXISTING IMPLEMENTATION | `09_Airflow_Orchestration/macos_workaround/` | Peserta Windows memakai WSL2 atau demo trainer |
| IN-7 | Retry/timeout Airflow (`retries: 1`, `execution_timeout` 10 menit di `dags/msig_common.py`) terpisah dari `pipeline.retry` dan `task_timeout_seconds` (600 s). Task `NO_RETRY` kini mendapat `retries=0` | EXISTING IMPLEMENTATION | MASTER 20.3 #3, 20.6 #5 | Retry runtime untuk kasus timeout tidak efektif |
| IN-8 | DAG `msig_01`–`msig_03` tidak punya failure path, dan `ShortCircuitOperator` `has_changes` di `msig_02` men-skip `finalize`, sehingga run bisa tertahan `RUNNING`. Teramati: `dag2_incremental_no_changes__143516` masih `RUNNING` sejak 2026-12-02 | EXISTING IMPLEMENTATION | `monitoring.pipeline_runs` (query 2026-12-13); MASTER 20.3 #7 | Dashboard "Runs in progress" dan status run menyesatkan |
| IN-9 | `airflow.cfg` berisi `SequentialExecutor` dan `load_examples=True`; nilai efektif (LocalExecutor, folder `dags/`) berasal dari env var di `airflow.sh`. Nama DB metadata berbeda: `airflow_meta` (native) vs `airflow` (Docker) | EXISTING IMPLEMENTATION | MASTER 20.3 #32–33 | Menjalankan Airflow tanpa `airflow.sh` memberi perilaku berbeda |
| IN-10 | Adaptasi Cloud Composer | PROPOSED ENHANCEMENT | `PROJECT_STATUS.md`: `ILLUSTRATIVE_ONLY` | Tidak ada resource cloud yang diprovisi |
| IN-11 | Retensi dan backup dijalankan manual (`step19b_retention_and_backup.py`); tidak ada penjadwalan otomatis maupun backup offsite | EXISTING IMPLEMENTATION | `15_Execution_Evidence/10_governance/retention_backup_20261202T144953.json` (DRY_RUN + backup OK + restore terverifikasi) | Backup bergantung pada disiplin operator |

---

## 9. Scalability limitations

| ID | Keterbatasan | Klasifikasi | Bukti / sumber | Dampak |
|---|---|---|---|---|
| SC-1 | Extract tidak di-chunk: setiap tabel dibaca utuh ke memori | EXISTING IMPLEMENTATION | MASTER 20.3 #16 | Volume besar bisa kehabisan memori |
| SC-2 | `refresh_marts()` membangun ulang semua mart secara penuh dan mengabaikan `run_id` | EXISTING IMPLEMENTATION | MASTER 20.2 | Waktu refresh tumbuh linear dengan total data |
| SC-3 | Schema validation memeriksa tipe hanya pada 5000 baris pertama; satu tabel tidak kompatibel menggagalkan seluruh task | EXISTING IMPLEMENTATION | [`msig_de/schema_validation.py`](../msig_de/schema_validation.py) `validate_dataframe(..., sample=5000)` | Error tipe setelah baris 5000 baru muncul saat load |
| SC-4 | Reconciliation hanya 4 dari 11 tabel dan tidak membandingkan `source_count` | EXISTING IMPLEMENTATION | MASTER 20.3 #11; STREAMLIT traceability G4 | Kehilangan baris di tabel lain tidak terdeteksi |
| SC-5 | `transform` membuang baris dengan PK NULL sebelum DQ, sehingga rule `*_PK_NOT_NULL` praktis tidak pernah gagal dan baris itu tidak muncul di reconciliation | EXISTING IMPLEMENTATION | MASTER 20.3 #12 | Baris hilang tanpa jejak di karantina |
| SC-6 | `commit_watermark` menerima status SUCCESS dari attempt mana pun pada `run_id` yang sama | EXISTING IMPLEMENTATION | MASTER 20.3 #14 | Risiko kecil pada retry parsial |
| SC-7 | Staging/warehouse hanya menyimpan state terkini; hitungan per run untuk run lama = state sekarang (diberi label CURRENT STATE di Streamlit) | EXISTING IMPLEMENTATION | STREAMLIT traceability G6 | Run lama bisa menampilkan 0 baris staging |
| SC-8 | Tombol eksekusi Streamlit sinkron: satu sesi menunggu sampai command selesai | DEMONSTRATION | STREAMLIT traceability G8 | Pipeline panjang menahan sesi; cukup untuk kelas |
| SC-9 | Simulasi dan pipeline memakai satu proses Python per run | DEMONSTRATION | [`msig_de/pipeline.py`](../msig_de/pipeline.py) | Tidak ada paralelisme antar tabel |

---

## 10. Workshop versus production differences

| Aspek | Workshop (yang ada) | Production (rekomendasi, tidak ada di repo) |
|---|---|---|
| Data | Sintetis, seed tetap, `simulation_clock` | Data nyata, waktu nyata, kontrak data dengan sistem sumber |
| Database | PostgreSQL lokal satu node; aplikasi login sebagai pemilik lalu `SET LOCAL ROLE` | Managed PostgreSQL/warehouse dengan HA, login per service, secret manager |
| Orchestration | Airflow native LocalExecutor di laptop; runner Python manual | Airflow terkelola (misalnya Composer/MWAA) dengan worker terpisah, failure path di semua DAG |
| Streaming | `LOCAL_LOG` | Kafka/Debezium sungguhan dengan schema registry |
| LLM | `OFFLINE_MOCK` default; REAL_API opsional via OpenRouter | Provider dengan kontrak data, logging terpusat, evaluasi kualitas berkala |
| Model | Training manual/DAG mingguan, aktivasi `--activate` | Validation set, approval workflow, drift monitoring, rollback otomatis |
| Observability | Prometheus/Grafana lokal, alert hanya di UI, Grafana anonim Viewer | Alertmanager → on-call, TLS, SSO, retensi metric |
| Security | `.env` plain text, guard SQL berbasis teks | Secret manager, network policy, audit terpusat, DLP |
| Backup | `pg_dump` lokal manual, restore diuji sekali | Backup terjadwal, offsite, uji restore berkala |
| UI | Streamlit lokal, Trainer Mode PBKDF2/loopback | Tidak dimaksudkan untuk produksi |

---

## 11. Missing implementation

Daftar berikut **tidak ada** di repository. Semuanya berklasifikasi PROPOSED ENHANCEMENT atau PRODUCTION RECOMMENDATION.

| ID | Item | Klasifikasi | Sumber usulan |
|---|---|---|---|
| MI-1 | Validation set terpisah untuk model risiko | PROPOSED ENHANCEMENT | MASTER 20.6 "masih terbuka" |
| MI-2 | Reconciliation yang membandingkan `source_count` dan mencakup semua tabel | PROPOSED ENHANCEMENT | MASTER 20.6 |
| MI-3 | Failure path untuk DAG `msig_01`–`msig_03`; penutupan status run pada cabang ShortCircuit | PROPOSED ENHANCEMENT | MASTER 20.6 |
| MI-4 | Extract berbasis chunk; refresh mart inkremental | PROPOSED ENHANCEMENT | MASTER 20.6 |
| MI-5 | Login role read-only khusus untuk eksekusi SQL AI; `statement_timeout` di `cek.py` | PROPOSED ENHANCEMENT | STREAMLIT traceability G2 |
| MI-6 | Validasi enhanced per grup sebagai bagian `cek_m2` | PROPOSED ENHANCEMENT | STREAMLIT traceability G3 (keputusan trainer) |
| MI-7 | `cek.py` M7 memeriksa bahwa `run_id` pada `scenario_*.json` benar-benar ada di DB peserta (saat ini file lama ikut diluluskan) | PROPOSED ENHANCEMENT | AUDIT_PRAKTIKUM usulan #4 |
| MI-8 | Opsi `--sebagai <role> --readonly` untuk `jalankan_sql.py` | PROPOSED ENHANCEMENT | AUDIT_PRAKTIKUM usulan #2 |
| MI-9 | Penegakan klasifikasi kolom → GRANT secara otomatis | PROPOSED ENHANCEMENT | MASTER 20.3 #23 |
| MI-10 | Drift monitoring distribusi fitur/batch | PROPOSED ENHANCEMENT | MP-7, AD-2 |
| MI-11 | Alertmanager receiver (email/chat/on-call) | PRODUCTION RECOMMENDATION | IN-1 |
| MI-12 | Penjadwalan backup/retensi otomatis dan backup offsite | PRODUCTION RECOMMENDATION | IN-11 |
| MI-13 | TLS, SSO, menonaktifkan akses anonim Grafana | PRODUCTION RECOMMENDATION | SE-4, IN-1 |
| MI-14 | Secret manager menggantikan `.env` | PRODUCTION RECOMMENDATION | SE-9 |
| MI-15 | Worker asinkron untuk eksekusi dari UI | PROPOSED ENHANCEMENT | STREAMLIT traceability G8 |
| MI-16 | Tombol UI untuk retraining, aktivasi model, reset DB, start/stop service, retensi `--apply`, skenario G/V3 | Sengaja **tidak** dibuat (aturan keselamatan) | STREAMLIT traceability G7 |

---

## 12. Missing execution evidence

Komponen berikut ada di kode, tetapi **tidak punya** execution evidence yang memadai. Status mengikuti
[technical_validation_report.md](technical_validation_report.md).

| ID | Komponen | Status | Alasan / evidence terakhir |
|---|---|---|---|
| ME-1 | Kafka broker + Debezium connector runtime | BLOCKED | Infrastruktur tidak tersedia; hanya parser + sample |
| ME-2 | Docker Compose end-to-end | BLOCKED | Daemon Docker tidak berjalan (2026-12-13) |
| ME-3 | Supabase target | BLOCKED | Kredensial tidak dipakai |
| ME-4 | Provider LLM Anthropic | BLOCKED | Tidak dieksekusi; REAL_API diverifikasi hanya via OpenRouter |
| ME-5 | Praktikum di Windows native dan Linux/WSL2 | NOT TESTED | Hanya macOS yang dieksekusi end-to-end |
| ME-6 | Strategi watermark `overlap` | STATIC VERIFIED | Terimplementasi; tidak ada run dengan strategi ini |
| ME-7 | Keputusan human review via CLI `python -m msig_de.incidents review` dan efeknya pada incident | STATIC VERIFIED | Perbaikan 2026-12-13; belum ada keputusan tercatat (semua review `PENDING`) |
| ME-8 | Aksi tulis dari Streamlit (pipeline, governance, skenario) | NOT TESTED | Hanya argv/lock/gate trainer yang diuji unit (`12_Application/QA_REPORT.md`) |
| ME-9 | Integration test yang menulis DB (`test_integration_pipeline.py`, bagian integration `test_sql_correctness.py` dan `test_streaming_local_log.py`) pada suite saat ini (185 test) | NOT TESTED pada 2026-12-13 | Full suite terakhir: `15_Execution_Evidence/14_testing/pytest_full_after_praktikum.log` (2026-12-03, 107 test saat itu) |
| ME-10 | Perbaikan kode 2026-12-13 (mock LLM, NO_RETRY Airflow, `block_on`, freshness SLA, guard karantina, upsert anomali, step19b) | STATIC VERIFIED | Unit test lulus; pipeline end-to-end belum dijalankan ulang setelah perbaikan |
| ME-11 | Edge case: label risiko satu kelas, konflik karantina PK NULL, failure di dalam failure path | NOT TESTED | MASTER 20.4 |
| ME-12 | Retensi mode `--apply` (purge sungguhan) | NOT TESTED | Evidence hanya DRY_RUN (`runs_eligible: 0`) + backup/restore OK (2026-12-02) |
| ME-13 | Script penghasil `07_reliability/alert_firing_history.json` | NOT TESTED | Script tidak ditemukan; file evidence ada (2026-12-02) |
| ME-14 | Log Airflow di `15_Execution_Evidence/09_airflow/` berasal dari versi kode sebelum perbaikan 2026-12-13 | EXECUTION VERIFIED (versi lama) | Nomor baris `pipeline.py` di log berbeda dengan kode sekarang |

---

## 13. Catatan historis

- Sebelum 2026-12-03, log JSON dengan angka ≥ 10 digit gagal ditulis (`--- Logging error ---`); pipeline tidak terpengaruh.
  Sudah diperbaiki di [`msig_de/logging_utils.py`](../msig_de/logging_utils.py); log lama di `15_Execution_Evidence` masih
  memuat pesan tersebut.
- Versi sebelumnya dari [technical_validation_report.md](technical_validation_report.md) menyebut retensi/backup
  `NOT_IMPLEMENTED`. Ini keliru: `step19b_retention_and_backup.py` ada dan punya evidence (dry-run + backup + restore
  terverifikasi pada 2026-12-02). Yang belum ada adalah penjadwalan otomatis (IN-11).
- Praktikum diverifikasi end-to-end di macOS pada paket bersih (catatan sebelumnya: `cek.py semua --kunci` 89/89). Pada
  2026-12-13, `cek.py semua --kunci` terhadap DB kerja menghasilkan 78 LULUS / 2 GAGAL / 1 LEWATI; dua GAGAL bergantung
  pada state yang dibuat peserta (lihat [technical_validation_report.md](technical_validation_report.md)).

---

## 14. Langkah berikutnya

- Gejala operasional dan cara memperbaikinya → [troubleshooting.md](troubleshooting.md).
- Bukti pengujian per komponen → [technical_validation_report.md](technical_validation_report.md).
- Penjelasan lengkap tiap temuan kode → [MASTER walkthrough 20.3](MASTER_END_TO_END_TECHNICAL_WALKTHROUGH.md#203-perbedaan-code-vs-dokumentasiconfig-yang-ditemukan)
  dan [20.6](MASTER_END_TO_END_TECHNICAL_WALKTHROUGH.md#206-perbaikan-yang-sudah-diterapkan-2026-12-13).
- Untuk presentasi M8: pisahkan "implemented" dari "future work" memakai klasifikasi di [bagian 1](#1-cara-membaca-klasifikasi).
