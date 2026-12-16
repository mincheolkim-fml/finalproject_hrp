# Final Project Proposal (draft) — P3 · HRP versus Mean-Variance

Financial Machine Learning (QRM3007), Fall 2026 · individual part · draft 2026-12-03
Target length: 3 pages.

---

## 1. Research question

**Does Hierarchical Risk Parity (HRP) deliver lower out-of-sample portfolio risk than minimum-variance (mean-variance) optimisation and the equal-weight (1/N) portfolio for a multi-asset ETF universe over 2005–2025, after transaction costs?**

Every allocation method must turn a noisy, estimated covariance matrix into weights. The two classical answers fail in opposite directions:

- **1/N** estimates nothing, so it cannot suffer from estimation error, but it ignores volatility and correlation. With nine equity-sector ETFs in the universe, 1/N piles most of its risk into equities.
- **Minimum-variance** uses the full covariance matrix Σ but needs its inverse Σ⁻¹. When assets are highly correlated (e.g. sector ETFs, or IEF and TLT), Σ is close to singular, and small estimation errors become large, unstable weights.
- **HRP** (López de Prado, 2016) keeps the correlation structure but never inverts Σ: it clusters similar assets into a tree, orders the matrix so that clusters sit together, and splits capital top-down so the less risky branch receives more.

We also test **NCO** (Nested Clustered Optimisation) and the effect of cleaning the correlation matrix with **random matrix theory (RMT)** before allocation.

**Hypothesis.** HRP has lower out-of-sample volatility and turnover than minimum-variance, and lower volatility than 1/N. An honest negative result — for instance, minimum-variance still having the lowest volatility, or HRP failing to beat 1/N on risk-adjusted terms after costs — will be reported as such.

## 2. Data

- **Source:** daily adjusted close prices from yfinance, 2004-01-02 to 2025-12-31 (5,535 trading days). No account is needed; the data are cached locally, and the app never downloads live.
- **Universe (20 ETFs):**
  - US equity sectors: XLB, XLE, XLF, XLI, XLK, XLP, XLU, XLV, XLY
  - Equity indices: SPY (US), EFA (developed ex-US), EEM (emerging)
  - Government bonds: SHY (1–3y), IEF (7–10y), TLT (20y+)
  - Credit: LQD (investment grade), HYG (high yield)
  - Real assets: GLD (gold), DBC (commodities), VNQ (US REITs)
- **Data check (completed):** no missing days after any ETF's first trade. Four ETFs start late, and each enters the universe only once it has a full 252-day history:

| ETF | First price | Eligible from |
|---|---|---|
| VNQ | 2004-09-29 | 2005-09-28 |
| GLD | 2004-11-18 | 2005-11-17 |
| DBC | 2006-02-06 | 2007-02-07 |
| HYG | 2007-04-11 | 2008-04-10 |

  The other 16 ETFs are eligible from 2005-01-03. Prices are never forward- or back-filled to invent history.

- **First look at the structure:** a correlation heatmap of daily log returns ordered by hierarchical clustering shows three economically sensible blocks:
  1. Treasuries (SHY, IEF, TLT) with LQD, weakly negatively correlated with equities.
  2. A large equity block (sectors, SPY, EFA, EEM, VNQ) that also absorbs HYG — high-yield credit behaves like equity.
  3. GLD and DBC as a separate real-asset group.

  This is the structure HRP is designed to exploit.

## 3. Method

**What is estimated (in place of a label).** P3 has no classification label. The "prediction" at each month-end is a covariance matrix estimated from the past, and the outcome is the realised return of the portfolio built from it over the next month.

**Walk-forward design (one pass, 2005–2025):**

1. At each month-end *t* from January 2005, take daily log returns for the 252 trading days ending at *t*, using only the ETFs eligible at *t*.
2. Estimate the covariance and correlation matrices (raw, and RMT-denoised with the Marčenko–Pastur bound).
3. Compute four long-only, fully invested weight vectors:
   - 1/N
   - minimum-variance
   - HRP: correlation distance d = √((1−ρ)/2), single linkage, quasi-diagonalisation, recursive bisection
   - NCO
4. Apply the weights from the next trading day (*t*+1) and hold for one month. Weights drift with prices during the month.
5. At the next month-end, rebalance. Charge **5 bp per side** on turnover, measured from the drifted weights to the new targets, for every strategy, 1/N included.

This gives about 250 monthly rebalances and a single out-of-sample daily return series per strategy.

**Fixed before testing:**
- look-back 252 days
- single linkage
- RMT on/off as the only variant
- long-only
- 5 bp cost

Every configuration that is run is logged in a trials file.

## 4. Baselines and evaluation

- **Baselines:** 1/N (the benchmark any method must beat; DeMiguel, Garlappi and Uppal, 2009) and minimum-variance (the classical Markowitz answer).
- **Primary metric:** annualised out-of-sample volatility (this is the research question).
- **Secondary metrics:** maximum drawdown, Sharpe ratio, average monthly turnover, and weight stability (how much weights move month to month).
- **Each metric is reported** with and without RMT, and over sub-periods including the 2008 and 2020 crises.
- **Honest-test checklist:**
  1. **Time order:** weights at *t* use only data up to *t* and are traded from *t*+1.
  2. **Purge and embargo:** P3 has no overlapping labels. The estimation window always ends before the holding month begins, so no training observation overlaps the test period. This is stated explicitly rather than skipped.
  3. **Baseline first:** every result is shown next to 1/N after costs.
  4. **Count trials:** the trials file lists every configuration (planned: 4 methods × RMT on/off = 8). The Deflated Sharpe Ratio is reported using that count.
  5. **Costs:** 5 bp per side on all strategies.
- **Reproducibility:** fixed seed 42. Each result is reviewed by an adversarial "leakage auditor" agent before it enters the report.

## 5. Product: Portfolio Builder (multi-agent app)

A Streamlit web app on top of the frozen engine. The user picks a set of ETFs, a date and a drawdown limit, and receives four portfolios, compared and stress-tested.

| Agent | Job | Tools (Python functions; numbers come only from here) |
|---|---|---|
| Supervisor | routes the request, keeps shared state | — |
| Allocation agent | builds the four portfolios | `hrp`, `nco`, `min_var`, `equal_weight` |
| Stress agent | replays 2008 and 2020 (flags ETFs not yet listed) | `stress_test` |
| Explainer agent | explains the clusters in plain language | `dendrogram_data` |
| **Risk agent (critic, veto)** | rejects any weight above 40% or a crisis drawdown above the user's limit; sends the portfolio back at most twice | `concentration`, `max_drawdown` |

Five rules for the app:
- An LLM never produces a number; every number shown comes from a tool call.
- The engine settings are frozen and never re-tuned in the app.
- The critic can veto.
- A human approves the final portfolio with a button.
- Every agent step and tool call is shown as an audit trail.

A demo mode with cached scenarios lets the app open without an API key.

**Agent testing:** ten scenarios, three of them hostile (empty required field, off-topic request, prompt injection), with a reported pass rate.

## 6. Risks and limitations

- **One historical path.** Twenty years of monthly rebalancing is a single sample; differences in volatility may not be statistically significant, so the comparison will be reported with that caveat.
- **Universe chosen today.** The 20 ETFs are known survivors; results describe this universe, not every possible one.
- **Long-only constraint.** It changes minimum-variance from its textbook (unconstrained) form. All methods share the same constraint, so the comparison stays fair.
- **No return forecasts.** HRP and minimum-variance ignore expected returns by design, so the study is about risk, not return prediction.

## 7. Timeline

| Date | Milestone |
|---|---|
| 12/1–12/3 | Setup, data download and checks, build team (done) |
| 12/4 | Proposal submitted |
| 12/5–12/9 | Engine (four methods + RMT), walk-forward backtest, audit |
| 12/10–12/14 | Agents, Streamlit app, demo mode, scenario tests, deployment |
| 12/15–12/17 | Report and slides |
| 12/18 | Presentation (about 5 minutes) |

## References

- DeMiguel, V., Garlappi, L. & Uppal, R. (2009). Optimal versus naive diversification: How inefficient is the 1/N portfolio strategy? *Review of Financial Studies*, 22(5).
- López de Prado, M. (2016). Building diversified portfolios that outperform out of sample. *Journal of Portfolio Management*, 42(4).
- Markowitz, H. (1952). Portfolio selection. *Journal of Finance*, 7(1).
