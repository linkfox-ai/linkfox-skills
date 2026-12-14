# 脚本输入、构参与本地输出

网关合同见 [api.md](api.md)。本文件说明本地脚本输入参数、构参映射与解码后的输出字段，不属于网关 DTO。

## 共享脚本选项

| 选项 | 类型 | 说明 |
| --- | --- | --- |
| `skipDepCheck` | boolean（JSON 内） | 默认 `false`；仅外部编排已确认安装 `linkfox-ebay-store-auth` 时设为 `true`。 |
| `--params-file <path>` | CLI flag | 从 UTF-8 JSON 文件读取参数对象（支持 UTF-8 BOM），Windows PowerShell 推荐使用，避免单引号内双引号被剥离。 |
| `--inline` | CLI flag | 强制打印完整脱敏 JSON，同时保存文件。 |
| `--no-cache` | CLI flag | 本技能所有操作默认实时不缓存。 |

> 依赖检查脚本支持 `python scripts/check_auth_dependency.py [--json]`；正常时向 `stdout` 输出 `DEPENDENCY_OK` 或 JSON 结构，缺失授权技能时向 `stderr` 输出 `DEPENDENCY_MISSING` 并以状态码 `42` 退出。

## 各脚本参数映射

### 1. `scripts/get_orders.py`
- 必填：`ebayUserId`
- 可选：`filter`（如 `creationdate:[2026-11-01T00:00:00.000Z..]`、`orderfulfillmentstatus:{NOT_STARTED|IN_PROGRESS}`）、`orderIds`（逗号分隔字符串或字符串数组）、`limit`（整数 1–200）、`offset`（>=0）、`fieldGroups`（如 `TAX_BREAKDOWN`）
- 映射：`GET sell/fulfillment/v1/order`。

### 2. `scripts/get_order.py`
- 必填：`ebayUserId`、`orderId`
- 可选：`fieldGroups`
- 映射：`GET sell/fulfillment/v1/order/{orderId}`。

### 3. `scripts/get_shipping_fulfillments.py`
- 必填：`ebayUserId`、`orderId`
- 映射：`GET sell/fulfillment/v1/order/{orderId}/shipping_fulfillment`。

### 4. `scripts/create_shipping_fulfillment.py`
- 必填：`ebayUserId`、`orderId`、`body`（非空 JSON 对象，须包含非空 `lineItems[]`，可选 `shippingCarrierCode`、`trackingNumber`、`shippedDate`）
- 映射：`POST sell/fulfillment/v1/order/{orderId}/shipping_fulfillment`。

### 5. `scripts/issue_refund.py`
- 必填：`ebayUserId`、`orderId`、`body`（非空 JSON 对象，须包含非空 `reasonForRefund` 及 `orderLevelRefundAmount` 或非空 `refundItems[]`）
- 映射：`POST sell/fulfillment/v1/order/{orderId}/issue_refund`。

### 6. `scripts/orders_proxy.py`
- 必填：`ebayUserId`、`method`、`path`（限定 `sell/fulfillment/v1/order`、`sell/fulfillment/v1/order/*`、`sell/logistics/*`、`commerce/shipping/*`）
- 可选：`query`、`marketplaceId`、`acceptLanguage`、`contentLanguage`、`headers`、`body`

## 本地解码输出字段

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `developerProxy` | object | 网关原始响应对象；正文解码至 `data` 后 `body` 字段替换为 `"[parsed into data]"`。 |
| `resolvedMethod` / `resolvedPath` / `resolvedQuery` | string / object | 实际发送的上游方法、路径与标准化查询参数。 |
| `marketplaceId` | string | 传入站点参数时存在。 |
| `transportHttpStatus` | integer / null | LinkFox 外层 HTTP 状态。 |
| `contentType` / `location` / `etag` / `retryAfter` | string | 响应头存在时提取（如创建发货履约返回 `location`）。 |
| `data` | object / array / null | 网关成功且正文为 JSON 时的解析结果。 |
| `dataRaw` | string | 仅非 JSON 或二进制响应时保留原文。 |
| `success` | boolean | 本地综合成功标记；失败时以非零退出码退出。 |
