"""Project-structure diagram for the presentation (16:9 PNG, 150 dpi).

Output: figures/slide_project_structure.png
"""

from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

OUT = Path(__file__).resolve().parents[2] / "figures" / "slide_project_structure.png"

INK, MUTED, LINE = "#1f2937", "#4b5563", "#9ca3af"
STAGES = [
    ("1  Data", "#e0e7ff", "#3730a3",
     ["20 ETFs, yfinance", "2004 – 2025, daily", "Late ETFs enter after", "252 days; no filling"]),
    ("2  Engine (frozen)", "#dcfce7", "#166534",
     ["1/N · Min-variance · HRP", "252-day look-back", "Long-only", "Settings fixed in config"]),
    ("3  Honest test", "#fef3c7", "#92400e",
     ["Monthly walk-forward", "Trade next day, 5 bp cost", "14 trials → DSR", "Independent audit"]),
    ("4  Results", "#fee2e2", "#991b1b",
     ["I    With vs. without SHY", "II   Risk-based vs. 1/N", "III  Crisis periods", "Hypothesis: half true"]),
]

fig, ax = plt.subplots(figsize=(13.33, 7.5))
ax.set_xlim(0, 100)
ax.set_ylim(0, 56)
ax.axis("off")

ax.text(1.5, 52, "Project structure", fontsize=26, weight="bold", color=INK, va="center")
ax.text(1.5, 47.8, "One frozen engine, tested honestly, then used by an app", fontsize=14, color=MUTED, va="center")

w, h, y, gap, x0 = 22.6, 21.0, 21.5, 2.2, 1.5
for i, (title, fill, edge, lines) in enumerate(STAGES):
    x = x0 + i * (w + gap)
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.3,rounding_size=1.2",
                                fc=fill, ec=edge, lw=1.6))
    ax.text(x + 1.4, y + h - 2.6, title, fontsize=14, weight="bold", color=edge, va="center")
    for k, s in enumerate(lines):
        ax.text(x + 1.4, y + h - 7.0 - k * 3.6, s, fontsize=11, color=INK, va="center")
    if i < len(STAGES) - 1:
        ax.add_patch(FancyArrowPatch((x + w + 0.4, y + h / 2), (x + w + gap - 0.4, y + h / 2),
                                     arrowstyle="-|>", mutation_scale=18, color=LINE, lw=2))

# product band, fed by the frozen engine
px, py, pw, ph = x0 + (w + gap), 4.0, 3 * w + 2 * gap, 11.5
ax.add_patch(FancyBboxPatch((px, py), pw, ph, boxstyle="round,pad=0.3,rounding_size=1.2",
                            fc="#f3f4f6", ec="#374151", lw=1.6))
ax.text(px + 1.4, py + ph - 2.4, "5  Product: Portfolio Builder (Streamlit + LangGraph agents)", fontsize=14,
        weight="bold", color="#374151", va="center")
ax.text(px + 1.4, py + ph - 6.3, "Supervisor → Allocation → Stress → Risk agent (veto) → you approve",
        fontsize=11.5, color=INK, va="center")
ax.text(px + 1.4, py + ph - 9.6, "Numbers only from tools · 10/10 test scenarios · 3/3 attacks blocked",
        fontsize=11.5, color=INK, va="center")
ax.add_patch(FancyArrowPatch((x0 + (w + gap) + w / 2, y - 0.5), (x0 + (w + gap) + w / 2, py + ph + 0.5),
                             arrowstyle="-|>", mutation_scale=18, color=LINE, lw=2))
ax.text(x0 + (w + gap) + w / 2 + 0.8, (y + py + ph) / 2, "loads", fontsize=11, color=MUTED, va="center")

fig.savefig(OUT, dpi=150, bbox_inches="tight", facecolor="white")
print("saved", OUT)
