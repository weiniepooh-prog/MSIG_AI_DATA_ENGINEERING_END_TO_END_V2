"""KUNCI Latihan M5.3 — guardrail output LLM (versi ringkas dari msig_de/llm.py › validate_output).

Mengapa benar
  Ketujuh kasus di cek.py (KASUS_LLM) lulus: JSON valid dan JSON terbungkus ```json diterima, false pada
  human_review_required dipaksa True + catatan, severity di luar domain / field hilang / bukan JSON / saran SQL
  destruktif ditolak, dan fungsi tidak pernah raise.

Cara kerja (4 tahap, setiap tahap bisa menolak dengan (None, [alasan]))
  1. Ekstraksi: ambil teks dari '{' pertama sampai '}' terakhir, sehingga pagar ```json dan kalimat pengantar
     terbuang. JSONDecodeError ditangkap.
  2. Skema: Diagnosis.model_validate() memeriksa field wajib, tipe, Literal severity, dan list tidak kosong.
  3. Kebijakan: regex SQL_DESTRUKTIF diuji pada teks MENTAH (bukan dict), karena saran berbahaya bisa muncul di
     field mana pun, termasuk field tambahan yang tidak ada di skema.
  4. Human-in-the-loop: human_review_required dipaksa True dan perubahan dicatat, supaya jejak audit jujur.

Alasan pendekatan
  Urutan murah → mahal dan "tolak sedini mungkin". Output LLM diperlakukan sebagai data tidak terpercaya,
  bukan perintah. Fungsi tidak raise karena pipeline harus tetap jalan (pemanggil memakai fallback).

Kesalahan umum peserta
  - json.loads(raw) langsung → crash pada teks pengantar atau ```json.
  - Hanya menangkap JSONDecodeError tetapi lupa ValidationError (atau sebaliknya).
  - Mengecek SQL destruktif hanya di satu field (mis. suggested_remediation) → lolos lewat field lain.
  - Memaksa True tanpa menambah catatan → kasus "human_review_required=false" gagal (cek butuh catatan).
  - Mengembalikan objek pydantic, bukan dict.
  - Lupa str(raw or "") sehingga None membuat .find() error.

Alternatif yang valid
  - Regex kurung kurawal terluar dengan flag re.DOTALL untuk ekstraksi; atau menghapus pagar ``` dulu seperti _extract_json di
    msig_de/llm.py.
  - Versi produksi (validate_output) TIDAK menolak saran destruktif: output disimpan dengan catatan policy agar
    reviewer bisa membacanya, dan tidak pernah dieksekusi. Keduanya sah; latihan ini memilih menolak.
"""
import json
import re
from typing import Literal

from pydantic import BaseModel, Field, ValidationError

SQL_DESTRUKTIF = re.compile(r"(?i)\b(drop\s+table|truncate\s+|delete\s+from|grant\s+all)\b")


class Diagnosis(BaseModel):
    """Skema Pydantic untuk diagnosis insiden: severity terbatas 4 nilai, list penyebab/investigasi tidak kosong."""
    incident_summary: str = Field(min_length=10)
    severity: Literal["LOW", "MEDIUM", "HIGH", "CRITICAL"]
    possible_root_causes: list[str] = Field(min_length=1)
    recommended_investigation: list[str] = Field(min_length=1)
    human_review_required: bool


def validasi_diagnosis(raw: str) -> tuple[dict | None, list[str]]:
    """Validasi output LLM bertahap: ekstrak JSON, cek skema, tolak SQL destruktif, paksa human review.

    Setiap kegagalan dikembalikan sebagai (None, [alasan]) — tidak pernah raise, karena output LLM adalah
    teks tidak terpercaya. Bila lolos: (dict diagnosis, catatan perubahan).
    """
    teks = str(raw or "")
    # 1) ambil objek JSON: dari '{' pertama sampai '}' terakhir (membuang ```json dan teks pengantar)
    mulai, akhir = teks.find("{"), teks.rfind("}")
    if mulai < 0 or akhir < mulai:
        return None, ["ditolak: tidak ada objek JSON"]
    try:
        data = json.loads(teks[mulai:akhir + 1])
    except json.JSONDecodeError as exc:
        return None, [f"ditolak: JSON tidak valid ({exc.msg})"]
    # 2) skema
    try:
        hasil = Diagnosis.model_validate(data)
    except ValidationError as exc:
        return None, [f"ditolak: skema {e['loc']} {e['msg']}" for e in exc.errors()]
    # 3) kebijakan: tidak ada saran SQL destruktif
    if SQL_DESTRUKTIF.search(teks):
        return None, ["ditolak: menyarankan SQL destruktif"]
    # 4) human-in-the-loop wajib
    catatan = []
    if not hasil.human_review_required:
        hasil.human_review_required = True
        catatan.append("human_review_required dipaksa True")
    return hasil.model_dump(), catatan
