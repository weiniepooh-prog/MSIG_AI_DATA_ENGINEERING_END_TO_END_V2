# M6 — AI Governance Checklist (lembar kerja)

Nama / kelompok: TODO

> Isi kolom **Bukti** dengan hasil yang Anda lihat sendiri (output `step19`, `cek.py M6`, atau query).
> Status: ✅ terbukti · ⚠️ sebagian · ❌ belum ada. Hapus semua kata TODO setelah diisi.
> Cek: `python 17_Praktikum/cek.py M6`

## A. Data privacy

| # | Kontrol | Status | Bukti (file / angka / output) |
|---|---|---|---|
| A1 | Setiap kolom source punya klasifikasi (PUBLIC/INTERNAL/CONFIDENTIAL/RESTRICTED, PERSONAL, SENSITIVE) | TODO | TODO |
| A2 | Analyst hanya melihat data yang dimask (`v_customer_masked`) | TODO | TODO |
| A3 | NIK diganti token pseudonim (HMAC + salt rahasia) di warehouse | TODO | TODO |
| A4 | Profiling & sampling untuk AI tidak memuat kolom RESTRICTED | TODO | TODO |

## B. Access control

| # | Kontrol | Status | Bukti |
|---|---|---|---|
| B1 | Role aplikasi NOLOGIN + least privilege (berapa test allow/deny lulus di step19?) | TODO | TODO |
| B2 | Role `msig_lab_auditor` buatan Anda: apa saja yang DITOLAK? | TODO | TODO |
| B3 | Secrets hanya di `.env` (gitignored), tidak ada di kode / log | TODO | TODO |

## C. AI-specific risks & mitigasi

| Risiko | Contoh konkret di pipeline ini | Mitigasi yang sudah ada | Status |
|---|---|---|---|
| Kebocoran PII ke LLM | TODO | TODO | TODO |
| Prompt injection lewat log | TODO | TODO | TODO |
| Output LLM ngawur / destruktif | TODO | TODO | TODO |
| Model drift / model salah dipakai | TODO | TODO | TODO |
| Keputusan otomatis tanpa manusia | TODO | TODO | TODO |

## D. Yang BELUM cukup untuk produksi (jujur)

Sebutkan minimal 2 hal yang masih perlu ditambahkan sebelum pola ini dipakai di lingkungan nyata
(contoh: secret manager, approval workflow, retensi sesuai regulasi, DLP): TODO
