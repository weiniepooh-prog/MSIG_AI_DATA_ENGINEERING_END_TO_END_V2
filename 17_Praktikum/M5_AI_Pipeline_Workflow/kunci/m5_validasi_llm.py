"""KUNCI Latihan M5.3 — guardrail output LLM (versi ringkas dari msig_de/llm.py › validate_output)."""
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
