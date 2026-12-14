# 脚本输入、构参与本地输出

网关字段定义见 [api.md](api.md)。本文件描述包内 CLI。固定脚本直接选择表中的操作，通用入口接受 `operation` 并限定为包内 `reporting` 目录。

## 脚本 JSON 参数

| 字段 | 类型 | 必填 | 构参 |
|---|---|---|---|
| connectionId | string | 是 | 当前用户广告连接 UUID，原样传后端。 |
| params | object | 依具体操作 | 官方请求参数对象，保留字符串 ID、数组和嵌套对象。 |
| requestId | string | 写操作必填 | 创建异步报表、MMM 请求及取消异步任务时使用 UUID，同次请求保持不变。 |
| operation | string | 通用入口必填 | [operations.json](operations.json) 中的报表操作 ID。固定脚本的 operation 由脚本选择。 |

`--inline` 影响打印长度。`--no-cache` 保留为统一选项，本包报表与状态查询始终读取最新数据。输出仍按公共调用器保存到当前工作目录。

## 接口：同步报表

### 脚本输入与构参

选择 `get_sync_report_v1_3.py` 或 `get_sync_report_v2_0.py`，入口不会转换版本。

```bash
python scripts/get_sync_report_v2_0.py '{"connectionId":"<connection UUID>","params":{"advertiser_ids":["<advertiser ID>"],"dimensions":["campaign_id","stat_time_day"],"metrics":["spend","impressions"],"start_date":"2026-11-01","end_date":"2026-11-07","page":1,"page_size":100}}'
```

v2.0 使用 `advertiser_ids` 或 `bc_id`，`dimensions` 为非空字符串数组。日期在 `query_lifetime=true` 时可省略。`filtering` 每项使用 `field_name / filter_type / filter_values`，排序使用 `sort_field / sort_type`。v1.3 保留其 `report_type / data_level`、`advertiser_id` 或条件适用的 `advertiser_ids`、`order_field / order_type` 和 `filter_value`。完整条件与可选值以官方版本页面为准。

本地校验 ID 字符串、常用数组、布尔值、ISO 日期和配对排序字段，对 v2.0 拒绝已移除的 v1.3 请求字段，报错后由调用者按已选版本修正。其余参数原样转交。

### 脚本输出与业务结果

读取保存响应的 `_linkfox.gatewayHttpStatus`、网关 `errcode` 和业务 `status`。业务 `data.list / data.page_info / data.total_metrics / data.extra_info` 的具体包装路径以保存响应为准。`SUCCEEDED` 时 `data.list` 必须是数组。空数组表示没有返回记录，字段缺失或类型错误时脚本以非零状态退出。尚有下一页时说明当前范围。v2.0 `upstreamMethod / upstreamAttempts` 反映后端实际方法选择。

## 接口：创建和续查异步报表

### 脚本输入与构参

```bash
python scripts/create_report_task_v2_0.py '{"connectionId":"<connection UUID>","requestId":"<stable request UUID>","params":{"advertiser_ids":["<advertiser ID>"],"dimensions":["campaign_id","stat_time_day"],"metrics":["spend","impressions"],"start_date":"2026-11-01","end_date":"2026-11-07","output_format":"CSV_DOWNLOAD"}}'
python scripts/check_report_task_v2_0.py '{"connectionId":"<same connection UUID>","params":{"task_id":"<returned task ID>"}}'
python scripts/download_report_task_v2_0.py '{"connectionId":"<same connection UUID>","params":{"task_id":"<returned task ID>"}}'
```

v1.3 改用同名 `_v1_3.py` 入口并按该版本构参。检查、下载和取消除 `task_id` 还需 `advertiser_id`。版本与连接均沿用创建时的值。

```bash
python scripts/cancel_report_task_v1_3.py '{"connectionId":"<same connection UUID>","requestId":"<stable cancel UUID>","params":{"advertiser_id":"<advertiser ID>","task_id":"<returned v1.3 task ID>"}}'
```

### 脚本输出与业务结果

创建响应须返回可续查的 `taskId` 或 `data.task_id`，同时返回时两者须一致。任务 ID 缺失、无效或不一致时脚本以非零状态退出，保留原 `requestId` 查询回执。v2.0 的 `data.status` 可能为 `QUEUING / PROCESSING / RUNNING / SUCCESS / INVALID / CANCELED`。以 `SUCCESS` 确认导出任务完成，排队和执行中保留 ID 续查，`INVALID` 结合诊断修正请求。v1.3 保留原始状态，其中可能出现 `FAILED`。`SUCCEEDED` 表示当前 API 请求的结果，导出是否完成继续检查任务字段。

每个状态入口只请求一次。完成后再运行下载入口。v2.0 需要 `data.status=SUCCESS` 及有效的 HTTP 或 HTTPS `data.download_url`。v1.3 的 JSON 下载响应可以省略状态，仍须返回有效地址。脚本保存 URL 响应，实际文件下载使用独立 HTTP 请求。v1.3 的 `FILE_RECEIVED` 还须包含非空文件内容。取得文件后检查其中的错误信息，受限操作未启用时按失败说明处理。

## 接口：查询写操作回执

### 脚本输入与构参

```bash
python scripts/get_operation_status.py '{"connectionId":"<original connection UUID>","requestId":"<original request UUID>"}'
```

向 `/tiktokAds/operationStatus` 提交原连接和原请求 UUID。该入口查询后端回执，用于创建或取消结果不明后的恢复。`PENDING / UNKNOWN` 时继续核查原任务和已有回执。已有 task_id 后直接续查该版本的任务。

### 脚本输出与业务结果

已记录的成功结果可能带 `replayed=true` 和业务 `data`。历史结果缺失或密钥不可用可能带 `dataUnavailable=true`。保留实际执行状态并提示尚缺的业务结果。

## 接口：创意、账户属性与 MMM

### 脚本输入与构参

| 操作 | 脚本 | 参数依据 |
|---|---|---|
| `v1_3.creative.report.get` | `get_creative_report.py` | 创意报表官方单页，核对账户、日期、维度和指标。 |
| `v1_3.bc.advertiser.attribute` | `get_advertiser_attributes.py` | 账户属性官方单页，核对商务中心和账户标识。 |
| `v1_3.mmm.api.create` | `create_mmm_request.py` | MMM 创建官方单页及所需 scope，外层另传稳定 requestId。 |
| `v1_3.mmm.api.check` | `check_mmm_request.py` | 使用 MMM 创建实际返回的请求标识，字段名按官方单页。 |
| `v1_3.mmm.api.download` | `get_mmm_download_url.py` | 使用同一个 MMM 请求的实际标识。 |
| `v1_3.mmm.api.history` | `get_mmm_history.py` | 按官方历史查询参数。 |

官方参数的完整页面入口见 [reporting.md](apis/reporting.md)。这些辅助操作的细字段尚需按官方单页核实，脚本接受 `params` 原生对象并使用同一业务状态判定。MMM 的业务请求标识与 LinkFox 幂等 requestId 分别保留。

### 脚本输出与业务结果

保留官方业务 `data` 中已有字段。需要异步处理的 MMM 响应先展示受理结果和原请求标识，再按相应查询入口读取进度。
