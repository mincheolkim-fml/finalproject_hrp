# Prompt log

Each prompt given to Claude Code, in order, with a one-line note on the result.

| # | Date | Prompt (summary) | Result |
|---|---|---|---|
| 1 | 2026-11-14 | Step 1: set up the project folder, CLAUDE.md with the 7 course rules plus P3 traps, .gitignore, .env.example, git | Folders, CLAUDE.md, README, first commit |
| 2 | 2026-12-01 | Create venv (Python 3.13), install packages, freeze versions | All imports OK after Smart App Control was turned off; requirements-lock.txt |
| 3 | 2026-12-01 | Step 3: download 20 ETF adjusted closes 2004-2025 with yfinance; report first valid date and missing days; clustered correlation heatmap | 5,535 days; no gaps after inception; late starters VNQ, GLD, DBC, HYG; clusters: bonds / equities+HYG / GLD, DBC |
| 4 | 2026-12-03 | Step 2: build a producer-reviewer team (data-engineer, ml-modeler, leakage-auditor with veto, agent-engineer, app-builder, report-writer); show the list and workflow before creating files | Design shown and approved; 6 files in `.claude/agents/`, build-team section in CLAUDE.md, `report/pending/` staging and `report/audit_log.md` (Harness plugin not used; written directly) |
| 5 | 2026-12-16 | Build the engine (1/N, long-only min-var, HRP, NCO, RMT denoising) and the monthly walk-forward backtest with t+1 execution and 5 bp costs; log trials and DSR | 251 rebalances; risk-based methods put 88-97% in SHY; audit gates ①+② PASS |
| 6 | 2026-12-16 | Add a post-hoc robustness universe without SHY (logged as extra trials) and use the 3-month T-bill (^IRX) as the risk-free rate for Sharpe and DSR | 14 trials in total; gate ② re-audit PASS; results moved to report/ and report/series/ |
| 7 | 2026-12-16 | Draft the final report (proposal docx format, English, Korean notes) and a 5-minute slide outline from audited results only; number-check against CSVs | report_draft.md + slides_outline.md; gate ⑤ BLOCK (2 numbers, 1 explanation, 1 disclosure) → fixed → PASS |
| 8 | 2026-12-17 | Drop NCO and RMT from the report and figures (keep them as counted trials in the DSR); rewrite 3.2 in plain steps | Final_Report_P1_HRP_v2.docx (6 pages, 3-method table); numbers unchanged |
| 9 | 2026-12-17 | Restructure Results: merge 4.1 and 4.2 into Analysis I (with vs. without SHY); 1/N comparison as Analysis II; crises as Analysis III | v2 docx rebuilt, 6 pages; numbers unchanged |
| 10 | 2026-12-17 | Is the crisis section required? Shorten Analysis III to the key points only | Kept (promised in the proposal, used by the app Stress agent); cut to 3 sentences; v3 docx, 6 pages |
| 11 | 2026-12-17 | Slide structure only, matching report v3 (no NCO/RMT, Analysis I-III) | slides_outline.md: 8 slides, about 4 min 50 s |
| 12 | 2026-12-17 | Merge slides 2 and 3 (question + test) | 7 slides, about 4 min 35 s |
| 13 | 2026-12-17 | Split question and test back into two slides (timeline on slide 3) | 8 slides, about 4 min 45 s |
| 14 | 2026-12-17 | Build the Portfolio Builder app: agents.md, tools on the frozen engine, LangGraph agents (Supervisor, Allocation, Stress, Risk veto, Explainer), Streamlit UI with demo mode, 10 test scenarios | Demo mode 10/10 scenarios pass (3/3 hostile blocked); app HRP weights match the audited backtest (max diff < 1e-4); live mode not yet tested (no API key) |
| 15 | 2026-12-17 | Run the independent audit of the app (gates ③ and ④) and fix what it blocks | BLOCK (post-date crisis windows fed the veto; S6/S7 untested LLM path) → fixed → PASS; scenarios 10/10 |
| 16 | 2026-12-17 | Add the audit limitations to the report; where to run the app; my to-do list | Report v4: user section 5 (grammar fixed) + test results and two limitations; user edits to 4.1/4.2 from v2 carried over; 6 pages |
| 17 | 2026-12-17 | Add the deployed app URL | Streamlit Community Cloud app checked: loads in demo mode, scenario 1 gives the same verdicts as locally; URL in README |
| 18 | 2026-12-17 | Check the final report PDF; make a project-structure slide | Final PDF: all must-fix items done; figures/slide_project_structure.png (16:9, 150 dpi) from report/tools/make_structure_slide.py |
| 19 | 2026-12-17 | Draft slides for Results and Analysis I–III | figures/slide_results.png, slide_analysis1-3.png; numbers re-checked against results_main*/results_subperiods* CSVs. Found: 2008 comparison mixed universes (1/N −39.4% is with SHY); like-for-like without SHY is HRP −6.3% vs 1/N −41.4%; fixed in slides, outline and report script; Analysis I subtitle corrected (HRP diversifies more than min-variance, not more than 1/N) |
| 20 | 2026-12-17 | Draft Product and Conclusion slides | figures/slide_product.png (agent flow + screenshot placeholder), slide_conclusion.png (hypothesis ✔/✘, takeaways, limits); numbers from Table 1 |
| 21 | 2026-12-17 | Write the presentation script for the P3 slides | report/presentation_script.md: 626 words (≈4 min 50 s at 130 wpm), Q&A table, delivery tips; numbers match Table 1 and the crisis CSVs |
| 22 | 2026-12-17 | Remove report, proposal and slide drafts and their build scripts from the repository | 18 files deleted (still in git history); prompt log, audit log, results and figures kept; scenarios still 10/10 |
| 23 | 2026-12-17 | Add steps to the README to reproduce the main table, and test them from a fresh clone | Fresh clone + src/backtest.py (6 min 54 s): all 5 result files match report/ exactly; run used the existing Python environment; a clean install from requirements-lock.txt also imports without errors |
| 24 | 2026-12-18 | Score the project against the brief; add the agent flow diagram and the NCO/RMT results to the README | figures/agent_flow.png from src/make_agent_flow.py; README tables generated from results_main*.csv (all 7 configurations, both universes) and dendrogram; demo video link added; engine, results and app unchanged |
