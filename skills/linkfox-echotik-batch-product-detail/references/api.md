# EchoTik TikTok 商品批量详情与逐日趋势 接口说明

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

## 接口：商品批量详情

### 调用规范

- 基本规则参考 `公共规则` -> `调用规范`
- **请求地址**：`${LINKFOX_TOOL_GATEWAY}/echotik/batchProductDetail`

### 请求参数

POST Body（JSON）：

| 参数 | 类型 | 必填 | 默认值 | 说明 |
|------|------|------|------|------|
| productIds | array&lt;string&gt; | 否* | 无 | 商品ID列表（最多 1000 个）。示例：`["1729382310407603945", "1729382310407603946"]` |
| productUrls | array&lt;string&gt; | 否* | 无 | 商品URL列表（最多 1000 个），形如 `https://shop.tiktok.com/us/pdp/<slug>/<productId>?...`；后端会从每个URL中提取末尾的 `productId` 并合并到 `productIds`，与 `productIds` 不互斥 |

\* `productIds` 与 `productUrls` 至少传其一，可同时传入；二者合并后最多 1000 个商品。本接口仅查询已知商品，不支持按关键词或类目发现商品。

#### 脚本选项与运行约定

| 选项 / 约定 | 类型 | 必填 | 说明 |
|------|------|------|------|
| JSON 参数 | JSON object | 是 | 第一个位置参数，必须为 JSON 对象；字段见上表。 |
| --inline | CLI flag | 否 | 强制全量打印，同时保存完整响应。 |
| --no-cache | CLI flag | 否 | 禁用响应缓存读取与写入；仍保存本次完整响应。 |
| 24 小时缓存 | 本地行为 | 默认启用 | 仅由公共调用器维护一层缓存；仅缓存 HTTP 200 且 `errcode` 正常的成功响应，错误不缓存；按网关、端点、规范化 JSON 参数及 API Key 不可逆 SHA-256 摘要隔离，不保存原 Key，命中时带 `_cache.hit=true`。 |
| 缓存目录 | path | 自动 | `<cwd>/linkfox/.cache/linkfox-echotik-batch-product-detail/`；使用包含 HTTP 状态的版本化格式，不读取缺少 HTTP 状态的旧缓存。 |
| 会话目录 | path | 自动 | 固定使用当前工作目录的 `linkfox/`，以 `SESSION_ID`（防路径越界清洗）聚合会话并独占创建微秒级文件名防止同秒覆盖；不回退家目录或临时目录，禁止写入 `/tmp`，请求前预检目录可写性。 |

`scripts/response_io.py` 支持 `run` / `read` 子命令及 `--script`、`--out-dir`、`--label`、`--timeout`、`--path`、`--fields`、`--limit`、`--offset`、`--format` 选项；使用 `--help` 查看完整用法。该工具需 Python 3.10+，复杂 JMESPath 表达式需安装 `jmespath`；简单点路径可仅用标准库。`read` 应读取已保存的完整响应 JSON；`run` 原样捕获业务脚本 stdout，不能将其捕获文件一概视为纯 JSON。

### 响应结构

| 字段 | 类型 | 说明 |
|------|------|------|
| total | integer | 记录数 |
| products | array | 商品详情列表（详见下方商品对象） |
| columns | array | 渲染的列 |
| type | string | 渲染的样式 |
| costToken | integer | 消耗 token（部分网关响应改由 `X-Cost-Token` 响应头返回） |
| errcode | integer / string / null | 业务状态码（可能缺省），按公共规则判断；正常为 `200`，认证失败示例为 `401`。 |
| errmsg | string | 业务错误说明，正常为 `ok`，错误示例为 `authorized error`。 |

响应中若出现 `errorCode`，按实际返回保留；不替代公共响应码规则。

#### products[*] 商品对象字段

> 多周期窗口为 `1d / 7d / 15d / 30d / 60d / 90d`。销量、GMV、直播数量、视频数量和观看次数包含累计字段；直播销量、直播销售额及达人视频/直播数量仅列出周期字段，达人累计字段为 `totalIflCnt`，以各表为准，不推导未定义的累计字段。价格字段单位均为 USD。

**基础信息**

| 字段 | 类型 | 说明 |
|------|------|------|
| productId | string | 商品ID |
| productName | string | 商品名称 |
| imageUrl | string | 商品图片 |
| productImageUrls | array | 商品图片列表 |
| region | string | 区域代码 |
| sellerId | string | 卖家ID |
| categoryId | string | 一级分类ID |
| categoryL2Id | string | 二级分类ID |
| categoryL3Id | string | 三级分类ID |

**价格 / 评分 / 佣金**

| 字段 | 类型 | 说明 |
|------|------|------|
| minPrice | number | 最低SKU价格(USD) |
| maxPrice | number | 最高SKU价格(USD) |
| spuAvgPrice | number | SPU平均价格(USD) |
| productRating | number | 商品评分 |
| reviewCount | integer | 评论数量 |
| productCommissionRate | number | 商品佣金比例 |

**SKU 与库存**

> `totalStock` 由 `skus[*].stock` 汇总，存在约 1–2 天采集延迟；所有 SKU 均未采集到有效库存时 `totalStock` 为 `null`，单个 SKU 未采集时 `stock` 为 `null`，**不可将 `null` 等同于 `0`**。

| 字段 | 类型 | 说明 |
|------|------|------|
| totalStock | integer / null | SKU 总库存（由 `skus[*].stock` 汇总，无有效库存字段时为 `null`） |
| skuCount | integer | SKU 数量 |
| skus | array | SKU 列表 |
| skus[*].skuId | string | SKU ID |
| skus[*].salePropValueIds | string | 销售属性值 ID 列表 |
| skus[*].realPrice | object | 实际价格信息（含 `priceStr`、`priceVal`、`currency`） |
| skus[*].stock | integer / null | SKU 库存（上游未采集时为 `null`，不代表库存 0） |
| salePropsInfo | array | 销售属性列表（含 `propId`、`propName`、`hasImage`、`salePropValues`） |

**销量（多周期）**

| 字段 | 类型 | 说明 |
|------|------|------|
| totalSaleCnt | integer | 总销量 |
| totalSale1dCnt | integer | 近1天销量 |
| totalSale7dCnt | integer | 近7天销量 |
| totalSale15dCnt | integer | 近15天销量 |
| totalSale30dCnt | integer | 近30天销量 |
| totalSale60dCnt | integer | 近60天销量 |
| totalSale90dCnt | integer | 近90天销量 |

**销售额 GMV（多周期）**

| 字段 | 类型 | 说明 |
|------|------|------|
| totalSaleGmvAmt | number | 总销售额 |
| totalSaleGmv1dAmt | number | 近1天销售额 |
| totalSaleGmv7dAmt | number | 近7天销售额 |
| totalSaleGmv15dAmt | number | 近15天销售额 |
| totalSaleGmv30dAmt | number | 近30天销售额 |
| totalSaleGmv60dAmt | number | 近60天销售额 |
| totalSaleGmv90dAmt | number | 近90天销售额 |

**直播（多周期）**

| 字段 | 类型 | 说明 |
|------|------|------|
| totalLiveCnt | integer | 总直播数量 |
| totalLive1dCnt | integer | 近1天直播数量 |
| totalLive7dCnt | integer | 近7天直播数量 |
| totalLive15dCnt | integer | 近15天直播数量 |
| totalLive30dCnt | integer | 近30天直播数量 |
| totalLive60dCnt | integer | 近60天直播数量 |
| totalLive90dCnt | integer | 近90天直播数量 |

**直播销量 / 直播销售额（多周期）**

| 字段 | 类型 | 说明 |
|------|------|------|
| totalLiveSale1dCnt | integer | 近1天直播销量 |
| totalLiveSale7dCnt | integer | 近7天直播销量 |
| totalLiveSale15dCnt | integer | 近15天直播销量 |
| totalLiveSale30dCnt | integer | 近30天直播销量 |
| totalLiveSale60dCnt | integer | 近60天直播销量 |
| totalLiveSale90dCnt | integer | 近90天直播销量 |
| totalLiveSaleGmv1dAmt | integer | 近1天直播销售额 |
| totalLiveSaleGmv7dAmt | integer | 近7天直播销售额 |
| totalLiveSaleGmv15dAmt | integer | 近15天直播销售额 |
| totalLiveSaleGmv30dAmt | integer | 近30天直播销售额 |
| totalLiveSaleGmv60dAmt | integer | 近60天直播销售额 |
| totalLiveSaleGmv90dAmt | integer | 近90天直播销售额 |

**视频（多周期）**

| 字段 | 类型 | 说明 |
|------|------|------|
| totalVideoCnt | integer | 总视频数量 |
| totalVideo1dCnt | integer | 近1天视频数量 |
| totalVideo7dCnt | integer | 近7天视频数量 |
| totalVideo15dCnt | integer | 近15天视频数量 |
| totalVideo30dCnt | integer | 近30天视频数量 |
| totalVideo60dCnt | integer | 近60天视频数量 |
| totalVideo90dCnt | integer | 近90天视频数量 |

**达人（多周期）**

| 字段 | 类型 | 说明 |
|------|------|------|
| totalIflCnt | integer | 总达人数量 |
| totalIflVideo1dCnt | integer | 近1天达人视频数量 |
| totalIflVideo7dCnt | integer | 近7天达人视频数量 |
| totalIflVideo15dCnt | integer | 近15天达人视频数量 |
| totalIflVideo30dCnt | integer | 近30天达人视频数量 |
| totalIflVideo60dCnt | integer | 近60天达人视频数量 |
| totalIflVideo90dCnt | integer | 近90天达人视频数量 |
| totalIflLive1dCnt | integer | 近1天达人直播数量 |
| totalIflLive7dCnt | integer | 近7天达人直播数量 |
| totalIflLive15dCnt | integer | 近15天达人直播数量 |
| totalIflLive30dCnt | integer | 近30天达人直播数量 |
| totalIflLive60dCnt | integer | 近60天达人直播数量 |
| totalIflLive90dCnt | integer | 近90天达人直播数量 |

**观看次数（多周期）**

| 字段 | 类型 | 说明 |
|------|------|------|
| totalViewsCnt | integer | 总观看次数 |
| totalViews1dCnt | integer | 近1天观看次数 |
| totalViews7dCnt | integer | 近7天观看次数 |
| totalViews15dCnt | integer | 近15天观看次数 |
| totalViews30dCnt | integer | 近30天观看次数 |
| totalViews60dCnt | integer | 近60天观看次数 |
| totalViews90dCnt | integer | 近90天观看次数 |

**状态标识与其它**

| 字段 | 类型 | 说明 |
|------|------|------|
| discount | string | 折扣信息 |
| freeShipping | integer | 是否免运费 |
| salesFlag | integer | 主要配送方式 |
| salesTrendFlag | integer | 销售趋势标识：0=稳定、1=上升、2=下降 |
| isSShop | integer | 是否全托管店铺 |
| offMark | integer | 商品下架标识 |
| firstCrawlDt | string | 首次爬取日期 |
| descDetail | string | 商品详情描述 |

#### 脚本本地补充字段

| 字段 | 类型 | 说明 |
|------|------|------|
| _cache | object | 本地缓存命中时添加，不属于商品业务数据。 |
| _cache.hit | boolean | 缓存命中时为 true。 |
| error | string | HTTP 或连接失败的本地错误说明；错误体本身为 JSON 时保留原始 JSON。 |
| details | string | HTTP 错误响应不是有效 JSON/XML 时保留其原始文本。 |

### 响应码规则

#### 基础规则

- 基本规则参考 `公共规则` -> `响应码基本规则`。

#### 业务规则

- 脚本遇到非 2xx HTTP 状态、网关非 2xx `errcode` 或无法解析的非 JSON/XML 响应时，向标准错误输出原因并以非零状态退出，不将该错误写入缓存。
- 商品 ID 不正确或商品不存在等业务异常（如 `errcode=10000`），依据实际 `errmsg` 说明原因并提示核对原输入，不自动换参重试。

### curl 示例

```bash
curl -H 'REQUEST_MODE: skill' -X POST "${LINKFOX_TOOL_GATEWAY:-https://tool-gateway.linkfox.com}/echotik/batchProductDetail" \
  -H "Authorization: ${LINKFOX_AGENT_API_KEY:-$LINKFOXAGENT_API_KEY}" \
  -H "Content-Type: application/json" \
  -H "User-Agent: LinkFox-Skill/2.0" \
  -H "SESSION_ID: ${SESSION_ID:-}" \
  -H "MESSAGE_ID: ${MESSAGE_ID:-}" \
  -H "MODE_ID: ${MODE_ID:-}" \
  -H "APP_NAME: ${APP_NAME:-}" \
  -d '{"productIds":["1731581288242320378","1729401873273951198"]}'
```

### 响应示例

正常响应精简示例：

```json
{
  "errcode": 200,
  "errmsg": "ok",
  "total": 1,
  "products": [
    {
      "productId": "1731581288242320378",
      "productName": "Example Dress",
      "region": "US",
      "spuAvgPrice": 29.99,
      "totalStock": 5297,
      "skuCount": 5,
      "skus": [
        {
          "skuId": "1731581288242385914",
          "salePropValueIds": "10001",
          "realPrice": {
            "priceStr": "29.99",
            "priceVal": "29.99",
            "currency": "USD"
          },
          "stock": 144
        }
      ],
      "totalSale30dCnt": 1200,
      "totalIflCnt": 1414
    }
  ]
}
```

认证错误示例：

```json
{"errcode": 401, "errmsg": "authorized error"}
```

## 接口：单品逐日趋势

### 调用规范

- 基本规则参考 `公共规则` -> `调用规范`
- **请求地址**：`${LINKFOX_TOOL_GATEWAY}/echotik/productTrend`

### 请求参数

POST Body（JSON）：

| 参数 | 类型 | 必填 | 默认值 | 说明 |
|------|------|------|--------|------|
| productId | string | 是 | 无 | TikTok Shop 商品 ID，例如 `"1729401873273951198"` |
| startDate | string | 是 | 无 | 起始日期，格式 `yyyy-MM-dd`（校验正则 `^\d{4}-\d{2}-\d{2}$`） |
| endDate | string | 是 | 无 | 结束日期，格式 `yyyy-MM-dd`（校验正则 `^\d{4}-\d{2}-\d{2}$`） |
| pageNum | integer | 否 | `1` | 分页页码，从 1 开始；服务端会将合并页换算为上游每页 10 条的页码 |
| pageSize | integer | 否 | `50` | 每页条数，须为 10 到 100 且为 10 的倍数（`10, 20, ..., 100`）；服务端内部每 10 条请求上游 1 次（每次 5 算力 / 网关 9000 token） |

- `startDate` 与 `endDate` 必须严格使用 `yyyy-MM-dd` 格式，不可传 `YYYYMMDD` 整数。
- **分页计费提醒**：上游单页固定最多返回 10 条按日记录；查询区间 ≤ 10 天时**强烈建议显式传入 `"pageSize": 10`**。若保持默认 `pageSize: 50` 且第 1 页恰好返回 10 条，服务端会继续拉取第 2 页确认是否结束，从而多计 1 次上游请求。
- 数据按天更新，通常存在 **T-1 延迟**，且历史快照可能存在**跳日缺采**；分析前必须核对 `data[*].dt` 连续性，不可补 0。
- 本接口**不包含商品点击量（Click）、单日视频播放量（Views）或历史 SKU 库存**。

#### 脚本选项与运行约定

| 选项 / 约定 | 类型 | 必填 | 说明 |
|------|------|------|------|
| JSON 参数 | JSON object | 是 | 第一个位置参数，必须为 JSON 对象；字段见上表。 |
| --inline | CLI flag | 否 | 强制全量打印，同时保存完整响应。 |
| --no-cache | CLI flag | 否 | 禁用响应缓存读取与写入；仍保存本次完整响应。 |
| 24 小时缓存 | 本地行为 | 默认启用 | 仅由公共调用器维护一层缓存；仅缓存 HTTP 200 且 `errcode` 正常的成功响应，错误不缓存；按网关、端点、规范化 JSON 参数及 API Key 不可逆 SHA-256 摘要隔离，不保存原 Key，命中时带 `_cache.hit=true`。 |
| 缓存目录 | path | 自动 | `<cwd>/linkfox/.cache/linkfox-echotik-batch-product-detail-trend/`；与批量详情缓存目录及落盘文件名完全隔离。 |
| 会话目录 | path | 自动 | 固定使用当前工作目录的 `linkfox/`，以 `SESSION_ID`（防路径越界清洗）聚合会话并独占创建微秒级文件名防止同秒覆盖；不回退家目录或临时目录，禁止写入 `/tmp`，请求前预检目录可写性。 |

### 响应结构

| 字段 | 类型 | 说明 |
|------|------|------|
| errcode | integer / string / null | 网关状态码，按公共规则判断；正常响应为 `200`，认证错误示例为 `401` |
| errmsg | string | 状态消息；正常为 `ok` |
| total | integer | 本次返回的按日快照条数（非全历史总天数） |
| data | array | 按日趋势快照列表（详见下方 `data[*]` 字段说明） |
| metadata | object | 请求元信息，包含 `requestId` 等诊断字段 |
| requestIds | array | 上游分页拉取产生的请求 ID 列表（可选） |

#### data[*] 按日快照对象字段

> 本接口透传 EchoTik 官方字段，字段名为 **snake_case**。不返回点击量或单日视频播放量。

| 字段 | 类型 | 说明 |
|------|------|------|
| dt | string | 统计日期，格式 `yyyy-MM-dd`（例如 `"2026-12-16"`）；可能存在跳日缺采 |
| product_id | string | 商品 ID |
| spu_avg_price | number | 当日 SPU 平均价格（USD） |
| total_sale_1d_cnt | integer | 当日销量（1 天增量） |
| total_sale_cnt | integer | 截至当日的累计总销量 |
| total_sale_gmv_1d_amt | number | 当日销售额 GMV（1 天增量，USD） |
| total_sale_gmv_amt | number | 截至当日的累计总销售额 GMV（USD） |
| total_ifl_cnt | integer | 截至当日的累计带货达人数 |
| total_video_cnt | integer | 截至当日的累计带货视频数 |
| total_live_cnt | integer | 截至当日的累计带货直播数 |

### 响应码规则

#### 基础规则

- 基本规则参考 `公共规则` -> `响应码基本规则`。

#### 业务规则

- 脚本遇到非 2xx HTTP 状态、网关非 2xx `errcode` 或无法解析的非 JSON/XML 响应时，向标准错误输出原因并以非零状态退出，不将该错误写入缓存。
- `data` 为空或返回业务错误码（如 `10000`）时，说明目标商品在该日期区间暂无快照记录或参数无效；保留响应并提示核对 `productId` 与日期范围，不自动换参试探。
- 网关通过响应头 `X-Cost-Token` 返回实际扣费 token（每次上游 10 条请求约 9000 token / 5 算力）。

### curl 示例

```bash
curl -H 'REQUEST_MODE: skill' -X POST "${LINKFOX_TOOL_GATEWAY:-https://tool-gateway.linkfox.com}/echotik/productTrend" \
  -H "Authorization: ${LINKFOX_AGENT_API_KEY:-$LINKFOXAGENT_API_KEY}" \
  -H "Content-Type: application/json" \
  -H "User-Agent: LinkFox-Skill/2.0" \
  -H "SESSION_ID: ${SESSION_ID:-}" \
  -H "MESSAGE_ID: ${MESSAGE_ID:-}" \
  -H "MODE_ID: ${MODE_ID:-}" \
  -H "APP_NAME: ${APP_NAME:-}" \
  -d '{"productId":"1729401873273951198","startDate":"2026-12-07","endDate":"2026-12-16","pageNum":1,"pageSize":10}'
```

### 响应示例

```json
{
  "errcode": 200,
  "errmsg": "ok",
  "total": 1,
  "metadata": {
    "requestId": "example-request-id"
  },
  "data": [
    {
      "dt": "2026-12-16",
      "product_id": "1729401873273951198",
      "spu_avg_price": 21.09,
      "total_sale_1d_cnt": 631,
      "total_sale_cnt": 2872915,
      "total_sale_gmv_1d_amt": 13307.79,
      "total_sale_gmv_amt": 56604364.29,
      "total_ifl_cnt": 47667,
      "total_video_cnt": 59769,
      "total_live_cnt": 152
    }
  ]
}
```

---

## Feedback

> 该接口与上方工具接口不同，**请勿混用两个基础地址**。

- **POST** `https://skill-api.linkfox.com/api/v1/public/feedback`
- **请求内容类型**：`Content-Type: application/json`

```json
{
  "skillName": "linkfox-echotik-batch-product-detail",
  "sentiment": "<可选项: POSITIVE / NEUTRAL / NEGATIVE>",
  "category": "<可选项: BUG / COMPLAINT / SUGGESTION / OTHER>",
  "content": "<反馈内容>"
}
```
