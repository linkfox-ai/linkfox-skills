# Wildberries 商品关键词反查接口参考

## 接口：商品关键词反查

### 调用规范

- 请求方式、认证和请求头见[公共规则](../api.md#公共规则)。
- **请求地址** `${LINKFOX_TOOL_GATEWAY}/seerfar/wb/keywordBackSearch`
- **对应上游** `POST /open-api/keyword/backSearch/wb`
- 按 SKU 数组反查搜索词，一次最多 20 个 SKU。这里 `page.pageSize` 为字符串，`hasVariant` 用数值。

### 请求参数

| 字段 | 类型 | 必填 | 含义、取值与限制 |
|---|---|---|---|
| `uniqQueriesWCa` | `object` | 否 | 加购数 |
| `uniqQueriesWCa.min` | `integer` | 否 | 最小加购数 |
| `uniqQueriesWCa.max` | `integer` | 否 | 最大加购数 |
| `ca` | `object` | 否 | 加购转化率 |
| `ca.min` | `number` | 否 | 最小加购转化率 |
| `ca.max` | `number` | 否 | 最大加购转化率 |
| `searchVolume` | `object` | 否 | 月搜热度 |
| `searchVolume.min` | `integer` | 否 | 最小月搜热度 |
| `searchVolume.max` | `integer` | 否 | 最大月搜热度 |
| `searchChange30` | `object` | 否 | 月搜增长 |
| `searchChange30.min` | `number` | 否 | 最小月搜增长 |
| `searchChange30.max` | `number` | 否 | 最大月搜增长 |
| `naturalRank` | `object` | 否 | 自然排名 |
| `naturalRank.min` | `integer` | 否 | 最小自然排名 |
| `naturalRank.max` | `integer` | 否 | 最大自然排名 |
| `adRank` | `object` | 否 | 广告排名 |
| `adRank.min` | `integer` | 否 | 最小广告排名 |
| `adRank.max` | `integer` | 否 | 最大广告排名 |
| `titleDensity` | `object` | 否 | 标题密度 |
| `titleDensity.min` | `number` | 否 | 最小标题密度 |
| `titleDensity.max` | `number` | 否 | 最大标题密度 |
| `wordCount` | `object` | 否 | 字数 |
| `wordCount.min` | `integer` | 否 | 最小字数 |
| `wordCount.max` | `integer` | 否 | 最大字数 |
| `products` | `object` | 否 | 有销量商品 |
| `products.min` | `integer` | 否 | 最小有销量商品 |
| `products.max` | `integer` | 否 | 最大有销量商品 |
| `adRivalCount` | `object` | 否 | 广告竞品数 |
| `adRivalCount.min` | `integer` | 否 | 最小广告竞品数 |
| `adRivalCount.max` | `integer` | 否 | 最大广告竞品数 |
| `productViews` | `object` | 否 | 商品可见度 |
| `productViews.min` | `number` | 否 | 最小商品可见度 |
| `productViews.max` | `number` | 否 | 最大商品可见度 |
| `conversionSharing` | `object` | 否 | 转化集中度 |
| `conversionSharing.min` | `number` | 否 | 最小转化集中度 |
| `conversionSharing.max` | `number` | 否 | 最大转化集中度 |
| `sellers` | `object` | 否 | 有销量卖家 |
| `sellers.min` | `integer` | 否 | 最小有销量卖家 |
| `sellers.max` | `integer` | 否 | 最大有销量卖家 |
| `exposure` | `object` | 否 | 曝光贡献率 |
| `exposure.min` | `number` | 否 | 最小曝光贡献率 |
| `exposure.max` | `number` | 否 | 最大曝光贡献率 |
| `conversion` | `object` | 否 | 转化贡献率 |
| `conversion.min` | `number` | 否 | 最小转化贡献率 |
| `conversion.max` | `number` | 否 | 最大转化贡献率 |
| `marketSpace` | `object` | 否 | 市场空间 |
| `marketSpace.min` | `integer` | 否 | 最小市场空间 |
| `marketSpace.max` | `integer` | 否 | 最大市场空间 |
| `includeKeywords` | `array` | 否 | 包含关键词数组 |
| `excludeKeywords` | `array` | 否 | 排除关键词数组 |
| `type` | `array` | 否 | 搜索词类型，传字符串数组。`"0"` 表示自然搜索词，`"1"` 表示广告搜索词。省略时不筛选 |
| `matchType` | `number` | 否 | 关键词匹配模式，0：精准，1：模糊 |
| `skuIds` | `array` | 是 | 反查商品 SKU 数组，包含 1 至 20 个 64 位整数 |
| `hasVariant` | `number` | 是 | `0` 保留变体，`1` 剔除变体 |
| `page` | `object` | 是 | 分页参数 |
| `page.pageNumber` | `number` | 是 | 页码，从 1 开始，传正整数 |
| `page.pageSize` | `string` | 是 | 每页条数，使用 `"1"` 到 `"100"` 之间的整数字符串，不补前导零 |
| `page.orders` | `array` | 是 | 排序规则 |
| `page.orders.field` | `string` | 是 | 排序字段，支持：exposure,searchVolume,count30GrowthRate,naturalRank,adRank,titleDensity,wordCount,competingProducts,sellers,adRivalCount,marketSpace,conversionSharing |
| `page.orders.direction` | `string` | 是 | DESC：倒序，ASC：正序。可选值 `DESC`、`ASC` |

官方请求示例还包含 `"historyDate": ""`，参数表未说明该字段的取值，查询时可省略。

#### 脚本选项与运行约定

[`seerfar_wb_keyword_back_search.py`](../../scripts/seerfar_wb_keyword_back_search.py) 接收上表所列的 JSON 对象。可选参数、缓存和文件保存方式见[执行方式](../../SKILL.md#执行方式)。

### 响应结构

列出输入 SKU 和变体口径，从 `data.records` 读取 `query`、曝光与排名。自然排名和广告排名分别展示。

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
| `data.records.productCount` | `number` | 商品数 |
| `data.records.titleDensity` | `number` | 标题密度 |
| `data.records.wordCount` | `number` | 字数 |
| `data.records.dimension` | `object` | 维度数据 |
| `data.records.dimension.naturalRank` | `number` | 自然排名 |
| `data.records.dimension.adRank` | `number` | 广告排名 |
| `data.records.dimension.adRivalCount` | `number` | 广告竞品数 |
| `data.records.dimension.type` | `number` | 类型，0:自然搜索词 1:广告搜索词 |
| `data.records.dimension.exposure` | `number` | 曝光贡献度 |
| `data.records.dimension.conversion` | `number` | 转化贡献度（已弃用） |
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

没有返回搜索词时，注明本次输入的 SKU 和是否剔除变体，不能推断这些商品没有搜索流量。

### curl 示例

```bash
curl -X POST --max-time 150 "${LINKFOX_TOOL_GATEWAY:-https://tool-gateway.linkfox.com}/seerfar/wb/keywordBackSearch" \
  -H 'REQUEST_MODE: skill' \
  -H 'Accept: application/json' \
  -H 'Content-Type: application/json' \
  -H 'User-Agent: LinkFox-Skill/2.0' \
  -H "Authorization: ${LINKFOX_AGENT_API_KEY:-$LINKFOXAGENT_API_KEY}" \
  -H "SESSION_ID${SESSION_ID:+: }${SESSION_ID:-;}" \
  -H "MESSAGE_ID${MESSAGE_ID:+: }${MESSAGE_ID:-;}" \
  -H "MODE_ID${MODE_ID:+: }${MODE_ID:-;}" \
  -H "APP_NAME${APP_NAME:+: }${APP_NAME:-;}" \
  -d '{"skuIds":[2191484],"hasVariant":0,"page":{"pageNumber":1,"pageSize":"1","orders":[{"field":"exposure","direction":"DESC"}]}}'
```

### 响应示例

```json
{
  "code": 200,
  "msg": "SUCCESS",
  "data": {"records": [{"query": "assi studio", "searchVolume": 7846}]}
}
```

[Seerfar 官方接口文档](http://doc.seerfar.cn/api-docs.html?lang=en-US#wb-keyword-back-search)
