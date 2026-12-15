# Wildberries 热销商品筛选接口参考

## 接口：热销商品筛选

### 调用规范

- 请求方式、认证和请求头见[公共规则](../api.md#公共规则)。
- **请求地址** `${LINKFOX_TOOL_GATEWAY}/seerfar/wb/productReportSearch`
- **对应上游** `POST /open-api/productReport/search/wb`
- 按价格、销量、评分等条件筛选热销商品，用 `page.orders` 指定排名维度。

### 请求参数

| 字段 | 类型 | 必填 | 含义、取值与限制 |
|---|---|---|---|
| `reviewCount` | `object` | 否 | 评论数 |
| `reviewCount.min` | `number` | 否 | 最小评论数 |
| `reviewCount.max` | `number` | 否 | 最大评论数 |
| `reviewRating` | `object` | 否 | 评分 |
| `reviewRating.min` | `number` | 否 | 最小评分 |
| `reviewRating.max` | `number` | 否 | 最大评分 |
| `questionsAndAnswers` | `object` | 否 | 问答数 |
| `questionsAndAnswers.min` | `number` | 否 | 最少问答数 |
| `questionsAndAnswers.max` | `number` | 否 | 最多问答数 |
| `price` | `object` | 否 | 价格，单位卢布 |
| `price.min` | `number` | 否 | 最小价格 |
| `price.max` | `number` | 否 | 最大价格 |
| `monthlyRevenue` | `object` | 否 | 销售额 |
| `monthlyRevenue.min` | `number` | 否 | 最小销售额 |
| `monthlyRevenue.max` | `number` | 否 | 最大销售额 |
| `monthlySales` | `object` | 否 | 销量 |
| `monthlySales.min` | `number` | 否 | 最小销量 |
| `monthlySales.max` | `number` | 否 | 最大销量 |
| `monthlySalesRate` | `object` | 否 | 销量增长率 |
| `monthlySalesRate.min` | `number` | 否 | 最小销量增长率 |
| `monthlySalesRate.max` | `number` | 否 | 最大销量增长率 |
| `weight` | `object` | 否 | 重量，单位g |
| `weight.min` | `number` | 否 | 最小重量 |
| `weight.max` | `number` | 否 | 最大重量 |
| `volume` | `object` | 否 | 体积，单位L |
| `volume.min` | `number` | 否 | 最小体积 |
| `volume.max` | `number` | 否 | 最大体积 |
| `grossMargin` | `object` | 否 | 毛利率 |
| `grossMargin.min` | `number` | 否 | 最小毛利率 |
| `grossMargin.max` | `number` | 否 | 最大毛利率 |
| `variants` | `object` | 否 | 变体数 |
| `variants.min` | `number` | 否 | 最小变体数 |
| `variants.max` | `number` | 否 | 最大变体数 |
| `keywords` | `array` | 否 | 关键词 |
| `creationDate` | `number` | 否 | 上架时间，null：不筛选，1：近30天，3：近90天，6：近180天，12：近一年，24：近2年 |
| `categoryIds` | `array` | 否 | 类目 ID 字符串数组 |
| `fulfillment` | `array` | 否 | 配送方式, 可传值：FBS_DOMESTIC, FBS_OVERSEAS, FBW,FBS,WB。可选值 `FBS_DOMESTIC`、`FBS_OVERSEAS`、`FBW`、`FBS`、`WB` |
| `skus` | `array` | 否 | 商品 SKU 数组，最多 10 个 64 位整数 |
| `sellerName` | `array` | 否 | 卖家名称 |
| `brand` | `object` | 否 | 品牌 |
| `brand.type` | `number` | 否 | 0:包含品牌 1:排除品牌 2:无品牌 |
| `brand.brandName` | `array` | 否 | 品牌名称 |
| `variationsMerge` | `number` | 否 | 合并变体，0：不合并，1：合并 |
| `searchDate` | `string` | 否 | 日期格式为 `yyyy-MM-dd`，限近 1 年。省略时查询近 30 天。例如传 `2026-04-01` 查询 2026 年 3 月的数据 |
| `page` | `object` | 是 | 分页参数 |
| `page.pageNumber` | `number` | 是 | 页码，从 1 开始，传正整数 |
| `page.pageSize` | `number` | 是 | 每页条数，传 1 至 100 的整数 |
| `page.orders` | `array` | 是 | 排序规则 |
| `page.orders.field` | `string` | 是 | 排序字段，支持：revenue,price,sales,grossMargin,variants,reviewCount,reviewRating,upTime,weight,volume,questionsAndAnswers |
| `page.orders.direction` | `string` | 是 | DESC：倒序，ASC：正序。可选值 `DESC`、`ASC` |

#### 脚本选项与运行约定

[`seerfar_wb_product_report_search.py`](../../scripts/seerfar_wb_product_report_search.py) 接收上表所列的 JSON 对象。可选参数、缓存和文件保存方式见[执行方式](../../SKILL.md#执行方式)。

### 响应结构

从 `data.records` 读取商品及所选排序指标，同时报告筛选条件、页码和总条数。

| 字段 | 类型 | 含义 |
|---|---|---|
| `data` | `object` | 返回数据 |
| `data.records` | `array` | 数据集合 |
| `data.records.sku` | `number` | 商品 SKU |
| `data.records.title` | `string` | 商品标题 |
| `data.records.productUrl` | `string` | 商品链接 |
| `data.records.brandId` | `number` | 品牌 ID |
| `data.records.brandName` | `string` | 品牌名称 |
| `data.records.imageUrl` | `string` | 商品图片链接 |
| `data.records.sellerId` | `number` | 卖家 ID |
| `data.records.sellerName` | `string` | 卖家名称 |
| `data.records.fulfillment` | `array` | 配送方式 |
| `data.records.questionsAndAnswers` | `number` | 问答数 |
| `data.records.upTime` | `number` | 上架时间戳，毫秒 |
| `data.records.upDays` | `number` | 上架天数 |
| `data.records.upMonths` | `number` | 上架月数 |
| `data.records.price` | `number` | 价格，单位卢布 |
| `data.records.grossMargin` | `number` | 毛利率 |
| `data.records.reviewCount` | `number` | 评论数 |
| `data.records.reviewRating` | `number` | 评分 |
| `data.records.sales` | `number` | 销量 |
| `data.records.salesRate` | `number` | 销量增长率 |
| `data.records.revenue` | `number` | 销售额 |
| `data.records.revenueRate` | `number` | 销售额增长率 |
| `data.records.categoryInfo` | `object` | 类目 |
| `data.records.categoryInfo.category` | `object` | 类目 |
| `data.records.categoryInfo.category.id` | `string` | 类目id |
| `data.records.categoryInfo.category.enTitle` | `string` | 类目名称 |
| `data.records.categoryInfo.category.title` | `string` | 类目名称 |
| `data.records.categoryInfo.category.cnTitle` | `string` | 类目名称 |
| `data.records.categoryInfo.category.pid` | `string` | 父类id |
| `data.records.categoryInfo.category.level` | `number` | 类目层级 |
| `data.records.categoryInfo.category.disabled` | `boolean` | 类目禁用标记 |
| `data.records.categoryInfo.category.crossBorderSellable` | `boolean` | 是否跨境可售 |
| `data.records.categoryInfo.category.children` | `array` | 子类目信息 |
| `data.records.categoryInfo.fullCategoryId` | `array` | 类目id路径 |
| `data.records.categoryInfo.titlePath` | `string` | 类目路径 |
| `data.records.categoryInfo.cnTitlePath` | `string` | 类目路径 |
| `data.records.categoryInfo.enTitlePath` | `string` | 类目路径 |
| `data.records.volume` | `number` | 体积，单位L |
| `data.records.dimension` | `string` | 尺寸，单位厘米 |
| `data.records.variants` | `number` | 变体数 |
| `data.records.variationsRelationId` | `number` | 变体关联id |
| `data.records.sellerType` | `number` | 卖家类型，0：本土，1：跨境 |
| `data.records.weight` | `number` | 重量，单位g |
| `data.total` | `number` | 符合筛选条件的商品数 |
| `data.size` | `number` | （已弃用） |
| `data.current` | `number` | （已弃用） |
| `data.currentSize` | `number` | （已弃用） |
| `data.totalPages` | `number` | （已弃用） |
| `data.orders` | `array` | （已弃用） |
| `data.timeInterval` | `object` | （已弃用） |
| `data.timeInterval.min` | `string` | （已弃用） |
| `data.timeInterval.max` | `string` | （已弃用） |

### 响应码规则

#### 基础规则

见[响应码基本规则](../api.md#响应码基本规则)。

#### 业务规则

`data.records` 为空时说明本页没有匹配商品。保留筛选和排序条件，避免自动放宽条件继续请求。

### curl 示例

```bash
curl -X POST --max-time 150 "${LINKFOX_TOOL_GATEWAY:-https://tool-gateway.linkfox.com}/seerfar/wb/productReportSearch" \
  -H 'REQUEST_MODE: skill' \
  -H 'Accept: application/json' \
  -H 'Content-Type: application/json' \
  -H 'User-Agent: LinkFox-Skill/2.0' \
  -H "Authorization: ${LINKFOX_AGENT_API_KEY:-$LINKFOXAGENT_API_KEY}" \
  -H "SESSION_ID${SESSION_ID:+: }${SESSION_ID:-;}" \
  -H "MESSAGE_ID${MESSAGE_ID:+: }${MESSAGE_ID:-;}" \
  -H "MODE_ID${MODE_ID:+: }${MODE_ID:-;}" \
  -H "APP_NAME${APP_NAME:+: }${APP_NAME:-;}" \
  -d '{"page":{"pageNumber":1,"pageSize":1,"orders":[{"field":"revenue","direction":"DESC"}]}}'
```

### 响应示例

```json
{
  "code": 200,
  "msg": "SUCCESS",
  "data": {"records": [{"sku": 23651254, "price": 4246.0, "sales": 91317}]}
}
```

[Seerfar 官方接口文档](http://doc.seerfar.cn/api-docs.html?lang=en-US#wb-product-report-search)
