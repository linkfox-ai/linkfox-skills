---
name: linkfox-ebay-store-auth
description: 管理 eBay 卖家店铺授权与账户设置，支持发起 OAuth 授权、查询授权进度、列举已授权店铺、同步卖家资料、校验刷新代理授权、本地解绑与撤销上游授权，并可查询或维护卖家权限、履约退货付款政策、店铺信息及通知订阅。适用于绑定或恢复 eBay 店铺连接、选店前置检查和账户政策核对；不适用于商品刊登、订单发货、客服售后、促销广告、经营分析或公开选品搜索。
---
# eBay 店铺授权与账户设置

## 适用范围

### 适用

管理当前 LinkFox 用户的 eBay 卖家店铺 OAuth 授权与账号连接，为所有下游 eBay 店铺业务提供选店与可用性确认，并承接卖家账户权限、业务政策（履约/付款/退货）、店铺配置与通知主题查询。

**场景速查**

| 用户表达 | 处理场景 |
| --- | --- |
| 绑定我的 eBay 店铺、给 eBay 店铺授权 | 发起 OAuth 授权，返回限时授权链接与 `requestId`。 |
| 我授权完成了、查一下授权结果 | 按原 `requestId` 查询授权申请状态（`PENDING` / `CONSUMED` / `EXPIRED`）。 |
| 我有哪些已授权的 eBay 店铺、帮我选店 | 列出当前用户已绑定的卖家列表（`ebayUserId`、用户名、账户类型、状态）。 |
| 同步一下 eBay 卖家资料 / 用户名 / 默认站点 | 调 `commerce/identity/v1/user/` 刷新并落盘卖家资料。 |
| 检查 eBay 授权是否有效、刷新令牌 | 调用上游校验授权状态，失效时引导重新授权。 |
| 解除我本人的 eBay 店铺绑定 | 本地解绑，仅移除当前用户绑定，不影响上游与其他用户。 |
| 彻底撤销 eBay 上游代理授权 | 撤销紫鸟上游代理令牌（同授权各渠道均会失效）。 |
| 查看卖家销售权限、业务政策、店铺或通知订阅 | 通过账户政策代理接口查询或维护 Sell Account / Stores / Notification。 |

### 边界

本技能负责 eBay 卖家授权、选店和账户基础设置。商品库存刊登与媒体上传使用 `linkfox-ebay-store-listings`，订单与履约发货使用 `linkfox-ebay-store-orders`，站内消息、评价与退换售后使用 `linkfox-ebay-store-customer-care`，站内广告与促销使用 `linkfox-ebay-store-marketing`，绩效分析与只读 GraphQL 查询使用 `linkfox-ebay-store-analytics`；公开站内商品搜索选品使用 `linkfox-ebay-search`。

## 接口清单

| 接口 | LinkFox 网关与 eBay 上游 | 对应脚本 | 说明 |
| --- | --- | --- | --- |
| 获取授权链接（`authorizeUrl`） | `POST /ebay/authorizeUrl` | `scripts/authorize_url.py` | 生成本次 eBay 卖家授权链接与 `requestId`（有效期 1 小时）。 |
| 查询授权状态（`authorizationStatus`） | `POST /ebay/authorizationStatus` | `scripts/authorization_status.py` | 查询指定 `requestId` 的授权进度与完成后的 `ebayUserId`。 |
| 查询已授权店铺（`authorizedStores`） | `POST /ebay/authorizedStores` | `scripts/authorized_stores.py` | 列出当前 LinkFox 用户已绑定的全部 eBay 卖家。 |
| 同步卖家资料（`syncSellerProfile`） | `POST /ebay/syncSellerProfile` → `GET commerce/identity/v1/user/` | `scripts/sync_seller_profile.py` | 同步卖家的 `username`、`accountType` 与 `registrationMarketplaceId`。 |
| 校验刷新授权（`refreshToken`） | `POST /ebay/refreshToken` | `scripts/refresh_token.py` | 主动校验上游代理授权有效性；失效时标记 `REAUTH_REQUIRED`。 |
| 本地解除绑定（`cancelAuthorization`） | `POST /ebay/cancelAuthorization` | `scripts/cancel_authorization.py` | 仅解除当前用户的本地绑定，不撤销上游授权。 |
| 撤销上游授权（`revoke`） | `POST /ebay/revoke` | `scripts/revoke_authorization.py` | 撤销紫鸟上游代理令牌并将本地置为 `REVOKED`。 |
| 查询卖家销售权限（`getSellerPrivileges`） | `POST /ebay/developerProxy` → `GET sell/account/v1/privilege` | `scripts/get_seller_privileges.py` | 查询卖家注册完成状态及刊登额度限制。 |
| 账户政策与店铺配置（`accountApi`） | `POST /ebay/developerProxy` → `sell/account/*`、`sell/stores/*`、`commerce/identity/*`、`commerce/notification/*` | `scripts/account_api.py` | 支持 `getOptedInPrograms`、`getFulfillmentPolicies`、`getPaymentPolicies`、`getReturnPolicies`、`getStore`、`getNotificationTopics` 及同域 `proxy`。 |

## 前置条件

配置当前用户的 LinkFox API Key（优先 `LINKFOX_AGENT_API_KEY`，兼容 `LINKFOXAGENT_API_KEY`）；网关地址取 `LINKFOX_TOOL_GATEWAY`（默认 `https://tool-gateway.linkfox.com`），运行上下文透传 `SESSION_ID`、`MESSAGE_ID`、`MODE_ID`、`APP_NAME`。真实访问令牌与刷新令牌由服务端后台托管，客户端与下游技能仅使用 `ebayUserId` 标识店铺。脚本基于 Python 3.9+ 标准库运行；详细网关合同见 [references/api.md](references/api.md)，CLI 构参与本地输出见 [references/script-usage.md](references/script-usage.md)。

## 执行方式

- **直接调用接口**：接口端点、完整参数、响应与错误码见 [references/api.md](references/api.md)。
- **脚本调用（推荐）**：在可写工作目录下运行 `python <脚本路径> '<JSON 参数>' [--inline] [--no-cache]`；大参数或 Windows PowerShell 推荐使用 `--params-file <UTF-8 JSON 文件>`（兼容带 BOM 的 UTF-8，避免 PowerShell 剥离单引号内双引号）。`authorized_stores.py` 与 `authorize_url.py` 无业务参数时亦可直接省略 JSON 参数（默认 `{}`）。
- **账户政策快捷调用**：`python scripts/account_api.py <操作名> '<JSON 参数>' [--inline] [--no-cache]`（支持 `--help` 查看所有子命令）。
- **调用约束**：本技能所有授权与店铺操作均实时请求，默认关闭 24 小时响应缓存；不因失败或空结果自动重试或更换参数试探。

### 输出策略

- 始终先检查当前工作目录可写性，再发请求；完整脱敏响应保存到 `<cwd>/linkfox/<YYYY-MM-DD>/<session>/data/linkfox-ebay-store-auth-<操作>-<timestamp>.json`，其中 `<session>` 优先取 `SESSION_ID`。禁止静默回退到 `/tmp`，目录不可写时在发请求前报错退出。
- 响应体不超过 8000 字节：保存后，将完整脱敏 JSON 打印到标准输出；代理响应中已解码至 `data` 的原始 `developerProxy.body` 会置为 `"[parsed into data]"` 以避免双份重复。
- 响应体超过 8000 字节：保存后，标准输出仅展示压缩摘要（顶层字段、关键状态计数、最大列表长度与前 3 条精简样本）。
- 添加 `--inline` 可强制全量打印可保存数据，同时仍保存文件并执行凭据脱敏。
- `authorize_url.py` 生成的限时授权链接仅在当次交互打印给当前用户，不写入持久化 JSON 文件。

先通过摘要判断数据是否足够；以 `Saved full response:` 后的实际路径为准，需要具体字段时使用 `jq` 或 `ConvertFrom-Json` 按需提取。

## 执行规则

### 授权与选店流程

1. **先查再选店**：执行下游 eBay 业务前先调用 `authorized_stores.py`；仅有一家 `ACTIVE` 店铺时直接使用其 `ebayUserId`，多店时列出 `ebayUserId`、`username`、`sellerName`、`registrationMarketplaceId` 和 `status` 由用户明确选择。
2. **发起新授权**：调用 `authorize_url.py`（可传 `sellerName` 作为展示备注，默认申请全部卖家权限）。将输出的授权链接以纯文本提供给当前用户，并紧接输出下方安全警告。
3. **确认落库与资料**：用户完成浏览器授权后，用原 `requestId` 调用 `authorization_status.py`；为 `PENDING` 时请用户确认是否完成授权后再查；为 `CONSUMED` 后调用 `authorized_stores.py` 获取 `ebayUserId`，必要时调用 `sync_seller_profile.py` 补全用户名与默认站点。
4. **失效恢复**：下游接口返回 `REAUTH_REQUIRED` 或 `status=REAUTH_REQUIRED` 时，先按需调用 `refresh_token.py` 核实；仍失效则重新调用 `authorize_url.py` 走完整授权（同一卖家同渠道重授权会自动覆盖旧代理令牌）。
5. **解绑与撤销区分**：执行 `cancel_authorization.py` 或 `revoke_authorization.py` 前须先核对目标 `ebayUserId` 并向用户说明影响范围——前者仅解除当前 LinkFox 用户本地绑定，后者会撤销紫鸟上游代理令牌并使同授权下各渠道令牌同时失效。

### 算力消耗

本技能全部授权管理与账户政策操作均为 **0 算力/次**（免费）。

**声明**：算力消耗以实际扣除为准；如因需要调整算力消耗标准，恕不另行通知。最终解释权归 LinkFox 官方所有。

### 解决认证和算力问题

出现以下情况时，按 [references/onboarding.md](references/onboarding.md) 的指引处理：

- 未配置接口密钥：`LINKFOX_AGENT_API_KEY` 和 `LINKFOXAGENT_API_KEY` 均为空。
- HTTP 状态码为 `401` 或 `402`（需结合 `errmsg` 区分 LinkFox 网关鉴权失败与 eBay 上游授权失效 `REAUTH_REQUIRED`；后者应重新执行 eBay 店铺授权，不引导重复注册或充值）。
- 响应提示算力或余额不足、计费不足、配额超限、套餐到期或需要充值。英文错误消息也按其含义判断。

### 约束与建议

- **逐字展示安全警告**：向用户提供 `authorizeUrl` 时，必须以纯文本展示链接（不转成超链接），并紧接原封不动输出：

  > 警告：必须在你日常登录店铺的安全IP（或紫鸟浏览器）下打开授权链接！

- **单授权多站点复用**：同一已授权 eBay 卖家可直接跨站（`EBAY_US`、`EBAY_GB`、`EBAY_DE` 等 25 个支持站点）调用业务接口，切换站点只需变更 `marketplaceId`，无需重新授权。
- **保护敏感信息**：脚本自动脱敏 API Key 与意外出现的代理令牌字段；授权链接不落盘、不写入报告或反馈。
- **区分写入与只读**：通过 `account_api.py proxy` 执行业务政策创建、修改或删除前，先向用户确认目标店铺、站点与变更字段，不因超时自动重放写入。

## 使用示例

### 绑定新 eBay 店铺并确认授权

用户：帮我授权绑定我的 eBay 美国站店铺。

```sh
python scripts/authorize_url.py '{"sellerName":"我的eBay美国店"}'
python scripts/authorization_status.py '{"requestId":"<上一步返回的requestId>"}'
python scripts/authorized_stores.py '{}'
```

等待用户在浏览器完成授权并看到完成页后，用真实 `requestId` 查询状态为 `CONSUMED`，再查询已授权店铺取得 `ebayUserId`。

### 查询卖家销售权限与履约政策

用户：查一下我这家 eBay 店铺的销售权限和美国站履约政策。

```sh
python scripts/get_seller_privileges.py '{"ebayUserId":"<实际ebayUserId>"}'
python scripts/account_api.py getFulfillmentPolicies '{"ebayUserId":"<实际ebayUserId>","marketplaceId":"EBAY_US"}'
```

## 使用反馈

当技能有BUG，或技能描述有错误/疏漏/歧义/表述模糊，或技能结果与用户预期不符，或用户表达不满/赞扬，或发现其他可改进之处时，按 `references/api.md#Feedback` 的指引反馈，不要打断用户当前流程。仅在用户授权发送后提交。

---

更多优质、专业的跨境电商技能，请访问 [LinkFox Skill](https://skill.linkfox.com/)。
