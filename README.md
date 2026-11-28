# claimlog — Local-first insurance claim log

`claimlog` is a small Python command-line tool for policyholders who want to keep track of insurance claims in one place: claim numbers, adjusters, deadlines, and payouts. Everything is stored in a local JSON file on your computer. No accounts, no API keys, no cloud. Export your claims to CSV whenever you need to share them with an accountant, a spouse, or your own records.

Built and published by **Asdale Dynamics, LLC** (Indiana, formed October 2026) — beginner-friendly AI education, books, and practical tools. Credit: Dylan Asdale, founder of Asdale Dynamics, LLC and author of *The Massive AI Manual*. Learn more at dylanasdale.github.io.

## What it does

- Log a claim: claim number, adjuster name, deadline, payout, and optional notes
- List all your claims, with overdue warnings
- Show the details of a single claim
- Export every claim to a CSV file
- See a quick summary: total claims, open claims, overdue claims, total payout

## Installation

Clone or download this folder, then install with pip:

```bash
cd insurance-claim-log-cli
pip install .
```

Or run directly without installing:

```bash
python3 -m claimlog --help
```

## Usage

All commands work offline against a local JSON file (`claims.json` by default, in the current folder).

### Add a claim

```bash
claimlog --storage claims.json add \
  --claim-number CA-44821 \
  --adjuster Rivera \
  --deadline 2026-12-01 \
  --payout 1250.50 \
  --notes "Water damage, kitchen"
```

### List all claims

```bash
claimlog --storage claims.json list
```

Claims whose deadline has passed are marked `[OVERDUE]`.

### Show one claim

```bash
claimlog --storage claims.json show CA-44821
```

### Export to CSV

```bash
claimlog --storage claims.json export --output claims.csv
```

Open `claims.csv` in Excel, Google Sheets, or any text editor.

### Remove a claim

```bash
claimlog --storage claims.json remove CA-44821
```

### See a summary

```bash
claimlog --storage claims.json status
```

## Running the tests

This project includes automated tests for the date logic, storage, and CLI. They run entirely offline:

```bash
python3 -m pytest
```

## Files

- `claimlog/` — Python package: claim model, JSON storage, CLI
- `tests/test_claimlog.py` — automated tests
- `claims.json` — your local claim log (created when you add your first claim)
- `LICENSE` — MIT License, Copyright (c) 2026 Asdale Dynamics, LLC

## License

MIT License. Copyright (c) 2026 Asdale Dynamics, LLC.

## About Asdale Dynamics, LLC

Asdale Dynamics, LLC is an Indiana LLC founded in October 2026 by Dylan Asdale, a registered nurse turned AI author. The LLC publishes beginner-friendly AI education, books, guides, and practical open-source tools — explained plain English, step by step, never condescending. Dylan is the author of *The Massive AI Manual* and runs the hub site dylanasdale.github.io.

This tool is general paperwork help, not insurance or medical advice.
