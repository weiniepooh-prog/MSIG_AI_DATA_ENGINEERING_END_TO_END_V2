# 18_Presentation_Tools — membangun ulang & QA deck M1–M8

Deck `.pptx` di `18_M1_Presentation` … `18_M8_Presentation` dibangun ulang secara reproducible:

```
18_Mx_Presentation/build/baseline/<deck>.pptx   ← salinan deck sebelum enhancement (jangan diubah)
18_Mx_Presentation/build/build_Mx.py            ← semua koreksi teks/notes + slide baru
18_Mx_Presentation/<deck>.pptx                  ← output resmi (ditimpa setiap build)
```

Edit manual di PowerPoint akan hilang saat build berikutnya. Ubah `build_Mx.py`, lalu jalankan ulang.

## Prasyarat

- `python3` dengan `python-pptx` ≥ 1.0 (`python3 -m pip install python-pptx`). Tidak memakai `.venv` project.
- Untuk render/visual QA: macOS, Microsoft PowerPoint, dan `pdftoppm` (poppler: `brew install poppler`).
- Tutup deck yang sedang dibuka di PowerPoint sebelum build (file kunci `~$<deck>.pptx`), karena PowerPoint bisa
  menimpa hasil build saat file disimpan.

## Perintah (working dir: repo root)

```bash
python3 18_Mx_Presentation/build/build_Mx.py                       # build deck modul x
python3 18_Presentation_Tools/lint_deck.py 18_Mx_Presentation/*.pptx # cek statis (ERROR harus 0)
python3 18_Presentation_Tools/render_deck.py 18_Mx_Presentation/<deck>.pptx --out /tmp/render_mx
```

`lint_deck.py` memeriksa shape di luar kanvas, perkiraan overflow, font kecil, notes kosong, pola kunci jawaban di
notes, dan path file project yang tidak ada. Hasilnya heuristik, jadi tetap render dan lihat setiap PNG.
`render_deck.py` menyalin deck, mengekspornya ke PDF lewat PowerPoint, lalu memecahnya menjadi PNG per slide. File
asli tidak dibuka.

## Konvensi (msig_deck.py)

- Teks slide berbahasa English; speaker notes dan Markdown pendukung berbahasa Indonesia.
- Bentuk node diagram: database = silinder, script = kotak bulat teal, config = kertas amber, model = hexagon ungu,
  service = kotak hijau bergaris tebal, scheduled task = predefined-process, human decision = diamond merah,
  file = dokumen, UI = garis putus-putus. Tambahkan `add_legend` pada setiap diagram.
- Chip konteks eksekusi: TERMINAL / CLI, VS CODE, DATABASE CLIENT, STREAMLIT UI, AIRFLOW UI, PROMETHEUS UI, GRAFANA UI.
- Tag evidence: ACTUAL EVIDENCE, ILLUSTRATIVE EXAMPLE, SIMULATED RESULT, EXPECTED OUTPUT. Jangan dicampur.
- **Speaker notes ikut paket peserta** (`17_Praktikum/buat_paket_peserta.py` hanya mengecualikan file `*Trainer*`,
  `*Presentation_QA*`, `*Question_Bank*`, `*Evaluation_Scorecard*`). Jawaban knowledge check dan kunci praktikum
  ditaruh di Trainer guide, bukan di notes.
