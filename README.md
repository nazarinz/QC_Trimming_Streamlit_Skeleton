# QC Trimming Cabin — Streamlit Skeleton

This is a ready-to-run skeleton for digitizing QC inspections (Trimming Cabin — ISUZU Traga).

## Features
- Multipage app:
  - **Form Inspeksi**: scan/enter VIN, shift, inspector; dynamic checklist (OK/NG). If NG → choose defect, severity, and upload photo. Saves to SQLite.
  - **Rekap Harian**: date filter, FPY, top defects (Pareto), export Daily Excel.
  - **Rekap Bulanan**: month selector, FPY trend, Pareto, export Monthly Excel.
  - **Master Data**: manage checklist, parts, and defect catalogs (CSV import/export).
- Photo uploads saved under `uploads/YYYY/MM/DD/` and linked in DB.
- Simple, extensible SQLite schema (see `utils/db.py`).

## Quick Start
```bash
pip install -r requirements.txt
streamlit run app.py
```

## Master Data CSVs
Templates are in `data/sample_master/`.
