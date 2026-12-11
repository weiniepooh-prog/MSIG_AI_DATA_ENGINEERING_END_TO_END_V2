"""Reproducible synthetic insurance data generator (customers → policies → premiums → claims).

Everything here is SYNTHETIC. Names, IDs, emails (example.* domains), hospitals and amounts are random.

Design
------
* Deterministic: numpy Generator seeded per dataset version (config.yaml).
* Vectorized: medium (~100k rows) generates in seconds; large (~1m+) in under a minute.
* Realistic behaviour: weekday + monthly seasonality, growing policy base, payer behaviour segments,
  claim lifecycle (submitted → assessed → approved/rejected → settled), late arrivals.
* Injected problems (documented in trainer_only/injected_issues.csv):
  missing values, duplicates, invalid formats/dates/amounts, orphan FKs, invalid statuses,
  wrong product codes, missing batches, late-arriving batches, volume spikes/drops,
  amount shifts, gradual drift. V3 adds schema drift.
* Trainer-only ground truth (anomaly days, issue list, true risk probabilities) is written to a
  separate folder and never loaded into the source schema or used as model input.
"""
from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from .config import CFG, PATHS
from .contracts import LOAD_ORDER, column_names

TZ = "Asia/Jakarta"

FIRST_NAMES = ["Adi", "Budi", "Citra", "Dewi", "Eka", "Fajar", "Gita", "Hadi", "Indah", "Joko", "Kartika",
               "Lestari", "Made", "Nanda", "Oki", "Putri", "Rizky", "Sari", "Teguh", "Utami", "Vina", "Wahyu",
               "Yudi", "Zahra", "Agus", "Bayu", "Dian", "Fitri", "Hendra", "Intan", "Kevin", "Lina", "Maya",
               "Nur", "Rina", "Siti", "Tono", "Wulan", "Yosef", "Ayu"]
LAST_NAMES = ["Santoso", "Wijaya", "Saputra", "Hidayat", "Pratama", "Kusuma", "Lestari", "Siregar",
              "Nasution", "Simanjuntak", "Gunawan", "Halim", "Setiawan", "Purnomo", "Rahman", "Sihombing",
              "Wibowo", "Utomo", "Nugroho", "Harahap", "Tanjung", "Putra", "Sari", "Hutapea", "Manurung"]
GEO = [  # province, region, cities
    ("DKI Jakarta", "JABODETABEK", ["Jakarta Selatan", "Jakarta Barat", "Jakarta Timur", "Jakarta Utara"]),
    ("Jawa Barat", "JAVA_WEST", ["Bandung", "Bekasi", "Bogor", "Depok", "Cirebon"]),
    ("Banten", "JABODETABEK", ["Tangerang", "Serang"]),
    ("Jawa Tengah", "JAVA_CENTRAL", ["Semarang", "Solo", "Magelang"]),
    ("DI Yogyakarta", "JAVA_CENTRAL", ["Yogyakarta", "Sleman"]),
    ("Jawa Timur", "JAVA_EAST", ["Surabaya", "Malang", "Sidoarjo", "Kediri"]),
    ("Sumatera Utara", "SUMATRA", ["Medan", "Pematangsiantar"]),
    ("Sumatera Selatan", "SUMATRA", ["Palembang"]),
    ("Riau", "SUMATRA", ["Pekanbaru"]),
    ("Bali", "BALI_NUSA", ["Denpasar", "Badung"]),
    ("Kalimantan Timur", "KALIMANTAN", ["Balikpapan", "Samarinda"]),
    ("Sulawesi Selatan", "SULAWESI", ["Makassar"]),
]
PRODUCTS = [  # code, name, line, coverage, min SA, max SA, premium rate, waiting days, term years
    ("TL-10", "Synthetic Term Life 10", "LIFE", "Death benefit 10y", 100e6, 2e9, 0.0045, 0, 10),
    ("TL-20", "Synthetic Term Life 20", "LIFE", "Death benefit 20y", 100e6, 3e9, 0.0060, 0, 20),
    ("WL-01", "Synthetic Whole Life", "LIFE", "Whole life", 200e6, 5e9, 0.0150, 0, 60),
    ("HS-SILVER", "Synthetic Health Silver", "HEALTH", "Hospital & surgical", 50e6, 300e6, 0.0300, 30, 5),
    ("HS-GOLD", "Synthetic Health Gold", "HEALTH", "Hospital & surgical", 200e6, 1e9, 0.0220, 30, 5),
    ("HS-PLAT", "Synthetic Health Platinum", "HEALTH", "Hospital, surgical & outpatient", 500e6, 3e9, 0.0180, 30, 5),
    ("CI-STD", "Synthetic Critical Illness", "CRITICAL_ILLNESS", "49 critical illnesses", 100e6, 2e9, 0.0080, 90, 10),
    ("CI-PLUS", "Synthetic Critical Illness Plus", "CRITICAL_ILLNESS", "Early + late stage CI", 200e6, 3e9, 0.0100, 90, 10),
    ("PA-BASIC", "Synthetic Personal Accident", "ACCIDENT", "Accident death & disability", 50e6, 500e6, 0.0030, 0, 5),
    ("PA-PRO", "Synthetic Personal Accident Pro", "ACCIDENT", "Accident + medical", 100e6, 1e9, 0.0040, 0, 5),
    ("UL-INV", "Synthetic Unit Link", "UNIT_LINK", "Investment-linked life", 200e6, 5e9, 0.0200, 0, 40),
    ("EDU-01", "Synthetic Education Plan", "EDUCATION", "Education fund + life", 100e6, 1e9, 0.0350, 0, 18),
]
CLAIM_MIX = {
    "HEALTH": {"HOSPITALIZATION": 0.5, "OUTPATIENT": 0.35, "SURGERY": 0.15},
    "LIFE": {"DEATH": 0.4, "DISABILITY": 0.2, "HOSPITALIZATION": 0.4},
    "CRITICAL_ILLNESS": {"CRITICAL_ILLNESS": 1.0},
    "ACCIDENT": {"ACCIDENT": 0.7, "DISABILITY": 0.2, "DEATH": 0.1},
    "UNIT_LINK": {"HOSPITALIZATION": 0.6, "DEATH": 0.2, "CRITICAL_ILLNESS": 0.2},
    "EDUCATION": {"DEATH": 0.5, "DISABILITY": 0.5},
}
CLAIM_PROPENSITY = {"HEALTH": 5.0, "ACCIDENT": 1.5, "CRITICAL_ILLNESS": 1.0, "LIFE": 0.4,
                    "UNIT_LINK": 0.8, "EDUCATION": 0.3}
DIAG = {"HOSPITALIZATION": ["A09", "J18", "A91", "K35"], "OUTPATIENT": ["J06", "K29", "M54", "L30"],
        "SURGERY": ["K80", "K35", "S72", "H25"], "CRITICAL_ILLNESS": ["C50", "I21", "I63", "N18"],
        "DEATH": ["I21", "C34", "V89"], "ACCIDENT": ["S06", "S82", "T14"], "DISABILITY": ["S14", "G82"]}
FREQ_MONTHS = {"MONTHLY": 1, "QUARTERLY": 3, "SEMI_ANNUAL": 6, "ANNUAL": 12}


@dataclass
class Profile:
    """Behavioural profile that distinguishes V1 / V2 / V3 while keeping the schema compatible.

    Profil perilaku per versi dataset: bobot produk, musiman (bulan/hari), tren volume, komposisi payer,
    tingkat late arrival/duplikat/orphan, serta daftar anomali, drift, dan late batch yang disuntikkan.
    Skema tabel tetap sama; yang berbeda hanya distribusi dan jadwal anomalinya.
    """
    product_weights: list[float]
    region_shift: dict[str, float]
    month_factor: list[float]
    weekday_factor: list[float]
    trend_end: float
    payer_mix: tuple[float, float, float]  # good, average, poor
    late_arrival_rate: float
    dup_rate: float
    orphan_rate: float
    anomalies: list[tuple[str, str, float]] = field(default_factory=list)  # (date, type, factor)
    drift_start: str | None = None
    drift_max: float = 0.0
    late_batches: list[tuple[str, int]] = field(default_factory=list)  # (date, days late)


PROFILES = {
    "v1": Profile(
        product_weights=[8, 6, 4, 10, 9, 5, 6, 4, 7, 5, 8, 4],
        region_shift={},
        month_factor=[1.15, 1.0, 0.95, 1.1, 0.95, 0.9, 0.95, 1.0, 1.0, 1.05, 1.1, 1.2],
        weekday_factor=[1.15, 1.1, 1.05, 1.0, 1.05, 0.6, 0.45],
        trend_end=1.25, payer_mix=(0.62, 0.28, 0.10),
        late_arrival_rate=0.03, dup_rate=0.008, orphan_rate=0.004,
        anomalies=[("2025-03-17", "volume_spike", 3.0), ("2025-08-11", "volume_spike", 3.0),
                   ("2025-11-24", "volume_spike", 2.8), ("2026-03-23", "volume_spike", 3.0),
                   ("2026-05-12", "volume_spike", 3.2),
                   ("2025-05-06", "volume_drop", 0.25), ("2025-10-14", "volume_drop", 0.2),
                   ("2026-04-08", "volume_drop", 0.25),
                   ("2025-07-02", "missing_batch", 0.0), ("2026-04-21", "missing_batch", 0.0),
                   ("2025-09-09", "amount_shift", 3.5), ("2026-03-10", "amount_shift", 3.5),
                   ("2026-06-03", "amount_shift", 3.0),
                   ("2025-12-03", "duplicate_surge", 0.15), ("2026-05-26", "duplicate_surge", 0.18)],
        drift_start="2026-05-01", drift_max=0.6,
        late_batches=[("2026-02-17", 4)],
    ),
    "v2": Profile(  # capstone: health-heavy, Sumatra-heavy, Q3 seasonal peak, different anomaly mix
        product_weights=[4, 3, 2, 14, 12, 7, 5, 3, 9, 7, 4, 2],
        region_shift={"SUMATRA": 3.0, "KALIMANTAN": 1.8},
        month_factor=[0.9, 0.85, 0.9, 1.0, 1.05, 1.1, 1.25, 1.3, 1.2, 1.0, 0.95, 1.05],
        weekday_factor=[1.2, 1.1, 1.0, 1.0, 1.1, 0.5, 0.35],
        trend_end=1.1, payer_mix=(0.5, 0.33, 0.17),
        late_arrival_rate=0.06, dup_rate=0.012, orphan_rate=0.008,
        anomalies=[("2025-02-10", "volume_spike", 2.4), ("2025-06-23", "volume_spike", 2.5),
                   ("2026-02-02", "volume_spike", 2.6), ("2026-05-19", "volume_spike", 2.4),
                   ("2025-04-15", "volume_drop", 0.3), ("2025-09-30", "volume_drop", 0.3),
                   ("2026-01-13", "volume_drop", 0.25), ("2026-06-09", "volume_drop", 0.3),
                   ("2025-08-05", "missing_batch", 0.0), ("2026-03-17", "missing_batch", 0.0),
                   ("2026-06-16", "missing_batch", 0.0),
                   ("2025-11-11", "amount_shift", 2.8), ("2026-04-14", "amount_shift", 3.0),
                   ("2025-07-22", "duplicate_surge", 0.2), ("2026-03-31", "duplicate_surge", 0.2)],
        drift_start="2026-04-15", drift_max=0.45,
        late_batches=[("2025-12-22", 3), ("2026-05-05", 5)],
    ),
}
PROFILES["v3"] = PROFILES["v1"]  # V3 = V1 behaviour + controlled schema drift / new scenario


def _rng_choice(rng, items, n, p=None):
    """Ambil `n` sampel acak (dengan pengembalian) dari `items` memakai generator `rng`.

    Bobot `p` boleh berupa angka relatif (tidak harus berjumlah 1); akan dinormalisasi otomatis.
    Returns: numpy array bertipe object berisi item terpilih.
    """
    p = None if p is None else np.asarray(p, float) / np.sum(p)
    return np.asarray(items, dtype=object)[rng.choice(len(items), size=n, p=p)]


def _ts(dates: pd.Series | pd.DatetimeIndex, rng, n, start_hour=8, end_hour=20) -> pd.Series:
    """Ubah tanggal menjadi timestamp ber-timezone Asia/Jakarta dengan jam acak.

    Setiap tanggal ditambah detik acak antara `start_hour` dan `end_hour` (default jam kerja 08–20),
    dipakai untuk kolom `created_at`/`updated_at`. Hasilnya Series dengan index baru (0..n-1).
    """
    secs = rng.integers(start_hour * 3600, end_hour * 3600, size=n)
    out = pd.to_datetime(pd.Series(dates).values) + pd.to_timedelta(secs, unit="s")
    return pd.Series(out).dt.tz_localize(TZ)


def _months_to_dates(month_idx: np.ndarray, day: np.ndarray) -> pd.Series:
    """Konversi indeks bulan absolut (`tahun * 12 + bulan - 1`) dan nomor hari menjadi Series tanggal.

    Dipakai untuk menghitung jatuh tempo cicilan premi secara vektor (tanpa loop per polis).
    """
    return pd.to_datetime(pd.DataFrame({"year": month_idx // 12, "month": month_idx % 12 + 1, "day": day}))


class Generator:
    """Generator dataset asuransi sintetis untuk satu kombinasi versi (v1/v2/v3) dan ukuran (small/medium/large).

    Urutan pemakaian: `run()` membangun semua tabel di memori (`self.tables`), lalu `write()` menyimpannya
    sebagai CSV beserta manifest. Ground truth khusus trainer dikumpulkan di `self.truth` dan ditulis ke
    folder `trainer_only` — hanya untuk evaluasi, tidak pernah untuk training atau di-load ke schema source.
    """

    def __init__(self, version: str = "v1", size: str = "medium"):
        """Siapkan seed, ukuran, jendela histori, dan profil dari `config.yaml` untuk versi/ukuran terpilih.

        Seed tetap per versi membuat hasil generate reproducible (data sama setiap kali dijalankan).
        """
        self.version, self.size = version, size
        self.seed = CFG["dataset"]["versions"][version]["seed"]
        self.rng = np.random.default_rng(self.seed)
        self.sizes = CFG["dataset"]["sizes"][size]
        self.h_start = pd.Timestamp(CFG["dataset"]["history_start"])
        self.h_end = pd.Timestamp(CFG["dataset"]["history_end"])
        self.profile = PROFILES[version]
        self.issues: list[dict] = []
        self.tables: dict[str, pd.DataFrame] = {}
        self.truth: dict[str, pd.DataFrame] = {}

    # ------------------------------------------------------------------ master data
    def agents(self):
        """Buat tabel `agents`: kode agen, nama, region/kota cabang, channel, tanggal rekrut, dan status.

        Hire date jatuh 30–3650 hari sebelum awal histori. Hasil disimpan di `self.tables["agents"]`.
        """
        n, r = self.sizes["agents"], self.rng
        # setiap provinsi diulang sebanyak jumlah kotanya, sehingga provinsi dengan banyak kota lebih sering terpilih
        geo = [g for g in GEO for _ in g[2]]
        gi = r.integers(0, len(geo), n)
        hire = self.h_start - pd.to_timedelta(r.integers(30, 3650, n), unit="D")
        df = pd.DataFrame({
            "agent_id": np.arange(1, n + 1),
            "agent_code": [f"AGT-{i:05d}" for i in range(1, n + 1)],
            "agent_name": [f"{a} {b}" for a, b in zip(_rng_choice(r, FIRST_NAMES, n), _rng_choice(r, LAST_NAMES, n))],
            "region": [geo[i][1] for i in gi],
            "branch_city": [geo[i][2][r.integers(0, len(geo[i][2]))] for i in gi],
            "channel": _rng_choice(r, ["AGENCY", "BANCASSURANCE", "DIGITAL"], n, [0.6, 0.3, 0.1]),
            "hire_date": hire.date,
            "agent_status": _rng_choice(r, ["ACTIVE", "INACTIVE"], n, [0.9, 0.1]),
        })
        df["created_at"] = _ts(hire, r, n)
        df["updated_at"] = df["created_at"]
        self.tables["agents"] = df

    def products(self):
        """Buat tabel `products` dari katalog statis `PRODUCTS` (12 produk, semua berstatus ACTIVE).

        Tidak memakai angka acak. Kolom term (tahun) tidak masuk tabel; hanya dipakai saat membuat polis.
        """
        rows = []
        for i, (code, name, line, cov, mn, mx, rate, wait, _term) in enumerate(PRODUCTS, 1):
            rows.append(dict(product_id=i, product_code=code, product_name=name, product_line=line,
                             coverage_type=cov, min_sum_assured=mn, max_sum_assured=mx, premium_rate=rate,
                             waiting_period_days=wait, product_status="ACTIVE"))
        df = pd.DataFrame(rows)
        df["created_at"] = pd.Timestamp("2020-01-01 09:00", tz=TZ)
        df["updated_at"] = df["created_at"]
        self.tables["products"] = df

    def customers(self):
        """Buat tabel `customers` berisi data pribadi sintetis (nama, NIK, email example.com, telepon, alamat, dsb.).

        Sebaran provinsi dibobot jumlah kota × `region_shift` profil (DKI Jakarta ×3). Usia 20–65 tahun saat
        registrasi. Efek samping: menyimpan `self.payer_type` (0 = good, 1 = average, 2 = poor) per customer —
        atribut tersembunyi yang tidak ditulis ke tabel, tapi memengaruhi pembayaran premi dan label risiko klaim.
        """
        n, r = self.sizes["customers"], self.rng
        weights = np.array([len(g[2]) * self.profile.region_shift.get(g[1], 1.0) * (3 if g[0] == "DKI Jakarta" else 1)
                            for g in GEO], float)
        gi = r.choice(len(GEO), size=n, p=weights / weights.sum())
        first, last = _rng_choice(r, FIRST_NAMES, n), _rng_choice(r, LAST_NAMES, n)
        reg = pd.Timestamp("2019-01-01") + pd.to_timedelta(
            r.integers(0, (self.h_end - pd.Timestamp("2019-01-01")).days - 20, n), unit="D")
        age = r.integers(20, 66, n)
        dob = reg - pd.to_timedelta(age * 365 + r.integers(0, 365, n), unit="D")
        df = pd.DataFrame({
            "customer_id": np.arange(1, n + 1),
            "customer_code": [f"CUS-{i:08d}" for i in range(1, n + 1)],
            "full_name": [f"{a} {b}" for a, b in zip(first, last)],
            "national_id": [f"{3100 + int(gi[i]) * 7:04d}{r.integers(10**11, 10**12):012d}" for i in range(n)],
            "date_of_birth": dob.date,
            "gender": _rng_choice(r, ["M", "F"], n),
            "email": [f"{a.lower()}.{b.lower()}{i}@example.com" for i, (a, b) in enumerate(zip(first, last), 1)],
            "phone_number": [f"08{r.integers(11, 99)}{r.integers(10**7, 10**8)}" for _ in range(n)],
            "address_line": [f"Jl. Sintetis No. {r.integers(1, 300)}" for _ in range(n)],
            "city": [GEO[g][2][r.integers(0, len(GEO[g][2]))] for g in gi],
            "province": [GEO[g][0] for g in gi],
            "region": [GEO[g][1] for g in gi],
            "occupation": _rng_choice(r, ["EMPLOYEE", "ENTREPRENEUR", "CIVIL_SERVANT", "PROFESSIONAL",
                                          "STUDENT", "HOUSEWIFE", "RETIRED"], n, [35, 20, 12, 15, 5, 8, 5]),
            "income_band": _rng_choice(r, ["<5M", "5-10M", "10-25M", "25-50M", ">50M"], n, [20, 35, 28, 12, 5]),
            "marital_status": _rng_choice(r, ["SINGLE", "MARRIED", "DIVORCED", "WIDOWED"], n, [30, 60, 6, 4]),
            "registration_date": reg.date,
        })
        df["created_at"] = _ts(reg, r, n)
        df["updated_at"] = df["created_at"]
        self.payer_type = r.choice(3, size=n, p=self.profile.payer_mix)  # 0 good, 1 avg, 2 poor (hidden)
        self.tables["customers"] = df

    def policies(self):
        """Buat tabel `policies`: tiap polis terhubung ke customer, produk, dan agen acak.

        Issue date tidak pernah sebelum tanggal registrasi customer; end date = start date + term produk.
        Sum assured diambil log-uniform di rentang min–max produk; premi tahunan = sum assured × premium rate
        × faktor acak 0.85–1.3. Semua polis awalnya ACTIVE (status diperbarui di `premiums()`).
        Efek samping: menyimpan `self._policy_line` dan `self._policy_payer` (per polis) untuk dipakai
        `premiums()` dan `claims()`.
        """
        n, r = self.sizes["policies"], self.rng
        cust = self.tables["customers"]
        prod = self.tables["products"]
        pw = np.array(self.profile.product_weights, float)
        pidx = r.choice(len(PRODUCTS), size=n, p=pw / pw.sum())
        cidx = r.integers(0, len(cust), n)
        # 55% legacy book issued before history window, 45% new business within window
        old = r.random(n) < 0.55
        legacy_span = (self.h_start - pd.Timestamp("2021-01-01")).days
        new_span = (self.h_end - self.h_start).days - 15
        offs = np.where(old, r.integers(0, legacy_span, n), legacy_span + (r.random(n) ** 0.8 * new_span).astype(int))
        issue = pd.Timestamp("2021-01-01") + pd.to_timedelta(offs, unit="D")
        reg = pd.to_datetime(cust["registration_date"].values[cidx])
        issue = pd.DatetimeIndex(np.maximum(issue.values, reg.values))
        start = issue + pd.to_timedelta(r.integers(0, 15, n), unit="D")
        term = np.array([PRODUCTS[i][8] for i in pidx])
        end = start + pd.to_timedelta(term * 365, unit="D")
        mn = prod["min_sum_assured"].values[pidx]
        mx = prod["max_sum_assured"].values[pidx]
        # sum assured log-uniform (banyak nilai kecil, sedikit nilai besar), dibulatkan ke juta rupiah
        sa = np.round(np.exp(r.uniform(np.log(mn), np.log(mx))) / 1e6) * 1e6
        prem = np.round(sa * prod["premium_rate"].values[pidx] * r.uniform(0.85, 1.3, n), -3)
        freq = _rng_choice(r, list(FREQ_MONTHS), n, [0.3, 0.3, 0.15, 0.25])
        agent = r.integers(1, self.sizes["agents"] + 1, n)
        df = pd.DataFrame({
            "policy_id": np.arange(1, n + 1),
            "policy_number": [f"POL-{issue[i].year}-{i + 1:08d}" for i in range(n)],
            "customer_id": cust["customer_id"].values[cidx],
            "product_code": prod["product_code"].values[pidx],
            "agent_id": agent,
            "application_date": (issue - pd.to_timedelta(r.integers(3, 30, n), unit="D")).date,
            "issue_date": issue.date, "start_date": start.date, "end_date": end.date,
            "sum_assured": sa, "annual_premium": prem, "payment_frequency": freq,
            "policy_status": "ACTIVE",
        })
        df["created_at"] = _ts(issue, r, n)
        df["updated_at"] = df["created_at"]
        self._policy_line = prod["product_line"].values[pidx]
        self._policy_payer = self.payer_type[cidx]
        self.tables["policies"] = df

    def beneficiaries(self):
        """Buat tabel `beneficiaries`: 1–3 ahli waris per polis dengan `share_pct` dibagi rata.

        `created_at` dibuat beberapa menit (1–600 detik) setelah `created_at` polisnya.
        """
        r, pol = self.rng, self.tables["policies"]
        k = r.choice([1, 2, 3], size=len(pol), p=[0.55, 0.35, 0.10])
        pid = np.repeat(pol["policy_id"].values, k)
        share = np.repeat(100.0 / k, k).round(2)
        n = len(pid)
        df = pd.DataFrame({
            "beneficiary_id": np.arange(1, n + 1), "policy_id": pid,
            "full_name": [f"{a} {b}" for a, b in zip(_rng_choice(r, FIRST_NAMES, n), _rng_choice(r, LAST_NAMES, n))],
            "relationship": _rng_choice(r, ["SPOUSE", "CHILD", "PARENT", "SIBLING"], n, [40, 40, 15, 5]),
            "share_pct": share,
            "date_of_birth": (pd.Timestamp("1950-01-01") + pd.to_timedelta(r.integers(0, 25000, n), unit="D")).date,
        })
        created = pol["created_at"].iloc[np.repeat(np.arange(len(pol)), k)].reset_index(drop=True)
        df["created_at"] = created + pd.to_timedelta(r.integers(1, 600, n), unit="s")
        df["updated_at"] = df["created_at"]
        self.tables["beneficiaries"] = df

    # ------------------------------------------------------------------ premiums
    def premiums(self):
        """Buat tabel `premium_schedules` dan `premium_payments`, lalu perbarui `policy_status`.

        Jadwal cicilan dibuat sesuai payment frequency, untuk jatuh tempo mulai history_start sampai bulan dari
        (history_end + 90 hari); cicilan setelah history_end berstatus PENDING. Peluang bayar dan
        keterlambatan bergantung pada payer type tersembunyi (good / average / poor). Sekitar 3% pembayaran
        sukses didahului satu percobaan FAILED dua hari sebelumnya.
        Efek samping: mengubah tabel `policies` langsung (in place) — LAPSED bila ≥2 cicilan OVERDUE lebih dari
        45 hari, MATURED bila end_date ≤ history_end, dan ~1% polis ACTIVE acak menjadi TERMINATED.
        """
        r, pol = self.rng, self.tables["policies"]
        start = pd.to_datetime(pol["start_date"])
        end = pd.to_datetime(pol["end_date"])
        m = pol["payment_frequency"].map(FREQ_MONTHS).values
        # hitung cicilan ke-k (k_lo..k_hi) per polis yang jatuh tempo di dalam jendela bulan [win_lo, win_hi]
        s_idx = (start.dt.year * 12 + start.dt.month - 1).values
        win_lo = self.h_start.year * 12 + self.h_start.month - 1
        win_hi = (self.h_end + pd.Timedelta(days=90)).year * 12 + (self.h_end + pd.Timedelta(days=90)).month - 1
        k_lo = np.maximum(0, np.ceil((win_lo - s_idx) / m)).astype(int)
        k_hi = np.floor((win_hi - s_idx) / m).astype(int)
        cnt = np.clip(k_hi - k_lo + 1, 0, None)
        rep = np.repeat(np.arange(len(pol)), cnt)
        k = np.concatenate([np.arange(a, a + c) for a, c in zip(k_lo, cnt)]) if cnt.sum() else np.array([], int)
        # tanggal jatuh tempo mengikuti tanggal start polis, dibatasi maksimal tanggal 28 agar valid di semua bulan
        due = _months_to_dates(s_idx[rep] + k * m[rep], np.minimum(start.dt.day.values[rep], 28))
        keep = (due.values <= end.values[rep]) & (due.values >= self.h_start.to_datetime64())
        rep, due = rep[keep], due[keep].reset_index(drop=True)
        n = len(rep)
        sched = pd.DataFrame({
            "schedule_id": np.arange(1, n + 1),
            "policy_id": pol["policy_id"].values[rep],
            "due_date": due.dt.date,
            "due_amount": np.round(pol["annual_premium"].values[rep] * m[rep] / 12, 2),
        })
        sched["installment_no"] = sched.groupby("policy_id").cumcount() + 1
        # perilaku pembayar: good cenderung bayar ~2 hari lebih awal; average/poor terlambat (eksponensial)
        payer = self._policy_payer[rep]
        p_paid = np.choose(payer, [0.97, 0.88, 0.62])
        mu_delay = np.choose(payer, [-2.0, 6.0, 20.0])
        delay = np.where(payer == 0, r.normal(-2, 3, n), r.exponential(np.abs(mu_delay) + 1, n)).round().astype(int)
        pay_date = due + pd.to_timedelta(delay, unit="D")
        paid = (r.random(n) < p_paid) & (pay_date <= self.h_end).values & (due <= self.h_end).values
        status = np.where(paid, "PAID", np.where(due.values > self.h_end.to_datetime64(), "PENDING", "OVERDUE"))
        sched["schedule_status"] = status
        sched["created_at"] = _ts(due - pd.Timedelta(days=30), r, n, 1, 3)
        sched["updated_at"] = np.where(paid, _ts(pay_date, r, n), sched["created_at"])
        sched["updated_at"] = pd.to_datetime(sched["updated_at"], utc=True).dt.tz_convert(TZ)
        self.tables["premium_schedules"] = sched[column_names("premium_schedules")]
        # payments: successful payments + some failed attempts before success
        ps = sched[paid].copy()
        ps["payment_date"] = pay_date[paid].dt.date.values
        fail = ps.sample(frac=0.03, random_state=self.seed).copy()
        fail["payment_date"] = (pd.to_datetime(fail["payment_date"]) - pd.Timedelta(days=2)).dt.date
        ps["payment_status"], fail["payment_status"] = "SUCCESS", "FAILED"
        pay = pd.concat([ps, fail]).sort_values(["payment_date", "schedule_id"]).reset_index(drop=True)
        n = len(pay)
        pay = pd.DataFrame({
            "payment_id": np.arange(1, n + 1), "schedule_id": pay["schedule_id"].values,
            "policy_id": pay["policy_id"].values, "payment_date": pay["payment_date"].values,
            "paid_amount": pay["due_amount"].values,
            "payment_method": _rng_choice(r, ["AUTO_DEBIT", "VIRTUAL_ACCOUNT", "CREDIT_CARD", "E_WALLET"], n, [35, 35, 20, 10]),
            "payment_status": pay["payment_status"].values,
            "payment_reference": [f"PAY{self.seed}{i:010d}" for i in range(1, n + 1)],
        })
        pay["created_at"] = _ts(pd.to_datetime(pay["payment_date"]), r, n)
        pay["updated_at"] = pay["created_at"]
        self.tables["premium_payments"] = pay
        # policy status from payment behaviour (lapse after 2+ long-overdue installments)
        od = sched[(sched["schedule_status"] == "OVERDUE") &
                   (pd.to_datetime(sched["due_date"]) < self.h_end - pd.Timedelta(days=45))].groupby("policy_id").size()
        lapsed_ids = od[od >= 2].index
        pol.loc[pol["policy_id"].isin(lapsed_ids), "policy_status"] = "LAPSED"
        pol.loc[pd.to_datetime(pol["end_date"]) <= self.h_end, "policy_status"] = "MATURED"
        term = r.random(len(pol)) < 0.01
        pol.loc[term & (pol["policy_status"] == "ACTIVE"), "policy_status"] = "TERMINATED"
        changed = pol["policy_status"] != "ACTIVE"
        pol.loc[changed, "updated_at"] = pd.Timestamp(self.h_end, tz=TZ) - pd.to_timedelta(
            r.integers(1, 120, changed.sum()), unit="D")

    # ------------------------------------------------------------------ claims
    def claims(self):
        """Buat tabel klaim beserta turunannya, label risiko, dan ground truth khusus trainer.

        Tabel yang dihasilkan: `claims`, `claim_assessments`, `claim_settlements`,
        `claim_investigation_outcomes`. Volume harian mengikuti Poisson dengan tren, musiman, dan anomali
        profil (spike/drop/missing batch, amount shift, gradual drift). Label `special_investigation_flag`
        diambil dari `p_true` = logistic(tenure, jumlah klaim sebelumnya, payer type, z-score amount,
        tipe klaim berat + noise); label menaikkan peluang REJECTED. Outcome investigasi hanya ditulis bila
        sudah diketahui sebelum history_end.
        Ground truth ke `self.truth`: `claim_risk_ground_truth` (p_true & label) dan `daily_anomaly_labels`.
        Juga menyimpan `self._claim_aux`, `self._dup_rate_day`, dan `self._days` untuk langkah berikutnya.
        """
        r, pol, pf = self.rng, self.tables["policies"], self.profile
        # --- volume harian: rata-rata total/hari × tren linear × faktor hari-dalam-minggu × faktor bulan
        days = pd.date_range(self.h_start, self.h_end, freq="D")
        nd = len(days)
        total = self.sizes["policies"] * self.sizes["claims_per_policy"]
        trend = np.linspace(1.0, pf.trend_end, nd)
        lam = (total / nd) * trend * np.array(pf.weekday_factor)[days.dayofweek] * \
            np.array(pf.month_factor)[days.month - 1]
        lam = lam / lam.mean() * (total / nd)
        # --- suntikkan anomali harian dari profil (volume, amount, duplikat) + catat sebagai ground truth
        anomaly_rows = []
        amt_factor = np.ones(nd)
        dup_rate_day = np.full(nd, pf.dup_rate)
        for d, typ, f in pf.anomalies:
            i = days.get_loc(pd.Timestamp(d))
            if typ in ("volume_spike", "volume_drop", "missing_batch"):
                lam[i] *= f
            elif typ == "amount_shift":
                amt_factor[i] = f
            elif typ == "duplicate_surge":
                dup_rate_day[i] = f
            anomaly_rows.append({"business_date": d, "anomaly_type": typ, "factor": f, "is_anomaly": 1})
        # gradual drift: amount naik linear dari 0% sampai drift_max sejak drift_start
        if pf.drift_start:
            mask = days >= pd.Timestamp(pf.drift_start)
            amt_factor[mask] *= 1 + np.linspace(0, pf.drift_max, mask.sum())
        counts = r.poisson(lam)
        sub_day_idx = np.repeat(np.arange(nd), counts)
        n = len(sub_day_idx)
        sub = days[sub_day_idx]
        # choose an active policy, weighted by product claim propensity
        start = pd.to_datetime(pol["start_date"]).values
        w = np.array([CLAIM_PROPENSITY[x] for x in self._policy_line])
        reps = np.maximum(1, np.round(w * 2).astype(int))
        cand = np.repeat(np.arange(len(pol)), reps)
        cand = cand[np.argsort(start[cand], kind="stable")]
        # kandidat diurutkan by start_date; n_active = jumlah kandidat yang sudah mulai pada tanggal submit,
        # lalu dipilih acak di antara mereka (klaim tanpa polis aktif dibuang)
        n_active = np.searchsorted(start[cand], sub.values, side="right")
        ok = n_active > 0
        sub, sub_day_idx = sub[ok], sub_day_idx[ok]
        n = len(sub)
        pick = cand[(r.random(n) * n_active[ok]).astype(int)]
        line = self._policy_line[pick]
        ctype = np.empty(n, dtype=object)
        for ln, mix in CLAIM_MIX.items():
            m = line == ln
            ctype[m] = _rng_choice(r, list(mix), m.sum(), list(mix.values()))
        # --- claimed amount: lognormal untuk klaim medis, persentase sum assured untuk CI/DEATH/DISABILITY
        sa = pol["sum_assured"].values[pick]
        med = {"OUTPATIENT": (0.9e6, 0.6), "HOSPITALIZATION": (9e6, 0.7), "SURGERY": (28e6, 0.6), "ACCIDENT": (6e6, 0.8)}
        amount = np.zeros(n)
        for t, (mu, sg) in med.items():
            mm = ctype == t
            amount[mm] = np.exp(np.log(mu) + r.normal(0, sg, mm.sum()))
        for t, (lo, hi) in {"CRITICAL_ILLNESS": (0.5, 1.0), "DEATH": (1.0, 1.0), "DISABILITY": (0.25, 0.5)}.items():
            mm = ctype == t
            amount[mm] = sa[mm] * r.uniform(lo, hi, mm.sum())
        # dibatasi 105% sum assured, lalu dikali faktor anomali/drift harian
        amount = np.minimum(amount, sa * 1.05) * amt_factor[sub_day_idx]
        amount = np.round(amount, -3)
        incident = sub - pd.to_timedelta(r.integers(0, 20, n), unit="D")
        # --- hidden risk label (educational): depends on behaviour, NOT on assessment outcome
        tenure = (sub.values - start[pick]).astype("timedelta64[D]").astype(int)
        df = pd.DataFrame({"pick": pick, "sub": sub, "ctype": ctype, "amount": amount})
        df["prior"] = df.sort_values("sub").groupby("pick").cumcount()
        # z = z-score log(amount) dalam tipe klaim yang sama (klaim relatif mahal → risiko naik)
        la = np.log1p(df["amount"])
        z = (la - la.groupby(df["ctype"]).transform("mean")) / la.groupby(df["ctype"]).transform("std").replace(0, 1)
        payer = self._policy_payer[pick]
        logit = (-3.9 + 1.3 * (tenure < 180) + 0.6 * ((tenure >= 180) & (tenure < 365))
                 + 0.3 * np.minimum(df["prior"].values, 5) + 1.2 * (payer == 2) + 0.45 * (payer == 1)
                 + 0.7 * np.clip(z.values, -2, 3)
                 + 0.6 * np.isin(ctype, ["CRITICAL_ILLNESS", "DISABILITY", "DEATH"]) * (tenure < 730)
                 + r.normal(0, 0.7, n))
        # fungsi logistik → probabilitas sebenarnya; label = undian Bernoulli dengan peluang p_true
        p_true = 1 / (1 + np.exp(-logit))
        label = (r.random(n) < p_true).astype(int)
        # --- arrival (created_at): late arrivals + late batches
        lag = np.zeros(n, int)
        late = r.random(n) < pf.late_arrival_rate
        lag[late] = r.integers(4, 45, late.sum())
        for d, ldays in pf.late_batches:
            lag[sub == pd.Timestamp(d)] = ldays
        created = _ts(sub + pd.to_timedelta(lag, unit="D"), r, n)
        # --- lifecycle
        h_end = pd.Timestamp(self.h_end)
        assess = sub + pd.to_timedelta(lag + r.integers(2, 25, n), unit="D")
        reject = r.random(n) < (0.07 + 0.33 * label)
        settle = assess + pd.to_timedelta(r.integers(2, 20, n), unit="D")
        # status dari posisi history_end di timeline: belum dinilai → SUBMITTED/UNDER_ASSESSMENT,
        # sudah dinilai → REJECTED, atau APPROVED (belum dibayar) / SETTLED (sudah dibayar)
        status = np.where(assess > h_end, np.where(sub + pd.to_timedelta(lag + 1, unit="D") <= h_end,
                                                   "UNDER_ASSESSMENT", "SUBMITTED"),
                          np.where(reject, "REJECTED", np.where(settle > h_end, "APPROVED", "SETTLED")))
        last_event = np.where(status == "SETTLED", settle, np.where(np.isin(status, ["APPROVED", "REJECTED"]), assess,
                                                                    sub + pd.to_timedelta(lag, unit="D")))
        hosp_city = _rng_choice(r, [c for g in GEO for c in g[2]], n)
        claims = pd.DataFrame({
            "claim_id": np.arange(1, n + 1),
            "claim_number": [f"CLM-{d:%Y%m%d}-{i:06d}" for i, d in enumerate(sub, 1)],
            "policy_id": pol["policy_id"].values[pick],
            "claim_type": ctype,
            "incident_date": incident.date, "submission_date": sub.date,
            "claimed_amount": amount,
            "diagnosis_code": [DIAG[t][r.integers(0, len(DIAG[t]))] for t in ctype],
            "hospital_name": [f"Synthetic Hospital {c} {r.integers(1, 6):02d}" for c in hosp_city],
            "hospital_city": hosp_city,
            "claim_status": status,
        })
        claims["created_at"] = created
        upd = _ts(pd.DatetimeIndex(last_event), r, n)
        claims["updated_at"] = pd.concat([upd, created], axis=1).max(axis=1)  # never before arrival
        self.tables["claims"] = claims
        self._claim_aux = pd.DataFrame({"assess": assess, "settle": settle, "reject": reject, "label": label,
                                        "p_true": p_true, "status": status})
        # assessments & settlements
        a_mask = np.isin(status, ["APPROVED", "REJECTED", "SETTLED"])
        ai = np.where(a_mask)[0]
        assessed = np.where(reject[ai], 0.0, np.round(amount[ai] * r.uniform(0.75, 1.0, len(ai)), -3))
        ass = pd.DataFrame({
            "assessment_id": np.arange(1, len(ai) + 1), "claim_id": claims["claim_id"].values[ai],
            "assessor_code": [f"ASR-{x:03d}" for x in r.integers(1, 40, len(ai))],
            "assessment_date": assess[ai].date, "assessed_amount": assessed,
            "decision": np.where(reject[ai], "REJECTED", "APPROVED"),
            "decision_reason": np.where(reject[ai], _rng_choice(r, ["NOT_COVERED", "PRE_EXISTING", "INSUFFICIENT_DOCS",
                                                                   "WAITING_PERIOD"], len(ai)), "COVERED"),
        })
        ass["created_at"] = _ts(assess[ai], r, len(ai))
        ass["updated_at"] = ass["created_at"]
        self.tables["claim_assessments"] = ass
        si = np.where(status == "SETTLED")[0]
        amap = dict(zip(ass["claim_id"], ass["assessed_amount"]))
        st = pd.DataFrame({
            "settlement_id": np.arange(1, len(si) + 1), "claim_id": claims["claim_id"].values[si],
            "settlement_date": settle[si].date,
            "settled_amount": [amap[c] for c in claims["claim_id"].values[si]],
            "settlement_method": _rng_choice(r, ["BANK_TRANSFER", "DIRECT_BILLING"], len(si), [0.7, 0.3]),
            "bank_account_number": [f"{r.integers(10**9, 10**10)}{r.integers(0, 99):02d}" for _ in si],
        })
        st["created_at"] = _ts(settle[si], r, len(si))
        st["updated_at"] = st["created_at"]
        self.tables["claim_settlements"] = st
        # investigation outcomes (label) only once known (weeks later, before history end)
        out_date = sub + pd.to_timedelta(lag + r.integers(20, 75, n), unit="D")
        known = out_date <= h_end
        cats = np.where(label == 1, _rng_choice(r, ["MISREPRESENTATION", "INFLATED_BILLING", "PRE_EXISTING_CONDITION"], n),
                        "CLEARED")
        inv = pd.DataFrame({"claim_id": claims["claim_id"].values[known], "outcome_date": out_date[known].date,
                            "special_investigation_flag": label[known], "outcome_category": cats[known]})
        inv["created_at"] = _ts(out_date[known], r, known.sum())
        inv["updated_at"] = inv["created_at"]
        self.tables["claim_investigation_outcomes"] = inv
        # trainer-only truth
        self.truth["claim_risk_ground_truth"] = pd.DataFrame({
            "claim_id": claims["claim_id"], "true_risk_probability": p_true.round(4), "true_label": label})
        # label anomali harian (ground truth untuk evaluasi detektor anomali)
        al = pd.DataFrame(anomaly_rows)
        for d, ldays in pf.late_batches:
            al = pd.concat([al, pd.DataFrame([{"business_date": d, "anomaly_type": "late_batch_missing_on_arrival_day",
                                               "factor": ldays, "is_anomaly": 1}])])
        if pf.drift_start:
            al = pd.concat([al, pd.DataFrame([{"business_date": f"{pf.drift_start}..{self.h_end.date()}",
                                               "anomaly_type": "gradual_amount_drift", "factor": pf.drift_max,
                                               "is_anomaly": 1}])])
        self.truth["daily_anomaly_labels"] = al
        self._dup_rate_day = dup_rate_day
        self._days = days

    # ------------------------------------------------------------------ data-quality injection
    def _log(self, table, ids, issue, column, desc):
        """Catat setiap record yang dirusak sengaja ke `self.issues` (satu baris per ID).

        Daftar ini nanti menjadi `trainer_only/injected_issues.csv` untuk mengevaluasi aturan data quality.
        """
        for i in np.atleast_1d(ids):
            self.issues.append({"table": table, "record_id": int(i), "issue_type": issue, "column": column,
                                "description": desc})

    def _pick(self, df, frac, min_n=1):
        """Pilih acak label index `df` (tanpa pengulangan) sebanyak `frac` × jumlah baris, minimal `min_n`."""
        k = max(min_n, int(round(len(df) * frac)))
        return self.rng.choice(df.index.values, size=min(k, len(df)), replace=False)

    def inject_quality_issues(self):
        """Suntikkan masalah data quality yang realistis ke tabel source, lalu catat lewat `_log`.

        Contoh: missing value, format email/telepon salah, tanggal tidak valid, duplikat customer/klaim/pembayaran,
        kode produk dan status di luar domain, orphan FK, serta amount nol/negatif/terlalu besar.
        Duplikat klaim mengikuti `dup_rate` profil dan melonjak pada hari `duplicate_surge`.
        Tabel diubah langsung di `self.tables`; record duplikat diberi ID baru di akhir tabel.
        """
        r = self.rng
        # --- customers
        c = self.tables["customers"]
        idx = self._pick(c, 0.02); c.loc[idx, "email"] = None
        self._log("customers", c.loc[idx, "customer_id"], "missing_value", "email", "Email missing")
        idx = self._pick(c, 0.01); c.loc[idx, "email"] = c.loc[idx, "email"].str.replace("@", "_at_", regex=False)
        self._log("customers", c.loc[idx, "customer_id"], "invalid_format", "email", "Email without @")
        idx = self._pick(c, 0.01); c.loc[idx, "phone_number"] = "12345"
        self._log("customers", c.loc[idx, "customer_id"], "invalid_format", "phone_number", "Phone too short")
        idx = self._pick(c, 0.003); c.loc[idx, "date_of_birth"] = (pd.Timestamp(self.h_end) + pd.Timedelta(days=400)).date()
        self._log("customers", c.loc[idx, "customer_id"], "invalid_date", "date_of_birth", "DOB in the future")
        # duplikat customer: orang yang sama (national_id sama) didaftarkan ulang 3 hari kemudian dengan ID baru
        dup = c.loc[self._pick(c, 0.005)].copy()
        dup["customer_id"] = np.arange(c["customer_id"].max() + 1, c["customer_id"].max() + 1 + len(dup))
        dup["customer_code"] = [f"CUS-{i:08d}" for i in dup["customer_id"]]
        dup["full_name"] = dup["full_name"].str.upper()
        dup["created_at"] = dup["created_at"] + pd.Timedelta(days=3)
        dup["updated_at"] = dup["created_at"]
        self._log("customers", dup["customer_id"], "duplicate", "national_id", "Same person registered twice")
        self.tables["customers"] = pd.concat([c, dup], ignore_index=True)

        # --- policies
        p = self.tables["policies"]
        idx = self._pick(p, 0.005); p.loc[idx, "product_code"] = r.choice(["HS-GLD", "TL10", "XX-999", "hs-gold "], len(idx))
        self._log("policies", p.loc[idx, "policy_id"], "invalid_reference", "product_code", "Unknown/misspelled product code")
        idx = self._pick(p, 0.003); p.loc[idx, "policy_status"] = r.choice(["ACTV", "unknown", "Lapse"], len(idx))
        self._log("policies", p.loc[idx, "policy_id"], "invalid_status", "policy_status", "Status outside domain")
        idx = self._pick(p, 0.002)
        p.loc[idx, "end_date"] = (pd.to_datetime(p.loc[idx, "start_date"]) - pd.Timedelta(days=30)).dt.date
        self._log("policies", p.loc[idx, "policy_id"], "invalid_date", "end_date", "End date before start date")
        idx = self._pick(p, 0.002); p.loc[idx, "sum_assured"] = None
        self._log("policies", p.loc[idx, "policy_id"], "missing_value", "sum_assured", "Sum assured missing")
        idx = self._pick(p, 0.001); p.loc[idx, "annual_premium"] = -p.loc[idx, "annual_premium"]
        self._log("policies", p.loc[idx, "policy_id"], "invalid_amount", "annual_premium", "Negative premium")

        # --- claims
        cl = self.tables["claims"]
        idx = self._pick(cl, self.profile.orphan_rate)
        cl.loc[idx, "policy_id"] = 9_000_000 + np.arange(len(idx))
        self._log("claims", cl.loc[idx, "claim_id"], "orphan_fk", "policy_id", "Policy does not exist")
        idx = self._pick(cl, 0.003)
        cl.loc[idx, "claimed_amount"] = r.choice([0.0, -500000.0, -1.0], len(idx))
        self._log("claims", cl.loc[idx, "claim_id"], "invalid_amount", "claimed_amount", "Zero/negative amount")
        pol_sa = self.tables["policies"].set_index("policy_id")["sum_assured"]
        idx = self._pick(cl, 0.002)
        cl.loc[idx, "claimed_amount"] = (cl.loc[idx, "policy_id"].map(pol_sa).fillna(1e8) * 12).round(-3)
        self._log("claims", cl.loc[idx, "claim_id"], "invalid_amount", "claimed_amount", "Claim > 10x sum assured")
        idx = self._pick(cl, 0.003)
        cl.loc[idx, "incident_date"] = (pd.to_datetime(cl.loc[idx, "submission_date"]) + pd.Timedelta(days=10)).dt.date
        self._log("claims", cl.loc[idx, "claim_id"], "invalid_date", "incident_date", "Incident after submission")
        idx = self._pick(cl, 0.002); cl.loc[idx, "claim_status"] = r.choice(["APPRVD", "pending", "CLOSED"], len(idx))
        self._log("claims", cl.loc[idx, "claim_id"], "invalid_status", "claim_status", "Status outside domain")
        idx = self._pick(cl, 0.005); cl.loc[idx, "claim_type"] = None
        self._log("claims", cl.loc[idx, "claim_id"], "missing_value", "claim_type", "Claim type missing")
        # duplicates (resent claim records): base rate + surge days
        day_of = pd.to_datetime(cl["submission_date"])
        rate = self._dup_rate_day[(day_of - self._days[0]).dt.days.values]
        dmask = r.random(len(cl)) < rate
        d = cl[dmask].copy()
        d["claim_id"] = np.arange(cl["claim_id"].max() + 1, cl["claim_id"].max() + 1 + len(d))
        d["created_at"] = d["created_at"] + pd.to_timedelta(r.integers(60, 7200, len(d)), unit="s")
        d["updated_at"] = d[["created_at", "updated_at"]].max(axis=1)
        self._log("claims", d["claim_id"], "duplicate", "claim_number", "Claim record resent by intake feed")
        self.tables["claims"] = pd.concat([cl, d], ignore_index=True)

        # --- premium_payments (duplikat disalin dulu, sebelum baris asli dirusak)
        pay = self.tables["premium_payments"]
        d = pay.loc[self._pick(pay, 0.005)].copy()
        d["payment_id"] = np.arange(pay["payment_id"].max() + 1, pay["payment_id"].max() + 1 + len(d))
        self._log("premium_payments", d["payment_id"], "duplicate", "payment_reference", "Gateway resent payment")
        idx = self._pick(pay, 0.003); pay.loc[idx, "paid_amount"] = None
        self._log("premium_payments", pay.loc[idx, "payment_id"], "missing_value", "paid_amount", "Amount missing")
        idx = self._pick(pay, 0.002); pay.loc[idx, "schedule_id"] = 8_000_000 + np.arange(len(idx))
        self._log("premium_payments", pay.loc[idx, "payment_id"], "orphan_fk", "schedule_id", "Schedule does not exist")
        self.tables["premium_payments"] = pd.concat([pay, d], ignore_index=True)

        # --- claim_settlements
        st = self.tables["claim_settlements"]
        if len(st):
            idx = self._pick(st, 0.003); st.loc[idx, "settled_amount"] = (st.loc[idx, "settled_amount"] * 1.5).round(-3)
            self._log("claim_settlements", st.loc[idx, "settlement_id"], "invalid_amount", "settled_amount",
                      "Settled > assessed amount")

    # ------------------------------------------------------------------ V3 schema drift
    def apply_v3_schema_drift(self):
        """Controlled schema changes for exploration (files only; source DB keeps the V1 contract).

        Perubahan: kolom baru `claims.claim_channel`, `claimed_amount` diganti nama menjadi `claim_amount` berupa
        teks 'IDR 1,234,000', kolom `premium_payments.currency_code`, `customers.marital_status` dihapus, dan
        produk baru dengan product_line SHARIA_HEALTH. Daftarnya disimpan di `truth["schema_drift_manifest"]`.
        """
        cl = self.tables["claims"]
        cl["claim_channel"] = _rng_choice(self.rng, ["MOBILE_APP", "AGENT", "BRANCH", "EMAIL"], len(cl), [45, 30, 15, 10])
        cl["claim_amount"] = cl.pop("claimed_amount").map(lambda v: "" if pd.isna(v) else f"IDR {v:,.0f}")
        self.tables["premium_payments"]["currency_code"] = "IDR"
        self.tables["customers"] = self.tables["customers"].drop(columns=["marital_status"])
        prod = self.tables["products"]
        new = pd.DataFrame([dict(product_id=len(prod) + 1, product_code="SY-HEALTH", product_name="Synthetic Sharia Health",
                                 product_line="SHARIA_HEALTH", coverage_type="Sharia hospital (tabarru)",
                                 min_sum_assured=50e6, max_sum_assured=500e6, premium_rate=0.028, waiting_period_days=30,
                                 product_status="ACTIVE", created_at=pd.Timestamp("2026-06-01 09:00", tz=TZ),
                                 updated_at=pd.Timestamp("2026-06-01 09:00", tz=TZ))])
        self.tables["products"] = pd.concat([prod, new], ignore_index=True)
        self.truth["schema_drift_manifest"] = pd.DataFrame([
            {"table": "claims", "change": "ADD_COLUMN", "column": "claim_channel", "detail": "new categorical"},
            {"table": "claims", "change": "RENAME+TYPE", "column": "claimed_amount->claim_amount",
             "detail": "numeric became formatted text 'IDR 1,234,000'"},
            {"table": "premium_payments", "change": "ADD_COLUMN", "column": "currency_code", "detail": "constant IDR"},
            {"table": "customers", "change": "DROP_COLUMN", "column": "marital_status", "detail": "removed upstream"},
            {"table": "products", "change": "NEW_DOMAIN_VALUE", "column": "product_line", "detail": "SHARIA_HEALTH"},
        ])

    # ------------------------------------------------------------------ run
    def run(self) -> dict[str, pd.DataFrame]:
        """Jalankan seluruh langkah generate secara berurutan dan kembalikan `self.tables`.

        Urutan penting karena tiap langkah memakai hasil langkah sebelumnya (master data → policies → premiums →
        claims → injeksi data quality → schema drift khusus v3). Juga mengisi `truth["injected_issues"]`.
        Hanya di memori; panggil `write()` untuk menyimpan ke disk.
        """
        self.agents(); self.products(); self.customers(); self.policies(); self.beneficiaries()
        self.premiums(); self.claims(); self.inject_quality_issues()
        if self.version == "v3":
            self.apply_v3_schema_drift()
        self.truth["injected_issues"] = pd.DataFrame(self.issues)
        return self.tables

    def write(self) -> dict:
        """Tulis tabel ke CSV dan ground truth ke folder trainer_only; kembalikan dict manifest.

        Lokasi: `<dataset_dir>/source/<tabel>.csv` (urut LOAD_ORDER), `<dataset_dir>/manifest.json`
        (jumlah baris, kolom, potongan sha256 per file), dan `<trainer_dir>/*.csv` + README_TRAINER_ONLY.md.
        Efek samping: `created_at`/`updated_at` di `self.tables` di-clip (in place) ke akhir hari history_end.
        Harus dipanggil setelah `run()`.
        """
        out = PATHS.dataset_dir(self.version, self.size) / "source"
        truth = PATHS.trainer_dir(self.version, self.size)
        out.mkdir(parents=True, exist_ok=True)
        truth.mkdir(parents=True, exist_ok=True)
        manifest = {"version": self.version, "size": self.size, "seed": self.seed,
                    "purpose": CFG["dataset"]["versions"][self.version]["purpose"],
                    "history_start": str(self.h_start.date()), "history_end": str(self.h_end.date()),
                    "generated_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                    "synthetic": True, "tables": {}}
        # Snapshot semantics: the operational system is extracted "as of" history_end, so no record can carry
        # a creation/modification time after it (late arrivals near the end simply arrive less late).
        cutoff = pd.Timestamp(self.h_end, tz=TZ) + pd.Timedelta(hours=23, minutes=59)
        for t in LOAD_ORDER:
            df = self.tables[t]
            for col in ("created_at", "updated_at"):
                df[col] = pd.to_datetime(df[col], utc=True).dt.tz_convert(TZ).clip(upper=cutoff)
            path = out / f"{t}.csv"
            df.to_csv(path, index=False)
            manifest["tables"][t] = {"rows": int(len(df)), "columns": list(df.columns),
                                     "sha256": hashlib.sha256(path.read_bytes()).hexdigest()[:16]}
        manifest["total_rows"] = int(sum(v["rows"] for v in manifest["tables"].values()))
        for name, df in self.truth.items():
            df.to_csv(truth / f"{name}.csv", index=False)
        (out.parent / "manifest.json").write_text(json.dumps(manifest, indent=2))
        (truth / "README_TRAINER_ONLY.md").write_text(
            "# TRAINER ONLY — do not distribute to participants or use as model input\n\n"
            "Contains ground truth for injected data-quality issues, anomaly days and the hidden risk\n"
            "probability used to simulate investigation outcomes. Used only for evaluation.\n")
        return manifest
