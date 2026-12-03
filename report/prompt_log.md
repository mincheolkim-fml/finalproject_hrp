# Prompt log

Each prompt given to Claude Code, in order, with a one-line note on the result.

| # | Date | Prompt (summary) | Result |
|---|---|---|---|
| 1 | 2026-11-14 | Step 1: set up the project folder, CLAUDE.md with the 7 course rules plus P3 traps, .gitignore, .env.example, git | Folders, CLAUDE.md, README, first commit |
| 2 | 2026-12-01 | Create venv (Python 3.13), install packages, freeze versions | All imports OK after Smart App Control was turned off; requirements-lock.txt |
| 3 | 2026-12-01 | Step 3: download 20 ETF adjusted closes 2004-2025 with yfinance; report first valid date and missing days; clustered correlation heatmap | 5,535 days; no gaps after inception; late starters VNQ, GLD, DBC, HYG; clusters: bonds / equities+HYG / GLD, DBC |
| 4 | 2026-12-03 | Step 2: build a producer-reviewer team (data-engineer, ml-modeler, leakage-auditor with veto, agent-engineer, app-builder, report-writer); show the list and workflow before creating files | Design shown and approved; 6 files in `.claude/agents/`, build-team section in CLAUDE.md, `report/pending/` staging and `report/audit_log.md` (Harness plugin not used; written directly) |
