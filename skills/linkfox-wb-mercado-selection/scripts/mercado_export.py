"""Summarise a user-supplied Mercado Libre item export. No network access."""
import argparse
from collections import Counter
import csv
from datetime import date, timedelta
import json
from pathlib import Path
import re


def records(path, columns):
    with path.open(encoding="utf-8-sig", newline="") as source:
        reader = csv.DictReader(source, strict=True)
        headers = reader.fieldnames or []
        if len(headers) != len(set(headers)):
            raise ValueError(f"{path.name}: duplicate column headings")
        missing = sorted(set(c for c in columns if c) - set(headers))
        if missing:
            raise ValueError(f"{path.name}: missing columns {', '.join(missing)}")
        for row in reader:
            if None in row or None in row.values():
                raise ValueError(f"{path.name}: unexpected number of columns at line {reader.line_num}")
            yield reader.line_num, row


def item_id(raw, site):
    # Public URLs may add a hyphen between the site code and digits.
    match = re.fullmatch(r"([A-Z]{3})-?([0-9]+)", raw.strip().upper())
    return match[1] + match[2] if match and match[1] == site else None


def project(row, fields):
    return {name: row[col].strip() or None for name, col in fields.items() if col}


def summarise(args):
    fields = {"price": args.price_col, "currency": args.currency_col,
              "sales_last_30_days": args.sales30_col}
    required = [args.site_col, args.id_col, args.category_col, *fields.values()]
    selected = {}
    stats = Counter()
    for line, row in records(args.items, required):
        stats["input_rows"] += 1
        if row[args.site_col].strip().upper() != args.site:
            stats["other_or_missing_site_rows"] += 1
            continue
        ident = item_id(row[args.id_col], args.site)
        if ident is None:
            stats["invalid_or_missing_item_id_rows"] += 1
            continue
        category = (row[args.category_col].strip() or None) if args.category_col else None
        if ident in selected:
            stats["duplicate_rows_for_selected_items"] += 1
            item = selected[ident]
            if category and category not in item["source_categories"]:
                item["source_categories"].append(category)
            continue
        if len(selected) >= args.limit:
            continue
        selected[ident] = {"item_id": ident, "source_line": line,
                           "source_categories": [category] if category else [],
                           **project(row, fields)}
    counts = Counter()
    missing = conflicting = 0
    for item in selected.values():
        cats = item["source_categories"]
        if len(cats) == 1:
            counts[cats[0]] += 1
        elif not cats:
            missing += 1
        else:
            conflicting += 1
    size = len(selected)
    return {"export": args.items.name, "site": args.site, "order": "input_order",
            "requested": args.limit, "unique_items_in_selection": size, "counts": stats,
            "first_item_id": next(iter(selected), None), "items": list(selected.values()),
            "category_denominator": size, "category_missing": missing,
            "category_conflicts": conflicting,
            "categories": [{"category": key, "items": count, "share_of_selection": count / size}
                           for key, count in counts.most_common()]}


def examine_history(args, ident):
    cols = {"recorded_price": args.history_price_col, "currency": args.history_currency_col,
            "recorded_sales": args.history_sales_col}
    required = [args.history_id_col, args.date_col, *cols.values()]
    first = args.end_date - timedelta(days=29)
    expected = {first + timedelta(days=i) for i in range(30)}
    observed = Counter()
    rows = []
    invalid_dates = 0
    for line, row in records(args.history, required):
        if item_id(row[args.history_id_col], args.site) != ident:
            continue
        try:
            day = date.fromisoformat(row[args.date_col].strip())
        except ValueError:
            invalid_dates += 1
            continue
        if day not in expected:
            continue
        observed[day] += 1
        rows.append({"date": day.isoformat(), "source_line": line, **project(row, cols)})
    return {"history_export": args.history.name, "item_id": ident, "start": first.isoformat(),
            "end": args.end_date.isoformat(), "recorded_days": len(observed),
            "missing_days": [d.isoformat() for d in sorted(expected - observed.keys())],
            "multiple_rows_on": [d.isoformat() for d in sorted(observed) if observed[d] > 1],
            "unusable_dates_for_item": invalid_dates,
            "rows": sorted(rows, key=lambda r: (r["date"], r["source_line"]))}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("items", type=Path)
    parser.add_argument("--site", required=True, choices=["MLM", "MLB", "MLA", "MLC", "MCO"])
    parser.add_argument("--limit", type=int, default=30)
    parser.add_argument("--site-col", default="siteId")
    parser.add_argument("--id-col", default="itemId")
    parser.add_argument("--category-col")
    parser.add_argument("--price-col")
    parser.add_argument("--currency-col")
    parser.add_argument("--sales30-col")
    parser.add_argument("--history", type=Path)
    parser.add_argument("--end-date", type=date.fromisoformat)
    parser.add_argument("--history-id-col", default="itemId")
    parser.add_argument("--date-col", default="date")
    parser.add_argument("--history-price-col")
    parser.add_argument("--history-currency-col")
    parser.add_argument("--history-sales-col")
    args = parser.parse_args()
    if args.limit < 1:
        parser.error("--limit must be positive")
    if bool(args.history) != bool(args.end_date):
        parser.error("--history and --end-date must be supplied together")
    try:
        summary = summarise(args)
        if args.history and summary["first_item_id"]:
            summary["first_item_history"] = examine_history(args, summary["first_item_id"])
    except (OSError, ValueError, csv.Error) as exc:
        parser.exit(2, f"{exc}\n")
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
