# Wildberries 市场热词查询接口参考

## 接口：市场热词查询

### 调用规范

- 请求方式、认证和请求头见[公共规则](../api.md#公共规则)。
- **请求地址** `${LINKFOX_TOOL_GATEWAY}/seerfar/wb/marketKeywordSearch`
- **对应上游** `POST /open-api/market/search/wb`
- 按搜索量等指标筛市场热词。按字段定义将 `page.pageSize` 作为整数发送。

### 请求参数

| 字段 | 类型 | 必填 | 含义、取值与限制 |
|---|---|---|---|
| `price` | `object` | 否 | 平均价格，单位卢布 |
| `price.min` | `number` | 否 | 最小平均价格 |
| `price.max` | `number` | 否 | 最大平均价格 |
| `monthlySales` | `object` | 否 | 销量 |
| `monthlySales.min` | `integer` | 否 | 最小销量 |
| `monthlySales.max` | `integer` | 否 | 最大销量 |
| `monthlyRevenue` | `object` | 否 | 销售额 |
| `monthlyRevenue.min` | `number` | 否 | 最小销售额 |
| `monthlyRevenue.max` | `number` | 否 | 最大销售额 |
| `weight` | `object` | 否 | 重量，单位g |
| `weight.min` | `number` | 否 | 最小重量 |
| `weight.max` | `number` | 否 | 最大重量 |
| `volume` | `object` | 否 | 体积，单位L |
| `volume.min` | `number` | 否 | 最小体积 |
| `volume.max` | `number` | 否 | 最大体积 |
| `reviews` | `object` | 否 | 评论数 |
| `reviews.min` | `integer` | 否 | 最小评论数 |
| `reviews.max` | `integer` | 否 | 最大评论数 |
| `ratings` | `object` | 否 | 评分 |
| `ratings.min` | `number` | 否 | 最小评分 |
| `ratings.max` | `number` | 否 | 最大评分 |
| `searchVolume` | `object` | 否 | 月搜热度 |
| `searchVolume.min` | `integer` | 否 | 最小月搜热度 |
| `searchVolume.max` | `integer` | 否 | 最大月搜热度 |
| `searchChange30` | `object` | 否 | 月搜增长 |
| `searchChange30.min` | `number` | 否 | 最小月搜增长 |
| `searchChange30.max` | `number` | 否 | 最大月搜增长 |
| `sellers` | `object` | 否 | 有销量卖家 |
| `sellers.min` | `integer` | 否 | 最小有销量卖家 |
| `sellers.max` | `integer` | 否 | 最大有销量卖家 |
| `products` | `object` | 否 | 有销量商品 |
| `products.min` | `integer` | 否 | 最小有销量商品 |
| `products.max` | `integer` | 否 | 最大有销量商品 |
| `conversionSharing` | `object` | 否 | 转化集中度 |
| `conversionSharing.min` | `number` | 否 | 最小转化集中度 |
| `conversionSharing.max` | `number` | 否 | 最大转化集中度 |
| `marketSpace` | `object` | 否 | 市场空间 |
| `marketSpace.min` | `number` | 否 | 最小市场空间 |
| `marketSpace.max` | `number` | 否 | 最大市场空间 |
| `categories` | `array` | 否 | 类目 ID 字符串数组 |
| `keywords` | `array` | 否 | 关键词数组 |
| `matchType` | `number` | 否 | 关键词匹配模式，0：精准，1：模糊 |
| `searchDate` | `string` | 否 | 日期格式为 `yyyy-MM-dd`，限近 1 年。省略时查询近 30 天。例如传 `2026-04-01` 查询 2026 年 3 月的数据 |
| `page` | `object` | 是 | 分页参数 |
| `page.pageNumber` | `integer` | 是 | 页码，从 1 开始，传正整数 |
| `page.pageSize` | `integer` | 是 | 每页条数，传 1 至 100 的整数 |
| `page.orders` | `array` | 是 | 排序规则 |
| `page.orders.field` | `string` | 是 | 排序字段，支持：searchVolume,avgPrice,sales,revenue,count30GrowthRate,sellers,competingProducts,reviews,ratings,marketSpace,conversionSharing,weight,volume |
| `page.orders.direction` | `string` | 是 | DESC：倒序，ASC：正序。可选值 `DESC`、`ASC` |

#### 脚本选项与运行约定

[`seerfar_wb_market_keyword_search.py`](../../scripts/seerfar_wb_market_keyword_search.py) 接收上表所列的 JSON 对象。可选参数、缓存和文件保存方式见[执行方式](../../SKILL.md#执行方式)。

### 响应结构

从 `data.records` 展示 `query` 的原文、已有译文及 `searchVolume`。报告页码和排序条件。

| 字段 | 类型 | 含义 |
|---|---|---|
| `data` | `object` | 返回数据 |
| `data.records` | `array` | 数据集合 |
| `data.records.id` | `string` | 记录id |
| `data.records.query` | `string` | 关键词 |
| `data.records.queryCn` | `string` | 关键词中文翻译 |
| `data.records.platform` | `number` | 平台，`0` 表示 Ozon，`1` 表示 Wildberries |
| `data.records.categoryInfos` | `array` | 类目信息 |
| `data.records.categoryInfos.id` | `string` | 类目id |
| `data.records.categoryInfos.titleRu` | `string` | 类目名称 |
| `data.records.categoryInfos.titlePath` | `string` | 类目路径 |
| `data.records.categoryInfos.titleCn` | `string` | 类目名称 |
| `data.records.categoryInfos.cnTitlePath` | `string` | 类目路径 |
| `data.records.categoryInfos.titleEn` | `string` | 类目名称 |
| `data.records.categoryInfos.enTitlePath` | `string` | 类目路径 |
| `data.records.categoryInfos.crossBorderSellable` | `boolean` | 是否跨境可售 |
| `data.records.categories` | `array` | 类目 ID 数组 |
| `data.records.searchVolume` | `number` | 月搜热度 |
| `data.records.count30GrowthRate` | `number` | 月搜增长 |
| `data.records.avgPrice` | `number` | 平均价格 |
| `data.records.competingProducts` | `number` | 有销量商品 |
| `data.records.sellers` | `number` | 卖家数 |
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
| `data.records.weight` | `number` | 重量，单位g |
| `data.records.sales` | `number` | 销量 |
| `data.records.revenue` | `number` | 销售额 |
| `data.records.volume` | `number` | 体积，单位L |
| `data.records.reviews` | `number` | 评论数 |
| `data.records.ratings` | `number` | 评分 |
| `data.records.queryTime` | `string` | 查询时间 |
| `data.records.createTime` | `string` | 创建时间 |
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

`data.records` 为空时，说明本次筛选没有返回热词，不能推断市场搜索量为零。

### curl 示例

```bash
curl -X POST --max-time 150 "${LINKFOX_TOOL_GATEWAY:-https://tool-gateway.linkfox.com}/seerfar/wb/marketKeywordSearch" \
  -H 'REQUEST_MODE: skill' \
  -H 'Accept: application/json' \
  -H 'Content-Type: application/json' \
  -H 'User-Agent: LinkFox-Skill/2.0' \
  -H "Authorization: ${LINKFOX_AGENT_API_KEY:-$LINKFOXAGENT_API_KEY}" \
  -H "SESSION_ID${SESSION_ID:+: }${SESSION_ID:-;}" \
  -H "MESSAGE_ID${MESSAGE_ID:+: }${MESSAGE_ID:-;}" \
  -H "MODE_ID${MODE_ID:+: }${MODE_ID:-;}" \
  -H "APP_NAME${APP_NAME:+: }${APP_NAME:-;}" \
  -d '{"page":{"pageNumber":1,"pageSize":1,"orders":[{"field":"searchVolume","direction":"DESC"}]}}'
```

### 响应示例

```json
{
  "code": 200,
  "msg": "SUCCESS",
  "data": {"records": [{"query": "кроссовки женские", "searchVolume": 5741678}]}
}
```

[Seerfar 官方接口文档](http://doc.seerfar.cn/api-docs.html?lang=en-US#wb-market-keyword-search)
