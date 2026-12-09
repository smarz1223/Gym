"""Builds exercises.json from the published Google Sheet (By Muscle Group tab).

Runs only in GitHub Actions. Usage:
  python scripts/build_exercises.py            # downloads the published sheet
  python scripts/build_exercises.py file.xlsx  # reads a local file (testing)
"""
import io
import json
import os
import sys
import urllib.request

from openpyxl import load_workbook

DEFAULT_URL = (
    "https://docs.google.com/spreadsheets/d/e/2PACX-1vSnHyRLCC9Q9_5Hqctsp12F3bLAtxyYTX6gjAUYbU2iyR5xk1OChKLcp-"
    "p3IHkToSE-fTkz0LvNidei/pub?output=xlsx"
)
URL = os.environ.get("SHEET_URL", DEFAULT_URL)
TAB = "By Muscle Group"
HEADER_ROW = 2      # muscle group names live here
FIRST_ROW = 3       # exercises start here
FIRST_COL = 8       # column H (A-G hold the split summary and Week labels)
MAX_BLANK_RUN = 3   # stop at this many rows in a row that are blank across ALL muscle columns
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "exercises.json")


def load():
    if len(sys.argv) > 1:
        return load_workbook(sys.argv[1])
    req = urllib.request.Request(URL, headers={"User-Agent": "gym-log-build"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return load_workbook(io.BytesIO(r.read()))


def link_of(cell):
    if cell.hyperlink and cell.hyperlink.target:
        return cell.hyperlink.target
    v = cell.value
    if isinstance(v, str) and v.startswith("=HYPERLINK("):
        parts = v.split('"')
        if len(parts) > 1:
            return parts[1]
    return None


def main():
    wb = load()
    ws = wb[TAB]
    cols = []
    for col in range(FIRST_COL, ws.max_column + 1):
        name = ws.cell(HEADER_ROW, col).value
        if isinstance(name, str) and name.strip():
            cols.append((col, name.strip()))

    def has_data(row):
        for col, _ in cols:
            v = ws.cell(row, col).value
            if isinstance(v, str) and v.strip() and not v.startswith("="):
                return True
        return False

    last_row, blanks = FIRST_ROW, 0
    for row in range(FIRST_ROW, ws.max_row + 1):
        if has_data(row):
            last_row, blanks = row, 0
        else:
            blanks += 1
            if blanks >= MAX_BLANK_RUN:
                break

    groups = []
    for col, name in cols:
        items, seen = [], set()
        for row in range(FIRST_ROW, last_row + 1):
            cell = ws.cell(row, col)
            v = cell.value
            if not isinstance(v, str) or not v.strip() or v.startswith("="):
                continue
            n = v.strip()
            if n.lower().startswith("week ") or n in seen:
                continue
            seen.add(n)
            items.append({"name": n, "link": link_of(cell)})
        groups.append({"muscle": name, "exercises": items})

    if not groups or not any(g["exercises"] for g in groups):
        sys.exit("No exercises found; leaving exercises.json unchanged.")

    with open(OUT, "w", encoding="utf-8") as f:
        json.dump({"groups": groups}, f, indent=2, ensure_ascii=False)
        f.write("\n")
    for g in groups:
        print(g["muscle"], len(g["exercises"]), "exercises,",
              sum(1 for e in g["exercises"] if e["link"]), "with links")


if __name__ == "__main__":
    main()
