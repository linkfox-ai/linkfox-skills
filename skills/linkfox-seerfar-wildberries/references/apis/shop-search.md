# Wildberries 店铺商品查询接口参考

## 接口：店铺商品查询

### 调用规范

- 请求方式、认证和请求头见[公共规则](../api.md#公共规则)。
- **请求地址** `${LINKFOX_TOOL_GATEWAY}/seerfar/wb/shopSearch`
- **对应上游** `POST /open-api/shop/detail/search/wb`
- 用店铺 ID。首页附带全店近 30 天销量、销售额、商品数和配送分布，后续页只取商品列表。

### 请求参数

| 字段 | 类型 | 必填 | 含义、取值与限制 |
|---|---|---|---|
| `id` | `number` | 是 | 店铺 ID |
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
| `brand` | `object` | 否 | 品牌 |
| `brand.type` | `number` | 否 | 0:包含品牌 1:排除品牌 2:无品牌 |
| `brand.brandName` | `array` | 否 | 品牌名称 |
| `page` | `object` | 是 | 分页参数 |
| `page.pageNumber` | `number` | 是 | 页码，从 1 开始，传正整数 |
| `page.pageSize` | `number` | 是 | 每页条数，传 1 至 100 的整数 |
| `page.orders` | `array` | 是 | 排序规则 |
| `page.orders.field` | `string` | 是 | 排序字段，支持：revenue,price,sales,grossMargin,variants,reviewCount,reviewRating,upTime,weight,volume,questionsAndAnswers |
| `page.orders.direction` | `string` | 是 | DESC：倒序，ASC：正序。可选值 `DESC`、`ASC` |

#### 脚本选项与运行约定

[`seerfar_wb_shop_search.py`](../../scripts/seerfar_wb_shop_search.py) 接收上表所列的 JSON 对象。可选参数、缓存和文件保存方式见[执行方式](../../SKILL.md#执行方式)。

### 响应结构

从 `data.products` 取本页商品，第一页才有店铺汇总。区分整店总销量与商品销量。

| 字段 | 类型 | 含义 |
|---|---|---|
| `data` | `object` | 返回数据 |
| `data.productCount` | `integer` | 商品数，仅在 page.pageNumber=1 时返回 |
| `data.totalProducts` | `integer` | WB 店铺商品总数（64 位整数）；仅在 page.pageNumber=1 且源数据非 null 时返回，0 保留；与 productCount 分开提供 |
| `data.rating` | `number` | 店铺评分，仅在 page.pageNumber=1 时返回 |
| `data.totalRevenue` | `number` | 销售额，仅在 page.pageNumber=1 时返回 |
| `data.totalSales` | `integer` | 销量，仅在 page.pageNumber=1 时返回 |
| `data.dailySales` | `integer` | 日均销量（销量除以 30 后向上取整），仅在 page.pageNumber=1 时返回 |
| `data.fulfillment` | `object` | 配送方式与对应商品数的映射；组合配送方式以 & 连接。仅在 page.pageNumber=1 时返回 |
| `data.products` | `array` | 店铺商品数据 |
| `data.products.sku` | `number` | 商品 SKU |
| `data.products.title` | `string` | 商品标题 |
| `data.products.productUrl` | `string` | 商品链接 |
| `data.products.brandId` | `number` | 品牌 ID |
| `data.products.brandName` | `string` | 品牌名称 |
| `data.products.imageUrl` | `string` | 商品图片链接 |
| `data.products.sellerId` | `number` | 卖家 ID |
| `data.products.sellerName` | `string` | 卖家名称 |
| `data.products.fulfillment` | `array` | 配送方式 |
| `data.products.questionsAndAnswers` | `number` | 问答数 |
| `data.products.upTime` | `number` | 上架时间戳，毫秒 |
| `data.products.upDays` | `number` | 上架天数 |
| `data.products.upMonths` | `number` | 上架月数 |
| `data.products.price` | `number` | 价格，单位卢布 |
| `data.products.grossMargin` | `number` | 毛利率 |
| `data.products.reviewCount` | `number` | 评论数 |
| `data.products.reviewRating` | `number` | 评分 |
| `data.products.sales` | `number` | 销量 |
| `data.products.salesRate` | `number` | 销量增长率 |
| `data.products.revenue` | `number` | 销售额 |
| `data.products.revenueRate` | `number` | 销售额增长率 |
| `data.products.categoryInfo` | `object` | 类目 |
| `data.products.categoryInfo.category` | `object` | 类目 |
| `data.products.categoryInfo.category.id` | `string` | 类目id |
| `data.products.categoryInfo.category.enTitle` | `string` | 类目名称 |
| `data.products.categoryInfo.category.title` | `string` | 类目名称 |
| `data.products.categoryInfo.category.cnTitle` | `string` | 类目名称 |
| `data.products.categoryInfo.category.pid` | `string` | 父类id |
| `data.products.categoryInfo.category.level` | `number` | 类目层级 |
| `data.products.categoryInfo.category.disabled` | `boolean` | 类目禁用标记 |
| `data.products.categoryInfo.category.crossBorderSellable` | `boolean` | 是否跨境可售 |
| `data.products.categoryInfo.category.children` | `array` | 子类目信息 |
| `data.products.categoryInfo.fullCategoryId` | `array` | 类目id路径 |
| `data.products.categoryInfo.titlePath` | `string` | 类目路径 |
| `data.products.categoryInfo.cnTitlePath` | `string` | 类目路径 |
| `data.products.categoryInfo.enTitlePath` | `string` | 类目路径 |
| `data.products.volume` | `number` | 体积，单位L |
| `data.products.dimension` | `string` | 尺寸，单位厘米 |
| `data.products.variants` | `number` | 变体数 |
| `data.products.variationsRelationId` | `number` | 变体关联id |
| `data.products.sellerType` | `number` | 卖家类型，0：本土，1：跨境 |
| `data.products.weight` | `number` | 重量，单位g |
| `data.hasNextPage` | `boolean` | 是否有下一页 |

### 响应码规则

#### 基础规则

见[响应码基本规则](../api.md#响应码基本规则)。

#### 业务规则

后续页缺少店铺汇总属于正常情况。若 `data.products` 为空，说明本页没有商品，不能据此推断全店销量为零。

### curl 示例

```bash
curl -X POST --max-time 150 "${LINKFOX_TOOL_GATEWAY:-https://tool-gateway.linkfox.com}/seerfar/wb/shopSearch" \
  -H 'REQUEST_MODE: skill' \
  -H 'Accept: application/json' \
  -H 'Content-Type: application/json' \
  -H 'User-Agent: LinkFox-Skill/2.0' \
  -H "Authorization: ${LINKFOX_AGENT_API_KEY:-$LINKFOXAGENT_API_KEY}" \
  -H "SESSION_ID${SESSION_ID:+: }${SESSION_ID:-;}" \
  -H "MESSAGE_ID${MESSAGE_ID:+: }${MESSAGE_ID:-;}" \
  -H "MODE_ID${MODE_ID:+: }${MODE_ID:-;}" \
  -H "APP_NAME${APP_NAME:+: }${APP_NAME:-;}" \
  -d '{"id":466700,"page":{"pageNumber":1,"pageSize":1,"orders":[{"field":"revenue","direction":"DESC"}]}}'
```

### 响应示例

```json
{
  "code": 200,
  "msg": "SUCCESS",
  "data": {"totalSales": 120480, "products": [{"sku": 23651254, "sales": 91317, "revenue": 372460586}]}
}
```

[Seerfar 官方接口文档](http://doc.seerfar.cn/api-docs.html?lang=en-US#wb-shop-search)
