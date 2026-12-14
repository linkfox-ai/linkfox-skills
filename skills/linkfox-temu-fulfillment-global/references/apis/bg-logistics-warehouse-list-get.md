# 店铺仓库列表 接口说明

[接口导航与运行约定](../api.md)

## 通用调用规范

调用 LinkFox HTTP 接口时，在请求头中携带 `REQUEST_MODE: skill`。

## 公共规则

### 调用规范

- **请求基础地址**：`LINKFOX_TOOL_GATEWAY` 默认 `https://tool-gateway.linkfox.com`
- **请求方式**：POST, HTTP 超时 150s
- **请求头**
  - Content-Type: application/json
  - User-Agent: LinkFox-Skill/2.0
  - Authorization: <api_key> (<api_key> 从环境变量 `LINKFOX_AGENT_API_KEY` 或 `LINKFOXAGENT_API_KEY` 读取，未配置则按 SKILL.md 的 **## 解决认证和算力问题** 处理)

### 响应码基本规则

- **正常响应**: HTTP 状态码为 `200`–`299`，且响应体的 `errcode` 不存在、为 `null`、为空字符串（含纯空白）或为 `200`–`299`（数字或数字字符串）。
- **未正常响应**: HTTP 状态码不属于 `200`–`299`，或响应体的 `errcode` 为非空且不属于 `200`–`299` 的值；`0` 和 `false` 不视为空。
- **认证或用量错误**: HTTP 状态码为 `401` / `402`，按 onboarding.md 的指引处理
- **其他情况**: 依据响应体的 `errmsg` 判断具体原因

## 接口：店铺仓库列表（bg.logistics.warehouse.list.get）

### 调用规范

- 基本规则参考 `公共规则` -> `调用规范`
- **请求地址**：`${LINKFOX_TOOL_GATEWAY}/temu/proxy`

### 使用限制

**说明：** （获取店铺仓库信息；购标前筛选支持 Temu 面单的仓库、取 `warehouseId` / `selfShippingWarehouseId` 等）。

> **网关鉴权字段**由本 skill 网关脚本处理；业务参数见下方 `request`。建议使用 **`tokenPurpose=order-shipping`**。  
> 下游 **`linkfox-temu-fulfillment-global`** 的 `bg.logistics.shipment.v2.confirm` 等接口中的 **`selfShippingWarehouseId`** 可来自本接口返回的 **`warehouseId`**。

### 请求参数

#### 网关 POST Body

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| site | string | 是 | 本技能为 `global`；Global 业务脚本默认此值，不能因上游主机相同而改用 US/EU 店铺令牌。 |
| managementType | string | 是 | 本技能业务为 `semi-managed`，Global 业务脚本默认此值。 |
| accessToken | string | 与 storeKey 二选一 | Temu 店铺令牌；HTTP 请求必须携带。脚本可从本地 storeKey 解析后填入。 |
| storeKey | string | 仅脚本，与 accessToken 二选一 | 本地令牌键；脚本按 site、managementType、tokenPurpose 解析，不将此键发送给网关。 |
| tokenPurpose | string | 否，仅脚本 | 本技能默认 `order-shipping`，用于选择本地令牌，不进入网关 Body。 |
| type | string | 是 | 本接口的操作标识，见下方。专用脚本固定该值，通用代理须传入。 |
| params | object | 否 | 原样转发的业务参数；本接口字段见下方。 |
| params.request | OBJECT | 否（官方顶层） | Temu Request 表标为选填；包含必填子字段或接口要求时须提供完整对象。 |

#### 脚本 JSON 与 CLI

| 参数 / 选项 | 类型 | 必填 | 说明 |
|------|------|------|------|
| token / linkfoxToken / linkfox_token | string | 否 | LinkFox 用户密钥兼容别名，按此顺序优先于环境变量；仅用于请求头，不作为业务参数。 |
| params | object | 否 | 显式提供对象时优先转发该对象；否则 Global 脚本将非保留顶层字段作为 params，包括 request。 |
| --inline | CLI flag | 否 | 强制完整打印，仍保存完整响应。 |
| --no-cache | CLI flag | 否 | 业务封装调用公共 run 时始终附加；不读取或写入响应缓存。 |

保留键为 token、linkfoxToken、linkfox_token、accessToken、storeKey、site、managementType、tokenPurpose、type、params。通用入口 `temu_proxy.py` 只接受显式 params 对象；Global 入口兼容顶层业务字段。认证、本地令牌与输出约定见 [运行约定](../api.md#运行约定)。

本接口 `type` 固定为 `bg.logistics.warehouse.list.get`。

#### Temu 业务参数层级

```text
params
└── request (OBJECT, 选填)
    └── returnEnableBuyShippingLabelOnly    ← 选填
```

#### `request` 内字段

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| returnEnableBuyShippingLabelOnly | BOOLEAN | 否 | 是否仅返回支持购买 Temu 物流面单（Buy Shipping Label）的仓库，见下表 |

##### `returnEnableBuyShippingLabelOnly`

| 值 / 行为 | 说明 |
|-----------|------|
| `true` | Only warehouses that support purchasing Temu shipping labels will be returned（仅返回支持购买 Temu 物流面单的仓库） |
| `false` | All warehouses will be returned (regardless of Temu shipping label support)（返回全部仓库，不论是否支持 Temu 面单） |
| 不传（默认） | Default behavior: all warehouses will be returned (same as `false`)（默认与 `false` 相同，返回全部仓库） |

> 官方表将顶层 **`request`** 标为选填（False）；筛选购标仓库时建议显式传 **`returnEnableBuyShippingLabelOnly: true`**。

### 响应结构

#### LinkFox 网关与脚本输出

| 字段 | 类型 | 说明 |
|------|------|------|
| errcode | integer / string / null | 若返回，按公共响应码基本规则判断，不能把 0 或 false 视为空。 |
| errmsg | string | 若返回，保留完整网关错误消息。 |
| code | integer | 网关错误码：1002 为参数或 LinkFox Token 无效，1003 为转发失败；不替代外层 HTTP 与 errcode 判断。 |
| body | string | 原始 Temu JSON 字符串，保留原值。 |
| temuBody | object / array / scalar | 脚本仅在非空 body 可解析为 JSON 时添加；不强制改写其结构，解析失败仍保留 body。 |
| transportHttpStatus | integer / null | 脚本记录的 LinkFox 外层 HTTP 状态，连接失败为 null。 |

以下为 body 解析后的 Temu 业务结构；如存在 response 包装，读取其内对象，否则读取根对象。

| 字段 | 类型 | 说明 |
|------|------|------|
| response | OBJECT | Partner 表的 Temu 响应包装；实际响应可能直接使用根对象，不能假定每次都有此层。 |

```text
response
├── success
├── errorCode
├── errorMsg
└── result (OBJECT)
    └── warehouseList[] (OBJECT[])
        ├── defaultWarehouse
        ├── pushOrderToOpenPlatform
        ├── warehouseId
        ├── cooperativeWarehouseAuthorizationStatus
        ├── warehouseBrand
        ├── supportsUspsGroundAdvantage
        ├── regionId1
        ├── warehouseName
        ├── warehouseManagementType
        └── enableBuyShippingLabel
```

#### 顶层字段

| 参数 | 类型 | 说明 |
|------|------|------|
| success | BOOLEAN | success（当前请求是否成功，True 成功，False 失败） |
| errorCode | INTEGER | error code（错误码） |
| errorMsg | STRING | error message（错误信息） |
| result | OBJECT | result（业务结果对象） |

#### `result` 内字段

| 参数 | 类型 | 说明 |
|------|------|------|
| warehouseList | OBJECT[] | 店铺仓库列表 |

##### `warehouseList[]` 元素字段

> 下列字段来自 Partner **Response Example** 与接口结构；若 Partner 在线文档 Response 表有补充说明，以在线表为准。

| 参数 | 类型 | 说明 |
|------|------|------|
| defaultWarehouse | BOOLEAN | 是否为默认仓库 |
| pushOrderToOpenPlatform | BOOLEAN | 是否将订单推送到开放平台 |
| warehouseId | STRING | Warehouse ID（仓库 ID；自发货确认等接口中的 **`selfShippingWarehouseId`** 通常使用此值） |
| cooperativeWarehouseAuthorizationStatus | BOOLEAN | 合作仓授权状态 |
| warehouseBrand | STRING | Warehouse brand（仓库品牌/品牌名） |
| supportsUspsGroundAdvantage | BOOLEAN | 是否支持 USPS Ground Advantage |
| regionId1 | INTEGER | Region ID（区域 ID，一级区域编码） |
| warehouseName | STRING | Warehouse name（仓库名称） |
| warehouseManagementType | INTEGER | Warehouse management type（仓库管理类型；具体枚举以 Partner 文档为准） |
| enableBuyShippingLabel | BOOLEAN | 是否支持购买 Temu 物流面单（Buy Shipping Label）；与入参 **`returnEnableBuyShippingLabelOnly=true`** 筛选逻辑相关 |

> 调用成功时先判断 **`response.success === true`**，再遍历 **`result.warehouseList`**。购标流程可优先选择 **`enableBuyShippingLabel === true`** 的仓库。

### 响应码规则

#### 基础规则

基本规则参考 `公共规则` -> `响应码基本规则`。

#### 业务规则

- 网关 `code=1002` 时核对参数与 LinkFox Token；`code=1003` 时核对 Temu 令牌、用途、白名单和转发错误，不视为 Temu 履约成功。
- 网关正常后解析 body；Temu `success` 为 true 才读取业务结果，失败时保留 errorCode、errorMsg。请求被接受与面单、预约、履约最终完成须分别判断。

- 业务错误按实际返回的 errorCode、errorMsg 解释，不预设独立错误码枚举。

### curl 示例

```bash
curl -H 'REQUEST_MODE: skill' -sS -X POST "${LINKFOX_TOOL_GATEWAY:-https://tool-gateway.linkfox.com}/temu/proxy" \
  -H "Authorization: ${LINKFOX_AGENT_API_KEY:-$LINKFOXAGENT_API_KEY}" \
  -H "Token: ${LINKFOX_AGENT_API_KEY:-$LINKFOXAGENT_API_KEY}" \
  -H "Content-Type: application/json" \
  -H "User-Agent: LinkFox-Skill/2.0" \
  -d '{
  "site": "global",
  "managementType": "semi-managed",
  "accessToken": "TOKEN",
  "type": "bg.logistics.warehouse.list.get",
  "params": {
    "request": {
      "returnEnableBuyShippingLabelOnly": true
    }
  }
}'
```

## Feedback

> 该接口与上方工具接口不同，**请勿混用两个基础地址**。

- **POST** `https://skill-api.linkfox.com/api/v1/public/feedback`
- **请求内容类型**：`Content-Type: application/json`

```json
{
  "skillName": "linkfox-temu-fulfillment-global",
  "sentiment": "<可选项: POSITIVE / NEUTRAL / NEGATIVE>",
  "category": "<可选项: BUG / COMPLAINT / SUGGESTION / OTHER>",
  "content": "<反馈内容>"
}
```
