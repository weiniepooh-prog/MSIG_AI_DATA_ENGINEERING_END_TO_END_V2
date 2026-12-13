-- perbaiki_upstream.sql — simulasi tim operasional MEMPERBAIKI feed klaim di sistem sumber (exercise M5.4, Langkah 4c).
-- Masalah yang disuntikkan (--inject-source dq_failure): claimed_amount negatif dan claim_status 'RECEIVED'
-- (di luar domain). Perbaikan dilakukan di SUMBER, bukan di warehouse, lalu updated_at dimajukan agar perubahan
-- terambil incremental berikutnya. Di dunia nyata: hanya setelah keputusan human review.
-- Jalankan: python 17_Praktikum/jalankan_sql.py 17_Praktikum/M5_AI_Pipeline_Workflow/perbaiki_upstream.sql --tampil
WITH diperbaiki AS (
    UPDATE source.claims
       SET claimed_amount = abs(claimed_amount),
           claim_status   = 'SUBMITTED',
           updated_at     = updated_at + interval '2 hours'
     WHERE (claimed_amount < 0 OR claim_status = 'RECEIVED')
       -- hanya batch yang BELUM ter-commit (di atas watermark); data historis yang sudah dikarantina tidak disentuh
       AND updated_at > (SELECT last_updated_at FROM monitoring.watermarks WHERE table_name = 'claims')
    RETURNING claim_id
)
SELECT count(*) AS klaim_diperbaiki FROM diperbaiki;
