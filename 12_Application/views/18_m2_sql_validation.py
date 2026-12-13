"""Page E2 — M2 AI-Assisted SQL Engineering: validasi interaktif 14 langkah + wrong vs correct + enhanced validation.

PASS/FAIL resmi = cek.py M2 (cek_m2). Tabel perbandingan di halaman ini memakai rumus yang sama sebagai pratinjau.
SQL peserta dijalankan dengan role msig_analyst, transaksi READ ONLY, statement_timeout, guard satu statement
SELECT/WITH (tanpa ROLE/AUTHORIZATION/set_config), selalu ROLLBACK. Tidak ada input SQL bebas di UI.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import json  # noqa: E402
import re  # noqa: E402

import pandas as pd  # noqa: E402
import streamlit as st  # noqa: E402

from app_common import ROOT, page_header  # noqa: E402
from learning import praktikum as P  # noqa: E402
from learning import sqlcheck as Q  # noqa: E402
from learning import status as S  # noqa: E402
from learning.auth import answer_keys_present, is_trainer  # noqa: E402
from learning.render import exec_panel, function_source  # noqa: E402

page_header("E. M2 — AI-Assisted SQL: Validasi Interaktif",
            "Metadata aman → prompt → SQL dari AI → eksekusi dengan role terbatas → bandingkan dengan perhitungan "
            "independen. SQL tidak harus identik dengan referensi; OUTPUT harus memenuhi business requirement.")
M2 = P.module_dir("M2")
INTERNAL = ROOT / "05_AI_Assisted_SQL/outputs/internal/database_schema.json"
APPROVED = ROOT / "05_AI_Assisted_SQL/ai_workspace/approved_metadata/database_schema.json"
PETUNJUK = {"02": "jangan join dua tabel fakta baris-ke-baris; agregasi masing-masing dulu ke product_key",
            "03": "NULL <> 'X' hasilnya NULL (bukan TRUE) — pakai IS DISTINCT FROM",
            "05": "pakai TIMESTAMPTZ eksplisit +07 dan rentang setengah-terbuka >= awal AND < awal bulan berikutnya"}


def _load(p: Path):
    try:
        return json.loads(p.read_text(encoding="utf-8")) if p.exists() else None
    except ValueError:
        return None


def _tables(meta) -> dict:
    """{schema.table: [kolom]} dari export metadata step06 (struktur list/dict ditoleransi)."""
    out = {}
    if not meta:
        return out
    tabs = meta.get("tables", meta) if isinstance(meta, dict) else meta
    items = tabs.items() if isinstance(tabs, dict) else [(t.get("name") or t.get("table"), t) for t in tabs]
    for name, t in items:
        if not isinstance(t, dict):
            continue
        cols = t.get("columns", [])
        out[str(name)] = [c.get("name") if isinstance(c, dict) else str(c) for c in cols]
    return out


tab_flow, tab_pairs, tab_limits = st.tabs(["① Alur 14 langkah (M2.2)", "② Wrong vs Correct SQL (pairs.yaml)",
                                            "③ Batasan checker & enhanced validation"])

with tab_flow:
    sql_file = M2 / "latihan" / "m2_sql_dari_ai.sql"
    src_choice = "latihan"
    if is_trainer() and answer_keys_present():
        src_choice = st.radio("Sumber SQL", ["latihan", "kunci"], horizontal=True, key="m2_src",
                              format_func=lambda s: "latihan/ (peserta)" if s == "latihan" else "kunci/ (trainer)")
        sql_file = M2 / src_choice / "m2_sql_dari_ai.sql"
    ai_sql = sql_file.read_text(encoding="utf-8") if sql_file.exists() else ""

    st.markdown("#### 1. Business question")
    q = re.search(r'Pertanyaan bisnis:\s*"(.+?)"', (M2 / "latihan" / "m2_sql_dari_ai.sql").read_text(encoding="utf-8")
                  .replace("\n--", " ").replace("  ", " "), re.S) if (M2 / "latihan" / "m2_sql_dari_ai.sql").exists() else None
    st.info((q.group(1) if q else "Untuk klaim yang diajukan pada tahun 2026: jumlah klaim dan total claimed_amount per "
             "product_line.") + " — kolom output wajib: product_line, claim_count, total_claimed")

    st.markdown("#### 2. Metadata extraction (SQLAlchemy Inspector, role msig_metadata_preparer)")
    r = function_source("05_AI_Assisted_SQL/step06_extract_metadata.py", "main")
    st.caption("Inspector membaca catalog (kolom, tipe, PK, FK, index) — bukan baris data. Role tidak punya SELECT tabel.")
    if r:
        with st.expander("Source step06_extract_metadata.main"):
            st.code(r[0][:8000], language="python")
    exec_panel("metadata", key="m2_meta")

    internal, approved = _load(INTERNAL), _load(APPROVED)
    ti, ta = _tables(internal), _tables(approved)
    st.markdown("#### 3. Internal metadata  ·  4. Approved metadata")
    c1, c2 = st.columns(2)
    c1.metric("Internal (INTERNAL ONLY)", f"{len(ti)} tabel", f"{sum(map(len, ti.values()))} kolom", delta_color="off")
    c2.metric("Approved untuk AI", f"{len(ta)} tabel", f"{sum(map(len, ta.values()))} kolom", delta_color="off")
    if not internal or not approved:
        st.warning(f"{S.label(S.NO_EVIDENCE)} Export metadata belum ada — jalankan langkah 2.")
    md = ROOT / "05_AI_Assisted_SQL/ai_workspace/approved_metadata/database_schema.md"
    if md.exists():
        with st.expander("Isi approved metadata (yang boleh dilihat AI)"):
            st.markdown(md.read_text(encoding="utf-8")[:20000])

    st.markdown("#### 5. Metadata sanitization (selisih internal → approved)")
    if ti and ta:
        rows = []
        for t, cols in ti.items():
            if t not in ta:
                rows.append({"object": t, "perlakuan": "tabel tidak diizinkan untuk AI", "kolom": len(cols)})
            else:
                gone = sorted(set(cols) - set(ta[t]))
                if gone:
                    rows.append({"object": t, "perlakuan": "kolom dikeluarkan", "kolom": ", ".join(gone)})
        st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch") if rows else st.caption("Tidak ada selisih tabel/kolom.")
        txt = APPROVED.read_text(encoding="utf-8")
        leak = re.findall(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}|\b\d{16}\b", txt)
        st.markdown(f"Scan email/NIK pada approved metadata (sama dengan cek_m2): "
                    f"{S.label(S.SUCCESS if not leak else S.FAILED)} {len(leak)} temuan")
        st.caption("Juga dihapus oleh step06: komentar kolom, host, nama database (redact_secrets).")

    st.markdown("#### 6. Prompt yang diberikan ke AI")
    pr = M2 / "latihan" / "m2_prompt_siap_tempel.md"
    if pr.exists():
        with st.expander("latihan/m2_prompt_siap_tempel.md (hasil buat_prompt.py)"):
            st.markdown(pr.read_text(encoding="utf-8")[:20000])
    else:
        st.info("Prompt belum dibuat: python 17_Praktikum/M2_AI_Assisted_SQL/buat_prompt.py")

    st.markdown(f"#### 7. SQL yang dihasilkan AI — `{sql_file.relative_to(ROOT)}`")
    st.code(ai_sql or "-- file tidak ada", language="sql")
    body = Q.strip_comments(ai_sql)
    if body.strip().upper() in ("SELECT 1", ""):
        st.warning("File masih berisi placeholder `SELECT 1;` — tempel SQL dari AI dulu (lihat LAB.md M2.2).")

    st.markdown("#### 8. Eksekusi dengan restricted role")
    st.caption("Role msig_analyst · BEGIN READ ONLY · statement_timeout 15 s · maks 200 baris · ROLLBACK. "
               "Tombol ini hanya MEMBACA; refresh halaman tidak menjalankan ulang.")
    if st.button("▶ Jalankan SQL AI + referensi (read-only)", key="m2_run"):
        st.session_state["m2_res"] = (str(sql_file), Q.run_readonly(ai_sql, max_rows=200))
    res = st.session_state.get("m2_res")
    res = res[1] if res and res[0] == str(sql_file) else None
    if res is None:
        st.info(f"{S.label(S.NOT_RUN)} Klik tombol untuk mengeksekusi.")
    else:
        st.markdown("#### 9. SQL output")
        if res["ok"]:
            st.dataframe(Q.to_df(res), hide_index=True, width="stretch")
        else:
            st.error(f"Ditolak ({res['stage']}): {res['error']}")
            if "permission denied" in res["error"]:
                st.caption("permission denied = AI memakai tabel/kolom yang tidak diizinkan untuk msig_analyst (mis. "
                           "kolom PII / schema source) — itu kontrol least privilege yang bekerja.")
        st.markdown("#### 10. Independent reference SQL  ·  11. Reference output")
        if is_trainer():
            st.code(Q.M22_REFERENCE_TOTAL, language="sql")
        else:
            st.caption("Teks SQL referensi hanya di Trainer Mode. Peserta melihat kriteria & angka pembanding.")
        ref = Q.run_readonly(Q.M22_REFERENCE_TOTAL)
        if ref["ok"]:
            st.write({"reference_claim_count": ref["rows"][0][0], "reference_total_claimed": ref["rows"][0][1]})
        st.markdown("#### 12. Comparison result (pratinjau — rumus sama dengan cek_m2)")
        cmp_ = Q.m22_basic(res)
        st.dataframe(pd.DataFrame(cmp_), hide_index=True, width="stretch")
        st.markdown("#### 13. PASS / FAIL (preview)")
        allp = all(r["Status"] == "PASS" for r in cmp_)
        st.markdown(S.label(S.SUCCESS if allp else S.FAILED) + " — pratinjau. Status resmi = cek.py di bawah.")
        st.markdown("#### 14. Explanation & rekomendasi")
        if allp:
            st.success("Grand total & kolom cocok. Lanjutkan ke tab ③ untuk pemeriksaan grain/per-group.")
        else:
            st.markdown("- Kolom harus dialias tepat `product_line`, `claim_count`, `total_claimed`.\n"
                        "- Filter tahun 2026 memakai `submission_date_key` (tanggal PENGAJUAN, bukan incident).\n"
                        "- Grain 1 baris per product_line; jangan join tabel fakta lain (fan-out).\n"
                        "- Minta AI memperbaiki dengan menyebut pesan error/petunjuk di atas; catat perubahannya.")
    st.markdown("---\n#### Status resmi dari checker (`cek.py M2` → `cek_m2()`)")
    exec_panel("cek_latihan", {"modul": "M2"}, key="m2_cek")
    rc = P.cek_result("M2")
    if rc:
        for lp in rc.get("laporan", []):
            for it in lp["items"]:
                st.markdown(f"{S.label(S.from_cek(it['status']))} {it['nama']}" + (f" — {it['detail']}" if it["detail"] else ""))
                if it["status"] == "GAGAL" and it["petunjuk"]:
                    st.caption(f"↳ petunjuk: {it['petunjuk']}")

with tab_pairs:
    st.caption("Sumber: 05_AI_Assisted_SQL/sql/wrong_vs_correct/ + pairs.yaml. Semua query dijalankan read-only sebagai "
               "msig_analyst. Peserta melihat SQL salah, output, selisih, dan penjelasan; SQL benar & referensi hanya "
               "Trainer Mode (catatan: file *_correct.sql ikut dalam paket peserta — lihat gap di dokumentasi).")
    pairs = Q.load_pairs()
    if st.button("▶ Jalankan semua pasangan (read-only)", key="pairs_run"):
        out = {}
        for p in pairs:
            w = Q.run_readonly(p["wrong_sql"], max_rows=10000)
            c = Q.run_readonly(p["correct_sql"], max_rows=10000)
            ref = Q.run_readonly(p["reference_sql"]) if p.get("reference_sql") else None
            out[p["id"]] = (w, c, ref)
        st.session_state["pairs_res"] = out
    pres = st.session_state.get("pairs_res", {})
    for p in pairs:
        with st.expander(f"Case {p['id']} — {p['title']}", expanded=False):
            st.markdown(f"**Business requirement / root cause:** {p.get('explanation', '')}")
            if p["id"] in PETUNJUK:
                st.caption(f"Dipakai di Latihan M2.3 — petunjuk: {PETUNJUK[p['id']]}")
            c1, c2 = st.columns(2)
            with c1:
                st.markdown("**Wrong SQL**")
                st.code(p["wrong_sql"], language="sql")
            with c2:
                st.markdown("**Correct SQL**")
                if is_trainer():
                    st.code(p["correct_sql"], language="sql")
                    if p.get("reference_sql"):
                        st.markdown("**Reference SQL (independen)**")
                        st.code(p["reference_sql"], language="sql")
                else:
                    st.info("🔒 Trainer Mode.")
            if p["id"] in pres:
                w, c, ref = pres[p["id"]]
                if p.get("expect_wrong_denied"):
                    st.markdown(f"Wrong: {'permission denied ✅ (diharapkan)' if not w['ok'] else 'TIDAK ditolak ❌'} — "
                                f"{w.get('error', '')}")
                    forb = set(p.get("forbidden_output_columns", []))
                    leak = forb & set(c.get("columns", [])) if c.get("ok") else set()
                    st.markdown(f"Correct: {'berjalan' if c['ok'] else c.get('error')} · kolom terlarang di output: "
                                f"{sorted(leak) or 'tidak ada ✅'}")
                else:
                    wv, cv = Q.check_value(w, p), Q.check_value(c, p)
                    rv = ref["rows"][0][0] if ref and ref.get("ok") else None
                    st.dataframe(pd.DataFrame([{"kolom dicek": p["check_column"], "wrong output": wv, "correct output": cv,
                                                "reference": rv, "difference (wrong − ref)": (wv - rv) if wv is not None and rv is not None else None,
                                                "correct = reference": S.SUCCESS if Q.near(cv, rv) else S.FAILED}]),
                                 hide_index=True, width="stretch")
            else:
                st.caption(f"{S.NOT_RUN} — klik 'Jalankan semua pasangan'.")
    exec_panel("sql_pairs", key="pairs_step06b")

with tab_limits:
    st.warning("**Batasan checker M2.2 yang ada (cek_m2):** hanya membandingkan GRAND TOTAL (sum claim_count, sum "
               "total_claimed) dan keberadaan kolom wajib. Checker BELUM menjamin: join type yang benar, grain yang "
               "benar, distribusi per product_line yang benar, tidak ada grup duplikat, interpretasi semantik yang benar. "
               "Contoh: SQL yang menukar angka antar product_line tetap LULUS bila totalnya sama.")
    st.markdown("**Enhanced validation (fitur terpisah, BUKAN bagian cek.py)** — expected per product_line dihitung "
                "independen dari business requirement:")
    if is_trainer():
        st.code(Q.M22_REFERENCE_GROUPS, language="sql")
    st.caption("Pemeriksaan: per-group reconciliation · grup hilang · grup ekstra · grup duplikat · kardinalitas.")
    if st.button("▶ Jalankan enhanced validation pada SQL M2.2 (read-only)", key="m2_enh"):
        f = M2 / ("kunci" if st.session_state.get("m2_src") == "kunci" and is_trainer() else "latihan") / "m2_sql_dari_ai.sql"
        st.session_state["m2_enh_res"] = Q.m22_enhanced(Q.run_readonly(f.read_text(encoding="utf-8") if f.exists() else ""))
    er = st.session_state.get("m2_enh_res")
    if er:
        st.dataframe(pd.DataFrame(er["checks"]), hide_index=True, width="stretch")
        if not er["per_group"].empty:
            st.dataframe(er["per_group"], hide_index=True, width="stretch")
    else:
        st.info(f"{S.label(S.NOT_RUN)}")
