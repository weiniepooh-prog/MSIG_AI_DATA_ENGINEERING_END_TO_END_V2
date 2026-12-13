# 00 — Project Configuration (lintas modul, dipakai oleh semua stage M1–M7)

> Semua data dan konfigurasi bersifat **SINTETIS** untuk training.

## Tujuan
Folder ini adalah **satu sumber konfigurasi non-secret** untuk semua stage pipeline. Dengan memusatkan parameter
(seed dataset, watermark, retry, SLA, threshold DQ/anomali, dll.) di satu file, setiap script membaca nilai yang
sama dan perubahan perilaku cukup dilakukan di satu tempat — tanpa mengubah kode.

## Prasyarat
- Virtual environment sudah dibuat: `make setup` (membuat `.venv`, meng-install dependency, dan menyalin
  `.env.example` → `.env` bila `.env` belum ada).
- `.env` di root proyek sudah diisi secara lokal (minimal `LOCAL_DB_USER`, `LOCAL_DB_PASSWORD`, `PSEUDONYM_SALT`).
  Panduan lengkap: [../16_Technical_Documentation/environment_setup.md](../16_Technical_Documentation/environment_setup.md).
- Tidak ada script yang perlu dijalankan di folder ini; file-nya hanya **dibaca** oleh script lain.

## Isi folder

| File | Isi |
|---|---|
| `config.yaml` | `project`, `database`, `dataset` (seed/size/history), `pipeline` (watermark, retry, SLA), `data_quality` policy, `anomaly`, `risk_model` thresholds, `llm`, `governance`, `observability`, `retention` |

**Secret tidak disimpan di sini** — hanya di `.env` (root proyek, gitignored; template `.env.example`).

| Sumber | Contoh isi | Boleh di-commit? |
|---|---|---|
| `00_Project_Configuration/config.yaml` | `dataset.version: v1`, `dataset.size: medium`, `history_start/end`, threshold | Ya (non-secret) |
| `.env` | `DB_TARGET`, `LOCAL_DB_*`, `SUPABASE_DB_URL`, `PSEUDONYM_SALT`, `LLM_MODE`, API key | **Tidak** |

Loader Python: `msig_de/config.py` → `CFG` (isi YAML), `PATHS` (path folder proyek), `env()` (baca `.env`),
`dataset_selection()` (versi/size dataset yang aktif).

**Urutan override**: CLI `--version/--size` > env `DATASET_VERSION/DATASET_SIZE` > YAML.
Beberapa perilaku juga bisa di-override dari env: `WATERMARK_STRATEGY`, `LLM_MODE`.

## Cara menjalankan
Tidak ada script di folder ini. Untuk memvalidasi bahwa konfigurasi terbaca dengan benar (dari root proyek):

```bash
.venv/bin/python -c "from msig_de.config import CFG; print(CFG['dataset'])"
```

Untuk mengubah perilaku pipeline, edit `config.yaml` (non-secret) atau `.env` (secret / pilihan environment),
lalu jalankan ulang script yang bersangkutan — tidak perlu restart apa pun.

## Output yang diharapkan
Perintah validasi di atas mencetak dictionary bagian `dataset`, kira-kira:

```text
{'version': 'v1', 'size': 'medium', 'history_start': '2025-01-01', 'history_end': '2026-06-30',
 'versions': {'v1': {'seed': 42, ...}, 'v2': {'seed': 2025, ...}, 'v3': {'seed': 7, ...}}, 'sizes': {...}}
```

## Istilah penting
- **Non-secret config** — parameter yang aman dibagikan (threshold, seed, nama schema). Disimpan di `config.yaml`.
- **Secret** — credential/kunci (password DB, API key, salt). Hanya di `.env`, tidak pernah di-commit atau dicetak ke log.
- **Seed** — angka awal random generator; seed sama → dataset sintetis identik (reproducible).
- **Watermark** — penanda "sampai mana data sudah diproses" untuk incremental load (lihat folder 04).
- **`PSEUDONYM_SALT`** — secret HMAC untuk pseudonymization identitas (mis. `customer_pseudo_id`).

## Troubleshooting
| Gejala | Solusi |
|---|---|
| `Required environment variable ... is not set` | buat `.env` dari `.env.example` lalu isi |
| `PSEUDONYM_SALT is not set` | generate: `python -c "import secrets;print(secrets.token_hex(32))"` lalu isi di `.env` |

Referensi lengkap setiap key: [../16_Technical_Documentation/configuration_reference.md](../16_Technical_Documentation/configuration_reference.md).
Error lain: [../16_Technical_Documentation/troubleshooting.md](../16_Technical_Documentation/troubleshooting.md).

## Selanjutnya → `01_Architecture`
Pahami arsitektur dulu, lalu mulai eksekusi di `02_Synthetic_Data` (step01).
