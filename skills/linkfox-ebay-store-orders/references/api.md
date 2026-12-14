# eBay 店铺订单与履约发货 接口说明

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
| `errcode` | integer | 网关或上游透传错误码（`400`/`401`/`403`/`404`/`409`/`429`/`1002`/`1003`）。 |
| `errmsg` | string | 网关或上游错误原文。 |
| `requestId` | string | 网关请求编号（部分错误返回）。 |

## 接口：订单列表与履约退款代理（developerProxy）

> 官方：[Sell Fulfillment API](https://developer.ebay.com/api-docs/sell/fulfillment/overview.html)、[Sell Logistics API](https://developer.ebay.com/api-docs/sell/logistics/overview.html)

### 调用规范

- 基本规则参考 `公共规则` -> `调用规范`
- **请求地址**：`${LINKFOX_TOOL_GATEWAY}/ebay/developerProxy`

### 请求参数

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `ebayUserId` | string | 是 | 已授权 eBay 卖家用户标识，最长 255 字符。 |
| `method` | string | 是 | 上游 HTTP 方法：`GET` / `POST` / `PUT` / `PATCH` / `DELETE`。 |
| `path` | string | 是 | eBay REST 相对路径，本技能范围：`sell/fulfillment/v1/order`、`sell/fulfillment/v1/order/*`、`sell/logistics/*`、`commerce/shipping/*`。 |
| `query` | map\<string, array\<string\>\> | 否 | 查询参数；值为字符串数组（如 `limit`、`offset`、`filter`、`orderIds`、`fieldGroups`）。 |
| `marketplaceId` | string | 否 | 站点标识 `X-EBAY-C-MARKETPLACE-ID`。 |
| `acceptLanguage` | string | 否 | 响应语言 `Accept-Language`。 |
| `contentLanguage` | string | 否 | 写入语言 `Content-Language`。 |
| `headers` | map\<string, string\> | 否 | 允许白名单附加头。 |
| `body` | string | 否 | 合法 JSON 字符串（`GET` 不允许传 `body`）。 |

核心上游路径清单：

| 操作 | 上游方法与路径 | 性质 | 说明 |
| --- | --- | --- | --- |
| 订单列表 | `GET sell/fulfillment/v1/order` | 只读 | 支持 `filter`、`orderIds`、`limit`（1–200）、`offset`、`fieldGroups=TAX_BREAKDOWN`。 |
| 订单详情 | `GET sell/fulfillment/v1/order/{orderId}` | 只读 | 支持 `fieldGroups=TAX_BREAKDOWN`。 |
| 发货履约列表 | `GET sell/fulfillment/v1/order/{orderId}/shipping_fulfillment` | 只读 | 查询订单所有已上传物流跟踪记录。 |
| 创建发货履约 | `POST sell/fulfillment/v1/order/{orderId}/shipping_fulfillment` | 写入 | 正文含 `lineItems[]`、`shippingCarrierCode`、`trackingNumber`、`shippedDate`（可选）；成功时响应头 `location` 包含新建 `fulfillmentId`。 |
| 发起订单退款 | `POST sell/fulfillment/v1/order/{orderId}/issue_refund` | 写入 | 正文含 `reasonForRefund`、`comment`（可选）、`orderLevelRefundAmount` 或 `refundItems[]`；需授权含 `api_scope/sell.finances` / `api_scope/sell.fulfillment`。 |

### 响应结构

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `contentType` | string | 上游响应 MIME 类型。 |
| `body` | string | 上游原始正文（`201 Created` 创建履约时可能为空正文，通过 `location` 头返回资源位置）。 |
| `base64Encoded` | boolean | 正文是否为 Base64 编码。 |
| `retryAfter` | string | 上游 `Retry-After` 头（如有）。 |
| `location` | string | 上游 `Location` 头（`createShippingFulfillment` 成功时返回新建履约 URI）。 |
| `etag` | string | 上游 `ETag` 头（如有）。 |

### 响应码规则

- 基本规则参考 `公共规则` -> `响应码基本规则`。

#### 业务规则

- `createShippingFulfillment` 成功时上游返回 HTTP 201，网关返回 `errcode=200` 且 `location` 指向新建履约记录（`body` 可为空）。
- `issueRefund` 属于资金不可逆操作；超时或 5xx 时必须先调 `GET sell/fulfillment/v1/order/{orderId}` 核对 `paymentSummary.refunds`，严禁自动重试。
- 详细 CLI 参数映射和本地解码输出见 [script-usage.md](script-usage.md)。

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
  -d '{"ebayUserId":"<实际ebayUserId>","method":"GET","path":"sell/fulfillment/v1/order","query":{"limit":["10"]}}'
```

---

## Feedback

> 该接口与上方工具接口不同，**请勿混用两个基础地址**。

- **POST** `https://skill-api.linkfox.com/api/v1/public/feedback`
- **请求内容类型**：`Content-Type: application/json`

```json
{
  "skillName": "linkfox-ebay-store-orders",
  "sentiment": "<可选项: POSITIVE / NEUTRAL / NEGATIVE>",
  "category": "<可选项: BUG / COMPLAINT / SUGGESTION / OTHER>",
  "content": "<反馈内容>"
}
```
