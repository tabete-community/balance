# balance

`balance` reads an exported SEB account statement and creates interactive
Plotly charts for your balance, transactions, and expenses.

## Features

- Balance over time with 30- and 90-day rolling averages
- Transactions over time with monthly totals and a 3-month rolling average
- Expenses over time with monthly totals and a 3-month rolling average
- Normalization of SEB transaction descriptions and known payment recipients

## Requirements

- Python 3.12 or newer
- [uv](https://docs.astral.sh/uv/)
- An SEB CSV account statement

The CSV must contain these columns:

```text
Bokförd
Valutadatum
Text
Typ
Bokfört saldo
Insättningar/uttag
```

The `Bokförd` and `Valutadatum` columns must use ISO date format
(`YYYY-MM-DD`).

## Installation path

Clone the repository and install the project environment:

```bash
git clone <repository-url>
cd balance
uv sync
```

### Usage

Set the path to your SEB CSV export:

```bash
export SEB_DATA_FILE="/path/to/seb-transactions.csv"
```

Run the application:

```bash
uv run balance
```

### Run without installing

You can run the latest version directly from GitHub with `uvx` without cloning
the repository or installing the project:

```bash
SEB_DATA_FILE="/path/to/seb-transactions.csv" \
  uvx --from git+https://github.com/tabete-community/balance.git balance
```

Replace the example path with the path to your SEB CSV export.

This opens three Plotly figures:

1. Account balance over time
2. Transactions over time
3. Expenses over time

The environment variable must be set before starting `balance`. It can also
be supplied on the command line:

```bash
SEB_DATA_FILE="/path/to/seb-transactions.csv" uv run balance
```

## Data processing

The application performs basic cleanup on the transaction text:

- Removes text following `/`
- Labels SEB account charges as `SEB`
- Labels selected card purchases as `Utlägg`
- Labels other transfers as `Utlägg`
- Excludes known invoicing-related entries from the expense chart

The expense chart includes only rows where `Insättningar/uttag` is negative.

## Development

Run the linter:

```bash
uv run ruff check .
```

## License

Add a license for the project if it will be distributed.
