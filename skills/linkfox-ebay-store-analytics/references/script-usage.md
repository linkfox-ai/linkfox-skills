# 脚本输入、构参与本地输出

网关合同见 [api.md](api.md)。本文件说明本地脚本输入参数、构参映射与解码输出，不属于网关 DTO。

## 共享脚本选项

| 选项 | 类型 | 说明 |
| --- | --- | --- |
| `skipDepCheck` | boolean（JSON 内） | 默认 `false`；仅外部编排已确认安装 `linkfox-ebay-store-auth` 时设为 `true`。 |
| `--params-file <path>` | CLI flag | 从 UTF-8 JSON 文件读取参数对象（支持 UTF-8 BOM），Windows PowerShell 推荐使用，避免单引号内双引号被剥离。 |
| `--inline` | CLI flag | 强制打印完整脱敏 JSON，同时保存文件。 |
| `--no-cache` | CLI flag | 本技能所有操作默认实时不缓存。 |

## 各脚本参数映射

### 1. `scripts/get_seller_standards.py`
- 必填：`ebayUserId`
- 可选：`program`（非空字符串，如 `PROGRAM_US`、`PROGRAM_UK`、`PROGRAM_DE`、`PROGRAM_GLOBAL`）与 `cycle`（`CURRENT` / `PROJECTED`）；两者同时传入时查询单项档案 `sell/analytics/v1/seller_standards_profile/{program}/{cycle}`，均不传时查询全部档案 `sell/analytics/v1/seller_standards_profile`。

### 2. `scripts/get_traffic_report.py`
- 必填：`ebayUserId`、`dimension`（`DAY` 或 `LISTING`）、`filter`（如 `marketplace_ids:{EBAY_US},date_range:[20261101..20261130]`）、`metric`（逗号分隔指标名）
- 可选：`sort`
- 映射：`GET sell/analytics/v1/traffic_report`。

### 3. `scripts/get_customer_service_metric.py`
- 必填：`ebayUserId`、`customerServiceMetricType`（`ITEM_NOT_AS_DESCRIBED` 或 `ITEM_NOT_RECEIVED`）、`evaluationType`（`CURRENT` 或 `PROJECTED`）、`evaluationMarketplaceId`（如 `EBAY_US`，映射 `query.evaluation_marketplace_id`）
- 映射：`GET sell/analytics/v1/customer_service_metric/{customerServiceMetricType}/{evaluationType}`（新开店铺无 12 个月交易数据时上游可能返回 HTTP `409`）。

### 4. `scripts/graphql_query.py`
- 必填：`ebayUserId`、`marketplaceId`、`query`（只读 GraphQL 查询字符串，禁止任意位置的 `mutation` / `subscription`）
- 可选：`variables`（JSON 对象）、`operationName`、`acceptLanguage`、`contentLanguage`
- 映射：`POST /ebay/graphqlProxy`。

### 5. `scripts/analytics_proxy.py`
- 必填：`ebayUserId`、`method`（严格限定只读 `GET`）、`path`（限定 `sell/analytics`、`sell/feed`）

## 本地解码输出字段

同标准代理输出：`developerProxy` / `graphqlProxy`（正文解码至 `data` 后 `body` 替换为 `"[parsed into data]"`）、`resolvedMethod`、`resolvedPath`、`resolvedQuery`、`marketplaceId`、`operationName`（GraphQL 时）、`transportHttpStatus`、`contentType`、`data`、`dataRaw`、`success`。
