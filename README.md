# expense-sheet-cleaner

Small Python script that cleans a messy expenses CSV: trims and normalises text, unifies dates, fixes amounts, drops duplicates and prints a per-category summary.

No dependencies, Python 3.8+.

## Usage

    python3 clean_sheet.py messy_expenses.csv clean_expenses.csv

Run the tests:

    python3 -c "import test_clean as t; t.test_parse(); t.test_dedupe_and_reject(); t.test_edges(); print('ok')"

`messy_expenses.csv` is a small hand-written sample file and `output.txt` is a run on it.

## Rules

- Dates with `/` are read as day/month/year. Dates with `-` are year-month-day, or month-day-year when ambiguous.
- Amounts like `1,250.50`, `1250,5` and `$499` all parse.
- Rows that cannot be parsed are rejected and counted, never guessed.
- Rows identical in date, vendor, category and amount after cleaning are dropped (first one kept).
