# TikTok 广告投放与资产管理接口说明

## 通用调用规范

调用 LinkFox HTTP 接口时，在请求头中携带 `REQUEST_MODE: skill`。

## 公共规则

### 调用规范

- **请求基础地址**：`LINKFOX_TOOL_GATEWAY`，默认 `https://tool-gateway.linkfox.com`。
- **请求方式**：LinkFox 外层 POST JSON，普通请求超时 150s。TikTok 上游方法和路径由固定操作目录决定，不能从外层 POST 推断读写性质。
- **请求头**（直接调用或编写批量脚本时，必须完整携带以下全部请求头；对应环境变量未设置时传空字符串 `""`）
  - `REQUEST_MODE: skill`
  - `Content-Type: application/json`
  - `User-Agent: LinkFox-Skill/2.0`
  - `Authorization: <api_key>`（`<api_key>` 从环境变量 `LINKFOX_AGENT_API_KEY` 或 `LINKFOXAGENT_API_KEY` 读取，未配置则按 `SKILL.md` 的 **## 解决认证和算力问题** 处理）
  - `SESSION_ID: <env SESSION_ID>`（从环境变量 `SESSION_ID` 透传，未设置传 `""`）
  - `MESSAGE_ID: <env MESSAGE_ID>`（从环境变量 `MESSAGE_ID` 透传，未设置传 `""`）
  - `MODE_ID: <env MODE_ID>`（从环境变量 `MODE_ID` 透传，未设置传 `""`）
  - `APP_NAME: <env APP_NAME>`（从环境变量 `APP_NAME` 透传，未设置传 `""`）
- 透传 `SESSION_ID`、`MESSAGE_ID`、`MODE_ID`、`APP_NAME`，缺省为空串。脚本只向 LinkFox 网关提交业务请求，不直接调用紫鸟或 TikTok，也不接收上游授权令牌。
- 授权连接及可用广告账户由 `linkfox-tiktok-ads-auth` 提供。`connectionId` 属于当前调用者；`advertiser_id`、`advertiser_ids` 使用原始字符串 ID，并满足该连接的账户归属约束。

### 响应码基本规则

- **网关正常响应**：HTTP 为 `200`–`299`，且 `errcode` 不存在、为 `null`、为空字符串（含纯空白）或为 `200`–`299`（数字或数字字符串）。`0` 和 `false` 不视为空。
- **未正常响应**：HTTP 非 `200`–`299`，或非空 `errcode` 不属于 `200`–`299`。根据 `errmsg` 判断原因；HTTP 200 不代表 TikTok 业务成功。
- **认证或用量错误**：网关 HTTP `401` / `402` 按 [onboarding.md](onboarding.md) 处理。业务对象中的上游 `httpStatus=401`、`PROXY_CREDENTIAL_REJECTED` 等按广告授权或代理问题处理，不等同 LinkFox Key 错误。
- **业务成功**：继续检查业务对象 `status`。`SUCCEEDED` 表示该次上游请求成功；最终投放、审核、异步任务等结果仍依接口含义判断。合法空列表可以成功。

### 网关错误响应

| 字段 | 类型 | 说明 |
|---|---|---|
| errcode | integer | 网关错误码，可能出现在 HTTP 200 响应中。 |
| errmsg | string | 网关错误说明，按实际返回判断。 |

`transportHttpStatus`、输出路径及本地错误信息属于脚本产物，不是网关 DTO。普通业务对象的 `httpStatus` 则是后端记录的上游 HTTP 状态，二者分别判断。

## 业务操作目录

本包包含 408 个非报表操作，固定 ID、官方路径、方法、读写标记和权限线索以 [operations.json](operations.json) 及下表为准。每项索引链接对应官方单页；目录中的未知条件不是默认许可。

| 分组 | 操作数 | 接口参考 |
|---|---:|---|
| campaigns | 109 | [投放、Smart+ 和 GMV Max](apis/campaigns.md) |
| audiences | 69 | [受众与定向](apis/audiences.md) |
| businessCenter | 77 | [商务中心、成员和财务](apis/businessCenter.md) |
| commerce | 48 | [商品库、店铺和橱窗](apis/commerce.md) |
| creative | 43 | [素材与创意](apis/creative.md) |
| engagement | 32 | [评论与线索](apis/engagement.md) |
| events | 30 | [事件与转化](apis/events.md) |

完整后端另有 16 项 reporting 操作，交给 `linkfox-tiktok-ads-report`；不要在本技能以任意路径或版本绕过操作边界。

## 接口：执行官方广告业务操作（operations）

### 调用规范

- 基本规则参考“公共规则 → 调用规范”。
- **请求地址**：`${LINKFOX_TOOL_GATEWAY}/tiktokAds/operations`。
- **上游方法与路径**：从 `operation` 对应目录项取得。调用方不提交 `method`、`path`、`proxyUrl` 或 `Access-Token`。

### 请求参数

| 参数 | 类型 | 必填 | 说明 |
|---|---|---|---|
| connectionId | string | 是 | 当前用户的授权连接 UUID，最长 36 字符。来自授权技能实际返回。 |
| operation | string | 是 | 本包登记的固定操作 ID，最长 128 字符，例如 `v1_3.campaign.get`。版本是 ID 的一部分。 |
| params | object | 否 | TikTok 官方参数对象。保持字段名、对象、数组、字符串 ID 和枚举；省略时为空对象，各操作必填条件仍适用。JSON 最大 1 MiB，嵌套深度最多 20。 |
| requestId | string | 写操作必填 | 客户端生成的真实 UUID，最长 36 字符。同一提交保持原值；不得用时间戳、业务对象 ID 或固定示例代替。 |
| files | object[] | 条件必填 | 仅已开放的 multipart 操作使用，字段见下表。传输类型与具体字段由目录约束；JSON 上传模式按该接口 `upload_type` 条件处理。 |

文件对象字段：

| 字段 | 类型 | 必填 | 说明 |
|---|---|---|---|
| field | string | 是 | 目录声明的文件字段名，不能重复；数量不超过该操作登记的文件字段数量。 |
| filename | string | 是 | 文件名，最长 160 字符，使用字母、数字、中文、点、下划线、空格或连字符。 |
| contentType | string | 是 | 文件媒体类型，例如接口允许的 `image/png`，不能据此绕过真实文件要求。 |
| contentBase64 | string | 是 | 非空文件内容的 Base64；全部解码文件合计不超过 8 MiB。 |

广告系列、广告组和广告三个列表操作必须在 `params` 提供非空字符串 `advertiser_id`。其他接口必填字段、条件和分页约束按相应官方单页；这里不将共享校验冒充全部 408 项的完整 schema。

普通推广系列更新（`v1_3.campaign.update`）必填 `params.advertiser_id` 与 `params.campaign_id`，均用原始十进制数字字符串。仅调金额时在同一对象中提供数值 `budget`，按实际广告账户币种的主单位填写。推广系列类型与预算更新操作的关系见[推广系列预算更新](apis/campaigns.md#推广系列预算更新)。

不得通过 `params` 传入上游访问令牌、应用秘密、回调地址、代理地址或 Authorization。TIP SDK 专用令牌等特殊合同仍受后端专项限制；本包不开放接收此类秘密的捷径。

### 响应结构

网关正常时返回以下业务对象；外层包装以实际响应为准。表中可选字段可能被省略，不用空值自行补成成功。

| 字段 | 类型 | 说明 |
|---|---|---|
| status | string | 执行状态，见下文。 |
| clientRequestId | string | 写操作的客户端 UUID，读取时可缺省。不是 TikTok 的 `request_id`。 |
| httpStatus | integer / null | 记录的上游 HTTP 状态；未取得响应时为空。 |
| upstreamCode | string | TikTok 业务码，成功通常为字符串 `0`；代理拒绝或文件响应时可能缺省。 |
| upstreamRequestId | string | 上游 `request_id`，可能缺省。缺省不能凭空生成。 |
| data | object / array / scalar | 成功响应的 TikTok `data`，结构随操作变化。不是所有操作都返回 `list`。 |
| taskId | string | 部分任务操作返回的任务标识，可能缺省；仅有 ID 不表示任务完成。 |
| httpFile | boolean | 文件响应时可能为 `true`，须按实际传输结果读取。 |
| replayed | boolean | 同一写请求读取已有记录时可为 `true`；表示回执重用，不表示重新向上游执行。 |
| dataUnavailable | boolean | 历史回执的数据不可恢复时可为 `true`，原执行状态仍有效。 |

### 响应码规则

- 基本规则参考“公共规则 → 响应码基本规则”。

#### 业务规则

| status / 错误 | 处理方式 |
|---|---|
| SUCCEEDED | 上游请求成功；按该接口的 `data` 和业务对象状态解释结果。 |
| FILE_RECEIVED | 后端收到文件响应；检查实际文件数据，不描述为 TikTok JSON 业务码成功。 |
| PENDING / UNKNOWN | 写入尚未确定，使用原连接与 `requestId` 查询回执，并核对实际对象；不自动重放。 |
| PROXY_CREDENTIAL_REJECTED | 代理凭证被拒绝，检查原授权连接及有效期，不请求用户发送令牌。 |
| PROXY_FORBIDDEN / UPSTREAM_FORBIDDEN | 分别核实代理白名单或上游应用、角色、资源权限。 |
| RATE_LIMITED | 停止该项，按实际限流信息与用户任务决定后续，不自行全量并发探测。 |
| UPSTREAM_UNAVAILABLE / REJECTED | 本次不算成功，保留脱敏诊断；写入不明时先查回执。 |
| 400 | 参数、UUID、文件或秘密字段不符合约束，修正实际问题。 |
| 403 | 当前用户连接、广告账户或其他资源访问被拒绝，不更换身份绕过。 |
| 409 | `requestId` 已用于不同请求，核对原请求，不能将冲突理解为允许重新执行。 |
| 503 | 操作尚未开放或缺少传输/权限/兼容性核验，不改目录、URL 或版本试探。 |

旧接口、非 JSON 传输、TIP SDK、订阅、Events track 和部分财务接口有专项开放条件。广告账户订阅注册还需要业务 Webhook 能力，不能只通过添加参数解决。原生参数与归属未完全核证的项目按分组索引及官方单页继续核实。

预览接口 `creative.ads_preview.create` 和 `smart_plus.ad.preview` 即便标为 `read`，也可生成有期限的预览链接；线索、成员与财务查询可返回敏感资料，不适合无目标地批量探测。

### curl 示例

将下方连接和账户占位值替换为授权流程实际返回的值后执行；示例不包含上游令牌。

```bash
curl -H 'REQUEST_MODE: skill' -sS -X POST "${LINKFOX_TOOL_GATEWAY:-https://tool-gateway.linkfox.com}/tiktokAds/operations" \
  -H "Authorization: ${LINKFOX_AGENT_API_KEY:-$LINKFOXAGENT_API_KEY}" \
  -H "Content-Type: application/json" \
  -H "User-Agent: LinkFox-Skill/2.0" \
  -H "SESSION_ID: ${SESSION_ID:-}" \
  -H "MESSAGE_ID: ${MESSAGE_ID:-}" \
  -H "MODE_ID: ${MODE_ID:-}" \
  -H "APP_NAME: ${APP_NAME:-}" \
  -d '{"connectionId":"<connectionId>","operation":"v1_3.campaign.get","params":{"advertiser_id":"<advertiserId>","page":1,"page_size":10}}'
```

## 接口：查询写操作回执（operationStatus）

### 调用规范

- 基本规则参考“公共规则 → 调用规范”。
- **请求地址**：`${LINKFOX_TOOL_GATEWAY}/tiktokAds/operationStatus`。
- 这是 LinkFox 本地执行记录查询，不会重发原 TikTok 操作，也不替代对上游对象最终状态的核实。

### 请求参数

| 参数 | 类型 | 必填 | 说明 |
|---|---|---|---|
| connectionId | string | 是 | 原操作使用的连接 UUID，最长 36 字符。 |
| requestId | string | 是 | 原写操作的客户端 UUID，最长 36 字符。不是 TikTok 上游请求 ID。 |

### 响应结构

| 字段 | 类型 | 说明 |
|---|---|---|
| status | string | 已记录执行状态，可能仍为 `PENDING` 或 `UNKNOWN`。 |
| clientRequestId | string | 原请求 ID。 |
| httpStatus | integer / null | 原记录的上游 HTTP 状态。 |
| upstreamCode / upstreamRequestId | string | 原记录的 TikTok 业务码与请求标识，可能缺省。 |
| replayed | boolean | 回执读取返回 `true`，不代表上游再次执行。 |
| data | object / array / scalar | 能恢复时返回已记录的成功结果；可能缺省。 |
| dataUnavailable | boolean | 无法恢复历史结果时可为 `true`。不要据此把原成功改判成未执行。 |
| taskId | string | 原结果存在时返回的任务 ID，可能缺省。 |

### 响应码规则

- 基本规则参考“公共规则 → 响应码基本规则”。

#### 业务规则

只能查询当前调用者与原连接、请求 ID 匹配的记录。`404` 表示未找到匹配记录，不能据此推断上游一定没有执行；若原请求曾超时，保留输入和 ID，先核对上游对象，再由用户决定下一步。已过期或撤销连接的原调用者仍可查询已记录回执。

### curl 示例

```bash
curl -H 'REQUEST_MODE: skill' -sS -X POST "${LINKFOX_TOOL_GATEWAY:-https://tool-gateway.linkfox.com}/tiktokAds/operationStatus" \
  -H "Authorization: ${LINKFOX_AGENT_API_KEY:-$LINKFOXAGENT_API_KEY}" \
  -H "Content-Type: application/json" \
  -H "User-Agent: LinkFox-Skill/2.0" \
  -H "SESSION_ID: ${SESSION_ID:-}" \
  -H "MESSAGE_ID: ${MESSAGE_ID:-}" \
  -H "MODE_ID: ${MODE_ID:-}" \
  -H "APP_NAME: ${APP_NAME:-}" \
  -d '{"connectionId":"<原connectionId>","requestId":"<原requestId>"}'
```

---

## Feedback

> 反馈服务与工具网关使用不同基础地址。仅在获准后发送脱敏摘要，不附带原始广告资料、个人数据、令牌或授权链接。

- **POST** `https://skill-api.linkfox.com/api/v1/public/feedback`
- **请求内容类型**：`Content-Type: application/json`

```json
{
  "skillName": "linkfox-tiktok-ads-manager",
  "sentiment": "<可选项 POSITIVE / NEUTRAL / NEGATIVE>",
  "category": "<可选项 BUG / COMPLAINT / SUGGESTION / OTHER>",
  "content": "<反馈内容>"
}
```
