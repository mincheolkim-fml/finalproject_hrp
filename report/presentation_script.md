# Presentation script: P3 (HRP), about 5 minutes

Slide numbers follow the team deck (P3 = slides 2–10). About 130 words per minute.
**Bold** = stress this word. `/` = short pause.

---

### Slide 2 · Title (≈10 s)
Hi, I'm Mincheol Kim. / My project asks one question: / does **Hierarchical Risk Parity**, or HRP, give **lower out-of-sample risk** than minimum-variance and the equal-weight portfolio?

### Slide 3 · Problem, question, hypothesis (≈40 s)
There are two classical ways to turn a covariance matrix into weights, / and they fail in **opposite directions**.
**1/N** ignores the data completely: / no correlation, no volatility.
**Minimum-variance** trusts the data fully. / It **inverts** a noisy covariance matrix, / so small estimation errors become **extreme weights**.
**HRP** sits in between. / It groups similar assets into a tree / and splits the money down the tree, / **without inverting** anything.
So my hypothesis was: / HRP has lower volatility and turnover than minimum-variance, / and lower volatility than 1/N, / over 2005 to 2025, **after transaction costs**.

### Slide 4 · Project structure (≈35 s)
Here is the project in one picture.
I used **20 ETFs**, covering stocks, bonds, credit and real assets, from 2004 to 2025. / An ETF enters only after it has a **full year** of history, / and nothing is filled in.
The engine builds the three portfolios from the **past 252 days**, long-only, / with every setting **fixed in advance**.
The test is **honest**: / I rebalance every month, / trade the **next day**, / pay **5 basis points**, / and count **all 14** configurations I ran in a Deflated Sharpe Ratio. / An independent audit recomputed the weights.
Finally, the same frozen engine powers an **app**.

### Slide 5 · Results (≈25 s)
These are the main results, in **two universes**.
With **SHY**, a short-term Treasury fund, / the risk-based methods look almost **risk-free**: / about 1 to 2 percent volatility.
Without SHY, / the **real comparison** appears. / I'll go through it in three analyses.

### Slide 6 · Analysis I: with vs. without SHY (≈45 s)
Analysis one. / With SHY in the universe, / minimum-variance puts about **97 percent** in SHY, / and HRP about **88 percent**. / So "low volatility" here just means **holding cash**.
I saw this only after the first run, / so I reran everything **without SHY** / and counted those runs as **extra trials**.
Without SHY, the difference is clear: / HRP spreads across about **six** effective assets, / minimum-variance about **two**, / and HRP's largest weight is **31** percent, against **59**.

### Slide 7 · Analysis II: risk-based vs. 1/N (≈40 s)
Analysis two: / the risk-based methods against 1/N.
1/N **pays in risk**: / its volatility is about **twice** HRP's, 13.8 versus 6.7 percent, / and its maximum drawdown is about **minus 43** percent.
But 1/N still has the **best Sharpe ratio**: / 0.54, against 0.48 for HRP.
And after counting **14 trials**, / no Deflated Sharpe Ratio reaches 0.95, / so **none** of these differences is statistically significant.

### Slide 8 · Analysis III: crises (≈30 s)
Analysis three: / crises.
In **2008**, HRP lost about **6** percent, / while 1/N lost **41**, / because Treasuries rose while stocks fell.
But in **2022**, stocks and bonds fell **together**, / and HRP actually lost **more** than 1/N.
So HRP's protection **depends on the kind of crisis**.

### Slide 9 · Application (≈35 s)
Finally, the product. / The frozen engine sits inside a Streamlit app called **Portfolio Builder**.
A supervisor checks the request and **blocks attacks**, / agents build and stress-test the portfolios, / and a **risk agent can veto** any portfolio with more than 40 percent in one ETF.
In this example, with SHY included, / every portfolio is vetoed, / the app rebuilds **without SHY**, / and HRP passes. / That is **Analysis one**, turned into a warning.
Every number comes from **Python tools**, / and all **10** test scenarios passed, / including **3 attacks**.

### Slide 10 · Conclusion (≈30 s)
To conclude, / the hypothesis is only **half supported**. / HRP is less risky than 1/N, / but **not** less risky than minimum-variance, / and it trades more.
Three takeaways. / One: **low risk depends on the universe**. / Give an optimizer cash, and it takes cash.
Two: HRP's strength is **broad, stable diversification**, / not the lowest volatility.
Three: after costs and 14 trials, / **nothing beats 1/N** significantly.
Thank you.

---

**Total ≈ 4 min 50 s.** If you run over, cut the Slide 5 script to one sentence ("Here are the main results; I'll explain them in three analyses."), and in Slide 8, drop the "because…" clause.

## Q&A preparation

| Likely question | Short answer |
|---|---|
| You removed SHY after seeing the results. Isn't that cherry-picking? | Yes, it was post-hoc, so it is labeled post-hoc and its seven runs are counted as extra trials in the Deflated Sharpe Ratio. The original result with SHY is shown first. |
| Why is minimum-variance less volatile than HRP? | Minimizing volatility is exactly its objective, and the long-only constraint keeps its weights from becoming extreme. HRP gives up a little volatility for much broader diversification. |
| What about NCO or RMT denoising? | I tried both. They did not change the conclusions, so they are not shown, but they are counted in the 14 trials. |
| Why no purging or embargo? | There are no overlapping labels: each 252-day window ends before the holding month starts, so there is nothing to purge. |
| Could the app's AI make up numbers? | No. Every number comes from a Python tool; the language model only explains. Text with a number that is not in the tool outputs is replaced by a template. |
| Why did HRP lose more than 1/N in 2022? | HRP leans on bonds to diversify. In 2022, rising rates made stocks and bonds fall together, so that diversification failed. |
| Is the Sharpe difference meaningful? | No. With 14 trials, no Deflated Sharpe Ratio reaches 0.95. |

## 발표 팁 (한국어)
- **숫자는 슬라이드에 있으니 읽기만 하면 돼요.** 외울 건 핵심 셋이에요: **97%/88%**(SHY 비중), **6 vs 2**(유효 종목 수), **0.54**(1/N의 Sharpe).
- **전환 문장을 외워 두세요:** "Analysis one / two / three", "Finally, the product", "To conclude". 이 네 개만 기억하면 흐름이 끊기지 않아요.
- **슬라이드 9:** 말하면서 스크린샷의 **노란 경고 → 빨간 VETO 두 개 → 초록 HRP pass** 순서로 손이나 포인터로 짚어 주세요.
- **연습:** 타이머를 켜고 두 번 읽어 보세요. 5분을 넘으면 위의 "cut" 안내대로 줄이면 됩니다.
