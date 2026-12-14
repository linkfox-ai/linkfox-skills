# eBay 店铺客服消息、评价与售后处理 接口说明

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

## 接口：消息、评价与售后单据代理（developerProxy）

> 官方：[Commerce Message API](https://developer.ebay.com/api-docs/commerce/message/overview.html)、[Commerce Feedback API](https://developer.ebay.com/api-docs/commerce/feedback/overview.html)、[Post-Order API](https://developer.ebay.com/Devzone/post-order/index.html)

### 调用规范

- 基本规则参考 `公共规则` -> `调用规范`
- **请求地址**：`${LINKFOX_TOOL_GATEWAY}/ebay/developerProxy`

### 请求参数

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `ebayUserId` | string | 是 | 已授权 eBay 卖家用户标识，最长 255 字符。 |
| `method` | string | 是 | 上游 HTTP 方法：`GET` / `POST` / `PUT` / `PATCH` / `DELETE`。 |
| `path` | string | 是 | 相对路径，本技能限定：`commerce/message/*`、`commerce/feedback/*`、`post-order/*`、`sell/fulfillment/v1/payment_dispute*`、`commerce/vero/*`。 |
| `query` | map\<string, array\<string\>\> | 否 | 查询参数数组映射。 |
| `marketplaceId` | string | 否 | 站点标识 `X-EBAY-C-MARKETPLACE-ID`。 |
| `acceptLanguage` / `contentLanguage` | string | 否 | 语言头，与 `marketplaceId` 匹配。 |
| `headers` | map\<string, string\> | 否 | 允许白名单附加头。 |
| `body` | string | 否 | 合法 JSON 字符串（`GET` 不允许传 `body`）。 |

核心上游路径清单：

| 操作 | 上游方法与路径 | 性质 |
| --- | --- | --- |
| 会话列表 | `GET commerce/message/v1/conversation` | 只读 |
| 会话消息详情 | `GET commerce/message/v1/conversation/{conversationId}` | 只读 |
| 发送站内消息 | `POST commerce/message/v1/send_message` | 写入 |
| 查询评价 | `GET commerce/feedback/v1/feedback` | 只读 |
| 回复评价 | `POST commerce/feedback/v1/respond_to_feedback` | 写入 |
| 检索取消单（预留，待上游放通） | `GET post-order/v2/cancellation/search` | 只读 |
| 检索退货单（预留，待上游放通） | `GET post-order/v2/return/search` | 只读 |
| 检索咨询工单（预留，待上游放通） | `GET post-order/v2/inquiry/search` | 只读 |

### 响应结构

同 `ProxyVo`：`contentType`、`body`、`base64Encoded`、`retryAfter`、`location`、`etag`。

### 响应码规则

- 基本规则参考 `公共规则` -> `响应码基本规则`。

#### 业务规则

- `GET commerce/message/v1/conversation` 与 `GET commerce/message/v1/conversation/{conversationId}` 必须传 `conversation_type`（`FROM_MEMBERS` 或 `FROM_EBAY`）。
- `GET commerce/feedback/v1/feedback` 必须传 `user_id` 与 `feedback_type`（`FEEDBACK_RECEIVED` / `FEEDBACK_SENT` 等）；本地脚本默认将 `user_id` 设为 `ebayUserId`。
- `post-order/v2/*` 依赖紫鸟上游代理支持 `post-order` 路径与 eBay `IAF` 授权头，当前上游未放通前可能返回 `400 unsupported path`。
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
  -d '{"ebayUserId":"<实际ebayUserId>","method":"GET","path":"commerce/message/v1/conversation","query":{"conversation_type":["FROM_MEMBERS"],"limit":["10"]}}'
```

## 接口：上传付款纠纷证据文件（uploadMedia）

> 官方：[uploadEvidenceFile (Sell Fulfillment API)](https://developer.ebay.com/api-docs/sell/fulfillment/resources/payment_dispute/methods/uploadEvidenceFile)

### 调用规范

- 基本规则参考 `公共规则` -> `调用规范`
- **请求地址**：`${LINKFOX_TOOL_GATEWAY}/ebay/uploadMedia`

### 请求参数

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `ebayUserId` | string | 是 | 已授权 eBay 卖家用户标识。 |
| `path` | string | 是 | `sell/fulfillment/v1/payment_dispute/{paymentDisputeId}/upload_evidence_file`。 |
| `uploadMode` | string | 否 | 网关默认 `multipart`；纠纷举证脚本 `upload_dispute_evidence.py` 默认使用 `octet-stream`（匹配 eBay `uploadEvidenceFile` 二进制直传）。 |
| `fileName` | string | 是 | 原文件名，不含路径分隔符。 |
| `contentType` | string | 是 | 支持 `image/jpeg`、`image/png`、`application/pdf` 等允许类型。 |
| `fileBase64` | string | 是 | 文件原始内容的纯 Base64 字符串（1 字节–10 MiB）。 |

### 响应结构

同 `ProxyVo`，成功时正文返回 `fileId`。

### 响应码规则

- 基本规则参考 `公共规则` -> `响应码基本规则`。

#### 业务规则

- `sell/fulfillment/v1/payment_dispute/*` 托管于 eBay `apiz.ebay.com`，需确保紫鸟代理侧已为该前缀开启 `apiz` 转发；如上游返回 `404` 应如实反馈。

### curl 示例

```bash
curl -H 'REQUEST_MODE: skill' -sS -X POST "${LINKFOX_TOOL_GATEWAY:-https://tool-gateway.linkfox.com}/ebay/uploadMedia" \
  -H "Authorization: ${LINKFOX_AGENT_API_KEY:-$LINKFOXAGENT_API_KEY}" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json" \
  -H "User-Agent: LinkFox-Skill/2.0" \
  -H "SESSION_ID: ${SESSION_ID:-}" \
  -H "MESSAGE_ID: ${MESSAGE_ID:-}" \
  -H "MODE_ID: ${MODE_ID:-}" \
  -H "APP_NAME: ${APP_NAME:-}" \
  -d '{"ebayUserId":"<实际ebayUserId>","path":"sell/fulfillment/v1/payment_dispute/12345/upload_evidence_file","uploadMode":"octet-stream","fileName":"proof.pdf","contentType":"application/pdf","fileBase64":"<Base64内容>"}'
```

---

## Feedback

> 该接口与上方工具接口不同，**请勿混用两个基础地址**。

- **POST** `https://skill-api.linkfox.com/api/v1/public/feedback`
- **请求内容类型**：`Content-Type: application/json`

```json
{
  "skillName": "linkfox-ebay-store-customer-care",
  "sentiment": "<可选项: POSITIVE / NEUTRAL / NEGATIVE>",
  "category": "<可选项: BUG / COMPLAINT / SUGGESTION / OTHER>",
  "content": "<反馈内容>"
}
```
