import csv
from pathlib import Path
from datetime import datetime


def parse_trade_republic_csv(filepath: Path) -> list[dict]:
    """Parse Trade Republic CSV export into normalized transaction dicts."""
    transactions = []
    with open(filepath, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            transactions.append(_normalize_row(row))
    return transactions


def _normalize_row(row: dict) -> dict:
    return {
        "date": row.get("date", ""),
        "amount": row.get("amount", ""),
        "currency": row.get("currency", "EUR"),
        "description": row.get("description", ""),
        "category": "",
        "source": "Trade Republic",
    }


def to_sheet_rows(transactions: list[dict]) -> list[list]:
    return [
        [t["date"], t["amount"], t["currency"], t["description"], t["category"], t["source"]]
        for t in transactions
    ]
