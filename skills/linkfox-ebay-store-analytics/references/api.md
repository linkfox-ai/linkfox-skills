# eBay 店铺经营分析、绩效与 GraphQL 查询 接口说明

## 通用调用规范

调用 LinkFox HTTP 接口时，在请求头中携带 `REQUEST_MODE: skill`。

## 公共规则

### 调用规范

- **请求基础地址**：`LINKFOX_TOOL_GATEWAY` 默认 `https://tool-gateway.linkfox.com`
- **请求方式**：POST JSON，HTTP 超时 150s（外层 POST 不代表上游是写操作）
- **请求头**
  - `REQUEST_MODE: skill`
  - `Content-Type: application/json`
  - `Accept: application/json`
  - `User-Agent: LinkFox-Skill/2.0`
  - `Authorization: <api_key>`（优先 `LINKFOX_AGENT_API_KEY`，回退 `LINKFOXAGENT_API_KEY`）
  - 透传 `SESSION_ID`、`MESSAGE_ID`、`MODE_ID`、`APP_NAME`（缺省空串）

### 响应码基本规则

- **正常响应**：HTTP 状态码 `200`–`299`，且 `errcode` 缺失、为 `null`、为空字符串或为 `200`–`299`（整数或三位数字字符串）。
- **未正常响应**：HTTP 非 `200`–`299` 或 `errcode` 为其他非空值（`0` 和 `false` 不视为空）。XML `ToolErrorResponse` 或非 JSON 正文视为失败。
- **认证或用量错误**：LinkFox `401` / `402` 按 [onboarding.md](onboarding.md) 处理；eBay 上游 `REAUTH_REQUIRED` 回到 `linkfox-ebay-store-auth` 重新授权。

### 网关错误响应

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `errcode` | integer | 网关或上游透传错误码（`400`/`401`/`403`/`404`/`429`/`1002`/`1003`）。 |
| `errmsg` | string | 网关或上游错误原文。 |
| `requestId` | string | 网关请求编号（部分错误返回）。 |

## 接口：经营绩效、流量与报表 Feed 只读代理（developerProxy）

> 官方：[Sell Analytics API](https://developer.ebay.com/api-docs/sell/analytics/overview.html)、[Sell Feed API](https://developer.ebay.com/api-docs/sell/feed/overview.html)

### 调用规范

- 基本规则参考 `公共规则` -> `调用规范`
- **请求地址**：`${LINKFOX_TOOL_GATEWAY}/ebay/developerProxy`

### 请求参数

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `ebayUserId` | string | 是 | 已授权 eBay 卖家用户标识，最长 255 字符。 |
| `method` | string | 是 | 上游 HTTP 方法（本技能脚本严格限定为只读 `GET`）。 |
| `path` | string | 是 | 相对路径，本技能限定：`sell/analytics/*`、`sell/feed/*`（注：eBay 已于 2026 Q1 下线 `sell/compliance/*`）。 |
| `query` | map\<string, array\<string\>\> | 否 | 查询参数数组映射。 |
| `marketplaceId` | string | 否 | 站点标识 `X-EBAY-C-MARKETPLACE-ID`。 |
| `acceptLanguage` / `contentLanguage` | string | 否 | 语言头，与 `marketplaceId` 匹配。 |
| `headers` | map\<string, string\> | 否 | 允许白名单附加头。 |
| `body` | string | 否 | `GET` 请求不允许传 `body`。 |

核心上游路径清单：

| 操作 | 上游方法与路径 | 性质 |
| --- | --- | --- |
| 全部卖家绩效档案 | `GET sell/analytics/v1/seller_standards_profile` | 只读 |
| 单项卖家绩效档案 | `GET sell/analytics/v1/seller_standards_profile/{program}/{cycle}` | 只读 |
| 流量与转化报表 | `GET sell/analytics/v1/traffic_report` | 只读 |
| 客户服务指标 | `GET sell/analytics/v1/customer_service_metric/{customerServiceMetricType}/{evaluationType}` | 只读 |
| 报表 Feed 任务查询 | `GET sell/feed/v1/task`（或 `sell/feed/v1/order_task` 等） | 只读 |

### 响应结构

同 `ProxyVo`：`contentType`、`body`、`base64Encoded`、`retryAfter`、`location`、`etag`。

### 响应码规则

- 基本规则参考 `公共规则` -> `响应码基本规则`。

#### 业务规则

- 新开店铺或过去 12 个月无评估周期交易数据时，调用 `customer_service_metric` 可能收到 eBay 上游 HTTP `409`（业务无数据拒绝），属正常现象。
- 详细 CLI 参数映射和解码输出见 [script-usage.md](script-usage.md)。

### curl 示例

```bash
curl -H 'REQUEST_MODE: skill' -sS -X POST "${LINKFOX_TOOL_GATEWAY:-https://tool-gateway.linkfox.com}/ebay/developerProxy" \
  -H "Authorization: ${LINKFOX_AGENT_API_KEY:-$LINKFOXAGENT_API_KEY}" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json" \
  -H "User-Agent: LinkFox-Skill/2.0" \
  -H "SESSION_ID: ${SESSION_ID:-}" \
  -H "MESSAGE_ID: ${MESSAGE_ID:-}" \
  -H "MODE_ID: ${MODE_ID:-}" \
  -H "APP_NAME: ${APP_NAME:-}" \
  -d '{"ebayUserId":"<实际ebayUserId>","method":"GET","path":"sell/analytics/v1/seller_standards_profile"}'
```

## 接口：只读 GraphQL 查询代理（graphqlProxy）

> 官方：[Using eBay GraphQL APIs](https://developer.ebay.com/develop/guides/sell/using-ebay-graphql-apis)

### 调用规范

- 基本规则参考 `公共规则` -> `调用规范`
- **请求地址**：`${LINKFOX_TOOL_GATEWAY}/ebay/graphqlProxy`

### 请求参数

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `ebayUserId` | string | 是 | 已授权 eBay 生产卖家用户标识，最长 255 字符。 |
| `marketplaceId` | string | 是 | 站点标识 `X-EBAY-C-MARKETPLACE-ID`（GraphQL 强制必填，如 `EBAY_US`）。 |
| `query` | string | 是 | 只读 GraphQL 查询语句（最大 64 KiB，禁止 `mutation` / `subscription`）。 |
| `variables` | object | 否 | GraphQL variables 对象。 |
| `operationName` | string | 否 | GraphQL operationName（最长 128 字符）。 |
| `acceptLanguage` / `contentLanguage` | string | 否 | 语言头，须与 `marketplaceId` 匹配。 |

### 响应结构

同 `ProxyVo`：`body` 为 eBay GraphQL JSON 响应字符串（包含 `data` 及可能的 `errors`）。

### 响应码规则

- 基本规则参考 `公共规则` -> `响应码基本规则`。

#### 业务规则

- GraphQL 请求格式合法时上游通常返回 HTTP 200，但业务错误会在 `body` 的 `errors` 数组中体现；本地脚本若检测到存在 `errors` 且无 `data` 将判定失败并非零退出。

### curl 示例

```bash
curl -H 'REQUEST_MODE: skill' -sS -X POST "${LINKFOX_TOOL_GATEWAY:-https://tool-gateway.linkfox.com}/ebay/graphqlProxy" \
  -H "Authorization: ${LINKFOX_AGENT_API_KEY:-$LINKFOXAGENT_API_KEY}" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json" \
  -H "User-Agent: LinkFox-Skill/2.0" \
  -H "SESSION_ID: ${SESSION_ID:-}" \
  -H "MESSAGE_ID: ${MESSAGE_ID:-}" \
  -H "MODE_ID: ${MODE_ID:-}" \
  -H "APP_NAME: ${APP_NAME:-}" \
  -d '{"ebayUserId":"<实际ebayUserId>","marketplaceId":"EBAY_US","query":"query { __typename }"}'
```

---

## Feedback

> 该接口与上方工具接口不同，**请勿混用两个基础地址**。

- **POST** `https://skill-api.linkfox.com/api/v1/public/feedback`
- **请求内容类型**：`Content-Type: application/json`

```json
{
  "skillName": "linkfox-ebay-store-analytics",
  "sentiment": "<可选项: POSITIVE / NEUTRAL / NEGATIVE>",
  "category": "<可选项: BUG / COMPLAINT / SUGGESTION / OTHER>",
  "content": "<反馈内容>"
}
```
