"""Integration tests against the training database (mutate only synthetic data; LLM forced to OFFLINE_MOCK)."""
import pytest
from sqlalchemy import text
from sqlalchemy.exc import DBAPIError

from conftest import needs_db

pytestmark = [pytest.mark.integration, needs_db]


def _wm():
    """Ambil nilai watermark terakhir untuk tabel claims dari monitoring.watermarks."""
    from msig_de.db import scalar
    return scalar("SELECT last_updated_at FROM monitoring.watermarks WHERE table_name='claims'")


def _facts():
    """Ambil jumlah baris dan total claimed_amount di warehouse.fact_claim sebagai sidik jari isi warehouse."""
    from msig_de.db import scalar
    return scalar("SELECT count(*) FROM warehouse.fact_claim"), scalar("SELECT COALESCE(sum(claimed_amount),0) FROM warehouse.fact_claim")


def test_incremental_rerun_is_idempotent():
    """Memastikan run INCREMENTAL ulang tanpa data baru tidak mengubah isi fact_claim (idempoten),
    karena rerun adalah langkah pemulihan standar dan tidak boleh menggandakan data."""
    from msig_de.pipeline import run_pipeline
    run_pipeline("INCREMENTAL", scenario="pytest_prime")      # absorb any pending changes
    before = _facts()
    r = run_pipeline("INCREMENTAL", scenario="pytest_idempotency")
    assert r["status"] == "SUCCESS" and _facts() == before


def test_failed_publish_keeps_watermark_and_rerun_recovers():
    """Memastikan bila warehouse_publish gagal, watermark dan fact_claim tidak berubah, lalu run berikutnya
    berhasil memuat data yang tertunda, sehingga kegagalan tidak menyebabkan data hilang."""
    from msig_de.pipeline import run_pipeline
    from msig_de.simulator import simulate_batch
    simulate_batch(seed=777)
    wm, before = _wm(), _facts()
    f = run_pipeline("INCREMENTAL", scenario="pytest_fatal", inject="fatal:warehouse_publish")
    assert f["status"] == "FAILED" and _wm() == wm and _facts() == before
    ok = run_pipeline("INCREMENTAL", scenario="pytest_recovery")
    assert ok["status"] == "SUCCESS" and _wm() > wm and _facts()[0] > before[0]


def test_watermark_commit_refused_without_reconciliation():
    """Memastikan commit_watermark menolak jalan untuk run yang belum lolos reconciliation,
    agar watermark tidak maju melewati data yang belum terverifikasi."""
    from msig_de.runtime import new_run_id
    from msig_de.warehouse import commit_watermark
    with pytest.raises(RuntimeError, match="Refusing to commit watermark"):
        commit_watermark(new_run_id("pytest"))


@pytest.mark.parametrize("role,sql", [
    ("msig_analyst", "SELECT email FROM warehouse.dim_customer LIMIT 1"),
    ("msig_analyst", "SELECT 1 FROM source.customers LIMIT 1"),
    ("msig_publisher", "SELECT 1 FROM source.claims LIMIT 1"),
    ("msig_monitoring_viewer", "SELECT record_payload FROM staging.quarantine LIMIT 1"),
])
def test_permission_denied(role, sql):
    """Memastikan role terbatas (analyst, publisher, monitoring viewer) ditolak saat membaca kolom/tabel
    di luar haknya, sebagai bukti prinsip least privilege benar-benar ditegakkan database."""
    from msig_de.db import role_session
    with pytest.raises(DBAPIError, match="permission denied"):
        with role_session(role) as c:
            c.execute(text(sql))


def test_exporter_metrics_have_bounded_labels():
    """Memastikan exporter memuat metrik inti dan label metriknya tidak berisi ID klaim/polis/nasabah,
    karena label berkardinalitas tinggi membebani Prometheus dan bisa membocorkan identitas."""
    from msig_de.exporter import PipelineCollector
    fams = list(PipelineCollector().collect())
    names = {f.name for f in fams}
    assert {"msig_pipeline_last_run_success", "msig_batch_metric", "msig_exporter_db_up"} <= names
    for f in fams:
        for s in f.samples:
            for v in s.labels.values():
                assert not v.startswith(("CLM-", "POL-", "CUS-", "PER_")), f"high-cardinality label {f.name}={v}"
