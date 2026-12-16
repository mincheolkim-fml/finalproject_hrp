# Audit log

Verdicts of the leakage-auditor, appended by the orchestrator. Only results with a PASS here may be cited in the report.

| # | Date | Gate | Files audited | Verdict | Notes |
|---|---|---|---|---|---|
| 1 | 2026-12-16 | ① data + ② backtest | data_download.py, data_clean.py, data/clean/*, data_check.csv, corr heatmap; config.py, portfolio.py, backtest.py; report/pending/* (7-strategy grid), engine_config.json | **PASS** | Weights recomputed at 2008-03-31, 2008-04-30, 2020-02-28 match exactly; HYG excluded before 2008-04-10; trades at t+1; daily net returns and 5 bp costs reproduced to 1e-17; weights ≥ 0, sum 1; no ffill/bfill; 7 trials used in DSR; seed 42; no keys in history. Disclose: SHY weight ≈ 0.97 (min-var), 0.88 (HRP), 0.96 (NCO); Sharpe/DSR use rf = 0; sub-period dates are ex-post peak/trough (reporting only); heatmap is full-sample, descriptive. Conflict: app 40% weight cap would veto every min-var/HRP/NCO portfolio — decide before gate ③. |
| 2 | 2026-12-16 | ② re-audit | post-hoc ex-SHY universe (*_ex_shy), rf_download.py + rf_daily.parquet (3-month T-bill), excess-return Sharpe/DSR, trials.csv (14 rows), make_figures.py + fig1–fig5 | **PASS** | Main and ex-SHY weights recomputed at 4 dates, max diff 0.0; SHY absent from ex-SHY; rf aligned by date, carried forward on 5 bill holidays only, used only in metrics; Sharpe and DSR reproduced by hand with 14 trials; figures read saved files only, 150 dpi, fig1 numbers match CSVs. Disclose in report: ex-SHY is post-hoc, DSR counts 14 trials; T-bill rate slightly negative on some days (min −0.105%/yr); sub-period dates ex-post. Open: 40% weight cap in app. Results moved from pending/ to report/ (tables) and report/series/ (daily returns, weights, trades). |

`report/data_check.csv` and `figures/corr_heatmap_clustered.png` (made before the build team existed) were covered by audit ① in row 1.
