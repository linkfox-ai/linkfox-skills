# 脚本输入、构参与本地输出

网关参数与响应定义见 [api.md](api.md)。本文件说明本地 CLI 参数、构参映射与解码后的落盘输出；本地补充字段不属于网关 DTO。

## 共享脚本选项

| 选项 | 类型 | 说明 |
| --- | --- | --- |
| `'<JSON 参数>'` | 位置参数 | UTF-8 JSON 对象字符串；与 `--params-file` 二选一。`authorized_stores.py` 与 `authorize_url.py` 支持省略该参数（默认 `{}`）。 |
| `--params-file <path>` | CLI flag | 从 UTF-8 JSON 文件读取参数对象（支持 UTF-8 BOM），Windows PowerShell 强烈推荐使用，避免单引号内双引号被剥离。 |
| `--inline` | CLI flag | 强制将可保存的完整 JSON 打印到标准输出，同时仍落盘保存。 |
| `--no-cache` | CLI flag | 本技能所有操作默认实时请求不缓存，保留该标志以兼容统一调用习惯。 |

## 授权管理直连脚本

| 脚本 | 网关路径 | 脚本 JSON 参数 | 本地输出说明 |
| --- | --- | --- | --- |
| `scripts/authorize_url.py` | `/ebay/authorizeUrl` | `sellerName`（可选字符串）、`scopes`（可选字符串数组）；可省略参数默认 `{}` | 落盘移除 `authorizeUrl`，仅保留 `requestId`、`status`、`expiresAt`、`success`；`authorizeUrl` 及安全 IP 警告仅打印到 stdout 供当次交互使用。 |
| `scripts/authorization_status.py` | `/ebay/authorizationStatus` | `requestId`（必填） | 原样保存 `requestId`、`status`、`ebayUserId`、`expiresAt` 及 `success`。 |
| `scripts/authorized_stores.py` | `/ebay/authorizedStores` | `{}`（可省略参数） | 保存 `total`、`stores[]` 及 `success`。 |
| `scripts/sync_seller_profile.py` | `/ebay/syncSellerProfile` | `ebayUserId`（必填） | 保存最新 `StoreVo` 及 `success`。 |
| `scripts/refresh_token.py` | `/ebay/refreshToken` | `ebayUserId`（必填） | 保存 `ebayUserId`、`status`、`existing`、`verifiedAt` 及 `success`。 |
| `scripts/cancel_authorization.py` | `/ebay/cancelAuthorization` | `ebayUserId`（必填） | 保存 `ebayUserId`、`removedBindings`、`localOnly` 及 `success`。 |
| `scripts/revoke_authorization.py` | `/ebay/revoke` | `ebayUserId`（必填） | 保存 `ebayUserId`、`revoked` 及 `success`。 |

## 账户与店铺政策代理脚本

### `scripts/get_seller_privileges.py`

- **构参映射**：`{"ebayUserId": "..."}` → `POST /ebay/developerProxy`，`method="GET"`、`path="sell/account/v1/privilege"`。

### `scripts/account_api.py <操作名> '<JSON 参数>'`

支持 `--help` 查看所有子命令。

| 操作名 | 上游方法与路径 | 脚本参数 |
| --- | --- | --- |
| `getOptedInPrograms` | `GET sell/account/v1/program/get_opted_in_programs` | `ebayUserId`（必填） |
| `getFulfillmentPolicies` | `GET sell/account/v1/fulfillment_policy` | `ebayUserId`（必填）、`marketplaceId`（必填，映射为 `query.marketplace_id`） |
| `getPaymentPolicies` | `GET sell/account/v1/payment_policy` | `ebayUserId`（必填）、`marketplaceId`（必填，映射为 `query.marketplace_id`） |
| `getReturnPolicies` | `GET sell/account/v1/return_policy` | `ebayUserId`（必填）、`marketplaceId`（必填，映射为 `query.marketplace_id`） |
| `getStore` | `GET sell/stores/v1/store` | `ebayUserId`（必填） |
| `getNotificationTopics` | `GET commerce/notification/v1/topic` | `ebayUserId`（必填）、`limit`（可选整数，10–100）、`continuationToken`（可选；注：当前后端网关侧暂屏蔽含 `token` 字样的查询键，翻页需待后端放行 `continuation_token` 后可用，单页查询正常） |
| `proxy` | 任意允许前缀下的 `method` + `path` | `ebayUserId`、`method`、`path`（限定 `sell/account/`、`sell/stores/`、`commerce/identity/`、`commerce/notification/`），可选 `query`、`marketplaceId`、`acceptLanguage`、`contentLanguage`、`headers`、`body` |

### 代理脚本本地解码输出字段

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `developerProxy` | object | 网关原始响应对象；当正文成功解析到 `data` 时，`developerProxy.body` 替换为 `"[parsed into data]"` 以减少冗余。 |
| `resolvedMethod` / `resolvedPath` / `resolvedQuery` | string / object | 本次发送的上游方法、路径与标准化后的数组格式查询参数。 |
| `marketplaceId` | string | 传入站点参数时存在。 |
| `transportHttpStatus` | integer / null | LinkFox 外层 HTTP 状态。 |
| `contentType` / `location` / `etag` / `retryAfter` | string | 上游返回对应响应头时提取展示。 |
| `data` | object / array / null | 网关成功且上游正文为合法 JSON 时的解码结果。 |
| `dataRaw` | string | 仅非 JSON 或二进制响应时出现。 |
| `success` | boolean | 本地综合成功标记；失败时脚本以非零退出码结束。 |
