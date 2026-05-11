import gspread
from google.oauth2.service_account import Credentials
from . import config

TRANSACTIONS_HEADER = ["date", "amount", "name", "mcc_code", "category", "transaction_id"]
INCOME_HEADER = ["date", "amount", "name", "category", "description", "transaction_id"]


def get_client() -> gspread.Client:
    creds = Credentials.from_service_account_file(
        str(config.CREDENTIALS_PATH), scopes=config.SCOPES
    )
    return gspread.authorize(creds)


def get_spreadsheet() -> gspread.Spreadsheet:
    if not config.SPREADSHEET_ID:
        raise ValueError("SPREADSHEET_ID is not set. Check your .env file.")
    return get_client().open_by_key(config.SPREADSHEET_ID)


def _get_existing_ids(worksheet: gspread.Worksheet) -> set[str]:
    rows = worksheet.get_all_values()
    if len(rows) <= 1:
        return set()
    header = rows[0]
    id_col = header.index("transaction_id")
    return {row[id_col] for row in rows[1:] if len(row) > id_col}


def get_existing_transaction_ids() -> set[str]:
    ws = get_spreadsheet().worksheet(config.SHEET_TRANSACTIONS)
    return _get_existing_ids(ws)


def get_existing_income_ids() -> set[str]:
    ws = get_spreadsheet().worksheet(config.SHEET_INCOME)
    return _get_existing_ids(ws)


def append_rows(sheet_name: str, rows: list[list]) -> None:
    ws = get_spreadsheet().worksheet(sheet_name)
    ws.append_rows(rows, value_input_option="USER_ENTERED")


def ensure_headers() -> None:
    spreadsheet = get_spreadsheet()
    for sheet_name, header in [
        (config.SHEET_TRANSACTIONS, TRANSACTIONS_HEADER),
        (config.SHEET_INCOME, INCOME_HEADER),
    ]:
        ws = spreadsheet.worksheet(sheet_name)
        if not ws.row_values(1):
            ws.append_row(header)
