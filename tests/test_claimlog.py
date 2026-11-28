"""Tests for claim date logic, storage, and CLI."""

from __future__ import annotations

from datetime import date
from unittest.mock import patch

from claimlog.claim import Claim, parse_date, days_until_deadline, is_overdue
from claimlog.storage import ClaimStore
from claimlog.cli import main


# -------------------- date logic --------------------

def test_parse_date_valid():
    assert parse_date("2026-12-01") == date(2026, 12, 1)
    assert parse_date("2027-01-31") == date(2027, 1, 31)


def test_parse_date_invalid():
    for bad in ["2026-13-01", "12-01-2026", "not-a-date", "", "2026-02-30"]:
        try:
            parse_date(bad)
        except ValueError:
            continue
        raise AssertionError(f"expected ValueError for {bad!r}")


def test_days_until_deadline():
    today = date(2026, 11, 28)
    assert days_until_deadline("2026-12-01", today) == 3
    assert days_until_deadline("2026-11-28", today) == 0
    assert days_until_deadline("2026-11-27", today) == -1


def test_is_overdue():
    today = date(2026, 11, 28)
    assert is_overdue("2026-12-01", today) is False
    assert is_overdue("2026-11-28", today) is False
    assert is_overdue("2026-11-27", today) is True


# -------------------- claim model --------------------

def test_claim_validate_rejects_bad():
    claim = Claim(claim_number="", adjuster="A", deadline="2026-12-01", payout=100.0)
    try:
        claim.validate()
    except ValueError:
        pass
    else:
        raise AssertionError("expected ValueError for empty claim_number")

    claim = Claim(claim_number="C1", adjuster="A", deadline="2026-13-01", payout=100.0)
    try:
        claim.validate()
    except ValueError:
        pass
    else:
        raise AssertionError("expected ValueError for bad deadline")

    claim = Claim(claim_number="C1", adjuster="A", deadline="2026-12-01", payout=-5.0)
    try:
        claim.validate()
    except ValueError:
        pass
    else:
        raise AssertionError("expected ValueError for negative payout")


def test_claim_roundtrip():
    claim = Claim(
        claim_number="CA-44821",
        adjuster="Rivera",
        deadline="2026-12-15",
        payout=1250.50,
        notes="water damage",
    )
    data = claim.to_dict()
    restored = Claim.from_dict(data)
    assert restored.claim_number == "CA-44821"
    assert restored.payout == 1250.50
    assert restored.status == "open"
    assert restored.days_remaining == claim.days_remaining


# -------------------- storage --------------------

def test_storage_add_list_find(tmp_path):
    store = ClaimStore(str(tmp_path / "claims.json"))
    c1 = Claim(claim_number="CA-1", adjuster="Rivera", deadline="2026-12-01", payout=100.0)
    c2 = Claim(claim_number="CA-2", adjuster="Lee", deadline="2026-11-01", payout=200.0)
    store.add(c1)
    store.add(c2)
    listed = store.list()
    assert [c.claim_number for c in listed] == ["CA-1", "CA-2"]
    assert store.find("CA-1").adjuster == "Rivera"
    assert store.find("CA-99") is None


def test_storage_update_remove(tmp_path):
    store = ClaimStore(str(tmp_path / "claims.json"))
    c = Claim(claim_number="CA-1", adjuster="Rivera", deadline="2026-12-01", payout=100.0)
    store.add(c)
    c.payout = 999.0
    assert store.update(c) is True
    assert store.find("CA-1").payout == 999.0
    assert store.remove("CA-1") is True
    assert store.find("CA-1") is None
    assert store.remove("CA-1") is False


def test_storage_export_csv(tmp_path):
    store = ClaimStore(str(tmp_path / "claims.json"))
    store.add(Claim(claim_number="CA-1", adjuster="Rivera", deadline="2026-12-01", payout=100.0, notes="x"))
    out = tmp_path / "out.csv"
    count = store.export_csv(str(out))
    assert count == 1
    text = out.read_text(encoding="utf-8")
    assert "CA-1" in text
    assert "Rivera" in text
    assert "100.0" in text


def test_storage_missing_file_is_empty(tmp_path):
    store = ClaimStore(str(tmp_path / "nonexistent.json"))
    assert store.list() == []


# -------------------- CLI --------------------

def run_cli(argv):
    return main(argv)


def test_cli_add_and_list(tmp_path, monkeypatch):
    storage_path = tmp_path / "claims.json"
    assert run_cli(["--storage", str(storage_path), "add",
                    "--claim-number", "CA-44821",
                    "--adjuster", "Rivera",
                    "--deadline", "2026-12-01",
                    "--payout", "1250.5",
                    "--notes", "water damage"]) == 0
    assert run_cli(["--storage", str(storage_path), "list"]) == 0


def test_cli_show_and_export(tmp_path, monkeypatch, capsys):
    storage_path = tmp_path / "claims.json"
    run_cli(["--storage", str(storage_path), "add",
             "--claim-number", "CA-44821",
             "--adjuster", "Rivera",
             "--deadline", "2026-12-01",
             "--payout", "1250.5"])
    run_cli(["--storage", str(storage_path), "show", "CA-44821"])
    out = capsys.readouterr().out
    assert "CA-44821" in out
    assert "Rivera" in out

    csv_path = tmp_path / "claims.csv"
    assert run_cli(["--storage", str(storage_path), "export", "--output", str(csv_path)]) == 0
    assert csv_path.read_text(encoding="utf-8").startswith("claim_number,adjuster")


def test_cli_status(tmp_path, monkeypatch):
    storage_path = tmp_path / "claims.json"
    run_cli(["--storage", str(storage_path), "add",
             "--claim-number", "CA-1", "--adjuster", "Rivera",
             "--deadline", "2026-12-01", "--payout", "100"])
    assert run_cli(["--storage", str(storage_path), "status"]) == 0


def test_cli_remove(tmp_path):
    storage_path = tmp_path / "claims.json"
    run_cli(["--storage", str(storage_path), "add",
             "--claim-number", "CA-1", "--adjuster", "Rivera",
             "--deadline", "2026-12-01", "--payout", "100"])
    assert run_cli(["--storage", str(storage_path), "remove", "CA-1"]) == 0
    assert run_cli(["--storage", str(storage_path), "remove", "CA-1"]) == 1
