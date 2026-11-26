from clean_sheet import clean, parse_date, parse_amount
def test_parse():
    assert parse_date("05/03/2026") == "2026-03-05"
    assert parse_amount("1,250.50") == 1250.5
    assert parse_amount("85,5") == 85.5
    assert parse_amount("$499") == 499.0
    assert parse_amount("abc") is None
def test_dedupe_and_reject():
    rows = [{"date":"2026-03-01","vendor":" a  b","category":"X","amount":"10"},
            {"date":"01/03/2026","vendor":"A B","category":"x","amount":"10.00"},
            {"date":"bad","vendor":"z","category":"x","amount":"1"}]
    out, bad = clean(rows)
    assert len(out) == 1 and len(bad) == 1

def test_edges():
    assert parse_date("03/04/2026") == "2026-04-03"      # slash = day/month
    assert parse_date("") == "" and parse_date("31/02/2026") == ""
    assert parse_amount("1.234,56") == 1234.56 and parse_amount("1,234.56") == 1234.56
    assert parse_amount("-50") == -50.0
    assert parse_amount("") is None
    out, bad = clean([{"date":"2026-01-01","vendor":"","category":"","amount":"5"}])
    assert out[0]["category"] == "uncategorised"
    # same row twice = one; same row with different amount = two
    r = {"date":"2026-01-01","vendor":"a","category":"b","amount":"5"}
    assert len(clean([r, dict(r)])[0]) == 1
    assert len(clean([r, dict(r, amount="6")])[0]) == 2
