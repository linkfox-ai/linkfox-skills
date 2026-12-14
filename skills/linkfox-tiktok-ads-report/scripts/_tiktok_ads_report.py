"""Validate reporting inputs and responses with the shared TikTok Ads adapter."""

from base64 import b64decode
from datetime import date
import re
from urllib.parse import urlsplit

from _tiktok_ads_cli import operation_outcome, response_fields, run_operation, run_status

SLUG = "linkfox-tiktok-ads-report"
REPORT_GROUPS = {"reporting"}
TASK_ID = re.compile(r"[A-Za-z0-9_-]{1,128}")


def _string(value, field):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field} 必须是非空字符串，ID 须保留官方原值")


def _strings(value, field):
    if not isinstance(value, list) or not value:
        raise ValueError(f"{field} 必须是非空字符串数组")
    for item in value:
        _string(item, field)


def validate_report(operation_id, params):
    """Validate known shared fields without rewriting version-specific requests."""
    for field in ("advertiser_id", "bc_id", "task_id"):
        if field in params:
            _string(params[field], field)
    for field in ("advertiser_ids", "dimensions", "metrics"):
        if field in params:
            _strings(params[field], field)
    for field in ("query_lifetime", "enable_total_metrics", "query_in_utc0"):
        if field in params and not isinstance(params[field], bool):
            raise ValueError(f"{field} 必须是 JSON boolean")

    is_task = ".report.task." in operation_id
    is_create = operation_id.endswith(".report.task.create")
    is_sync = operation_id.endswith(".report.integrated.get")
    if is_task and not is_create:
        _string(params.get("task_id"), "task_id")
        if operation_id.startswith("v1_3."):
            _string(params.get("advertiser_id"), "advertiser_id")

    if operation_id.startswith("v2_0."):
        legacy_fields = {"advertiser_id", "service_type", "report_type", "data_level", "query_mode",
                         "multi_adv_report_in_utc_time", "order_field", "order_type"}
        if is_create:
            legacy_fields.add("query_lifetime")
        supplied_legacy = sorted(legacy_fields.intersection(params))
        if supplied_legacy:
            raise ValueError("v2.0 参数已变更，请按所选版本构参，移除 " + ", ".join(supplied_legacy))
        if is_sync or is_create:
            _strings(params.get("dimensions"), "dimensions")
            if is_create or "bc_id" not in params:
                _strings(params.get("advertiser_ids"), "advertiser_ids")
            if len(params.get("advertiser_ids", [])) > 20:
                raise ValueError("v2.0 报表每次最多传入 20 个 advertiser_ids")

    needs_dates = operation_id.startswith("v2_0.") and (
        is_create or is_sync and not params.get("query_lifetime", False)
    )
    parsed_dates = {}
    for field in ("start_date", "end_date"):
        if field in params or needs_dates:
            value = params.get(field)
            _string(value, field)
            try:
                parsed = date.fromisoformat(value)
            except ValueError:
                raise ValueError(f"{field} 必须是有效的 YYYY-MM-DD 日期") from None
            if parsed.isoformat() != value:
                raise ValueError(f"{field} 必须使用 YYYY-MM-DD 格式")
            parsed_dates[field] = parsed
    if len(parsed_dates) == 2 and parsed_dates["start_date"] > parsed_dates["end_date"]:
        raise ValueError("start_date 不能晚于 end_date")

    if "sort_field" in params or "sort_type" in params:
        _string(params.get("sort_field"), "sort_field")
        if params.get("sort_type") not in ("ASC", "DESC"):
            raise ValueError("sort_field 与 sort_type 须成对传入，sort_type 为 ASC 或 DESC")


def run_report(operation=None, argv=None):
    return run_operation(SLUG, argv, operation=operation,
                         allow_groups=REPORT_GROUPS, validate=validate_report,
                         classify=report_outcome)


def _has_download_url(value):
    if not isinstance(value, str) or not value:
        return False
    if any(char.isspace() or not char.isprintable() for char in value):
        return False
    try:
        url = urlsplit(value)
        port = url.port
    except ValueError:
        return False
    return url.scheme in ("https", "http") and bool(url.hostname) and (port is None or port > 0)


def _has_file_content(data):
    if not isinstance(data, dict) or data.get("kind") != "file":
        return False
    content_type = data.get("contentType")
    content = data.get("contentBase64")
    if not isinstance(content_type, str) or not content_type.strip() or not isinstance(content, str):
        return False
    try:
        return bool(b64decode(content, validate=True))
    except ValueError:
        return False


def report_outcome(operation_id, http_status, payload):
    ok, guidance = operation_outcome(http_status, payload)
    if not ok:
        return ok, guidance

    result = response_fields(payload, "status", "httpStatus")
    data = result.get("data")
    is_v1_download = operation_id == "v1_3.report.task.download"
    if result.get("status") == "FILE_RECEIVED":
        if not is_v1_download or not _has_file_content(data):
            return False, "报表响应未包含当前接口可用的文件，请核对保存响应"
        return ok, guidance

    if operation_id.endswith(".report.integrated.get"):
        if not isinstance(data, dict) or not isinstance(data.get("list"), list):
            return False, "同步报表响应缺少有效的 data.list，无法确认查询结果"
        return ok, guidance
    if operation_id.endswith(".report.task.create"):
        result_task_id = result.get("taskId")
        data_task_id = data.get("task_id") if isinstance(data, dict) else None
        if result_task_id is not None and data_task_id is not None and result_task_id != data_task_id:
            return False, "创建响应中的任务 ID 不一致，请先查询原 requestId 的回执"
        task_id = result_task_id or data_task_id
        if not isinstance(task_id, str) or not TASK_ID.fullmatch(task_id):
            return False, "创建响应缺少可续查的任务 ID，请先查询原 requestId 的回执"
        return True, "报表任务已受理，请保存原连接、版本、requestId 和 task_id 后查询任务状态"
    if not operation_id.endswith((".report.task.check", ".report.task.download")):
        return ok, guidance

    if not isinstance(data, dict):
        return False, "报表任务响应缺少业务 data，请保留原任务 ID 续查"
    state = data.get("status")
    if state in ("QUEUING", "PROCESSING", "RUNNING"):
        return True, "报表任务仍在排队或处理中，请按既定次数和间隔继续查询原任务"
    if state in ("FAILED", "INVALID", "CANCELED", "CANCELLED"):
        return False, "报表任务失败、参数无效或已取消，请检查保存的任务状态与原任务 ID"
    if state != "SUCCESS" and not (is_v1_download and state is None):
        return False, "报表任务返回未知或缺失状态，请核对保存响应并保留原任务 ID"
    if operation_id.endswith(".report.task.download"):
        if not _has_download_url(data.get("download_url")):
            return False, "响应缺少有效的下载地址，请用原任务 ID 再查询下载结果"
        return True, "已取得报表下载地址，请按返回的 URL 下载文件"
    return True, "报表任务已完成，可按原版本取得下载结果"


def report_status(argv=None):
    return run_status(SLUG, argv)
