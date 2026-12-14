# 1688 采购与订单履约 接口说明

## 通用调用规范

调用 LinkFox HTTP 接口时，在请求头中携带 `REQUEST_MODE: skill`。

## 公共规则

### 调用规范

- **请求基础地址**：`LINKFOX_TOOL_GATEWAY` 默认 `https://tool-gateway.linkfox.com`
- **请求方式**：POST, HTTP 超时 150s
- **请求头**（直接调用或编写批量脚本时，必须完整携带以下全部请求头；对应环境变量未设置时传空字符串 `""`）
  - `REQUEST_MODE: skill`
  - `Content-Type: application/json`
  - `User-Agent: LinkFox-Skill/2.0`
  - `Authorization: <api_key>`（`<api_key>` 从环境变量 `LINKFOX_AGENT_API_KEY` 或 `LINKFOXAGENT_API_KEY` 读取，未配置则按 `SKILL.md` 的 **## 解决认证和算力问题** 处理）
  - `SESSION_ID: <env SESSION_ID>`（从环境变量 `SESSION_ID` 透传，未设置传 `""`）
  - `MESSAGE_ID: <env MESSAGE_ID>`（从环境变量 `MESSAGE_ID` 透传，未设置传 `""`）
  - `MODE_ID: <env MODE_ID>`（从环境变量 `MODE_ID` 透传，未设置传 `""`）
  - `APP_NAME: <env APP_NAME>`（从环境变量 `APP_NAME` 透传，未设置传 `""`）

### 响应码基本规则

- **正常响应**: HTTP 状态码为 `200`–`299`，且响应体的 `errcode` 不存在、为 `null`、为空字符串（含纯空白）或为 `200`–`299`（数字或数字字符串）。
- **未正常响应**: HTTP 状态码不属于 `200`–`299`，或响应体的 `errcode` 为非空且不属于 `200`–`299` 的值；`0` 和 `false` 不视为空。
- **认证或用量错误**: HTTP 状态码为 `401` / `402`，按 onboarding.md 的指引处理
- **其他情况**: 依据响应体的 `errmsg` 判断具体原因

## 采购脚本运行约定

以下约定由同一业务封装实现，适用于本文件全部 17 个操作；各操作自己的字段与前检规则在各节定义。

| 选项 / 约定 | 类型 | 说明 |
|---|---|---|
| JSON 位置参数 | object | 直接传 JSON 对象字符串，非对象或无效 JSON 本地拒绝。 |
| --payload-env ENV_NAME | CLI option | 从环境变量读取 JSON，适用于 Windows；缺少变量名或变量未设置退出 1。 |
| --payload-file path.json | CLI option | 从 UTF-8 文件读取 JSON；同时使用时优先于环境变量，环境变量优先于位置参数。 |
| --inline | CLI flag | 强制全量打印脱敏响应，不隐含保存。 |
| --save / LINKFOX_SKILL_SAVE_RESPONSE | CLI flag / env | 强制保存脱敏响应；环境变量 1 / true / yes 生效。 |
| --no-save / LINKFOX_SKILL_NO_SAVE | CLI flag / env | 禁止保存；优先于所有强制保存及自动保存条件。 |
| --help / -h | CLI flag | 只展示帮助，不发请求。 |
| --no-cache | CLI flag | 兼容公共命令示例；无论是否传入，采购业务始终禁用缓存。 |
| 缓存 | 运行约定 | 采购业务不做响应缓存。封装每次调用 call_api.run 均传 --no-cache，授权、价格、库存、订单状态和物流以实时结果为准；写操作不得缓存或自动重放。 |
| 输出 | 运行约定 | 脱敏序列化后不超过 8000 字节默认直接完整输出、不保存；超过则默认保存完整脱敏响应并输出摘要。摘要包括顶层字段、状态/消息/消耗、最大列表长度及前 3 项。 |
| 保存目录 | 运行约定 | <writable-root>/linkfox/<YYYY-MM-DD>/<session>/data/linkfox-1688-procurement-<operation>-<timestamp>.json；根目录优先 ACPX_WORKSPACES 第一个工作区，其次 cwd，最后用户目录；均不可写时报错，禁止 /tmp 和系统临时目录。session 优先 SESSION_ID，否则进程内自动生成。 |
| 身份与网关 | 运行约定 | LINKFOX_AGENT_API_KEY 优先，兼容 LINKFOXAGENT_API_KEY；LINKFOX_TOOL_GATEWAY 可覆盖默认网关，移除末尾 /；保留 SESSION_ID、MESSAGE_ID、MODE_ID、APP_NAME 请求头。 |

### 采购脚本本地错误与脱敏

| 字段 | 类型 | 说明 |
|---|---|---|
| error | string | 本地错误标识，可能为 authorization_required / confirmation_required / invalid_parameter，或连接/HTTP/JSON 错误消息。 |
| operation | string | 当前操作名，存在时保留。 |
| message | string | 本地错误说明，存在时保留。 |
| requiredField | string | 确认缺失字段，仅调试使用。 |
| field | string | 参数错误字段，仅调试使用。 |
| transportHttpStatus | integer / null | 仅 HTTP 非 2xx 或连接失败时附加，分别保留实际 HTTP 状态或 null；不据业务 success 推断传输状态。 |
| details | 原始 JSON / string | 非对象错误响应或无法解析的错误正文，原样保留并脱敏。 |
| authCheck | object | 授权拒绝时的检查结果。 |
| authCheck.endpoint | string | authorizedStores。 |
| authCheck.stores | array<object> | 授权检查的账号摘要列表。 |
| authCheck.stores[].accountName | string | 授权账号展示名。 |
| authCheck.stores[].status | string | 授权状态。 |
| authCheck.stores[].expired | boolean / string | 授权是否失效，保留后端实际返回类型。 |
| authCheck.raw | object | 脱敏后的原始授权检查响应。 |

输出及保存递归脱敏密钥、JWT、访问令牌、刷新令牌、callbackCode 等敏感键；删除 tokenExpiresAt（兼容连字符/下划线/大小写）。不得把这些秘密、完整地址、手机号或支付链接写入反馈。

## 接口：生成授权链接（authorizeUrl）

### 调用规范

- 基本规则参考 `公共规则` -> `调用规范`
- **请求地址**：`${LINKFOX_TOOL_GATEWAY}/alibaba1688/authorizeUrl`

### 请求参数

| 参数 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `accountName` | string | 是 | 授权账号展示名，用于标识本次 1688 OAuth 授权。 |

#### 脚本选项与运行约定

业务入口：`scripts/authorize_url.py`。本操作免除授权前检。

公共 CLI、输出路径及缓存约定见本文件“采购脚本运行约定”。

### 响应结构

下表列出关键业务字段及语义类型；未限定的序列化类型和内部结构以实际返回为准，不补造缺失字段。业务字段可能位于顶层或 data 包装，以实际返回为准。

| 字段 | 类型 | 说明 |
|---|---|---|
| errcode | integer / string / null | 网关状态，按公共基础规则判断。 |
| errmsg | string | 网关消息，错误时保留原因。 |
| costToken | number | 若实际返回才报告消耗，不补造。 |
| authorizeUrl | string | 授权链接，供用户手动打开，不自动打开；不返回 token。 |

本地错误字段与脱敏约定见本文件“采购脚本本地错误与脱敏”。

### 响应码规则

#### 基础规则

- 基本规则参考 `公共规则` -> `响应码基本规则`。

#### 业务规则

- 发起授权不等于授权成功；完成后查询 authorizedStores 验证。不向用户索取 token、refreshToken 或 callback code。
- `1002` 表示参数缺失或不合法；检查必填项、枚举及数字字符串订单号。`1003` 为上游调用或业务失败，不自动重试；`1005` 为 1688 授权缺失或失效，重新走授权检查。

### curl 示例

```bash
curl -H 'REQUEST_MODE: skill' -sS -X POST "${LINKFOX_TOOL_GATEWAY:-https://tool-gateway.linkfox.com}/alibaba1688/authorizeUrl" \
  -H "Authorization: ${LINKFOX_AGENT_API_KEY:-$LINKFOXAGENT_API_KEY}" \
  -H "Content-Type: application/json" \
  -H "User-Agent: LinkFox-Skill/2.0" \
  -H "SESSION_ID: ${SESSION_ID:-}" \
  -H "MESSAGE_ID: ${MESSAGE_ID:-}" \
  -H "MODE_ID: ${MODE_ID:-}" \
  -H "APP_NAME: ${APP_NAME:-}" \
  -d '{"accountName": "采购账号"}'
```

## 接口：查询已授权账号（authorizedStores）

### 调用规范

- 基本规则参考 `公共规则` -> `调用规范`
- **请求地址**：`${LINKFOX_TOOL_GATEWAY}/alibaba1688/authorizedStores`

### 请求参数

| 参数 | 类型 | 必填 | 说明 |
|---|---|---|---|
| - | 未限定 | 否 | 通常传 `{}`。返回当前 LinkFox 用户的 1688 授权状态，不是全库账号列表。 |

#### 脚本选项与运行约定

业务入口：`scripts/authorized_stores.py`。本操作免除授权前检。

公共 CLI、输出路径及缓存约定见本文件“采购脚本运行约定”。

### 响应结构

下表列出关键业务字段及语义类型；未限定的序列化类型和内部结构以实际返回为准，不补造缺失字段。业务字段可能位于顶层或 data 包装，以实际返回为准。

| 字段 | 类型 | 说明 |
|---|---|---|
| errcode | integer / string / null | 网关状态，按公共基础规则判断。 |
| errmsg | string | 网关消息，错误时保留原因。 |
| costToken | number | 若实际返回才报告消耗，不补造。 |
| stores | array<object> | 当前 LinkFox 用户的授权账号；脚本也兼容 data.stores 包装。 |
| stores[].accountName | string | 授权账号展示名。 |
| stores[].status | string | 可采购状态为 ACTIVE。 |
| stores[].expired | boolean / string | 可采购时为 false；true 表示 refreshToken 为空、失效或刷新失败。accessToken 普通过期由后端自动刷新。脚本兼容字符串 true / false。 |
| stores[].tokenExpiresAt | 未限定 | 若上游返回，仅内部处理；业务脚本删除该输出字段，不向用户展示。 |

本地错误字段与脱敏约定见本文件“采购脚本本地错误与脱敏”。

### 响应码规则

#### 基础规则

- 基本规则参考 `公共规则` -> `响应码基本规则`。

#### 业务规则

- 只返回当前 LinkFox 用户授权状态。脚本先按公共基础规则确认 HTTP 与 errcode 正常且无本地 error，再检查 ACTIVE 且 expired 不为 true；兼容状态大小写及 expired 的布尔 true / 字符串 true。无可用账号时返回 authorization_required 并阻止目标调用。accessToken 临期或过期由后端用当前用户自己的 refreshToken 自动刷新；只有 expired=true 所代表的授权不可用才需重新授权。
- `1002` 表示参数缺失或不合法；检查必填项、枚举及数字字符串订单号。`1003` 为上游调用或业务失败，不自动重试；`1005` 为 1688 授权缺失或失效，重新走授权检查。

### curl 示例

```bash
curl -H 'REQUEST_MODE: skill' -sS -X POST "${LINKFOX_TOOL_GATEWAY:-https://tool-gateway.linkfox.com}/alibaba1688/authorizedStores" \
  -H "Authorization: ${LINKFOX_AGENT_API_KEY:-$LINKFOXAGENT_API_KEY}" \
  -H "Content-Type: application/json" \
  -H "User-Agent: LinkFox-Skill/2.0" \
  -H "SESSION_ID: ${SESSION_ID:-}" \
  -H "MESSAGE_ID: ${MESSAGE_ID:-}" \
  -H "MODE_ID: ${MODE_ID:-}" \
  -H "APP_NAME: ${APP_NAME:-}" \
  -d '{}'
```

## 接口：查询收货地址（receiveAddressList）

### 调用规范

- 基本规则参考 `公共规则` -> `调用规范`
- **请求地址**：`${LINKFOX_TOOL_GATEWAY}/alibaba1688/receiveAddressList`

### 请求参数

| 参数 | 类型 | 必填 | 说明 |
|---|---|---|---|
| - | 未限定 | 否 | 通常传 `{}`。返回当前用户可用收货地址。 |

#### 脚本选项与运行约定

业务入口：`scripts/receive_address_list.py`。调用目标接口前自动调用 authorizedStores，未发现有效授权则停止。

公共 CLI、输出路径及缓存约定见本文件“采购脚本运行约定”。

### 响应结构

下表列出关键业务字段及语义类型；未限定的序列化类型和内部结构以实际返回为准，不补造缺失字段。业务字段可能位于顶层或 data 包装，以实际返回为准。

| 字段 | 类型 | 说明 |
|---|---|---|
| errcode | integer / string / null | 网关状态，按公共基础规则判断。 |
| errmsg | string | 网关消息，错误时保留原因。 |
| costToken | number | 若实际返回才报告消耗，不补造。 |
| items | array<object> | 可用收货地址，多地址由用户明确选择。 |
| items[].addressId | string | 地址标识，供预览和下单使用。 |
| items[].fullName | string | 收货人。 |
| items[].mobile | string | 手机号，展示时减少敏感信息。 |
| items[].provinceText | string | 省。 |
| items[].cityText | string | 市。 |
| items[].areaText | string | 区。 |
| items[].address | string | 详细地址。 |
| items[].isDefault | boolean | 是否默认，以实际返回为准，不猜测。 |

本地错误字段与脱敏约定见本文件“采购脚本本地错误与脱敏”。

### 响应码规则

#### 基础规则

- 基本规则参考 `公共规则` -> `响应码基本规则`。

#### 业务规则

- 多地址时由用户明确选择，不能猜测默认地址。
- `1002` 表示参数缺失或不合法；检查必填项、枚举及数字字符串订单号。`1003` 为上游调用或业务失败，不自动重试；`1005` 为 1688 授权缺失或失效，重新走授权检查。
- `authorization_required` 为脚本本地授权拒绝，先发起授权再验证；不以动态数据库查询代替。

### curl 示例

```bash
curl -H 'REQUEST_MODE: skill' -sS -X POST "${LINKFOX_TOOL_GATEWAY:-https://tool-gateway.linkfox.com}/alibaba1688/receiveAddressList" \
  -H "Authorization: ${LINKFOX_AGENT_API_KEY:-$LINKFOXAGENT_API_KEY}" \
  -H "Content-Type: application/json" \
  -H "User-Agent: LinkFox-Skill/2.0" \
  -H "SESSION_ID: ${SESSION_ID:-}" \
  -H "MESSAGE_ID: ${MESSAGE_ID:-}" \
  -H "MODE_ID: ${MODE_ID:-}" \
  -H "APP_NAME: ${APP_NAME:-}" \
  -d '{}'
```

## 接口：查询商品规格（sku）

### 调用规范

- 基本规则参考 `公共规则` -> `调用规范`
- **请求地址**：`${LINKFOX_TOOL_GATEWAY}/alibaba1688/sku`

### 请求参数

| 参数 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `offerId` | string | 是 | 1688 商品 ID，必须用字符串，避免 JS 大数精度丢失。 |

#### 脚本选项与运行约定

业务入口：`scripts/sku.py`。调用目标接口前自动调用 authorizedStores，未发现有效授权则停止。

公共 CLI、输出路径及缓存约定见本文件“采购脚本运行约定”。

### 响应结构

下表列出关键业务字段及语义类型；未限定的序列化类型和内部结构以实际返回为准，不补造缺失字段。业务字段可能位于顶层或 data 包装，以实际返回为准。

| 字段 | 类型 | 说明 |
|---|---|---|
| errcode | integer / string / null | 网关状态，按公共基础规则判断。 |
| errmsg | string | 网关消息，错误时保留原因。 |
| costToken | number | 若实际返回才报告消耗，不补造。 |
| offerId | string | 1688 商品编号。 |
| skuList | array<object> | 规格列表，价格与库存仅作选择参考，以订单预览为准。 |
| skuList[].specId | string | 下单使用的规格 ID。 |
| skuList[].skuId | string | SKU 标识。 |
| skuList[].price | number / string | 规格参考价格，按实际返回展示。 |
| skuList[].amountOnSale | number | 可售库存。 |
| skuList[].attributes | 未限定 | 规格属性，保留原结构。 |
| skuList[].skuImageUrl | string | 规格图片 URL。 |

本地错误字段与脱敏约定见本文件“采购脚本本地错误与脱敏”。

### 响应码规则

#### 基础规则

- 基本规则参考 `公共规则` -> `响应码基本规则`。

#### 业务规则

- 价格和库存仅作规格选择参考；最终可购性、价格、运费和优惠以 orderPreview 为准。
- `1002` 表示参数缺失或不合法；检查必填项、枚举及数字字符串订单号。`1003` 为上游调用或业务失败，不自动重试；`1005` 为 1688 授权缺失或失效，重新走授权检查。
- `authorization_required` 为脚本本地授权拒绝，先发起授权再验证；不以动态数据库查询代替。

### curl 示例

```bash
curl -H 'REQUEST_MODE: skill' -sS -X POST "${LINKFOX_TOOL_GATEWAY:-https://tool-gateway.linkfox.com}/alibaba1688/sku" \
  -H "Authorization: ${LINKFOX_AGENT_API_KEY:-$LINKFOXAGENT_API_KEY}" \
  -H "Content-Type: application/json" \
  -H "User-Agent: LinkFox-Skill/2.0" \
  -H "SESSION_ID: ${SESSION_ID:-}" \
  -H "MESSAGE_ID: ${MESSAGE_ID:-}" \
  -H "MODE_ID: ${MODE_ID:-}" \
  -H "APP_NAME: ${APP_NAME:-}" \
  -d '{"offerId": "1234567890123456789"}'
```

## 接口：下单预览（orderPreview）

### 调用规范

- 基本规则参考 `公共规则` -> `调用规范`
- **请求地址**：`${LINKFOX_TOOL_GATEWAY}/alibaba1688/orderPreview`

### 请求参数

| 参数 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `addressId` | string | 条件必填 | 与 addressParam 二选一，优先使用地址查询返回的 addressId。 |
| `addressParam` | object | 条件必填 | 与 addressId 二选一，至少含 fullName、mobile、address。 |
| `addressParam.fullName` | string | 使用对象时必填 | 收货人。 |
| `addressParam.mobile` | string | 使用对象时必填 | 手机号。 |
| `addressParam.provinceText` | string | 否 | 省。 |
| `addressParam.cityText` | string | 否 | 市。 |
| `addressParam.areaText` | string | 否 | 区。 |
| `addressParam.address` | string | 使用对象时必填 | 详细地址。 |
| `cargoParamList` | array<object> | 是 | 货品列表。 |
| `cargoParamList[].offerId` | string | 是 | 1688 商品 ID，字符串避免大数精度丢失。 |
| `cargoParamList[].specId` | string | 否 | 规格 ID；多 SKU 商品使用 sku 返回的 specId。 |
| `cargoParamList[].quantity` | number | 是 | 至少 1；结合售卖单位和起批量理解，不默认等于件数。 |
| `flow` | string | 是 | 普通采购 general；脚本缺省或空白补 general，合法字符串去首尾空格；直接 API 必须显式传。仅用户明确要求时可透传 fenxiao / boutiquefenxiao，本技能不提供分销专属校验或保障。 |
| `isvBizType` | string | 否 | 默认 cross，仅支持 cross / cross_daigou / cross_distribution。 |

#### 脚本选项与运行约定

业务入口：`scripts/order_preview.py`。调用目标接口前自动调用 authorizedStores，未发现有效授权则停止。

公共 CLI、输出路径及缓存约定见本文件“采购脚本运行约定”。

### 响应结构

下表列出关键业务字段及语义类型；未限定的序列化类型和内部结构以实际返回为准，不补造缺失字段。业务字段可能位于顶层或 data 包装，以实际返回为准。

| 字段 | 类型 | 说明 |
|---|---|---|
| errcode | integer / string / null | 网关状态，按公共基础规则判断。 |
| errmsg | string | 网关消息，错误时保留原因。 |
| costToken | number | 若实际返回才报告消耗，不补造。 |
| status | boolean / null | 全部预览分组 status=true 时为 true，任一组 false 时为 false，其余情况为 null；正常响应不等于可下单。 |
| message | string / null | 各组非空提示信息去重后合并，失败时展示；保留每组原始提示见 previewResults。 |
| authorizeUrl | string | 授权失效时可能返回的重新授权链接，供用户手动打开。 |
| sumPayment | number / null | 全部分组应付总额之和，单位分；任一组该字段缺失时为 null，不返回不完整的小计。 |
| sumCarriage | number / null | 全部分组运费之和，单位分；任一组该字段缺失时为 null。 |
| discountFee | number / null | 全部分组优惠金额之和，单位分；任一组该字段缺失时为 null。 |
| sumPaymentNoCarriage | number / null | 全部分组不含运费的应付金额之和，单位分；任一组该字段缺失时为 null。 |
| cargoList | array<object> | 按上游分组及组内顺序合并的全部商品行，不是第一组的明细。 |
| cargoList[].offerId | string / null | 商品 ID，按数字字符串保留，禁止转为 JavaScript number。 |
| cargoList[].specId | string / null | 规格 ID，匹配请求商品规格时使用。 |
| cargoList[].skuId | string / null | SKU ID，按字符串保留，避免大数精度丢失。 |
| cargoList[].finalUnitPrice | number / null | 最终单价，单位元；缺失时不以 SKU 参考价格补造。 |
| cargoList[].amount | number / null | 商品行金额，单位元；缺失时不自行推算。 |
| tradeModelList | array<object> | 各组交易方式合并列表；具体适用范围以 previewResults 中所属组为准。 |
| payChannelInfos | array<object> | 各组支付渠道合并列表；具体适用范围以所属组为准。有可读名称则展示名称，否则原样展示编码。 |
| shopPromotionList | array<object> | 各组店铺优惠合并列表；不可把某组优惠套用到其他分组。 |
| tradeModeNameList | array<string> | 各组交易方式名称合并列表，具体适用范围以所属组为准。 |
| previewResults | array<object> | 全部预览分组；为空时可能省略，旧版后端可能不提供。多组不代表可以合并为一笔订单。 |
| previewResults[].status | boolean / null | 该组上游预览状态，未提供时保持 null。 |
| previewResults[].message | string / null | 该组上游业务提示。 |
| previewResults[].sumPayment | number / null | 该组应付总额，单位分。 |
| previewResults[].sumCarriage | number / null | 该组运费，单位分。 |
| previewResults[].discountFee | number / null | 该组优惠金额，单位分。 |
| previewResults[].sumPaymentNoCarriage | number / null | 该组不含运费的应付金额，单位分。 |
| previewResults[].cargoList | array<object> | 该组商品行，元素字段及元/分约定与上方 cargoList 相同。 |
| previewResults[].tradeModelList | array<object> | 仅适用于该组的交易方式。 |
| previewResults[].payChannelInfos | array<object> | 仅适用于该组的支付渠道，amountLimit 单位分。 |
| previewResults[].shopPromotionList | array<object> | 仅适用于该组的店铺优惠，discountFee 单位分。 |
| previewResults[].tradeModeNameList | array<string> | 仅适用于该组的交易方式名称。 |

本地错误字段与脱敏约定见本文件“采购脚本本地错误与脱敏”。

### 响应码规则

#### 基础规则

- 基本规则参考 `公共规则` -> `响应码基本规则`。

#### 业务规则

- 只有 status=true 且全部请求商品、规格及数量均能核对、商品行单价/金额及订单总额有效时，才可进入创建订单。status=false 或 null 均不得下单；展示整体及各组提示并复核采购条件。
- 金额缺失与真实零值不同：null 不按 0 处理；不能仅凭运费/优惠为 0 或交易/支付/优惠列表为空判定失败。商品行金额仍为元，总额及运费仍为分，禁止混算或用参考价补齐成交价。
- 提供 previewResults 时核对全部分组，不得只检查第一组；未提供时使用顶层字段并核对全部请求商品，不能把缺失明细当作预览完整。请求仍遵守同一供应商限制；不能按预览组与创建结果的数组位置推断商品归属。
- `1002` 表示参数缺失或不合法；检查必填项、枚举及数字字符串订单号。`1003` 为上游调用或业务失败，不自动重试；`1005` 为 1688 授权缺失或失效，重新走授权检查。
- `authorization_required` 为脚本本地授权拒绝，先发起授权再验证；不以动态数据库查询代替。

### curl 示例

```bash
curl -H 'REQUEST_MODE: skill' -sS -X POST "${LINKFOX_TOOL_GATEWAY:-https://tool-gateway.linkfox.com}/alibaba1688/orderPreview" \
  -H "Authorization: ${LINKFOX_AGENT_API_KEY:-$LINKFOXAGENT_API_KEY}" \
  -H "Content-Type: application/json" \
  -H "User-Agent: LinkFox-Skill/2.0" \
  -H "SESSION_ID: ${SESSION_ID:-}" \
  -H "MESSAGE_ID: ${MESSAGE_ID:-}" \
  -H "MODE_ID: ${MODE_ID:-}" \
  -H "APP_NAME: ${APP_NAME:-}" \
  -d '{"flow": "general", "addressId": "987654321012345678", "cargoParamList": [{"offerId": "1234567890123456789", "specId": "456789012345678901", "quantity": 2}]}'
```

## 接口：创建订单（createOrder）

### 调用规范

- 基本规则参考 `公共规则` -> `调用规范`
- **请求地址**：`${LINKFOX_TOOL_GATEWAY}/alibaba1688/createOrder`

### 请求参数

下单参数必须与已通过的预览保持一致；全部已知字段见下表，未限定的上游字段按实际定义透传，不推测默认值。

| 参数 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `confirmCreateOrder` | boolean | 是 | 必须是 JSON boolean `true`。未传或 false 时不会调用 1688 下单。 |
| `useRedEnvelope` | string | 否 | 是否使用红包，仅支持 `y`/`n`；默认 `n`。 脚本将缺省、null 或空白补为 n，合法字符串去首尾空格；其他值本地返回 invalid_parameter，退出码 2。 |
| `addressId` | string | 条件必填 | 与 addressParam 二选一，优先使用地址查询返回的 addressId。 |
| `addressParam` | object | 条件必填 | 与 addressId 二选一，至少含 fullName、mobile、address。 |
| `addressParam.fullName` | string | 使用对象时必填 | 收货人。 |
| `addressParam.mobile` | string | 使用对象时必填 | 手机号。 |
| `addressParam.provinceText` | string | 否 | 省。 |
| `addressParam.cityText` | string | 否 | 市。 |
| `addressParam.areaText` | string | 否 | 区。 |
| `addressParam.address` | string | 使用对象时必填 | 详细地址。 |
| `cargoParamList` | array<object> | 是 | 货品列表。 |
| `cargoParamList[].offerId` | string | 是 | 1688 商品 ID，字符串避免大数精度丢失。 |
| `cargoParamList[].specId` | string | 否 | 规格 ID；多 SKU 商品使用 sku 返回的 specId。 |
| `cargoParamList[].quantity` | number | 是 | 至少 1；结合售卖单位和起批量理解，不默认等于件数。 |
| `flow` | string | 是 | 普通采购 general；脚本缺省或空白补 general，合法字符串去首尾空格；直接 API 必须显式传。仅用户明确要求时可透传 fenxiao / boutiquefenxiao，本技能不提供分销专属校验或保障。 |
| `isvBizType` | string | 否 | 默认 cross，仅支持 cross / cross_daigou / cross_distribution。 |
| `message` | 未限定 | 否 | 买家留言。 |
| `tradeType` | 未限定 | 否 | 交易类型。 |
| `shopPromotionId` | 未限定 | 否 | 店铺优惠标识。 |
| `anonymousBuyer` | 未限定 | 否 | 匿名买家设置。 |
| `outOrderId` | 未限定 | 否 | 外部订单标识。 |

#### 脚本选项与运行约定

业务入口：`scripts/create_order.py`。调用目标接口前自动调用 authorizedStores，未发现有效授权则停止。 用户中文独立确认后，由 Agent 填入 `confirmCreateOrder=true`；必须是 JSON boolean true，字符串 "true"、数字 1 或其他变体均本地拒绝，返回 confirmation_required，退出码 2，不调用授权或业务接口。

公共 CLI、输出路径及缓存约定见本文件“采购脚本运行约定”。

### 响应结构

下表列出关键业务字段及语义类型；未限定的序列化类型和内部结构以实际返回为准，不补造缺失字段。业务字段可能位于顶层或 data 包装，以实际返回为准。

| 字段 | 类型 | 说明 |
|---|---|---|
| errcode | integer / string / null | 网关状态，按公共基础规则判断。 |
| errmsg | string | 网关消息，错误时保留原因。 |
| costToken | number | 若实际返回才报告消耗，不补造。 |
| success | boolean | 是否全部创建成功；部分成功时为 false，但 orderList 仍保留已经创建成功的订单。 |
| orderId | string / null | 兼容单订单的订单号；仅成功订单唯一时返回，多笔成功订单时为空。部分失败但成功订单唯一时也可能有值，不能据此推断全部成功。 |
| orderList | array<object> | 全部子订单结果，含成功和失败项；单订单也会列出成功项。完整遍历，不只取第一笔。旧版后端可能不提供。 |
| orderList[].orderId | string / null | 子订单号，按数字字符串保留，失败项可能为空；不得转为 number。 |
| orderList[].success | boolean | 该子订单是否确认创建成功，由后端依据上游状态及订单号确定；不得用顶层 success 替代。 |
| orderList[].orderAmmount | number / null | 上游订单金额原值，单位分；字段拼写为 orderAmmount，不改为 orderAmount，不据此断言已支付。 |
| orderList[].postFee | number / null | 该子订单运费原值，单位分；缺失时不填 0。 |
| orderList[].message | string / null | 该子订单提示信息。 |
| orderList[].resultCode | string / null | 该子订单返回码。 |
| failedOfferList | array<object> | 下单失败的商品及原因，非空表示本次未全部成功。 |
| failedOfferList[].offerId | string / null | 下单失败的商品 ID，按字符串保留。 |
| failedOfferList[].specId | string / null | 下单失败的规格 ID。 |
| failedOfferList[].errorCode | string / null | 商品失败错误码。 |
| failedOfferList[].errorMessage | string / null | 商品失败原因。 |
| message | string / null | 整体业务消息。 |
| code | string / null | 整体业务码，与外层 errcode 分开判断。 |

本地错误字段与脱敏约定见本文件“采购脚本本地错误与脱敏”。

### 响应码规则

#### 基础规则

- 基本规则参考 `公共规则` -> `响应码基本规则`。

#### 业务规则

- 须使用与已通过预览一致的商品、规格、数量、地址和 flow，且仍遵守同一供应商限制。下单不包含发票信息，发票在订单完成后独立申请。
- 先保留完整的脱敏响应，再遍历全部 orderList：记录每个 success=true 且订单号为有效数字字符串的成功项，按字符串去重。多订单时 orderId 为空是合法返回，不表示下单失败；不能只保留第一笔，也不能只处理摘要展示的前 3 项。
- 没有子订单列表的旧版响应，仅在 success=true 且 orderId 为有效数字字符串时按一笔成功订单处理。后续支付从已确认成功的订单号选择本次用户明确确认的订单；状态、物流、取消和收货每次使用具体订单号。
- success=false 时仍须检查并保留所有成功子订单，再逐项说明失败的子订单和 failedOfferList。部分成功不得整单重放；单笔成功结果保存失败时也须保留原响应与全部已知订单号，不重新调用 createOrder。
- 不把整次预览的金额、商品或数量复制到每个子订单，也不按数组顺序猜测归属；只使用该子订单实际返回的字段。缺失值保持缺失，不能据订单金额推断已付款。
- 上游确认创建但没有可识别订单号、连接中断、超时，或收到“创建订单成功但订单号为空”等旧版报错时，结果按待核实处理，先核对 1688 买家订单。不得因提示“稍后重试”自动重放，也不得生成新外部订单标识绕过原请求。
- `1002` 表示参数缺失或不合法；检查必填项、枚举及数字字符串订单号。`1003` 为上游调用或业务失败，不自动重试；`1005` 为 1688 授权缺失或失效，重新走授权检查。
- `authorization_required` 为脚本本地授权拒绝，先发起授权再验证；不以动态数据库查询代替。

#### 多订单响应示例

以下仅为响应结构示例，不执行下单；省略实际未提供的消息和金额字段。

```json
{
  "success": true,
  "orderId": null,
  "orderList": [
    {"success": true, "orderId": "9007199254740993", "orderAmmount": 10000, "postFee": 0},
    {"success": true, "orderId": "9007199254740995", "orderAmmount": 20000, "postFee": 500}
  ],
  "failedOfferList": []
}
```

#### 部分成功响应示例

须保留成功的订单号并展示失败原因，不能因整体 success=false 再创建整批订单。

```json
{
  "success": false,
  "orderId": "9007199254740993",
  "orderList": [
    {"success": true, "orderId": "9007199254740993"},
    {"success": false, "orderId": null, "message": "库存不足", "resultCode": "OUT_OF_STOCK"}
  ],
  "failedOfferList": [
    {"offerId": "1234567890123456789", "specId": "red", "errorCode": "OUT_OF_STOCK", "errorMessage": "库存不足"}
  ]
}
```

### curl 示例

仅在取得本次独立确认后执行；示例不是预先授权。

```bash
curl -H 'REQUEST_MODE: skill' -sS -X POST "${LINKFOX_TOOL_GATEWAY:-https://tool-gateway.linkfox.com}/alibaba1688/createOrder" \
  -H "Authorization: ${LINKFOX_AGENT_API_KEY:-$LINKFOXAGENT_API_KEY}" \
  -H "Content-Type: application/json" \
  -H "User-Agent: LinkFox-Skill/2.0" \
  -H "SESSION_ID: ${SESSION_ID:-}" \
  -H "MESSAGE_ID: ${MESSAGE_ID:-}" \
  -H "MODE_ID: ${MODE_ID:-}" \
  -H "APP_NAME: ${APP_NAME:-}" \
  -d '{"confirmCreateOrder": true, "flow": "general", "addressId": "987654321012345678", "cargoParamList": [{"offerId": "1234567890123456789", "specId": "456789012345678901", "quantity": 2}], "useRedEnvelope": "n"}'
```

## 接口：获取支付链接（paymentUrl）

### 调用规范

- 基本规则参考 `公共规则` -> `调用规范`
- **请求地址**：`${LINKFOX_TOOL_GATEWAY}/alibaba1688/paymentUrl`

### 请求参数

| 参数 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `confirmGetPaymentUrl` | boolean | 是 | 必须是 JSON boolean `true`。只获取支付链接，不自动打开、不自动支付。 |
| `orderIdList` | array<string> | 是 | 本次用户明确确认支付的已创建成功订单号数组，从 createOrder.orderList 成功项选择并去重；单订单兼容使用 createOrder.orderId。不得包含失败或结果未确认的子订单。 |

#### 脚本选项与运行约定

业务入口：`scripts/payment_url.py`。调用目标接口前自动调用 authorizedStores，未发现有效授权则停止。 用户中文独立确认后，由 Agent 填入 `confirmGetPaymentUrl=true`；必须是 JSON boolean true，字符串 "true"、数字 1 或其他变体均本地拒绝，返回 confirmation_required，退出码 2，不调用授权或业务接口。

公共 CLI、输出路径及缓存约定见本文件“采购脚本运行约定”。

### 响应结构

下表列出关键业务字段及语义类型；未限定的序列化类型和内部结构以实际返回为准，不补造缺失字段。业务字段可能位于顶层或 data 包装，以实际返回为准。

| 字段 | 类型 | 说明 |
|---|---|---|
| errcode | integer / string / null | 网关状态，按公共基础规则判断。 |
| errmsg | string | 网关消息，错误时保留原因。 |
| costToken | number | 若实际返回才报告消耗，不补造。 |
| success | boolean | 获取支付链接的业务结果。 |
| payUrl | string | 仅展示给用户手动打开，不自动支付、不无必要重复展示。 |
| errorMessage | string | 失败消息。 |
| errorCode | string / number | 失败码。 |

本地错误字段与脱敏约定见本文件“采购脚本本地错误与脱敏”。

### 响应码规则

#### 基础规则

- 基本规则参考 `公共规则` -> `响应码基本规则`。

#### 业务规则

- 只获取支付链接，不自动打开或支付。创建成功不代表用户同意获取支付链接。
- `1002` 表示参数缺失或不合法；检查必填项、枚举及数字字符串订单号。`1003` 为上游调用或业务失败，不自动重试；`1005` 为 1688 授权缺失或失效，重新走授权检查。
- `authorization_required` 为脚本本地授权拒绝，先发起授权再验证；不以动态数据库查询代替。

### curl 示例

仅在取得本次独立确认后执行；示例不是预先授权。

```bash
curl -H 'REQUEST_MODE: skill' -sS -X POST "${LINKFOX_TOOL_GATEWAY:-https://tool-gateway.linkfox.com}/alibaba1688/paymentUrl" \
  -H "Authorization: ${LINKFOX_AGENT_API_KEY:-$LINKFOXAGENT_API_KEY}" \
  -H "Content-Type: application/json" \
  -H "User-Agent: LinkFox-Skill/2.0" \
  -H "SESSION_ID: ${SESSION_ID:-}" \
  -H "MESSAGE_ID: ${MESSAGE_ID:-}" \
  -H "MODE_ID: ${MODE_ID:-}" \
  -H "APP_NAME: ${APP_NAME:-}" \
  -d '{"confirmGetPaymentUrl": true, "orderIdList": ["1234567890123456789"]}'
```

## 接口：查询订单列表（orderList）

### 调用规范

- **请求地址**：`${LINKFOX_TOOL_GATEWAY}/alibaba1688/orderList`，POST JSON，鉴权及超时沿用公共规则。
- 业务入口：`scripts/order_list.py`。每次调用前检查 `authorizedStores`；只读查询，无需写操作确认字段。
- 使用当前 LinkFox 用户绑定的 1688 买家授权，包含在 1688 直接下单的订单；不受 ERP 本地订单记录或本技能下单历史限制。接口只返回当前授权与应用权限内 1688 允许查询的数据。

### 请求参数

| 参数 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `page` | integer | 否 | 从 1 开始，默认 1。 |
| `pageSize` | integer | 否 | 1–20，默认 20；不自动裁剪超限值。 |
| `orderStatus` | string | 否 | 原始订单状态，如 `waitbuyerpay`、`waitsellersend`、`waitbuyerreceive`、`success`、`cancel`；不传则不限。 |
| `refundStatus` | string | 否 | 退款状态，如 `waitselleragree`、`refundsuccess`、`refundclose`。只筛选，不发起退款。 |
| `createStartTime` | string | 否 | 下单开始时间；带时区的 ISO 8601（如 `2026-11-01T00:00:00+08:00`）或 1688 时间格式（如 `20261101000000000+0800`）。 |
| `createEndTime` | string | 否 | 下单结束时间，格式同上，不能早于开始时间。 |
| `modifyStartTime` | string | 否 | 修改开始时间，格式同上。 |
| `modifyEndTime` | string | 否 | 修改结束时间，格式同上，不能早于修改开始时间。 |
| `sellerLoginId` | string | 否 | 卖家登录名，仅作为筛选条件。 |
| `sellerMemberId` | string | 否 | 卖家 memberId，仅作为筛选条件，不用于切换买家授权。 |
| `productName` | string | 否 | 商品名称筛选。 |
| `isHis` | boolean | 否 | 默认 `false` 查询当前表；`true` 查询历史订单表，两者分别分页，不自动合并。 |

不要传入 token、`gatewayUserId` 或其他用户的身份。身份由网关和服务端解析，不用 `sellerMemberId`、上下文 `memberId` 代替买家授权。

### 响应结构

业务字段可能位于顶层或 `data` 包装，沿用公共响应码规则。

| 字段 | 类型 | 说明 |
|---|---|---|
| `page` | integer | 当前页码，从 1 开始。 |
| `pageSize` | integer | 每页数量。 |
| `totalRecord` | integer | 当前筛选和所选订单表的总记录数。 |
| `hasNext` | boolean | 是否有下一页；翻页时保持其他筛选条件不变。 |
| `isHis` | boolean | 本次是否查询历史表。 |
| `orders` | array | 本页订单，结构同 `orderDetail`；列表未返回的收货或物流字段可为空，不会逐单补查。 |
| `orders[].aliOrderId` | string | 1688 订单号，可传给详情、状态和物流查询。 |
| `orders[].aliStatus` | string | 原始订单状态。 |
| `orders[].normalizedStatus` | string | 归一化状态，无法识别的状态为 `unknown`。 |
| `orders[].baseInfo` | object | 基础信息、供应商标识、时间、币种与金额。 |
| `orders[].productItems` | array | 商品、SKU、数量和金额。 |

空数组只表示本页在当前筛选与所选表下无结果；不推断账号从未下单，不自动试探其他筛选。上游失败不会转换成成功的空列表。单页结果不等于全部订单；当前表和历史表存在重复时按字符串订单号去重。

### curl 示例

```bash
curl -H 'REQUEST_MODE: skill' -sS -X POST "${LINKFOX_TOOL_GATEWAY:-https://tool-gateway.linkfox.com}/alibaba1688/orderList" \
  -H "Authorization: ${LINKFOX_AGENT_API_KEY:-$LINKFOXAGENT_API_KEY}" \
  -H "Content-Type: application/json" \
  -H "SESSION_ID: ${SESSION_ID:-}" \
  -H "MESSAGE_ID: ${MESSAGE_ID:-}" \
  -H "MODE_ID: ${MODE_ID:-}" \
  -H "APP_NAME: ${APP_NAME:-}" \
  -d '{"page":1,"pageSize":20,"orderStatus":"waitsellersend","createStartTime":"2026-11-01T00:00:00+08:00","isHis":false}'
```

## 接口：查询订单详情（orderDetail）

### 调用规范

- **请求地址**：`${LINKFOX_TOOL_GATEWAY}/alibaba1688/orderDetail`，POST JSON，鉴权及超时沿用公共规则。
- 业务入口：`scripts/order_detail.py`，自动授权前检；只读查询，无需写操作确认字段。
- 按当前授权买家视角实时查询，订单不必由本系统或本技能创建。订单归属和可见范围由 1688 授权校验。

### 请求参数

| 参数 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `aliOrderId` | string | 是 | 1688 正整数订单号字符串，不得作为 JSON 数字传入；可来自列表、用户提供或已确认的创建结果。 |

### 响应结构

| 字段 | 类型 | 说明 |
|---|---|---|
| `aliOrderId` | string | 1688 订单号，与查询对象一致。 |
| `aliStatus` | string | 原始状态。 |
| `normalizedStatus` | string | `created`、`paid`、`shipped`、`completed`、`cancelled` 或 `unknown`。 |
| `baseInfo.id` | string | 1688 订单号。 |
| `baseInfo.status/businessType/tradeType` | string | 原始订单状态、业务类型和交易类型。 |
| `baseInfo.sellerId/sellerLoginId` | string | 卖家标识。 |
| `baseInfo.createTime/modifyTime/payTime/completeTime/receivingTime` | string / null | 上游原始时间，不补造缺失时间。 |
| `baseInfo.currency` | string / null | 上游币种，不默认所有订单为人民币。 |
| `baseInfo.totalAmount/shippingFee/sumProductPayment/refund` | number / null | 订单总额、运费、商品款和退款额，单位元；保留上游值，不套用预览汇总金额的“分”单位。 |
| `baseInfo.refundStatus` | string / null | 退款状态。 |
| `productItems[].productId/skuId/subItemId/specId` | string / null | 商品、SKU、子订单和规格标识，保持字符串。 |
| `productItems[].name/status/refundStatus/unit` | string / null | 商品名、履约状态、退款状态和售卖单位。 |
| `productItems[].quantity` | number / null | 数量可能含小数，结合售卖单位理解。 |
| `productItems[].price/itemAmount/refund` | number / null | 单价、商品金额和退款额，单位元，保留上游值。 |
| `productItems[].productImgUrl` | string[] / null | 商品图片链接。 |
| `productItems[].skuInfos[].name/value` | string | 规格属性名称及值。 |
| `nativeLogistics.contactPerson/mobile/telephone` | string / null | 收货人及联系方式，按需展示并脱敏。 |
| `nativeLogistics.province/city/area/town/address/zip` | string / null | 收货地址与邮编，按需展示。 |
| `nativeLogistics.logisticsItems[].id/status` | string / null | 物流单 ID 与状态。 |
| `nativeLogistics.logisticsItems[].logisticsCompanyName/logisticsCompanyNo/logisticsBillNo` | string / null | 承运商名称、编码与运单号。 |
| `nativeLogistics.logisticsItems[].deliveredTime/arriveTime` | string / null | 发货和到达时间。轨迹另查 `logisticsTrace`。 |

未识别字段、令牌、内部上下文和原始响应不进入业务输出。没有订单或无权访问属于查询失败，不返回伪造的空详情。`1002` 为参数错误；`1003` 为上游或业务失败；`1005` 为授权失效。返回 `authorizeUrl` 时给用户手动打开并按授权流程核验，不自动重试查询或写操作。

### curl 示例

```bash
curl -H 'REQUEST_MODE: skill' -sS -X POST "${LINKFOX_TOOL_GATEWAY:-https://tool-gateway.linkfox.com}/alibaba1688/orderDetail" \
  -H "Authorization: ${LINKFOX_AGENT_API_KEY:-$LINKFOXAGENT_API_KEY}" \
  -H "Content-Type: application/json" \
  -H "SESSION_ID: ${SESSION_ID:-}" \
  -H "MESSAGE_ID: ${MESSAGE_ID:-}" \
  -H "MODE_ID: ${MODE_ID:-}" \
  -H "APP_NAME: ${APP_NAME:-}" \
  -d '{"aliOrderId":"9007199254740993"}'
```

## 接口：提交订单询盘（orderInquirySubmit）

### 调用规范

- POST `/alibaba1688/orderInquirySubmit`，脚本为 `scripts/order_inquiry_submit.py`。
- 订单询盘的算力消耗为 0 算力/次（限时）。
- 需使用当前 LinkFox 用户的 1688 买家授权。服务端逐单核对当前买家可访问的订单。
- 复述订单号与问题原文，取得对本次发送的明确确认。一次调用会发起一批询盘，重复 POST 可能再次发送。调用方应关闭此操作的自动重试。

### 请求参数

| 参数 | 类型 | 必填 | 说明 |
|---|---|---|---|
| orderIdList | string[] | 是 | 1–10 个不重复的已创建 1688 采购订单号。订单号按字符串传入。 |
| question | string | 是 | 本批订单共用的非空问题，保留用户确认的原文。 |
| confirmSend | boolean | 是 | 确认订单号与问题后传 JSON 布尔值 `true`。 |

```json
{
  "orderIdList": ["9007199254740993"],
  "question": "您好，请问这笔订单预计什么时候发货？",
  "confirmSend": true
}
```

### 响应字段

| 字段 | 类型 | 说明 |
|---|---|---|
| status | string | `SUBMITTED` 已受理、`REJECTED` 已拒绝、`UNKNOWN` 待核实。HTTP 200 或 `errcode=200` 仍须检查该业务状态。 |
| taskId | string / null | 1688 受理后返回的任务 ID。与 `SUBMITTED` 一起判断。 |
| traceId | string / null | 1688 业务追踪 ID。 |
| requestId | string / null | 响应带回的排查请求 ID。 |
| errorCode | string / null | 已识别的拒绝原因代码，可能为空。 |
| message | string / null | 提交回执说明。 |

`REJECTED` 时保留返回的排查字段。遇到 `gw.APIACLDecline` 时核实应用的询盘权限，遇到 `AUTHORIZATION_REQUIRED` 时核实买家授权，遇到 `ORDER_CHECK_FAILED` 时核对订单号和买家。回执缺失、连接中断或 `UNKNOWN` 时，先在旺旺核实发送状态，避免重复发给商家。`SUBMITTED` 表示 1688 已受理。采购人员在原买家账号的对应旺旺会话中查看商家回复。

## 接口：查询订单状态（orderStatus）

### 调用规范

- 基本规则参考 `公共规则` -> `调用规范`
- **请求地址**：`${LINKFOX_TOOL_GATEWAY}/alibaba1688/orderStatus`

### 请求参数

| 参数 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `aliOrderId` | string | 是 | 具体 1688 订单的数字字符串；创建后从 createOrder.orderList 已确认成功的子项取得，单订单兼容使用 createOrder.orderId。 |

#### 脚本选项与运行约定

业务入口：`scripts/order_status.py`。调用目标接口前自动调用 authorizedStores，未发现有效授权则停止。

公共 CLI、输出路径及缓存约定见本文件“采购脚本运行约定”。

### 响应结构

下表列出关键业务字段及语义类型；未限定的序列化类型和内部结构以实际返回为准，不补造缺失字段。业务字段可能位于顶层或 data 包装，以实际返回为准。

| 字段 | 类型 | 说明 |
|---|---|---|
| errcode | integer / string / null | 网关状态，按公共基础规则判断。 |
| errmsg | string | 网关消息，错误时保留原因。 |
| costToken | number | 若实际返回才报告消耗，不补造。 |
| aliOrderId | string | 1688 订单号。 |
| aliStatus | string | 1688 原始订单状态。 |
| normalizedStatus | string | 归一化履约状态，用于确认订单阶段。 |

本地错误字段与脱敏约定见本文件“采购脚本本地错误与脱敏”。

### 响应码规则

#### 基础规则

- 基本规则参考 `公共规则` -> `响应码基本规则`。

#### 业务规则

- 依据 aliStatus 和 normalizedStatus 判断履约阶段；不要主动连续轮询。
- `1002` 表示参数缺失或不合法；检查必填项、枚举及数字字符串订单号。`1003` 为上游调用或业务失败，不自动重试；`1005` 为 1688 授权缺失或失效，重新走授权检查。
- `authorization_required` 为脚本本地授权拒绝，先发起授权再验证；不以动态数据库查询代替。

### curl 示例

```bash
curl -H 'REQUEST_MODE: skill' -sS -X POST "${LINKFOX_TOOL_GATEWAY:-https://tool-gateway.linkfox.com}/alibaba1688/orderStatus" \
  -H "Authorization: ${LINKFOX_AGENT_API_KEY:-$LINKFOXAGENT_API_KEY}" \
  -H "Content-Type: application/json" \
  -H "User-Agent: LinkFox-Skill/2.0" \
  -H "SESSION_ID: ${SESSION_ID:-}" \
  -H "MESSAGE_ID: ${MESSAGE_ID:-}" \
  -H "MODE_ID: ${MODE_ID:-}" \
  -H "APP_NAME: ${APP_NAME:-}" \
  -d '{"aliOrderId": "1234567890123456789"}'
```

## 接口：查询物流（logistics）

### 调用规范

- 基本规则参考 `公共规则` -> `调用规范`
- **请求地址**：`${LINKFOX_TOOL_GATEWAY}/alibaba1688/logistics`

### 请求参数

| 参数 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `aliOrderId` | string | 是 | 具体 1688 订单的数字字符串；创建后从 createOrder.orderList 已确认成功的子项取得，单订单兼容使用 createOrder.orderId。 |

#### 脚本选项与运行约定

业务入口：`scripts/logistics.py`。调用目标接口前自动调用 authorizedStores，未发现有效授权则停止。

公共 CLI、输出路径及缓存约定见本文件“采购脚本运行约定”。

### 响应结构

下表列出关键业务字段及语义类型；未限定的序列化类型和内部结构以实际返回为准，不补造缺失字段。业务字段可能位于顶层或 data 包装，以实际返回为准。

| 字段 | 类型 | 说明 |
|---|---|---|
| errcode | integer / string / null | 网关状态，按公共基础规则判断。 |
| errmsg | string | 网关消息，错误时保留原因。 |
| costToken | number | 若实际返回才报告消耗，不补造。 |
| aliOrderId | string | 1688 订单号。 |
| logisticsOrders | array<object> | 物流单列表。 |
| logisticsOrders[].logisticsId | string | 物流单 ID，可用于轨迹查询。 |
| logisticsOrders[].logisticsBillNo | string | 运单号。 |
| logisticsOrders[].logisticsCompanyName | string | 承运公司名称。 |
| logisticsOrders[].status | string | 物流状态。 |

本地错误字段与脱敏约定见本文件“采购脚本本地错误与脱敏”。

### 响应码规则

#### 基础规则

- 基本规则参考 `公共规则` -> `响应码基本规则`。

#### 业务规则

- 多个物流单时，让用户确定轨迹查询目标，不任意合并不同物流单。
- `1002` 表示参数缺失或不合法；检查必填项、枚举及数字字符串订单号。`1003` 为上游调用或业务失败，不自动重试；`1005` 为 1688 授权缺失或失效，重新走授权检查。
- `authorization_required` 为脚本本地授权拒绝，先发起授权再验证；不以动态数据库查询代替。

### curl 示例

```bash
curl -H 'REQUEST_MODE: skill' -sS -X POST "${LINKFOX_TOOL_GATEWAY:-https://tool-gateway.linkfox.com}/alibaba1688/logistics" \
  -H "Authorization: ${LINKFOX_AGENT_API_KEY:-$LINKFOXAGENT_API_KEY}" \
  -H "Content-Type: application/json" \
  -H "User-Agent: LinkFox-Skill/2.0" \
  -H "SESSION_ID: ${SESSION_ID:-}" \
  -H "MESSAGE_ID: ${MESSAGE_ID:-}" \
  -H "MODE_ID: ${MODE_ID:-}" \
  -H "APP_NAME: ${APP_NAME:-}" \
  -d '{"aliOrderId": "1234567890123456789"}'
```

## 接口：查询物流轨迹（logisticsTrace）

### 调用规范

- 基本规则参考 `公共规则` -> `调用规范`
- **请求地址**：`${LINKFOX_TOOL_GATEWAY}/alibaba1688/logisticsTrace`

### 请求参数

| 参数 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `aliOrderId` | string | 是 | 具体 1688 订单的数字字符串；创建后从 createOrder.orderList 已确认成功的子项取得，单订单兼容使用 createOrder.orderId。 |
| `logisticsId` | string | 否 | 物流订单 ID；多个物流单时建议从 `logistics` 返回中选择。 |

#### 脚本选项与运行约定

业务入口：`scripts/logistics_trace.py`。调用目标接口前自动调用 authorizedStores，未发现有效授权则停止。

公共 CLI、输出路径及缓存约定见本文件“采购脚本运行约定”。

### 响应结构

下表列出关键业务字段及语义类型；未限定的序列化类型和内部结构以实际返回为准，不补造缺失字段。业务字段可能位于顶层或 data 包装，以实际返回为准。

| 字段 | 类型 | 说明 |
|---|---|---|
| errcode | integer / string / null | 网关状态，按公共基础规则判断。 |
| errmsg | string | 网关消息，错误时保留原因。 |
| costToken | number | 若实际返回才报告消耗，不补造。 |
| aliOrderId | string | 1688 订单号。 |
| logisticsId | string | 物流单 ID。 |
| traceList | array<object> | 轨迹列表。 |
| traceList[].traceTime | string | 轨迹时间，按 Asia/Shanghai 展示。 |
| traceList[].location | string | 地点。 |
| traceList[].traceDescription | string | 轨迹描述。 |
| traceList[].traceStatus | string | 轨迹状态。 |

本地错误字段与脱敏约定见本文件“采购脚本本地错误与脱敏”。

### 响应码规则

#### 基础规则

- 基本规则参考 `公共规则` -> `响应码基本规则`。

#### 业务规则

- 时间按 Asia/Shanghai 展示；不主动连续轮询。
- `1002` 表示参数缺失或不合法；检查必填项、枚举及数字字符串订单号。`1003` 为上游调用或业务失败，不自动重试；`1005` 为 1688 授权缺失或失效，重新走授权检查。
- `authorization_required` 为脚本本地授权拒绝，先发起授权再验证；不以动态数据库查询代替。

### curl 示例

```bash
curl -H 'REQUEST_MODE: skill' -sS -X POST "${LINKFOX_TOOL_GATEWAY:-https://tool-gateway.linkfox.com}/alibaba1688/logisticsTrace" \
  -H "Authorization: ${LINKFOX_AGENT_API_KEY:-$LINKFOXAGENT_API_KEY}" \
  -H "Content-Type: application/json" \
  -H "User-Agent: LinkFox-Skill/2.0" \
  -H "SESSION_ID: ${SESSION_ID:-}" \
  -H "MESSAGE_ID: ${MESSAGE_ID:-}" \
  -H "MODE_ID: ${MODE_ID:-}" \
  -H "APP_NAME: ${APP_NAME:-}" \
  -d '{"aliOrderId": "1234567890123456789", "logisticsId": "987654321"}'
```

## 接口：确认收货（confirmReceive）

### 调用规范

- 基本规则参考 `公共规则` -> `调用规范`
- **请求地址**：`${LINKFOX_TOOL_GATEWAY}/alibaba1688/confirmReceive`

### 请求参数

| 参数 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `aliOrderId` | string | 是 | 具体 1688 订单的数字字符串；创建后从 createOrder.orderList 已确认成功的子项取得，单订单兼容使用 createOrder.orderId。 |
| `confirmReceive` | boolean | 是 | 必须是 JSON boolean `true`。确认收货不可逆，需用户单独中文确认。 |

#### 脚本选项与运行约定

业务入口：`scripts/confirm_receive.py`。调用目标接口前自动调用 authorizedStores，未发现有效授权则停止。 用户中文独立确认后，由 Agent 填入 `confirmReceive=true`；必须是 JSON boolean true，字符串 "true"、数字 1 或其他变体均本地拒绝，返回 confirmation_required，退出码 2，不调用授权或业务接口。

公共 CLI、输出路径及缓存约定见本文件“采购脚本运行约定”。

### 响应结构

下表列出关键业务字段及语义类型；未限定的序列化类型和内部结构以实际返回为准，不补造缺失字段。业务字段可能位于顶层或 data 包装，以实际返回为准。

| 字段 | 类型 | 说明 |
|---|---|---|
| errcode | integer / string / null | 网关状态，按公共基础规则判断。 |
| errmsg | string | 网关消息，错误时保留原因。 |
| costToken | number | 若实际返回才报告消耗，不补造。 |
| success | boolean | 确认收货业务结果。 |
| aliOrderId | string | 1688 订单号。 |

本地错误字段与脱敏约定见本文件“采购脚本本地错误与脱敏”。

### 响应码规则

#### 基础规则

- 基本规则参考 `公共规则` -> `响应码基本规则`。

#### 业务规则

- 确认收货不可逆；查询物流、看到签收或询问状态不构成确认。
- `1002` 表示参数缺失或不合法；检查必填项、枚举及数字字符串订单号。`1003` 为上游调用或业务失败，不自动重试；`1005` 为 1688 授权缺失或失效，重新走授权检查。
- `authorization_required` 为脚本本地授权拒绝，先发起授权再验证；不以动态数据库查询代替。

### curl 示例

仅在取得本次独立确认后执行；示例不是预先授权。

```bash
curl -H 'REQUEST_MODE: skill' -sS -X POST "${LINKFOX_TOOL_GATEWAY:-https://tool-gateway.linkfox.com}/alibaba1688/confirmReceive" \
  -H "Authorization: ${LINKFOX_AGENT_API_KEY:-$LINKFOXAGENT_API_KEY}" \
  -H "Content-Type: application/json" \
  -H "User-Agent: LinkFox-Skill/2.0" \
  -H "SESSION_ID: ${SESSION_ID:-}" \
  -H "MESSAGE_ID: ${MESSAGE_ID:-}" \
  -H "MODE_ID: ${MODE_ID:-}" \
  -H "APP_NAME: ${APP_NAME:-}" \
  -d '{"aliOrderId": "1234567890123456789", "confirmReceive": true}'
```

## 接口：取消订单（cancelOrder）

### 调用规范

- 基本规则参考 `公共规则` -> `调用规范`
- **请求地址**：`${LINKFOX_TOOL_GATEWAY}/alibaba1688/cancelOrder`

### 请求参数

| 参数 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `aliOrderId` | string | 是 | 具体 1688 订单的数字字符串；创建后从 createOrder.orderList 已确认成功的子项取得，单订单兼容使用 createOrder.orderId。 |
| `confirmCancel` | boolean | 是 | 必须是 JSON boolean `true`。取消订单不可逆，需用户单独中文确认。 |
| `cancelReason` | string | 否 | 取消原因，非空时透传。 |
| `remark` | string | 否 | 备注，非空时透传。 |

#### 脚本选项与运行约定

业务入口：`scripts/cancel_order.py`。调用目标接口前自动调用 authorizedStores，未发现有效授权则停止。 用户中文独立确认后，由 Agent 填入 `confirmCancel=true`；必须是 JSON boolean true，字符串 "true"、数字 1 或其他变体均本地拒绝，返回 confirmation_required，退出码 2，不调用授权或业务接口。

公共 CLI、输出路径及缓存约定见本文件“采购脚本运行约定”。

### 响应结构

下表列出关键业务字段及语义类型；未限定的序列化类型和内部结构以实际返回为准，不补造缺失字段。业务字段可能位于顶层或 data 包装，以实际返回为准。

| 字段 | 类型 | 说明 |
|---|---|---|
| errcode | integer / string / null | 网关状态，按公共基础规则判断。 |
| errmsg | string | 网关消息，错误时保留原因。 |
| costToken | number | 若实际返回才报告消耗，不补造。 |
| success | boolean | 尝试取消订单的业务结果；不是退款或售后，不保证退款，由 1688 按状态判断能否取消。 |
| aliOrderId | string | 1688 订单号。 |
| orderId | string | 兼容出参；后续仍按接口要求使用 aliOrderId 或 orderIdList。 |
| message | string | 取消业务提示。 |

本地错误字段与脱敏约定见本文件“采购脚本本地错误与脱敏”。

### 响应码规则

#### 基础规则

- 基本规则参考 `公共规则` -> `响应码基本规则`。

#### 业务规则

- 仅未付款/待付款订单可进入取消确认；已付款待发货、已发货或已完成订单不得用取消接口代替退款售后，转到 1688 处理；已取消不重复调用。是否允许取消以 1688 状态判断与实际结果为准。
- `1002` 表示参数缺失或不合法；检查必填项、枚举及数字字符串订单号。`1003` 为上游调用或业务失败，不自动重试；`1005` 为 1688 授权缺失或失效，重新走授权检查。
- `authorization_required` 为脚本本地授权拒绝，先发起授权再验证；不以动态数据库查询代替。

### curl 示例

仅在取得本次独立确认后执行；示例不是预先授权。

```bash
curl -H 'REQUEST_MODE: skill' -sS -X POST "${LINKFOX_TOOL_GATEWAY:-https://tool-gateway.linkfox.com}/alibaba1688/cancelOrder" \
  -H "Authorization: ${LINKFOX_AGENT_API_KEY:-$LINKFOXAGENT_API_KEY}" \
  -H "Content-Type: application/json" \
  -H "User-Agent: LinkFox-Skill/2.0" \
  -H "SESSION_ID: ${SESSION_ID:-}" \
  -H "MESSAGE_ID: ${MESSAGE_ID:-}" \
  -H "MODE_ID: ${MODE_ID:-}" \
  -H "APP_NAME: ${APP_NAME:-}" \
  -d '{"aliOrderId": "1234567890123456789", "confirmCancel": true}'
```

## 接口：查询可开票金额（invoiceAmount）

### 调用规范

- 基本规则参考 `公共规则` -> `调用规范`
- **请求地址**：`${LINKFOX_TOOL_GATEWAY}/alibaba1688/invoiceAmount`

### 请求参数

| 参数 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `orderIds` | array<string> | 是 | 至少 1 个待查订单号，每项为数字字符串；创建后从 createOrder.orderList 已确认成功的子项取得并去重，单订单兼容使用 createOrder.orderId。 |

#### 脚本选项与运行约定

业务入口：`scripts/invoice_amount.py`。调用目标接口前自动调用 authorizedStores，未发现有效授权则停止。

公共 CLI、输出路径及缓存约定见本文件“采购脚本运行约定”。

### 响应结构

下表列出关键业务字段及语义类型；未限定的序列化类型和内部结构以实际返回为准，不补造缺失字段。业务字段可能位于顶层或 data 包装，以实际返回为准。

| 字段 | 类型 | 说明 |
|---|---|---|
| errcode | integer / string / null | 网关状态，按公共基础规则判断。 |
| errmsg | string | 网关消息，错误时保留原因。 |
| costToken | number | 若实际返回才报告消耗，不补造。 |
| success | boolean | 查询业务结果，false 也可能是 HTTP 200 的业务结果。 |
| code | string / number | 业务码。 |
| message | string | 业务消息。 |
| subCode | string | 子业务码。 |
| subMessage | string | 子业务消息。 |
| retCodes | array | 逐单返回码，与 orderInvoiceAmountModelList 逐项对应；元素结构以实际返回为准。 |
| orderInvoiceAmountModelList | array<object> | 逐单可开票金额。 |
| orderInvoiceAmountModelList[].orderId | string | 1688 订单号。 |
| orderInvoiceAmountModelList[].amount | number | 可开票金额，单位分；原样传给 invoiceApply，不换算或自行计算。 |

本地错误字段与脱敏约定见本文件“采购脚本本地错误与脱敏”。

### 响应码规则

#### 基础规则

- 基本规则参考 `公共规则` -> `响应码基本规则`。

#### 业务规则

- success=false（如订单不存在、已取消或不可开票）但 HTTP 200 属业务结果，不直接判传输异常。结合 retCodes 与金额列表逐单判断，无法取得金额的订单不进入申请；amount 为分并原样传递。
- `1002` 表示参数缺失或不合法；检查必填项、枚举及数字字符串订单号。`1003` 为上游调用或业务失败，不自动重试；`1005` 为 1688 授权缺失或失效，重新走授权检查。
- `authorization_required` 为脚本本地授权拒绝，先发起授权再验证；不以动态数据库查询代替。

### curl 示例

```bash
curl -H 'REQUEST_MODE: skill' -sS -X POST "${LINKFOX_TOOL_GATEWAY:-https://tool-gateway.linkfox.com}/alibaba1688/invoiceAmount" \
  -H "Authorization: ${LINKFOX_AGENT_API_KEY:-$LINKFOXAGENT_API_KEY}" \
  -H "Content-Type: application/json" \
  -H "User-Agent: LinkFox-Skill/2.0" \
  -H "SESSION_ID: ${SESSION_ID:-}" \
  -H "MESSAGE_ID: ${MESSAGE_ID:-}" \
  -H "MODE_ID: ${MODE_ID:-}" \
  -H "APP_NAME: ${APP_NAME:-}" \
  -d '{"orderIds": ["1234567890123456789"]}'
```

## 接口：申请开票（invoiceApply）

### 调用规范

- 基本规则参考 `公共规则` -> `调用规范`
- **请求地址**：`${LINKFOX_TOOL_GATEWAY}/alibaba1688/invoiceApply`

### 请求参数

| 参数 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `confirmApplyInvoice` | boolean | 是 | 必须是 JSON boolean `true`。申请开票高风险且不可逆，需用户单独中文确认。 |
| `invoiceApplyModelList` | array<object> | 是 | 开票申请列表，至少 1 项，每项见下「开票申请逐单模型」。 |
| `invoiceApplyModelList[].orderId` | string | 是 | 1688 订单 ID，数字字符串。 |
| `invoiceApplyModelList[].amount` | number | 是 | 从 invoiceAmount 返回值原样获取，单位分，不换算或计算。 |
| `invoiceApplyModelList[].invoiceType` | string | 是 | VATAX_COMM（增值税普通发票）/ VATAX_SPEC（增值税专用发票）。 |
| `invoiceApplyModelList[].purchaserInvoiceTitleModel` | object | 是 | 买家发票抬头，字段见下表。企业抬头建议经 1688 trade.invoiceTitle.getPageList 查到既有抬头后原样传入，避免手填不一致；本技能不提供该上游接口。 |

#### purchaserInvoiceTitleModel 字段

| 字段 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `titleType` | string | 是 | `PERSONAL`（个人和社会组织）/ `COMPANY`（企业） |
| `title` | string | 是 | 发票抬头 |
| `taxpayerIdentify` | string | 条件必填 | 纳税人识别号，**企业开票必填** |
| `bankName` | string | 条件必填 | 开户行，**企业开专票必填** |
| `bankAccountId` | string | 条件必填 | 银行账号，**企业开专票必填** |
| `registerAddress` | string | 条件必填 | 企业注册地址，**企业开专票必填** |
| `registerPhone` | string | 条件必填 | 企业电话，**企业开专票必填** |

上表条件必填规则：COMPANY 不论普票/专票均须填 taxpayerIdentify；COMPANY 且 VATAX_SPEC 还须填 bankName、bankAccountId、registerAddress、registerPhone；PERSONAL 可不填以上条件字段。违反时由服务端返回 1002，且不调用 1688 上游；本地 CLI 仅校验独立确认及采购默认值，不声称已校验发票资料。

#### 脚本选项与运行约定

业务入口：`scripts/invoice_apply.py`。调用目标接口前自动调用 authorizedStores，未发现有效授权则停止。 用户中文独立确认后，由 Agent 填入 `confirmApplyInvoice=true`；必须是 JSON boolean true，字符串 "true"、数字 1 或其他变体均本地拒绝，返回 confirmation_required，退出码 2，不调用授权或业务接口。

公共 CLI、输出路径及缓存约定见本文件“采购脚本运行约定”。

### 响应结构

下表列出关键业务字段及语义类型；未限定的序列化类型和内部结构以实际返回为准，不补造缺失字段。业务字段可能位于顶层或 data 包装，以实际返回为准。

| 字段 | 类型 | 说明 |
|---|---|---|
| errcode | integer / string / null | 网关状态，按公共基础规则判断。 |
| errmsg | string | 网关消息，错误时保留原因。 |
| costToken | number | 若实际返回才报告消耗，不补造。 |
| success | boolean | 批量顶层结果，必须继续遍历逐单列表。 |
| code | string / number | 业务码。 |
| message | string | 业务消息。 |
| subCode | string | 子业务码。 |
| subMessage | string | 子业务消息。 |
| successList | array<object> | 申请成功逐单列表。 |
| failedList | array<object> | 申请失败逐单列表。 |
| successList[].orderId | string | 1688 订单号。 |
| successList[].outBizId | string | 外部业务编号。 |
| successList[].result | 未限定 | 逐单申请结果，保留原类型。 |
| successList[].tradeOrderCompleted | boolean | true 表示交易已完结。 |
| successList[].errorCode | string | 逐单错误码；INVOICE_ALREADY_APPLIED 表示历史已开票。 |
| successList[].errorDesc | string | 逐单错误说明。 |
| failedList[].orderId | string | 1688 订单号。 |
| failedList[].outBizId | string | 外部业务编号。 |
| failedList[].result | 未限定 | 逐单申请结果，保留原类型。 |
| failedList[].tradeOrderCompleted | boolean | true 表示交易已完结。 |
| failedList[].errorCode | string | 逐单错误码；INVOICE_ALREADY_APPLIED 表示历史已开票。 |
| failedList[].errorDesc | string | 逐单错误说明。 |

本地错误字段与脱敏约定见本文件“采购脚本本地错误与脱敏”。

### 响应码规则

#### 基础规则

- 基本规则参考 `公共规则` -> `响应码基本规则`。

#### 业务规则

- 遍历 successList / failedList，批量逐单成败独立。failedList 中 INVOICE_ALREADY_APPLIED 按“已开票”处理。业务失败 HTTP 仍可为 200；code=1003 或 HTTP 4xx/5xx 表示传输/上游异常，须同时遵守公共基础规则。开票成功不可系统侧回滚，红冲联系商家；不自动重放或自动联动多订单批量申请。
- `1002` 表示参数缺失或不合法；检查必填项、枚举及数字字符串订单号。`1003` 为上游调用或业务失败，不自动重试；`1005` 为 1688 授权缺失或失效，重新走授权检查。
- `authorization_required` 为脚本本地授权拒绝，先发起授权再验证；不以动态数据库查询代替。

### curl 示例

仅在取得本次独立确认后执行；示例不是预先授权。

```bash
curl -H 'REQUEST_MODE: skill' -sS -X POST "${LINKFOX_TOOL_GATEWAY:-https://tool-gateway.linkfox.com}/alibaba1688/invoiceApply" \
  -H "Authorization: ${LINKFOX_AGENT_API_KEY:-$LINKFOXAGENT_API_KEY}" \
  -H "Content-Type: application/json" \
  -H "User-Agent: LinkFox-Skill/2.0" \
  -H "SESSION_ID: ${SESSION_ID:-}" \
  -H "MESSAGE_ID: ${MESSAGE_ID:-}" \
  -H "MODE_ID: ${MODE_ID:-}" \
  -H "APP_NAME: ${APP_NAME:-}" \
  -d '{"confirmApplyInvoice": true, "invoiceApplyModelList": [{"orderId": "1234567890123456789", "amount": 30500, "invoiceType": "VATAX_COMM", "purchaserInvoiceTitleModel": {"titleType": "COMPANY", "title": "深圳某某科技有限公司", "taxpayerIdentify": "91440300MA5XXXXXX"}}]}'
```

## Feedback

> 该接口与上方工具接口不同，**请勿混用两个基础地址**。

- **POST** `https://skill-api.linkfox.com/api/v1/public/feedback`
- **请求内容类型**：`Content-Type: application/json`

```json
{
  "skillName": "linkfox-1688-procurement",
  "sentiment": "<可选项: POSITIVE / NEUTRAL / NEGATIVE>",
  "category": "<可选项: BUG / COMPLAINT / SUGGESTION / OTHER>",
  "content": "<反馈内容>"
}
```
