"""Draw the README figures from the saved report tables."""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).parent
REPORTS, FIGURES = ROOT / "reports", ROOT / "reports" / "figures"
BLUE, ORANGE, AQUA, GREY = "#257de0", "#f47230", "#00b894", "#b8b8b8"
INK, MUTED, GRID = "#191919", "#666666", "#e6e6e6"
plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 10, "text.color": INK, "axes.labelcolor": MUTED,
    "xtick.color": MUTED, "ytick.color": INK, "axes.edgecolor": GRID, "axes.spines.top": False,
    "axes.spines.right": False, "axes.spines.left": False, "axes.grid": False, "grid.color": GRID,
    "grid.linewidth": 0.8, "axes.axisbelow": True, "axes.titlesize": 12, "axes.titleweight": "bold",
    "axes.titlelocation": "left", "axes.titlepad": 14, "legend.frameon": False, "savefig.dpi": 160,
    "xtick.major.size": 0, "ytick.major.size": 0, "text.parse_math": False,
})


def save(fig, name):
    FIGURES.mkdir(parents=True, exist_ok=True)
    fig.savefig(FIGURES / name, bbox_inches="tight", facecolor="white", metadata={"Software": None})
    plt.close(fig)


def closure_cost():
    t = pd.read_csv(REPORTS / "route_criticality.csv")
    t = t[t["increase"] > 0.5].sort_values("increase_pct")
    nodes = pd.read_csv(ROOT / "data" / "nodes.csv").set_index("node")["location"]
    labels = [" to ".join(nodes[n] for n in r.split("->")) for r in t["route"]]
    t["increase_pct"] = 100 * t["increase"] / (t["cost"] - t["increase"])
    fig, ax = plt.subplots(figsize=(8, 4.6))
    ax.barh(labels, t["increase_pct"], color=BLUE, height=0.62)
    for i, v in enumerate(t["increase_pct"]):
        ax.text(v + 0.12, i, f"+{v:.1f}%", va="center")
    ax.set(title="Cost increase if one route closes", xticks=[])
    ax.spines["bottom"].set_visible(False)
    ax.margins(x=0.1)
    save(fig, "closure_cost.png")


def flow_plan():
    nodes = pd.read_csv(ROOT / "data" / "nodes.csv")
    column = {"plant": 0, "hub": 1, "retail": 2}
    pos = {}
    for kind, g in nodes.groupby("type"):
        n = len(g)
        for i, node in enumerate(g["node"]):
            pos[node] = (column[kind], 0.5 if n == 1 else 1 - (i + (0.8 if kind == "hub" else 0)) / (n - 1 + (1.6 if kind == "hub" else 0)))
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.8))
    for ax, name, title in ((axes[0], "base_flows.csv", "Base plan"),
                            (axes[1], "disrupted_flows.csv", "Ballarat-Truganina and Dandenong-Traralgon closed")):
        flows = pd.read_csv(REPORTS / name)
        for f in flows.itertuples():
            (x0, y0), (x1, y1) = pos[f.origin], pos[f.destination]
            ax.plot([x0, x1], [y0, y1], color=BLUE, lw=f.units / 35, alpha=0.55, solid_capstyle="round", zorder=1)
        for row in nodes.itertuples():
            x, y = pos[row.node]
            ax.scatter(x, y, s=90, color=INK, edgecolor="white", linewidth=2, zorder=3)
            side = {"plant": ("right", -0.06), "hub": ("center", 0), "retail": ("left", 0.06)}[row.type]
            ax.text(x + side[1], y + (0.055 if row.type == "hub" else 0), row.location, ha=side[0],
                    va="bottom" if row.type == "hub" else "center", zorder=4,
                    bbox={"facecolor": "white", "edgecolor": "none", "pad": 1.5, "alpha": 0.85} if row.type == "hub" else None)
        ax.set_title(f"{title}: ${flows['cost'].sum():,.0f}", fontsize=10.5)
        ax.set(xlim=(-0.55, 2.6), ylim=(-0.08, 1.12))
        ax.axis("off")
    fig.text(0.5, 0.02, "Line width shows units shipped. Plants on the left, hubs in the middle, retail on the right.",
             ha="center", color=MUTED)
    save(fig, "flow_plan.png")


if __name__ == "__main__":
    closure_cost()
    flow_plan()
