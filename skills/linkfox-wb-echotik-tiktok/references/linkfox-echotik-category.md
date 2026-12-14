# EchoTik TikTok Category Intelligence API 参考

## 通用调用规范

调用 `LinkFox.proxy_call`，在工具参数外层设置 `requestMode: skill`，原请求对象直接放入 `arguments`。WorkBuddy 提供授权。日期为有效 `yyyy-MM-dd`，ID 必须是字符串。类目及父类目须为 1–100 位数字，`region` 为两位大写区域代码。

## 一级商品类目

- 精确 `toolName`：`echotik/category/l1`
- 上游：`GET /api/v3/echotik/category/l1`
- 官方文档：https://opendocs.echotik.live/echotik/category/l1.md

### 请求参数

| 参数 | 类型 | 必填 | 默认值 | 说明 |
|---|---|---|---|---|
| `language` | string | 是 | - | 具体的语言，可选：th-TH、en-US、id-ID、zh-CN、ms-MY、vi-VN其中之一 |

### data 对象字段

| 字段 | 类型 | 说明 |
|---|---|---|
| `categoryId` | string | 分类ID |
| `categoryLevel` | string | 分类级别，1，2，3 |
| `categoryName` | string | 分类名称 |
| `language` | string | 语言 |
| `parentId` | string | 父分类ID |

## 二级商品类目

- 精确 `toolName`：`echotik/category/l2`
- 上游：`GET /api/v3/echotik/category/l2`
- 官方文档：https://opendocs.echotik.live/echotik/category/l2.md

### 请求参数

| 参数 | 类型 | 必填 | 默认值 | 说明 |
|---|---|---|---|---|
| `language` | string | 是 | - | 具体的语言，可选：th-TH、en-US、id-ID、zh-CN、ms-MY、vi-VN其中之一 |
| `parentId` | string | 否 | - | 父节点ID：一级分类ID |

`parentId` 按官方 OpenAPI 的可选标记处理；省略或为null时不增加父类目筛选。提供时须为对应上一级类目的数字字符串，空字符串无效。

### data 对象字段

| 字段 | 类型 | 说明 |
|---|---|---|
| `categoryId` | string | 分类ID |
| `categoryLevel` | string | 分类级别，1，2，3 |
| `categoryName` | string | 分类名称 |
| `language` | string | 语言 |
| `parentId` | string | 父分类ID |

## 三级商品类目

- 精确 `toolName`：`echotik/category/l3`
- 上游：`GET /api/v3/echotik/category/l3`
- 官方文档：https://opendocs.echotik.live/echotik/category/l3.md

### 请求参数

| 参数 | 类型 | 必填 | 默认值 | 说明 |
|---|---|---|---|---|
| `language` | string | 是 | - | 具体的语言，可选：th-TH、en-US、id-ID、zh-CN、ms-MY、vi-VN其中之一 |
| `parentId` | string | 否 | - | 父节点ID：二级分类ID |

`parentId` 按官方 OpenAPI 的可选标记处理；省略或为null时不增加父类目筛选。提供时须为对应上一级类目的数字字符串，空字符串无效。

### data 对象字段

| 字段 | 类型 | 说明 |
|---|---|---|
| `categoryId` | string | 分类ID |
| `categoryLevel` | string | 分类级别，1，2，3 |
| `categoryName` | string | 分类名称 |
| `language` | string | 语言 |
| `parentId` | string | 父分类ID |

## 一级类目大盘详情

- 精确 `toolName`：`echotik/category/detail`
- 上游：`GET /api/v3/echotik/category/product/detail`
- 官方文档：https://opendocs.echotik.live/echotik/category/product/detail.md

### 请求参数

| 参数 | 类型 | 必填 | 默认值 | 说明 |
|---|---|---|---|---|
| `categoryId` | string | 是 | - | 商品一级分类ID |
| `region` | string | 是 | - | 两位大写区域代码，如US |

仅支持一级商品类目ID；数据T+1更新。

### data 对象字段

| 字段 | 类型 | 说明 |
|---|---|---|
| `categoryId` | string | 一级分类ID |
| `categoryPriceTrend` | string | 类目价格趋势 |
| `categoryTrend` | string | 类目趋势 |
| `priorityRegion` | string | 地区 |
| `totalGmv1dAmt` | number | 近1日GMV |
| `totalGmv30dAmt` | number | 近30日GMV |
| `totalGmv7dAmt` | number | 近7日GMV |
| `totalGmvAmt` | number | 总GMV |
| `totalIfl1dCnt` | integer (64-bit) | 近1日新增达人数 |
| `totalIfl30dCnt` | integer (64-bit) | 近30日新增达人数 |
| `totalIfl7dCnt` | integer (64-bit) | 近7日新增达人数 |
| `totalIflCnt` | integer (64-bit) | 总达人数 |
| `totalLiveSale1dCnt` | integer (64-bit) | 近1日直播销量 |
| `totalLiveSale30dCnt` | integer (64-bit) | 近30日直播销量 |
| `totalLiveSale7dCnt` | integer (64-bit) | 近7日直播销量 |
| `totalLiveSaleCnt` | integer (64-bit) | 总直播销量 |
| `totalProduct1dCnt` | integer (64-bit) | 近1日新增商品数 |
| `totalProduct30dCnt` | integer (64-bit) | 近30日新增商品数 |
| `totalProduct7dCnt` | integer (64-bit) | 近7日新增商品数 |
| `totalProductCnt` | integer (64-bit) | 总商品数 |
| `totalSale1dCnt` | integer (64-bit) | 近1日新增销量 |
| `totalSale30dCnt` | integer (64-bit) | 近30日新增销量 |
| `totalSale7dCnt` | integer (64-bit) | 近7日新增销量 |
| `totalSaleCnt` | integer (64-bit) | 总销量 |
| `totalSpuAvgPrice1dCnt` | number | 近1日商品均价 |
| `totalSpuAvgPrice30dCnt` | number | 近30日商品均价 |
| `totalSpuAvgPrice7dCnt` | number | 近7日商品均价 |
| `totalSpuAvgPriceCnt` | number | 当前商品均价 |

## 类目历史趋势

- 精确 `toolName`：`echotik/category/trend`
- 上游：`GET /api/v3/echotik/category/trend`
- 官方文档：https://opendocs.echotik.live/echotik/category/trend.md

### 请求参数

| 参数 | 类型 | 必填 | 默认值 | 说明 |
|---|---|---|---|---|
| `categoryId` | string | 否 | - | categoryId |
| `categoryL2Id` | string | 否 | - | categoryL2Id |
| `categoryL3Id` | string | 否 | - | categoryL3Id |
| `region` | string | 是 | - | 两位大写区域代码，如US |
| `startDate` | string | 是 | - | yyyy-MM-dd格式，时间范围筛选 |
| `endDate` | string | 是 | - | yyyy-MM-dd格式，时间范围筛选 |
| `pageNum` | integer | 否 | 1 | 本服务范围1到100000 |
| `pageSize` | integer | 否 | 10 | 本服务范围1到10；一次只查询一页 |

开始日期不得晚于结束日期，必须是有效日历日期；类目趋势没有套用达人趋势的最近180天限制。可选类目ID省略或为null时不增加对应筛选，空字符串无效。分页默认值用于字段省略；显式null不使用默认值。

### data 对象字段

| 字段 | 类型 | 说明 |
|---|---|---|
| `categoryId` | string | category_id |
| `categoryL2Id` | string | category_l2_id |
| `categoryL3Id` | string | category_l3_id |
| `dt` | string | dt |
| `priorityRegion` | string | priority_region |
| `totalSale1dCnt` | integer (64-bit) | 近1日销量 |
| `totalSaleGmv1dAmt` | number | 近1日销售额 |

## 公共响应

| 字段 | 类型 | 说明 |
|---|---|---|
| errcode | integer | 网关成功为200；必须结合响应体判断 |
| errmsg | string | 网关安全提示 |
| data | array<object> | 当前请求返回的记录列表 |
| total | integer | 本次记录数，不是全量匹配数 |
| requestId | string/null | 上游请求ID |
| costToken | integer / decimal string | 实际返回的计费 Token；小数Token保留为十进制字符串，不取整 |
| costCredit | integer | 实际返回的算力，最终以当前请求为准 |
| columns | array<object> | 渲染列元数据 |
| type | string | `tableListWorkbenches` |

结构示例：`{"errcode":200,"data":[{"categoryId":"600001"}],"total":1,"requestId":"example","costToken":9000,"costCredit":5}`。示例仅展示形状，非完整生产响应；实际记录字段以上述各端点定义为准。

公开网关使用camelCase请求/记录字段；后端映射为供应商GET查询的snake_case字段。不要直接把供应商GET参数或 `code=0` 包络当作公开POST接口格式。记录中缺失或null的字段均按未知处理；金额字段保留原数值，未明确币种或金额单位时不自行换算。

## 错误处理与计费

先区分 MCP/代理错误，再解析业务 JSON。`errcode=200` 且响应结构有效才作为成功。`400` 修正参数，`10006` 表示本次无数据，`30001` 为上游业务拒绝。未经用户明确要求，不翻页、不换参数或自动重试。每次成功查询预计消耗 5 算力，按实际返回的费用呈现；缺失费用字段不补写、不从旧客户端推断。401/402 依 [onboarding.md](onboarding.md) 分流。

## MCP 示例

### 一级类目目录

```json
{"toolName":"echotik/category/l1","requestMode":"skill","arguments":{"language":"zh-CN"}}
```

### 二级类目目录

```json
{"toolName":"echotik/category/l2","requestMode":"skill","arguments":{"language":"zh-CN","parentId":"600001"}}
```

### 三级类目目录

```json
{"toolName":"echotik/category/l3","requestMode":"skill","arguments":{"language":"zh-CN","parentId":"601001"}}
```

### 一级类目大盘

```json
{"toolName":"echotik/category/detail","requestMode":"skill","arguments":{"categoryId":"600001","region":"US"}}
```

### 类目销量与 GMV 趋势

```json
{"toolName":"echotik/category/trend","requestMode":"skill","arguments":{"categoryId":"600001","region":"US","startDate":"2026-11-01","endDate":"2026-11-07","pageNum":1,"pageSize":10}}
```
