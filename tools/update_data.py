#!/usr/bin/env python3
"""Embed a kocpc CSV snapshot into index.html.

Usage:
    python3 tools/update_data.py [--csv data/kocpc_ai_videos.csv] [--date YYYY-MM-DD]

Numeric fields become integers; blank cells stay blank (JSON null) and are
never guessed. The dashboard renders null likes/comments as an em dash and
excludes them from totals and engagement rates.
"""
import argparse
import csv
import datetime
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
NUMERIC = {"duration_sec", "views", "likes", "comments"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv", default=str(ROOT / "data" / "kocpc_ai_videos.csv"))
    parser.add_argument(
        "--date",
        default=datetime.date.today().isoformat(),
        help="snapshot date shown on the page (YYYY-MM-DD)",
    )
    args = parser.parse_args()

    csv_path = pathlib.Path(args.csv)
    with csv_path.open(encoding="utf-8", newline="") as f:
        raw_rows = list(csv.DictReader(f))
    if not raw_rows:
        sys.exit(f"no rows in {csv_path}")

    rows, blanks = [], 0
    for raw in raw_rows:
        row = {}
        for key, value in raw.items():
            value = (value or "").strip()
            if value == "":
                blanks += 1
                row[key] = None
            elif key in NUMERIC:
                row[key] = int(value)
            else:
                row[key] = value
        rows.append(row)

    views = [r["views"] for r in rows if r["views"] is not None]
    if views != sorted(views, reverse=True):
        sys.exit("rows are not sorted by views descending; refusing to embed")

    index = ROOT / "index.html"
    html = index.read_text(encoding="utf-8")
    data_json = json.dumps({"kocpc": rows}, ensure_ascii=False)
    html, n = re.subn(r"var DATA = \{.*?\};", f"var DATA = {data_json};", html, count=1, flags=re.S)
    if n != 1:
        sys.exit("could not find the DATA block in index.html")
    html = re.sub(r"(資料快照 <b>)\d{4}-\d{2}-\d{2}(</b>)", rf"\g<1>{args.date}\g<2>", html)
    html = re.sub(r"(資料擷取日期：)\d{4}-\d{2}-\d{2}", rf"\g<1>{args.date}", html)
    index.write_text(html, encoding="utf-8")
    print(f"embedded {len(rows)} rows from {csv_path} ({blanks} blank cells), snapshot {args.date}")


if __name__ == "__main__":
    main()
