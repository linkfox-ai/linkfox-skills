# Wildberries 店铺品牌分析接口参考

## 接口：店铺品牌分析

### 调用规范

- 请求方式、认证和请求头见[公共规则](../api.md#公共规则)。
- **请求地址** `${LINKFOX_TOOL_GATEWAY}/seerfar/wb/shopBrandSearch`
- **对应上游** `POST /open-api/shop/detail/brand/search/wb`
- 选择店铺与统计时间，查看各品牌的销售额、销量及占比。Top 汇总在首页返回。

### 请求参数

| 字段 | 类型 | 必填 | 含义、取值与限制 |
|---|---|---|---|
| `id` | `integer` | 是 | 店铺 ID |
| `date` | `string` | 否 | 传入目标月份的次月 1 日，格式为 `yyyy-MM-dd`。例如传 `2026-07-01` 查询 2026 年 6 月的数据。 |
| `brand` | `object` | 否 | 品牌筛选 |
| `brand.type` | `integer` | 否 | 品牌筛选类型：0 包含，1 排除，2 无品牌 |
| `brand.brandName` | `array` | 否 | 品牌名称数组 |
| `brand.brandId` | `array` | 否 | 品牌 ID 数组 |
| `products` | `object` | 否 | 商品数 |
| `products.min` | `integer` | 否 | 最小商品数 |
| `products.max` | `integer` | 否 | 最大商品数 |
| `monthlySales` | `object` | 否 | 销量 |
| `monthlySales.min` | `integer` | 否 | 最小销量 |
| `monthlySales.max` | `integer` | 否 | 最大销量 |
| `monthlySalesRate` | `object` | 否 | 销量增长率 |
| `monthlySalesRate.min` | `number` | 否 | 最小销量增长率 |
| `monthlySalesRate.max` | `number` | 否 | 最大销量增长率 |
| `monthlyRevenue` | `object` | 否 | 销售额 |
| `monthlyRevenue.min` | `number` | 否 | 最小销售额 |
| `monthlyRevenue.max` | `number` | 否 | 最大销售额 |
| `monthlyRevenueRate` | `object` | 否 | 销售额增长率 |
| `monthlyRevenueRate.min` | `number` | 否 | 最小销售额增长率 |
| `monthlyRevenueRate.max` | `number` | 否 | 最大销售额增长率 |
| `page` | `object` | 是 | 分页参数 |
| `page.pageNumber` | `integer` | 是 | 页码，从 1 开始 |
| `page.pageSize` | `integer` | 是 | 每页条数，传 1 至 100 的整数 |
| `page.orders` | `array` | 否 | 可省略排序。传入时，每个排序项都要同时填写 `field` 和 `direction` |
| `page.orders.field` | `string` | 否 | 排序字段，支持：products, totalSales, totalRevenues, salesRate, revenueRate |
| `page.orders.direction` | `string` | 否 | 排序方向：DESC 倒序，ASC 正序。可选值 `DESC`、`ASC` |

#### 脚本选项与运行约定

[`seerfar_wb_shop_brand_search.py`](../../scripts/seerfar_wb_shop_brand_search.py) 接收上表所列的 JSON 对象。可选参数、缓存和文件保存方式见[执行方式](../../SKILL.md#执行方式)。

### 响应结构

从 `data.brands.records` 读取品牌明细，第一页可另取 `data.top` 的汇总或排名。

| 字段 | 类型 | 含义 |
|---|---|---|
| `data.brands` | `object` | 分页数据 |
| `data.brands.records` | `array` | 当前页记录 |
| `data.brands.total` | `integer` | 记录总数 |
| `data.brands.size` | `integer` | 每页条数 |
| `data.brands.current` | `integer` | 当前页码 |
| `data.brands.currentSize` | `integer` | 当前页记录数 |
| `data.brands.totalPages` | `integer` | 总页数 |
| `data.brands.orders` | `array` | 实际排序规则 |
| `data.brands.orders.field` | `string` | 排序字段 |
| `data.brands.orders.direction` | `string` | 排序方向 |
| `data.brands.records.id` | `string` | 分组 ID。官方标为字符串，网关实测也会返回数字，按标识符原样保留 |
| `data.brands.records.totalRevenues` | `number` | 销售额 |
| `data.brands.records.totalSales` | `integer` | 销量 |
| `data.brands.records.revenueRate` | `number` | 销售额增长率 |
| `data.brands.records.salesRate` | `number` | 销量增长率 |
| `data.brands.records.products` | `integer` | 商品数 |
| `data.brands.records.avgPrice` | `number` | 当前查询范围内销售额 Top100 商品的平均价格 |
| `data.brands.records.avgRevenue` | `number` | 当前查询范围内热销商品的平均销售额 |
| `data.brands.records.avgSales` | `integer` | 当前查询范围内热销商品的平均销量 |
| `data.brands.records.avgRating` | `number` | 当前查询范围内热销商品的平均评分 |
| `data.brands.records.avgReviewCount` | `number` | 当前查询范围内热销商品的平均评论数 |
| `data.brands.records.productsWithSales` | `integer` | 当前查询范围内有销量商品数量 |
| `data.brands.records.sellers` | `integer` | 当前查询范围内有效店铺数 |
| `data.brands.records.conversionSharing` | `number` | 当前查询范围内品牌销售额 Top10 / Top100 的百分比，范围 0～100 |
| `data.brands.records.totalProducts` | `integer` | WB 品牌商品总数（64 位整数）；源数据为 null 时省略，0 保留 |
| `data.brands.records.brandInfo` | `object` | 品牌信息 |
| `data.brands.records.brandInfo.brandId` | `integer` | 品牌 ID |
| `data.brands.records.brandInfo.brandName` | `string` | 品牌名称 |
| `data.brands.records.brandInfo.thumbnailUrl` | `string` | 品牌缩略图 URL |
| `data.brands.records.brandInfo.totalProducts` | `integer` | WB 品牌商品总数（64 位整数）；源数据为 null 时省略，0 保留 |
| `data.top` | `object` | 品牌销售额/销量 Top 数据，仅在 pageNumber=1 时返回 |
| `data.top.total` | `integer` | 当前查询范围内的有效品牌总数；源数据为 null 时省略 |
| `data.top.totalRevenue` | `number` | 当前查询范围内的总销售额；源数据为 null 时省略 |
| `data.top.totalSales` | `number` | 当前查询范围内的总销量；源数据为 null 时省略 |
| `data.top.revenueShareTop10` | `number` | 当前查询范围内 Top10 销售额占比，范围 0～100；源数据为 null 时省略 |
| `data.top.salesShareTop10` | `number` | 当前查询范围内 Top10 销量占比，范围 0～100；源数据为 null 时省略 |
| `data.top.revenues` | `array` | 销售额 Top 列表 |
| `data.top.revenues.id` | `string` | 品牌 ID。官方标为字符串，网关实测也会返回数字，按标识符原样保留 |
| `data.top.revenues.name` | `string` | 品牌名称 |
| `data.top.revenues.quantity` | `number` | 销售额 |
| `data.top.revenues.scopeShare` | `number` | 占当前查询范围总销售额的百分比，范围 0～100；源数据为 null 时省略 |
| `data.top.revenues.topShare` | `number` | 相对本销售额榜第一名的百分比，范围 0～100，用于梯形图；源数据为 null 时省略 |
| `data.top.sales` | `array` | 销量 Top 列表 |
| `data.top.sales.id` | `string` | 品牌 ID。官方标为字符串，网关实测也会返回数字，按标识符原样保留 |
| `data.top.sales.name` | `string` | 品牌名称 |
| `data.top.sales.quantity` | `integer` | 销量 |
| `data.top.sales.scopeShare` | `number` | 占当前查询范围总销量的百分比，范围 0～100；源数据为 null 时省略 |
| `data.top.sales.topShare` | `number` | 相对本销量榜第一名的百分比，范围 0～100，用于梯形图；源数据为 null 时省略 |

### 响应码规则

#### 基础规则

见[响应码基本规则](../api.md#响应码基本规则)。

#### 业务规则

只有第一页返回 `data.top`。其他页缺少此字段时，按 `data.brands.records` 展示当前页。

### curl 示例

```bash
curl -X POST --max-time 150 "${LINKFOX_TOOL_GATEWAY:-https://tool-gateway.linkfox.com}/seerfar/wb/shopBrandSearch" \
  -H 'REQUEST_MODE: skill' \
  -H 'Accept: application/json' \
  -H 'Content-Type: application/json' \
  -H 'User-Agent: LinkFox-Skill/2.0' \
  -H "Authorization: ${LINKFOX_AGENT_API_KEY:-$LINKFOXAGENT_API_KEY}" \
  -H "SESSION_ID${SESSION_ID:+: }${SESSION_ID:-;}" \
  -H "MESSAGE_ID${MESSAGE_ID:+: }${MESSAGE_ID:-;}" \
  -H "MODE_ID${MODE_ID:+: }${MODE_ID:-;}" \
  -H "APP_NAME${APP_NAME:+: }${APP_NAME:-;}" \
  -d '{"id":466700,"page":{"pageNumber":1,"pageSize":1,"orders":[{"field":"totalRevenues","direction":"DESC"}]}}'
```

### 响应示例

```json
{
  "code": 200,
  "msg": "SUCCESS",
  "data": {"brands": {"records": [{"id": 58961, "totalRevenues": 372460586, "totalSales": 91317}]}}
}
```

[Seerfar 官方接口文档](http://doc.seerfar.cn/api-docs.html?lang=en-US#wb-shop-brand-search)
