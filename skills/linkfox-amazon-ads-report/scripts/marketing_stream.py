#!/usr/bin/env python3
"""LinkFox Amazon Marketing Stream 广告绩效和成交商品订阅及按需查询。"""

import argparse
import csv
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal, InvalidOperation, localcontext
import hashlib
import json
import os
from pathlib import Path
import sys
from tempfile import NamedTemporaryFile
import time
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from call_api import _linkfox_root, call_api, get_api_base, resolve_data_path


SUBSCRIPTION = "/amazonStream/subscription"
QUERY = "/amazonStream/query"
DATASET = "ads-performance-v1"
CONVERTED_PRODUCT_DATASET = "ads-converted-product-v1"
SUPPORTED_DATASETS = {DATASET, CONVERTED_PRODUCT_DATASET}
SKILL = "linkfox-amazon-ads-report"
SUBSCRIPTION_ACTIONS = {"terms", "profiles", "accounts", "list", "quote", "confirm", "cancel"}
QUERY_ACTIONS = {"metrics", "start", "status"}
TERMINAL_FAILURE = {"FAILED", "CANCELLED", "TIMED_OUT"}
INLINE_ROWS = 24
EXPORT_PREVIEW_ROWS = 3
ALL_METRICS_PAGE_SIZE = 25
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
CONVERSION_FUNNEL_METRICS = ("metric.detailpageviews", "metric.addtocart", *DAILY_DEFAULT_METRICS)
METRIC_PRESETS = {
    DATASET: {
        "A": ("投放概览", DEFAULT_METRICS),
        "B": ("流量质量", (
            "metric.impressions", "metric.clicks", "metric.invalidimpressions", "metric.invalidclicks",
        )),
        "C": ("转化漏斗", CONVERSION_FUNNEL_METRICS),
    },
    CONVERTED_PRODUCT_DATASET: {
        "A": ("成交概览", DAILY_DEFAULT_METRICS),
        "B": ("商品转化漏斗", CONVERSION_FUNNEL_METRICS),
        "C": ("推广与关联商品成交", (
            "metric.purchasespromoted", "metric.unitssoldpromoted", "metric.salespromoted",
            "metric.purchaseshalo", "metric.unitssoldhalo", "metric.saleshalo",
        )),
    },
}
METRIC_REFERENCE_URLS = {
    DATASET: "https://advertising.amazon.com/API/docs/en-us/guides/amazon-marketing-stream/v2/datasets/ads-performance",
    CONVERTED_PRODUCT_DATASET:
        "https://advertising.amazon.com/API/docs/en-us/guides/amazon-marketing-stream/v2/datasets/ads-converted-product",
}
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
QUERY_SCOPE_FIELDS = (
    "subscriptionId", "profileId", "start", "end", "timezone", "requestId",
    "campaignId", "adGroupId", "adId", "productId", "convertedProductId", "metrics", "allMetrics",
)


class GatewayError(ValueError):
    def __init__(self, status, payload):
        self.status = status
        self.code = payload.get("errcode")
        super().__init__(
            payload.get("errmsg") or payload.get("message") or payload.get("error")
            or "网关未返回有效的成功响应"
        )


def gateway(endpoint, payload):
    status, response = call_api(endpoint, payload, accept_json=True)
    if not isinstance(response, dict):
        raise GatewayError(status, {})
    code = response.get("errcode")
    if isinstance(code, str):
        code = code.strip()
        if code.isascii() and code.isdigit() and len(code) == 3:
            code = int(code)
    success = code in (None, "") or (
        type(code) in (int, float) and 200 <= code < 300 and code % 1 == 0
    )
    if status is None or not 200 <= status < 300 or not success:
        raise GatewayError(status, response)
    return response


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


def require_valid_quote(quote):
    charge_now = quote.get("chargeNowPoints")
    if type(charge_now) is not int or charge_now < 0:
        raise ValueError("报价缺少有效的首扣金额，请重新报价并让用户确认")
    monthly_points = quote.get("monthlyPoints")
    if type(monthly_points) is not int or monthly_points <= 0:
        raise ValueError("报价缺少有效的月费，请重新报价并让用户确认")
    version = quote.get("termsVersion")
    if not isinstance(version, str) or not version or version != version.strip():
        raise ValueError("报价缺少有效的条款版本，请重新报价并让用户确认")
    expiry = quote.get("expiresAt")
    if type(expiry) is not int or expiry <= time.time() * 1000:
        raise ValueError("报价已过期或缺少有效的到期时间，请核对订阅状态后重新报价并让用户确认")


def subscription(payload, args):
    action = payload["action"]
    if action == "quote":
        selected_dataset = dataset_id(payload)
        for key in ("profileId", "realm", "advertiserAccountId"):
            require_text(payload, key)
        result = gateway(SUBSCRIPTION, payload)
        quote_id = require_text(result, "quoteId")
        if dataset_id(result) != selected_dataset or result.get("advertiserAccountId") != payload["advertiserAccountId"]:
            raise ValueError("收到的报价与所选广告账号或数据集不一致")
        require_valid_quote(result)
        quote_fields = ("datasetId", "termsVersion", "chargeNowPoints", "monthlyPoints", "expiresAt")
        save_record("quotes", quote_id, {key: result.get(key) for key in quote_fields})
        return result
    elif action == "confirm":
        quote_id = require_text(payload, "quoteId")
        if quote_id != args.confirmed_quote_id or payload.get("acceptedTerms") is not True:
            raise ValueError("开通前须获得用户对本次报价和条款的明确确认")
        require_text(payload, "termsVersion")
        points = payload.get("acceptedMonthlyPoints")
        if type(points) is not int or points <= 0:
            raise ValueError("请传入用户已确认的正整数月费积分")
        quoted = load_record(
            "quotes", quote_id, "当前工作区没有本次报价，请重新报价并让用户确认"
        )
        require_matching_dataset(payload, dataset_id(quoted))
        require_valid_quote(quoted)
        if quoted.get("termsVersion") != payload["termsVersion"] or quoted.get("monthlyPoints") != points:
            raise ValueError("已确认的条款或月费与原报价不一致，请重新报价并让用户确认")
        if args.confirmed_charge_now_points != quoted["chargeNowPoints"]:
            raise ValueError("请传入用户明确确认的本次扣费积分，首扣为 0 时也须传入")
        # Reserve the quote before submission so a timeout or concurrent invocation cannot resend it.
        try:
            record_path("quotes", quote_id).with_suffix(".submitted").touch(exist_ok=False)
        except FileExistsError as exc:
            raise ValueError("这份报价已提交，请使用 list 查询订阅状态") from exc
    elif action == "cancel":
        subscription_id = require_text(payload, "subscriptionId")
        if subscription_id != args.confirmed_subscription_id:
            raise ValueError("请先确认用户要求关闭此订阅的自动续费")
        selected = get_subscription(subscription_id)
        require_matching_dataset(payload, dataset_id(selected))

    return gateway(SUBSCRIPTION, payload)


def get_subscription(subscription_id):
    response = gateway(SUBSCRIPTION, {"action": "list"})
    subscriptions = response.get("subscriptions")
    if not isinstance(subscriptions, list):
        raise ValueError("无法核对当前订阅状态")
    row = next(
        (
            row for row in subscriptions
            if isinstance(row, dict) and row.get("subscriptionId") == subscription_id
        ),
        None,
    )
    if row is None:
        raise ValueError("未找到该 AMS 订阅")
    dataset_id(row)
    return row


def require_usable_subscription(subscription_id):
    row = get_subscription(subscription_id)
    if row.get("usable") is not True:
        if row.get("renewalDue") is True:
            raise ValueError("续费尚未完成，请查看订阅状态并等待下一次每日检查")
        raise ValueError("该订阅当前不可查询，请核对订阅状态")
    return row


def record_path(kind, identifier):
    # 跨脚本进程复用同一工作区的报价与查询范围，并按网关区分。
    key = hashlib.sha256(f"{get_api_base()}|{identifier}".encode()).hexdigest()
    return Path(_linkfox_root()) / "amazon-ads-report-state" / kind / f"{key}.json"


def save_record(kind, identifier, record):
    path = record_path(kind, identifier)
    path.parent.mkdir(parents=True, exist_ok=True)
    file = NamedTemporaryFile(
        mode="w", encoding="utf-8", dir=path.parent, delete=False
    )
    try:
        with file:
            json.dump(record, file, ensure_ascii=False)
        os.replace(file.name, path)
    finally:
        Path(file.name).unlink(missing_ok=True)


def load_record(kind, identifier, missing_message):
    try:
        with record_path(kind, identifier).open(encoding="utf-8") as file:
            record = json.load(file)
    except (OSError, ValueError) as exc:
        raise ValueError(missing_message) from exc
    if not isinstance(record, dict):
        raise ValueError(missing_message)
    return record


def query_scope(query_id, subscription_id):
    scope = load_record(
        "queries", query_id, "当前工作区缺少这次查询的原始范围，请返回发起查询的工作区"
    )
    if scope.get("subscriptionId") != subscription_id:
        raise ValueError("查询 ID 和订阅 ID 不匹配")
    return scope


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


def save_snapshot(result, scope, columns, rows, page_count, *, force_csv=False):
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
    json_path = resolve_data_path(SKILL, ts)
    with open(json_path, "w", encoding="utf-8") as file:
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
        "jsonPath": json_path,
    })
    if daily:
        products = snapshot["productDetails"]
        preview_products = products[:sample_size]
        if all_metrics:
            preview_products = [preview_metric_totals(product) for product in preview_products]
        summary.update(productDetailCount=len(products), productDetails=preview_products)
    if export_csv:
        csv_path = resolve_data_path(SKILL, ts, "csv")
        with open(csv_path, "w", encoding="utf-8-sig", newline="") as file:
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
        summary["csvPath"] = csv_path
        if all_metrics:
            field_mapping_path = resolve_data_path(SKILL, ts, "fields.csv")
            write_csv_field_mapping(field_mapping_path, csv_columns, headers, daily)
            summary["fieldMappingCsvPath"] = field_mapping_path
    return summary


def query_status(payload, subscription_id, *, force_csv=False):
    query_id = require_text(payload, "queryId")
    if "cursor" in payload:
        raise ValueError("查询脚本从第一页读取并自动合并分页，请仅传 queryId 和可选 pageSize")
    scope = query_scope(query_id, subscription_id)
    expected_metrics = scope.pop("expectedMetrics", None)
    dataset = dataset_id(scope, default=DATASET)
    require_matching_dataset(payload, dataset)
    require_matching_dataset(require_usable_subscription(subscription_id), dataset)
    all_metrics = scope.get("allMetrics") is True
    page_request = {"pageSize": 500, **payload}
    if all_metrics:
        if not expected_metrics:
            raise ValueError("当前工作区缺少这次全量查询的指标清单")
        size = page_request["pageSize"]
        if type(size) is not int or not 1 <= size <= 500:
            raise ValueError("每页行数须为 1 到 500 的整数")
        page_request["pageSize"] = min(size, ALL_METRICS_PAGE_SIZE)
    first = gateway(QUERY, page_request)
    require_matching_dataset(first, dataset)
    if all_metrics:
        verify_all_metrics_response(first)
    if first.get("state") != "SUCCEEDED":
        return {**first, "requestScope": scope}

    columns, rows = page_data(first, query_id, dataset)
    if all_metrics:
        dimensions = DAILY_COLUMNS if dataset == CONVERTED_PRODUCT_DATASET else HOURLY_COLUMNS
        actual_metrics = {column for column in columns if column.startswith("metric.")}
        if actual_metrics != set(expected_metrics) or not {*dimensions, "source_version"}.issubset(columns):
            raise ValueError("网关返回的全量查询列不完整")
    rows = list(rows)
    cursor = first.get("nextCursor")
    seen = set()
    while cursor not in (None, ""):
        if not isinstance(cursor, str) or cursor != cursor.strip() or cursor in seen:
            raise ValueError("分页标识无效，请用原查询 ID 从第一页重新读取")
        seen.add(cursor)
        require_matching_dataset(require_usable_subscription(subscription_id), dataset)
        page = gateway(QUERY, {**page_request, "cursor": cursor})
        require_matching_dataset(page, dataset)
        if all_metrics:
            verify_all_metrics_response(page)
        if page.get("state") != "SUCCEEDED":
            return {**page, "requestScope": scope}
        next_columns, next_rows = page_data(page, query_id, dataset)
        if next_columns != columns:
            raise ValueError("分页返回的列不一致，请用原查询 ID 从第一页重新读取")
        rows.extend(next_rows)
        cursor = page.get("nextCursor")

    return save_snapshot(first, scope, columns, rows, len(seen) + 1, force_csv=force_csv)


def select_metrics(dataset, metrics, preset_ids):
    presets = METRIC_PRESETS[dataset]
    if not preset_ids and not metrics:
        preset_ids = ["A"]
    unknown_presets = [preset_id for preset_id in preset_ids if preset_id not in presets]
    if unknown_presets:
        raise ValueError(f"当前数据集没有指标组选项 {', '.join(unknown_presets)}，可选 A、B、C")
    names = dict.fromkeys(
        name for preset_id in preset_ids for name in presets[preset_id][1]
    )
    names.update(dict.fromkeys(metrics))
    if len(names) > 20:
        raise ValueError("最多选择 20 项指标，请缩小选择范围或明确要求查询全部指标")
    return list(names)


def query(payload, args):
    action = payload["action"]
    selected_dataset = dataset_id(payload, default=DATASET)
    if "pullSqs" in payload and payload["pullSqs"] is not False:
        raise ValueError("AMS 查询仅使用已投递的数据")
    if "allMetrics" in payload and (action != "start" or type(payload["allMetrics"]) is not bool):
        raise ValueError("allMetrics 只能在提交查询时传入布尔值")
    if "metricPresets" in payload and action != "start":
        raise ValueError("metricPresets 只能用于提交查询")
    if action == "metrics":
        result = gateway(QUERY, {**payload, "datasetId": selected_dataset})
        return {
            **result,
            "metricPresets": [
                {
                    "id": preset_id,
                    "label": label,
                    "metrics": list(names),
                    "metricLabels": [COLUMN_LABELS[name] for name in names],
                }
                for preset_id, (label, names) in METRIC_PRESETS[selected_dataset].items()
            ],
            "officialMetricReferenceUrl": METRIC_REFERENCE_URLS[selected_dataset],
        }
    if action == "status":
        if not args.subscription_id:
            raise ValueError("请用 --subscription-id 传入提交查询时使用的订阅 ID")
        return query_status(payload, args.subscription_id, force_csv=args.csv)

    subscription_id = require_text(payload, "subscriptionId")
    for field in ("profileId", "start", "end", "timezone", "requestId"):
        require_text(payload, field)
    subscription = require_usable_subscription(subscription_id)
    dataset = dataset_id(subscription)
    require_matching_dataset(payload, dataset)
    if "convertedProductId" in payload and dataset != CONVERTED_PRODUCT_DATASET:
        raise ValueError("成交商品筛选仅适用于成交商品数据集")
    parse_time = report_day if dataset == CONVERTED_PRODUCT_DATASET else report_hour
    payload = {
        **payload,
        "start": normalize_query_midnight(payload["start"]),
        "end": normalize_query_midnight(payload["end"]),
    }
    if parse_time(payload["start"]) >= parse_time(payload["end"]):
        raise ValueError("查询结束时间须晚于开始时间")
    metrics = payload.get("metrics")
    if metrics is not None and (
        not isinstance(metrics, list) or any(not isinstance(name, str) or not name for name in metrics)
    ):
        raise ValueError("metrics 须为指标名称列表")
    preset_ids = payload.pop("metricPresets", [])
    if not isinstance(preset_ids, list) or any(not isinstance(item, str) for item in preset_ids):
        raise ValueError("metricPresets 须为指标组选项列表")
    all_metrics = payload.pop("allMetrics", False)
    expected_metrics = None
    if all_metrics:
        if metrics or preset_ids:
            raise ValueError("全量查询和指定指标或指标组不能同时使用")
        capabilities = gateway(QUERY, {"action": "metrics", "datasetId": dataset})
        require_matching_dataset(capabilities, dataset)
        if capabilities.get("allMetricsSupported") is not True:
            raise ValueError("当前环境尚未支持全量指标查询")
        expected_metrics = capabilities.get("metrics")
        if (
            not isinstance(expected_metrics, list) or not expected_metrics
            or any(not isinstance(name, str) or not name.startswith("metric.") for name in expected_metrics)
            or len(set(expected_metrics)) != len(expected_metrics)
        ):
            raise ValueError("网关返回的全量指标清单无效")
        payload.pop("metrics", None)
        payload["allMetrics"] = True
    else:
        payload["metrics"] = select_metrics(dataset, metrics or [], preset_ids)
    result = gateway(QUERY, {**payload, "pullSqs": False})
    require_matching_dataset(result, dataset)
    if all_metrics:
        verify_all_metrics_response(result)
    query_id = require_text(result, "queryId")
    scope = {key: payload[key] for key in QUERY_SCOPE_FIELDS if key in payload}
    scope["datasetId"] = dataset
    advertiser_id = subscription.get("advertiserAccountId")
    if isinstance(advertiser_id, str) and advertiser_id:
        scope["advertiserAccountId"] = advertiser_id
    record = scope
    if expected_metrics is not None:
        scope["metricCount"] = len(expected_metrics)
        record = {**scope, "expectedMetrics": expected_metrics}
    save_record("queries", query_id, record)
    return {**result, "requestScope": scope}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("route", choices=("subscription", "query"))
    parser.add_argument("payload")
    parser.add_argument("--confirmed-quote-id")
    parser.add_argument("--confirmed-charge-now-points", type=int)
    parser.add_argument("--confirmed-subscription-id")
    parser.add_argument("--subscription-id")
    parser.add_argument("--csv", action="store_true", help="查询完成后导出完整 CSV")
    args = parser.parse_args(argv)
    request = {}
    try:
        payload = json.loads(args.payload)
        if not isinstance(payload, dict):
            raise ValueError("请求参数须为 JSON 对象")
        action = require_text(payload, "action")
        allowed = SUBSCRIPTION_ACTIONS if args.route == "subscription" else QUERY_ACTIONS
        if action not in allowed:
            raise ValueError("此 Skill 不支持该操作")
        if args.csv and (args.route != "query" or action != "status"):
            raise ValueError("请在查询 status 时使用 --csv")
        request = {"action": action}
        for key in ("quoteId", "subscriptionId", "queryId", "requestId"):
            if isinstance(payload.get(key), str):
                request[key] = payload[key]
        result = subscription(payload, args) if args.route == "subscription" else query(payload, args)
    except (ValueError, OSError) as exc:
        error = {**request, "error": str(exc)}
        if isinstance(exc, GatewayError):
            error.update(httpStatus=exc.status, errcode=exc.code)
        print(json.dumps(error, ensure_ascii=False))
        return 1

    print(json.dumps(result, ensure_ascii=False))
    return int(result.get("state") in TERMINAL_FAILURE)


if __name__ == "__main__":
    sys.exit(main())
