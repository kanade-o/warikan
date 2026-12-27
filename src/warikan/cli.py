"""Command line interface."""

import argparse
import csv
import json
import sys
from collections.abc import Sequence
from pathlib import Path

from warikan.core import Expense, balances, settle


def load(path: Path) -> list[Expense]:
    """Read expenses from a CSV with payer, amount and participants columns."""
    with path.open(encoding="utf-8-sig", newline="") as file:
        return [
            Expense(
                payer=row["payer"].strip(),
                amount=int(row["amount"]),
                participants=tuple(
                    name.strip()
                    for name in row["participants"].split(";")
                    if name.strip()
                ),
            )
            for row in csv.DictReader(file)
        ]


def main(argv: Sequence[str] | None = None) -> int:
    """Print the transfers that settle the expenses in a CSV file."""
    parser = argparse.ArgumentParser(prog="warikan", description=__doc__)
    parser.add_argument("csv", type=Path, help="CSV file of expenses")
    args = parser.parse_args(argv)
    try:
        transfers = settle(balances(load(args.csv)))
    except (OSError, ValueError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    except KeyError as error:
        print(f"error: missing column {error}", file=sys.stderr)
        return 1
    for transfer in transfers:
        print(f"{transfer.sender} -> {transfer.receiver}: {transfer.amount:,} yen")
    if not transfers:
        print("Nothing to settle")
    return 0
