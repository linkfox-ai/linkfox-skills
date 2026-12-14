# eBay 店铺授权与账户设置 接口说明

## 通用调用规范

调用 LinkFox HTTP 接口时，在请求头中携带 `REQUEST_MODE: skill`。

## 公共规则

### 调用规范

- **请求基础地址**：`LINKFOX_TOOL_GATEWAY` 默认 `https://tool-gateway.linkfox.com`
- **请求方式**：POST JSON，HTTP 超时 150s（外层 POST 不代表上游为写操作）
- **请求头**
  - `REQUEST_MODE: skill`
  - `Content-Type: application/json`
  - `Accept: application/json`
  - `User-Agent: LinkFox-Skill/2.0`
  - `Authorization: <api_key>`（优先读取 `LINKFOX_AGENT_API_KEY`，回退 `LINKFOXAGENT_API_KEY`，未配置按 [onboarding.md](onboarding.md) 处理）
  - 透传 `SESSION_ID`、`MESSAGE_ID`、`MODE_ID`、`APP_NAME`（缺省空串）

### 响应码基本规则

- **正常响应**：HTTP 状态码 `200`–`299`，且响应体 `errcode` 缺失、为 `null`、为空字符串（含纯空白）或为 `200`–`299`（整数或三位数字字符串）。
- **未正常响应**：HTTP 状态码非 `200`–`299`，或 `errcode` 为其他非空值（`0` 和 `false` 不视为空）。HTTP 200 的 XML `ToolErrorResponse` 或非 JSON 正文视为失败。
- **认证或用量错误**：网关返回 `401` / `402` 且属于 LinkFox Key 或余额问题时按 [onboarding.md](onboarding.md) 处理；若 `errmsg` 含 `REAUTH_REQUIRED` 或「eBay 卖家授权已失效」，则属 eBay 店铺授权失效，须重新发起 eBay 店铺授权而非重复注册充值。

### 网关错误响应

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `errcode` | integer | 网关或透传上游错误码；HTTP 200 仍可能包含业务错误。 |
| `errmsg` | string | 错误说明原文（上游 4xx/5xx 通常带 `第三方异常：` 前缀）。 |
| `requestId` | string | 网关请求标识（部分错误返回）。 |

常见错误码：`400` 参数校验失败或路径未在白名单；`1002` 缺少必填参数、未找到属于当前用户的授权或身份无法识别；`1003` 上游紫鸟代理调用失败或数据库异常；`401` 网关鉴权失败或 eBay `REAUTH_REQUIRED`；`429` eBay 限流；`502`/`503`/`504` 上游不可用或超时。真实 `access_token` / `refresh_token` / `ebay_user_` 代理令牌由服务端托管，不返回客户端。

## 接口：获取授权链接（authorizeUrl）

### 调用规范

- 基本规则参考 `公共规则` -> `调用规范`
- **请求地址**：`${LINKFOX_TOOL_GATEWAY}/ebay/authorizeUrl`

### 请求参数

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `sellerName` | string | 否 | 店铺展示备注名，最长 256 字符，不能含控制字符。 |
| `scopes` | array\<string\> | 否 | 权限短名称列表；不传或传 `["*"]` 时申请默认全部卖家权限。 |

### 响应结构

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `errcode` | integer | `200` 表示成功。 |
| `errmsg` | string | 状态说明（`ok`）。 |
| `requestId` | string | 本次授权申请 ID（32 位十六进制），供 `authorizationStatus` 查询。 |
| `authorizeUrl` | string | eBay 官方限时授权链接（生产为 `https://auth.ebay.com/oauth2/authorize?...`）。 |
| `status` | string | 创建成功时为 `PENDING`。 |
| `expiresAt` | integer | 申请过期毫秒时间戳（默认创建后 3600 秒）。 |

### 响应码规则

- 基本规则参考 `公共规则` -> `响应码基本规则`。

#### 业务规则

- 生成链接仅表示授权申请已创建，不代表店铺已绑定；用户完成浏览器授权后服务端接收紫鸟 `223` 回调落库。
- 授权链接仅在当次交互展示给当前用户（纯文本并附安全警告），脚本不将 `authorizeUrl` 写入持久化文件。

### curl 示例

```bash
curl -H 'REQUEST_MODE: skill' -sS -X POST "${LINKFOX_TOOL_GATEWAY:-https://tool-gateway.linkfox.com}/ebay/authorizeUrl" \
  -H "Authorization: ${LINKFOX_AGENT_API_KEY:-$LINKFOXAGENT_API_KEY}" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json" \
  -H "User-Agent: LinkFox-Skill/2.0" \
  -H "SESSION_ID: ${SESSION_ID:-}" \
  -H "MESSAGE_ID: ${MESSAGE_ID:-}" \
  -H "MODE_ID: ${MODE_ID:-}" \
  -H "APP_NAME: ${APP_NAME:-}" \
  -d '{"sellerName":"US Flagship Store"}'
```

## 接口：查询授权状态（authorizationStatus）

### 调用规范

- 基本规则参考 `公共规则` -> `调用规范`
- **请求地址**：`${LINKFOX_TOOL_GATEWAY}/ebay/authorizationStatus`

### 请求参数

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `requestId` | string | 是 | `authorizeUrl` 返回的授权申请 ID，最长 64 字符。 |

### 响应结构

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `requestId` | string | 授权申请 ID。 |
| `status` | string | `PENDING`（等待授权）/ `CONSUMED`（已回调落库）/ `EXPIRED`（已过期）。 |
| `ebayUserId` | string | 状态为 `CONSUMED` 后返回 eBay 卖家标识，其余状态为空串。 |
| `expiresAt` | integer | 申请过期毫秒时间戳。 |

### 响应码规则

- 基本规则参考 `公共规则` -> `响应码基本规则`。

#### 业务规则

- 仅允许查询当前 LinkFox 用户发起的 `requestId`；不属于当前用户或不存在时返回 `errcode=1002`。

### curl 示例

```bash
curl -H 'REQUEST_MODE: skill' -sS -X POST "${LINKFOX_TOOL_GATEWAY:-https://tool-gateway.linkfox.com}/ebay/authorizationStatus" \
  -H "Authorization: ${LINKFOX_AGENT_API_KEY:-$LINKFOXAGENT_API_KEY}" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json" \
  -H "User-Agent: LinkFox-Skill/2.0" \
  -H "SESSION_ID: ${SESSION_ID:-}" \
  -H "MESSAGE_ID: ${MESSAGE_ID:-}" \
  -H "MODE_ID: ${MODE_ID:-}" \
  -H "APP_NAME: ${APP_NAME:-}" \
  -d '{"requestId":"acc2ef0c6a3e49ba8e61b64b8fae0574"}'
```

## 接口：查询已授权店铺（authorizedStores）

### 调用规范

- 基本规则参考 `公共规则` -> `调用规范`
- **请求地址**：`${LINKFOX_TOOL_GATEWAY}/ebay/authorizedStores`

### 请求参数

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `{}` | object | 否 | 无业务参数，按当前 API Key 对应用户返回绑定店铺。 |

### 响应结构

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `total` | integer | 已绑定 eBay 卖家数量。 |
| `stores` | array\<object\> | 店铺列表；无绑定时为空数组 `[]`（属合法空结果）。 |
| `stores[].ebayUserId` | string | eBay 卖家用户标识，下游所有接口必填。 |
| `stores[].username` | string | eBay 公开用户名（同步资料后填充，可能为空）。 |
| `stores[].sellerName` | string | 店铺展示备注名。 |
| `stores[].accountType` | string | 账户类型（如 `INDIVIDUAL` / `BUSINESS`）。 |
| `stores[].registrationMarketplaceId` | string | 默认/注册站点（如 `EBAY_US`）。 |
| `stores[].scopes` | array\<string\> | 已授权权限短名称列表。 |
| `stores[].status` | string | `ACTIVE` / `REAUTH_REQUIRED` / `REVOKED` / `AUTHORIZATION_INVALID`。 |
| `stores[].lastAuthorizedAt` | integer | 最近授权成功毫秒时间戳。 |
| `stores[].lastVerifiedAt` | integer | 最近刷新/校验成功毫秒时间戳。 |

### 响应码规则

- 基本规则参考 `公共规则` -> `响应码基本规则`。

#### 业务规则

- 下游调用仅应选用 `status="ACTIVE"` 的店铺；`REAUTH_REQUIRED` 需重新授权。

### curl 示例

```bash
curl -H 'REQUEST_MODE: skill' -sS -X POST "${LINKFOX_TOOL_GATEWAY:-https://tool-gateway.linkfox.com}/ebay/authorizedStores" \
  -H "Authorization: ${LINKFOX_AGENT_API_KEY:-$LINKFOXAGENT_API_KEY}" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json" \
  -H "User-Agent: LinkFox-Skill/2.0" \
  -H "SESSION_ID: ${SESSION_ID:-}" \
  -H "MESSAGE_ID: ${MESSAGE_ID:-}" \
  -H "MODE_ID: ${MODE_ID:-}" \
  -H "APP_NAME: ${APP_NAME:-}" \
  -d '{}'
```

## 接口：同步卖家资料（syncSellerProfile）

> 官方：[getUser (Commerce Identity API)](https://developer.ebay.com/api-docs/commerce/identity/resources/user/methods/getUser)

### 调用规范

- 基本规则参考 `公共规则` -> `调用规范`
- **请求地址**：`${LINKFOX_TOOL_GATEWAY}/ebay/syncSellerProfile`

### 请求参数

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `ebayUserId` | string | 是 | 已授权的 eBay 卖家用户标识，最长 255 字符。 |

### 响应结构

返回单条 `StoreVo`（字段同 `authorizedStores` 中的 `stores[]`），包含最新同步的 `username`、`accountType` 与 `registrationMarketplaceId`。

### 响应码规则

- 基本规则参考 `公共规则` -> `响应码基本规则`。

#### 业务规则

- 后端调用上游 `GET commerce/identity/v1/user/` 刷新并落库；授权需包含 `api_scope/commerce.identity.readonly`。

### curl 示例

```bash
curl -H 'REQUEST_MODE: skill' -sS -X POST "${LINKFOX_TOOL_GATEWAY:-https://tool-gateway.linkfox.com}/ebay/syncSellerProfile" \
  -H "Authorization: ${LINKFOX_AGENT_API_KEY:-$LINKFOXAGENT_API_KEY}" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json" \
  -H "User-Agent: LinkFox-Skill/2.0" \
  -H "SESSION_ID: ${SESSION_ID:-}" \
  -H "MESSAGE_ID: ${MESSAGE_ID:-}" \
  -H "MODE_ID: ${MODE_ID:-}" \
  -H "APP_NAME: ${APP_NAME:-}" \
  -d '{"ebayUserId":"<实际ebayUserId>"}'
```

## 接口：校验刷新授权（refreshToken）

### 调用规范

- 基本规则参考 `公共规则` -> `调用规范`
- **请求地址**：`${LINKFOX_TOOL_GATEWAY}/ebay/refreshToken`

### 请求参数

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `ebayUserId` | string | 是 | 已授权的 eBay 卖家用户标识，最长 255 字符。 |

### 响应结构

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `ebayUserId` | string | eBay 卖家用户标识。 |
| `status` | string | `ACTIVE`（有效）或 `REAUTH_REQUIRED`（需重新授权）。 |
| `existing` | boolean | 是否沿用原代理令牌（`true`）。 |
| `verifiedAt` | integer | 校验毫秒时间戳。 |

### 响应码规则

- 基本规则参考 `公共规则` -> `响应码基本规则`。

#### 业务规则

- 上游返回 `REAUTH_REQUIRED` 时，服务端自动将本地授权状态更新为 `REAUTH_REQUIRED`，调用方应引导重新走 `authorizeUrl`。

### curl 示例

```bash
curl -H 'REQUEST_MODE: skill' -sS -X POST "${LINKFOX_TOOL_GATEWAY:-https://tool-gateway.linkfox.com}/ebay/refreshToken" \
  -H "Authorization: ${LINKFOX_AGENT_API_KEY:-$LINKFOXAGENT_API_KEY}" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json" \
  -H "User-Agent: LinkFox-Skill/2.0" \
  -H "SESSION_ID: ${SESSION_ID:-}" \
  -H "MESSAGE_ID: ${MESSAGE_ID:-}" \
  -H "MODE_ID: ${MODE_ID:-}" \
  -H "APP_NAME: ${APP_NAME:-}" \
  -d '{"ebayUserId":"<实际ebayUserId>"}'
```

## 接口：本地解除绑定（cancelAuthorization）

### 调用规范

- 基本规则参考 `公共规则` -> `调用规范`
- **请求地址**：`${LINKFOX_TOOL_GATEWAY}/ebay/cancelAuthorization`

### 请求参数

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `ebayUserId` | string | 是 | 待解除本地绑定的 eBay 卖家用户标识。 |

### 响应结构

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `ebayUserId` | string | eBay 卖家用户标识。 |
| `removedBindings` | integer | 删除的当前用户绑定行数。 |
| `localOnly` | boolean | 固定 `true`，表示未撤销紫鸟上游代理令牌。 |

### 响应码规则

- 基本规则参考 `公共规则` -> `响应码基本规则`。

#### 业务规则

- 仅解除当前 LinkFox 用户的绑定，不影响紫鸟上游代理令牌或同团队其他用户的绑定。

### curl 示例

```bash
curl -H 'REQUEST_MODE: skill' -sS -X POST "${LINKFOX_TOOL_GATEWAY:-https://tool-gateway.linkfox.com}/ebay/cancelAuthorization" \
  -H "Authorization: ${LINKFOX_AGENT_API_KEY:-$LINKFOXAGENT_API_KEY}" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json" \
  -H "User-Agent: LinkFox-Skill/2.0" \
  -H "SESSION_ID: ${SESSION_ID:-}" \
  -H "MESSAGE_ID: ${MESSAGE_ID:-}" \
  -H "MODE_ID: ${MODE_ID:-}" \
  -H "APP_NAME: ${APP_NAME:-}" \
  -d '{"ebayUserId":"<实际ebayUserId>"}'
```

## 接口：撤销上游授权（revoke）

### 调用规范

- 基本规则参考 `公共规则` -> `调用规范`
- **请求地址**：`${LINKFOX_TOOL_GATEWAY}/ebay/revoke`

### 请求参数

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `ebayUserId` | string | 是 | 待撤销上游授权的 eBay 卖家用户标识。 |

### 响应结构

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `ebayUserId` | string | eBay 卖家用户标识。 |
| `revoked` | boolean | 紫鸟上游代理令牌是否已撤销。 |

### 响应码规则

- 基本规则参考 `公共规则` -> `响应码基本规则`。

#### 业务规则

- 撤销后该授权在紫鸟侧各渠道的代理令牌均立即失效，本地状态置为 `REVOKED`；不可自动重试。

### curl 示例

```bash
curl -H 'REQUEST_MODE: skill' -sS -X POST "${LINKFOX_TOOL_GATEWAY:-https://tool-gateway.linkfox.com}/ebay/revoke" \
  -H "Authorization: ${LINKFOX_AGENT_API_KEY:-$LINKFOXAGENT_API_KEY}" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json" \
  -H "User-Agent: LinkFox-Skill/2.0" \
  -H "SESSION_ID: ${SESSION_ID:-}" \
  -H "MESSAGE_ID: ${MESSAGE_ID:-}" \
  -H "MODE_ID: ${MODE_ID:-}" \
  -H "APP_NAME: ${APP_NAME:-}" \
  -d '{"ebayUserId":"<实际ebayUserId>"}'
```

## 接口：账户政策与店铺配置代理（developerProxy）

> 官方：[Sell Account API](https://developer.ebay.com/api-docs/sell/account/overview.html)、[Sell Stores API](https://developer.ebay.com/api-docs/sell/stores/overview.html)、[Commerce Notification API](https://developer.ebay.com/api-docs/commerce/notification/overview.html)

### 调用规范

- 基本规则参考 `公共规则` -> `调用规范`
- **请求地址**：`${LINKFOX_TOOL_GATEWAY}/ebay/developerProxy`

### 请求参数

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `ebayUserId` | string | 是 | 已授权的 eBay 卖家用户标识，最长 255 字符。 |
| `method` | string | 是 | 上游 HTTP 方法：`GET` / `POST` / `PUT` / `PATCH` / `DELETE`。 |
| `path` | string | 是 | eBay REST 相对路径（不含域名与查询串），本技能范围：`sell/account/*`、`sell/stores/*`、`commerce/identity/*`、`commerce/notification/*`。 |
| `query` | map\<string, array\<string\>\> | 否 | 查询参数；网关要求值为字符串数组（脚本支持自动将标量转为单元素数组）。 |
| `marketplaceId` | string | 否 | 站点标识 `X-EBAY-C-MARKETPLACE-ID`（如 `EBAY_US`、`EBAY_GB`、`EBAY_DE`）。 |
| `acceptLanguage` | string | 否 | 响应语言 `Accept-Language`，与 `marketplaceId` 同传时须匹配该站点（如 `EBAY_DE` 对应 `de-DE`）。 |
| `contentLanguage` | string | 否 | 写入语言 `Content-Language`，规则同 `acceptLanguage`。 |
| `headers` | map\<string, string\> | 否 | 仅允许白名单头：`Accept`、`If-Match`、`X-EBAY-C-ENDUSERCTX`、`X-EBAY-C-MARKETPLACE-ID`、`X-EBAY-C-CURRENCY`、`Accept-Language`、`Content-Language`。 |
| `body` | string | 否 | JSON 请求体字符串（`GET` 不允许传 `body`）。 |

### 响应结构

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `contentType` | string | 上游响应 MIME 类型。 |
| `body` | string | 上游响应正文；`base64Encoded=true` 时为 Base64。 |
| `base64Encoded` | boolean | 正文是否为 Base64 编码。 |
| `retryAfter` | string | 上游 `Retry-After` 响应头（如有）。 |
| `location` | string | 上游 `Location` 响应头（如有）。 |
| `etag` | string | 上游 `ETag` 响应头（如有）。 |

### 响应码规则

- 基本规则参考 `公共规则` -> `响应码基本规则`。

#### 业务规则

- 上游非 2xx 状态会由后端转换为对应错误码（如 `errcode=400`/`401`/`403`/`404`/`429`）与 `errmsg` 返回。
- 查询业务政策（`fulfillment_policy` / `payment_policy` / `return_policy`）时，若卖家未开通 Business Policies，eBay 会返回业务错误提示，属真实上游状态，应如实向用户说明。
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
  -d '{"ebayUserId":"<实际ebayUserId>","method":"GET","path":"sell/account/v1/privilege"}'
```

---

## Feedback

> 该接口与上方工具接口不同，**请勿混用两个基础地址**。

- **POST** `https://skill-api.linkfox.com/api/v1/public/feedback`
- **请求内容类型**：`Content-Type: application/json`

```json
{
  "skillName": "linkfox-ebay-store-auth",
  "sentiment": "<可选项: POSITIVE / NEUTRAL / NEGATIVE>",
  "category": "<可选项: BUG / COMPLAINT / SUGGESTION / OTHER>",
  "content": "<反馈内容>"
}
```
