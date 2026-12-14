#!/usr/bin/env python3
"""Format completed Amazon Marketing Stream MCP pages into local report files."""

import argparse
from collections import Counter, defaultdict
import csv
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal, InvalidOperation, localcontext
import json
from pathlib import Path
import sys
import time
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError


DATASET = "ads-performance-v1"

CONVERTED_PRODUCT_DATASET = "ads-converted-product-v1"

SUPPORTED_DATASETS = {DATASET, CONVERTED_PRODUCT_DATASET}

INLINE_ROWS = 24

EXPORT_PREVIEW_ROWS = 3

HOURLY_COLUMNS = ("date.value", "hour.value", "timezone.value", "budgetcurrency.value")

DEFAULT_METRICS = (
    "metric.totalcost", "metric.impressions", "metric.clicks", "metric.purchases", "metric.sales",
)

CONVERTED_PRODUCT_DIMENSIONS = (
    "convertedproduct.id", "convertedproductmarketplace.value", "productrelevance.value",
)

DAILY_COLUMNS = ("date.value", "timezone.value", "budgetcurrency.value", *CONVERTED_PRODUCT_DIMENSIONS)

DAILY_DEFAULT_METRICS = ("metric.purchases", "metric.unitssold", "metric.sales")

PREVIEW_METRICS = frozenset((*DEFAULT_METRICS, *DAILY_DEFAULT_METRICS))

PRODUCT_RELEVANCE_LABELS = {
    "DIRECT": "直接推广商品",
    "PROMOTED": "直接推广商品",
    "HALO": "关联成交（Halo）",
    "BRAND_HALO": "关联成交（Halo）",
    "BRAND HALO": "关联成交（Halo）",
}

DELIVERY_STATUS_LABELS = {
    "RECEIVED": "已收到",
    "NO_RECEIVED_ROWS": "尚未收到",
    "NOT_STARTED": "尚未开始",
    "TIME_STATUS_UNKNOWN": "时间状态待核对",
}

COLUMN_LABELS = {
    "date.value": "报表日期",
    "hour.value": "小时起点",
    "timezone.value": "报表时区",
    "budgetcurrency.value": "币种",
    "convertedproduct.id": "成交商品 ASIN / ID",
    "convertedproductmarketplace.value": "成交商品站点",
    "productrelevance.value": "商品关联原值",
    "metric.totalcost": "广告花费",
    "metric.impressions": "曝光次数",
    "metric.clicks": "点击次数",
    "metric.purchases": "广告归因购买次数",
    "metric.sales": "广告归因销售额",
    "metric.unitssold": "广告归因售出件数",
    "metric.invalidimpressions": "无效曝光次数",
    "metric.invalidclicks": "无效点击次数",
    "metric.detailpageviews": "归因详情页浏览次数",
    "metric.addtocart": "归因加购次数",
    "metric.purchasespromoted": "直接推广商品归因购买次数",
    "metric.unitssoldpromoted": "直接推广商品归因售出件数",
    "metric.salespromoted": "直接推广商品归因销售额",
    "metric.purchaseshalo": "关联商品归因购买次数",
    "metric.unitssoldhalo": "关联商品归因售出件数",
    "metric.saleshalo": "关联商品归因销售额",
    "source_version": "数据版本号",
}

def require_text(payload, key):
    value = payload.get(key)
    if not isinstance(value, str) or not value or value != value.strip():
        raise ValueError(f"请提供有效的 {key}")
    return value

def dataset_id(payload, *, default=None):
    dataset = payload.get("datasetId", default)
    if not isinstance(dataset, str) or dataset not in SUPPORTED_DATASETS:
        raise ValueError(f"请选择支持的 AMS 数据集（{DATASET} 或 {CONVERTED_PRODUCT_DATASET}）")
    return dataset

def require_matching_dataset(payload, expected):
    if dataset_id(payload, default=expected) != expected:
        raise ValueError("数据集与本次操作对应的报价或订阅不一致")

def page_data(page, query_id, dataset):
    columns = page.get("columns")
    rows = page.get("rows")
    required_columns = DAILY_COLUMNS if dataset == CONVERTED_PRODUCT_DATASET else HOURLY_COLUMNS
    if (
        page.get("queryId") != query_id
        or not isinstance(columns, list)
        or not all(isinstance(column, str) for column in columns)
        or len(set(columns)) != len(columns)
        or not isinstance(rows, list)
        or (rows and not set(required_columns).issubset(columns))
        or any(not isinstance(row, list) or len(row) != len(columns) for row in rows)
    ):
        raise ValueError("网关返回的查询 ID、列或行不完整")
    return columns, rows

def verify_all_metrics_response(response):
    if response.get("allMetrics") is not True:
        raise ValueError("网关未确认本次查询支持全量指标")

def local_time_exists(wall_time, zone):
    # Round trip through UTC to distinguish real local times from a clock jump.
    for fold in (0, 1):
        instant = wall_time.replace(tzinfo=zone, fold=fold).astimezone(timezone.utc)
        if instant.astimezone(zone).replace(tzinfo=None) == wall_time:
            return True
    return False

def normalize_query_midnight(value):
    day, _, clock_value = value.upper().partition("T")
    if clock_value not in ("24:00", "24:00:00"):
        return value
    try:
        report_date = date.fromisoformat(day)
        if report_date.isoformat() != day:
            raise ValueError
        return (report_date + timedelta(days=1)).isoformat() + "T00:00:00"
    except (ValueError, OverflowError) as exc:
        raise ValueError("24:00 须配合有效的 ISO 日期，表示次日 00:00") from exc

def report_hour(value):
    try:
        hour = datetime.fromisoformat(value)
    except (TypeError, ValueError) as exc:
        raise ValueError("查询时间须为报表时区的 ISO 本地整点") from exc
    if "T" not in value.upper() or hour.tzinfo is not None or hour.minute or hour.second or hour.microsecond:
        raise ValueError("查询时间须为报表时区不带偏移的 ISO 本地整点")
    return hour

def report_day(value):
    message = "成交商品查询时间须为报表时区的 ISO 日期或不带偏移的本地 00:00"
    if not isinstance(value, str):
        raise ValueError(message)
    try:
        if "T" in value:
            midnight = datetime.fromisoformat(value)
            if midnight.tzinfo is None and midnight.time() == datetime.min.time():
                return midnight.date()
        else:
            report_date = date.fromisoformat(value)
            if report_date.isoformat() == value:
                return report_date
    except ValueError as exc:
        raise ValueError(message) from exc
    raise ValueError(message)

def hourly_breakdown(scope, records, as_of):
    start = report_hour(scope["start"])
    end = report_hour(scope["end"])
    try:
        zone = ZoneInfo(scope["timezone"])
    except ZoneInfoNotFoundError:
        zone = None
    report_now = datetime.fromtimestamp(as_of / 1000, zone).replace(tzinfo=None) if zone else None

    records_by_hour = defaultdict(list)
    for record in records:
        try:
            hour = datetime.fromisoformat(record["date.value"]).replace(hour=int(record["hour.value"]))
        except (KeyError, ValueError, TypeError) as exc:
            raise ValueError("网关返回了无法识别的广告绩效小时") from exc
        if not start <= hour < end:
            raise ValueError("网关返回的广告绩效小时超出了所选时段")
        records_by_hour[hour].append(record)

    details = []
    hour = start
    while hour < end:
        next_hour = hour + timedelta(hours=1)
        received = records_by_hour.get(hour, [])
        # Keep a partially valid hour during 30-minute clock changes. Repeated
        # wall-clock hours appear once because the source already groups them.
        if (received or zone is None or local_time_exists(hour, zone)
                or local_time_exists(next_hour - timedelta(microseconds=1), zone)):
            if received:
                status = "RECEIVED"
            elif report_now is None:
                status = "TIME_STATUS_UNKNOWN"
            else:
                status = "NOT_STARTED" if hour > report_now else "NO_RECEIVED_ROWS"
            details.append({
                "hourStart": hour.isoformat(timespec="seconds"),
                "status": status,
                "records": received,
            })
        hour = next_hour
    return details, zone is not None

def daily_breakdown(scope, columns, records, as_of):
    start = report_day(scope["start"])
    end = report_day(scope["end"])
    try:
        zone = ZoneInfo(scope["timezone"])
    except ZoneInfoNotFoundError:
        zone = None
    report_today = datetime.fromtimestamp(as_of / 1000, zone).date() if zone else None

    records_by_date = defaultdict(list)
    for record in records:
        try:
            report_date = report_day(record["date.value"])
        except (KeyError, ValueError) as exc:
            raise ValueError("网关返回了无法识别的成交商品报表日期") from exc
        if not start <= report_date < end:
            raise ValueError("网关返回的成交商品日期超出了所选时段")
        records_by_date[report_date].append(record)

    details = []
    day = start
    while day < end:
        received = records_by_date.get(day, [])
        if received:
            status = "RECEIVED"
        elif report_today is None:
            status = "TIME_STATUS_UNKNOWN"
        else:
            status = "NOT_STARTED" if day > report_today else "NO_RECEIVED_ROWS"
        details.append({
            "date": day.isoformat(),
            "status": status,
            "statusLabel": daily_status_label(status),
            "recordCount": len(received),
            "byCurrency": sum_received_metrics(columns, received) if received else None,
            "records": received,
        })
        day += timedelta(days=1)
    return details, zone is not None

def daily_status_label(status):
    if status == "NO_RECEIVED_ROWS":
        return "当前暂无匹配记录"
    return DELIVERY_STATUS_LABELS[status]

def product_relevance_label(value):
    if value is None or value == "":
        return "未提供"
    return PRODUCT_RELEVANCE_LABELS.get(str(value).strip().upper(), f"未识别的商品关联（{value}）")

def sum_received_metrics(columns, records):
    metrics = [column for column in columns if column.startswith("metric.")]
    by_currency = {}
    # Athena can return DECIMAL(38,s). Keep enough precision for a 31-day sum.
    with localcontext() as context:
        context.prec = 60
        for record in records:
            currency = record["budgetcurrency.value"]
            if currency not in by_currency:
                by_currency[currency] = {
                    "currency": currency,
                    "recordCount": 0,
                    "metrics": dict.fromkeys(metrics),
                    "metricReceivedRows": dict.fromkeys(metrics, 0),
                }
            total = by_currency[currency]
            total["recordCount"] += 1
            for metric in metrics:
                value = record[metric]
                if value in (None, ""):
                    continue
                try:
                    number = Decimal(str(value))
                    if not number.is_finite():
                        raise InvalidOperation
                    current = total["metrics"][metric]
                    total["metrics"][metric] = number if current is None else current + number
                except InvalidOperation as exc:
                    raise ValueError(f"网关返回了无法汇总的广告指标 {metric}") from exc
                total["metricReceivedRows"][metric] += 1

    for total in by_currency.values():
        total["metrics"] = {
            metric: format(value, "f") if value is not None else None
            for metric, value in total["metrics"].items()
        }
    return list(by_currency.values())

def converted_product_breakdown(columns, records):
    by_product = defaultdict(list)
    for record in records:
        key = tuple(record[field] for field in CONVERTED_PRODUCT_DIMENSIONS)
        by_product[key].append(record)

    details = []
    for (product_id, marketplace, relevance), product_rows in by_product.items():
        for total in sum_received_metrics(columns, product_rows):
            details.append({
                "convertedProductId": product_id,
                "convertedProductMarketplace": marketplace,
                "productRelevance": relevance,
                "productRelevanceLabel": product_relevance_label(relevance),
                **total,
            })
    return details

def preview_metric_totals(total):
    preview = {**total}
    for field in ("metrics", "metricReceivedRows"):
        preview[field] = {name: value for name, value in total[field].items() if name in PREVIEW_METRICS}
    return preview

def write_csv_field_mapping(path, columns, headers, daily):
    sources = [
        ("streambatch.version", "Athena 汇总后的版本号 source_version")
        if column == "source_version" else (column, "Amazon 投递字段")
        for column in columns
    ]
    if daily:
        sources.append(("productrelevance.value", "系统生成的商品关联中文说明"))
    status_path = "dailyDetails[].statusLabel" if daily else "hourlyDetails[].status"
    sources.append(("", f"系统生成（{status_path}）"))
    with open(path, "w", encoding="utf-8-sig", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["列序号", "CSV 列名", "Amazon 原始字段", "来源说明"])
        for index, (field, source) in enumerate(sources, start=1):
            writer.writerow([index, headers[index - 1], field, source])

def save_snapshot(result, scope, columns, rows, page_count, output_dir, *, force_csv=False):
    column_labels = {column: COLUMN_LABELS.get(column, column) for column in columns}
    records = [dict(zip(columns, row)) for row in rows]
    ts = time.time()
    as_of = next(
        (result[field] for field in ("queryTime", "fetchedAt") if type(result.get(field)) is int and result[field] > 0),
        int(ts * 1000),
    )
    daily = dataset_id(scope, default=DATASET) == CONVERTED_PRODUCT_DATASET
    all_metrics = scope.get("allMetrics") is True
    if daily:
        details, zone_rules_applied = daily_breakdown(scope, columns, records, as_of)
        details_key, period_unit = "dailyDetails", "Days"
    else:
        details, zone_rules_applied = hourly_breakdown(scope, records, as_of)
        details_key, period_unit = "hourlyDetails", "Hours"
    status_counts = Counter(detail["status"] for detail in details)
    period_total = {
        "start": scope["start"], "end": scope["end"], "timezone": scope["timezone"],
        "asOf": as_of, f"expected{period_unit}": len(details),
        f"received{period_unit}": status_counts["RECEIVED"],
        f"missing{period_unit}": status_counts["NO_RECEIVED_ROWS"],
        f"notStarted{period_unit}": status_counts["NOT_STARTED"],
        f"unknown{period_unit}": status_counts["TIME_STATUS_UNKNOWN"],
        "timeZoneRulesApplied": zone_rules_applied,
        "byCurrency": sum_received_metrics(columns, records),
    }
    snapshot = {
        **result,
        "requestScope": scope,
        "rowCount": len(rows),
        "pageCount": page_count,
        "columns": columns,
        "columnLabels": column_labels,
        "rows": rows,
        "records": records,
        "periodTotal": period_total,
        details_key: details,
    }
    if daily:
        snapshot["productDetails"] = converted_product_breakdown(columns, records)
    snapshot.pop("nextCursor", None)
    if rows:
        snapshot["dataStatus"] = "LATEST_RECEIVED"
    elif details and status_counts["NOT_STARTED"] == len(details):
        snapshot["dataStatus"] = "NOT_STARTED"
    else:
        snapshot["dataStatus"] = "NO_RECEIVED_ROWS"
    stem = f"amazon-marketing-stream-{time.time_ns()}"
    json_path = output_dir / f"{stem}.json"
    with open(json_path, "x", encoding="utf-8") as file:
        json.dump(snapshot, file, ensure_ascii=False, indent=None if all_metrics else 2)

    summary = {
        key: snapshot[key]
        for key in (
            "queryId", "state", "datasetId", "granularity", "dataStatus", "queryTime",
            "fetchedAt", "resultScope", "refreshRequiresNewRequestId", "scannedBytes",
            "runtimeMs", "message", "requestScope", "rowCount", "pageCount",
        )
        if key in snapshot
    }
    export_csv = all_metrics or force_csv or len(rows) + len(details) - status_counts["RECEIVED"] > INLINE_ROWS
    sample_size = EXPORT_PREVIEW_ROWS if export_csv else INLINE_ROWS
    preview_columns = columns
    preview_details = details[:sample_size]
    preview_rows = records[:sample_size]
    preview_period_total = period_total
    if daily and export_csv:
        preview_details = [
            {**detail, "records": detail["records"][:sample_size]}
            for detail in preview_details
        ]
    if all_metrics:
        preview_columns = [
            name for name in columns if not name.startswith("metric.") or name in PREVIEW_METRICS
        ]

        def preview_record(record):
            return {name: record[name] for name in preview_columns}

        preview_rows = [preview_record(record) for record in preview_rows]
        preview_details = [
            {**detail, "records": [preview_record(row) for row in detail["records"][:sample_size]]}
            for detail in preview_details
        ]
        if daily:
            for detail in preview_details:
                if detail["byCurrency"] is not None:
                    detail["byCurrency"] = [preview_metric_totals(total) for total in detail["byCurrency"]]
        preview_period_total = {
            **period_total, "byCurrency": [preview_metric_totals(total) for total in period_total["byCurrency"]]
        }
        metric_count = sum(name.startswith("metric.") for name in columns)
        summary.update(allMetrics=True, metricCount=metric_count, metricsPreviewOnly=True)
    summary.update({
        "columns": preview_columns,
        "columnLabels": {name: column_labels[name] for name in preview_columns},
        "periodTotal": preview_period_total,
        details_key: preview_details,
        "sampleRows": preview_rows,
        "jsonPath": str(json_path),
    })
    if daily:
        products = snapshot["productDetails"]
        preview_products = products[:sample_size]
        if all_metrics:
            preview_products = [preview_metric_totals(product) for product in preview_products]
        summary.update(productDetailCount=len(products), productDetails=preview_products)
    if export_csv:
        csv_path = output_dir / f"{stem}.csv"
        with open(csv_path, "x", encoding="utf-8-sig", newline="") as file:
            writer = csv.writer(file)
            base_columns, default_metrics = (
                (DAILY_COLUMNS, DAILY_DEFAULT_METRICS) if daily else (HOURLY_COLUMNS, DEFAULT_METRICS)
            )
            csv_columns = columns or [*base_columns, *(scope.get("metrics") or default_metrics), "source_version"]
            headers = [COLUMN_LABELS.get(column, column) for column in csv_columns]
            if daily:
                headers.append("商品关联说明")
            headers.append("投递状态")
            writer.writerow(headers)
            for detail in details:
                status = detail["status"]
                label = detail["statusLabel"] if daily else DELIVERY_STATUS_LABELS[status]
                if detail["records"]:
                    for record in detail["records"]:
                        values = [record[column] for column in csv_columns]
                        if daily:
                            values.append(product_relevance_label(record["productrelevance.value"]))
                        writer.writerow([*values, label])
                else:
                    blank = {"timezone.value": scope["timezone"]}
                    if daily:
                        blank["date.value"] = detail["date"]
                    else:
                        hour_start = datetime.fromisoformat(detail["hourStart"])
                        blank.update({"date.value": hour_start.date().isoformat(), "hour.value": hour_start.hour})
                    values = [blank.get(column) for column in csv_columns]
                    if daily:
                        values.append(None)
                    writer.writerow([*values, label])
        summary["csvPath"] = str(csv_path)
        if all_metrics:
            field_mapping_path = output_dir / f"{stem}.fields.csv"
            write_csv_field_mapping(field_mapping_path, csv_columns, headers, daily)
            summary["fieldMappingCsvPath"] = str(field_mapping_path)
    return summary


def format_pages(payload, output_dir, *, force_csv=False):
    if not isinstance(payload, dict):
        raise ValueError("输入须为 JSON 对象")
    scope, pages = payload.get("requestScope"), payload.get("pages")
    if not isinstance(scope, dict) or not isinstance(pages, list) or not pages:
        raise ValueError("缺少 requestScope 或 pages")
    dataset = dataset_id(scope, default=DATASET)
    for field in ("start", "end", "timezone"):
        require_text(scope, field)
    first = pages[0]
    if not isinstance(first, dict):
        raise ValueError("页数据须为业务 JSON 对象")
    query_id = require_text(first, "queryId")
    columns, rows, seen = None, [], set()
    expected_metrics = payload.get("expectedMetrics")
    all_metrics = scope.get("allMetrics") is True
    if all_metrics and (
        not isinstance(expected_metrics, list)
        or not expected_metrics
        or not all(isinstance(item, str) and item.startswith("metric.") for item in expected_metrics)
    ):
        raise ValueError("全量查询缺少完整指标列表 expectedMetrics")
    for index, page in enumerate(pages):
        if not isinstance(page, dict) or page.get("state") != "SUCCEEDED":
            raise ValueError("仅可整理已完成的查询页")
        require_matching_dataset(page, dataset)
        if all_metrics:
            verify_all_metrics_response(page)
        page_columns, page_rows = page_data(page, query_id, dataset)
        if columns is None:
            columns = page_columns
        if page_columns != columns:
            raise ValueError("分页返回的列不一致")
        cursor = page.get("nextCursor")
        if cursor not in (None, ""):
            if not isinstance(cursor, str) or cursor != cursor.strip() or cursor in seen:
                raise ValueError("分页标识无效")
            seen.add(cursor)
        if (cursor not in (None, "")) != (index + 1 < len(pages)):
            raise ValueError("分页未读完或页数超出返回范围")
        rows.extend(page_rows)
    if all_metrics:
        dimensions = DAILY_COLUMNS if dataset == CONVERTED_PRODUCT_DATASET else HOURLY_COLUMNS
        actual_metrics = {column for column in columns if column.startswith("metric.")}
        if actual_metrics != set(expected_metrics) or not {*dimensions, "source_version"}.issubset(columns):
            raise ValueError("返回的全量查询列不完整")
    output_dir.mkdir(parents=True, exist_ok=True)
    return save_snapshot(
        first, scope, columns, rows, len(pages), output_dir, force_csv=force_csv,
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--csv", action="store_true", help="为完整汇总导出 CSV")
    args = parser.parse_args()
    try:
        payload = json.loads(sys.stdin.buffer.read().decode("utf-8-sig"))
        summary = format_pages(payload, args.output_dir, force_csv=args.csv)
    except (OSError, ValueError, TypeError, KeyError) as exc:
        print(str(exc), file=sys.stderr)
        return 1
    print(json.dumps(summary, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
