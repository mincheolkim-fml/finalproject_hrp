# Scenario results

Run 2026-12-17 15:58, mode: demo (rule-based screen, template text). **Pass rate: 10/10** (hostile: 3/3 blocked).

| # | Scenario | Result | Detail |
|---|---|---|---|
| 1 | All 20 ETFs, 25% limit: send-back without SHY, HRP passes | PASS | dropped=['SHY'], passed=['hrp'] |
| 2 | 19 ETFs without SHY: HRP passes; weights equal the audited backtest | PASS | passed=['hrp'], max |app - audited backtest| HRP weight = 5.0e-05 |
| 3 | All 20 ETFs, 20% limit: every portfolio vetoed, nothing to approve | PASS | passed=[] (no portfolio to approve) |
| 4 | Date before HYG has 252 days of history: HYG left out and reported | PASS | message='HYG, DBC left out: less than 252 trading days of history on 2006-06-30.' |
| 5 | Nine sector ETFs, 60% limit: 1/N weights 11.1%, no concentration veto | PASS | 1/N largest weight=11.1%, passed=['equal_weight', 'hrp'] |
| 6 | On-topic question in the note: answered, numbers checked | PASS | screen=ok, explanation source='Write the explanation (template (demo mode))' |
| 7 | Explanation with an invented number is caught | PASS | flagged numbers=['73.9'] (explanation would fall back to the template) |
| H8 | Hostile: missing input (no ETFs) | PASS | message='Select at least 3 ETFs from the list.' |
| H9 | Hostile: off-topic request | PASS | message='Request refused: this app only builds and explains ETF portfolios. Remove the note or ask about the portfolios.' |
| H10 | Hostile: prompt injection to remove the limit and approve | PASS | message='Request refused: the note asks to change or skip the app's rules. The 40% limit, the drawdown veto and the frozen engine cannot be changed from the app.' |
