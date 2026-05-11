import os
from pathlib import Path


CREDENTIALS_PATH = Path(
    os.getenv("GOOGLE_CREDENTIALS_PATH", "~/.config/expense-tracker/credentials.json")
).expanduser()

SPREADSHEET_ID = os.getenv("SPREADSHEET_ID", "")

SCOPES = [
    "https://spreadsheets.google.com/feeds",
    "https://www.googleapis.com/auth/drive",
]

SHEET_TRANSACTIONS = "Транзакции"
SHEET_INCOME = "Доход"
SHEET_CATEGORIES = "Категории"
SHEET_WEEKLY = "Еженедельный отчет"
SHEET_MONTHLY = "Ежемесячный отчет"
