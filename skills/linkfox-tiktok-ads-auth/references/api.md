# TikTok Ads 广告授权与连接管理 接口说明

## 通用调用规范

调用 LinkFox HTTP 接口时，在请求头中携带 `REQUEST_MODE: skill`。

## 公共规则

### 调用规范

- **请求基础地址**：`LINKFOX_TOOL_GATEWAY`，默认 `https://tool-gateway.linkfox.com`。
- **请求方式**：POST，JSON 对象；HTTP 超时 150s，不自动重试或跟随重定向。
- **请求头**（直接调用或编写批量脚本时，必须完整携带以下全部请求头；对应环境变量未设置时传空字符串 `""`）
  - `REQUEST_MODE: skill`
  - `Content-Type: application/json`
  - `Accept: application/json`
  - `User-Agent: LinkFox-Skill/2.0`
  - `Authorization: <api_key>`（从环境变量 `LINKFOX_AGENT_API_KEY` 或 `LINKFOXAGENT_API_KEY` 读取，直接传 Key，不额外添加 `Bearer`；未配置则按 `SKILL.md` 的 **## 解决认证和算力问题** 处理）
  - `SESSION_ID: <env SESSION_ID>`（从环境变量 `SESSION_ID` 透传，未设置传 `""`）
  - `MESSAGE_ID: <env MESSAGE_ID>`（从环境变量 `MESSAGE_ID` 透传，未设置传 `""`）
  - `MODE_ID: <env MODE_ID>`（从环境变量 `MODE_ID` 透传，未设置传 `""`）
  - `APP_NAME: <env APP_NAME>`（从环境变量 `APP_NAME` 透传，未设置传 `""`）
- **密钥来源**：优先 `LINKFOX_AGENT_API_KEY`，回退 `LINKFOXAGENT_API_KEY`；不在参数或命令行提供 Key。两者均未配置时参见 `onboarding.md`。
- **上下文头**：从同名环境变量透传 `SESSION_ID`、`MESSAGE_ID`、`MODE_ID`、`APP_NAME`。
- **身份范围**：后端按当前身份校验申请和连接归属；这些请求不传 `groupId`、用户编号、TikTok 令牌或回调证明。
- **只调用下列七个业务入口**：浏览器跳转与 OAuth 回调是后端流程，不调用 `/redirect` 或 `/callback`，也不把服务端 `/oauth/*` 作为技能工具。

### 响应码基本规则

- 先判断 HTTP `200`–`299`，再判断外层 `errcode`（兼容外层 `code`）为数字或字符串 `0`、`200`，且不存在非空 `error`。缺失成功码或未知格式不能当成业务成功。
- 生产响应可将业务字段直接放在根对象，也可放在 `result` / `data` 对象中；脚本在这些对象中寻找该接口的完整字段，不把数组或另一个接口的响应当作结果。
- 外层成功后，仍按各接口的 `status`、`advertiserStatus` 及必需字段判断。HTTP 200 可以承载业务失败；授权链接、等待授权、已授权和账户可用分别说明。
- 常见失败包括参数/连接状态/归属问题 `1001`，当前身份问题 `1002`，授权服务或凭证配置问题 `1003`。Swoosh 参数检查也可能返回 HTTP 400 / `errcode=400`。以实际 `errmsg` 和状态处理，不通过重复写操作探测。
- HTTP `401` / `402` 或明确 LinkFox 余额、套餐、配额错误走 `onboarding.md`。`1003` 不能一概解释为余额不足；上游不可用、刷新不确定和撤销不确定需要按连接状态核实。

### 脚本选项与运行约定

| 选项 / 约定 | 类型 | 必填 | 说明 |
|---|---|---|---|
| JSON 参数 | JSON object | 见各接口 | 唯一位置参数；仅允许该入口约定的顶层字段。 |
| --inline | CLI flag | 否 | 强制打印完整脱敏响应，同时仍保存文件。 |
| --no-cache | CLI flag | 否 | 兼容统一调用方式；本技能全部接口均不读写响应缓存。 |
| 一次执行一次请求 | 本地行为 | 固定 | 不自动重试、轮询、新建授权、同步账户或续期。 |
| 会话输出 | path | 自动 | `<cwd>/linkfox/<YYYY-MM-DD>/<session>/data/`；优先用 `SESSION_ID`，否则生成会话标识。文件含接口、操作、时间与随机标识，避免覆盖。 |
| 请求前检查 | 本地行为 | 固定 | 输出目录及会话元数据不可写时终止，不使用临时目录或家目录回退。 |
| 脱敏 | 本地行为 | 固定 | 令牌、Key、回调证明、临时授权 URL 不进入响应 JSON、缓存或元数据。只有已验证的授权 URL 可当次展示。 |
| 标准输出 | 本地行为 | 自动 | 小于等于 8 KB 的脱敏 JSON 全量打印，较大响应给摘要及最多 3 条列表样本；`--inline` 不解除脱敏。 |
| HTTP 诊断 | object | 自动 | 保存对象的 `_linkfox.gatewayHttpStatus` 为实际 HTTP 状态；网络失败为 `0`。它是脚本诊断字段，不是上游业务数据。 |

UUID 使用接口返回的带连字符字符串。示例 UUID 均为占位值，不能直接用于真实连接。`advertiserIds` 为十进制字符串数组，不转换为 JSON 数字。

## 接口：生成授权链接

### 调用规范

- 基本规则参考 `公共规则` → `调用规范`。
- **请求地址**：`${LINKFOX_TOOL_GATEWAY}/tiktokAds/authorizeUrl`。
- **对应脚本**：`scripts/authorize_url.py`。
- **操作效果**：创建一条授权申请并向授权服务申请链接，不表示用户已完成授权。

### 请求参数

| 参数 | 类型 | 必填 | 说明 |
|---|---|---|---|
| accountName | string / null | 否 | 用于区分连接的自定义名称，最多 128 个字符，不含控制字符；省略或 null 时为空名称。 |
| longTerm | boolean / null | 否 | 默认 `true`，申请长期授权；`false` 为短期授权。必须用 JSON 布尔值，不传字符串 `"false"`。 |

可省略脚本 JSON 参数，相当于 `{}`。示例：

```bash
python scripts/authorize_url.py '{"accountName":"美国广告账户","longTerm":true}'
```

### 响应结构

下表为根对象或 `result` / `data` 对象中的业务字段，外层规则见公共规则。

| 字段 | 类型 | 说明 |
|---|---|---|
| requestId | string | 授权申请 UUID，查询状态时原样保留。 |
| authorizeUrl | string | 临时 OAuth 授权链接，仅当次展示，不保存到响应文件。 |
| status | string | 生成成功为 `PENDING`，仅表示等待用户授权。 |
| expiresAt | integer | 申请/链接到期时间，Unix 毫秒；有效期约 1 小时。 |

### 响应码规则

#### 基础规则

遵守公共响应码规则。返回有效 `requestId`、`PENDING` 状态、可信授权 URL 和正整数 `expiresAt` 时才展示链接。展示到期时间时以 `expiresAt` 为准。

#### 业务规则

- 授权 URL 必须使用 HTTPS，主机精确匹配 `business-api.tiktok.com`，路径为 `/portal/auth` 或 `/portal/auth/`。带用户信息段、非默认端口、片段或携带授权码、回调证明、令牌及密钥的查询字段的链接会被拒绝。仅打开通过校验的链接。
- 用户完成授权后，使用同一 `requestId` 查询状态；不靠浏览器展示页推断凭证已写入后端。
- 失败、过期或等待期间不自动生成第二条申请。生成超时可能已创建申请，不能把重试当作无副作用查询。

## 接口：查询授权申请状态

### 调用规范

- 基本规则参考 `公共规则` → `调用规范`。
- **请求地址**：`${LINKFOX_TOOL_GATEWAY}/tiktokAds/authorizationStatus`。
- **对应脚本**：`scripts/authorization_status.py`。
- **操作效果**：只查询当前用户申请，不刷新凭证或发现广告账户。

### 请求参数

| 参数 | 类型 | 必填 | 说明 |
|---|---|---|---|
| requestId | string | 是 | 生成链接时返回的申请 UUID。 |

```bash
python scripts/authorization_status.py '{"requestId":"00000000-0000-4000-8000-000000000001"}'
```

### 响应结构

| 字段 | 类型 | 说明 |
|---|---|---|
| requestId | string | 所查询的授权申请 UUID。 |
| status | string | `PENDING`、`AUTHORIZED`、`FAILED`、`EXPIRED`。 |
| connectionId | string / null | `AUTHORIZED` 时的连接 UUID；其他状态为 null 或不返回。 |

### 响应码规则

#### 基础规则

遵守公共响应码规则。响应的 `requestId` 必须与原申请编号匹配。`AUTHORIZED` 还必须含有效 `connectionId`，否则报响应格式错误。

#### 业务规则

- `PENDING` 是成功取得等待状态，脚本退出 0，但不能说授权已完成。不自动连续轮询。
- `AUTHORIZED` 表示授权凭证已持久化。按返回的 `connectionId` 在当前用户的连接列表中定位该连接并读取广告账户发现状态。
- `FAILED`、`EXPIRED` 为本次申请失败终态，脚本非零退出；按用户意愿重新申请，不使用旧链接。
- 编号不存在或不属于当前身份时按失败处理，不尝试别的申请编号。

## 接口：查询当前用户授权连接

### 调用规范

- 基本规则参考 `公共规则` → `调用规范`。
- **请求地址**：`${LINKFOX_TOOL_GATEWAY}/tiktokAds/authorizedAccounts`。
- **对应脚本**：`scripts/authorized_accounts.py`。
- **操作效果**：只读取连接与已保存的广告账户，不请求上游、不刷新令牌。

### 请求参数

不传业务字段，请求体为 `{}`；脚本可省略 JSON 参数。

```bash
python scripts/authorized_accounts.py '{}'
```

### 响应结构

| 字段 | 类型 | 说明 |
|---|---|---|
| total | integer | 当前响应中的连接数量，等于 `connections.length`。 |
| connections | array | 当前用户的连接；空数组是有效结果。 |

#### connections[*] 连接字段

| 字段 | 类型 | 说明 |
|---|---|---|
| connectionId | string | 连接 UUID，后续维护和业务请求使用此值。 |
| accountName | string | 连接名称，可能为空。 |
| advertiserIds | array of string | 已发现的广告账户 ID；十进制字符串，可能为空，不补造值。 |
| advertiserStatus | string | `PENDING_DISCOVERY` 尚未完成发现；`EMPTY` 已发现但无账户；`AVAILABLE` 有返回的广告账户。 |
| status | string | 连接状态，见下方业务规则。 |
| expiresAt | integer / null | 短期凭证到期的 Unix 毫秒；长期授权可为 null 或不返回。 |

### 响应码规则

#### 基础规则

遵守公共响应码规则；脚本检查列表、总数、UUID、状态及广告账户字符串格式。`total=0` 且 `connections=[]` 成功，不改用其他用户身份。

#### 业务规则

- `ACTIVE` 表示连接当前状态有效；业务任务仍需使用该连接实际返回的广告账户。
- `EXPIRED` 表示已过期；`REAUTHORIZATION_REQUIRED` 表示需要重新授权。不要通过读取原始令牌恢复。
- `REFRESH_UNCERTAIN` 表示刷新结果不明确；`REVOKING` 为撤销处理中；`REVOKE_UNCERTAIN` 表示撤销结果不明确。不能把这些状态当作可用连接，也不自动重放刷新或撤销。
- 已本地解绑或已撤销的连接不会作为可用连接列出；脚本也识别 `DISCONNECTED`、`REVOKED` 终态，不把它们恢复成 `ACTIVE`。
- `PENDING_DISCOVERY` 不等于上游没有账户；只有成功发现后的 `EMPTY` 才说明本次没有可用账户。`AVAILABLE` 必须对应非空广告账户数组。

## 接口：同步指定连接的广告账户

### 调用规范

- 基本规则参考 `公共规则` → `调用规范`。
- **请求地址**：`${LINKFOX_TOOL_GATEWAY}/tiktokAds/syncAdvertisers`。
- **对应脚本**：`scripts/sync_advertisers.py`。
- **操作效果**：请求上游广告账户列表并保存发现结果；必要时可能先续期短期凭证，属于连接维护操作。

### 请求参数

| 参数 | 类型 | 必填 | 说明 |
|---|---|---|---|
| connectionId | string | 是 | 当前用户连接列表返回的连接 UUID。 |

```bash
python scripts/sync_advertisers.py '{"connectionId":"00000000-0000-4000-8000-000000000001"}'
```

### 响应结构

| 字段 | 类型 | 说明 |
|---|---|---|
| connectionId | string | 本次操作的连接 UUID。 |
| accountName | string | 连接名称，可能为空。 |
| advertiserIds | array of string | 本次成功发现并保存的广告账户。 |
| advertiserStatus | string | 成功终态为 `EMPTY` 或 `AVAILABLE`。 |
| status | string | 成功可用状态为 `ACTIVE`。 |
| expiresAt | integer / null | 短期凭证到期的 Unix 毫秒；长期授权可为 null 或不返回。 |

### 响应码规则

#### 基础规则

遵守公共响应码规则。返回的 `connectionId` 与请求匹配、连接字段有效、`status=ACTIVE` 且发现终态为 `EMPTY` 或 `AVAILABLE` 时成功。

#### 业务规则

- `EMPTY` 是成功同步但无广告账户，脚本退出 0；不要重试来“找出”账户或借用其他连接 ID。
- `PENDING_DISCOVERY` 仍表示未完成发现，不能将此次同步报告为成功。
- 只查看连接时不自动同步。上游异常、连接失效或刷新不确定时保留真实失败，不连续同步试探。

## 接口：续期短期授权

### 调用规范

- 基本规则参考 `公共规则` → `调用规范`。
- **请求地址**：`${LINKFOX_TOOL_GATEWAY}/tiktokAds/refresh`。
- **对应脚本**：`scripts/refresh.py`。
- **操作效果**：向上游轮换短期凭证并由后端加密保存，客户端只接收连接视图。

### 请求参数

| 参数 | 类型 | 必填 | 说明 |
|---|---|---|---|
| connectionId | string | 是 | 当前用户需要续期的短期连接 UUID。 |

```bash
python scripts/refresh.py '{"connectionId":"00000000-0000-4000-8000-000000000001"}'
```

### 响应结构

| 字段 | 类型 | 说明 |
|---|---|---|
| connectionId | string | 原连接 UUID，续期后继续使用。 |
| accountName | string | 连接名称。 |
| advertiserIds | array of string | 当前已保存的广告账户，不代表执行了重新发现。 |
| advertiserStatus | string | 当前账户发现状态，可能仍为 `PENDING_DISCOVERY` 或 `EMPTY`。 |
| status | string | 续期成功为 `ACTIVE`。 |
| expiresAt | integer / null | 更新后的短期凭证到期时间，Unix 毫秒。 |

### 响应码规则

#### 基础规则

遵守公共响应码规则。返回的 `connectionId` 与请求匹配、连接字段有效且 `status=ACTIVE` 时表示续期完成，广告账户列表可以为空。

#### 业务规则

- 长期授权不需要续期，强制调用可能返回 `1001`；不能因此改为申请或读取平台令牌。
- 短期授权通常约 24 小时；以真实 `expiresAt` 为准。后端业务访问也可能按自身策略提前续期，不在客户端添加后台轮询。
- `REFRESH_UNCERTAIN`、超时或轮换结果不明确时禁止重用旧刷新凭证或自动重发，先查询原连接，再按状态重新授权或交由维护人员核查。
- 不把广告账户发现状态当成刷新成功条件，也不因续期成功宣称可投放广告。

## 接口：本地解绑指定连接

### 调用规范

- 基本规则参考 `公共规则` → `调用规范`。
- **请求地址**：`${LINKFOX_TOOL_GATEWAY}/tiktokAds/disconnect`。
- **对应脚本**：`scripts/disconnect.py`。
- **操作效果**：停用当前用户的指定连接，清理其本地凭证；不请求上游令牌撤销。

### 请求参数

| 参数 | 类型 | 必填 | 说明 |
|---|---|---|---|
| connectionId | string | 是 | 用户要本地解绑的连接 UUID，从当前用户列表选取。 |

```bash
python scripts/disconnect.py '{"connectionId":"00000000-0000-4000-8000-000000000001"}'
```

### 响应结构

| 字段 | 类型 | 说明 |
|---|---|---|
| requestId | null | 本操作不创建授权申请，可能省略。 |
| status | string | 成功终态 `DISCONNECTED`。 |
| connectionId | string | 被本地解绑的连接 UUID。 |

### 响应码规则

#### 基础规则

遵守公共响应码规则。返回的 `connectionId` 与请求匹配且 `status=DISCONNECTED` 时成功。

#### 业务规则

- 只操作用户明确选择的连接；不能将本地解绑说明为撤销 TikTok 应用授权，也不影响其他连接。
- 解绑后不再把旧连接交给广告业务技能。失败或返回未知终态时先查询原连接，不自动重发维护操作。

## 接口：撤销当前连接的上游代理令牌

### 调用规范

- 基本规则参考 `公共规则` → `调用规范`。
- **请求地址**：`${LINKFOX_TOOL_GATEWAY}/tiktokAds/revoke`。
- **对应脚本**：`scripts/revoke.py`。
- **操作效果**：向上游撤销指定连接当前使用的代理令牌，成功后清理该本地连接。

### 请求参数

| 参数 | 类型 | 必填 | 说明 |
|---|---|---|---|
| connectionId | string | 是 | 用户明确要撤销的当前连接 UUID。 |

```bash
python scripts/revoke.py '{"connectionId":"00000000-0000-4000-8000-000000000001"}'
```

### 响应结构

| 字段 | 类型 | 说明 |
|---|---|---|
| requestId | null | 本操作不创建授权申请，可能省略。 |
| status | string | 成功终态 `REVOKED`。 |
| connectionId | string | 该令牌所属的连接 UUID。 |

### 响应码规则

#### 基础规则

遵守公共响应码规则。返回的 `connectionId` 与请求匹配且 `status=REVOKED` 时成功。

#### 业务规则

- 撤销范围为该连接当前使用的代理令牌。其他独立连接或旧代理令牌不一定同时失效，不宣称全部 TikTok 授权已撤销。
- 撤销超时或返回结果不明确时，后端可能保持 `REVOKE_UNCERTAIN`，此时脚本失败并保留诊断，不能把本地状态当成已撤销或自动重复请求。
- 用户只要求本地解绑时使用 `disconnect`，不自行升级为上游撤销。

---

## Feedback

> 该接口与上方工具接口不同，**请勿混用两个基础地址**。

- **POST** `https://skill-api.linkfox.com/api/v1/public/feedback`
- **请求内容类型**：`Content-Type: application/json`
- 按用户授权发送最小脱敏摘要，不发送 Key、令牌、临时授权 URL、回调证明或包含私人账号信息的完整响应。

```json
{
  "skillName": "linkfox-tiktok-ads-auth",
  "sentiment": "<可选项: POSITIVE / NEUTRAL / NEGATIVE>",
  "category": "<可选项: BUG / COMPLAINT / SUGGESTION / OTHER>",
  "content": "<反馈内容>"
}
```
