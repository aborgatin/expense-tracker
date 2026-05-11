import click
from pathlib import Path
from . import importer, sheets
from .config import SHEET_TRANSACTIONS, SHEET_INCOME


@click.group()
def main() -> None:
    pass


@main.command()
@click.argument("csv_file", type=click.Path(exists=True, path_type=Path))
def imports(csv_file: Path) -> None:
    """Import transactions from a Trade Republic CSV export."""
    click.echo("Читаю CSV...")
    transactions, income = importer.parse_trade_republic_csv(csv_file)
    click.echo(f"  Транзакций: {len(transactions)}, доходов: {len(income)}")

    click.echo("Получаю существующие ID из Google Sheets...")
    sheets.ensure_headers()
    existing_tx = sheets.get_existing_transaction_ids()
    existing_inc = sheets.get_existing_income_ids()

    new_tx = importer.filter_new(transactions, existing_tx)
    new_inc = importer.filter_new(income, existing_inc)
    click.echo(f"  Новых транзакций: {len(new_tx)}, новых доходов: {len(new_inc)}")

    if new_tx:
        sheets.append_rows(SHEET_TRANSACTIONS, importer.to_transaction_rows(new_tx))
        click.echo(f"✓ Транзакции: добавлено {len(new_tx)}")

    if new_inc:
        sheets.append_rows(SHEET_INCOME, importer.to_income_rows(new_inc))
        click.echo(f"✓ Доход: добавлено {len(new_inc)}")

    if not new_tx and not new_inc:
        click.echo("Нет новых записей.")
