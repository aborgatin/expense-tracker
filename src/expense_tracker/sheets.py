import gspread
from google.oauth2.service_account import Credentials
from . import config


def get_client() -> gspread.Client:
    creds = Credentials.from_service_account_file(
        str(config.CREDENTIALS_PATH), scopes=config.SCOPES
    )
    return gspread.authorize(creds)


def get_spreadsheet() -> gspread.Spreadsheet:
    if not config.SPREADSHEET_ID:
        raise ValueError("SPREADSHEET_ID is not set. Check your .env file.")
    client = get_client()
    return client.open_by_key(config.SPREADSHEET_ID)


def append_rows(sheet_name: str, rows: list[list]) -> None:
    spreadsheet = get_spreadsheet()
    worksheet = spreadsheet.worksheet(sheet_name)
    worksheet.append_rows(rows, value_input_option="USER_ENTERED")
