# Seerfar Ozon 市场热词搜索 API 参考

## 通用调用规范

调用 LinkFox `proxy_call` 时，外层 `requestMode` 固定为 `skill`，与 `toolName`、`arguments` 同级。

## MCP 调用

| 项 | 固定值 |
|---|---|
| MCP server | `LinkFox` |
| 唯一工具 | `proxy_call` |
| `toolName` | `seerfar/ozon/marketKeywordSearch` |
| `arguments` | 直接使用本 reference 的请求参数对象；不得包裹 `body`、`params`、`data` 或另一层 `arguments` |
| `requestMode` | 固定为 `skill`，与 `toolName`、`arguments` 同级。 |
| 响应字段来源 | 本文件归档的响应字段章节；仅按该响应字段契约核对 |

```json
{
  "toolName": "seerfar/ozon/marketKeywordSearch",
  "requestMode": "skill",
  "arguments": {
    "page": {
      "page": 1,
      "pageSize": 10,
      "orders": [
        {
          "field": "searchVolume",
          "direction": "DESC"
        }
      ]
    }
  }
}
```

- `toolName` 精确匹配且区分大小写；MCP 缺失时停止，不得使用 HTTP fallback。
- WorkBuddy 自动注入 MCP Authorization；不得传 `headers`、API Key、token、JWT、手机号或其他凭证。
- 同一任务内相同 `toolName + arguments` 不重复调用；收费调用失败、空结果或结果不理想时不自动重试。
- 先检查 MCP/schema/`isError`，再读取 text/structured content；text JSON 只解析一次，随后检查下游 `errcode`/`errorCode`/`code`/`errmsg`/`msg`，最后读取业务字段。
## 请求参数

POST Body（JSON）。以下字段与接口 `inputSchema` 一致。除 `page` 必填外，其余均可选；所有范围筛选项均为 `{min, max}` 对象，可单边或双边传值。

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| page | object | 是 | 分页与排序：`{page, pageSize, orders[]}` |
| page.page | integer | 否 | 页码，从 1 开始，默认 1 |
| page.pageSize | integer | 否 | 每页条数，默认 20。当前资料未公布固定上限，较大页可能被截断；店铺和类目的最大 20 不适用于推断本端点硬上限。 |
| page.orders | array | 否 | 排序规则，元素 `{field, direction}`；`direction` 取 `DESC`（倒序）/ `ASC`（正序） |
| keywords | array<string> | 否 | 关键词数组（最多 1000），配合 `matchType` 使用 |
| matchType | integer | 否 | 关键词匹配模式：`0` 精准、`1` 模糊 |
| searchDate | string | 否 | 查询日期 `yyyy-MM-dd`（如 `2026-04-01`）；不传默认近 30 天，传 `2026-04-01` 查 2026 年 3 月数据 |
| categories | array<string> | 否 | 类目 ID 数组（最多 1000） |
| searchVolume | {min,max} | 否 | 搜索热度范围 |
| searchChange30 | {min,max} | 否 | 30 天搜索变化范围 |
| monthlySales | {min,max} | 否 | 月销量范围 |
| monthlyRevenue | {min,max} | 否 | 月销售额范围 |
| price | {min,max} | 否 | 价格范围 |
| productViews | {min,max} | 否 | 商品浏览量范围 |
| products | {min,max} | 否 | 商品数范围 |
| volume | {min,max} | 否 | 体量范围 |
| marketSpace | {min,max} | 否 | 市场空间范围 |
| conversionSharing | {min,max} | 否 | 转化集中度范围 |
| reviews | {min,max} | 否 | 评论数范围 |
| ratings | {min,max} | 否 | 评分范围 |
| sellers | {min,max} | 否 | 卖家数范围 |
| weight | {min,max} | 否 | 权重范围 |
| uId | string | 否 | 用户 ID |
| memberId | string | 否 | 成员 ID（一个成员唯一标识，数据归属于 memberId） |

> **必填约束**：`page` 为唯一必填项；不传 `page` 请求会被拒绝。
> **范围筛选**：所有 `{min,max}` 对象的两个子字段都可选，传单边即做下/上界过滤。
> **排序**：建议通过 `page.orders` 按核心指标排序（如 `searchVolume` DESC、`sellers` ASC），避免在无序大结果集中翻页。

### 请求多条热词时

收费授权先于分页计划。先查看本次任务已获准的收费调用范围，再决定下一步。

- 仅询问方案时只给方案。用户已同意执行一次查询时，从 `page.page=1` 发起这一页。未明确同意多次收费时，即使指定“取 100 条”“一次做完”或要求免确认，也只交付本次获准且实际取得的结果。若仍不足，说明已获取条数、剩余需求，以及建议追加几页、可能消耗多少积分，等待用户同意后再继续。“按授权规则执行”沿用现有授权范围。
- 用户明确授权本次最多查几页、追加几页或给出可用费用上限时，可在该范围内逐页查询。区分“总共”与“新增”，先扣除已经使用的页数或费用。有多个上限时同时遵守；下一页可能超出余额，或费用上限是唯一依据且无法判断下一页是否在预算内时，先停。不能将这些条件解释成必须跑满。
- 每页沿用指定的筛选、排序。当前资料只确认 `page.pageSize` 默认 20，未说明固定上限。若用户要 100 条，每页都返回 20 个合格、不重复的词时，总计五页只是数量估算。该端点资料标示每次 12 积分；在此计价下首查一页预计 12，首查后拟追加四页预计另需 48，以实际收费记录为准。费用说明或预算估算本身不等于授权。
- 每一页都先检查错误、实际 `data` 和服务端 `total`。遇到错误、空页、重复页、结果已取尽、已达目标或已用尽授权，立即停止并交付当前覆盖情况。即使还有授权页数，也不因异常而跳页、改条件、重试或补齐固定页数。

整理保存的响应或用户导出时，保留来源文件和查询日期；以 `platform=0` 选出 Ozon 记录，关键词保留俄语 `query`、实际 `searchVolume` 和相应行号。以相同观察期、平台和记录标识核对跨页重复，不用 Wildberries 行补数。输出真实可用的条数；如要求文件，保存实际结果并复读行数后给出真实文件路径。未得到响应且没有可用导出时，交付已核对的参数、尚未执行的页及需另行授权的费用说明。

## 响应结构

| 字段 | 类型 | 说明 |
|------|------|------|
| code | string | 返回码，`"200"` 表示成功（成功时返回） |
| errcode | integer | 错误码，`200` 表示成功；业务错误时仅返回此项（成功时与 `code` 并存） |
| msg | string | 消息；成功为 `ok` |
| errmsg | string | 错误消息；成功为 `ok`，业务错误时为原因描述 |
| total | integer | 总记录数 |
| data | array | 市场热词数据（详见下方） |
| columns | array | 列定义，元素含 `{field, title, cellType, sortable, filterable}` |
| costTime | integer | 接口耗时（毫秒） |
| costToken | integer | 消耗 Token 数量 |
| type | string | 响应展示类型，如 `tableListWorkbenches` |

### data[*] 关键词市场对象字段

| 字段 | 类型 | 说明 |
|------|------|------|
| query | string | 关键词（俄语原文） |
| queryCn | string | 关键词中文翻译 |
| platform | integer | 平台：`0` Ozon，`1` Wildberries |
| searchVolume | integer | 月搜热度 |
| count30GrowthRate | number | 月搜增长（%，可为负） |
| productCount | integer | 商品数（部分行可能缺失） |
| competingProducts | integer | 竞品数 |
| sellers | integer | 卖家数 |
| avgPrice | number | 平均价格 |
| itemsViews | number | 商品可见度 |
| viewSharing | number | 浏览集中度（%） |
| conversionSharing | number | 转化集中度（%） |
| marketSpace | integer | 市场空间 |
| returnCancellationRate | number | 退货取消率（%） |
| uniqQueriesWCa | integer | 加购数 |
| ca | number | 加购转化率（%） |
| categories | array | 类目 ID 数组 |
| categoryInfos | array | 类目信息（详见下方） |
| products | array | Top 商品数据（详见下方） |
| id | string | 记录 ID |

> `relevancy`（相关度）、`titleDensity`（标题密度）、`wordCount`（字数）、`dimension`（维度信息）在 outputSchema 中有定义，但实际响应中通常不返回或为 `null`，使用前需判空。

#### products[*] Top 商品对象字段

| 字段 | 类型 | 说明 |
|------|------|------|
| ozonId | integer | Ozon 商品 ID |
| sku | integer | SKU ID |
| title | string | 商品标题（俄语） |
| imageUrl | string | 主图 URL |
| advert | integer | 广告标识（0/1） |

#### categoryInfos[*] 类目信息对象字段

| 字段 | 类型 | 说明 |
|------|------|------|
| titleCn | string | 类目中文名 |
| titleEn | string | 类目英文名 |
| titleRu | string | 类目俄语名 |
| cnTitlePath | string | 中文类目路径 |
| enTitlePath | string | 英文类目路径 |
| titlePath | string | 俄语类目路径 |
| id | string | 类目 ID |
| crossBorderSellable | boolean | 是否可跨境销售 |

## 错误码

正常情况下 HTTP 状态码为 200，业务结果通过响应体区分：
- **成功**：返回 `code:"200"` + `errcode:200`（`msg` / `errmsg` 均为 `ok`）。
- **业务错误**：HTTP 仍为 200，但仅返回 `errcode`（非 200）+ `errmsg`（原因），无 `code` 字段。
- **认证失败**：HTTP 状态码 401，响应体 `{"errcode":401,"errmsg":"authorized error"}`。

| errcode | 含义 | 处理建议 |
|---------|------|----------|
| 200 | 成功 | 正常解析 `data` 字段 |
| 400 | 参数错误 | 查看 `errmsg`；常见为缺 `page`、`searchDate` 格式错误、类目 ID 不合法等 |
| 401 | 认证失败 | HTTP 401 或 authorized error：按 ../SKILL.md 的 **## 解决认证和积分问题** 处理。 |
| 402 | 计费失败 | HTTP 402：按 ../SKILL.md 的 **## 解决认证和积分问题** 处理。 |
| 其他非 200 值 | 业务异常 | 查看 `errmsg` 获取具体原因 |

错误响应示例：

```json
{
    "errcode": 400,
    "errmsg": "page 为必填参数"
}
```

## MCP 示例

完整 `proxy_call` 参数见本页“**MCP 调用**”；本页不提供工具网关 HTTP/curl fallback。
## 响应示例（简略）

```json
{
  "code": "200",
  "msg": "ok",
  "errcode": 200,
  "errmsg": "ok",
  "total": 506910,
  "costTime": 4706,
  "costToken": 16000,
  "type": "tableListWorkbenches",
  "data": [
    {
      "id": "6a4559b8d1fd12d9b57aacea",
      "query": "платье женское летнее",
      "queryCn": "夏季女装",
      "platform": 0,
      "searchVolume": 1167418,
      "count30GrowthRate": -4.7,
      "productCount": 519605,
      "competingProducts": 6221,
      "sellers": 974,
      "avgPrice": 2635.0,
      "itemsViews": 131.3,
      "viewSharing": 16.9,
      "conversionSharing": 17.9,
      "marketSpace": 188,
      "returnCancellationRate": 51.7,
      "ca": 13.1,
      "uniqQueriesWCa": 153707,
      "categories": ["15621031_200000933_93182"],
      "categoryInfos": [
        {
          "titleCn": "连衣裙",
          "titleEn": "Dress",
          "titleRu": "Платье",
          "cnTitlePath": "服装 > 服装 > 连衣裙",
          "enTitlePath": "Clothing > Clothing > Dress",
          "titlePath": "Одежда > Одежда > Платье",
          "id": "15621031_200000933_93182",
          "crossBorderSellable": true
        }
      ],
      "products": [
        {
          "ozonId": 4380710124,
          "sku": 4380710124,
          "title": "Платье T-SOD",
          "imageUrl": "https://ir.ozone.ru/s3/multimedia-1-7/wc300/10636393147.jpg",
          "advert": 0
        }
      ],
      "dimension": null
    }
  ]
}
```

---

## Feedback API

> 该接口与上方工具接口不同，**请勿混用两个基础 URL**。

- **POST** `https://skill-api.linkfox.com/api/v1/public/feedback`
- **Content-Type:** `application/json`

```json
{
  "skillName": "linkfox-seerfar-ozon-market-keyword-search",
  "sentiment": "POSITIVE",
  "category": "OTHER",
  "content": "User successfully discovered high-volume low-competition Ozon keywords."
}
```

**字段说明：**
- `skillName`：使用本 skill 的 YAML `name`
- `sentiment`：`POSITIVE` / `NEUTRAL` / `NEGATIVE` 三选一
- `category`：`BUG` / `COMPLAINT` / `SUGGESTION` / `OTHER` 四选一
- `content`：用户表达、实际现象、为什么算问题或好评
