# STATUS

## What was built

`claimlog` — a local-first Python CLI for policyholders to log insurance claims: claim numbers, adjusters, deadlines, and payouts. Data lives in a local JSON file (`claims.json` by default); no accounts, no API keys, no network. Includes CSV export and a summary command.

## Project contents

- `idea.md` — quality-gate idea record (VERDICT: BUILD)
- `claimlog/__init__.py` — package exports
- `claimlog/__main__.py` — `python3 -m claimlog` entry point
- `claimlog/claim.py` — Claim dataclass, date parsing, deadline/overdue logic
- `claimlog/storage.py` — ClaimStore: JSON read/write, add/list/find/update/remove, CSV export
- `claimlog/cli.py` — argparse CLI: add, list, show, export, remove, status
- `pyproject.toml` — packaging with `claimlog` console script
- `tests/test_claimlog.py` — 14 automated tests (date logic, model validation, storage, CLI)
- `README.md` — usage instructions with copy-paste commands; credits Asdale Dynamics, LLC
- `LICENSE` — MIT License, Copyright (c) 2026 Asdale Dynamics, LLC

## How to run it

Install:

```bash
pip install .
```

Or run without installing:

```bash
python3 -m claimlog --help
```

Example commands (all offline, against local `claims.json`):

```bash
claimlog add --claim-number CA-44821 --adjuster Rivera --deadline 2026-12-01 --payout 1250.50 --notes "water damage"
claimlog list
claimlog show CA-44821
claimlog export --output claims.csv
claimlog status
```

Custom storage file: `claimlog --storage /path/to/claims.json <command>`

## Verification results

- `python3 -m pytest -v`: **14 passed** (date parsing, deadline math, overdue checks, claim validation, storage CRUD, CSV export, CLI add/list/show/export/status/remove)
- CLI smoke test end-to-end: add, list, show, export to CSV all ran successfully against local JSON storage
- Python version used: 3.13.5; pytest 9.1.1
- No network access required; no secrets, API keys, or personal data in any file

## Known gaps

- Claims are stored as a flat JSON list; no indexing or concurrency locking (single-user local tool)
- Payout stored as a plain number; currency formatting is display-only
- No built-in edit command (use remove + add, or edit `claims.json` directly)
- Status counts treat any non-"open" status as closed; only "open" is distinguished
