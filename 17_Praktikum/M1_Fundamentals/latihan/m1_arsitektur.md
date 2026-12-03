# M1 — Pipeline Architecture Overview (lembar kerja)

Nama / kelompok: TODO

> Isi setiap `TODO` berdasarkan apa yang **Anda lihat sendiri** saat menjalankan Lab M1
> (angka dari output terminal / query). Hapus kata TODO setelah diisi. Cek: `python 17_Praktikum/cek.py M1`.

## 1. Diagram alur data

Lengkapi diagram (boleh diedit di https://mermaid.live lalu tempel kembali):

```mermaid
flowchart LR
    S[(source<br/>sistem operasional)] -->|TODO: mekanisme ambil data?| L[landing<br/>parquet per run]
    L --> ST[(staging)]
    ST -->|TODO: apa yang dicek sebelum publish?| G{quality gate}
    G -->|PASS| W[(warehouse<br/>star schema)]
    G -->|FAIL| Q[(TODO)]
    W --> M[(data marts)]
    W --> R[rekonsiliasi]
    R -->|TODO: kapan watermark di-commit?| WM[(monitoring.watermarks)]
```

## 2. Lifecycle pipeline (isi dari output Lab)

| Tahap | Task di pipeline | Apa yang terjadi | Angka dari run Anda |
|---|---|---|---|
| Extract | `incremental_extract` | TODO | claims diekstrak (full load): TODO |
| Validate | `schema_validation`, `great_expectations` | TODO | — |
| Transform | `transform` | TODO | — |
| Load / publish | `warehouse_publish` | TODO | claims published: TODO |
| Reconcile | `reconciliation` | TODO | quarantined + duplicates: TODO |
| Commit watermark | `commit_watermark` | TODO | — |

## 3. Batch vs streaming (dari Langkah 6)

| Aspek | Batch (incremental harian) | Streaming (demo event log) |
|---|---|---|
| Latensi data | TODO | TODO (lihat `streaming_latency`) |
| Cara menangani ulang (rerun/replay) | TODO | TODO |
| Kapan dipakai di asuransi | TODO | TODO |

## 4. Orkestrasi

Sebutkan 2 hal yang dikerjakan orkestrator (Airflow) yang **bukan** AI: TODO

## 5. Refleksi

Mengapa watermark hanya boleh di-commit **setelah** rekonsiliasi berhasil? TODO
