# Building the dashboard in Power BI

The Python/Plotly dashboard already runs, but rebuilding it once in **Power BI
Desktop** (free) lets you add Power BI to your CV honestly *and* gives you a `.pbix`
you can screenshot. It takes ~1–2 hours the first time. Everything below uses the
tidy CSVs that `src/03_analyze.py` writes to `data/processed/`.

## 0. Setup
- Download **Power BI Desktop** (free, Microsoft Store or microsoft.com/power-bi).
- Run the pipeline first so the CSVs exist:
  `python src/01_get_data.py && python src/02_build_database.py && python src/03_analyze.py`

## 1. Load the data
`Home ▸ Get data ▸ Text/CSV` and import each of these from `data/processed/`:
- `fact_observations.csv`  (grain: one carnivore record)
- `deployment_priority.csv`  (one row per canton — the ranking)
- `kill_seasonality.csv`
- `wolf_expansion.csv`
- `presence_by_canton.csv`

In **Transform Data (Power Query)**: set `year`, `month`, `n_individuals`,
`scalp_category` to whole number; `latitude`/`longitude` to decimal;
`priority_score` to decimal. Click **Close & Apply**.

## 2. Model
You can report off the single tables directly. For a tidy model, mark
`deployment_priority[canton]` as a lookup and relate `fact_observations[canton]`
to it (many-to-one). Not required for this dashboard.

## 3. Measures (DAX)
Create a few measures (`Modeling ▸ New measure`):
```DAX
Confirmed Wolf Records =
CALCULATE(COUNTROWS('fact_observations'),
    'fact_observations'[species] = "Wolf",
    'fact_observations'[scalp_category] = 1)

Livestock Kills =
CALCULATE(COUNTROWS('fact_observations'),
    'fact_observations'[species] = "Wolf",
    'fact_observations'[observation_type] = "livestock_kill")

Summer Kill Share =
DIVIDE(
    CALCULATE([Livestock Kills], 'fact_observations'[month] IN {6,7,8,9}),
    [Livestock Kills])
```

## 4. Build the 4 visuals (mirror the Plotly layout)
1. **Map** — `Map` visual: Latitude = `latitude`, Longitude = `longitude`,
   filter `species = Wolf` and `scalp_category = 1`. Bubble size = count.
2. **Priority ranking** — `Clustered bar chart`: Axis = `canton`,
   Value = `priority_score` from `deployment_priority`, sort descending.
   Conditional formatting → red scale so high priority pops.
3. **Seasonality** — `Column chart`: Axis = `month_name` (from `kill_seasonality`),
   Value = `kill_events`. Sort by month number.
4. **Expansion** — `Line chart`: Axis = `year`, Value = `records`
   (from `wolf_expansion`).

Add **slicers** for `canton` and `year` (off `fact_observations`) so the whole
page is interactive — this is the bit that impresses in an interview.

## 5. Polish
- Title the page "OPPAL Wolf-Watch — deployment priority".
- Add 3 **Card** visuals up top: `[Confirmed Wolf Records]`, `[Livestock Kills]`,
  `[Summer Kill Share]` (format as %).
- Use one accent colour (a terracotta/earth tone reads well for this topic).
- `File ▸ Export ▸ PDF` or screenshot for your portfolio; save the `.pbix` to the repo.

## What to say about it
> "I built the same dashboard twice — once in Python/Plotly for reproducibility in
> the pipeline, and once in Power BI with DAX measures and slicers for stakeholders
> who want to explore it themselves."

That single sentence demonstrates Python **and** Power BI **and** that you think
about who consumes the output.
