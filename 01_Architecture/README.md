# 01_Architecture — Arsitektur Platform (M1 Data Engineering Fundamentals)

> Semua data, skenario, dan arsitektur bersifat **SYNTHETIC** untuk training. Bukan representasi sistem, data, atau kebijakan produksi MSIG Life.

| Dokumen | Isi |
|---|---|
| [architecture_overview.md](architecture_overview.md) | Layered architecture, tiga peran AI, apa yang *bukan* AI |
| [erd.md](erd.md) | ERD schema `source` (operational simulation) |
| [star_schema.md](star_schema.md) | Star schema `warehouse`, grain, pencegahan double counting, data marts |
| [data_flow_and_security_boundaries.md](data_flow_and_security_boundaries.md) | Role least-privilege per stage, secure AI workflow |
| [deployment_topology.md](deployment_topology.md) | Topologi yang benar-benar dijalankan (native) vs Docker vs Supabase vs Cloud Composer |

Official output M1: **Pipeline architecture overview** → [architecture_overview.md](architecture_overview.md).
