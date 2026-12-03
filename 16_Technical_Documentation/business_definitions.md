# Business Definitions (SYNTHETIC)

| Istilah | Definisi di project |
|---|---|
| Claim | permintaan manfaat atas policy; grain `fact_claim` = satu `claim_number` unik |
| Claim lifecycle | SUBMITTED → UNDER_ASSESSMENT → APPROVED / REJECTED → SETTLED |
| Late-arriving claim | `arrival_lag_days` = tanggal kedatangan (created_at, Asia/Jakarta) − `submission_date` > 3 hari |
| Duplicate claim | record dengan `claim_number` yang sudah ada dengan `claim_id` lain (resend feed) |
| Approval rate | (APPROVED + SETTLED) / (APPROVED + SETTLED + REJECTED) |
| Days to settle | `settlement_date − submission_date` untuk SETTLED |
| Collection rate | premi terkumpul (payment SUCCESS) / premi jatuh tempo, per bulan jatuh tempo (schedule PENDING dikecualikan) |
| Days late (payment) | `payment_date − due_date` |
| Lapse rate | policy LAPSED / total policy |
| Loss ratio | klaim settled / premi terkumpul (all-time, per produk × region agen) |
| Coverage ratio | `claimed_amount / sum_assured` (fitur risk) |
| Claim risk score | probabilitas (0–1) bahwa klaim memerlukan special investigation, **advisory**; kategori LOW <0.15 ≤ MEDIUM <0.30 ≤ HIGH |
| Batch (anomaly) | semua record klaim yang tiba pada satu hari kalender |
| Watermark | checkpoint `(updated_at, pk)` terakhir yang **sudah dipublikasi & direkonsiliasi** |
| Quarantine | record yang gagal rule ERROR/CRITICAL; disimpan untuk review, tidak dipublikasi |
| Quality gate | keputusan per run: PASS / PASS_WITH_WARNINGS / FAIL (FAIL memblokir publikasi) |
