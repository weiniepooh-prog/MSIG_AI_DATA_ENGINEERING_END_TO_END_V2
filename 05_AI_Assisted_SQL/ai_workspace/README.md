# AI workspace (isolated)

Folder ini adalah **satu-satunya** folder yang boleh dibuka oleh AI assistant (Claude Code) saat membuat SQL.

Isi yang diizinkan:
- `approved_metadata/database_schema.json|md` — struktur (tabel, kolom, tipe, PK/FK, index), tanpa data.
- `approved_metadata/table_relationships.json` — relasi enforced & logical.
- `approved_metadata/data_profile_ai_approved.json` — statistik agregat dengan rare-value suppression.
- `../prompts/*.md` — prompt siap pakai.
- `generated_sql/` — tempat menyimpan draft SQL dari AI (wajib di-review manusia sebelum dieksekusi).

Yang **TIDAK** boleh ada di sini: raw records, sample CSV, `.env`, credential, connection string, log mentah.

Isolasi ditegakkan bukan hanya lewat prompt:
1. **Filesystem** — jalankan Claude Code dengan working directory `05_AI_Assisted_SQL/ai_workspace/`
   (`cd 05_AI_Assisted_SQL/ai_workspace && claude`) dan gunakan `.claude/settings.json` di folder ini (deny Read di luar).
2. **Database** — AI tidak punya koneksi DB; tidak ada credential di folder ini. Eksekusi SQL dilakukan manusia
   dengan role `msig_analyst` (read-only, kolom PII tidak di-grant).
3. **Network** — tidak ada upload otomatis; file approved hanya dibuat oleh `step06/step07b` setelah leak check.
