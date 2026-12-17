import sys
sys.path.insert(0, r"C:\Users\minro\AppData\Local\Temp\claude\s\428728733939\scratchpad\pylib")

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from docx.shared import Inches, Pt

ROOT = r"C:\Users\minro\Desktop\FML\Final Project"
OUT = ROOT + r"\report\Final_Report_P1_HRP_v4.docx"
FONT = "Times New Roman"

doc = Document()
sec = doc.sections[0]
sec.page_width, sec.page_height = Inches(8.27), Inches(11.69)      # A4
for side in ("left_margin", "right_margin", "top_margin", "bottom_margin"):
    setattr(sec, side, Inches(1))

normal = doc.styles["Normal"]
normal.font.name = FONT
normal.font.size = Pt(12)
normal.element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
normal.paragraph_format.space_after = Pt(6)
normal.paragraph_format.line_spacing = 1.15


def para(text="", bold=False, italic=False, align=None, space_after=None, keep_next=False):
    p = doc.add_paragraph()
    if text:
        add_runs(p, text, bold=bold, italic=italic)
    if align == "center":
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    elif align == "justify":
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    if space_after is not None:
        p.paragraph_format.space_after = Pt(space_after)
    if keep_next:
        p.paragraph_format.keep_with_next = True
    return p


def add_runs(p, text, bold=False, italic=False):
    """**bold** and *italic* markup inside body text."""
    import re
    for part in re.split(r"(\*\*[^*]+\*\*|\*[^*]+\*)", text):
        if not part:
            continue
        if part.startswith("**"):
            r = p.add_run(part[2:-2]); r.bold = True; r.italic = italic
        elif part.startswith("*"):
            r = p.add_run(part[1:-1]); r.italic = True; r.bold = bold
        else:
            r = p.add_run(part); r.bold = bold; r.italic = italic


def body(text):
    return para(text, align="justify")


def heading(text):
    p = para(text, bold=True, keep_next=True)
    p.paragraph_format.space_before = Pt(12)
    return p


def subheading(text):
    p = para(text, bold=True, keep_next=True)
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(3)
    return p


def figure(path, caption, width=6.0):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.keep_with_next = True
    p.paragraph_format.space_after = Pt(2)
    p.add_run().add_picture(path, width=Inches(width))
    para(caption, italic=True, align="center", space_after=10)


def set_cell(cell, text, bold=False, italic=False, align="center", size=11, shade=None):
    cell.text = ""
    p = cell.paragraphs[0]
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.line_spacing = 1.0
    p.alignment = {"center": WD_ALIGN_PARAGRAPH.CENTER, "left": WD_ALIGN_PARAGRAPH.LEFT}[align]
    r = p.add_run(text); r.bold = bold; r.italic = italic; r.font.size = Pt(size)
    if shade:
        tcPr = cell._tc.get_or_add_tcPr()
        shd = OxmlElement("w:shd")
        shd.set(qn("w:val"), "clear"); shd.set(qn("w:color"), "auto"); shd.set(qn("w:fill"), shade)
        tcPr.append(shd)


# ---------------------------------------------------------------- title block
para("Final Report", bold=True, space_after=0)
para("Financial Machine Learning", space_after=0)
para("Mincheol Kim (2022195139)", space_after=12)
para("Project #1: Optimal Portfolio Construction Using HRP", bold=True, align="center", space_after=12)

# ---------------------------------------------------------------- 1. RQ
heading("1. Research Question")
body("Every portfolio allocation method turns a noisy covariance matrix into weights. However, the two most "
     "common classical methods fail in opposite directions. The equal-weight (1/N) portfolio estimates nothing, "
     "so it ignores correlation and volatility. The minimum-variance portfolio, on the contrary, relies solely on "
     "the estimated covariance matrix. Because its solution requires inverting this matrix, small estimation "
     "errors are magnified into extreme and unstable weights.")
body("Hierarchical Risk Parity (HRP), the methodology this project focuses on, sits between the two: it uses the "
     "correlation structure but never inverts the matrix. Considering this, the research question and the "
     "hypothesis are as follows.")
body("**Research Question:** Does HRP deliver lower out-of-sample risk than minimum-variance and 1/N for a "
     "multi-asset ETF universe over 2005–2025, after transaction costs?")
body("**Hypothesis:** HRP has lower volatility and turnover than minimum-variance, and lower volatility than 1/N.")

# ---------------------------------------------------------------- 2. Data
heading("2. Data")
subheading("2.1. Universe and source")
body("The data are daily adjusted close prices of 20 ETFs from yfinance, from 2004-01-02 to 2025-12-31. The "
     "universe consists of nine US equity sector funds (XLB, XLE, XLF, XLI, XLK, XLP, XLU, XLV, XLY), three "
     "equity index funds (SPY, EFA, EEM), three Treasury funds (SHY, IEF, TLT), two credit funds (LQD, HYG), "
     "and three real-asset funds (GLD, DBC, VNQ).")
subheading("2.2. Data checks")
body("No ETF has a missing day after it starts trading. Four ETFs (VNQ, GLD, DBC and HYG) started trading later, "
     "between September 2004 and April 2007. Each ETF enters the universe only once it has a full 252-day "
     "history, and prices are never filled forward or backward.")
subheading("2.3. Risk-free rate")
body("To compute the Sharpe ratios of the portfolios, this project uses the 3-month US Treasury bill rate (^IRX "
     "from yfinance) as the risk-free rate. The rate is used only for performance measurement and never enters "
     "the portfolio weights. It was slightly negative on a few days (minimum −0.105% a year).")

# ---------------------------------------------------------------- 3. Methodology
heading("3. Methodology")
subheading("3.1. Walk-forward design")
body("The backtest is conducted as a single walk-forward pass from February 2005 to December 2025, comprising "
     "251 monthly rebalancing dates. At each month-end, the covariance matrix of daily log returns is estimated "
     "from the preceding 252 trading days, using only the ETFs that are eligible on that date. The resulting "
     "weights are executed at the close of the following trading day, rather than at the close on which they "
     "were computed, and are then held for one month, during which they drift with market prices. Every "
     "rebalance, including that of the 1/N portfolio, incurs a transaction cost of 5 basis points per side on "
     "turnover, measured from the drifted weights to the new target weights.")
subheading("3.2. Allocation methods")
body("Three allocation methods are compared. All of them are long-only and fully invested, so that every method "
     "operates under identical constraints. The 1/N portfolio assigns an equal weight to every eligible ETF and "
     "serves as the baseline. The minimum-variance portfolio chooses the weights that minimize the estimated "
     "portfolio variance. HRP proceeds in three steps (López de Prado, 2016). First, it converts correlations "
     "into the distance d = √((1 − ρ)/2) and groups the assets into a hierarchical tree, so that highly "
     "correlated assets are joined first. Second, it reorders the assets so that similar ones are adjacent. "
     "Third, it splits the ordered list in two repeatedly and, at each split, gives more capital to the half "
     "with the lower variance. Because HRP only uses variances within the tree and never inverts the covariance "
     "matrix, its weights are expected to be more stable than those of minimum-variance.")
subheading("3.3. Controls against leakage and overfitting")
body("Several controls ensure that the out-of-sample results are not overstated. First, no estimate uses "
     "information dated after its rebalancing date. Second, all settings, namely the 252-day look-back window, "
     "the linkage method, the long-only constraint and the transaction cost, were fixed before the backtest was "
     "run. Third, every configuration that was run is recorded, and the Deflated Sharpe Ratio (DSR) of Bailey "
     "and López de Prado (2014) is computed from the full number of trials. In addition to the three reported "
     "methods, two exploratory variants were run, Nested Clustered Optimization and a version of each "
     "covariance-based method estimated on a correlation matrix denoised with random matrix theory, giving "
     "seven configurations per universe. These variants did not change the conclusions and are omitted from "
     "the results, but they are counted as trials in the DSR. Purging and embargoing are not "
     "required in this design, since it contains no overlapping labels and each estimation window ends before "
     "the corresponding holding period begins. Finally, an independent leakage audit recomputed the weights, "
     "the execution timing and the transaction costs, and confirmed that they match the reported results.")
subheading("3.4. Post-hoc robustness check")
body("The initial results showed that every risk-minimizing method allocated almost all of its capital to SHY, a "
     "short-term Treasury fund whose behavior is close to that of cash. To examine how the methods diversify "
     "when no cash-like asset is available, the entire backtest was repeated on a 19-ETF universe that excludes "
     "SHY. Because this specification was introduced after the initial results had been observed, it is "
     "reported explicitly as a post-hoc robustness check, and its seven configurations are counted as "
     "additional trials, bringing the total number of trials to fourteen.")
subheading("3.5. Evaluation metrics")
body("In line with the research question, the primary metric is annualized out-of-sample volatility. The "
     "secondary metrics are the maximum drawdown, the Sharpe ratio computed on returns in excess of the 3-month "
     "T-bill rate, the average monthly turnover, and the effective number of assets, defined as 1/Σw² and "
     "averaged over all rebalancing dates. The effective number of assets indicates how many assets a "
     "portfolio is, in effect, spread across: it equals N for the 1/N portfolio and approaches one when the "
     "portfolio is concentrated in a single asset.")

# ---------------------------------------------------------------- 4. Results
heading("4. Results")
body("Table 1 reports the out-of-sample performance of the three methods in both universes, and Figure 1 "
     "compares their volatility and maximum drawdown.")

cap = para("Table 1. Out-of-sample results, February 2005 – December 2025, after transaction costs",
           italic=True, align="center", space_after=4, keep_next=True)
rows = [
    ("20 ETFs (with SHY)", None),
    ("Annualized volatility", ["13.1%", "1.4%", "1.9%"]),
    ("Maximum drawdown", ["−41.0%", "−5.8%", "−7.6%"]),
    ("Sharpe ratio", ["0.54", "0.19", "0.23"]),
    ("Average monthly turnover", ["2.9%", "1.5%", "3.3%"]),
    ("Effective number of assets", ["19.7", "1.1", "1.3"]),
    ("19 ETFs (without SHY, post-hoc)", None),
    ("Annualized volatility", ["13.8%", "5.2%", "6.7%"]),
    ("Maximum drawdown", ["−42.9%", "−18.1%", "−19.1%"]),
    ("Sharpe ratio", ["0.54", "0.36", "0.48"]),
    ("Average monthly turnover", ["2.9%", "11.6%", "14.8%"]),
    ("Effective number of assets", ["18.7", "2.4", "6.2"]),
]
t = doc.add_table(rows=1 + len(rows), cols=4)
t.style = "Table Grid"
t.alignment = WD_TABLE_ALIGNMENT.CENTER
widths = [Inches(2.6), Inches(1.15), Inches(1.3), Inches(1.15)]
for j, h in enumerate(["", "1/N", "Min-variance", "HRP"]):
    set_cell(t.rows[0].cells[j], h, bold=True, shade="D9D9D9")
for i, (label, vals) in enumerate(rows, start=1):
    cells = t.rows[i].cells
    if vals is None:
        merged = cells[0].merge(cells[3])
        set_cell(merged, label, bold=True, italic=True, align="left", shade="F2F2F2")
    else:
        set_cell(cells[0], label, align="left")
        for j, v in enumerate(vals, start=1):
            set_cell(cells[j], v)
for row in t.rows:
    row.cells[0].width = widths[0]
    for j in range(1, 4):
        if len(row.cells) > j:
            row.cells[j].width = widths[j]
note = para("Note: Sharpe ratios are computed on returns in excess of the 3-month T-bill rate.",
            italic=False, space_after=10)
for r in note.runs:
    r.font.size = Pt(10)

figure(ROOT + r"\figures\fig1_risk_comparison.png",
       "Figure 1. Annualized volatility and maximum drawdown by method (solid: with SHY; light: without SHY)")

subheading("4.1. Analysis I: With SHY vs. without SHY")
body("The composition of the universe largely determines how the risk-based methods behave. In the 20-ETF "
     "universe, the average weight in SHY is 96.6% for minimum-variance and 87.9% for HRP (Figure 2, top row). "
     "Both methods therefore achieve very low volatility, largely because they hold a short-term Treasury fund, "
     "and the comparison reveals little about how they diversify across risky assets.")
body("Once SHY is removed, the methods behave very differently (Figure 2, bottom row). Minimum-variance "
     "concentrates in Treasuries (53% on average) and credit (29%), and its average largest single weight is "
     "59%. HRP spreads its capital across credit (37%), Treasuries (29%), equities (23%) and real assets (11%); "
     "its average largest weight is 31%, and its effective number of assets is 6.2, compared with 2.4 for "
     "minimum-variance. This broader diversification comes at the cost of higher volatility (6.7% against "
     "5.2%) and higher turnover (14.8% against 11.6% a month), but it also produces the higher Sharpe ratio of "
     "the two risk-based methods (0.48 against 0.36).")

figure(ROOT + r"\figures\fig3_weights_over_time.png",
       "Figure 2. Portfolio weights by asset class at each monthly rebalance (top: with SHY; bottom: without SHY)")

subheading("4.2. Analysis II: Risk-based methods vs. 1/N")
body("The 1/N portfolio has the highest Sharpe ratio in both universes (0.54), but it pays for it in risk. "
     "Without SHY, its volatility is about twice that of HRP (13.8% vs. 6.7%), and its maximum drawdown "
     "reached −41% to −43%. Moreover, after accounting for fourteen trials, no strategy has a DSR above 0.95 "
     "(the highest values are 0.90 for 1/N and 0.84 for HRP without SHY). Therefore, none of the differences "
     "in Sharpe ratio should be interpreted as statistically significant.")

subheading("4.3. Analysis III: Crisis periods")
body("Figure 3 shows that the protection offered by HRP depends on the crisis. In the 2008 financial crisis, HRP "
     "lost far less than 1/N (6.3% against 41.4%, both without SHY). In the 2022 rate shock, however, stocks and "
     "bonds fell together, and without SHY, HRP lost more than 1/N (12.1% against 9.7%). The crisis windows were "
     "chosen after the fact and are used for description only.")

figure(ROOT + r"\figures\fig5_crises.png",
       "Figure 3. Total return in three crisis periods (solid: with SHY; light: without SHY)")

subheading("4.4. Hypothesis assessment")
body("With respect to the hypothesis, HRP has lower volatility than 1/N in both universes, which supports the first part. "
     "However, HRP has neither lower volatility nor lower turnover than minimum-variance in either universe, "
     "so the second part of the hypothesis is not supported.")

# ---------------------------------------------------------------- 5. Product
heading("5. Product: Portfolio Builder")
body("Based on the frozen engine, the Portfolio Builder Streamlit application was created. In the application, a "
     "user selects a set of ETFs, a date and a maximum acceptable drawdown. Then, four LangGraph-based agents "
     "respond. The agents are (i) the allocation agent, (ii) the stress agent, (iii) the explainer agent and "
     "(iv) the risk agent. The allocation agent builds the portfolios, the stress agent replays the crisis "
     "circumstances, and the explainer agent describes the clusters based on HRP. Lastly, the risk agent "
     "exercises its veto power, rejecting any portfolio with a single weight above 40% or a crisis drawdown "
     "beyond the user's limit. After that, the user approves or rejects the final portfolio.")
body("All the calculations are produced by a Python tool that calls the frozen engine, and the language model "
     "only provides the explanation. Every step of the process is displayed as an audit trail. The engine "
     "settings are not changed, and the application does not re-estimate or re-tune them.")
body("The veto rule connects directly to Analysis I, where including SHY leads the minimum-variance and HRP "
     "portfolios to exceed the 40% limit at every rebalance. The risk agent flags them as concentrated and "
     "warns the user in every case.")
body("The application was tested on ten scenarios in demo mode, three of which were hostile: a missing input, "
     "an off-topic request and a prompt injection. All ten passed, and the three hostile requests were blocked "
     "before any portfolio was built. An independent audit also confirmed that the weights computed by the "
     "application match those of the audited backtest at all 251 rebalancing dates. Two limitations remain. "
     "First, without an API key, the application runs in a demo mode in which the user's note is screened by "
     "keyword rules. A politely worded injection can pass this screen, but the note cannot change any number, "
     "veto or approval option; with an API key, the language model's text is checked for invented numbers, "
     "but not for false statements written in words. Second, a crisis that ends after the chosen date would "
     "use prices that were not yet known on that date. Such a crisis is therefore shown only as a hypothetical "
     "replay and is not used by the risk agent, so for dates before March 2009, no drawdown check is applied.")
body("The application is shown in more detail in the following screenshots:")
ph = para("[Screenshots to be added: a normal request in which the risk agent vetoes and approves, and a "
          "blocked hostile request.]", italic=True)
for r in ph.runs:
    r.font.highlight_color = 7   # yellow

# ---------------------------------------------------------------- 6. Discussion
heading("6. Discussion and Conclusion")
body("The main lesson of this project is that “lower risk” depends heavily on the composition of the universe. "
     "When a cash-like asset is available, every risk-minimizing method converges to it, and the question of "
     "how to diversify barely arises. When it is removed, HRP delivers what it promises structurally: broad and "
     "stable diversification without short positions or extreme bets. It does not, however, deliver the lowest "
     "volatility, and it does not outperform 1/N on a risk-adjusted basis after transaction costs.")
body("These conclusions are subject to several limitations. The study covers a single 21-year historical path, "
     "and none of the differences in Sharpe ratio is significant once fourteen trials are taken into account. "
     "The universe without SHY was specified after the main results had been observed, and the crisis windows "
     "were chosen after the fact. The long-only constraint also departs from the textbook, unconstrained form "
     "of minimum-variance, and the 252-day look-back window was not varied. Natural extensions include "
     "alternative look-back windows, a volatility-matched comparison in which every portfolio is scaled to the "
     "same level of risk, and a universe that excludes all Treasury funds.")

# ---------------------------------------------------------------- References
heading("References")
refs = [
    "Bailey, D. H., & López de Prado, M. (2014). The deflated Sharpe ratio: Correcting for selection bias, "
    "backtest overfitting and non-normality. *Journal of Portfolio Management, 40*(5), 94–107.",
    "DeMiguel, V., Garlappi, L., & Uppal, R. (2009). Optimal versus naive diversification: How inefficient is "
    "the 1/N portfolio strategy? *Review of Financial Studies, 22*(5), 1915–1953.",
    "López de Prado, M. (2016). Building diversified portfolios that outperform out of sample. *Journal of "
    "Portfolio Management, 42*(4), 59–69.",
]
for ref in refs:
    p = para(ref)
    p.paragraph_format.left_indent = Inches(0.4)
    p.paragraph_format.first_line_indent = Inches(-0.4)
p = para("Repository: https://github.com/mincheolkim-fml/finalproject_hrp")

doc.save(OUT)
print("saved", OUT)
