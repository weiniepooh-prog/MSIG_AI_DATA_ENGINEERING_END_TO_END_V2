"""Operational simulator: writes NEW synthetic activity into the `source` schema only.

Used by incremental-load demos, end-to-end scenarios and the Streamlit "operations" page.
Every business write also inserts a row into source.outbox_events IN THE SAME TRANSACTION
(transactional outbox pattern) so the optional streaming demo can publish events without dual writes.
Injections (training scenarios): dq_failure, volume_spike, missing_batch, duplicate_surge, late_batch.
"""
from __future__ import annotations

import json
import uuid
from datetime import date, timedelta

import numpy as np
import pandas as pd
from sqlalchemy import text

from .db import get_engine
from .synthetic import CLAIM_MIX, DIAG, GEO

AMOUNT_MEDIAN = {"OUTPATIENT": 0.9e6, "HOSPITALIZATION": 9e6, "SURGERY": 28e6, "ACCIDENT": 6e6}


def _outbox(conn, aggregate_type: str, aggregate_id: int, event_type: str, payload: dict) -> None:
    """Catat satu event ke source.outbox_events memakai `conn` yang sama dengan tulisan bisnisnya.

    Karena satu transaksi, event dan perubahan data selalu commit/rollback bersama (transactional outbox).
    `payload` diserialisasi ke JSONB; event_id berupa UUID acak.
    """
    conn.execute(text("""INSERT INTO source.outbox_events (event_id, aggregate_type, aggregate_id, event_type,
                         schema_version, payload) VALUES (:e, :a, :i, :t, 1, CAST(:p AS JSONB))"""),
                 {"e": str(uuid.uuid4()), "a": aggregate_type, "i": int(aggregate_id), "t": event_type,
                  "p": json.dumps(payload, default=str)})


def _next_id(conn, table: str, pk: str) -> int:
    """Ambil primary key berikutnya untuk `source.<table>` sebagai max(pk) + 1 (tabel source tidak memakai sequence)."""
    return int(conn.execute(text(f"SELECT COALESCE(max({pk}), 0) + 1 FROM source.{table}")).scalar())


def advance_clock(conn) -> date:
    """Advance the simulation clock by one business day (initialized to the day after the latest source change).

    Baris source.simulation_clock dikunci (FOR UPDATE) agar dua simulasi paralel tidak memakai hari yang sama.
    Bila source.claims kosong, tanggal awal jatuh ke 2026-07-01. Returns: business_date baru.
    """
    cur = conn.execute(text("SELECT business_date FROM source.simulation_clock WHERE clock_id = 1 FOR UPDATE")).scalar()
    if cur is None:
        last = conn.execute(text("SELECT max((updated_at AT TIME ZONE 'Asia/Jakarta')::date) FROM source.claims")).scalar()
        nxt = (last or date(2026, 6, 30)) + timedelta(days=1)
        conn.execute(text("INSERT INTO source.simulation_clock (clock_id, business_date) VALUES (1, :d)"), {"d": nxt})
    else:
        nxt = cur + timedelta(days=1)
        conn.execute(text("UPDATE source.simulation_clock SET business_date = :d, updated_at = now()"), {"d": nxt})
    return nxt


def current_clock(conn) -> date:
    """Kembalikan business_date simulasi saat ini tanpa memajukannya.

    Bila jam simulasi belum pernah diinisialisasi, advance_clock dipanggil untuk membuatnya.
    """
    cur = conn.execute(text("SELECT business_date FROM source.simulation_clock WHERE clock_id = 1")).scalar()
    return cur or advance_clock(conn)


def _sim_ts(conn, bdate: date, rng) -> str:
    """Timestamp inside the simulated business day (Asia/Jakarta business hours).

    Jam acak 08:00–20:00 berformat string dengan offset +07. Parameter `conn` tidak dipakai.
    """
    secs = int(rng.integers(8 * 3600, 20 * 3600))
    return f"{bdate} {secs // 3600:02d}:{secs % 3600 // 60:02d}:{secs % 60:02d}+07"


def _claim_amount(rng, ctype: str, sum_assured: float) -> float:
    """Bangkitkan nilai klaim sintetis sesuai claim_type.

    Tipe di AMOUNT_MEDIAN: lognormal di sekitar median; CRITICAL_ILLNESS: 50–100% sum_assured; DEATH: sebesar
    sum_assured; tipe lain: 25–50% sum_assured. Dibatasi maksimal 105% sum_assured dan dibulatkan ke ribuan.
    """
    if ctype in AMOUNT_MEDIAN:
        amt = np.exp(np.log(AMOUNT_MEDIAN[ctype]) + rng.normal(0, 0.6))
    elif ctype == "CRITICAL_ILLNESS":
        amt = sum_assured * rng.uniform(0.5, 1.0)
    elif ctype == "DEATH":
        amt = sum_assured
    else:
        amt = sum_assured * rng.uniform(0.25, 0.5)
    return float(round(min(amt, sum_assured * 1.05), -3))


def simulate_batch(n_claims: int | None = None, inject: str | None = None, seed: int | None = None,
                   business_date: date | None = None) -> dict:
    """Create one business day of activity: new claims, lifecycle updates, premium payments.

    Semua tulisan ke schema `source` (+ outbox) terjadi dalam SATU transaksi. Langkahnya:
    1. klaim baru (default Poisson(35)) untuk polis ACTIVE acak;
    2. memajukan maks. 40 klaim terbuka: SUBMITTED → UNDER_ASSESSMENT → APPROVED/REJECTED → SETTLED;
    3. membayar maks. 30 jadwal premi PENDING/OVERDUE yang sudah jatuh tempo.
    `inject` memicu skenario pelatihan (lihat docstring modul). `business_date` diisi → jam simulasi tidak maju.
    """
    rng = np.random.default_rng(seed)
    with get_engine().begin() as conn:
        bdate = business_date or advance_clock(conn)
        pol = pd.read_sql(text("""SELECT p.policy_id, p.sum_assured::float AS sum_assured, pr.product_line
                                  FROM source.policies p JOIN source.products pr ON pr.product_code = p.product_code
                                  WHERE p.policy_status = 'ACTIVE' AND p.sum_assured > 0"""), conn)
        base = n_claims if n_claims is not None else int(rng.poisson(35))
        if inject == "volume_spike":
            base *= 4
        if inject == "missing_batch":
            base = 0
        cid = _next_id(conn, "claims", "claim_id")
        claims, events = [], 0
        cities = [c for g in GEO for c in g[2]]
        for i in range(base):
            p = pol.iloc[int(rng.integers(0, len(pol)))]
            mix = CLAIM_MIX[p["product_line"]]
            ctype = rng.choice(list(mix), p=np.array(list(mix.values())) / sum(mix.values()))
            late = inject == "late_batch" or rng.random() < 0.04
            sub = bdate - timedelta(days=int(rng.integers(8, 30))) if late else bdate
            amount = _claim_amount(rng, ctype, p["sum_assured"])
            status = "SUBMITTED"
            if inject == "dq_failure" and rng.random() < 0.35:   # systemic upstream defect
                amount = -abs(amount)
                status = "RECEIVED"
            city = cities[int(rng.integers(0, len(cities)))]
            claims.append({"claim_id": cid + i, "claim_number": f"CLM-{sub:%Y%m%d}-{cid + i:06d}",
                           "policy_id": int(p["policy_id"]), "claim_type": ctype,
                           "incident_date": sub - timedelta(days=int(rng.integers(0, 10))), "submission_date": sub,
                           "claimed_amount": amount, "diagnosis_code": DIAG[ctype][int(rng.integers(0, len(DIAG[ctype])))],
                           "hospital_name": f"Synthetic Hospital {city} 01", "hospital_city": city, "claim_status": status})
        if inject == "duplicate_surge" and claims:
            k = max(1, len(claims) // 5)
            for j, c in enumerate(claims[:k]):
                claims.append({**c, "claim_id": cid + len(claims) + j})
        for c in claims:
            conn.execute(text("""INSERT INTO source.claims (claim_id, claim_number, policy_id, claim_type, incident_date,
                    submission_date, claimed_amount, diagnosis_code, hospital_name, hospital_city, claim_status,
                    created_at, updated_at) VALUES (:claim_id, :claim_number, :policy_id, :claim_type, :incident_date,
                    :submission_date, :claimed_amount, :diagnosis_code, :hospital_name, :hospital_city, :claim_status,
                    :ts, :ts)"""), {**c, "ts": _sim_ts(conn, bdate, rng)})
            _outbox(conn, "claim", c["claim_id"], "ClaimSubmitted",
                    {k: c[k] for k in ("claim_id", "claim_number", "policy_id", "claim_type", "submission_date",
                                       "claimed_amount", "claim_status")})
            events += 1
        # lifecycle progression of existing open claims
        open_ = pd.read_sql(text("""SELECT claim_id, claimed_amount::float AS amt, claim_status FROM source.claims
                                    WHERE claim_status IN ('SUBMITTED','UNDER_ASSESSMENT','APPROVED')
                                      AND claimed_amount > 0 AND claim_id < :c ORDER BY random() LIMIT 40"""),
                            conn, params={"c": cid})
        aid, sid = _next_id(conn, "claim_assessments", "assessment_id"), _next_id(conn, "claim_settlements", "settlement_id")
        updates = 0
        for _, r in open_.iterrows():
            if r["claim_status"] == "SUBMITTED":
                new = "UNDER_ASSESSMENT"
            elif r["claim_status"] == "UNDER_ASSESSMENT":
                new = "REJECTED" if rng.random() < 0.12 else "APPROVED"
                conn.execute(text("""INSERT INTO source.claim_assessments VALUES (:a, :c, 'ASR-001', :d, :amt, :dec, :why,
                                     :ts, :ts)"""),
                             {"ts": _sim_ts(conn, bdate, rng), "a": aid, "c": int(r["claim_id"]), "d": bdate, "amt": 0 if new == "REJECTED" else round(r["amt"] * 0.9, -3),
                              "dec": new, "why": "NOT_COVERED" if new == "REJECTED" else "COVERED"})
                aid += 1
            else:
                new = "SETTLED"
                assessed = conn.execute(text("SELECT assessed_amount FROM source.claim_assessments WHERE claim_id = :c "
                                             "ORDER BY assessment_id DESC LIMIT 1"), {"c": int(r["claim_id"])}).scalar()
                conn.execute(text("""INSERT INTO source.claim_settlements VALUES (:s, :c, :d, :amt, 'BANK_TRANSFER',
                                     :acct, :ts, :ts)"""),
                             {"ts": _sim_ts(conn, bdate, rng), "s": sid, "c": int(r["claim_id"]), "d": bdate, "amt": assessed or 0,
                              "acct": f"{rng.integers(10**9, 10**10)}01"})
                sid += 1
            conn.execute(text("UPDATE source.claims SET claim_status = :s, updated_at = :ts WHERE claim_id = :c"),
                         {"s": new, "c": int(r["claim_id"]), "ts": _sim_ts(conn, bdate, rng)})
            _outbox(conn, "claim", int(r["claim_id"]), "ClaimStatusChanged", {"claim_id": int(r["claim_id"]),
                                                                              "from": r["claim_status"], "to": new})
            updates += 1
        # premium payments for due, unpaid schedules
        due = pd.read_sql(text("""SELECT schedule_id, policy_id, due_amount::float AS due_amount FROM source.premium_schedules
                                  WHERE schedule_status IN ('PENDING','OVERDUE') AND due_date <= :d
                                  ORDER BY due_date LIMIT 30"""), conn, params={"d": bdate})
        pid = _next_id(conn, "premium_payments", "payment_id")
        for j, r in due.iterrows():
            conn.execute(text("""INSERT INTO source.premium_payments VALUES (:p, :s, :pol, :d, :amt, 'VIRTUAL_ACCOUNT',
                                 'SUCCESS', :ref, :ts, :ts)"""),
                         {"ts": _sim_ts(conn, bdate, rng), "p": pid + j, "s": int(r["schedule_id"]), "pol": int(r["policy_id"]), "d": bdate,
                          "amt": r["due_amount"], "ref": f"PAYSIM{uuid.uuid4().hex[:16].upper()}"})
            conn.execute(text("UPDATE source.premium_schedules SET schedule_status = 'PAID', updated_at = :ts "
                              "WHERE schedule_id = :s"), {"s": int(r["schedule_id"]), "ts": _sim_ts(conn, bdate, rng)})
            _outbox(conn, "premium_payment", pid + j, "PremiumPaid", {"schedule_id": int(r["schedule_id"]),
                                                                      "amount": r["due_amount"]})
    return {"business_date": str(bdate), "inject": inject, "new_claims": len(claims), "claim_updates": updates,
            "new_payments": len(due), "outbox_events": events + updates + len(due)}


# ----------------------------------------------------------------------- single operations (Streamlit)
def register_customer(full_name: str, gender: str, date_of_birth: date, city: str, province: str, region: str,
                      email: str | None = None, phone: str | None = None) -> int:
    """Daftarkan satu nasabah baru ke source.customers (aksi tunggal dari halaman Streamlit).

    Kolom yang tidak diisi form (alamat, occupation, income_band, marital_status) memakai nilai default sintetis;
    national_id dibuat acak. Event CustomerRegistered ditulis ke outbox di transaksi yang sama.
    Returns: customer_id baru.
    """
    with get_engine().begin() as conn:
        bd = current_clock(conn)
        ts = _sim_ts(conn, bd, np.random.default_rng())
        cid = _next_id(conn, "customers", "customer_id")
        conn.execute(text("""INSERT INTO source.customers (customer_id, customer_code, full_name, national_id, date_of_birth,
              gender, email, phone_number, address_line, city, province, region, occupation, income_band, marital_status,
              registration_date, created_at, updated_at) VALUES (:id, :code, :n, :nid, :dob, :g, :e, :p, 'Jl. Sintetis 1',
              :city, :prov, :reg, 'EMPLOYEE', '5-10M', 'SINGLE', :bd, :ts, :ts)"""),
            {"ts": ts, "bd": bd, "id": cid, "code": f"CUS-{cid:08d}", "n": full_name, "nid": f"31{uuid.uuid4().int % 10**14:014d}",
             "dob": date_of_birth, "g": gender, "e": email, "p": phone, "city": city, "prov": province, "reg": region})
        _outbox(conn, "customer", cid, "CustomerRegistered", {"customer_id": cid, "city": city})
    return cid


def issue_policy(customer_id: int, product_code: str, sum_assured: float, frequency: str = "MONTHLY") -> int:
    """Terbitkan polis baru (tenor 5 tahun, status ACTIVE) untuk nasabah, lalu tulis event PolicyIssued ke outbox.

    Premi = sum_assured × premium_rate produk (dibulatkan ke ribuan). ValueError bila product_code tidak dikenal.
    Returns: policy_id baru.
    """
    with get_engine().begin() as conn:
        bd = current_clock(conn)
        ts = _sim_ts(conn, bd, np.random.default_rng())
        pid = _next_id(conn, "policies", "policy_id")
        rate = conn.execute(text("SELECT premium_rate FROM source.products WHERE product_code = :c"), {"c": product_code}).scalar()
        if rate is None:
            raise ValueError("Unknown product code")
        prem = round(float(sum_assured) * float(rate), -3)
        conn.execute(text("""INSERT INTO source.policies VALUES (:id, :num, :c, :prod, 1, :bd, :bd,
              :bd, (CAST(:bd AS date) + interval '5 years')::date, :sa, :prem, :f, 'ACTIVE', :ts, :ts)"""),
            {"ts": ts, "bd": bd, "id": pid, "num": f"POL-{bd.year}-{pid:08d}", "c": customer_id, "prod": product_code,
             "sa": sum_assured, "prem": prem, "f": frequency})
        _outbox(conn, "policy", pid, "PolicyIssued", {"policy_id": pid, "product_code": product_code})
    return pid


def submit_claim(policy_id: int, claim_type: str, claimed_amount: float) -> int:
    """Ajukan satu klaim baru berstatus SUBMITTED ke source.claims, lalu tulis event ClaimSubmitted ke outbox.

    incident_date dan submission_date = business_date simulasi; diagnosis_code diambil dari DIAG sesuai
    claim_type (default "R69"). Returns: claim_id baru.
    """
    with get_engine().begin() as conn:
        bd = current_clock(conn)
        ts = _sim_ts(conn, bd, np.random.default_rng())
        cid = _next_id(conn, "claims", "claim_id")
        today = bd
        conn.execute(text("""INSERT INTO source.claims VALUES (:id, :num, :p, :t, :d, :d, :amt, :dx, 'Synthetic Hospital',
              'Jakarta Selatan', 'SUBMITTED', :ts, :ts)"""),
            {"ts": ts, "bd": bd, "id": cid, "num": f"CLM-{today:%Y%m%d}-{cid:06d}", "p": policy_id, "t": claim_type, "d": today,
             "amt": claimed_amount, "dx": DIAG.get(claim_type, ["R69"])[0]})
        _outbox(conn, "claim", cid, "ClaimSubmitted", {"claim_id": cid, "policy_id": policy_id, "claimed_amount": claimed_amount})
    return cid


def record_payment(schedule_id: int, amount: float) -> int:
    """Catat pembayaran premi untuk satu jadwal: insert source.premium_payments dan tandai jadwal PAID.

    policy_id diambil dari source.premium_schedules; event PremiumPaid ditulis ke outbox. Returns: payment_id baru.
    """
    with get_engine().begin() as conn:
        bd = current_clock(conn)
        ts = _sim_ts(conn, bd, np.random.default_rng())
        pid = _next_id(conn, "premium_payments", "payment_id")
        pol = conn.execute(text("SELECT policy_id FROM source.premium_schedules WHERE schedule_id = :s"), {"s": schedule_id}).scalar()
        conn.execute(text("""INSERT INTO source.premium_payments VALUES (:id, :s, :p, :bd, :amt, 'E_WALLET',
              'SUCCESS', :ref, :ts, :ts)"""),
            {"ts": ts, "bd": bd, "id": pid, "s": schedule_id, "p": pol, "amt": amount, "ref": f"PAYUI{uuid.uuid4().hex[:16].upper()}"})
        conn.execute(text("UPDATE source.premium_schedules SET schedule_status='PAID', updated_at=:ts WHERE schedule_id=:s"),
                     {"s": schedule_id, "ts": ts})
        _outbox(conn, "premium_payment", pid, "PremiumPaid", {"payment_id": pid, "schedule_id": schedule_id})
    return pid
