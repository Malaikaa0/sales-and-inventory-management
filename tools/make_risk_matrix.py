"""
Generate the 5x5 Risk Matrix heatmap PNG for docs/risk-register.md.

Plots PR-01..PR-08 and PJ-01..PJ-02 on a 1-5 Likelihood x 1-5 Impact grid.
"""
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import Patch, Rectangle

BASE_DIR = Path(__file__).resolve().parents[1]
OUT_PATH = BASE_DIR / "reports" / "risk-matrix-5x5.png"

# (ID, Likelihood 1..5, Impact 1..5)
RISKS = [
    ("PR-01", 3, 5),
    ("PR-02", 3, 5),
    ("PR-03", 3, 5),
    ("PR-04", 4, 4),
    ("PR-05", 4, 3),
    ("PR-06", 3, 3),
    ("PR-07", 2, 4),
    ("PR-08", 2, 3),
    ("PJ-01", 4, 3),
    ("PJ-02", 3, 3),
]


def _cell_color(score):
    if score >= 15:
        return "#f8d7da"  # High (red tint)
    if score >= 8:
        return "#fff3cd"  # Medium (amber tint)
    return "#d1e7dd"      # Low (green tint)


def main():
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)

    fig, ax = plt.subplots(figsize=(8.2, 6.4), dpi=160)
    # Group risks by (impact, likelihood) cell
    grouped = {}
    for rid, l_val, i_val in RISKS:
        grouped.setdefault((i_val, l_val), []).append(rid)

    for l_val in range(1, 6):
        for i_val in range(1, 6):
            score = l_val * i_val
            x0, y0 = i_val - 1, l_val - 1
            rect = Rectangle(
                (x0, y0), 1, 1,
                facecolor=_cell_color(score),
                edgecolor="#9aa5b1",
                linewidth=1.0,
            )
            ax.add_patch(rect)
            ax.text(
                x0 + 0.92, y0 + 0.86, str(score),
                ha="right", va="top", fontsize=8.5, color="#52606d", fontweight="bold"
            )
            ids = grouped.get((i_val, l_val), [])
            if ids:
                ax.text(
                    x0 + 0.5, y0 + 0.44, "\n".join(ids),
                    ha="center", va="center", fontsize=9.2,
                    fontweight="bold", color="#102a43"
                )

    ax.set_xlim(0, 5)
    ax.set_ylim(0, 5)
    ax.set_xticks([0.5, 1.5, 2.5, 3.5, 4.5])
    ax.set_xticklabels(["1\nNegligible", "2\nMinor", "3\nModerate", "4\nMajor", "5\nCritical"], fontsize=9.5)
    ax.set_yticks([0.5, 1.5, 2.5, 3.5, 4.5])
    ax.set_yticklabels(["1\nRare", "2\nUnlikely", "3\nPossible", "4\nLikely", "5\nAlmost Certain"], fontsize=9.5)
    ax.set_xlabel("Impact (1–5)", fontsize=11, fontweight="bold", labelpad=8)
    ax.set_ylabel("Likelihood (1–5)", fontsize=11, fontweight="bold", labelpad=8)
    ax.set_title("5 × 5 Risk Assessment Matrix (PR-01–PR-08, PJ-01–PJ-02)", fontsize=12.5, fontweight="bold", pad=12)

    legend_handles = [
        Patch(facecolor="#d1e7dd", edgecolor="#9aa5b1", label="Low (1–6)"),
        Patch(facecolor="#fff3cd", edgecolor="#9aa5b1", label="Medium (8–12)"),
        Patch(facecolor="#f8d7da", edgecolor="#9aa5b1", label="High (15–25)"),
    ]
    ax.legend(handles=legend_handles, loc="upper left", bbox_to_anchor=(0.0, 1.12), ncol=3, frameon=False, fontsize=9.5)

    plt.tight_layout()
    fig.savefig(OUT_PATH, dpi=160)
    plt.close(fig)
    print(f"Saved {OUT_PATH}")


if __name__ == "__main__":
    main()
