"""_labkit.py — helper bersama untuk pemeriksa praktikum (cek.py) dan jalankan_sql.py.

Tidak perlu diubah oleh peserta.
"""
from __future__ import annotations

import importlib.util
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent          # 17_Praktikum/
ROOT = HERE.parent                              # root proyek
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
os.chdir(ROOT)                                  # semua path relatif dihitung dari root proyek

# Konsol Windows (cp1252) tidak bisa mencetak ✅/❌ — paksa UTF-8 bila memungkinkan.
for stream in (sys.stdout, sys.stderr):
    try:
        stream.reconfigure(encoding="utf-8", errors="replace")
    except (AttributeError, ValueError):
        pass

MODUL = {
    "M1": "M1_Fundamentals",
    "M2": "M2_AI_Assisted_SQL",
    "M3": "M3_Data_Quality_Anomaly",
    "M4": "M4_Pipeline_Reliability",
    "M5": "M5_AI_Pipeline_Workflow",
    "M6": "M6_Governance_Security",
    "M7": "M7_Workshop",
    "M8": "M8_Presentasi",
}


SEMUA_LAPORAN: list["Laporan"] = []   # semua Laporan di proses ini (dipakai cek.py --json)


class Laporan:
    """Kumpulkan hasil pemeriksaan: LULUS / GAGAL / LEWATI (tidak berlaku untuk jalur ini)."""

    def __init__(self, judul: str):
        """Mulai laporan baru dengan judul `judul` dan cetak header-nya."""
        self.judul = judul
        self.items: list[tuple[str, str, str, str]] = []
        SEMUA_LAPORAN.append(self)
        print(f"\n=== {judul} ===")

    def ke_dict(self) -> dict:
        """Bentuk terstruktur laporan (untuk cek.py --json / Streamlit): judul, item, dan ringkasan."""
        items = [{"status": s, "nama": n, "detail": d, "petunjuk": p} for s, n, d, p in self.items]
        hitung = {k: sum(1 for i in items if i["status"] == k) for k in ("LULUS", "GAGAL", "LEWATI")}
        return {"judul": self.judul, "items": items, "ringkasan": hitung}

    def cek(self, nama: str, kondisi: bool, detail: str = "", petunjuk: str = "") -> bool:
        """Catat satu pemeriksaan LULUS/GAGAL sesuai `kondisi`, cetak hasilnya, dan kembalikan `kondisi`.

        `petunjuk` hanya dicetak bila pemeriksaan gagal, sebagai arahan perbaikan untuk peserta.
        """
        status = "LULUS" if kondisi else "GAGAL"
        self.items.append((status, nama, detail, petunjuk))
        ikon = "✅" if kondisi else "❌"
        print(f"{ikon} {nama}" + (f" — {detail}" if detail else ""))
        if not kondisi and petunjuk:
            print(f"   ↳ petunjuk: {petunjuk}")
        return kondisi

    def lewati(self, nama: str, alasan: str) -> None:
        """Catat pemeriksaan sebagai LEWATI (tidak berlaku untuk jalur/lingkungan ini) beserta alasannya."""
        self.items.append(("LEWATI", nama, alasan, ""))
        print(f"⏭️  {nama} — dilewati: {alasan}")

    def error(self, nama: str, exc: BaseException, petunjuk: str = "") -> None:
        """Catat exception sebagai pemeriksaan GAGAL, dengan pesan dipotong ke baris pertama (maks 300 karakter)."""
        msg = str(exc).strip().splitlines()[0][:300] if str(exc).strip() else type(exc).__name__
        self.cek(nama, False, f"{type(exc).__name__}: {msg}", petunjuk)

    def ringkas(self) -> int:
        """Cetak ringkasan jumlah lulus/gagal/dilewati dan kembalikan exit code: 1 bila ada yang gagal, selain itu 0."""
        lulus = sum(1 for s, *_ in self.items if s == "LULUS")
        gagal = sum(1 for s, *_ in self.items if s == "GAGAL")
        lewat = sum(1 for s, *_ in self.items if s == "LEWATI")
        print(f"\nRingkasan {self.judul}: {lulus} lulus, {gagal} gagal, {lewat} dilewati")
        if gagal == 0:
            print("🎉 Semua pemeriksaan wajib lulus.")
        return 1 if gagal else 0


def muat_modul(path: Path, nama: str = "latihan_peserta"):
    """Import file Python latihan peserta dari path (folder bernomor bukan package Python)."""
    if not path.exists():
        raise FileNotFoundError(f"File tidak ditemukan: {path.relative_to(ROOT)}")
    spec = importlib.util.spec_from_file_location(nama, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def masih_todo(path: Path) -> list[str]:
    """Baris yang masih mengandung penanda TODO (template belum diisi)."""
    if not path.exists():
        return ["(file tidak ada)"]
    return [ln.strip() for ln in path.read_text(encoding="utf-8").splitlines() if "TODO" in ln]


def baca_sql(path: Path) -> str:
    """Baca isi file .sql latihan peserta sebagai teks; FileNotFoundError bila file belum ada."""
    if not path.exists():
        raise FileNotFoundError(f"File tidak ditemukan: {path.relative_to(ROOT)}")
    return path.read_text(encoding="utf-8")
