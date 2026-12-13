"""Read-only rendering tests for the Streamlit demo (12_Application).

Each page is executed with streamlit.testing AppTest WITHOUT clicking any write action, so no data is
modified. Requires the local PostgreSQL with the project schemas (integration).
"""
from __future__ import annotations

from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).resolve().parents[2]
VIEWS = sorted((ROOT / "12_Application" / "views").glob("*.py"))
WRITE_BUTTON_KEYS = {"sim_day", "run_pipe", "anom_review", "hr_decide", "scen_data", "scen_fail",
                     "ec_pipeline_incremental", "ec_governance", "ec_scenario"}


@pytest.mark.integration
@pytest.mark.parametrize("page", VIEWS, ids=[p.stem for p in VIEWS])
def test_page_renders_without_exception(page):
    """Memastikan setiap halaman Streamlit tampil tanpa exception dan selalu menampilkan banner
    "SYNTHETIC DATA", agar pengguna tidak mengira data demo adalah data nyata."""
    at = AppTest.from_file(str(page), default_timeout=60).run()
    assert not at.exception, [e.value for e in at.exception]
    # synthetic-data banner present on every page
    assert any("SYNTHETIC DATA" in w.value for w in at.warning)


@pytest.mark.integration
@pytest.mark.parametrize("page", VIEWS, ids=[p.stem for p in VIEWS])
def test_write_actions_are_disabled_until_confirmed(page):
    """Memastikan tombol yang mengubah data (simulasi, run pipeline, review, dsb.) dalam keadaan
    nonaktif sebelum pengguna mengonfirmasi, untuk mencegah perubahan data tidak sengaja."""
    at = AppTest.from_file(str(page), default_timeout=60).run()
    for b in at.button:
        if b.key in WRITE_BUTTON_KEYS:
            assert b.disabled, f"write button {b.key} must be disabled before confirmation"


def test_no_free_text_sql_input():
    """No page offers a text area / input that is executed as SQL."""
    for page in VIEWS:
        src = page.read_text()
        assert "text_area(\"SQL" not in src and "text_input(\"SQL" not in src, page.name


@pytest.mark.integration
def test_app_entrypoint_runs_with_navigation():
    """Memastikan app.py (entrypoint dengan navigasi) berjalan tanpa exception dan menampilkan banner data sintetis."""
    at = AppTest.from_file(str(ROOT / "12_Application" / "app.py"), default_timeout=60).run()
    assert not at.exception, [e.value for e in at.exception]
    assert any("SYNTHETIC DATA" in w.value for w in at.warning)


def test_app_entrypoint_lists_all_views():
    """Memastikan setiap file di folder views terdaftar di app.py, agar tidak ada halaman yang terlupa di navigasi."""
    app = (ROOT / "12_Application" / "app.py").read_text()
    for page in VIEWS:
        assert page.name in app, page.name
