# Temu 美国站商品列表接口说明

对应脚本：`scripts/us_manage_list_query.py`。网关及兼容运行约定见 [api.md](../api.md)。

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

## 接口：商品列表（bg.local.goods.list.query）

> Partner 官方文档：https://partner-us.temu.com/documentation?menu_code=fb16b05f7a904765aac4af3a24b87d4a&sub_menu_code=d2a836cf1711473ba1f83597a1b52fb0

### 调用规范

- 基本规则参考 `公共规则` -> `调用规范`
- **请求地址**：`${LINKFOX_TOOL_GATEWAY}/temu/proxy`

### 请求参数

**用途说明：**商品列表。

#### 网关 POST Body

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| site | string | 是 | 本技能默认 `us`；兼容 `cn`、`partner`、`global`、`eu`，须与令牌来源一致。 |
| managementType | string | 是 | 默认 `semi-managed`，兼容 `full-managed`；区分店铺托管类型。 |
| accessToken | string | 与 storeKey 二选一 | Temu 店铺令牌；传入时优先于本地令牌。 |
| storeKey | string | 脚本兼容 | 本地店铺键，脚本读取令牌后仅发送 accessToken，不将 storeKey 发给网关。 |
| tokenPurpose | string | 否 | 本技能店铺令牌默认用途 `product-inventory`；用于本地定位，不发往网关。 |
| type | string | 是 | 固定为 `bg.local.goods.list.query`；大小写与原值一致。 |
| params | object | 否 | Temu 业务参数；本接口的 request 及其子字段见下文。 |

#### 脚本参数与运行约定

| 参数 / 选项 | 类型 | 必填 | 说明 |
|------|------|------|------|
| token / linkfoxToken / linkfox_token | string | 否 | 按此顺序优先于环境变量读取 LinkFox Key；不进入业务参数。 |
| site / managementType / tokenPurpose | string | 否 | 美国站包装器使用上表默认值；通用 temu_proxy.py 要求显式提供 site、managementType，本地令牌用途默认 default。 |
| params | object | 否 | 如为对象，优先作为完整业务参数；否则美国站包装器将顶层非保留字段作为业务参数。 |
| --inline | CLI flag | 否 | 强制全量打印响应，仍保存完整文件。 |
| --no-cache | CLI flag | 否 | 兼容选项；业务封装始终传入，禁用响应缓存。 |

#### Temu 业务参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| request | OBJECT | 否 | 官方业务参数对象；下文子字段必填性、嵌套关系和限制仍须遵守。 |

```text
params
└── request (OBJECT, 选填)
    ├── pageNo / pageSize              ← 均必填
    ├── orderField / orderType
    ├── goodsSearchType                ← 必填（INTEGER 枚举）
    ├── goodsStatusFilterType          ← 必填（新版）
    ├── goodsSubStatusFilterType       ← 选填（新版）
    ├── searchText / statusFilterType
    ├── crtFrom / crtTo
    ├── goodsIdList / catIdList
    ├── goodsStatusChangeTimeFrom / goodsStatusChangeTimeTo
    └── goodsSearchTags
```

##### `request` 内字段

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| pageNo | INTEGER | **是** | 页码，用于分页 |
| pageSize | INTEGER | **是** | 每页条数，**上限 100** |
| orderField | STRING | 否 | 排序字段：`goodsId`、`createTime`、`goodsName`、`outGoodsSn`、`quantity`、`price`；默认按创建时间 |
| orderType | INTEGER | 否 | `0` 降序（默认），`1` 升序 |
| goodsSearchType | INTEGER | **是** | 商品状态筛选，见下表 |
| searchText | STRING | 否 | 搜索文本，支持按 **goodsName** 或 **goodsId** |
| statusFilterType | INTEGER | 否 | 子状态筛选类型，参见 Partner「Goods status description」 |
| crtFrom | LONG | 否 | 创建时间起，13 位毫秒时间戳 |
| crtTo | LONG | 否 | 创建时间止，13 位毫秒时间戳 |
| goodsIdList | LONG[] | 否 | 商品 ID 列表 |
| catIdList | LONG[] | 否 | 类目 ID 列表，支持叶子/非叶子类目，可批量 |
| goodsStatusFilterType | INTEGER | **是** | 商品状态筛选（**新版字段**），具体取值见 Partner 文档 |
| goodsSubStatusFilterType | INTEGER | 否 | 商品子状态筛选（**新版字段**） |
| goodsStatusChangeTimeFrom | LONG | 否 | 商品状态变更时间起（时间戳） |
| goodsStatusChangeTimeTo | LONG | 否 | 商品状态变更时间止（时间戳） |
| goodsSearchTags | INTEGER[] | 否 | `1` 低流量，`4` 流量受限 |

###### `goodsSearchType` 枚举

| 值 | 说明 |
|----|------|
| `1` | 在售/下架 |
| `4` | 尚未发布 |
| `5` | 草稿 |
| `6` | 已删除 |

> 官方同时标记 **`goodsSearchType`** 与 **`goodsStatusFilterType`** 为必填；调用时需同时传入（`goodsStatusFilterType` 取值以 Partner「Goods status description」为准）。

> **勿**使用字段名 `createTimeFrom`/`createTimeTo`（官方为 **`crtFrom`/`crtTo`**）；**勿**用单值 `catId`（官方为 **`catIdList`**）。

### 响应结构

#### LinkFox 网关与脚本输出

| 字段 | 类型 | 说明 |
|------|------|------|
| errcode | integer / string / null | 如存在，严格按公共响应码基本规则判断。 |
| errmsg | string | 网关错误说明；保留原始内容。 |
| code | integer | 本技能网关业务错误码，1002 表示参数或 Token 问题，1003 表示转发失败；不能用它替代公共 errcode 规则。 |
| body | string | Temu 原始 JSON 字符串；按原始内容保存。 |
| temuBody | object / array / scalar | 仅脚本加工字段：body 为有效 JSON 字符串时解析生成；无效或空字符串不补造。 |
| _httpStatus | integer / null | 仅脚本附加：本次请求网关的实际 HTTP 状态，连接失败为 null；用于判断 HTTP 401/402 等传输结果。完整响应和标准输出均保留，不是网关或 Temu 业务字段。 |

以下表格描述 body 解析后的 Temu 业务对象（脚本输出的 temuBody），不表示网关顶层字段。

```text
response
├── success
├── errorCode
├── errorMsg
└── result
    ├── pageNo
    ├── total
    └── goodsList[]
        ├── goodsId / goodsName / specName / thumbUrl
        ├── outGoodsSn / status4VO / subStatus4VO
        ├── currency / marketPrice / listPrice / price / retailPrice
        ├── outSkuSnList / skuIdList / skuInfoList
        ├── quantity / crtTime / goodsStatusChangeTime
        ├── catId / brandId / trademarkId
        ├── costTemplateId / shipmentLimitSecond
        ├── goodsShowSubStatus / lowTrafficTag / restrictedTrafficTag
        └── ...
```

| 参数 | 类型 | 说明 |
|------|------|------|
| success | BOOLEAN | 当前请求是否成功 |
| errorCode | INTEGER | 错误码 |
| errorMsg | STRING | 错误信息 |
| result | OBJECT | 业务结果 |
| result.pageNo | INTEGER | 结果集当前页码 |
| result.total | LONG | 结果集总条数 |
| result.goodsList | OBJECT[] | 商品列表 |

##### `result.goodsList[]`

| 参数 | 类型 | 说明 |
|------|------|------|
| goodsId | LONG | 商品唯一 ID |
| goodsName | STRING | 商品标题 |
| specName | STRING | 规格/类型 |
| thumbUrl | STRING | 缩略图 URL |
| outGoodsSn | STRING | 外部商品编码 |
| status4VO | INTEGER | 商品状态（如 `1` 在售、`4` 未发布等） |
| subStatus4VO | INTEGER | 商品子状态（含义依业务） |
| currency | STRING | 价格币种 |
| marketPrice | LONG | 市场价/建议零售价 |
| listPrice | OBJECT | 市场价/建议零售价（结构化，子字段见 Partner 展开） |
| price | STRING | 售价/零售价 |
| retailPrice | OBJECT | 售价/零售价（结构化，子字段见 Partner 展开） |
| outSkuSnList | STRING[] | 外部 SKU 编码列表 |
| skuIdList | LONG[] | SKU 编号列表 |
| quantity | INTEGER | 库存数量 |
| crtTime | LONG | 创建时间，Unix **秒** |
| goodsStatusChangeTime | STRING | 商品状态变更时间（时间戳格式） |
| catId | LONG | 类目 ID |
| brandId | LONG | 品牌 ID |
| trademarkId | LONG | 商标 ID |
| costTemplateId | STRING | 配送选项 ID，逗号分隔 |
| shipmentLimitSecond | LONG | 接单至可发货间隔（秒） |
| skuInfoList | OBJECT[] | SKU 信息列表（子字段见 Partner 展开） |
| goodsShowSubStatus | INTEGER | 商品展示子状态（**新版字段**） |
| lowTrafficTag | INTEGER | `1` 低流量，`2` 非低流量 |
| restrictedTrafficTag | INTEGER | `1` 流量受限，`2` 流量未受限 |

> 响应中状态字段为 **`status4VO` / `subStatus4VO`**，勿写成 `status` / `subStatus`。`listPrice`、`retailPrice`、`skuInfoList` 在 Partner 文档中为可展开对象，子字段以官方为准。

#### 与 `temu.local.goods.list.retrieve` 对比

| 项 | `bg.local.goods.list.query` | `temu.local.goods.list.retrieve` |
|----|----------------------------|----------------------------------|
| 分页 | `pageNo` + `pageSize`（均必填） | `pageToken` + `pageSize` |
| 主状态筛选 | `goodsSearchType`（INTEGER 1/4/5/6） | 游标检索侧字段以 Partner 为准 |
| 新版状态 | `goodsStatusFilterType`（必填） | — |
| 创建时间 | `crtFrom` / `crtTo` | 多为 `goodsCreateTimeFrom` / `To` |
| ID 列表 | `goodsIdList`（LONG[]） | 多为 STRING[] |

### 响应码规则

#### 基础规则

- 基本规则参考 `公共规则` -> `响应码基本规则`。

#### 业务规则

- 按公共基础规则确认网关正常后，检查本技能 code（1002 / 1003 为失败），再解析 body；Temu success 为 false 时依据 errorCode / errorMsg 解释原因，保留原始响应。
- 仅根据本接口返回的业务字段报告结果；未展开的 result 子字段以实际响应为准，不套用其他接口或补造字段。

### curl 示例

```bash
curl -H 'REQUEST_MODE: skill' -sS -X POST "${LINKFOX_TOOL_GATEWAY:-https://tool-gateway.linkfox.com}/temu/proxy" \
  -H "Authorization: ${LINKFOX_AGENT_API_KEY:-$LINKFOXAGENT_API_KEY}" \
  -H "Token: ${LINKFOX_AGENT_API_KEY:-$LINKFOXAGENT_API_KEY}" \
  -H "Content-Type: application/json" \
  -H "User-Agent: LinkFox-Skill/2.0" \
  -d '{
  "site": "us",
  "managementType": "semi-managed",
  "accessToken": "TOKEN",
  "type": "bg.local.goods.list.query",
  "params": {
    "request": {
      "pageNo": 1,
      "pageSize": 20,
      "goodsSearchType": 1,
      "goodsStatusFilterType": 0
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
  "skillName": "linkfox-temu-manage-product-us",
  "sentiment": "<可选项: POSITIVE / NEUTRAL / NEGATIVE>",
  "category": "<可选项: BUG / COMPLAINT / SUGGESTION / OTHER>",
  "content": "<反馈内容>"
}
```
