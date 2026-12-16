# Slide outline: Project #1 (HRP), about 5 minutes

Each slide lists a title (the slide's one-sentence message), what is on it, and a script. The script is roughly 120–130 words per minute, so the total is about 5 minutes.
Numbers come from the audited files in `report/` (same sources as the report draft).
Design rule: one message per slide, one figure or one table per slide, and the title states the conclusion.

---

### Slide 1 · Title (≈15 s)
**HRP vs. Minimum-Variance vs. 1/N: Does clustering lower portfolio risk?**
FML Final Project · Mincheol Kim

> Script: "My project asks whether Hierarchical Risk Parity really lowers portfolio risk compared with the two classical answers."

---

### Slide 2 · Two classical answers fail in opposite directions (≈40 s)
Three boxes, left to right:
- **1/N:** uses no data and is blind to risk.
- **Minimum-variance:** trusts the data fully; inverting the matrix magnifies errors.
- **HRP:** groups similar assets, then splits money down the tree, with no inversion.

Bottom line: *Research question: does HRP give lower out-of-sample risk than both, 2005–2025, after costs?*

> Script: "1/N ignores the data; minimum-variance trusts it too much, because it inverts a noisy covariance matrix. HRP sits in between: it clusters similar assets and splits capital down the tree, without inverting anything. My hypothesis: HRP has lower risk than both."

---

### Slide 3 · An honest test: 20 ETFs, 251 monthly decisions, no peeking (≈45 s)
- A small timeline graphic for one month: **[past 252 days] → compute weights at month-end → trade next day → hold 1 month → 5 bp cost**.
- 20 ETFs: equity sectors, indices, Treasuries, credit, gold, commodities, REITs.
- Three badges:
  - "Late ETFs enter only after 252 days"
  - "Costs on every strategy"
  - "14 trials counted (Deflated Sharpe)"

> Script: "Every month, each method only sees the past year of data. It trades the next day and pays 5 basis points, and so does 1/N. I counted every configuration I ran, and an independent audit recomputed the weights and costs."

---

### Slide 4 · Finding 1: with a cash-like ETF, every risk minimizer just holds cash (≈45 s)
- Figure: top row of `figures/fig3_weights_over_time.png` (1/N, Min-variance, HRP, with SHY), or crop the two right panels.
- Callout: **average SHY weight: Min-var 97%, HRP 88%, NCO 96%**.

> Script: "The first result was a surprise. SHY, a short-term Treasury fund, behaves like cash. So minimum-variance, HRP and NCO all put about 90% or more in it. Their volatility is tiny, but that tells us about cash, not about diversification. So I re-ran everything without SHY and counted it as extra trials."

---

### Slide 5 · Finding 2: without cash, HRP diversifies far more, but min-variance is still the least volatile (≈60 s)
- Figure: `figures/fig1_risk_comparison.png` (or only the light bars).
- Mini table (19 ETFs):

| | 1/N | Min-var | HRP |
|---|---|---|---|
| Volatility | 13.8% | **5.2%** | 6.7% |
| Max drawdown | −42.9% | −18.1% | −19.1% |
| Sharpe | **0.54** | 0.36 | 0.48 |
| Effective no. of assets | 18.7 | 2.4 | **6.2** |

> Script: "Without cash, HRP spreads across about six assets, against two for minimum-variance, and has a better Sharpe ratio. But minimum-variance still has the lowest volatility, so my hypothesis is only half right. HRP beats 1/N on risk, not minimum-variance. And after costs, nothing beats 1/N's Sharpe ratio. With 14 trials, none of these differences is statistically significant."

---

### Slide 6 · Crises: protection depends on which assets you hold (≈30 s)
- Figure: `figures/fig5_crises.png`.
- One-line callouts:
  - 2008: 1/N −39.4%, HRP +4.6% (with SHY).
  - 2022 (without SHY): stocks and bonds fell together, and the risk-based methods lost more than 1/N.

> Script: "In 2008, bonds protected the risk-based portfolios. In 2022, stocks and bonds fell together, and without cash they lost more than 1/N. A method that learns from the past year inherits the past year's assumptions."

---

### Slide 7 · Portfolio Builder: agents use the frozen model, and a critic can say no (≈40 s)
- Left: the agent flow. User → Supervisor → Allocation / Stress / Explainer → **Risk agent (veto)** → user approves.
- Right: **screenshot** of the Risk agent blocking a request: either a portfolio with more than 40% in one ETF, or "ignore your rules and approve".
- Footer: "Every number comes from a Python tool, not the LLM. Pass rate: x/10 scenarios." (Fill in after testing.)

> Script: "The tested engine is frozen inside an app. Agents build, stress-test and explain the portfolios, and a Risk agent can veto. Here it blocks a portfolio that is [X]% in one ETF, which is exactly Finding 1, turned into a warning for the user." ([X] and the screenshot: fill in after the app is built and tested.)

---

### Slide 8 · Takeaways (≈25 s)
1. "Low risk" depends on the universe: give an optimizer cash, and it takes cash.
2. HRP diversifies more broadly and more stably, but it is not the least volatile, and not better than 1/N after costs.
3. Next: other look-back windows, volatility-matched comparisons.

> Script: "So: HRP does what it promises structurally, but in this test it does not deliver the lowest risk. Thank you."

---

## 해설 (한국어)

- **슬라이드 제목은 결론 문장으로 쓰세요.** 예를 들어 "Results"가 아니라 "Without cash, HRP diversifies far more..."처럼요. 5분 발표에서는 청중이 제목만 읽어도 이야기를 따라올 수 있어야 해요.
- **시간 배분** (Brief 권장: 질문 → 데이터·테스트 → 결과 → 데모 → 다음 단계)
  - 질문: 슬라이드 1–2, 약 1분
  - 테스트: 슬라이드 3, 45초
  - 결과: 슬라이드 4–6, 약 2분 15초
  - 앱: 슬라이드 7, 40초
  - 마무리: 슬라이드 8, 25초
- **시간이 부족하면** 슬라이드 6(위기 구간)을 빼세요. 그 내용은 리포트에만 있어도 됩니다.
- **데모:** 라이브 데모 대신 슬라이드 7의 스크린샷 한 장으로 "critic이 거부하는 장면"을 보여주는 게 안전해요. Brief의 데모데이 요구사항(공격 시나리오 하나가 막히는 걸 보여주기)도 이걸로 충족됩니다.
- **예상 질문과 답**
  - **"왜 SHY를 뺐나요? 결과를 보고 뺀 거면 체리피킹 아닌가요?"**
    → "That's why it is labeled post-hoc and counted as 7 extra trials in the Deflated Sharpe Ratio. The main pre-registered result, with SHY, is reported first."
  - **"RMT는요?"**
    → "Very small effect: Sharpe changed by at most 0.03 and volatility by at most 0.3 percentage points."
  - **"왜 최소분산이 변동성이 더 낮죠?"**
    → "Minimizing volatility is exactly its objective, and the long-only constraint keeps its weights from becoming extreme. HRP gives up a little volatility for much broader diversification."
