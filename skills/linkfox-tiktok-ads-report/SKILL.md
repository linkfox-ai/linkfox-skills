---
name: linkfox-tiktok-ads-report
description: 查询 TikTok 官方广告花费与投放表现，支持 v1.3 和 v2.0 同步报表、异步报表创建与状态查询、下载结果和任务取消，以及创意表现、广告账户属性和 MMM 数据请求。适用于已授权广告账户的效果分析、报表导出和原任务续查。
---
# TikTok 广告报表与效果分析

## 适用范围

### 适用

查询已授权 TikTok 广告账户的花费、曝光、点击和其他可用指标，按指定时间、维度和筛选条件分析，处理异步导出与 MMM 数据请求。

**场景速查**

| 用户表达 | 查询场景 |
|---|---|
| 看最近一周广告花费和曝光，按推广系列和日期拆分 | 同步报表，明确版本、账户时区、日期和维度。 |
| 导出完整广告报表，数据量很大 | 创建异步任务，保留任务 ID，查询完成后取得下载结果。 |
| 刚才报表超时了，继续查 | 先用原 requestId 查写操作回执，再用原版本和 task_id 续查。 |
| 取消这个还在排队的导出 | 核对原连接、版本和任务，执行取消。 |
| 对比素材投放表现，检查账户币种 | 创意报表或账户属性。 |
| 创建 MMM 数据请求，查看历史和下载地址 | 按 MMM 官方参数及权限处理。 |

### 边界

广告授权与连接管理使用 `linkfox-tiktok-ads-auth`。推广系列、广告组和广告的维护使用广告管理技能。广告报表的版本、指标和数据延迟按对应官方合同选择。

## 接口清单

所有业务入口向 LinkFox `POST /tiktokAds/operations` 提交目录操作，表中的方法与 path 为 TikTok 上游请求。

| 接口 | 上游 method / path | 接口文档 | 对应脚本 |
|---|---|---|---|
| 同步报表 v1.3 | GET `/open_api/v1.3/report/integrated/get/` | [报表合同](references/api.md#接口同步报表v13) | `scripts/get_sync_report_v1_3.py` |
| 同步报表 v2.0 | POST，后端仅在 HTTP 405 后回退 GET `/open_api/v2.0/report/integrated/get/` | [报表合同](references/api.md#接口同步报表v20) | `scripts/get_sync_report_v2_0.py` |
| 创建异步任务 v1.3 / v2.0 | POST `/open_api/{version}/report/task/create/` | [创建任务](references/api.md#接口创建异步报表任务) | `scripts/create_report_task_v1_3.py`、`scripts/create_report_task_v2_0.py` |
| 查询异步任务 v1.3 / v2.0 | GET `/open_api/{version}/report/task/check/` | [查询任务](references/api.md#接口查询异步报表任务) | `scripts/check_report_task_v1_3.py`、`scripts/check_report_task_v2_0.py` |
| 下载异步结果 v1.3 / v2.0 | GET `/open_api/{version}/report/task/download/` | [下载结果](references/api.md#接口下载异步报表结果) | `scripts/download_report_task_v1_3.py`、`scripts/download_report_task_v2_0.py` |
| 取消异步任务 v1.3 / v2.0 | POST `/open_api/{version}/report/task/cancel/` | [取消任务](references/api.md#接口取消异步报表任务) | `scripts/cancel_report_task_v1_3.py`、`scripts/cancel_report_task_v2_0.py` |
| 创意投放报表 | GET `/open_api/v1.3/creative/report/get/` | [操作目录](references/apis/reporting.md) | `scripts/get_creative_report.py` |
| 广告账户币种和注册地区 | GET `/open_api/v1.3/bc/advertiser/attribute/` | [操作目录](references/apis/reporting.md) | `scripts/get_advertiser_attributes.py` |
| MMM 创建 / 状态 / 下载地址 / 历史 | POST `.../mmm/api/create/`，其余 GET | [MMM 合同](references/api.md#接口mmm-数据请求) | `scripts/create_mmm_request.py`、`scripts/check_mmm_request.py`、`scripts/get_mmm_download_url.py`、`scripts/get_mmm_history.py` |
| 不确定写操作回执 | LinkFox POST `/tiktokAds/operationStatus` | [回执查询](references/api.md#接口查询写操作回执) | `scripts/get_operation_status.py` |

完整 16 项报表操作及官方来源见 [reporting.md](references/apis/reporting.md)，通用具名操作入口为 `scripts/execute_report_operation.py`。

## 前置条件

通过 `linkfox-tiktok-ads-auth` 查询当前用户的连接和可用广告账户，取得 `connectionId` 与广告账户字符串 ID。凭证由后端管理。确认用户所需指标、账户、日期、时区和报表版本，按需查看 [api.md](references/api.md) 和相应官方页面。

异步任务后续操作使用创建时的连接、版本和实际返回的 `task_id`。后端校验任务已在该连接、该版本下登记。需要创建或取消任务时，准备客户端 UUID `requestId`，同次提交沿用原值。

## 执行方式

- **直接调用接口**，端点、参数与响应见 [api.md](references/api.md)。
- **脚本调用（推荐）**，`python <脚本路径> '<JSON 参数>' [--inline] [--no-cache]`，构参与例子见 [script-usage.md](references/script-usage.md)。使用 Python 3.10 及以上版本。
- **调用节奏**，报表与任务状态随时间变化，脚本每次读取最新结果。同一输入按任务需要调用，异步创建和取消均保留原 requestId。脚本执行单次请求，轮询时设置次数和间隔上限。

### 输出策略

- 始终保存完整响应，目标路径为 `<cwd>/linkfox/<YYYY-MM-DD>/<session>/data/` 下带本技能与操作标识的 JSON 文件。`<session>` 优先使用 `SESSION_ID`。当前目录不可写时在请求前报错。
- 响应体不超过 8 KB 时，保存后全量打印 JSON。超过 8 KB 时，打印摘要、计数与样本，并给出实际 `Saved full response` 路径。
- `--inline` 强制全量打印，同时保存文件。先根据摘要判断范围，再从保存文件按需提取数据。

## 执行规则

### 业务流程

1. 选择连接、账户、版本和报表口径。v1.3 的 `report_type / data_level / filter_value` 与 v2.0 的维度、`filter_values` 等分别构参。已有任务始终沿用创建版本。
2. 同步查询展示实际返回页、总页数和警告。批量分析按用户范围继续分页。v2.0 的 `extra_info`、指标 `-` 和截断提示随数据一起展示。
3. 异步创建后保存 `requestId`、`connectionId`、版本和 `task_id`。只有实际任务状态完成后，才展示导出可用。续查每次只查原任务。达到约定上限后，保留原 ID 和对应续查命令。
4. 创建、取消遇到网络中断、`UNKNOWN` 或 `PENDING` 时，先调用回执查询。确认原任务状态后继续，避免新增任务重复计算。脚本保持用户指定的版本。
5. v2.0 下载接口返回一小时有效的 `download_url`，后续下载按 URL 的真实协议执行。v1.3 文件响应可能为 `FILE_RECEIVED`，检查文件内容及其中的错误信息后解释结果。

### 算力消耗

本技能当前免费，每次调用消耗 0 算力。

**声明**：算力消耗以实际扣除为准；如因需要调整算力消耗标准，恕不另行通知。最终解释权归 LinkFox 官方所有。

### 解决认证和算力问题

出现以下情况时，按 [onboarding.md](references/onboarding.md) 处理。

- `LINKFOX_AGENT_API_KEY` 和 `LINKFOXAGENT_API_KEY` 均为空。
- LinkFox 实际 HTTP 状态为 `401` 或 `402`，或提示 LinkFox 算力、余额、套餐问题。

业务 `PROXY_CREDENTIAL_REJECTED` 回到广告授权流程。`PROXY_FORBIDDEN / UPSTREAM_FORBIDDEN` 结合来源 IP、应用权限、账户权限排查。`RATE_LIMITED` 停止本轮连续请求，按实际频控恢复。详细状态见接口参考。

### 约束与建议

- 展示账户币种、时区、日期、维度、指标、筛选和分页范围。跨账户币种和时区有差异时分别呈现，汇总使用已确认的统一口径。
- 数据延迟、UV 暂时不可用和同步查询 ID 截断会影响完整性。真实零值、空列表、缺失和 `-` 分别保留。
- v2.0 同步报表按当前官方合同支持 Ad、Playable 和 Business Center 报表。GMV Max 使用对应 v1.3 专用能力，所需操作位于广告管理技能的 GMV Max 目录。
- 异步请求受应用和账户配额约束，创建按官方限额安排。取消操作仅执行用户指定的原任务。

## 使用示例

### 查看按天投放表现

用户要求查询指定账户最近一周各推广系列的花费和曝光。选择 v2.0 同步入口，使用账户时区的日期范围与 `campaign_id / stat_time_day` 维度，展示已返回页及警告。

### 导出较大报表并续查

用户要求导出完整历史报表。以固定 requestId 创建异步任务，按约定次数查询状态，任务完成后取得下载地址。中断后使用原 requestId 查回执，再用原 task_id 继续。

### 比较不同币种账户

先查询账户属性，标明每个账户的币种和时区，再按用户确认的口径展示各账户表现。

## 使用反馈

当技能有 BUG，或技能描述有错误、疏漏、歧义，或结果与用户预期不符，或用户表达不满、赞扬，或发现可改进之处时，按 [Feedback](references/api.md#Feedback) 的指引处理，不打断当前流程。发送内容须在用户授权范围内并完成脱敏。

---

更多优质、专业的跨境电商技能，请访问 [LinkFox Skill](https://skill.linkfox.com/)。
