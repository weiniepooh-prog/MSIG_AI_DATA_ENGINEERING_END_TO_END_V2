"""render_deck.py — render .pptx → PDF → PNG per slide untuk visual QA (macOS + Microsoft PowerPoint).

Cara kerja: salin deck ke folder di dalam sandbox PowerPoint (~/Library/Containers/com.microsoft.Powerpoint/Data/tmp/
msig_render — tanpa dialog izin akses file), minta PowerPoint (AppleScript) menyimpan sebagai PDF, lalu `pdftoppm`
(poppler) memecah PDF menjadi slide-01.png, slide-02.png, … File deck asli tidak dibuka/diubah.
Lock global (mkdir) mencegah dua proses memakai PowerPoint bersamaan.

Pemakaian (repo root, python3 sistem — tidak butuh .venv):
    python3 18_Presentation_Tools/render_deck.py 18_M3_Presentation/M3_Data_Quality_and_Anomaly_Detection_MSIG.pptx \
        --out /tmp/render_m3 [--dpi 60] [--slides 3,5-7]
Bila PowerPoint/pdftoppm tidak tersedia → exit 2 dan pesan "RENDER NOT AVAILABLE" (jangan klaim visual QA selesai).
"""
from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

LOCK = Path(tempfile.gettempdir()) / "msig_pptx_render.lock"
# Folder di dalam sandbox PowerPoint: menulis di sini tidak memicu dialog "Grant File Access".
SANDBOX = Path.home() / "Library/Containers/com.microsoft.Powerpoint/Data/tmp/msig_render"


def _acquire(timeout=900):
    t0 = time.time()
    while True:
        try:
            LOCK.mkdir()
            (LOCK / "pid").write_text(str(os.getpid()))
            return
        except FileExistsError:
            try:
                pid = int((LOCK / "pid").read_text())
                os.kill(pid, 0)
            except (ValueError, FileNotFoundError, ProcessLookupError):
                shutil.rmtree(LOCK, ignore_errors=True)  # lock basi
                continue
            if time.time() - t0 > timeout:
                sys.exit("render lock timeout")
            time.sleep(2)


def _release():
    shutil.rmtree(LOCK, ignore_errors=True)


def _osa(*lines: str, timeout=300) -> subprocess.CompletedProcess:
    args = ["osascript"]
    for ln in lines:
        args += ["-e", ln]
    return subprocess.run(args, capture_output=True, text=True, timeout=timeout)


def to_pdf(pptx: Path, pdf: Path) -> None:
    """Simpan pptx sebagai PDF lewat PowerPoint. File dibuka dari salinan, ditutup tanpa menyimpan."""
    r = _osa('tell application "Microsoft PowerPoint"', f'open POSIX file "{pptx}"', 'end tell')
    if r.returncode:
        raise RuntimeError(r.stderr)
    time.sleep(2)
    target = None
    for _ in range(60):  # tunggu presentasi yang benar aktif
        r = _osa('tell application "Microsoft PowerPoint"', 'get full name of active presentation', 'end tell')
        if r.returncode == 0 and Path(r.stdout.strip()).name == pptx.name:
            target = True
            break
        time.sleep(1)
    if not target:
        raise RuntimeError("PowerPoint tidak membuka presentasi")
    r = _osa('tell application "Microsoft PowerPoint"',
             f'save active presentation in POSIX file "{pdf}" as save as PDF',
             'close active presentation saving no', 'end tell')
    if r.returncode:
        raise RuntimeError(r.stderr)
    for _ in range(60):
        if pdf.exists() and pdf.stat().st_size > 0:
            return
        time.sleep(1)
    raise RuntimeError("PDF tidak terbentuk")


def parse_slides(spec: str | None):
    if not spec:
        return None
    out = set()
    for part in spec.split(","):
        a, _, b = part.partition("-")
        out.update(range(int(a), int(b or a) + 1))
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pptx")
    ap.add_argument("--out", required=True, help="folder output (dibuat bila belum ada)")
    ap.add_argument("--dpi", type=int, default=60)
    ap.add_argument("--slides", help="mis. 3,5-7 (default semua)")
    a = ap.parse_args()
    if os.getenv("MSIG_ALLOW_RENDER") != "1":
        # Dinonaktifkan atas permintaan user (2026-12-13): render membuka jendela PowerPoint di layar user.
        print("RENDER DISABLED: set MSIG_ALLOW_RENDER=1 untuk mengaktifkan. Visual QA via render = NOT DONE.")
        return 3
    if not (shutil.which("osascript") and shutil.which("pdftoppm")
            and Path("/Applications/Microsoft PowerPoint.app").exists()):
        print("RENDER NOT AVAILABLE: butuh macOS + Microsoft PowerPoint + pdftoppm")
        return 2
    src = Path(a.pptx).resolve()
    out = Path(a.out).resolve()
    out.mkdir(parents=True, exist_ok=True)
    for old in out.glob("slide-*.png"):
        old.unlink()
    SANDBOX.mkdir(parents=True, exist_ok=True)
    stamp = f"render_{int(time.time())}_{os.getpid()}"
    copy = SANDBOX / f"{stamp}_{src.name}"
    shutil.copy2(src, copy)
    spdf = copy.with_suffix(".pdf")
    pdf = out / f"{stamp}_{src.stem}.pdf"
    _acquire()
    try:
        to_pdf(copy, spdf)
        shutil.move(str(spdf), pdf)
    finally:
        _release()
        copy.unlink(missing_ok=True)
        spdf.unlink(missing_ok=True)
    sel = parse_slides(a.slides)
    if sel:
        for n in sorted(sel):
            subprocess.run(["pdftoppm", "-png", "-r", str(a.dpi), "-f", str(n), "-l", str(n), str(pdf),
                            str(out / "slide")], check=True)
    else:
        subprocess.run(["pdftoppm", "-png", "-r", str(a.dpi), str(pdf), str(out / "slide")], check=True)
    pngs = sorted(out.glob("slide-*.png"))
    print(f"PDF: {pdf}\n{len(pngs)} PNG di {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
