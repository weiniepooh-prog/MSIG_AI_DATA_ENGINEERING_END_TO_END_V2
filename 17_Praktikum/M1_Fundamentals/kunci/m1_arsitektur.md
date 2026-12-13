# M1 — Pipeline Architecture Overview (CONTOH JAWABAN)

Nama / kelompok: Contoh trainer (angka dari uji coba lingkungan bersih, V1 medium)

## Catatan untuk trainer (penjelasan kunci)

- **Mengapa jawaban ini benar.** Setiap label diagram dan baris tabel bisa dilacak ke kode: urutan task di
  `msig_de/pipeline.py` (MAIN_TASKS), composite watermark di `msig_de/etl.py` (`extract`), quarantine di
  `staging.quarantine`, dan commit watermark di `msig_de/warehouse.py` (`commit_watermark`), yang hanya dipanggil
  setelah `reconciliation` sukses.
- **Cara menilai.** `cek.py M1` hanya memeriksa bahwa penanda tugas (kata kunci placeholder) sudah hilang. Kualitas isi dinilai trainer:
  angka harus konsisten dengan run peserta (extracted = published + quarantined + duplicates), bukan disalin dari
  contoh ini.
- **Angka di contoh ini** berasal dari lingkungan bersih V1 medium (full load pertama). Database yang sudah
  menjalankan simulasi atau memuat V2 menghasilkan angka berbeda; itu benar selama rekonsiliasinya seimbang.
- **Kesalahan umum peserta.** (1) Menulis bahwa quality gate yang FAIL menghapus data, padahal baris dipindah ke
  quarantine dan dibuat incident. (2) Menganggap Airflow menjalankan AI; padahal Airflow hanya menjadwalkan,
  mengurutkan, dan me-retry task. (3) Menyamakan latensi streaming (milidetik) dengan durasi run batch (detik),
  padahal freshness batch = interval jadwal + durasi run.
- **Alternatif yang valid.** Untuk "kapan dipakai di asuransi", contoh lain yang wajar: streaming untuk status
  klaim real-time di portal nasabah atau notifikasi pembayaran gagal; batch untuk laporan regulator, aktuaria,
  dan data mart bulanan.

## 1. Diagram alur data

```mermaid
flowchart LR
    S[(source<br/>sistem operasional)] -->|incremental extract: composite watermark updated_at, pk| L[landing<br/>parquet per run]
    L --> ST[(staging)]
    ST -->|schema validation + GX + 33 custom rules + anomaly| G{quality gate}
    G -->|PASS| W[(warehouse<br/>star schema)]
    G -->|FAIL| Q[(staging.quarantine + incident)]
    W --> M[(data marts)]
    W --> R[rekonsiliasi]
    R -->|hanya setelah publish & rekonsiliasi SUCCESS| WM[(monitoring.watermarks)]
```

## 2. Lifecycle pipeline

| Tahap | Task di pipeline | Apa yang terjadi | Angka dari run |
|---|---|---|---|
| Extract | `incremental_extract` | ambil baris berubah di atas watermark, tulis landing parquet | claims diekstrak (full load): 17.191 |
| Validate | `schema_validation`, `great_expectations` | cek tipe/kolom wajib + expectation batch | — |
| Transform | `transform` | cast, cleansing, normalisasi telepon, collapse duplikat | — |
| Load / publish | `warehouse_publish` | satu transaksi atomik ke dim/fact | claims published: 16.666 |
| Reconcile | `reconciliation` | extracted = published + quarantined + duplicates | quarantined + duplicates: 374 + 151 |
| Commit watermark | `commit_watermark` | majukan watermark hanya jika semua di atas sukses | — |

## 3. Batch vs streaming

| Aspek | Batch (incremental harian) | Streaming (demo event log) |
|---|---|---|
| Latensi data | hingga ±86.400 s (jadwal harian) | p50 28,7 ms, p95 56,1 ms |
| Cara menangani ulang (rerun/replay) | rerun idempoten: 0 baris, warehouse identik | replay dari offset awal: 0 insert, 177 duplikat dilewati |
| Kapan dipakai di asuransi | laporan klaim harian, rekonsiliasi premi, data mart | notifikasi klaim masuk, deteksi fraud near-real-time |

## 4. Orkestrasi

Dua hal yang dikerjakan orkestrator yang **bukan** AI: menjadwalkan dan mengurutkan task (dependency, branch gate),
dan retry dengan backoff + jalur `one_failed` saat task gagal.

## 5. Refleksi

Jika watermark di-commit sebelum publish lalu publish gagal, run berikutnya mulai dari posisi baru dan perubahan yang
gagal dipublish **tidak pernah diambil lagi** (data hilang diam-diam). Commit setelah rekonsiliasi menjamin rerun
aman: batch yang gagal otomatis diambil ulang.
