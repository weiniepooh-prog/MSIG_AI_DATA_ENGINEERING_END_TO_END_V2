"""cek_lingkungan.py — Langkah 0: pastikan laptop siap sebelum praktikum dimulai.

Pemakaian (dari root proyek, venv aktif):
    python 17_Praktikum/00_Persiapan/cek_lingkungan.py

Memeriksa: versi Python, library, file .env, koneksi PostgreSQL, dan (opsional) tool Jalur Lengkap.
Tidak pernah mencetak password / API key.
"""
from __future__ import annotations

import importlib
import os
import platform
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
os.chdir(ROOT)
for s in (sys.stdout, sys.stderr):
    try:
        s.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

hasil = {"wajib_gagal": 0}


def cek(nama, ok, detail="", petunjuk="", wajib=True):
    """Cetak hasil satu pemeriksaan lingkungan (✅ / ❌ / ⚠️) beserta detail dan petunjuk bila gagal.

    Hanya pemeriksaan `wajib` yang gagal dihitung di hasil["wajib_gagal"] (menentukan exit code akhir).
    """
    ikon = "✅" if ok else ("❌" if wajib else "⚠️ ")
    print(f"{ikon} {nama}" + (f" — {detail}" if detail else ""))
    if not ok and petunjuk:
        print(f"   ↳ {petunjuk}")
    if wajib and not ok:
        hasil["wajib_gagal"] += 1


print(f"OS: {platform.system()} {platform.release()} · Python: {sys.version.split()[0]} · {sys.executable}\n")
print("== Wajib (Jalur Inti) ==")
cek("Python 3.11.x", sys.version_info[:2] == (3, 11), sys.version.split()[0],
    "install Python 3.11 (lihat PERSIAPAN.md); versi lain belum diuji")
cek("Menjalankan dari virtualenv proyek", sys.prefix != sys.base_prefix and ".venv" in sys.prefix, sys.prefix,
    "aktifkan venv: macOS/Linux `source .venv/bin/activate` · Windows `.venv\\Scripts\\activate`")
gagal_lib = []
for mod in ("pandas", "sqlalchemy", "psycopg2", "great_expectations", "ydata_profiling", "sklearn", "pydantic",
            "prometheus_client", "streamlit", "yaml", "dotenv", "msig_de"):
    try:
        importlib.import_module(mod)
    except Exception as exc:  # noqa: BLE001
        gagal_lib.append(f"{mod} ({type(exc).__name__})")
cek("Library terpasang", not gagal_lib, ", ".join(gagal_lib) or "semua OK",
    "pip install -r requirements.txt  lalu  pip install -e .")

env = ROOT / ".env"
cek("File .env ada", env.exists(), str(env.name), "salin .env.example menjadi .env lalu isi (PERSIAPAN.md Langkah 4)")
if env.exists():
    from dotenv import dotenv_values
    v = dotenv_values(env)
    kosong = [k for k in ("LOCAL_DB_NAME", "PSEUDONYM_SALT", "GRAFANA_PG_PASSWORD") if not (v.get(k) or "").strip()
              or "<" in (v.get(k) or "")]
    cek("Variabel .env wajib terisi", not kosong, ", ".join(kosong) or "OK", "isi nilai yang masih kosong / masih <placeholder>")
    if platform.system() == "Windows" and not (v.get("LOCAL_DB_PASSWORD") or "").strip():
        cek("LOCAL_DB_USER/LOCAL_DB_PASSWORD diisi (Windows)", False, "", "isi user 'postgres' + password saat install PostgreSQL")

try:
    from sqlalchemy import create_engine, text

    from msig_de.db import database_url
    eng = create_engine(database_url("postgres"))
    with eng.connect() as c:
        ver = c.execute(text("SHOW server_version")).scalar()
        su = c.execute(text("SELECT rolsuper OR rolcreaterole FROM pg_roles WHERE rolname = current_user")).scalar()
    eng.dispose()
    cek("Koneksi PostgreSQL", True, f"server {ver}")
    cek("PostgreSQL versi 14+", int(str(ver).split(".")[0]) >= 14, str(ver), "disarankan PostgreSQL 16")
    cek("User DB boleh membuat role (untuk least-privilege lab)", bool(su), "",
        "pakai user superuser lokal (mis. 'postgres') di .env")
except Exception as exc:  # noqa: BLE001
    cek("Koneksi PostgreSQL", False, f"{type(exc).__name__}: {str(exc).splitlines()[0][:160]}",
        "pastikan PostgreSQL berjalan dan LOCAL_DB_HOST/PORT/USER/PASSWORD di .env benar")

free_gb = shutil.disk_usage(ROOT).free / 1e9
cek("Ruang disk ≥ 3 GB", free_gb >= 3, f"{free_gb:.1f} GB bebas")

print("\n== Opsional (Jalur Lengkap: M4 Prometheus/Grafana, M5 Airflow — macOS/Linux/WSL2) ==")
cek("prometheus", bool(shutil.which("prometheus")), shutil.which("prometheus") or "tidak ditemukan", "lihat PERSIAPAN.md › Jalur Lengkap", wajib=False)
cek("grafana", bool(shutil.which("grafana") or shutil.which("grafana-server")),
    shutil.which("grafana") or shutil.which("grafana-server") or "tidak ditemukan", "lihat PERSIAPAN.md › Jalur Lengkap", wajib=False)
af = ROOT / ".venv-airflow" / "bin" / "airflow"
cek("Airflow (.venv-airflow)", af.exists(), str(af.relative_to(ROOT)) if af.exists() else "belum dipasang",
    "bash 09_Airflow_Orchestration/airflow.sh install", wajib=False)
cek("pg_dump (backup M6, opsional)", bool(shutil.which("pg_dump")), shutil.which("pg_dump") or "tidak ditemukan",
    "tambahkan folder bin PostgreSQL ke PATH", wajib=False)

print()
if hasil["wajib_gagal"]:
    print(f"❌ {hasil['wajib_gagal']} pemeriksaan wajib gagal — perbaiki dulu sebelum Lab M1.")
    sys.exit(1)
print("🎉 Laptop siap untuk Jalur Inti. Lanjut ke 17_Praktikum/M1_Fundamentals/LAB.md")
