"""Clean a messy expenses CSV: trim text, unify dates, fix amounts, drop duplicates, summarise.
Usage: python3 clean_sheet.py messy_expenses.csv clean_expenses.csv
Rules: dates with '/' are read day/month/year; dates with '-' are year-month-day or month-day-year.
Amounts: '1,250.50' and '1250,5' both work; unparseable rows are rejected, not guessed.
Duplicates: rows identical in date, vendor, category and amount after cleaning are dropped (keeps first).
Sample data only."""
import csv, sys, re
from datetime import datetime
from collections import defaultdict

DATE_FORMATS = ["%Y-%m-%d", "%d/%m/%Y", "%m-%d-%Y", "%d %b %Y", "%b %d, %Y"]

def parse_date(s):
    s = s.strip()
    for f in DATE_FORMATS:
        try:
            return datetime.strptime(s, f).date().isoformat()
        except ValueError:
            pass
    return ""

def parse_amount(s):
    s = re.sub(r"[^\d.,\-]", "", s.strip())
    if s.count(",") and s.count("."):
        if s.rfind(",") > s.rfind("."):      # 1.234,56 -> European
            s = s.replace(".", "").replace(",", ".")
        else:                                 # 1,234.56
            s = s.replace(",", "")
    elif s.count(",") == 1 and len(s.split(",")[1]) <= 2:
        s = s.replace(",", ".")
    else:
        s = s.replace(",", "")
    try:
        return round(float(s), 2)
    except ValueError:
        return None

def clean(rows):
    seen, out, bad = set(), [], []
    for r in rows:
        row = {"date": parse_date(r["date"]),
               "vendor": " ".join(r["vendor"].split()).title(),
               "category": " ".join(r["category"].split()).lower() or "uncategorised",
               "amount": parse_amount(r["amount"])}
        if not row["date"] or row["amount"] is None:
            bad.append(r); continue
        key = tuple(row.values())
        if key in seen:
            continue
        seen.add(key); out.append(row)
    return sorted(out, key=lambda x: x["date"]), bad

def main(src, dst):
    with open(src, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    out, bad = clean(rows)
    with open(dst, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["date", "vendor", "category", "amount"])
        w.writeheader(); w.writerows(out)
    totals = defaultdict(float)
    for r in out: totals[r["category"]] += r["amount"]
    print(f"Input rows: {len(rows)} | clean rows: {len(out)} | rejected: {len(bad)}")
    for c, t in sorted(totals.items(), key=lambda x: -x[1]):
        print(f"  {c:<15}{t:>10.2f}")
    print(f"  {'TOTAL':<15}{sum(totals.values()):>10.2f}")

if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("Usage: python3 clean_sheet.py input.csv output.csv")
    try:
        main(sys.argv[1], sys.argv[2])
    except FileNotFoundError:
        sys.exit(f"Error: input file not found: {sys.argv[1]}")
    except KeyError as e:
        sys.exit(f"Error: input CSV is missing the column {e}. Expected: date, vendor, category, amount")
