"""Export the products array of a saved Keepa search/detail response to UTF-8 CSV."""
import argparse
import csv
import io
import json
import sys
from pathlib import Path


COLUMNS = ("asin", "title", "brand", "price", "currency", "salesRank", "salesRank30",
           "salesRank90", "salesRank180", "monthlySalesUnits", "rating", "ratings",
           "reviewCount", "lastUpdate")


def read_products(path):
    record = json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(record, dict):
        raise ValueError("Expected a JSON business response with a products array.")
    for obj in (record, record.get("data")):
        if isinstance(obj, dict):
            if obj.get("isError") is True or any(str(obj[k]) not in {"0", "200"}
                    for k in ("errcode", "errorCode") if k in obj):
                raise ValueError("The input contains a business error.")
            if "products" in obj:
                rows = obj["products"]
                if not isinstance(rows, list) or any(
                        not isinstance(r, dict) or not isinstance(r.get("asin"), str)
                        or not r["asin"].strip() for r in rows):
                    raise ValueError("Each product must have an ASIN in the source.")
                return rows
    raise ValueError("No products array found. Use a saved search or detail response.")


def cell(value):
    if value is None:
        return ""
    if isinstance(value, (list, dict)):
        raise ValueError("Expected a scalar product field.")
    if isinstance(value, str) and value.lstrip().startswith(("=", "+", "-", "@")):
        return "'" + value
    return value


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    rows = read_products(args.source)
    columns = [k for k in COLUMNS if not rows or any(k in row for row in rows)]
    content = io.StringIO(newline="")
    writer = csv.writer(content)
    writer.writerow(columns)
    for row in rows:
        writer.writerow([cell(row.get(key)) for key in columns])
    with args.output.open("x", encoding="utf-8-sig", newline="") as f:
        f.write(content.getvalue())
    print(json.dumps({"source": str(args.source), "output": str(args.output),
                      "rows": len(rows), "columns": columns}, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError) as error:
        sys.exit(str(error))
