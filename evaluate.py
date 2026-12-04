"""Small, repeatable fictional-data evaluation; each provider call uses its quota."""
import argparse
import json
import sqlite3
import tempfile
from contextlib import closing
from pathlib import Path

from analyst import QUERIES, cloud_proposal, execute_readonly, model_query, seed

CASES = [
    ("monthly revenue", "For calendar year 2026, show total booked revenue in cents grouped by booking month as YYYY-MM. Return the month followed by the total."),
    ("revenue by region", "For calendar year 2026, show total booked revenue in cents by account region. Return region followed by total."),
    ("open pipeline", "As of 2026-12-31, for every open opportunity stage, show the sum of opportunity amount in cents and opportunity count. Return stage, sum, then count. Closed Won and Closed Lost are not open."),
    ("average deal by industry", "For calendar year 2026, show average booked amount in USD cents (do not convert to dollars), rounded to a whole cent, and number of booked deals by account industry. Return industry, average cents, then count."),
    ("quarterly opportunities", "By the year and quarter of opportunity creation, show the count of opportunities created and the count currently in Closed Won, through 2026-12-31. Return year, quarter as integer 1 through 4, created count, then won count."),
]


def canonical_rows(name, rows):
    # A numeric calendar year and its four-character text form represent the same year.
    if name == "quarterly opportunities":
        rows = [[str(row[0]), *row[1:]] for row in rows]
    return sorted(rows, key=str)


def run(provider):
    with tempfile.TemporaryDirectory() as temp:
        db = Path(temp) / "fictional.db"
        seed(db)
        # Future sentinel rows detect queries that ignore the requested as-of date.
        with closing(sqlite3.connect(db)) as connection, connection:
            connection.execute("INSERT INTO opportunities VALUES (1001, 1, 'Test', 'Qualified', 99000000, '2099-01-01', NULL)")
            connection.execute("INSERT INTO opportunities VALUES (1002, 1, 'Test', 'Closed Won', 99000000, '2099-01-01', '2099-02-01')")
            connection.execute("INSERT INTO bookings(opportunity_id,amount_cents,booking_date) VALUES (1002,99000000,'2099-02-01')")
        passed = 0
        for name, question in CASES:
            try:
                expected = execute_readonly(db, QUERIES[name][0])["rows"]
                sql, result = model_query(db, question, provider)
                matched = canonical_rows(name, result["rows"]) == canonical_rows(name, expected) and not result["truncated"]
                passed += int(matched)
                print(json.dumps({"case": name, "match": matched, "sql": sql}, ensure_ascii=True), flush=True)
            except Exception as exc:
                print(json.dumps({"case": name, "match": False, "error": type(exc).__name__}), flush=True)
        calls = []
        def injected_first(question, selected, error):
            calls.append(error)
            if len(calls) == 1:
                return "SELECT nonexistent_column FROM accounts"
            return cloud_proposal(question, selected, error)
        try:
            sql, result = model_query(db, "Count accounts and return a single number.", provider, proposer=injected_first)
            other_db = Path(temp) / "second-fictional.db"
            seed(other_db)
            with closing(sqlite3.connect(other_db)) as connection, connection:
                connection.execute("INSERT INTO accounts VALUES (41, 'Extra fictional account', 'Software', 'North')")
            other_result = execute_readonly(other_db, sql)
            correction = len(calls) == 2 and result["rows"] == [[40]] and other_result["rows"] == [[41]]
            print(json.dumps({"case": "controlled correction", "match": correction, "sql": sql}), flush=True)
        except Exception as exc:
            correction = False
            print(json.dumps({"case": "controlled correction", "match": False, "error": type(exc).__name__}), flush=True)
        print(json.dumps({"provider": provider, "answers_passed": passed, "answers_total": len(CASES), "controlled_correction_passed": correction}), flush=True)
        return 0 if passed == len(CASES) and correction else 1


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("provider", choices=("gemini", "groq"))
    raise SystemExit(run(parser.parse_args().provider))
