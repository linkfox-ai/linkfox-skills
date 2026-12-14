# TikTok 广告报表与效果分析接口说明

## 通用调用规范

调用 LinkFox HTTP 接口时，在请求头中携带 `REQUEST_MODE: skill`。

## 公共规则

### 调用规范

- 请求基础地址使用 `LINKFOX_TOOL_GATEWAY`，默认 `https://tool-gateway.linkfox.com`。
- LinkFox 请求方式为 POST JSON，普通请求超时 150 秒。
- **请求头**（直接调用或编写批量脚本时，必须完整携带以下全部请求头；对应环境变量未设置时传空字符串 `""`）
  - `REQUEST_MODE: skill`
  - `Content-Type: application/json`
  - `User-Agent: LinkFox-Skill/2.0`
  - `Authorization: <api_key>`（`<api_key>` 从环境变量 `LINKFOX_AGENT_API_KEY` 或 `LINKFOXAGENT_API_KEY` 读取，未配置则按 `SKILL.md` 的 **## 解决认证和算力问题** 处理）
  - `SESSION_ID: <env SESSION_ID>`（从环境变量 `SESSION_ID` 透传，未设置传 `""`）
  - `MESSAGE_ID: <env MESSAGE_ID>`（从环境变量 `MESSAGE_ID` 透传，未设置传 `""`）
  - `MODE_ID: <env MODE_ID>`（从环境变量 `MODE_ID` 透传，未设置传 `""`）
  - `APP_NAME: <env APP_NAME>`（从环境变量 `APP_NAME` 透传，未设置传 `""`）
- 广告连接由 `linkfox-tiktok-ads-auth` 管理。业务请求使用 `connectionId`，后端从该用户连接取得 `ttbiz_` 代理令牌并放入 `Access-Token`。上游 URL 和版本取登记目录，调用方按对应官方页面准备 `params`。

### 响应码基本规则

- 实际 HTTP 为 2xx，且网关 `errcode` 缺失、为 null、为空白字符串或为数字／数字字符串 2xx 时，继续判断 TikTok 业务结果。`0`、`false` 为实值。
- 业务结果还需检查 `status`、上游 `httpStatus / upstreamCode`。异步查询继续检查 `data.status`。任务 ID 表示创建响应已返回可续查标识。
- 外层可能用 `result` 或 `data` 包装业务对象，保存的网关原文与脚本解析对象分别保留，实际取值层次见 [script-usage.md](script-usage.md)。

### 网关错误响应

| 字段 | 类型 | 说明 |
|---|---|---|
| errcode | integer / string | LinkFox 外层错误码，HTTP 200 仍可能包含错误。 |
| errmsg | string | 外层错误说明，先按实际原因处理。 |

LinkFox HTTP 401 或 402 按 [onboarding.md](onboarding.md) 排查 Key、登录或余额。广告业务层的凭证无效、代理来源 IP、应用 scope、账户权限与频控分别处理。详细状态如下。

### 业务请求公共字段

以下字段属于 `POST /tiktokAds/operations`，表中上游字段均放入 `params`。

| 字段 | 类型 | 必填 | 说明 |
|---|---|---|---|
| connectionId | string | 是 | 当前用户连接 UUID。 |
| operation | string | 是 | 包内 [operations.json](operations.json) 登记的报表操作 ID。 |
| params | object | 依操作 | TikTok 官方参数。所有广告账户 ID 使用字符串，后端校验提供的账户属于当前连接。 |
| requestId | string | 写操作必填 | 客户端 UUID。异步创建、MMM 创建和任务取消使用。相同请求保留原 UUID，参数变化使用新请求。 |

参数 JSON 上限为 1 MiB，后端限制递归深度。凭证、代理 URL、应用密钥和 OAuth callback 等后端管理字段会被拒绝。业务 scope 与账户资源权限由 TikTok 和已开通的代理能力共同决定。目录中的 scope 是来源记录，真实可调用性以授权和上游响应为准。

### 业务响应公共字段

| 字段 | 类型 | 说明 |
|---|---|---|
| status | string | 本次 API 操作结果。常见值见下表。 |
| clientRequestId | string | 写操作的客户端 UUID，可用于回执查询。 |
| httpStatus | integer / null | 紫鸟代理透传的上游 HTTP 状态。 |
| upstreamCode | string | 官方业务 code 的安全值，`0` 表示业务请求成功。 |
| upstreamRequestId | string | 官方安全请求 ID，用于排错。 |
| taskId | string | 报表创建成功时提取的任务 ID。 |
| data | object / array | 成功业务数据，保留各操作真实结构。 |
| replayed | boolean | 返回已存回执时可出现。 |
| dataUnavailable | boolean | 已记录结果的业务 data 暂不可用时可出现。 |
| upstreamMethod | string | v2.0 同步报表实际使用的方法。 |
| upstreamAttempts | object[] | v2.0 同步报表的后端尝试记录，包括 method、httpStatus、upstreamCode 和 upstreamRequestId。 |
| httpFile | boolean | 直接文件响应可出现。 |

### 业务状态与恢复

| status | 含义 | 处理 |
|---|---|---|
| SUCCEEDED | 当前 API 请求成功 | 异步任务继续读 data.status，同步查询核对分页和警告。 |
| FILE_RECEIVED | 取得直接 HTTP 文件内容 | 检查文件及其中错误信息。 |
| PENDING | 写操作在后端登记处理中 | 使用原 requestId 查询回执。 |
| UNKNOWN | 写操作结果不确定 | 查询原回执、原任务或实际结果，保留原 ID。 |
| RATE_LIMITED | HTTP 429 或频控码 40016、40100、40133 | 暂停连续调用，按实际限额恢复。 |
| PROXY_CREDENTIAL_REJECTED | 代理凭证无效或过期 | 检查连接并按授权技能恢复。 |
| PROXY_FORBIDDEN | 代理请求被拒绝 | 核对出口 IP 白名单与代理限制。 |
| UPSTREAM_FORBIDDEN | 带官方请求 ID 的 HTTP 403 | 检查应用 scope 和资源权限。 |
| REJECTED | 明确失败 | 依据安全业务码、请求 ID 和实际错误排查。 |
| UPSTREAM_UNAVAILABLE | 只读请求的上游故障 | 保留已取得数据，按任务范围有界续查。 |

后端写操作不自动重试。普通只读遇 HTTP 408、502、503、504 可额外发送一次。v2.0 同步报表默认 POST，仅在明确 HTTP 405 后用相同参数单次改 GET，脚本保持原版本。脚本本身单次调用，轮询由执行者按用户任务范围设置上限。

## 接口：同步报表（v1.3）

官方入口见 [v1.3 同步报表](https://business-api.tiktok.com/portal/docs?id=1740302848100353)。

### 调用规范

LinkFox `POST /tiktokAds/operations`，`operation=v1_3.report.integrated.get`，上游 GET `/open_api/v1.3/report/integrated/get/`。

### 请求参数

| params 字段 | 类型 | 条件与说明 |
|---|---|---|
| report_type | string | 按 v1.3 报表类别选择，完整枚举及所需 scope 见官方单页。 |
| advertiser_id / advertiser_ids / bc_id | string / string[] / string | 按所选报表模式使用广告账户或商务中心标识。 |
| dimensions / metrics | string[] | 所需维度与指标，组合约束依报表类别。 |
| data_level / service_type / query_mode | string | v1.3 中适用时使用，保持官方枚举与条件。 |
| start_date / end_date | string | 日期及账户时区口径按所选报表定义。 |
| filtering | object[] | v1.3 的 field_name、filter_type 和字符串 filter_value。 |
| order_field / order_type | string | v1.3 排序字段和顺序。 |
| page / page_size | integer | 按官方范围分页。 |
| enable_total_metrics / query_lifetime / multi_adv_report_in_utc_time | boolean | 按报表支持情况选择总计、生命周期和时区选项。 |

### 响应结构

| 业务 data 字段 | 类型 | 说明 |
|---|---|---|
| list | object[] | 维度和指标记录。 |
| page_info | object | 当前页、总记录或总页数，以实际字段为准。 |
| total_metrics | object | 请求并支持总计时的聚合数据。 |

### 响应码规则

公共状态规则适用。同步报表受查询 ID 截断影响。v1.3 的官方 `X-Tt-Ads-Throttle` 警告头当前后端没有完整透传，展示大范围结果时说明所用同步口径，并按任务需要选择异步或分段查询。合法空列表表示本次条件下没有返回记录。

### curl 示例

脚本示例见 [script-usage.md](script-usage.md)，直接网关调用保留上述外层字段和官方 `params`。

## 接口：同步报表（v2.0）

官方字段与版本差异见 [v2.0 同步报表](https://business-api.tiktok.com/portal/docs/run-a-synchronous-report/v2.0)。

### 调用规范

LinkFox `POST /tiktokAds/operations`，`operation=v2_0.report.integrated.get`，上游 `/open_api/v2.0/report/integrated/get/`。后端方法选择见公共规则。

### 请求参数

| params 字段 | 类型 | 必填或条件 | 说明 |
|---|---|---|---|
| advertiser_ids | string[] | 与 bc_id 至少提供一个 | Ad Report 最多 20 个账户，Playable Report 最多 1 个。 |
| bc_id | string | Business Center 报表需要 | 有权限的商务中心 ID。 |
| dimensions | string[] | 是 | 按所需维度组合。 |
| metrics | string[] | 否 | 官方默认 spend、impressions。 |
| start_date / end_date | string | query_lifetime 未设 true 时需要 | YYYY-MM-DD，账户或商务中心时区。 |
| query_lifetime | boolean | 否 | 官方默认 false，true 时忽略日期范围。 |
| enable_total_metrics | boolean | 否 | 官方默认 false，支持组合下请求总计。 |
| query_in_utc0 | boolean | 否 | 选择是否统一 UTC+0，官方默认 false。 |
| sort_field / sort_type | string | 成对提供 | sort_type 为 ASC 或 DESC。 |
| filtering | object[] | 否 | 每项 field_name、filter_type、filter_values，按具体指标支持情况选择。 |
| page / page_size | integer | 否 | 默认 1 / 10，page_size 为 1–1000。 |

v2.0 移除了 advertiser_id、service_type、report_type、data_level 和 query_mode。日期跨度随时间维度变化，详细限制与筛选组合按官方页面准备。脚本校验基础字段后原样转交参数。

### 响应结构

| 业务 data 字段 | 类型 | 说明 |
|---|---|---|
| list | object[] | 每项含 dimensions 和 metrics。 |
| page_info | object | page、page_size、total_number、total_page。 |
| total_metrics | object | 请求支持的聚合结果时出现。 |
| extra_info | object | 查询附加信息。 |
| extra_info.uv_invalid | string | UV 指标暂不可用的警告，相关值可为 `-`。 |
| extra_info.search_ads_throttle | string | 超出所查 ID 上限而截断的警告。 |

### 响应码规则

公共规则适用。保留 extra_info、各指标原始类型和缺失值。当前后端响应仅暴露安全 code 与 request_id，官方顶层 message/subcode 可能缺失。

### curl 示例

```bash
curl -H 'REQUEST_MODE: skill' -sS -X POST "${LINKFOX_TOOL_GATEWAY:-https://tool-gateway.linkfox.com}/tiktokAds/operations" \
  -H "Authorization: ${LINKFOX_AGENT_API_KEY:-$LINKFOXAGENT_API_KEY}" \
  -H "Content-Type: application/json" -H "User-Agent: LinkFox-Skill/2.0" \
  -H "SESSION_ID: ${SESSION_ID:-}" \
  -H "MESSAGE_ID: ${MESSAGE_ID:-}" \
  -H "MODE_ID: ${MODE_ID:-}" \
  -H "APP_NAME: ${APP_NAME:-}" \
  -d '{"connectionId":"<connection UUID>","operation":"v2_0.report.integrated.get","params":{"advertiser_ids":["<advertiser ID>"],"dimensions":["campaign_id","stat_time_day"],"metrics":["spend","impressions"],"start_date":"2026-11-01","end_date":"2026-11-07"}}'
```

## 接口：创建异步报表任务

### 调用规范

LinkFox `POST /tiktokAds/operations`。操作 ID 为 `v1_3.report.task.create` 或 `v2_0.report.task.create`，上游 POST `/open_api/{version}/report/task/create/`。

### 请求参数

| params 字段 | 类型 | 条件与说明 |
|---|---|---|
| advertiser_ids | string[] | v2.0 必填，最多 20 个。v1.3 依据具体模式选择 advertiser_id 或 advertiser_ids。 |
| dimensions | string[] | 维度，v2.0 必填。 |
| metrics | string[] | 所需指标，组合按该版本官方合同。 |
| start_date / end_date | string | v2.0 必填 YYYY-MM-DD，最大跨度 365 天。v1.3 依报表类别。 |
| filtering | object[] | v1.3 filter_value 与 v2.0 filter_values 分别构参。 |
| output_format | string | v2.0 CSV_DOWNLOAD 或 XLSX_DOWNLOAD，默认 CSV_DOWNLOAD。 |
| enable_report_title_translation | boolean | v2.0 默认 false。 |
| file_name | string | 依官方字符和长度限制指定导出文件名。 |

外层另传稳定 requestId。v2.0 异步创建用于 Ad Report，按官方应用 1 QPS 与账户每小时创建额度控制节奏。该接口创建一次任务，后续使用原任务续查。[官方异步创建](https://business-api.tiktok.com/portal/docs/create-an-asynchronous-report-task/v2.0)

### 响应结构

| 字段 | 类型 | 说明 |
|---|---|---|
| taskId / data.task_id | string | 实际创建的任务标识。 |
| clientRequestId | string | 原客户端 requestId，用于结果不明后的回执恢复。 |

### 响应码规则

公共规则适用。拿到 task_id 后查询原版本任务。创建不明时先查回执，保留版本与 ID。

### curl 示例

具名创建入口见 [script-usage.md](script-usage.md)。

## 接口：查询异步报表任务

### 调用规范

操作 ID 为 `v1_3.report.task.check` 或 `v2_0.report.task.check`，上游 GET `/open_api/{version}/report/task/check/`，LinkFox 外层 POST `/tiktokAds/operations`。

### 请求参数

| params 字段 | 类型 | 必填 | 说明 |
|---|---|---|---|
| task_id | string | 是 | 同连接、同版本创建的实际任务 ID。 |
| advertiser_id | string | v1.3 需要 | 原广告账户。v2.0 已移除该参数。 |

### 响应结构

| 业务 data 字段 | 类型 | 说明 |
|---|---|---|
| status | string | 任务状态。 |
| message | string | v1.3 可能出现的任务说明，v2.0 已移除。 |

### 响应码规则

v2.0 status 为 QUEUING、PROCESSING、RUNNING 时仍在处理，SUCCESS 时取得下载结果，INVALID 或 CANCELED 按原状态解释。v1.3 可能出现 FAILED。脚本执行一次状态查询，按约定次数和时间上限续查。[官方状态合同](https://business-api.tiktok.com/portal/docs/get-the-status-of-an-async-report-task/v2.0)

### curl 示例

具名查询入口见 [script-usage.md](script-usage.md)。

## 接口：下载异步报表结果

### 调用规范

操作 ID 为 `v1_3.report.task.download` 或 `v2_0.report.task.download`，上游 GET `/open_api/{version}/report/task/download/`，LinkFox 外层 POST `/tiktokAds/operations`。v1.3 受后端 special 传输开关控制。

### 请求参数

| params 字段 | 类型 | 必填 | 说明 |
|---|---|---|---|
| task_id | string | 是 | 原连接、原版本下的已登记任务 ID。 |
| advertiser_id | string | v1.3 需要 | 原广告账户，v2.0 已移除。 |

### 响应结构

| 字段 | 类型 | 说明 |
|---|---|---|
| data.status | string | v2.0 任务状态。 |
| data.download_url | string | JSON 下载响应的 HTTP 或 HTTPS 地址。v2.0 成功时有效一小时，过期可用原 task_id 再取。 |
| data.file_name / data.output_format | string | v2.0 导出文件信息。 |
| data.kind / data.contentType / data.contentBase64 | string | v1.3 `FILE_RECEIVED` 响应中的 `file` 标识、内容类型和非空 Base64 文件内容，同时返回 `httpFile=true`。 |

### 响应码规则

检查任务完成状态。返回下载 URL 后的文件下载为独立请求，按真实 URL 处理，不向该 URL附加 LinkFox Key。FILE_RECEIVED 时检查文件内容。[官方下载合同](https://business-api.tiktok.com/portal/docs/download-the-output-of-an-async-report-task/v2.0)

### curl 示例

具名下载入口见 [script-usage.md](script-usage.md)。

## 接口：取消异步报表任务

### 调用规范

操作 ID 为 `v1_3.report.task.cancel` 或 `v2_0.report.task.cancel`，上游 POST `/open_api/{version}/report/task/cancel/`，LinkFox 外层 POST `/tiktokAds/operations`。

### 请求参数

| 字段 | 类型 | 必填 | 说明 |
|---|---|---|---|
| 外层 requestId | string | 是 | 本次取消操作的稳定 UUID。 |
| params.task_id | string | 是 | 用户指定的原任务 ID。 |
| params.advertiser_id | string | v1.3 需要 | 原广告账户，v2.0 已移除。 |

### 响应结构

公共业务响应适用，data 内容保持上游原值。后续可用 check 验证原任务当前状态。

### 响应码规则

取消属于写操作，按用户指令执行。超时或 UNKNOWN 时查询原 requestId 回执，避免重复取消。目标任务状态允许取消的范围按官方合同。[官方取消合同](https://business-api.tiktok.com/portal/docs/cancel-an-asynchronous-report-task/v2.0)

### curl 示例

具名取消入口见 [script-usage.md](script-usage.md)。

## 接口：创意报表与广告账户属性

### 调用规范

`v1_3.creative.report.get` 对应 GET `/open_api/v1.3/creative/report/get/`，`v1_3.bc.advertiser.attribute` 对应 GET `/open_api/v1.3/bc/advertiser/attribute/`。两者均通过 LinkFox POST `/tiktokAds/operations`。

### 请求参数

| 字段 | 类型 | 说明 |
|---|---|---|
| connectionId / operation | string | 公共必填字段。 |
| params | object | 细字段按 [reporting.md](apis/reporting.md) 对应官方页面准备，目录未提供完整参数 schema。 |

### 响应结构

| 字段 | 类型 | 说明 |
|---|---|---|
| data | object / array | 保留上游创意表现或账户属性数据，字段以真实响应为准。 |

### 响应码规则

公共规则适用。调用前核对目录记录的 scope 与资源权限，字段未核实部分保持待核实，避免依据操作标题推造字段。

### curl 示例

具名脚本和参数位置见 [script-usage.md](script-usage.md)。

## 接口：MMM 数据请求

### 调用规范

操作 ID 为 `v1_3.mmm.api.create / check / download / history`。上游路径分别为 `/open_api/v1.3/mmm/api/create/`、`check/`、`download/`、`history/`，create 使用 POST，其余 GET。LinkFox 外层统一 POST `/tiktokAds/operations`。

### 请求参数

| 字段 | 类型 | 必填 | 说明 |
|---|---|---|---|
| connectionId / operation | string | 是 | 公共连接和操作 ID。 |
| params | object | 依官方操作 | MMM 官方单页中的业务参数，完整 schema 当前目录未列出。 |
| requestId | string | create 需要 | LinkFox 幂等 UUID，与 MMM 业务请求标识分别保存。 |

### 响应结构

| 字段 | 类型 | 说明 |
|---|---|---|
| data | object / array | 上游 MMM 创建、状态、下载地址或历史记录。按实际返回字段定位原请求。 |

### 响应码规则

目录记录所需 scope 为 Reporting > MMM Data Report。创建属于写操作，按原 requestId 恢复不确定结果。MMM 业务状态及下载流程按各自官方合同，入口见 [reporting.md](apis/reporting.md)。

### curl 示例

使用对应具名脚本，构参位置见 [script-usage.md](script-usage.md)。

## 接口：查询写操作回执

### 调用规范

POST `${LINKFOX_TOOL_GATEWAY}/tiktokAds/operationStatus`，用于恢复创建或取消结果不明的请求。

### 请求参数

| 字段 | 类型 | 必填 | 说明 |
|---|---|---|---|
| connectionId | string | 是 | 原连接 UUID。 |
| requestId | string | 是 | 原客户端请求 UUID。 |

### 响应结构

业务公共响应适用，replayed 可为 true。已记录的成功业务 data 在可读时返回，尚缺结果时保留实际状态和 dataUnavailable。

### 响应码规则

未找到当前用户对应回执时可返回 404。PENDING、UNKNOWN、dataUnavailable 和实际业务完成情况分别说明，收到 task_id 后沿原版本续查。

### curl 示例

见 [script-usage.md](script-usage.md) 的回执入口。

## Feedback

该接口使用反馈服务的基础地址。

- POST `https://skill-api.linkfox.com/api/v1/public/feedback`
- 请求内容类型为 `Content-Type: application/json`

```json
{
  "skillName": "linkfox-tiktok-ads-report",
  "sentiment": "<POSITIVE / NEUTRAL / NEGATIVE，可选>",
  "category": "<BUG / COMPLAINT / SUGGESTION / OTHER，可选>",
  "content": "<获准发送的脱敏反馈摘要>"
}
```
