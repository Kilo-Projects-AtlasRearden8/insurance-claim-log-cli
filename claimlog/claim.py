"""Claim data model and date logic."""

from __future__ import annotations

from dataclasses import dataclass, field, asdict
from datetime import date, datetime
from typing import Optional


DATE_FORMAT = "%Y-%m-%d"


def parse_date(value: str) -> date:
    """Parse a YYYY-MM-DD string into a date, raising ValueError on bad input."""
    try:
        return datetime.strptime(value, DATE_FORMAT).date()
    except (ValueError, TypeError) as exc:
        raise ValueError(f"Invalid date '{value}': use YYYY-MM-DD") from exc


def days_until_deadline(deadline: str, today: Optional[date] = None) -> int:
    """Days remaining until the deadline (negative if already overdue)."""
    if today is None:
        today = date.today()
    return (parse_date(deadline) - today).days


def is_overdue(deadline: str, today: Optional[date] = None) -> bool:
    """True when the deadline has already passed."""
    return days_until_deadline(deadline, today) < 0


@dataclass
class Claim:
    """A single insurance claim log entry."""

    claim_number: str
    adjuster: str
    deadline: str
    payout: float
    notes: str = ""
    filed_on: str = field(default_factory=lambda: date.today().isoformat())
    status: str = "open"

    def validate(self) -> None:
        """Raise ValueError if the claim fields are invalid."""
        if not self.claim_number.strip():
            raise ValueError("claim_number is required")
        if not self.adjuster.strip():
            raise ValueError("adjuster is required")
        parse_date(self.deadline)  # validates format
        if self.payout < 0:
            raise ValueError("payout cannot be negative")

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> "Claim":
        return cls(
            claim_number=data["claim_number"],
            adjuster=data["adjuster"],
            deadline=data["deadline"],
            payout=float(data["payout"]),
            notes=data.get("notes", ""),
            filed_on=data.get("filed_on", date.today().isoformat()),
            status=data.get("status", "open"),
        )

    @property
    def overdue(self) -> bool:
        return is_overdue(self.deadline)

    @property
    def days_remaining(self) -> int:
        return days_until_deadline(self.deadline)
