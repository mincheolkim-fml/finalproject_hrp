"""Draw the app's agent flow (app/agents.md, app/agents/graph.py) to figures/agent_flow.png.

Run:  .venv/Scripts/python.exe src/make_agent_flow.py
"""

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

from config import FIG

BLUE, GREEN, RED, GOLD, GREY = "#E8EFFA", "#E5F4EE", "#FDEBE9", "#FBF2DF", "#F2F4F8"
BOXES = [  # x centre, y centre, title, text, fill
    (1.2, 3.2, "User", "ETFs, date,\ndrawdown limit, note", GREY),
    (3.7, 3.2, "Supervisor", "checks the request\nvalidate_request", BLUE),
    (6.2, 3.2, "Allocation agent", "1/N, min-variance, HRP\nbuild_portfolios", BLUE),
    (8.7, 3.2, "Stress agent", "2008 and 2020 crises\nstress_test", BLUE),
    (11.2, 3.2, "Risk agent (veto)", "weight > 40%, loss > limit\nconcentration, max_drawdown", RED),
    (11.2, 1.0, "Explainer agent", "explains the HRP clusters\ndendrogram_data", BLUE),
    (8.0, 1.0, "User decides", "approves or rejects a\nportfolio that passed", GOLD),
    (3.7, 1.0, "Request refused", "invalid, off-topic\nor hostile", RED),
]
W, H = 2.2, 1.1


def arrow(ax, a, b, style="-", color="#334155", curve=0.0):
    ax.annotate("", xy=b, xytext=a, arrowprops=dict(
        arrowstyle="-|>", lw=1.5, color=color, ls=style, shrinkA=0, shrinkB=0,
        connectionstyle=f"arc3,rad={curve}"))


fig, ax = plt.subplots(figsize=(12.6, 5.0))
for x, y, title, text, fill in BOXES:
    ax.add_patch(FancyBboxPatch((x - W / 2, y - H / 2), W, H, boxstyle="round,pad=0,rounding_size=0.1",
                                fc=fill, ec="#94A3B8", lw=1.1))
    ax.text(x, y + 0.3, title, ha="center", va="center", fontsize=10.5, weight="bold", color="#1B2B5E")
    ax.text(x, y - 0.17, text, ha="center", va="center", fontsize=7.6, color="#334155", linespacing=1.4)

for x in (1.2, 3.7, 6.2, 8.7):
    arrow(ax, (x + W / 2, 3.2), (x + 2.5 - W / 2, 3.2))
arrow(ax, (3.7, 3.2 - H / 2), (3.7, 1.0 + H / 2), color="#C0392B")
ax.text(3.82, 2.1, "blocked", fontsize=9, color="#C0392B", va="center")
arrow(ax, (11.2, 3.2 - H / 2), (11.2, 1.0 + H / 2))
arrow(ax, (11.2 - W / 2, 1.0), (8.0 + W / 2, 1.0))
arrow(ax, (11.2, 3.2 + H / 2), (6.2, 3.2 + H / 2), style="--", color="#C0392B", curve=0.22)
ax.text(8.7, 4.62, "send-back (at most 2): all vetoed and HRP above 40% in one ETF,\nso HRP's largest holding is dropped",
        ha="center", va="center", fontsize=9, color="#C0392B")
ax.text(6.3, 0.05, "Every number comes from a Python tool (last line of each agent box). Every step is recorded in the audit trail.",
        ha="center", fontsize=9, color="#475569")
ax.set_xlim(0, 12.5)
ax.set_ylim(-0.1, 5.0)
ax.axis("off")
fig.savefig(FIG / "agent_flow.png", dpi=150, bbox_inches="tight", facecolor="white")
