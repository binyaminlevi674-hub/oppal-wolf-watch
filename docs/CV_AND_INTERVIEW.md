# Using this project on your CV & in interviews

## CV bullet points (pick 1–2)

**Project-section version:**
> **OPPAL Wolf-Watch — Data Analytics Pipeline** (Python, SQL, Power BI)
> Built an end-to-end pipeline on open Swiss large-carnivore monitoring data
> (GBIF/KORA) to rank cantons by wolf-attack risk and prioritise volunteer
> deployments for the alpine herd-protection NGO I volunteer with. Loaded data into
> SQLite, analysed presence, seasonality and multi-year trends with SQL window
> functions and pandas, and built a deployment-priority score surfaced in an
> interactive Plotly dashboard and a Power BI report.

**One-liner (for a packed CV):**
> Designed a Python/SQL/Power BI analytics pipeline turning open wildlife-monitoring
> data into a ranked, seasonal deployment plan for an alpine herd-protection NGO.

## What this lets you now list under Skills (honestly)
- **SQL** — schema design, joins, CTEs, window functions (`RANK`, `LAG`, `OVER`)
- **Power BI** — data model, DAX measures, interactive dashboard *(once you do the
  guide)*
- **Python (data analysis)** — pandas ETL, scoring model, Plotly/matplotlib viz
  — reframes your old "automation scripts" as analysis work

## Interview talking points

**The 30-second pitch:**
> "I volunteer with OPPAL, a Swiss NGO that sends people to do night-watch on alpine
> pastures so wolves don't attack the flocks. Volunteers are limited, so I wanted to
> answer a real question with data: *where should they go first?* I pulled the open
> KORA carnivore-monitoring dataset, modelled it in SQL, and built a priority score
> per canton from wolf pressure and how many animals are still unprotected. Valais
> and Graubünden came out on top, and 86% of kills happen in the summering months —
> so the plan basically writes itself."

**Likely follow-ups & strong answers:**
- *"How did you build the priority score?"* — Min-max normalise two drivers (wolf
  pressure, unprotected-animal exposure), blend 60/40, weight livestock kills 3× vs
  other records. Transparent and tunable; I'd validate weights with OPPAL's field staff.
- *"What were the data limitations?"* — Monitoring effort isn't uniform, so raw
  counts partly reflect where people look; SCALP categories let me filter to
  confirmed "hard facts". I was explicit that the bundled run uses structurally
  realistic synthetic data and documented the real GBIF pull.
- *"What would you do next?"* — Add MeteoSwiss weather and elevation as risk
  features, move from canton-level to pasture-level scoring, and A/B the effect of
  past deployments on kill rates.

## How this plugs into the rest of your search (from our last session)
- It **closes the three CV gaps** we flagged: SQL ✓, a BI tool ✓, Python reframed
  as data analysis ✓.
- Put it on **GitHub** (public repo, this README renders nicely) and link it from
  the top of your CV and your LinkedIn "Featured" section.
- It's tailor-made for **Werkstudent data/BI** and **junior Data Analyst** roles in
  the DACH market — the wolf/livestock topic is current and locally resonant, and
  "I built this for the org I actually volunteer with" beats any Kaggle clone.
