"""Charts for the notebook and README."""

from __future__ import annotations

import matplotlib.pyplot as plt
from matplotlib import font_manager
import pandas as pd

from hygiene import LANDMARKS

GREEN = "#3c7a5a"
RED = "#b8432f"
GREY = "#b5b5b5"
INK = "#2b2b2b"

def _font() -> str:
    """Arial if the computer has it (or its look-alike on Linux), otherwise the default."""
    installed = {f.name for f in font_manager.fontManager.ttflist}
    return next((f for f in ("Arial", "Liberation Sans") if f in installed), "DejaVu Sans")


plt.rcParams.update(
    {
        "font.family": [_font(), "DejaVu Sans"],
        "font.size": 10,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.titleweight": "bold",
        "axes.titlelocation": "left",
        "axes.axisbelow": True,
        "figure.dpi": 110,
        "savefig.bbox": "tight",
    }
)


def rating_map(df: pd.DataFrame):
    """Every rated place as a dot: grey for 3 to 5, red for 0 to 2."""
    located = df.dropna(subset=["latitude", "longitude"])
    ok, low = located[~located["low_rating"]], located[located["low_rating"]]
    fig, ax = plt.subplots(figsize=(8, 8))
    ax.scatter(ok["longitude"], ok["latitude"], s=3, color=GREY, alpha=0.6, linewidths=0, label="Rated 3 to 5")
    ax.scatter(low["longitude"], low["latitude"], s=5, color=RED, alpha=0.75, linewidths=0, label="Rated 0 to 2")
    for name in ("UEL Docklands campus", "UEL Stratford campus"):
        lat, lon = LANDMARKS[name]
        ax.scatter(lon, lat, marker="*", s=220, color=INK, edgecolor="white", zorder=5)
        ax.annotate(name, (lon, lat), xytext=(8, -4), textcoords="offset points", fontsize=9, color=INK)
    ax.set_aspect(1 / 0.62)  # roughly correct for London's latitude
    ax.set_xticks([])
    ax.set_yticks([])
    for side in ("left", "bottom"):
        ax.spines[side].set_visible(False)
    ax.set_title(f"{len(located):,} food businesses in five East London boroughs")
    ax.legend(loc="lower left", frameon=False, markerscale=3)
    return fig


def group_bars(table: pd.DataFrame, title: str):
    """Horizontal bars: % rated 0 to 2 for each group, worst at the top."""
    t = table.sort_values("pct_rated_0_to_2")
    fig, ax = plt.subplots(figsize=(8, 0.38 * len(t) + 1))
    ax.barh(t.index, t["pct_rated_0_to_2"], color=RED, height=0.6)
    for y, (value, n) in enumerate(zip(t["pct_rated_0_to_2"], t["places"])):
        ax.text(value + 0.3, y, f"{value:.0f}%  ({n:,} places)", va="center", fontsize=8.5, color="#555")
    ax.set_xlabel("% rated 0, 1 or 2")
    ax.set_xlim(0, t["pct_rated_0_to_2"].max() * 1.35)
    ax.grid(axis="x", color="#e6e6e6")
    ax.set_title(title)
    return fig


def inspection_age(df: pd.DataFrame):
    bins = [0, 1, 2, 3, 20]
    labels = ["Under 1 year", "1 to 2 years", "2 to 3 years", "Over 3 years"]
    g = df.groupby(pd.cut(df["years_since_inspection"], bins, labels=labels, include_lowest=True), observed=True)
    pct_low = g["low_rating"].mean() * 100
    fig, ax = plt.subplots(figsize=(7, 3.6))
    ax.bar(pct_low.index.astype(str), pct_low.values, color=RED, width=0.55)
    for x, v in enumerate(pct_low.values):
        ax.text(x, v + 0.3, f"{v:.0f}%", ha="center", fontsize=9)
    ax.set_ylabel("% rated 0, 1 or 2")
    ax.set_xlabel("Time since last inspection")
    ax.grid(axis="y", color="#e6e6e6")
    ax.set_title("Low ratings are mostly recent")
    return fig
