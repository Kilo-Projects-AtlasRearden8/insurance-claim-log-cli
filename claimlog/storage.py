"""Local JSON storage for claims."""

from __future__ import annotations

import json
import os
from typing import List, Optional

from .claim import Claim


class ClaimStore:
    """Persists claims to a local JSON file."""

    def __init__(self, path: str = "claims.json") -> None:
        self.path = path

    def _read_all(self) -> List[Claim]:
        if not os.path.exists(self.path):
            return []
        with open(self.path, "r", encoding="utf-8") as fh:
            raw = fh.read().strip()
        if not raw:
            return []
        data = json.loads(raw)
        if not isinstance(data, list):
            raise ValueError(f"Corrupt storage file {self.path}: expected a list")
        return [Claim.from_dict(item) for item in data]

    def _write_all(self, claims: List[Claim]) -> None:
        with open(self.path, "w", encoding="utf-8") as fh:
            json.dump([c.to_dict() for c in claims], fh, indent=2)

    def add(self, claim: Claim) -> None:
        claims = self._read_all()
        claims.append(claim)
        self._write_all(claims)

    def list(self) -> List[Claim]:
        return sorted(self._read_all(), key=lambda c: c.claim_number)

    def find(self, claim_number: str) -> Optional[Claim]:
        for claim in self._read_all():
            if claim.claim_number == claim_number:
                return claim
        return None

    def update(self, claim: Claim) -> bool:
        claims = self._read_all()
        for idx, existing in enumerate(claims):
            if existing.claim_number == claim.claim_number:
                claims[idx] = claim
                self._write_all(claims)
                return True
        return False

    def remove(self, claim_number: str) -> bool:
        claims = self._read_all()
        filtered = [c for c in claims if c.claim_number != claim_number]
        if len(filtered) == len(claims):
            return False
        self._write_all(filtered)
        return True

    def export_csv(self, path: str) -> int:
        """Write claims to CSV. Returns number of rows written."""
        import csv

        claims = self.list()
        with open(path, "w", encoding="utf-8", newline="") as fh:
            writer = csv.writer(fh)
            writer.writerow(
                [
                    "claim_number",
                    "adjuster",
                    "deadline",
                    "payout",
                    "notes",
                    "filed_on",
                    "status",
                    "days_remaining",
                    "overdue",
                ]
            )
            for claim in claims:
                writer.writerow(
                    [
                        claim.claim_number,
                        claim.adjuster,
                        claim.deadline,
                        claim.payout,
                        claim.notes,
                        claim.filed_on,
                        claim.status,
                        claim.days_remaining,
                        claim.overdue,
                    ]
                )
        return len(claims)
