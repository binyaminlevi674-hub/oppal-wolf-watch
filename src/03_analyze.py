"""
03_analyze.py
-------------
Reads the SQLite database, runs the analysis in pandas (mirroring sql/analysis.sql),
exports tidy CSVs to data/processed/ for the Power BI dashboard, and prints the
headline findings. This is the "analysis + reporting" layer of the pipeline.
"""

import os
import sqlite3
import numpy as np
import pandas as pd

BASE = os.path.join(os.path.dirname(__file__), "..")
DB = os.path.join(BASE, "data", "processed", "oppal.db")
OUT = os.path.join(BASE, "data", "processed")

MONTHS = {1: "Jan", 2: "Feb", 3: "Mar", 4: "Apr", 5: "May", 6: "Jun",
          7: "Jul", 8: "Aug", 9: "Sep", 10: "Oct", 11: "Nov", 12: "Dec"}


def minmax(s: pd.Series) -> pd.Series:
    rng = s.max() - s.min()
    return (s - s.min()) / rng if rng else s * 0.0


def main():
    conn = sqlite3.connect(DB)
    obs = pd.read_sql("SELECT * FROM observations", conn)
    past = pd.read_sql("SELECT * FROM pastures", conn)
    conn.close()

    wolf = obs[obs.species == "Wolf"].copy()

    # --- presence by canton (hard facts) ---
    presence = (wolf[wolf.scalp_category == 1]
                .groupby("canton").size()
                .rename("confirmed_records").reset_index()
                .sort_values("confirmed_records", ascending=False))
    presence["pct_national"] = (100 * presence.confirmed_records
                                / presence.confirmed_records.sum()).round(1)

    # --- seasonality of kills ---
    kills = wolf[wolf.observation_type == "livestock_kill"]
    season = (kills.groupby("month").size().rename("kill_events")
              .reindex(range(1, 13), fill_value=0).reset_index())
    season["month_name"] = season.month.map(MONTHS)

    # --- yearly expansion ---
    yearly = (wolf[wolf.scalp_category.isin([1, 2])]
              .groupby("year").size().rename("records").reset_index())
    yearly["yoy_pct"] = (100 * yearly.records.pct_change()).round(1)

    # --- deployment priority score (per canton) ---
    pressure = (wolf[wolf.scalp_category.isin([1, 2])]
                .assign(w=lambda d: np.where(
                    d.observation_type == "livestock_kill", 3, 1))
                .groupby("canton").w.sum().rename("wolf_pressure"))
    exposure = (past.assign(unprot=lambda d: np.where(
                    d.herd_protection.isin(["none", "fence"]), d.n_animals, 0))
                .groupby("canton")
                .agg(pasture_count=("pasture_id", "size"),
                     animals_unprotected=("unprot", "sum"),
                     animals_total=("n_animals", "sum")))
    pri = exposure.join(pressure).fillna({"wolf_pressure": 0}).reset_index()
    pri["n_pressure"] = minmax(pri.wolf_pressure)
    pri["n_exposure"] = minmax(pri.animals_unprotected)
    pri["priority_score"] = (100 * (0.6 * pri.n_pressure
                                    + 0.4 * pri.n_exposure)).round(1)
    pri = pri.sort_values("priority_score", ascending=False).reset_index(drop=True)
    pri["priority_rank"] = pri.index + 1

    # --- export tidy tables for Power BI / Tableau ---
    os.makedirs(OUT, exist_ok=True)
    obs.to_csv(os.path.join(OUT, "fact_observations.csv"), index=False)
    presence.to_csv(os.path.join(OUT, "presence_by_canton.csv"), index=False)
    season.to_csv(os.path.join(OUT, "kill_seasonality.csv"), index=False)
    yearly.to_csv(os.path.join(OUT, "wolf_expansion.csv"), index=False)
    pri.to_csv(os.path.join(OUT, "deployment_priority.csv"), index=False)

    # --- print headline findings ---
    print("\n" + "=" * 60)
    print("HEADLINE FINDINGS")
    print("=" * 60)
    top = pri.iloc[0]
    print(f"\n1. Wolf presence is concentrated: top 3 cantons hold "
          f"{presence.pct_national.head(3).sum():.0f}% of confirmed records.")
    peak = season.loc[season.kill_events.idxmax()]
    summer = season[season.month.isin([6, 7, 8, 9])].kill_events.sum()
    print(f"2. Livestock kills peak in {peak.month_name}; "
          f"{100*summer/season.kill_events.sum():.0f}% fall in Jun-Sep "
          f"(the summering season).")
    g = yearly.dropna().yoy_pct.mean()
    print(f"3. Confirmed wolf records grew on average {g:.0f}%/year over the period.")
    print(f"4. TOP DEPLOYMENT PRIORITY: {top.canton} "
          f"(score {top.priority_score}, {int(top.animals_unprotected)} "
          f"unprotected animals, wolf pressure {int(top.wolf_pressure)}).")
    print("\nTop 5 cantons to deploy volunteer watch-nights:")
    print(pri[["priority_rank", "canton", "priority_score",
               "wolf_pressure", "animals_unprotected"]].head(5).to_string(index=False))
    print(f"\nProcessed CSVs written to {OUT}/ (ready for Power BI).")


if __name__ == "__main__":
    main()
