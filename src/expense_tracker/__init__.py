import click
from pathlib import Path
from . import importer, sheets
from .config import SHEET_TRANSACTIONS


@click.group()
def main() -> None:
    pass


@main.command()
@click.argument("csv_file", type=click.Path(exists=True, path_type=Path))
def imports(csv_file: Path) -> None:
    """Import transactions from a Trade Republic CSV export."""
    transactions = importer.parse_trade_republic_csv(csv_file)
    rows = importer.to_sheet_rows(transactions)
    sheets.append_rows(SHEET_TRANSACTIONS, rows)
    click.echo(f"Imported {len(rows)} transactions from {csv_file.name}")
