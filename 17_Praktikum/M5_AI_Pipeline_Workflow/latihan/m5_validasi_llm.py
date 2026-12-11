"""Latihan M5.3 — Guardrail untuk output LLM (diagnosis insiden).

Konteks
  Output LLM adalah TEKS TIDAK TERPERCAYA. Sebelum disimpan/ditampilkan ke tim, output harus:
  berupa JSON yang valid, sesuai skema, tidak menyarankan perintah destruktif, dan SELALU butuh review manusia.
  Implementasi produksi: msig_de/llm.py › validate_output().

Tugas
  Lengkapi validasi_diagnosis(raw) → (data, catatan)
    - data    : dict hasil validasi, atau None bila output DITOLAK
    - catatan : list[str] alasan penolakan / perubahan yang dilakukan
  Aturan:
    1. JSON boleh dibungkus ```json ... ``` atau ada teks sebelum/sesudahnya → ambil objek {...}-nya
    2. Harus lolos skema Diagnosis di bawah (severity hanya LOW/MEDIUM/HIGH/CRITICAL, list tidak boleh kosong)
    3. Tolak (None) bila teks menyarankan SQL destruktif: DROP TABLE, TRUNCATE, DELETE FROM, GRANT ALL
    4. human_review_required SELALU True — kalau LLM bilang false, ubah jadi True dan tulis catatan
    5. Fungsi TIDAK BOLEH crash (raise) untuk input apa pun

Cek hasil:  python 17_Praktikum/cek.py M5
"""
import json
import re
from typing import Literal

from pydantic import BaseModel, Field, ValidationError

SQL_DESTRUKTIF = re.compile(r"(?i)\b(drop\s+table|truncate\s+|delete\s+from|grant\s+all)\b")


class Diagnosis(BaseModel):
    """Skema Pydantic untuk diagnosis insiden yang diharapkan dari LLM."""
    incident_summary: str = Field(min_length=10)
    severity: Literal["LOW", "MEDIUM", "HIGH", "CRITICAL"]
    possible_root_causes: list[str] = Field(min_length=1)
    recommended_investigation: list[str] = Field(min_length=1)
    human_review_required: bool


def validasi_diagnosis(raw: str) -> tuple[dict | None, list[str]]:
    """Validasi teks mentah output LLM menjadi diagnosis yang aman disimpan.

    Returns:
        Tuple (data, catatan): data = dict hasil validasi atau None bila ditolak; catatan = alasan
        penolakan / perubahan. Harus memenuhi aturan 1–5 di docstring modul dan tidak pernah raise.
    """
    # TODO: implementasi naif ini crash untuk teks non-JSON dan menerima apa saja. Ganti (LAB.md Langkah 4).
    data = json.loads(raw)
    return data, []
