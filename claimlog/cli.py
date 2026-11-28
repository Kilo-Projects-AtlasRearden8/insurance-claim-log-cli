"""Command-line interface for the insurance claim log."""

from __future__ import annotations

import argparse
import sys
from typing import List, Optional

from .claim import Claim, parse_date
from .storage import ClaimStore


def _fmt_claim(c) -> str:
    return (
        f"{c.claim_number} | {c.adjuster} | deadline {c.deadline} "
        f"| payout {c.payout:.2f} | status {c.status} "
        f"| {c.days_remaining} days remaining"
    )


def cmd_add(args: argparse.Namespace, store: ClaimStore) -> int:
    claim = Claim(
        claim_number=args.claim_number,
        adjuster=args.adjuster,
        deadline=args.deadline,
        payout=args.payout,
        notes=args.notes or "",
    )
    claim.validate()
    store.add(claim)
    print(f"Added claim {claim.claim_number}")
    return 0


def cmd_list(args: argparse.Namespace, store: ClaimStore) -> int:
    claims = store.list()
    if not claims:
        print("No claims logged yet.")
        return 0
    for c in claims:
        marker = " [OVERDUE]" if c.overdue else ""
        print(f"{_fmt_claim(c)}{marker}")
    return 0


def cmd_show(args: argparse.Namespace, store: ClaimStore) -> int:
    claim = store.find(args.claim_number)
    if claim is None:
        print(f"Claim {args.claim_number} not found.")
        return 1
    print(f"Claim number: {claim.claim_number}")
    print(f"Adjuster:     {claim.adjuster}")
    print(f"Deadline:     {claim.deadline} ({claim.days_remaining} days remaining)")
    print(f"Payout:       {claim.payout:.2f}")
    print(f"Status:       {claim.status}")
    print(f"Filed on:     {claim.filed_on}")
    if claim.notes:
        print(f"Notes:        {claim.notes}")
    return 0


def cmd_export(args: argparse.Namespace, store: ClaimStore) -> int:
    count = store.export_csv(args.output)
    print(f"Exported {count} claim(s) to {args.output}")
    return 0


def cmd_remove(args: argparse.Namespace, store: ClaimStore) -> int:
    if store.remove(args.claim_number):
        print(f"Removed claim {args.claim_number}")
        return 0
    print(f"Claim {args.claim_number} not found.")
    return 1


def cmd_status(args: argparse.Namespace, store: ClaimStore) -> int:
    claims = store.list()
    open_count = sum(1 for c in claims if c.status == "open")
    overdue_count = sum(1 for c in claims if c.overdue)
    total_payout = sum(c.payout for c in claims)
    print(f"Total claims: {len(claims)}")
    print(f"Open:         {open_count}")
    print(f"Overdue:      {overdue_count}")
    print(f"Total payout: {total_payout:.2f}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="claimlog",
        description="Log insurance claims locally: claim numbers, adjusters, deadlines, payouts.",
    )
    parser.add_argument(
        "--storage",
        default="claims.json",
        help="Path to the local JSON storage file (default: claims.json)",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_add = sub.add_parser("add", help="Add a new claim")
    p_add.add_argument("--claim-number", required=True)
    p_add.add_argument("--adjuster", required=True)
    p_add.add_argument("--deadline", required=True, help="Deadline YYYY-MM-DD")
    p_add.add_argument("--payout", type=float, required=True)
    p_add.add_argument("--notes", default="")
    p_add.set_defaults(func=cmd_add)

    p_list = sub.add_parser("list", help="List all claims")
    p_list.set_defaults(func=cmd_list)

    p_show = sub.add_parser("show", help="Show one claim")
    p_show.add_argument("claim_number")
    p_show.set_defaults(func=cmd_show)

    p_export = sub.add_parser("export", help="Export claims to CSV")
    p_export.add_argument("--output", required=True, help="CSV output path")
    p_export.set_defaults(func=cmd_export)

    p_remove = sub.add_parser("remove", help="Remove a claim")
    p_remove.add_argument("claim_number")
    p_remove.set_defaults(func=cmd_remove)

    p_status = sub.add_parser("status", help="Show summary counts")
    p_status.set_defaults(func=cmd_status)

    return parser


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    store = ClaimStore(args.storage)
    return args.func(args, store)


if __name__ == "__main__":
    sys.exit(main())
