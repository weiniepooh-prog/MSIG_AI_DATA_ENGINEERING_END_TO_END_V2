"""event_contract.py — Event envelope contract (JSON Schema) + validation.

Objective : One envelope for every event on topic insurance.claims.events (local log or Kafka).
Context   : M1 batch vs streaming. Consumers validate BEFORE writing; invalid events go to a DLQ.
Input     : dict events.   Output: (is_valid, errors).
Logic     : Draft 2020-12 JSON Schema via `jsonschema` (already installed with Great Expectations).
            schema_version 1 and 2 are accepted (v2 adds optional `correlation_id` + `source.trace`;
            backward compatible: v1 consumers ignore unknown fields).
Errors    : never raises on bad input — returns error list.
Command   : python 04_Data_Engineering_Fundamentals/streaming/event_contract.py   (prints the schema)
"""
from __future__ import annotations

import json
import uuid
from datetime import datetime, timezone

from jsonschema import Draft202012Validator

TOPIC = "insurance.claims.events"
SUPPORTED_VERSIONS = (1, 2)

ENVELOPE_SCHEMA = {
    "$schema": "https://json-schema.org/draft/2020-12/schema",
    "title": "InsuranceEventEnvelope",
    "type": "object",
    "required": ["event_id", "event_type", "event_timestamp", "aggregate_type", "aggregate_id",
                 "schema_version", "payload", "source"],
    "properties": {
        "event_id": {"type": "string", "format": "uuid",
                     "pattern": "^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}$"},
        "event_type": {"type": "string", "enum": ["ClaimSubmitted", "ClaimStatusChanged", "PremiumPaid",
                                                  "PolicyIssued", "CustomerRegistered"]},
        "event_timestamp": {"type": "string", "minLength": 20},
        "aggregate_type": {"type": "string", "enum": ["claim", "premium_payment", "policy", "customer"]},
        "aggregate_id": {"type": "integer", "minimum": 1},
        "schema_version": {"type": "integer", "enum": list(SUPPORTED_VERSIONS)},
        "payload": {"type": "object"},
        "correlation_id": {"type": "string"},
        "source": {"type": "object", "required": ["system"],
                   "properties": {"system": {"type": "string"}, "table": {"type": "string"},
                                  "trace": {"type": "string"}}},
    },
    "additionalProperties": True,
}
_VALIDATOR = Draft202012Validator(ENVELOPE_SCHEMA)


def validate_event(event) -> tuple[bool, list[str]]:
    """Validasi satu event terhadap envelope JSON Schema, plus cek event_timestamp format ISO-8601.

    Tidak pernah raise untuk input buruk: consumer memakai hasilnya untuk memutuskan insert atau DLQ.
    Returns:
        Tuple (is_valid, errors) — errors berisi pesan "<path>: <pesan>" per pelanggaran.
    """
    if not isinstance(event, dict):
        return False, ["event is not a JSON object"]
    errors = [f"{'/'.join(map(str, e.path)) or '<root>'}: {e.message}" for e in _VALIDATOR.iter_errors(event)]
    if not errors:
        try:
            datetime.fromisoformat(event["event_timestamp"])
        except ValueError:
            errors.append("event_timestamp: not ISO-8601")
    return (not errors), errors


def make_event(event_type: str, aggregate_type: str, aggregate_id: int, payload: dict, schema_version: int = 1,
               source_system: str = "synthetic_demo", event_id: str | None = None, ts: datetime | None = None) -> dict:
    """Buat dict event envelope yang valid (event_id UUID baru dan timestamp UTC sekarang bila tidak diberikan).

    schema_version 2 menambahkan correlation_id dan source.trace (field opsional, backward compatible).
    `event_id` dan `ts` bisa diisi agar event deterministik (mis. relay outbox memakai event_id dari tabel).
    """
    ev = {"event_id": event_id or str(uuid.uuid4()), "event_type": event_type,
          "event_timestamp": (ts or datetime.now(timezone.utc)).isoformat(),
          "aggregate_type": aggregate_type, "aggregate_id": int(aggregate_id), "schema_version": schema_version,
          "payload": payload, "source": {"system": source_system}}
    if schema_version == 2:
        ev["correlation_id"] = str(uuid.uuid4())
        ev["source"]["trace"] = "v2-trace"
    return ev


if __name__ == "__main__":
    print(json.dumps(ENVELOPE_SCHEMA, indent=2))
