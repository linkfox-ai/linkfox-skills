"""Compare a verified EchoTik new-product ranking CSV with one or more product exports."""
import argparse
import csv
import json
import re
import sys
from pathlib import Path


def read_ids(path, column):
    with path.open(encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        if not reader.fieldnames or reader.fieldnames.count(column) != 1:
            raise ValueError(f"{path.name}: expected a single {column!r} column")
        ids = []
        for line, row in enumerate(reader, 2):
            value = (row[column] or "").strip()
            if not re.fullmatch(r"[0-9]+", value):
                raise ValueError(f"{path.name}, row {line}: a complete text product ID is required")
            ids.append(value)
        return ids


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ranking", type=Path)
    parser.add_argument("exports", nargs="+", type=Path)
    parser.add_argument("--rank-column", default="asin")
    parser.add_argument("--export-column", default="productId")
    args = parser.parse_args()
    ranking = read_ids(args.ranking, args.rank_column)
    ordered = list(dict.fromkeys(ranking))
    batches = []
    combined = set()
    for path in args.exports:
        batch = read_ids(path, args.export_column)
        keys = set(batch)
        combined.update(keys)
        batches.append({"file": str(path), "rows": len(batch), "distinctIds": len(keys),
                        "overlap": [key for key in ordered if key in keys]})
    result = {"rankingFile": str(args.ranking), "rankingRows": len(ranking),
              "distinctRankingIds": len(ordered), "batches": batches,
              "matchedInAnyExport": [key for key in ordered if key in combined],
              "rankingOnly": [key for key in ordered if key not in combined],
              "exportOnlyCount": len(combined.difference(ordered))}
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, csv.Error) as error:
        sys.exit(str(error))
