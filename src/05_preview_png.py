"""
05_preview_png.py
-----------------
Renders a static PNG of the dashboard (outputs/dashboard_preview.png) using
matplotlib. Useful as the README screenshot and for environments where the
Plotly static-image engine (Chrome/kaleido) isn't installed.
"""

import os
import sqlite3
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

BASE = os.path.join(os.path.dirname(__file__), "..")
DB = os.path.join(BASE, "data", "processed", "oppal.db")
PROC = os.path.join(BASE, "data", "processed")
OUT = os.path.join(BASE, "outputs", "dashboard_preview.png")

INK, ACCENT, WOLF, ALERT, PAPER = "#1c2321", "#7d4f2a", "#5b6c7d", "#a8431f", "#faf7f2"


def main():
    conn = sqlite3.connect(DB)
    obs = pd.read_sql("SELECT * FROM observations", conn)
    conn.close()
    presence = pd.read_csv(os.path.join(PROC, "presence_by_canton.csv"))
    season = pd.read_csv(os.path.join(PROC, "kill_seasonality.csv"))
    yearly = pd.read_csv(os.path.join(PROC, "wolf_expansion.csv"))
    pri = pd.read_csv(os.path.join(PROC, "deployment_priority.csv"))
    wolf = obs[(obs.species == "Wolf") & (obs.scalp_category == 1)]

    fig, ax = plt.subplots(2, 2, figsize=(13, 8.2))
    fig.patch.set_facecolor(PAPER)
    for a in ax.flat:
        a.set_facecolor(PAPER)
    fig.suptitle("OPPAL Wolf-Watch — where to deploy volunteer watch-nights",
                 fontsize=17, family="serif", color=INK, x=0.02, ha="left", y=0.98)

    # 1 map-ish scatter
    ax[0, 0].scatter(wolf.longitude, wolf.latitude, s=6, c=WOLF, alpha=0.5)
    ax[0, 0].set_title("Confirmed wolf records (lon/lat)", color=INK, loc="left")
    ax[0, 0].set_xlabel("longitude"); ax[0, 0].set_ylabel("latitude")

    # 2 priority
    top = pri.head(10).sort_values("priority_score")
    ax[0, 1].barh(top.canton, top.priority_score, color=ALERT)
    ax[0, 1].set_title("Deployment priority by canton (0-100)", color=INK, loc="left")

    # 3 seasonality
    ax[1, 0].bar(season.month_name, season.kill_events, color=ACCENT)
    ax[1, 0].set_title("Wolf livestock-kills by month", color=INK, loc="left")
    ax[1, 0].tick_params(axis="x", rotation=45)

    # 4 expansion
    ax[1, 1].plot(yearly.year, yearly.records, "-o", color=WOLF, markerfacecolor=ALERT)
    ax[1, 1].set_title("Confirmed wolf records per year", color=INK, loc="left")

    for a in ax.flat:
        for s in ["top", "right"]:
            a.spines[s].set_visible(False)
        a.tick_params(colors=INK)
    plt.tight_layout(rect=[0, 0, 1, 0.96])
    plt.savefig(OUT, dpi=140, facecolor=PAPER)
    print(f"Preview written -> {OUT}")


if __name__ == "__main__":
    main()
