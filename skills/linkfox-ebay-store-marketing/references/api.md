# eBay 店铺营销促销与站内广告 接口说明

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

## 接口：营销广告、促销与定向报价代理（developerProxy）

> 官方：[Sell Marketing API](https://developer.ebay.com/api-docs/sell/marketing/overview.html)、[Sell Negotiation API](https://developer.ebay.com/api-docs/sell/negotiation/overview.html)、[Sell Recommendation API](https://developer.ebay.com/api-docs/sell/recommendation/overview.html)

### 调用规范

- 基本规则参考 `公共规则` -> `调用规范`
- **请求地址**：`${LINKFOX_TOOL_GATEWAY}/ebay/developerProxy`

### 请求参数

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `ebayUserId` | string | 是 | 已授权 eBay 卖家用户标识，最长 255 字符。 |
| `method` | string | 是 | 上游 HTTP 方法：`GET` / `POST` / `PUT` / `PATCH` / `DELETE`。 |
| `path` | string | 是 | 相对路径，本技能限定：`sell/marketing/*`、`sell/negotiation/*`、`sell/recommendation/*`。 |
| `query` | map\<string, array\<string\>\> | 否 | 查询参数数组映射。 |
| `marketplaceId` | string | 否 | 站点标识 `X-EBAY-C-MARKETPLACE-ID`（`sell/negotiation/*` 必填）。 |
| `acceptLanguage` / `contentLanguage` | string | 否 | 语言头，与 `marketplaceId` 匹配。 |
| `headers` | map\<string, string\> | 否 | 允许白名单附加头。 |
| `body` | string | 否 | 合法 JSON 字符串（`GET` 不允许传 `body`；`pause` / `resume` 等无体动作可省略）。 |

核心上游路径清单：

| 操作 | 上游方法与路径 | 性质 |
| --- | --- | --- |
| 广告活动列表 | `GET sell/marketing/v1/ad_campaign` | 只读 |
| 单个广告活动 | `GET sell/marketing/v1/ad_campaign/{campaignId}` | 只读 |
| 创建广告活动 | `POST sell/marketing/v1/ad_campaign` | 写入 |
| 暂停广告活动 | `POST sell/marketing/v1/ad_campaign/{campaignId}/pause` | 写入 |
| 恢复广告活动 | `POST sell/marketing/v1/ad_campaign/{campaignId}/resume` | 写入 |
| 活动推广商品列表 | `GET sell/marketing/v1/ad_campaign/{campaignId}/ad` | 只读 |
| 店铺促销列表 | `GET sell/marketing/v1/promotion` | 只读 |
| 广告报表任务列表 | `GET sell/marketing/v1/ad_report_task` | 只读 |
| 创建广告报表任务 | `POST sell/marketing/v1/ad_report_task` | 写入（异步） |
| 获取广告报表内容 | `GET sell/marketing/v1/ad_report/{reportId}` | 只读 |
| 查询可议价商品 | `GET sell/negotiation/v1/find_eligible_items` | 只读 |
| 发送买家定向报价 | `POST sell/negotiation/v1/send_offer_to_interested_buyers` | 写入 |
| 查询刊登推广建议 | `POST sell/recommendation/v1/find_listing_recommendations` | 只读查询 |

### 响应结构

同 `ProxyVo`：`contentType`、`body`、`base64Encoded`（下载压缩报表时可能为 `true`）、`retryAfter`、`location`（创建活动或报表任务时返回资源位置）、`etag`。

### 响应码规则

- 基本规则参考 `公共规则` -> `响应码基本规则`。

#### 业务规则

- `POST sell/marketing/v1/ad_campaign/{campaignId}/pause` 与 `/resume` 无需请求体，上游成功常返回 HTTP 204（网关返回 `errcode=200` 且 `body=""`）。
- `GET sell/negotiation/v1/find_eligible_items` 无可议价商品时上游返回 HTTP 204 空正文（`data: null`）；`GET sell/marketing/v1/promotion` 无促销时返回 `{"total":0}` 且可省略 `promotions` 字段，均属合法空结果。
- `POST sell/marketing/v1/ad_report_task` 为异步任务受理（HTTP 202），从 `location` 头提取任务 ID 后再查任务状态。
- 详细 CLI 参数映射和本地输出见 [script-usage.md](script-usage.md)。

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
  -d '{"ebayUserId":"<实际ebayUserId>","method":"GET","path":"sell/marketing/v1/ad_campaign","query":{"limit":["10"]}}'
```

---

## Feedback

> 该接口与上方工具接口不同，**请勿混用两个基础地址**。

- **POST** `https://skill-api.linkfox.com/api/v1/public/feedback`
- **请求内容类型**：`Content-Type: application/json`

```json
{
  "skillName": "linkfox-ebay-store-marketing",
  "sentiment": "<可选项: POSITIVE / NEUTRAL / NEGATIVE>",
  "category": "<可选项: BUG / COMPLAINT / SUGGESTION / OTHER>",
  "content": "<反馈内容>"
}
```
