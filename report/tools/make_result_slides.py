"""Draft slides (16:9 PNG, 150 dpi) for Results and Analysis I-III, same style as the structure slide.

Numbers come from the audited files: report/results_main*.csv, results_subperiods*.csv and
report/series/weights_*.csv (same values as Table 1 and Section 4 of the report).
Outputs: figures/slide_results.png, slide_analysis1.png, slide_analysis2.png, slide_analysis3.png
"""

from pathlib import Path

import matplotlib.image as mpimg
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

FIG = Path(__file__).resolve().parents[2] / "figures"
INK, MUTED = "#1f2937", "#4b5563"
BLUE, GREEN, AMBER, RED, GRAY = ("#e0e7ff", "#3730a3"), ("#dcfce7", "#166534"), ("#fef3c7", "#92400e"), \
    ("#fee2e2", "#991b1b"), ("#f3f4f6", "#374151")


def canvas(title, subtitle):
    fig, ax = plt.subplots(figsize=(13.33, 7.5))
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 56)
    ax.axis("off")
    ax.text(1.5, 52, title, fontsize=26, weight="bold", color=INK, va="center")
    ax.text(1.5, 47.8, subtitle, fontsize=14, color=MUTED, va="center")
    return fig, ax


def card(ax, x, y, w, h, colors, head, lines, size=12):
    fill, edge = colors
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.3,rounding_size=1.0", fc=fill, ec=edge, lw=1.5))
    ax.text(x + 1.2, y + h - 2.2, head, fontsize=14, weight="bold", color=edge, va="center")
    for k, s in enumerate(lines):
        ax.text(x + 1.2, y + h - 5.8 - k * 3.2, s, fontsize=size, color=INK, va="center")


def picture(ax, path, x, y, w, h):
    """Fit the image inside the box (x, y, w, h) without distorting it, centered."""
    img = mpimg.imread(path)
    ux, uy = 13.33 / 100, 7.5 / 56            # inches per axis unit
    ratio = img.shape[0] / img.shape[1]        # height / width
    pw = min(w, h * uy / (ratio * ux))
    ph = pw * ratio * ux / uy
    x0, y0 = x + (w - pw) / 2, y + (h - ph) / 2
    ax.imshow(img, extent=(x0, x0 + pw, y0, y0 + ph), aspect="auto", zorder=1)


def save(fig, name):
    fig.savefig(FIG / name, dpi=150, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("saved", name)


# ------------------------------------------------------------------ Results: Table 1
def results():
    fig, ax = canvas("Results", "Out-of-sample, Feb 2005 – Dec 2025, after 5 bp costs")
    cols = ["", "1/N", "Min-variance", "HRP"]
    xs = [1.5, 40, 59, 78]          # left edges of columns
    widths = [38.5, 19, 19, 20.5]
    rows = [
        ("20 ETFs (with SHY)", None),
        ("Annualized volatility", ["13.1%", "1.4%", "1.9%"]),
        ("Maximum drawdown", ["−41.0%", "−5.8%", "−7.6%"]),
        ("Sharpe ratio", ["0.54", "0.19", "0.23"]),
        ("Avg. monthly turnover", ["2.9%", "1.5%", "3.3%"]),
        ("Effective no. of assets", ["19.7", "1.1", "1.3"]),
        ("19 ETFs (without SHY, post-hoc)", None),
        ("Annualized volatility", ["13.8%", "5.2%", "6.7%"]),
        ("Maximum drawdown", ["−42.9%", "−18.1%", "−19.1%"]),
        ("Sharpe ratio", ["0.54", "0.36", "0.48"]),
        ("Avg. monthly turnover", ["2.9%", "11.6%", "14.8%"]),
        ("Effective no. of assets", ["18.7", "2.4", "6.2"]),
    ]
    top, rh = 43.5, 3.0
    ax.add_patch(plt.Rectangle((1.5, top - rh), 97, rh, fc="#e5e7eb", ec="none"))
    for x, wd, c in zip(xs, widths, cols):
        ax.text(x + (1.2 if c == "" else wd / 2), top - rh / 2, c, fontsize=13, weight="bold", color=INK,
                va="center", ha="left" if c == "" else "center")
    for i, (label, vals) in enumerate(rows, start=1):
        yc = top - rh * (i + 0.5)
        if vals is None:
            ax.add_patch(plt.Rectangle((1.5, top - rh * (i + 1)), 97, rh, fc="#f9fafb", ec="none"))
            ax.text(2.7, yc, label, fontsize=12.5, weight="bold", style="italic", color=MUTED, va="center")
            continue
        ax.text(2.7, yc, label, fontsize=12.5, color=INK, va="center")
        for x, wd, v in zip(xs[1:], widths[1:], vals):
            ax.text(x + wd / 2, yc, v, fontsize=12.5, color=INK, va="center", ha="center")
        ax.plot([1.5, 98.5], [top - rh * (i + 1)] * 2, color="#e5e7eb", lw=0.8)
    ax.text(1.5, 1.6, "Sharpe in excess of the 3-month T-bill. 14 trials counted in the Deflated Sharpe Ratio.",
            fontsize=11, color=MUTED, va="center")
    save(fig, "slide_results.png")


# ------------------------------------------------------------------ Analysis I
def analysis1():
    fig, ax = canvas("Analysis I: With vs. without SHY",
                     "With cash, risk minimizers hold cash; without it, HRP diversifies more than min-variance")
    picture(ax, FIG / "fig3_weights_over_time.png", 1.5, 15.5, 97, 29.5)
    card(ax, 1.5, 1.0, 47, 12.5, GRAY, "With SHY (20 ETFs)",
         ["Average weight in SHY: Min-var 96.6%, HRP 87.9%", "→ low volatility = holding cash"])
    card(ax, 51.5, 1.0, 47, 12.5, GREEN, "Without SHY (19 ETFs)",
         ["Effective no. of assets: HRP 6.2 vs. Min-var 2.4", "Largest weight: HRP 31% vs. Min-var 59%"])
    save(fig, "slide_analysis1.png")


# ------------------------------------------------------------------ Analysis II
def analysis2():
    fig, ax = canvas("Analysis II: Risk-based methods vs. 1/N",
                     "HRP is less risky than 1/N, but nothing beats 1/N's Sharpe ratio")
    picture(ax, FIG / "fig1_risk_comparison.png", 6, 16.0, 88, 30.0)
    card(ax, 1.5, 1.0, 31, 12.5, RED, "1/N pays in risk",
         ["Volatility 13.8% vs. HRP 6.7%", "Max drawdown −42.9%"], size=12)
    card(ax, 34.5, 1.0, 31, 12.5, BLUE, "…but the best Sharpe",
         ["1/N 0.54 · HRP 0.48 · Min-var 0.36", "(without SHY)"], size=12)
    card(ax, 67.5, 1.0, 31, 12.5, AMBER, "Not significant",
         ["14 trials: no DSR above 0.95", "Highest: 1/N 0.90, HRP 0.84"], size=12)
    save(fig, "slide_analysis2.png")


# ------------------------------------------------------------------ Analysis III
def analysis3():
    fig, ax = canvas("Analysis III: Crisis periods",
                     "HRP's protection depends on the crisis")
    picture(ax, FIG / "fig5_crises.png", 1.5, 16.0, 97, 30.0)
    card(ax, 1.5, 1.0, 47, 12.5, GREEN, "2008 financial crisis",
         ["HRP −6.3% vs. 1/N −41.4% (without SHY)", "Treasuries rose while stocks fell"])
    card(ax, 51.5, 1.0, 47, 12.5, RED, "2022 rate shock",
         ["HRP −12.1% vs. 1/N −9.7% (without SHY)", "Stocks and bonds fell together"])
    save(fig, "slide_analysis3.png")


# ------------------------------------------------------------------ Product
def product():
    from matplotlib.patches import FancyArrowPatch
    fig, ax = canvas("Product: Portfolio Builder",
                     "Agents use the frozen engine, and a critic can say no")
    steps = [("You", "ETFs, date, drawdown limit", GRAY),
             ("Supervisor", "checks inputs, blocks attacks", BLUE),
             ("Allocation", "1/N · Min-var · HRP (frozen)", GREEN),
             ("Stress", "replays 2008 and 2020", AMBER),
             ("Risk (veto)", "one ETF > 40% or loss > limit", RED),
             ("You approve", "Approve / Reject button", GRAY)]
    x, w, h, top, step = 1.5, 40, 5.0, 44.5, 6.9
    for i, (head, sub, (fill, edge)) in enumerate(steps):
        y = top - h - i * step
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.25,rounding_size=0.8",
                                    fc=fill, ec=edge, lw=1.4))
        ax.text(x + 1.2, y + h / 2, head, fontsize=13, weight="bold", color=edge, va="center")
        ax.text(x + w - 1.2, y + h / 2, sub, fontsize=11, color=INK, va="center", ha="right")
        if i < len(steps) - 1:
            ax.add_patch(FancyArrowPatch((x + 8, y - 0.2), (x + 8, y - step + h + 0.2),
                                         arrowstyle="-|>", mutation_scale=14, color="#9ca3af", lw=1.6))
    # screenshot placeholder
    ax.add_patch(FancyBboxPatch((46, 9.5), 52.5, 35, boxstyle="round,pad=0.3,rounding_size=1.0",
                                fc="#fafafa", ec="#9ca3af", lw=1.4, ls="--"))
    ax.text(72.25, 27, "Insert screenshot here\n(Figure 4: veto → rebuilt without SHY → HRP passes)",
            fontsize=13, color=MUTED, ha="center", va="center")
    ax.text(46.5, 5.6, "Numbers only from Python tools · 10/10 scenarios · 3/3 attacks blocked",
            fontsize=11, color=INK, va="center")
    ax.text(46.5, 2.2, "finalprojecthrp-mckim.streamlit.app", fontsize=12, color="#1d4ed8", va="center")
    save(fig, "slide_product.png")


# ------------------------------------------------------------------ Conclusion
def conclusion():
    fig, ax = canvas("Conclusion", "Hypothesis half supported")
    card(ax, 1.5, 30.5, 47, 12.5, GREEN, "✔  HRP vs. 1/N",
         ["Lower volatility in both universes", "6.7% vs. 13.8% without SHY"])
    card(ax, 51.5, 30.5, 47, 12.5, RED, "✘  HRP vs. minimum-variance",
         ["Not lower volatility: 6.7% vs. 5.2% (without SHY)", "Not lower turnover: 14.8% vs. 11.6% (without SHY)"])
    takeaways = ["1   “Low risk” depends on the universe: give an optimizer cash, and it takes cash.",
                 "2   HRP's real strength is broad, stable diversification, not the lowest volatility.",
                 "3   After costs and 14 trials, no method beats 1/N significantly."]
    ax.text(1.5, 25.5, "Takeaways", fontsize=15, weight="bold", color=INK, va="center")
    for k, t in enumerate(takeaways):
        ax.text(1.5, 21.5 - k * 4.0, t, fontsize=13.5, color=INK, va="center")
    card(ax, 1.5, 1.0, 97, 7.5, GRAY, "Limits & next steps",
         ["One 21-year path · post-hoc SHY check · fixed 252-day window  →  other windows, a universe without Treasuries"],
         size=12)
    save(fig, "slide_conclusion.png")


if __name__ == "__main__":
    results()
    analysis1()
    analysis2()
    analysis3()
    product()
    conclusion()
