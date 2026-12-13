"""Trainer Mode vs Participant Mode.

Batas keamanan yang SEBENARNYA (bukan UI hiding):
  1. Distribusi terpisah — paket peserta (17_Praktikum/buat_paket_peserta.py tanpa --dengan-kunci) tidak berisi
     folder kunci/, CATATAN_TRAINER.md, maupun 02_Synthetic_Data/trainer_only/. Konten itu tidak ada di disk,
     jadi tidak bisa ditampilkan apa pun mode UI-nya.
  2. Otorisasi sisi server — untuk satu instance Streamlit yang dipakai bersama, konten trainer dan aksi tulis
     hanya terbuka bila sesi ini lolos verifikasi password (hash PBKDF2 di env MSIG_TRAINER_PASSWORD_HASH).
     Status lolos disimpan di st.session_state, yang berada di server per sesi websocket dan tidak bisa
     dipalsukan dari browser.
  3. Mode lokal satu pengguna — MSIG_TRAINER_LOCAL=1 membuka Trainer Mode tanpa password HANYA bila server
     terikat ke loopback (127.0.0.1/localhost). Ini kenyamanan untuk laptop trainer, bukan kontrol untuk
     instance bersama; ditolak otomatis bila server.address bukan loopback.

Tanpa salah satu konfigurasi di atas, Trainer Mode tidak bisa diaktifkan (default aman = Participant Mode).
Pilihan "Participant Mode" oleh trainer sendiri hanya tampilan (preview), dan memang tidak dimaksudkan sebagai kontrol.
"""
from __future__ import annotations

import hashlib
import hmac
import time

import streamlit as st

from app_common import ROOT

LOOPBACK = {"127.0.0.1", "localhost", "::1"}
MAX_ATTEMPTS = 5
HASH_ENV = "MSIG_TRAINER_PASSWORD_HASH"
LOCAL_ENV = "MSIG_TRAINER_LOCAL"
WRITE_ENV = "MSIG_ALLOW_PARTICIPANT_WRITES"


def _env(name: str) -> str:
    """Baca env (termasuk .env lewat msig_de.config). Nilai tidak pernah ditampilkan."""
    from msig_de.config import env
    return (env(name) or "").strip()


def make_hash(password: str, iterations: int = 240_000, salt: bytes | None = None) -> str:
    """Buat string hash 'pbkdf2_sha256$<iter>$<salt_hex>$<hash_hex>' untuk MSIG_TRAINER_PASSWORD_HASH."""
    import os
    salt = salt or os.urandom(16)
    dk = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, iterations)
    return f"pbkdf2_sha256${iterations}${salt.hex()}${dk.hex()}"


def verify_password(password: str, stored: str) -> bool:
    """Verifikasi password terhadap hash PBKDF2 (perbandingan constant-time). Format salah → False."""
    try:
        algo, it, salt_hex, hash_hex = stored.split("$")
        if algo != "pbkdf2_sha256":
            return False
        dk = hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt_hex), int(it))
        return hmac.compare_digest(dk.hex(), hash_hex)
    except (ValueError, TypeError):
        return False


def server_is_loopback() -> bool:
    """True bila Streamlit diikat ke alamat loopback (lihat .streamlit/config.toml / --server.address)."""
    try:
        addr = str(st.get_option("server.address") or "")
    except Exception:  # noqa: BLE001
        addr = ""
    return addr in LOOPBACK


def trainer_method() -> str | None:
    """Metode otorisasi trainer yang tersedia: 'password', 'local', atau None (Trainer Mode tidak tersedia)."""
    if _env(HASH_ENV):
        return "password"
    if _env(LOCAL_ENV) == "1" and server_is_loopback():
        return "local"
    return None


def answer_keys_present() -> bool:
    """True bila folder kunci/ ada (paket trainer). Paket peserta tidak memilikinya."""
    return any((ROOT / "17_Praktikum").glob("M*/kunci"))


def is_trainer() -> bool:
    """Sesi ini terotorisasi sebagai trainer DAN sedang memilih Trainer Mode (bukan preview peserta)."""
    return bool(st.session_state.get("_trainer_ok")) and st.session_state.get("_mode") == "trainer"


def can_write() -> bool:
    """Aksi yang menulis database: trainer terotorisasi, atau env MSIG_ALLOW_PARTICIPANT_WRITES=1
    (DB lokal milik peserta sendiri). Default: hanya trainer."""
    return is_trainer() or _env(WRITE_ENV) == "1"


def sidebar_mode_selector() -> None:
    """Widget sidebar: pilih mode + login trainer. Dipanggil sekali per rerun dari app.py."""
    st.session_state.setdefault("_mode", "participant")
    st.session_state.setdefault("_trainer_ok", False)
    st.session_state.setdefault("_attempts", 0)
    with st.sidebar:
        st.markdown("**Mode pengguna**")
        method = trainer_method()
        if not st.session_state["_trainer_ok"]:
            st.caption("🎓 Participant Mode")
            if method is None:
                st.caption("Trainer Mode tidak tersedia di instance ini (lihat 12_Application/TRAINER_GUIDE.md).")
            elif method == "local":
                if st.button("Masuk Trainer Mode (lokal)", key="trainer_local_login"):
                    st.session_state["_trainer_ok"] = True
                    st.session_state["_mode"] = "trainer"
                    st.rerun()
            else:
                with st.form("trainer_login", clear_on_submit=True):
                    pw = st.text_input("Password trainer", type="password")
                    sub = st.form_submit_button("Masuk Trainer Mode")
                if sub:
                    if st.session_state["_attempts"] >= MAX_ATTEMPTS:
                        st.error("Terlalu banyak percobaan pada sesi ini. Muat ulang halaman.")
                    elif verify_password(pw, _env(HASH_ENV)):
                        st.session_state["_trainer_ok"] = True
                        st.session_state["_mode"] = "trainer"
                        st.rerun()
                    else:
                        st.session_state["_attempts"] += 1
                        time.sleep(1.0)
                        st.error("Password salah.")
        else:
            choice = st.radio("Tampilan", ["trainer", "participant"], key="_mode_radio",
                              index=0 if st.session_state["_mode"] == "trainer" else 1,
                              format_func=lambda m: "🧑‍🏫 Trainer Mode" if m == "trainer" else "🎓 Preview Participant",
                              horizontal=True)
            st.session_state["_mode"] = choice
            if st.button("Keluar Trainer Mode", key="trainer_logout"):
                st.session_state["_trainer_ok"] = False
                st.session_state["_mode"] = "participant"
                st.rerun()
        if not answer_keys_present():
            st.caption("Paket peserta: folder kunci/ tidak ada — konten jawaban tidak tersedia.")


def trainer_only(what: str = "Konten ini") -> bool:
    """Gerbang untuk konten trainer. Return True bila boleh ditampilkan; bila tidak, tampilkan alasan."""
    if is_trainer():
        return True
    st.info(f"🔒 {what} hanya untuk Trainer Mode (otorisasi sisi server).")
    return False
