# Slide outline: Project #1 (HRP), about 5 minutes

Follows the report v3 (`report/Final_Report_P1_HRP_v3.docx`): three methods (1/N, minimum-variance, HRP), Results as Analysis I–III.
Design rule: one message per slide, one figure or table per slide, and the title states the conclusion.
Numbers come from the audited files in `report/`.

## Overview

| # | Section | Slide title (the message) | Visual | Time |
|---|---|---|---|---|
| 1 | Title | HRP vs. Minimum-Variance vs. 1/N: Does clustering lower portfolio risk? | none | 10 s |
| 2 | Question | Does HRP lower risk than the two classical answers? | three boxes | 35 s |
| 3 | Test | An honest test: 20 ETFs, 251 monthly decisions, no peeking | timeline | 35 s |
| 4 | Analysis I | With cash, risk minimizers hold cash; without it, HRP diversifies more than min-variance | Figure 2 (weights) | 70 s |
| 5 | Analysis II | HRP is less risky than 1/N, but nothing beats 1/N's Sharpe | Figure 1 + mini table | 45 s |
| 6 | Analysis III | HRP's protection depends on the crisis | Figure 3 (crises) | 25 s |
| 7 | Product | Portfolio Builder: agents use the frozen model, and a critic can say no | agent flow + screenshot | 40 s |
| 8 | Conclusion | Hypothesis half supported | three takeaways | 25 s |
| | | | **Total** | **≈ 4 min 45 s** |

---

### Slide 1 · Title
- **HRP vs. Minimum-Variance vs. 1/N: Does clustering lower portfolio risk?**
- FML Final Project · Mincheol Kim (2022195139)

### Slide 2 · Question: Does HRP lower risk than the two classical answers?
- Three boxes:
  - **1/N:** uses no data, blind to risk.
  - **Minimum-variance:** trusts the data fully; inverting the matrix magnifies errors.
  - **HRP:** groups similar assets, then splits money down the tree; no inversion.
- Bottom: *Hypothesis: HRP has lower out-of-sample risk than both, 2005–2025, after costs.*

### Slide 3 · Test: An honest test: 20 ETFs, 251 monthly decisions, no peeking
- Timeline for one month: **past 252 days → weights at month-end → trade next day → hold 1 month → 5 bp cost**.
- Three badges: "Late ETFs enter only after 252 days" · "Costs on every strategy, 1/N too" · "All 14 trials counted (DSR)".

### Slide 4 · Analysis I: With cash, risk minimizers hold cash; without it, HRP diversifies more than min-variance
- Figure: `figures/fig3_weights_over_time.png` (top row: with SHY, bottom row: without SHY).
- Two callouts:
  - With SHY: average SHY weight **Min-var 97%, HRP 88%**.
  - Without SHY: effective no. of assets **HRP 6.2 vs. Min-var 2.4**; largest weight **31% vs. 59%**.

### Slide 5 · Analysis II: HRP is less risky than 1/N, but nothing beats 1/N's Sharpe
- Figure: `figures/fig1_risk_comparison.png`.
- Mini table (19 ETFs, without SHY):

| | 1/N | Min-var | HRP |
|---|---|---|---|
| Volatility | 13.8% | **5.2%** | 6.7% |
| Max drawdown | −42.9% | −18.1% | −19.1% |
| Sharpe | **0.54** | 0.36 | 0.48 |

- Footer: "No DSR above 0.95 → no difference is significant."

### Slide 6 · Analysis III: HRP's protection depends on the crisis
- Figure: `figures/fig5_crises.png`.
- Two callouts:
  - 2008 (without SHY): HRP −6.3% vs. 1/N −41.4%.
  - 2022 (without SHY): stocks and bonds fell together → HRP −12.1% vs. 1/N −9.7%.
- If short on time, skip this slide.

### Slide 7 · Portfolio Builder: agents use the frozen model, and a critic can say no
- Left: agent flow: User → Allocation / Stress / Explainer → **Risk agent (veto)** → user approves.
- Right: screenshot of the Risk agent blocking a request. **[Fill in after the app is built.]**
- Footer: "Every number comes from a Python tool, not the LLM. Pass rate: [x]/10 scenarios."

### Slide 8 · Conclusion: hypothesis half supported
1. HRP has lower risk than 1/N ✔, but not lower than minimum-variance ✘.
2. "Low risk" depends on the universe: give an optimizer cash, and it takes cash.
3. HRP's real strength is broad, stable diversification, not the lowest volatility.

---

## 해설 (한국어)

- **흐름:** 제목(1) → 질문(2) → 테스트(3) → 결과(4–6, 리포트의 Analysis I–III와 같은 순서) → 앱(7) → 결론(8)이에요.
- **NCO·RMT는 슬라이드에 없어요.** 질문이 나오면 이렇게 답하면 됩니다: "We also tried NCO and RMT denoising. They did not change the conclusions, so they are not shown, but they are counted in the 14 trials."
- **시간이 부족하면** 슬라이드 6(위기)을 빼세요. 약 4분 20초로 줄어요.
- **슬라이드 7**은 앱을 만든 뒤 스크린샷과 통과율을 채워야 해요. 그 전까지는 에이전트 흐름 그림만 넣어 두면 됩니다.
- **예상 질문**
  - "SHY는 결과를 보고 뺀 거 아닌가요?" → "Yes, so it is labeled post-hoc and counted as 7 extra trials. The original result with SHY is shown first."
  - "왜 최소분산이 변동성이 더 낮죠?" → "Minimizing volatility is exactly its objective. HRP gives up a little volatility for much broader diversification."
