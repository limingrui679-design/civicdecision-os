"""Render the study figure from committed outputs (requires matplotlib)."""

import csv
from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, Normalize

HERE = Path(__file__).resolve().parent
mpl.rcParams.update(
    {
        "svg.hashsalt": "evidence-v1",
        "svg.fonttype": "path",
        "font.family": "DejaVu Sans",
        "font.size": 10,
        "axes.edgecolor": "#c4ccca",
        "axes.labelcolor": "#263a3d",
        "text.color": "#192e32",
        "xtick.color": "#45585c",
        "ytick.color": "#45585c",
    }
)
TEAL = "#08796d"
BLUE = "#315e91"
RUST = "#a2472b"


with (HERE / "frontier.csv").open() as file:
    data = list(csv.DictReader(file))
fig, axes = plt.subplots(1, 2, figsize=(10.0, 4.6))
fig.subplots_adjust(left=0.085, right=0.98, top=0.70, bottom=0.22, wspace=0.26)
fig.suptitle(
    "What service radius meets both coverage goals?",
    x=0.028,
    y=0.97,
    ha="left",
    fontsize=20,
    fontweight="bold",
)
fig.text(
    0.03,
    0.86,
    "Minimum centroid radius (km)  /  Suffolk County ten-tract sample  /  40 budget and "
    "target combinations",
    fontsize=10,
)
cm = LinearSegmentedColormap.from_list("reach", ["#eef6f0", "#a0d3bc", "#337e76", "#16464d"])
norm = Normalize(vmin=0, vmax=max(float(r["min_radius_km"]) for r in data))
overall = [0, 0.5, 0.75, 0.9]
priority = [0.5, 0.6, 0.75, 0.9, 1.0]
for idx, (ax, k) in enumerate(zip(axes, [1, 2], strict=True)):
    matrix = {
        (float(r["overall_target"]), float(r["priority_target"])): float(r["min_radius_km"])
        for r in data
        if int(r["max_sites"]) == k
    }
    vals = [[matrix[o, p] for p in priority] for o in overall]
    ax.imshow(vals, cmap=cm, norm=norm, aspect="auto")
    for i, row in enumerate(vals):
        for j, x in enumerate(row):
            ax.text(
                j,
                i,
                f"{x:.2f}",
                ha="center",
                va="center",
                fontweight="bold",
                color="white" if norm(x) > 0.58 else "#152e32",
            )
    ax.set(
        title=f"Up to {k} " + ("site" if k == 1 else "sites"),
        xticks=range(5),
        yticks=range(4),
        xticklabels=["50%", "60%", "75%", "90%", "100%"],
        yticklabels=["0%", "50%", "75%", "90%"],
        xlabel="Priority-group coverage target",
        ylabel="Overall target" if idx == 0 else "",
    )
    ax.title.set_weight("bold")
    ax.tick_params(length=0)
    for spine in ax.spines.values():
        spine.set_visible(False)
fig.text(
    0.03,
    0.05,
    "Transport-need proxy derived from CDC PLACES. Priority group = the three tracts with "
    "highest prevalence. Distances use tract centroids.",
    fontsize=8,
)
output = HERE / "frontier.svg"
fig.savefig(output, metadata={"Date": None})
title = "Minimum radius for Suffolk coverage targets"
description = (
    "With targets of 75 percent overall and 60 percent priority, one modeled "
    "site needs a 1.41 km radius, or two sites 1.09 km. Each heatmap cell has "
    "its numeric result. "
)
svg = output.read_text().replace(
    "<svg ", '<svg role="img" aria-labelledby="chart-title chart-desc" ', 1
)
end = svg.index(">", svg.index("<svg ")) + 1
labels = (
    f'<title id="chart-title">{title}</title>\n<desc id="chart-desc">{description.strip()}</desc>\n'
)
svg = svg[:end] + "\n" + labels + svg[end:]
output.write_text("\n".join(line.rstrip() for line in svg.splitlines()) + "\n")
