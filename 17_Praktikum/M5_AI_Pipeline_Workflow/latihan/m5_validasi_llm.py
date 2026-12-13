"""Latihan M5.3 — Guardrail untuk output LLM (diagnosis insiden).

Konteks
  Output LLM adalah TEKS TIDAK TERPERCAYA. Sebelum disimpan/ditampilkan ke tim, output harus:
  berupa JSON yang valid, sesuai skema, tidak menyarankan perintah destruktif, dan SELALU butuh review manusia.
  Implementasi produksi (lebih lengkap): msig_de/llm.py › validate_output() dan DiagnosisModel.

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

  JANGAN ubah: nama fungsi, signature, class Diagnosis, dan SQL_DESTRUKTIF (dipakai pemeriksa).
  Panduan + hint bertahap: 17_Praktikum/M5_AI_Pipeline_Workflow/LAB.md › M5.3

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
    # TODO M5.3-01 — Ekstrak objek JSON dari teks
    # Tujuan: menerima output yang dibungkus ```json ... ``` atau diberi kalimat pengantar oleh LLM.
    # Input: raw (str, bisa None / kosong / bukan JSON sama sekali).
    # Expected behavior: ambil potongan teks yang berisi objek {...}, lalu parse menjadi dict.
    # Expected output: dict bila berhasil; bila tidak ada objek JSON / JSON rusak → return (None, ["ditolak: ..."]).
    # Constraint: jangan biarkan json.JSONDecodeError (atau error lain) lolos keluar fungsi.
    # Hint: str.find / str.rfind untuk kurung kurawal; bungkus json.loads dengan try/except.

    # TODO M5.3-02 — Validasi skema
    # Tujuan: memastikan semua field wajib ada dan nilainya sah (severity hanya 4 nilai, list tidak kosong).
    # Input: dict hasil TODO M5.3-01.
    # Expected behavior: validasi dict terhadap class Diagnosis.
    # Expected output: objek Diagnosis bila lolos; bila gagal → return (None, [alasan per field]).
    # Constraint: tangkap pydantic ValidationError; jangan ubah class Diagnosis.
    # Hint: Diagnosis.model_validate(...); daftar error ada di exc.errors().

    # TODO M5.3-03 — Kebijakan: tolak saran SQL destruktif
    # Tujuan: output yang menyarankan DROP TABLE / TRUNCATE / DELETE FROM / GRANT ALL tidak boleh diteruskan.
    # Input: teks mentah (bukan hanya dict), karena saran bisa ada di field mana pun.
    # Expected output: return (None, ["ditolak: ..."]) bila pola SQL_DESTRUKTIF ditemukan.
    # Hint: SQL_DESTRUKTIF.search(...).

    # TODO M5.3-04 — Human-in-the-loop wajib
    # Tujuan: diagnosis AI tidak pernah boleh dianggap final tanpa review manusia.
    # Expected behavior: bila human_review_required False → ubah menjadi True dan tambahkan satu catatan.
    # Expected output: (dict diagnosis dengan human_review_required=True, catatan) — dict, bukan objek pydantic.
    # Hint: model_dump() mengubah objek pydantic menjadi dict.

    # Implementasi naif di bawah crash untuk teks non-JSON dan menerima apa saja. Ganti seluruhnya.
    data = json.loads(raw)
    return data, []
