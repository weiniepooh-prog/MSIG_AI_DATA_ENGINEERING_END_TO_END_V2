# 10 — AI Governance & Security (Modul M6)

## Tujuan
**Membuktikan** (bukan sekadar mengklaim) bahwa kontrol governance & keamanan bekerja: least privilege per role, proteksi kolom PII (masking & pseudonymization), payload AI tersanitasi, integritas artefak model, kebersihan secret & log, serta kebijakan retensi data dan backup yang bisa di-restore.

## Prasyarat
- Bootstrap V1 selesai (schema + roles/grants dari `03_Database_Setup`, full load, model aktif dari step11/step13) — beberapa cek memakai data warehouse, artefak model, dan log runtime.
- Idealnya sudah ada interaksi LLM (step17 di `08_AI_Integration`) agar cek validasi output LLM punya data.
- PostgreSQL lokal hidup; `.env` berisi `PSEUDONYM_SALT`.
- Untuk backup (step19b): `pg_dump` dan `pg_restore` ada di PATH (ikut terpasang dengan `brew install postgresql@16`).

## Isi folder
| File | Isi |
|---|---|
| `step19_execute_governance_checks.py` | 36 uji: 23 allow/deny role, masking, pseudonymization, payload AI tersanitasi, integritas artifact model, coverage klasifikasi, validasi output LLM, secret & log hygiene → `governance.audit_log` |
| `step19b_retention_and_backup.py` | retensi data kerja per-run (default **DRY-RUN**; `--apply` untuk benar-benar menghapus) + backup `pg_dump` yang diverifikasi dengan `pg_restore --list` (`--no-backup` untuk melewati backup) |
| `governance_checklist.yaml` | checklist machine-readable (official M6 output): area kontrol, implementasi, evidence, status |
| `outputs/governance_check_report.json`, `outputs/governance_checklist_results.md` | hasil terakhir: **36/36 PASS** |

Kontrol yang diuji berada di: `03_Database_Setup/sql/07_roles_and_grants.sql`, `msig_de/security.py`, `05_AI_Assisted_SQL/ai_workspace/`.

## Cara menjalankan
Dari root project:
```bash
# Governance checks — exit 5 bila ada FAIL
.venv/bin/python 10_AI_Governance_Security/step19_execute_governance_checks.py   # atau: make governance

# Retensi (dry-run) + backup terverifikasi
.venv/bin/python 10_AI_Governance_Security/step19b_retention_and_backup.py       # atau: make retention
# Purge sungguhan (hati-hati: menghapus baris staging lama)
.venv/bin/python 10_AI_Governance_Security/step19b_retention_and_backup.py --apply   # atau: make retention ARGS=--apply
# Retensi saja tanpa backup
.venv/bin/python 10_AI_Governance_Security/step19b_retention_and_backup.py --no-backup

# Restore manual dari backup (ke DB baru, bukan menimpa DB utama)
createdb msig_ai_de_restore && pg_restore -d msig_ai_de_restore <backup.dump>
```
Semua uji write di step19 dijalankan dalam transaksi yang **di-rollback** (tidak ada data yang benar-benar berubah); hanya hasilnya yang dicatat ke `governance.audit_log`. step19b juga mencatat satu baris audit (`RETENTION_DRY_RUN` / `RETENTION_PURGE`).

## Output yang diharapkan
**step19**
- Di layar: ringkasan JSON `{"total": 36, "passed": 36, "failed": []}`.
- `outputs/governance_check_report.json` (ringkasan + detail per cek) dan `outputs/governance_checklist_results.md` (tabel `Expected` vs `Actual` ALLOWED/DENIED + ✅/❌). Contoh: `msig_analyst` boleh membaca fact table (ALLOWED) tetapi membaca kolom email customer harus DENIED — penolakan itu justru hasil yang diharapkan.

**step19b** — JSON di layar dan `15_Execution_Evidence/10_governance/retention_backup_<timestamp>.json`:
- `retention`: `mode` (`DRY_RUN`/`APPLY`), `cutoff` (sekarang − `staging_run_days`, default 30 hari), `runs_eligible`, `rows_eligible` per tabel `raw_*`/`stg_*`/quarantine/enriched + `monitoring.metrics` (> 180 hari), `run_folders_eligible`, dan `never_purged`: `warehouse.*`, `monitoring.watermarks`, `governance.audit_log`, `governance.model_registry` (tidak pernah dihapus).
- `backup`: `status: OK`, file `13_Infrastructure/runtime/backups/msig_ai_de_<ts>.dump` (gitignored), ukuran, durasi, `toc_entries`, `tables_in_archive`, `rotated_out` (hanya 5 backup terbaru disimpan). Evidence terakhir: 68 tabel di arsip, dan restore ke DB uji menghasilkan row count identik.

Parameter retensi ada di `00_Project_Configuration/config.yaml` › `retention`.

## Istilah penting
| Istilah | Penjelasan |
|---|---|
| **Least privilege** | setiap role DB hanya punya hak minimum (mis. `msig_staging_processor` tidak boleh menulis warehouse; hanya `msig_publisher`) |
| **Allow/deny test** | cek positif (harus boleh) dan negatif (harus ditolak) — keduanya wajib lulus |
| **Column-level privilege** | hak akses per kolom; kolom PII tidak di-GRANT ke analyst |
| **Masking** | menyamarkan nilai (mis. `a***@example.com`, `Budi Santoso` → `B*** S******`) di view yang disetujui |
| **Pseudonymization** | mengganti identitas dengan ID ter-hash HMAC (`customer_pseudo_id`) memakai `PSEUDONYM_SALT`; konsisten tapi tidak bisa dibalik tanpa salt |
| **Read-only ≠ privacy** | akses baca saja tetap bisa membocorkan PII; karena itu analyst diberi masked view + grant per kolom |
| **Sanitized AI payload** | secret/PII dihapus sebelum data dikirim ke LLM |
| **Artifact integrity (SHA-256)** | hash file model dicek terhadap registry sebelum dimuat |
| **Secret & log hygiene** | tidak ada password/API key di repo maupun di log |
| **Audit log** | `governance.audit_log`: jejak siapa melakukan apa, dengan role apa, hasilnya ALLOWED/DENIED |
| **Retention / DRY-RUN** | kebijakan berapa lama data kerja disimpan; dry-run hanya menghitung apa yang *akan* dihapus |
| **Backup terverifikasi** | backup dianggap sah hanya bila bisa dibaca (`pg_restore --list`) / di-restore |

## Troubleshooting
| Gejala | Penyebab / solusi |
|---|---|
| step19 exit 5 | buka `outputs/governance_checklist_results.md`, lihat baris ❌; biasanya grants belum dibuat ulang (`make db`) atau model belum diaktifkan |
| `PSEUDONYM_SALT` belum diset | isi di `.env` (`python -c "import secrets;print(secrets.token_hex(32))"`) |
| backup `status: FAILED` | `pg_dump` tidak ada di PATH atau tidak bisa konek DB → cek `which pg_dump`, `pg_isready` |
| semua `rows_eligible` = 0 | normal bila belum ada run lebih tua dari 30 hari |

Detail: [../16_Technical_Documentation/governance_and_security.md](../16_Technical_Documentation/governance_and_security.md), [../16_Technical_Documentation/governance_checklist.md](../16_Technical_Documentation/governance_checklist.md).

## Selanjutnya → `11_End_To_End_Workshop`
