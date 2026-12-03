# Lab M6 — AI Governance & Security

**Topik:** privasi data, kontrol akses, strategi mitigasi risiko AI
**Output yang diharapkan:** *Governance checklist* (`latihan/m6_governance_checklist.md`) yang diisi dengan **bukti**
**Waktu:** ±60 menit · **Jalur:** Inti (semua OS). Backup butuh `pg_dump` di PATH (opsional).

## Tujuan

1. Membuktikan kontrol akses dengan **operasi nyata** (diizinkan vs ditolak), bukan dengan membaca dokumen.
2. Merancang role **least privilege**: *deny by default*, lalu beri seminimal mungkin.
3. Membedakan **masking** (tampilan), **pseudonimisasi** (token HMAC, masih data pribadi), dan **redaksi** (log/prompt).
4. Menyusun checklist governance yang jujur, termasuk hal yang **belum** cukup untuk produksi.

Prasyarat: Lab M1–M5.

---

## Langkah 1 — Jalankan 36 governance checks

```bash
python 10_AI_Governance_Security/step19_execute_governance_checks.py
```
```
{"total": 36, "passed": 36, "failed": []}
```
Buka `10_AI_Governance_Security/outputs/governance_checklist_results.md`. Cuplikan:
```
| privilege:msig_analyst:read customer email (PII column)      | DENIED  | DENIED  | ✅ |
| privilege:msig_analyst:read approved masked view             | ALLOWED | ALLOWED | ✅ |
| privilege:msig_staging_processor:write warehouse (must go through publisher) | DENIED | DENIED | ✅ |
| privilege:msig_monitoring_viewer:read LLM prompts            | DENIED  | DENIED  | ✅ |
| privilege:msig_metadata_preparer:read table rows             | DENIED  | DENIED  | ✅ |
| masking:v_customer_masked hides email local-part             | no raw emails | 0 raw of 50 | ✅ |
```
Setiap check dicatat di `governance.audit_log`. Ada 23 uji hak akses, ditambah masking, pseudonimisasi, sanitasi
payload AI, integritas artefak model (SHA-256), klasifikasi kolom, dan kebersihan secrets/log.

## Langkah 2 — Retensi dan backup yang diverifikasi

```bash
python 10_AI_Governance_Security/step19b_retention_and_backup.py
```
```
"retention": {"mode": "DRY_RUN", "runs_eligible": 0, ..., "never_purged": ["warehouse.*", "monitoring.watermarks", "governance.audit_log", "governance.model_registry"]},
"backup": {"status": "OK", "size_mb": 12.57, "toc_entries": 411, "tables_in_archive": 68}
```
Mode default **DRY_RUN**: hanya menghitung apa yang *akan* dihapus. Penghapusan nyata butuh `--apply`, dan itu
keputusan kebijakan, bukan keputusan teknis. Tanpa `pg_dump` di PATH, bagian backup gagal tetapi bagian retensi tetap
berjalan.

---

## Latihan M6.3 — Role auditor least privilege (copas)

**Kebutuhan:** auditor internal boleh membaca riwayat run, hasil DQ, dan data nasabah yang **sudah dimask**. Auditor
tidak boleh membaca PII mentah, log LLM, atau mengubah apa pun.

File: `latihan/m6_role_auditor.sql`. Role sudah dibuat di bagian atas file. Jalankan dulu **tanpa** GRANT untuk
melihat *deny by default*:
```bash
python 17_Praktikum/jalankan_sql.py 17_Praktikum/M6_Governance_Security/latihan/m6_role_auditor.sql
python 17_Praktikum/cek.py M6
```
```
✅ Latihan M6.3: role msig_lab_auditor ada
❌ Latihan M6.3 ALLOWED: baca monitoring.pipeline_runs — permission denied for schema monitoring
❌ Latihan M6.3 ALLOWED: baca warehouse.v_customer_masked — permission denied for schema warehouse
✅ Latihan M6.3 DENIED: baca source.customers (PII mentah) — ditolak
...
```

<details><summary>▶ Kode untuk ditempel (di bawah komentar TODO, hapus baris TODO)</summary>

```sql
GRANT USAGE ON SCHEMA monitoring TO msig_lab_auditor;
GRANT SELECT ON monitoring.pipeline_runs, monitoring.dq_results TO msig_lab_auditor;
GRANT USAGE ON SCHEMA warehouse TO msig_lab_auditor;
GRANT SELECT ON warehouse.v_customer_masked TO msig_lab_auditor;
-- Sengaja TIDAK ada: GRANT ... ON SCHEMA source, ON warehouse.dim_customer, ON SCHEMA governance,
-- ataupun INSERT/UPDATE/DELETE. Default PostgreSQL = ditolak (deny by default).
```
</details>

Jalankan ulang file SQL lalu `cek.py M6`. **Coba juga jalan pintas yang salah**, misalnya
`GRANT SELECT ON ALL TABLES IN SCHEMA monitoring, warehouse TO msig_lab_auditor;`. Pemeriksa langsung menangkapnya:
```
❌ Latihan M6.3 DENIED: baca warehouse.dim_customer — TERNYATA DIIZINKAN
   ↳ petunjuk: hak akses terlalu luas — hindari GRANT ALL / GRANT ... ON ALL TABLES / schema source
```
Untuk membatalkan jalan pintas itu, jalankan SQL berikut lewat `jalankan_sql.py`:
```sql
REVOKE ALL ON ALL TABLES IN SCHEMA monitoring, warehouse FROM msig_lab_auditor;
REVOKE USAGE ON SCHEMA monitoring, warehouse FROM msig_lab_auditor;
```

## Latihan M6.4 — Masking dan redaksi (copas)

File: `latihan/m6_privasi.py`.

<details><summary>▶ Kode untuk ditempel (ganti seluruh isi file di bawah docstring)</summary>

```python
import re

POLA = [
    (re.compile(r"\bsk-[A-Za-z0-9_\-]{10,}"), "[SECRET]"),              # secret dulu: bisa mengandung angka
    (re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"), "[EMAIL]"),
    (re.compile(r"\b\d{16}\b"), "[NIK]"),
    (re.compile(r"\b08\d{8,11}\b"), "[TELEPON]"),
]


def mask_email(email):
    if email is None:
        return None
    if "@" not in email:
        return "***"
    user, domain = email.split("@", 1)
    return f"{user[:1]}***@{domain}"


def mask_phone(phone):
    if phone is None:
        return None
    if len(phone) < 6:
        return "***"
    return phone[:4] + "*" * (len(phone) - 6) + phone[-2:]


def redaksi_teks(teks):
    if teks is None:
        return None
    for pola, ganti in POLA:
        teks = pola.sub(ganti, teks)
    return teks
```
</details>

Hasil uji coba setelah semua ditempel:
```
✅ Governance checks (step19) lulus semua — 36/36
✅ Latihan M6.3 ALLOWED: baca monitoring.pipeline_runs — diizinkan
✅ Latihan M6.3 ALLOWED: baca warehouse.v_customer_masked — diizinkan
✅ Latihan M6.3 DENIED: baca source.customers (PII mentah) — ditolak
✅ Latihan M6.3 DENIED: baca warehouse.dim_customer — ditolak
✅ Latihan M6.3 DENIED: baca governance.llm_interactions — ditolak
✅ Latihan M6.3 DENIED: INSERT ke monitoring.pipeline_runs — ditolak
✅ Latihan M6.3 DENIED: DELETE dari monitoring.dq_results — ditolak
✅ Latihan M6.4: mask_email(budi.santoso@contoh.co.id…)
✅ Latihan M6.4: redaksi_teks(NIK 3175012345678901, email a@…)
✅ Latihan M6.4: redaksi_teks(claim_id 123456 gagal di task …)
```
Kasus terakhir penting: **jangan meredaksi berlebihan**. `claim_id 123456` bukan PII, dan log yang semuanya
`[REDACTED]` tidak bisa dipakai untuk investigasi.

## Latihan M6.5 — Governance checklist (output modul)

Isi `latihan/m6_governance_checklist.md`. Setiap baris harus menunjuk **bukti** (nama file, angka, atau output
pemeriksa). Bagian D, yaitu "yang BELUM cukup untuk produksi", wajib diisi dengan jujur.

## Diskusi

1. Pseudonimisasi (token HMAC) sering disebut "anonim". Mengapa itu **salah**? Siapa yang masih bisa
   mengidentifikasi orangnya?
2. Log pipeline masuk ke prompt LLM. Risiko apa yang muncul, dan kontrol mana di proyek ini yang mengatasinya?
   (petunjuk: skenario D, *prompt injection*)
3. `.env` cukup untuk latihan. Apa penggantinya di produksi, dan siapa yang boleh membaca isinya?

## Troubleshooting

| Gejala | Solusi |
|---|---|
| `must be able to SET ROLE` / `permission denied to grant role` | user DB di `.env` bukan superuser. Pakai `postgres` |
| Backup `pg_dump: not found` | tambahkan folder `bin` PostgreSQL ke PATH (Windows: `C:\Program Files\PostgreSQL\16\bin`) |
| Ingin menghapus role latihan | `DROP OWNED BY msig_lab_auditor; DROP ROLE msig_lab_auditor;` |
