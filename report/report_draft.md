# Final report draft: Project #1 (HRP)

Format to copy from the proposal .docx: Times New Roman 12 pt, A4, 1-inch margins; bold title block (title / course / names); bold centered project heading; numbered bold section headings; plain body text; figure captions italic and centered, "Figure n. ...". Tables: same font, captions above ("Table n. ...").

Every number below comes from `report/results_main.csv`, `report/results_main_ex_shy.csv`, `report/results_subperiods*.csv`, `report/trials.csv` or `report/series/weights_*.csv` (audited, see `report/audit_log.md`).
Each section is followed by a Korean **해설** block. These notes are for understanding only; they are not part of the report.

---

**Project #1: Optimal Portfolio Construction Using HRP**

## 1. Research Question

Every portfolio allocation method turns a noisy covariance matrix into weights, and the two classical answers fail in opposite directions. The equal-weight (1/N) portfolio estimates nothing, so it ignores volatility and correlation. The minimum-variance portfolio relies entirely on the estimated covariance matrix. Because it effectively inverts that matrix, small estimation errors can become extreme, unstable weights. Hierarchical Risk Parity (HRP) sits between the two: it uses the correlation structure but never inverts the matrix.

**Research question:** Does HRP deliver lower out-of-sample risk than minimum-variance and 1/N for a multi-asset ETF universe over 2005–2025, after transaction costs?

**Hypothesis:** HRP has lower volatility and turnover than minimum-variance, and lower volatility than 1/N.

> **해설:** 제안서 1번을 짧게 줄인 버전이에요. 리포트에서는 배경을 길게 쓸 필요가 없고, "두 방법이 반대 방향으로 실패한다 → HRP는 그 중간"이라는 논리와 질문, 가설만 남기면 됩니다. 가설은 제안서와 똑같이 둬야 해요. 그래야 4번에서 "가설이 맞았나?"를 판정할 수 있어요.

## 2. Data

**Universe and source.** The data are daily adjusted close prices of 20 ETFs from yfinance, 2004-01-02 to 2025-12-31:
- nine US equity sectors
- three equity indices (SPY, EFA, EEM)
- three Treasury funds (SHY, IEF, TLT)
- two credit funds (LQD, HYG)
- three real assets (GLD, DBC, VNQ)

**Data checks.** No ETF has a missing day after it starts trading. Four ETFs start late (VNQ, GLD, DBC, HYG). Each ETF enters the universe only once it has a full 252-day history, and prices are never filled forward or backward.

**Risk-free rate.** The 3-month T-bill rate (yfinance ^IRX) is used only to compute Sharpe ratios. It was slightly negative on a few days (minimum −0.105% a year).

> **해설:** 제안서 2번과 거의 같고, 바뀐 건 마지막 문장(무위험수익률)뿐이에요. 상관 히트맵(제안서 Figure 1)은 리포트에서는 빼거나 작게 줄이는 걸 추천합니다. 남긴다면 캡션에 "full common sample, descriptive only" (전체 기간으로 계산한 설명용 그림이고 백테스트에는 쓰지 않음)를 꼭 붙이세요. 결과 그림을 넣을 자리가 더 중요해요.

## 3. Methodology and Honest Test

**Walk-forward backtest.** The backtest runs once, as a walk-forward pass from February 2005 to December 2025 (251 monthly rebalances). At each month-end, the covariance matrix is estimated from the past 252 trading days, using only the ETFs eligible at that date.

**Methods compared.** Four long-only, fully invested methods are compared:
- **1/N**
- **minimum-variance:** a constrained solver with no short positions
- **HRP:** single linkage and recursive bisection
- **NCO:** reported in one row

Each covariance-based method is also run on a correlation matrix denoised with random matrix theory (RMT).

**Trading and costs.**
- Weights are traded at the next day's close, never at the close they were computed on.
- Weights drift with prices until the next rebalance.
- Every trade, including 1/N, pays 5 basis points per side on turnover.

**Honest-test controls.**
- No estimate uses data after its date.
- All settings were fixed before the run.
- Every configuration is logged, and the Deflated Sharpe Ratio (DSR) is computed from the full trial count.
- Purging and embargo are not needed: there are no overlapping labels, and the estimation window always ends before the holding month begins.
- An independent leakage audit recomputed the weights, the trade timing and the costs, and passed both audit rounds.

**Post-hoc robustness check.** The main run showed that every risk-minimizing method put almost all of its weight in SHY, a short-term Treasury fund that behaves like cash. After seeing this, the whole backtest was repeated without SHY (19 ETFs). This second run was added after the first results, so it is labeled post-hoc, and its 7 configurations are counted as additional trials (14 in total).

**Metrics.**
- **Primary:** annualized volatility.
- **Secondary:** maximum drawdown, Sharpe ratio (excess over T-bills), average monthly turnover, and the effective number of assets (1/Σw², averaged over rebalances).

> **해설:**
> - 이 섹션의 목적은 "결과를 믿어도 되는 이유"를 보여주는 거예요. Test 항목이 25점으로 가장 크니까, 짧게라도 규칙을 하나씩 대응시키세요.
> - **꼭 들어가야 할 3가지:**
>   - 다음 날 매매 (t+1)
>   - 1/N 포함 모든 전략에 비용 5bp
>   - SHY 제외 분석은 결과를 보고 나서 추가했다(post-hoc)는 것, 그리고 시도 14개를 DSR에 반영했다는 것
> - **effective number of assets(실효 자산 수):** "실제로 몇 개 자산에 고르게 나눈 것과 같은가"를 뜻해요. 1/N이면 거의 20, 한 자산에 몰리면 1에 가까워집니다.

## 4. Results

Table 1 compares the four methods in both universes, and Figure 1 shows the volatility and drawdown side by side.

*Table 1. Out-of-sample results, Feb 2005 – Dec 2025, after 5 bp costs*

| | 1/N | Min-variance | HRP | NCO |
|---|---|---|---|---|
| **20 ETFs (with SHY)** | | | | |
| Annualized volatility | 13.1% | **1.4%** | 1.9% | 1.5% |
| Maximum drawdown | −41.0% | −5.8% | −7.6% | −5.7% |
| Sharpe ratio | **0.54** | 0.19 | 0.23 | 0.13 |
| Avg. monthly turnover | 2.9% | 1.5% | 3.3% | 1.4% |
| Effective no. of assets | 19.7 | 1.1 | 1.3 | 1.1 |
| **19 ETFs (without SHY, post-hoc)** | | | | |
| Annualized volatility | 13.8% | **5.2%** | 6.7% | 6.1% |
| Maximum drawdown | −42.9% | −18.1% | −19.1% | −21.0% |
| Sharpe ratio | **0.54** | 0.36 | 0.48 | 0.30 |
| Avg. monthly turnover | 2.9% | 11.6% | 14.8% | 12.3% |
| Effective no. of assets | 18.7 | 2.4 | 6.2 | 2.7 |

*Figure 1. Annualized volatility and maximum drawdown by method (solid: with SHY; light: without SHY)* → `figures/fig1_risk_comparison.png`

**Finding 1 – With a cash-like asset, risk minimization becomes "hold cash."** In the 20-ETF universe, the average SHY weight is 96.6% for minimum-variance, 87.9% for HRP and 96.2% for NCO (Figure 2, top row). All three have very low volatility (1.4–1.9%) because they mostly hold a short-term Treasury fund. The comparison therefore says little about how the methods diversify.

*Figure 2. Weights by asset class at each rebalance* → `figures/fig3_weights_over_time.png`

**Finding 2 – Without SHY, HRP diversifies far more, but minimum-variance still has the lowest volatility.** Once SHY is removed, the methods behave very differently:
- **Minimum-variance** concentrates in Treasuries (53% on average) and credit (29%). Its average largest single weight is 59%.
- **HRP** spreads across credit (37%), Treasuries (29%), equities (23%) and real assets (11%). Its average largest weight is 31%, and its effective number of assets is 6.2 against 2.4.
- **Volatility:** HRP is 6.7% against 5.2% for minimum-variance.
- **Sharpe ratio:** HRP is 0.48, the highest of the risk-based methods.

**Finding 3 – Nothing beats 1/N on Sharpe ratio after costs, and no Sharpe ratio is significant.**
- 1/N has the highest Sharpe ratio in both universes (0.54), but it pays for it in risk. Without SHY its volatility is about twice HRP's (13.8% against 6.7%), and its drawdown reached −41% to −43%.
- After 14 trials, no strategy has a DSR above 0.95. The highest are 1/N at 0.90 and HRP without SHY at 0.84–0.85. So none of the Sharpe differences should be read as significant.

**Finding 4 – Crises show where each method's protection comes from** (Figure 3, `report/results_subperiods*.csv`):
- **2008 financial crisis:** 1/N lost 39.4%, while HRP gained 4.6% (with SHY) or lost only 6.3% (without SHY).
- **COVID-19 crash, 2020:** without SHY, HRP lost 17.1% against 9.6% for minimum-variance. Going into 2020, HRP held more equities (25% against 3%) and real assets (11% against 1%).
- **2022 rate shock:** stocks and bonds fell together. Without SHY, the risk-based methods lost more than 1/N: HRP 12.1% and minimum-variance 13.6%, against 9.7% for 1/N. With SHY, they lost less (about 4–5% against 9.4%).

*Figure 3. Total return in three crisis periods (dates chosen after the fact, for reporting only)* → `figures/fig5_crises.png`

**RMT denoising** changed the results only slightly:
- Sharpe ratios moved by at most 0.03 and volatility by at most 0.3 percentage points.
- It did not consistently reduce turnover.

**Hypothesis check:**
- HRP has lower volatility than 1/N in both universes: **supported**.
- HRP has lower volatility and turnover than minimum-variance: **not supported**.

> **해설:**
> - **표 하나에 두 유니버스를 위아래로 넣었어요.** 읽는 사람이 "SHY가 있을 때와 없을 때"를 한눈에 비교할 수 있게요. 굵게 표시한 건 각 행에서 가장 좋은 값입니다.
> - **핵심 메시지 4개:**
>   1. 현금 같은 자산이 있으면 위험 최소화 방법은 결국 현금을 들고 있게 된다.
>   2. 현금을 빼면 HRP가 훨씬 넓게 분산한다. 하지만 변동성 자체는 최소분산이 더 낮다. 최소분산은 "변동성 최소화"가 목표 그 자체라서 당연한 결과예요.
>   3. 샤프 비율로는 1/N이 가장 높고, DSR로 보면 어떤 차이도 통계적으로 유의하지 않다.
>   4. 위기 때 무엇이 보호해 주는지는 시기마다 다르다. 2008년에는 채권이 보호해 줬고, 2020년에는 HRP가 주식과 실물자산을 더 들고 있어서 더 크게 떨어졌고, 2022년에는 주식과 채권이 같이 떨어졌다.
> - **2022년 결과가 특히 좋은 이야깃거리예요.** 위험 기반 방법들은 "주식과 채권이 반대로 움직인다"는 과거 252일의 관계를 믿고 채권을 많이 들었는데, 2022년에는 그 관계가 깨졌습니다. 과거 데이터로 추정하는 방법의 한계를 보여주는 사례예요.
> - **가설 판정은 숨기지 말고 명시하세요.** Brief에 "정직한 부정적 결과도 만점 가능"이라고 되어 있어요.
> - **그림이 너무 많으면** Figure 1(위험 비교)과 Figure 2(비중 변화) 두 개만 넣고, 위기 구간은 숫자로만 써도 됩니다.

## 5. Product: Portfolio Builder

The frozen engine is served as a Streamlit app, *Portfolio Builder*. A user selects ETFs, a date and a maximum acceptable drawdown, and a team of agents built with LangGraph responds:
- An **Allocation agent** builds the four portfolios.
- A **Stress agent** replays the 2008 and 2020 crises.
- An **Explainer agent** describes the clusters behind HRP.
- A **Risk agent** acts as a critic with a veto. It rejects any portfolio with a single weight above 40% or a crisis drawdown beyond the user's limit, and explains why.

The user approves or rejects the final portfolio with a button. Every number in the app comes from a Python tool that calls the frozen engine, never from the language model, and every agent step is shown as an audit trail.

The engine settings are frozen in `models/engine_config.json`; the app does not re-estimate or re-tune them.

The Risk agent's veto has a practical side effect. With SHY in the selection, minimum-variance, HRP and NCO are typically vetoed for concentration, which turns Finding 1 into a visible warning for the user.

[Screenshot of a normal request and of a blocked hostile request; agent pass rate on 10 test scenarios: to be added after the app is built.]

> **해설:**
> - 앱은 아직 만드는 중이라, 지금은 설계 중심으로 썼어요. 앱이 완성되면 스크린샷 2장과 시나리오 통과율(예: "9 of 10 scenarios passed, all 3 hostile requests blocked")을 넣으면 됩니다.
> - **마지막 문단이 포인트예요.** "40% 제한 때문에 SHY가 있으면 거부된다"를 단점이 아니라 **분석 결과가 앱 기능으로 이어진 것**으로 설명하는 거예요.

## 6. Discussion and Limitations

The main lesson is that "lower risk" depends heavily on what the universe contains. With a cash-like asset available, every risk-minimizing method converges to cash, and the question of how to diversify barely arises. Without it, HRP delivers what it promises in structure: broad, stable diversification without short positions or extreme bets. However, it does not deliver the lowest volatility, and it does not beat 1/N after costs on a risk-adjusted basis.

**Limitations:**
- **One historical path.** The study covers a single 21-year path, and none of the Sharpe differences is significant after accounting for 14 trials.
- **Post-hoc robustness universe.** The universe without SHY was chosen after seeing the main results.
- **Ex-post crisis dates.** The crisis windows were chosen after the fact and are used for description only.
- **Long-only constraint.** It changes minimum-variance from its textbook unconstrained form.
- **Fixed look-back.** The 252-day window was not varied.

**Natural extensions:**
- other look-back windows
- a volatility-matched comparison (scaling each portfolio to the same risk)
- a universe without any Treasury funds

> **해설:**
> - **결론 한 줄:** "위험이 낮다는 건 유니버스에 뭐가 들어 있느냐에 크게 달려 있다. HRP는 구조적으로는 약속한 대로 넓고 안정적으로 분산하지만, 변동성이 가장 낮지도 않고 1/N을 이기지도 못했다."
> - 한계에 사후 분석과 사후 기간 선택을 직접 적는 게 Test 점수에 오히려 도움이 됩니다. 감사에서 공개하라고 지적한 항목들이기도 해요.
> - 확장 아이디어 3개는 발표 마지막 "Next"에 그대로 쓸 수 있어요.

## References

- Bailey, D. H. & López de Prado, M. (2014). The Deflated Sharpe Ratio: Correcting for selection bias, backtest overfitting and non-normality. *Journal of Portfolio Management*, 40(5).
- DeMiguel, V., Garlappi, L. & Uppal, R. (2009). Optimal versus naive diversification: How inefficient is the 1/N portfolio strategy? *Review of Financial Studies*, 22(5).
- López de Prado, M. (2016). Building diversified portfolios that outperform out of sample. *Journal of Portfolio Management*, 42(4).

Repository: https://github.com/mincheolkim-fml/finalproject_hrp
