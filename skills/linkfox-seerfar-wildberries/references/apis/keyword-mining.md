# Wildberries 关键词挖掘接口参考

## 接口：关键词挖掘

### 调用规范

- 请求方式、认证和请求头见[公共规则](../api.md#公共规则)。
- **请求地址** `${LINKFOX_TOOL_GATEWAY}/seerfar/wb/keywordMining`
- **对应上游** `POST /open-api/keyword/mining/wb`
- 输入原始种子词，按相关度等维度拓词。按字段定义将 `page.pageSize` 作为整数发送。

### 请求参数

| 字段 | 类型 | 必填 | 含义、取值与限制 |
|---|---|---|---|
| `relevancy` | `object` | 否 | 相关度 |
| `relevancy.min` | `number` | 否 | 最小相关度 |
| `relevancy.max` | `number` | 否 | 最大相关度 |
| `searchVolume` | `object` | 否 | 月搜热度 |
| `searchVolume.min` | `integer` | 否 | 最小月搜热度 |
| `searchVolume.max` | `integer` | 否 | 最大月搜热度 |
| `products` | `object` | 否 | 有销量商品 |
| `products.min` | `integer` | 否 | 最小有销量商品 |
| `products.max` | `integer` | 否 | 最大有销量商品 |
| `wordCount` | `object` | 否 | 字数 |
| `wordCount.min` | `integer` | 否 | 最小字数 |
| `wordCount.max` | `integer` | 否 | 最大字数 |
| `titleDensity` | `object` | 否 | 标题密度 |
| `titleDensity.min` | `number` | 否 | 最小标题密度 |
| `titleDensity.max` | `number` | 否 | 最大标题密度 |
| `price` | `object` | 否 | 平均价格，单位卢布 |
| `price.min` | `number` | 否 | 最小平均价格 |
| `price.max` | `number` | 否 | 最大平均价格 |
| `sellers` | `object` | 否 | 有销量卖家 |
| `sellers.min` | `integer` | 否 | 最小有销量卖家 |
| `sellers.max` | `integer` | 否 | 最大有销量卖家 |
| `adRivalCount` | `object` | 否 | 广告竞品数 |
| `adRivalCount.min` | `integer` | 否 | 最小广告竞品数 |
| `adRivalCount.max` | `integer` | 否 | 最大广告竞品数 |
| `conversionSharing` | `object` | 否 | 转化集中度 |
| `conversionSharing.min` | `number` | 否 | 最小转化集中度 |
| `conversionSharing.max` | `number` | 否 | 最大转化集中度 |
| `searchChange30` | `object` | 否 | 月搜增长 |
| `searchChange30.min` | `number` | 否 | 最小月搜增长 |
| `searchChange30.max` | `number` | 否 | 最大月搜增长 |
| `marketSpace` | `object` | 否 | 市场空间 |
| `marketSpace.min` | `integer` | 否 | 最小市场空间 |
| `marketSpace.max` | `integer` | 否 | 最大市场空间 |
| `includeKeywords` | `array` | 否 | 包含关键词数组 |
| `excludeKeywords` | `array` | 否 | 排除关键词数组 |
| `matchType` | `integer` | 否 | 关键词匹配模式，0：精准，1：模糊 |
| `keyword` | `string` | 是 | 关键词 |
| `page` | `object` | 是 | 分页参数 |
| `page.pageNumber` | `integer` | 是 | 页码，从 1 开始，传正整数 |
| `page.pageSize` | `integer` | 是 | 每页条数，传 1 至 100 的整数 |
| `page.orders` | `array` | 是 | 排序规则 |
| `page.orders.field` | `string` | 是 | 排序字段，支持：searchVolume,count30GrowthRate,relevancy,titleDensity,wordCount,avgPrice,competingProducts,sellers,adRivalCount,marketSpace,conversionSharing |
| `page.orders.direction` | `string` | 是 | DESC：倒序，ASC：正序。可选值 `DESC`、`ASC` |

#### 脚本选项与运行约定

[`seerfar_wb_keyword_mining.py`](../../scripts/seerfar_wb_keyword_mining.py) 接收上表所列的 JSON 对象。可选参数、缓存和文件保存方式见[执行方式](../../SKILL.md#执行方式)。

### 响应结构

把种子词与 `data.records` 的扩展词分列。保留俄语原文与相关度，翻译沿用返回值。

| 字段 | 类型 | 含义 |
|---|---|---|
| `data` | `object` | 返回数据 |
| `data.records` | `array` | 数据集合 |
| `data.records.id` | `string` | 记录id |
| `data.records.query` | `string` | 关键词 |
| `data.records.queryCn` | `string` | 关键词中文翻译 |
| `data.records.platform` | `number` | 平台，`0` 表示 Ozon，`1` 表示 Wildberries |
| `data.records.categoryInfos` | `array` | 类目信息 |
| `data.records.categories` | `array` | 类目 ID 数组 |
| `data.records.searchVolume` | `number` | 月搜热度 |
| `data.records.count30GrowthRate` | `number` | 月搜增长 |
| `data.records.avgPrice` | `number` | 平均价格 |
| `data.records.competingProducts` | `number` | 有销量商品 |
| `data.records.itemsViews` | `number` | 商品可见度（已弃用） |
| `data.records.sellers` | `number` | 卖家数 |
| `data.records.ca` | `number` | 加购转化率（已弃用） |
| `data.records.uniqQueriesWCa` | `number` | 加购数（已弃用） |
| `data.records.conversionSharing` | `number` | 转化集中度 |
| `data.records.marketSpace` | `number` | 市场空间 |
| `data.records.products` | `array` | top10商品数据 |
| `data.records.products.title` | `string` | 商品标题 |
| `data.records.products.sku` | `number` | 商品 SKU |
| `data.records.products.ozonId` | `number` | 商品 SKU（已弃用） |
| `data.records.products.advert` | `number` | 0: 非广告，1：广告 |
| `data.records.products.imageUrl` | `string` | 商品图片链接 |
| `data.records.returnCancellationRate` | `number` | 退货取消率 |
| `data.records.productCount` | `number` | 商品数（已弃用） |
| `data.records.titleDensity` | `number` | 标题密度 |
| `data.records.wordCount` | `number` | 字数 |
| `data.records.relevancy` | `number` | 相关度 |
| `data.total` | `number` | 符合筛选条件的商品数 |
| `data.size` | `number` | （已弃用） |
| `data.current` | `number` | （已弃用） |
| `data.currentSize` | `number` | （已弃用） |
| `data.totalPages` | `number` | （已弃用） |
| `data.orders` | `array` | （已弃用） |

### 响应码规则

#### 基础规则

见[响应码基本规则](../api.md#响应码基本规则)。

#### 业务规则

没有返回扩展词时，保留原种子词和筛选条件，避免自动换词发起新查询。

### curl 示例

```bash
curl -X POST --max-time 150 "${LINKFOX_TOOL_GATEWAY:-https://tool-gateway.linkfox.com}/seerfar/wb/keywordMining" \
  -H 'REQUEST_MODE: skill' \
  -H 'Accept: application/json' \
  -H 'Content-Type: application/json' \
  -H 'User-Agent: LinkFox-Skill/2.0' \
  -H "Authorization: ${LINKFOX_AGENT_API_KEY:-$LINKFOXAGENT_API_KEY}" \
  -H "SESSION_ID${SESSION_ID:+: }${SESSION_ID:-;}" \
  -H "MESSAGE_ID${MESSAGE_ID:+: }${MESSAGE_ID:-;}" \
  -H "MODE_ID${MODE_ID:+: }${MODE_ID:-;}" \
  -H "APP_NAME${APP_NAME:+: }${APP_NAME:-;}" \
  --data-binary @- <<'JSON'
{"keyword":"наушники беспроводные","page":{"pageNumber":1,"pageSize":1,"orders":[{"field":"relevancy","direction":"DESC"}]}}
JSON
```

### 响应示例

```json
{
  "code": 200,
  "msg": "SUCCESS",
  "data": {"records": [{"query": "без проводные наушники", "searchVolume": 4334}]}
}
```

[Seerfar 官方接口文档](http://doc.seerfar.cn/api-docs.html?lang=en-US#wb-keyword-mining)
