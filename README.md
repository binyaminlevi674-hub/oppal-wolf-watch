# 🐺 OPPAL Wolf-Watch — a data pipeline for deploying alpine herd-protection volunteers

**Where and when should a limited number of volunteer watch-nights be deployed to prevent the most wolf attacks on Swiss alpine flocks?**

[OPPAL](https://oppal.ch) (Organisation pour la Protection des Alpages) is a Swiss
association I volunteer with. It sends trained volunteers to do **night surveillance
on summer pastures** — a permanent human presence deters wolves from attacking
flocks, easing the conflict between large-carnivore conservation and pastoral
farming. Volunteers are scarce, so *where* they go matters.

This project is an end-to-end data-analytics pipeline that turns open
large-carnivore monitoring data into a **ranked deployment plan**: which cantons
carry the highest combination of wolf pressure and unprotected livestock.

![dashboard](outputs/dashboard_preview.png)

---

## What it does

```
 Open data  ──►  SQLite (SQL)  ──►  pandas analysis  ──►  dashboard + priority list
  (GBIF/KORA)      schema+ETL        scoring model         Plotly HTML / Power BI
```

1. **Ingest** large-carnivore observations (wolf/lynx/bear), alpine-pasture
   records, and OPPAL deployments. Real data comes from the **KORA Larger
   Carnivores Monitoring Program**, published via GBIF
   ([doi.org/10.15468/5ktxhj](https://doi.org/10.15468/5ktxhj)); a realistic
   synthetic generator mirrors the schema so the repo runs fully offline.
2. **Load** the CSVs into a **SQLite** database against a defined schema.
3. **Analyse** in **SQL** and **pandas**: presence by canton, kill seasonality,
   multi-year expansion, and a **deployment-priority score** blending wolf
   pressure (60%) with unprotected-livestock exposure (40%).
4. **Visualise** with an interactive **Plotly** dashboard and a parallel
   **Power BI** build (same processed CSVs).

## Headline findings (on the included data)

- Wolf presence is **highly concentrated** — the top three cantons (Valais,
  Graubünden, Ticino) hold ~2/3 of confirmed records, matching the real Swiss
  hotspots.
- **~86% of livestock kills fall in June–September**, the alpine summering season —
  so watch-nights should be concentrated there.
- Confirmed wolf records grew **~17%/year**, quantifying the expansion that drives
  OPPAL's workload.
- **Top deployment priority: Valais, then Graubünden** — high wolf pressure *and*
  the most unprotected animals.

## Run it

```bash
pip install -r requirements.txt

python src/01_get_data.py          # synthetic data (offline, reproducible)
# or: python src/01_get_data.py --source gbif   # real KORA data via pygbif
python src/02_build_database.py    # build SQLite DB from CSVs
python src/03_analyze.py           # run analysis, export CSVs, print findings
python src/04_dashboard.py         # build outputs/dashboard.html
python src/05_preview_png.py       # build outputs/dashboard_preview.png
```

Then open `outputs/dashboard.html` in any browser, or build the Power BI version
following [`powerbi/POWERBI_GUIDE.md`](powerbi/POWERBI_GUIDE.md).

## Tech

`Python` · `pandas` · `SQL (SQLite)` · `Plotly` · `matplotlib` · `Power BI`

## Repo layout

```
src/        ingestion, ETL, analysis, dashboard scripts (numbered run order)
sql/        schema.sql + analysis.sql (CTEs, joins, window functions)
data/       raw/ (generated)  ·  processed/ (SQLite DB + tidy CSVs for BI)
outputs/    dashboard.html + preview PNG
powerbi/    step-by-step guide to rebuild the dashboard in Power BI
docs/       CV bullets + interview talking points
```

## Notes & honesty

The bundled data is **synthetic but structurally realistic** (Swiss cantons, the
five federal wolf-management compartments, plausible coordinates, SCALP reliability
categories, summering-season kill patterns), so the pipeline is fully reproducible
without an internet pull. The `--source gbif` path documents exactly how to swap in
the real KORA records. The priority score is a transparent, tunable weighting — not
a claim of operational ground truth — intended to demonstrate the analysis workflow.

---

*Built by Binyamin Levi · MSc Artificial Intelligence, JKU Linz · OPPAL volunteer.*
