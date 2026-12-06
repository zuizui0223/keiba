#!/usr/bin/env python3
"""Plot the frozen H1 primary contrast from its saved aggregate receipt."""
import argparse
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_RECEIPT = ROOT / "docs/evidence/historical-percentile-transport-20261206.json"
DEFAULT_STEM = ROOT / "docs/figures/historical-percentile-transport-20261206"
CATEGORIES = ("turf/short", "turf/middle", "dirt/short", "dirt/middle")
LABELS = ("Turf · short", "Turf · middle", "Dirt · short", "Dirt · middle")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--receipt", type=Path, default=DEFAULT_RECEIPT)
    parser.add_argument("--output-stem", type=Path, default=DEFAULT_STEM)
    args = parser.parse_args()
    receipt = json.loads(args.receipt.read_text(encoding="utf-8"))
    result = receipt["result"]
    if result["prior_replay"] != "PASS":
        raise ValueError("Original-result replay did not pass")
    primary = result["results"]["primary/all"]
    values = []
    for category in CATEGORIES:
        row = primary[category]
        if row["status"] != "DESCRIPTIVE_PERCENTILE_TRANSPORT":
            raise ValueError(f"Missing primary support: {category}")
        values.append(row["results"]["equal_context"]["winner_q90"])

    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11,
                         "svg.fonttype": "none", "svg.hashsalt": "h1-20261206"})
    fig, ax = plt.subplots(figsize=(10.7, 6.3), facecolor="white")
    fig.subplots_adjust(left=0.18, right=0.96, bottom=0.28, top=0.70)
    ink, muted, accent = "#172B3A", "#89939C", "#087E8B"
    ax.set_xlim(0, 100)
    ax.set_ylim(-0.55, 3.65)
    ax.set_xticks(range(0, 101, 10))
    ax.set_yticks([3, 2, 1, 0], LABELS)
    ax.tick_params(axis="both", length=0, colors=ink, pad=8)
    ax.set_axisbelow(True)
    ax.xaxis.grid(True, color="#E9EDF0", linewidth=0.8)
    ax.yaxis.grid(False)
    for spine in ax.spines.values():
        spine.set_visible(False)

    for y, value in zip([3, 2, 1, 0], values):
        early = value["early_threshold_early_percentile"]
        late = value["early_threshold_late_percentile"]
        delta = value["forward_change_pp"]
        ax.annotate("", xy=(late, y), xytext=(early, y),
                    arrowprops={"arrowstyle": "-|>", "color": accent,
                                "lw": 2.2, "mutation_scale": 14,
                                "shrinkA": 7, "shrinkB": 5})
        ax.scatter(early, y, s=72, facecolor="white", edgecolor=muted,
                   linewidth=1.8, zorder=4)
        ax.scatter(late, y, s=72, color=accent, edgecolor="white",
                   linewidth=0.8, zorder=4)
        ax.text(early, y+0.19, f"{early:.1f}", ha="center", va="bottom", color=muted)
        ax.text(late, y+0.19, f"{late:.1f}", ha="center", va="bottom", color=accent,
                fontweight="bold")
        ax.text((early+late)/2, y-0.21, f"{delta:.1f} pp", ha="center", va="top",
                color=accent, fontsize=10)

    ax.set_xlabel("Average percentile among race-winning speeds", labelpad=14, color=ink)
    fig.text(0.035, 0.955, "Earlier fast winning performances became less exceptional",
             fontsize=17, fontweight="bold", color=ink, va="top")
    fig.text(0.035, 0.897,
             "The same 2001–2005 winner-speed q90 threshold, evaluated in each period",
             fontsize=11.5, color=ink, va="top")
    handles = [Line2D([], [], color=muted, marker="o", mfc="white", mec=muted,
                       linestyle="none", markersize=7, label="2001–2005 distribution"),
               Line2D([], [], color=accent, marker="o", linestyle="none", markersize=7,
                       label="2016–2020 distribution")]
    fig.legend(handles=handles, loc="upper left", bbox_to_anchor=(0.025, 0.858),
               frameon=False, ncol=2, columnspacing=2.6, handletextpad=0.5)
    fig.text(0.035, 0.117,
             "68 matched contexts; 2,719 early / 2,546 late races. Equal context weights.\n"
             "Short: 1000–1400 m; middle: 1401–2000 m. Selected common support.\n"
             "Descriptive; no sampling intervals. Race performances, not individual horse ranks.",
             fontsize=10, color="#4A5D6A", va="top", linespacing=1.55)
    args.output_stem.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(args.output_stem.with_suffix(".png"), dpi=180, facecolor="white",
                metadata={"Description": "Frozen H1 primary q90 percentile transport; no uncertainty intervals"})
    fig.savefig(args.output_stem.with_suffix(".svg"), facecolor="white", metadata={"Date": None})
    plt.close(fig)


if __name__ == "__main__":
    main()
