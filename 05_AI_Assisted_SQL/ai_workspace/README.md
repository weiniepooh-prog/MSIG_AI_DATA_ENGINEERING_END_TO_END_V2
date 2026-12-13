# AI workspace (approved context, bukan sandbox)

Folder ini adalah **satu-satunya** folder yang boleh dibuka oleh AI assistant (Claude Code) saat membuat SQL.

Isi yang diizinkan:
- `approved_metadata/database_schema.json|md` — struktur (tabel, kolom, tipe, PK/FK, index), tanpa data.
- `approved_metadata/table_relationships.json` — relasi enforced & logical.
- `approved_metadata/data_profile_ai_approved.json` — statistik agregat dengan rare-value suppression.
- `../prompts/*.md` — prompt siap pakai.
- `generated_sql/` — tempat menyimpan draft SQL dari AI (wajib di-review manusia sebelum dieksekusi).

Yang **TIDAK** boleh ada di sini: raw records, sample CSV, `.env`, credential, connection string, log mentah.

Kontrol berlapis (bukan hanya lewat prompt), dengan batasan yang perlu dipahami:
1. **Filesystem** — jalankan Claude Code dengan working directory `05_AI_Assisted_SQL/ai_workspace/`
   (`cd 05_AI_Assisted_SQL/ai_workspace && claude`). `.claude/settings.json` di folder ini berisi **daftar deny
   spesifik** (`.env*`, `../outputs`, `02_Synthetic_Data`, `13_Infrastructure/runtime`, `psql`, `curl`, `python`,
   WebFetch) dan allow untuk `approved_metadata/`, `../prompts/`, `generated_sql/`. Ini **bukan sandbox**: file lain
   di luar daftar deny masih bisa terbaca bila diminta, dan aturan hanya berlaku untuk Claude Code yang membaca
   settings ini (tidak berlaku untuk chat claude.ai atau tool lain). Periksa dengan `/permissions` di Claude Code.
2. **Database** — AI tidak punya koneksi DB; tidak ada credential di folder ini. Eksekusi SQL dilakukan manusia
   dengan role `msig_analyst` (read-only, kolom PII tidak di-grant).
3. **Network** — tidak ada upload otomatis; file approved hanya dibuat oleh `step06/step07b` setelah leak check.
