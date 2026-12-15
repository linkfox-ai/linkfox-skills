# Wildberries 类目商品查询接口参考

## 接口：类目商品查询

### 调用规范

- 请求方式、认证和请求头见[公共规则](../api.md#公共规则)。
- **请求地址** `${LINKFOX_TOOL_GATEWAY}/seerfar/wb/categorySearch`
- **对应上游** `POST /open-api/category/detail/search/wb`
- 类目 ID 用字符串。保留类目汇总与本页商品各自的统计口径。

### 请求参数

| 字段 | 类型 | 必填 | 含义、取值与限制 |
|---|---|---|---|
| `categoryId` | `string` | 是 | 非空类目 ID，见 [Wildberries 类目](https://e1p7i0bkkue.feishu.cn/wiki/VBjDwzBGliyUKMkYTMmcihYsnmi?from=from_copylink) |
| `date` | `string` | 否 | 查询日期。仅能查询近1年的数据。查近30天数据时，不传该参数。查历史月份数据时，传参格式：yyyy-MM。例如：2026-02 |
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
| `fulfillment` | `string` | 否 | 配送方式，可传值：FBS_DOMESTIC, FBS_OVERSEAS, FBW, FBS, WB。可选值 `FBS_DOMESTIC`、`FBS_OVERSEAS`、`FBW`、`FBS`、`WB` |
| `skus` | `array` | 否 | 商品 SKU 数组，最多 10 个 64 位整数 |
| `sellerName` | `array` | 否 | 卖家名称 |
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

[`seerfar_wb_category_search.py`](../../scripts/seerfar_wb_category_search.py) 接收上表所列的 JSON 对象。可选参数、缓存和文件保存方式见[执行方式](../../SKILL.md#执行方式)。

### 响应结构

`data.productList` 是本页商品。单独展示类目汇总、日期与季节性指标，避免与页内商品相加。

| 字段 | 类型 | 含义 |
|---|---|---|
| `data` | `object` | 返回数据 |
| `data.id` | `string` | 类目id |
| `data.rating` | `number` | 类目商品平均评分 |
| `data.totalRevenue` | `number` | 类目总销售额 |
| `data.avgPrice` | `number` | 商品平均价格 |
| `data.totalSales` | `number` | 类目总销量 |
| `data.sellerType` | `object` | 各配送方式商品个数 |
| `data.sellerType.FBS` | `number` | FBS商品个数 |
| `data.sellerType.FBS&FBW` | `number` | FBS&FBW商品个数 |
| `data.sellerType.FBS_DOMESTIC` | `number` | FBS_DOMESTIC商品个数 |
| `data.sellerType.FBS_OVERSEAS&FBW` | `number` | FBS_OVERSEAS&FBW商品个数 |
| `data.sellerType.FBW` | `number` | FBW商品个数 |
| `data.sellerType.WB` | `number` | WB商品个数 |
| `data.startDate` | `string` | 起始日期 |
| `data.endDate` | `string` | 结束日期 |
| `data.categoryInfo` | `object` | 类目信息 |
| `data.categoryInfo.category` | `object` | 类目信息 |
| `data.categoryInfo.category.id` | `string` | 类目id |
| `data.categoryInfo.category.enTitle` | `string` | 类目英文名称 |
| `data.categoryInfo.category.title` | `string` | 类目俄文名称 |
| `data.categoryInfo.category.cnTitle` | `string` | 类目中文名称 |
| `data.categoryInfo.category.pid` | `string` | 父类id |
| `data.categoryInfo.category.level` | `number` | 类目层级 |
| `data.categoryInfo.category.disabled` | `boolean` | 类目禁用标记 |
| `data.categoryInfo.category.crossBorderSellable` | `boolean` | 是否跨境可售 |
| `data.categoryInfo.category.children` | `array` | 子类目信息 |
| `data.categoryInfo.fullCategoryId` | `array` | 类目id路径 |
| `data.categoryInfo.titlePath` | `string` | 类目路径 |
| `data.categoryInfo.cnTitlePath` | `string` | 类目路径 |
| `data.categoryInfo.enTitlePath` | `string` | 类目路径 |
| `data.categoryLibraryName` | `string` | 类目库名称（已弃用） |
| `data.seasonalityAmplitude` | `string` | NO_SEASONALITY：无季节性；WEAK_SEASONALITY：弱季节性；STRONG_SEASONALITY：强季节性 |
| `data.seasonalityCoef` | `string` | PEAK_SEASON：旺季；TRANSITION_PERIOD：过渡期；OFF_SEASON：淡季； |
| `data.productList` | `array` | 商品列表 |
| `data.productList.sku` | `number` | 商品 SKU |
| `data.productList.title` | `string` | 商品标题 |
| `data.productList.productUrl` | `string` | 商品链接 |
| `data.productList.brandId` | `number` | 品牌 ID |
| `data.productList.brandName` | `string` | 品牌名称 |
| `data.productList.imageUrl` | `string` | 商品图片链接 |
| `data.productList.sellerId` | `number` | 卖家 ID |
| `data.productList.sellerName` | `string` | 卖家名称 |
| `data.productList.fulfillment` | `array` | 配送方式 |
| `data.productList.questionsAndAnswers` | `number` | qa数 |
| `data.productList.upTime` | `number` | 上架时间戳（毫秒） |
| `data.productList.upDays` | `number` | 上架天数 |
| `data.productList.upMonths` | `number` | 上架月数 |
| `data.productList.categoryRank` | `number` | 类目排名（已弃用） |
| `data.productList.price` | `number` | 价格 |
| `data.productList.grossMargin` | `number` | 毛利率 |
| `data.productList.reviewCount` | `number` | 评论数 |
| `data.productList.reviewRating` | `number` | 评分 |
| `data.productList.sales` | `number` | 销量 |
| `data.productList.originSales` | `number` | 销量（已弃用） |
| `data.productList.salesRate` | `number` | 销量增长率 |
| `data.productList.revenue` | `number` | 销售额 |
| `data.productList.revenueRate` | `number` | 销售额增长率 |
| `data.productList.categoryInfo` | `object` | 类目 |
| `data.productList.categoryInfo.category` | `object` | 类目信息 |
| `data.productList.categoryInfo.category.id` | `string` | 类目id |
| `data.productList.categoryInfo.category.enTitle` | `string` | 类目名称 |
| `data.productList.categoryInfo.category.title` | `string` | 类目名称 |
| `data.productList.categoryInfo.category.cnTitle` | `string` | 类目名称 |
| `data.productList.categoryInfo.category.pid` | `string` | 父类id |
| `data.productList.categoryInfo.category.level` | `number` | 类目层级 |
| `data.productList.categoryInfo.category.disabled` | `boolean` | 类目禁用标记 |
| `data.productList.categoryInfo.category.crossBorderSellable` | `boolean` | 是否跨境可售 |
| `data.productList.categoryInfo.category.children` | `array` | 子类目信息 |
| `data.productList.categoryInfo.fullCategoryId` | `array` | 类目id路径 |
| `data.productList.categoryInfo.titlePath` | `string` | 类目路径 |
| `data.productList.categoryInfo.cnTitlePath` | `string` | 类目路径 |
| `data.productList.categoryInfo.enTitlePath` | `string` | 类目路径 |
| `data.productList.volume` | `number` | 体积 |
| `data.productList.dimension` | `string` | 尺寸，单位厘米 |
| `data.productList.variants` | `number` | 变体数 |
| `data.productList.variationsRelationId` | `number` | 变体关联id |
| `data.productList.sellerType` | `number` | 卖家类型 |
| `data.productList.naturalRank` | `number` | 自然排名（已弃用） |
| `data.productList.adRank` | `number` | 广告排名（已弃用） |
| `data.productList.weight` | `number` | 重量，单位：g |
| `data.hasNextPage` | `boolean` | 是否有下一页 |

### 响应码规则

#### 基础规则

见[响应码基本规则](../api.md#响应码基本规则)。

#### 业务规则

`data.productList` 为空时，仍可展示已返回的类目汇总，不能由当页商品数推算整个类目的商品数。

### curl 示例

```bash
curl -X POST --max-time 150 "${LINKFOX_TOOL_GATEWAY:-https://tool-gateway.linkfox.com}/seerfar/wb/categorySearch" \
  -H 'REQUEST_MODE: skill' \
  -H 'Accept: application/json' \
  -H 'Content-Type: application/json' \
  -H 'User-Agent: LinkFox-Skill/2.0' \
  -H "Authorization: ${LINKFOX_AGENT_API_KEY:-$LINKFOXAGENT_API_KEY}" \
  -H "SESSION_ID${SESSION_ID:+: }${SESSION_ID:-;}" \
  -H "MESSAGE_ID${MESSAGE_ID:+: }${MESSAGE_ID:-;}" \
  -H "MODE_ID${MODE_ID:+: }${MODE_ID:-;}" \
  -H "APP_NAME${APP_NAME:+: }${APP_NAME:-;}" \
  -d '{"categoryId":"1687","page":{"pageNumber":1,"pageSize":1,"orders":[{"field":"revenue","direction":"DESC"}]}}'
```

### 响应示例

```json
{
  "code": 200,
  "msg": "SUCCESS",
  "data": {"productList": [{"sku": 144860917, "price": 2050, "sales": 4381}]}
}
```

[Seerfar 官方接口文档](http://doc.seerfar.cn/api-docs.html?lang=en-US#wb-category-search)
