"""
04_dashboard.py
---------------
Builds an interactive HTML dashboard (outputs/dashboard.html) from the processed
tables: a map of wolf records, the deployment-priority ranking, kill seasonality,
and the multi-year wolf expansion. Open the HTML in any browser; no server needed.

This is the "runs today" dashboard. The same processed CSVs also feed the Power BI
build documented in powerbi/POWERBI_GUIDE.md, so the project ships both.
"""

import os
import sqlite3
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

BASE = os.path.join(os.path.dirname(__file__), "..")
DB = os.path.join(BASE, "data", "processed", "oppal.db")
PROC = os.path.join(BASE, "data", "processed")
OUT = os.path.join(BASE, "outputs", "dashboard.html")

INK = "#1c2321"
ACCENT = "#7d4f2a"      # earth / pasture brown
WOLF = "#5b6c7d"        # slate
ALERT = "#a8431f"       # terracotta alert
PAPER = "#faf7f2"


def main():
    conn = sqlite3.connect(DB)
    obs = pd.read_sql("SELECT * FROM observations", conn)
    conn.close()
    presence = pd.read_csv(os.path.join(PROC, "presence_by_canton.csv"))
    season = pd.read_csv(os.path.join(PROC, "kill_seasonality.csv"))
    yearly = pd.read_csv(os.path.join(PROC, "wolf_expansion.csv"))
    pri = pd.read_csv(os.path.join(PROC, "deployment_priority.csv"))

    wolf = obs[obs.species == "Wolf"]

    fig = make_subplots(
        rows=2, cols=2,
        specs=[[{"type": "scattergeo"}, {"type": "bar"}],
               [{"type": "bar"}, {"type": "scatter"}]],
        subplot_titles=(
            "Confirmed wolf records across Switzerland",
            "Deployment priority by canton (score 0-100)",
            "Wolf livestock-kills by month",
            "Confirmed wolf records per year",
        ),
        vertical_spacing=0.13, horizontal_spacing=0.08,
    )

    # 1) geo scatter of wolf records
    wf = wolf[wolf.scalp_category == 1]
    fig.add_trace(go.Scattergeo(
        lon=wf.longitude, lat=wf.latitude, mode="markers",
        marker=dict(size=4, color=WOLF, opacity=0.55),
        name="wolf record", hoverinfo="skip"), row=1, col=1)
    fig.update_geos(scope="europe", center=dict(lat=46.8, lon=8.2),
                    projection_scale=11, showcountries=True,
                    landcolor="#ece5da", countrycolor="#cbbfae",
                    bgcolor="rgba(0,0,0,0)", row=1, col=1)

    # 2) priority bar (top 10)
    top = pri.head(10).sort_values("priority_score")
    fig.add_trace(go.Bar(
        x=top.priority_score, y=top.canton, orientation="h",
        marker_color=ALERT, name="priority"), row=1, col=2)

    # 3) seasonality
    fig.add_trace(go.Bar(
        x=season.month_name, y=season.kill_events,
        marker_color=ACCENT, name="kills"), row=2, col=1)

    # 4) yearly expansion
    fig.add_trace(go.Scatter(
        x=yearly.year, y=yearly.records, mode="lines+markers",
        line=dict(color=WOLF, width=3),
        marker=dict(size=7, color=ALERT), name="records/yr"), row=2, col=2)

    fig.update_layout(
        title=dict(
            text="OPPAL Wolf-Watch &mdash; where to deploy volunteer watch-nights",
            font=dict(size=22, color=INK, family="Georgia, serif"), x=0.01),
        showlegend=False, height=820, paper_bgcolor=PAPER, plot_bgcolor=PAPER,
        font=dict(family="Helvetica, Arial, sans-serif", color=INK, size=12),
        margin=dict(t=90, b=40, l=40, r=40),
    )
    fig.update_xaxes(gridcolor="#e6ddd0"); fig.update_yaxes(gridcolor="#e6ddd0")

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    fig.write_html(OUT, include_plotlyjs="cdn")
    # also a static PNG preview if kaleido is available
    try:
        fig.write_image(os.path.join(BASE, "outputs", "dashboard_preview.png"),
                        width=1300, height=820, scale=2)
    except Exception:
        pass
    print(f"Dashboard written -> {OUT}")


if __name__ == "__main__":
    main()
