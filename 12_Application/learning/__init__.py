"""Paket pendukung Streamlit learning dashboard (12_Application).

Modul:
  status        — 7 status baku (NOT RUN … EVIDENCE NOT AVAILABLE) dan badge-nya.
  auth          — Trainer Mode vs Participant Mode (otorisasi sisi server, bukan sekadar UI hiding).
  catalog       — 15 step dengan 15-section standard + graf 3 lifecycle (pipeline diambil dari source code).
  evidence      — query evidence per Run ID (tidak mencampur run berbeda).
  exec_control  — eksekusi command allowlist: lock anti-duplikat, stdout/stderr/exit code, riwayat.
  praktikum     — parser LAB.md M1–M8 dan integrasi cek.py (--json) sebagai source of truth.
  sqlcheck      — runner SQL read-only (role terbatas + timeout) untuk validasi M2.
  render        — kartu step 15-section, badge, link dokumentasi.
  viz           — visualisasi output aktual per step (Step 1–15).
"""
