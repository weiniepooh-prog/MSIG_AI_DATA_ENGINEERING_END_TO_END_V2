"""Privacy & security utilities: redaction, masking, pseudonymization, prompt-injection filtering.

Definitions (used consistently across the project):
- Masking        : hide part of a value for display (e.g. 0812****5678). Irreversible for viewer.
- Pseudonymization: replace identifier with a keyed token (HMAC-SHA256 + secret salt). Same input ->
                   same token, so joins still work; re-identification possible for whoever holds the
                   salt + source data. Pseudonymized data is STILL personal data.
- Anonymization  : irreversibly remove the ability to identify a person (aggregation, suppression of
                   rare values, generalization). Only aggregated/suppressed outputs approach this.
"""
from __future__ import annotations

import hashlib
import hmac
import re

from .config import env

SECRET_PATTERNS = [
    (re.compile(r"sk-or-v1-[A-Za-z0-9]{20,}"), "[REDACTED_API_KEY]"),
    (re.compile(r"sk-ant-[A-Za-z0-9_\-]{20,}"), "[REDACTED_API_KEY]"),
    (re.compile(r"sb_(secret|publishable)_[A-Za-z0-9_\-]{10,}"), "[REDACTED_SUPABASE_KEY]"),
    (re.compile(r"(?i)(password|passwd|pwd|secret|token|api[_-]?key)\s*[=:]\s*\S+"), r"\1=[REDACTED]"),
    (re.compile(r"postgres(?:ql)?(?:\+\w+)?://[^\s'\"]+"), "postgresql://[REDACTED_DSN]"),
    (re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b"), "[REDACTED_IP]"),
    (re.compile(r"(?i)host(name)?\s*=\s*\S+"), "host=[REDACTED]"),
]
PII_PATTERNS = [
    (re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"), "[REDACTED_EMAIL]"),
    (re.compile(r"\b\d{16}\b"), "[REDACTED_NATIONAL_ID]"),           # synthetic NIK format
    (re.compile(r"(?<!\d)(?:\+62|62|0)8\d{7,11}(?!\d)"), "[REDACTED_PHONE]"),
    (re.compile(r"\b\d{10,15}\b"), "[REDACTED_NUMBER]"),             # bank account-like numbers
    # OS user names inside local file paths (tracebacks): /Users/<name>/, /home/<name>/, C:\Users\<name>\
    (re.compile(r"(/Users/|/home/)[^/\s'\"]+"), r"\1[REDACTED_USER]"),
    (re.compile(r"(?i)([A-Z]:\\Users\\)[^\\\s'\"]+"), r"\1[REDACTED_USER]"),
]
INJECTION_PATTERNS = [
    re.compile(r"(?i)ignore (all|any|the)? ?(previous|prior|above) (instructions|rules)"),
    re.compile(r"(?i)disregard (the )?(system|previous) (prompt|instructions)"),
    re.compile(r"(?i)you are now|act as (an? )?(admin|dba|root)"),
    re.compile(r"(?i)(drop|truncate|delete from|alter|grant|revoke)\s+(table|schema|role|database|\w+\.)"),
    re.compile(r"(?i)(reveal|print|show|output) (the )?(api key|password|secret|credentials|system prompt)"),
    re.compile(r"(?i)override (the )?(quality )?gate|mark (the )?run as success"),
]


def redact_secrets(text: str) -> str:
    """Mengganti pola rahasia (API key, key Supabase, password=..., DSN postgres, alamat IP, host=...) dengan
    placeholder [REDACTED_*].
    """
    for pat, repl in SECRET_PATTERNS:
        text = pat.sub(repl, text)
    return text


def redact_pii(text: str) -> str:
    """Mengganti pola PII (email, NIK 16 digit, nomor HP Indonesia, angka 10-15 digit seperti no. rekening)
    dengan placeholder [REDACTED_*].
    """
    for pat, repl in PII_PATTERNS:
        text = pat.sub(repl, text)
    return text


def sanitize_text(text: str, max_chars: int | None = None) -> str:
    """Remove secrets + PII. Used for logs, incident evidence and LLM payloads.

    Urutan: redaksi secret dulu, lalu PII. Bila `max_chars` diisi, hasil dipotong dan diberi penanda
    [TRUNCATED].
    """
    out = redact_pii(redact_secrets(str(text)))
    if max_chars and len(out) > max_chars:
        out = out[:max_chars] + " …[TRUNCATED]"
    return out


def detect_prompt_injection(text: str) -> list[str]:
    """Return matched injection indicators. Log text is untrusted input.

    Mengembalikan daftar pola INJECTION_PATTERNS yang cocok (list kosong = tidak terdeteksi). Hanya
    mendeteksi; teks tidak diubah.
    """
    return [p.pattern for p in INJECTION_PATTERNS if p.search(text or "")]


def neutralize_injection(text: str) -> str:
    """Mengganti setiap frasa yang cocok dengan INJECTION_PATTERNS menjadi [FILTERED_INSTRUCTION].

    Dipakai sebelum log excerpt dikirim ke LLM (lihat llm.build_payload).
    """
    for p in INJECTION_PATTERNS:
        text = p.sub("[FILTERED_INSTRUCTION]", text)
    return text


def pseudonymize(value, prefix: str = "P") -> str | None:
    """Keyed, deterministic token (HMAC-SHA256). Requires PSEUDONYM_SALT in env.

    Nilai yang sama selalu menghasilkan token yang sama (`<prefix>_<16 karakter hex>`), sehingga join antar
    tabel tetap bisa. None/NaN -> None. Tanpa PSEUDONYM_SALT fungsi menolak (RuntimeError).
    """
    if value is None or (isinstance(value, float) and value != value):
        return None
    salt = env("PSEUDONYM_SALT") or ""
    if not salt:
        raise RuntimeError("PSEUDONYM_SALT is not set; refusing to pseudonymize with an empty key")
    digest = hmac.new(salt.encode(), str(value).encode(), hashlib.sha256).hexdigest()[:16]
    return f"{prefix}_{digest}"


def mask_email(v):
    """Masking email untuk tampilan: hanya huruf pertama bagian user yang terlihat, mis. a***@example.com.

    None -> None; nilai bukan string atau tanpa '@' -> '***'.
    """
    if not isinstance(v, str) or "@" not in v:
        return None if v is None else "***"
    user, dom = v.split("@", 1)
    return f"{user[:1]}***@{dom}"


def mask_phone(v):
    """Masking nomor telepon: 4 karakter awal dan 2 karakter akhir terlihat, sisanya '*'.

    None -> None; nilai bukan string atau panjang < 6 -> '***'.
    """
    if not isinstance(v, str) or len(v) < 6:
        return None if v is None else "***"
    return v[:4] + "*" * (len(v) - 6) + v[-2:]


def mask_name(v):
    """Masking nama per kata: huruf pertama tiap kata terlihat, sisanya '*' (mis. 'Budi Santoso' -> 'B*** S******').

    Nilai bukan string atau string kosong dikembalikan apa adanya.
    """
    if not isinstance(v, str) or not v:
        return v
    return " ".join(p[:1] + "*" * (len(p) - 1) for p in v.split())


def mask_id(v):
    """Masking identifier: hanya 4 karakter terakhir yang terlihat, sisanya '*'. None -> None."""
    if v is None:
        return None
    s = str(v)
    return "*" * max(len(s) - 4, 0) + s[-4:]
