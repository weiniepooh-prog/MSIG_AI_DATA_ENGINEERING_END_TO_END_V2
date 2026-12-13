# M1 — Pipeline Architecture Overview (lembar kerja)

Nama / kelompok: TODO

> Ganti setiap penanda tugas (placeholder huruf besar) dengan apa yang **Anda lihat sendiri** saat menjalankan
> exercise M1.2–M1.3 (angka dari output terminal / query). Setelah sebuah bagian terisi, hapus penandanya **dan**
> blok komentar `<!-- ... -->` di atasnya. Pemeriksa menghitung setiap baris yang masih memuat penanda tugas.
> Cek dari root proyek: `python 17_Praktikum/cek.py M1`.

## 1. Diagram alur data

<!-- TODO M1.5-01
Tujuan: lengkapi 4 label di diagram (mekanisme extract, pemeriksaan sebelum publish, tujuan data yang gagal,
        syarat commit watermark).
Input: output M1.2 (daftar task + reconciliation) dan M1.3.
Expected output: diagram mermaid yang tetap valid (cek di https://mermaid.live) tanpa kata TODO.
Constraint: jangan ubah bentuk node; ganti teks label saja. Hindari tanda kurung di label.
Hint: lihat urutan task di LAB.md bagian 4 dan nama tabel tujuan quarantine di 03_Database_Setup/sql/.
-->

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

<!-- TODO M1.5-02
Tujuan: jelaskan tiap tahap dengan kalimat sendiri dan catat angka dari run Anda.
Input: blok "reconciliation" di output step04_full_load.py (exercise M1.2).
Expected output: extracted = published + quarantined + duplicates untuk tabel claims.
Hint: angka Anda bisa berbeda dari teman bila database Anda sudah pernah menjalankan simulasi.
-->

| Tahap | Task di pipeline | Apa yang terjadi | Angka dari run Anda |
|---|---|---|---|
| Extract | `incremental_extract` | TODO | claims diekstrak (full load): TODO |
| Validate | `schema_validation`, `great_expectations` | TODO | — |
| Transform | `transform` | TODO | — |
| Load / publish | `warehouse_publish` | TODO | claims published: TODO |
| Reconcile | `reconciliation` | TODO | quarantined + duplicates: TODO |
| Commit watermark | `commit_watermark` | TODO | — |

## 3. Batch vs streaming (dari exercise M1.3)

<!-- TODO M1.5-03
Tujuan: bandingkan batch dan streaming dengan angka nyata.
Input: output step05_incremental_load.py --rerun dan run_streaming_demo.py
       (streaming_latency, batch_freshness, replay_from_earliest).
Expected output: latensi dalam satuan yang jelas (ms / detik) dan cara rerun/replay masing-masing.
-->

| Aspek | Batch (incremental harian) | Streaming (demo event log) |
|---|---|---|
| Latensi data | TODO | TODO (lihat `streaming_latency`) |
| Cara menangani ulang (rerun/replay) | TODO | TODO |
| Kapan dipakai di asuransi | TODO | TODO |

## 4. Orkestrasi

<!-- TODO M1.5-04
Tujuan: bedakan peran orkestrator dari logika pipeline dan AI.
Hint: lihat 09_Airflow_Orchestration/dags/ — DAG memanggil `python -m msig_de.pipeline task <id>`.
-->

Sebutkan 2 hal yang dikerjakan orkestrator (Airflow) yang **bukan** AI: TODO

## 5. Refleksi

<!-- TODO M1.5-05
Tujuan: jelaskan risiko urutan commit watermark yang salah.
Hint: bayangkan watermark sudah maju tetapi warehouse_publish gagal — apa yang diambil run berikutnya?
-->

Mengapa watermark hanya boleh di-commit **setelah** rekonsiliasi berhasil? TODO
