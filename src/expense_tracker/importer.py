import csv
import json
from pathlib import Path

MCC_MAPPING_PATH = Path(__file__).parent.parent.parent / "mcc_mapping.json"

EXPENSE_TYPES = {"CARD_TRANSACTION", "CARD_TRANSACTION_INTERNATIONAL"}
INVESTMENT_TYPES = {"BUY", "PRIVATE_MARKET_BUY"}
INCOME_TYPES = {"INTEREST_PAYMENT", "DIVIDEND", "BENEFITS_SAVEBACK", "STOCKPERK", "BONUS"}

EXCLUDED_MCC = {
    "6012",  # переводы (Revolut, Wise, банки)
}


def load_mcc_mapping() -> dict[str, str]:
    with open(MCC_MAPPING_PATH, encoding="utf-8") as f:
        return json.load(f)


def _abs_amount(value: str) -> str:
    try:
        return str(abs(float(value)))
    except ValueError:
        return value


def parse_trade_republic_csv(filepath: Path) -> tuple[list[dict], list[dict]]:
    """Return (transactions, income) parsed from CSV.

    transactions — расходы (CARD_TRANSACTION*) и инвестиции (BUY*)
    income       — доходы (DIVIDEND, INTEREST_PAYMENT и т.д.)
    """
    mcc_mapping = load_mcc_mapping()
    unknown_mcc: set[str] = set()
    transactions: list[dict] = []
    income: list[dict] = []

    with open(filepath, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            typ = row["type"]

            if typ in EXPENSE_TYPES:
                mcc = row["mcc_code"]
                if mcc in EXCLUDED_MCC:
                    continue
                category = mcc_mapping.get(mcc, "Прочее")
                if mcc and not mcc_mapping.get(mcc):
                    unknown_mcc.add(mcc)
                transactions.append({
                    "date": row["date"],
                    "amount": _abs_amount(row["amount"]),
                    "name": row["name"],
                    "mcc_code": mcc,
                    "category": category,
                    "transaction_id": row["transaction_id"],
                })

            elif typ in INVESTMENT_TYPES:
                transactions.append({
                    "date": row["date"],
                    "amount": _abs_amount(row["amount"]),
                    "name": row["name"],
                    "mcc_code": "",
                    "category": "Инвестиции",
                    "transaction_id": row["transaction_id"],
                })

            elif typ in INCOME_TYPES:
                income.append({
                    "date": row["date"],
                    "amount": row["amount"],
                    "name": row["name"],
                    "category": "Процентный доход",
                    "description": row["description"],
                    "transaction_id": row["transaction_id"],
                })

    if unknown_mcc:
        print(f"⚠️  Неизвестные MCC-коды (назначено 'Прочее'): {', '.join(sorted(unknown_mcc))}")
        print("   Попроси Claude добавить их в mcc_mapping.json для точной категории")

    return transactions, income


def filter_new(rows: list[dict], existing_ids: set[str]) -> list[dict]:
    return [r for r in rows if r["transaction_id"] not in existing_ids]


def to_transaction_rows(transactions: list[dict]) -> list[list]:
    return [
        [t["date"], t["amount"], t["name"], t["mcc_code"], t["category"], t["transaction_id"]]
        for t in transactions
    ]


def to_income_rows(income: list[dict]) -> list[list]:
    return [
        [i["date"], i["amount"], i["name"], i["category"], i["description"], i["transaction_id"]]
        for i in income
    ]
