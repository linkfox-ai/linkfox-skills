# Wildberries 店铺类目分析接口参考

## 接口：店铺类目分析

### 调用规范

- 请求方式、认证和请求头见[公共规则](../api.md#公共规则)。
- **请求地址** `${LINKFOX_TOOL_GATEWAY}/seerfar/wb/shopCategorySearch`
- **对应上游** `POST /open-api/shop/detail/category/search/wb`
- 按店铺把销量和销售额拆到类目。类目 Top 汇总位于首页。

### 请求参数

| 字段 | 类型 | 必填 | 含义、取值与限制 |
|---|---|---|---|
| `id` | `integer` | 是 | 店铺 ID |
| `date` | `string` | 否 | 传入目标月份的次月 1 日，格式为 `yyyy-MM-dd`。例如传 `2026-07-01` 查询 2026 年 6 月的数据。 |
| `categoryIds` | `array` | 否 | 类目 ID 字符串数组 |
| `avgPrice` | `object` | 否 | 平均价格 |
| `avgPrice.min` | `number` | 否 | 最小平均价格 |
| `avgPrice.max` | `number` | 否 | 最大平均价格 |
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
| `page.orders.field` | `string` | 否 | 排序字段，支持：products, avgPrice, totalSales, totalRevenues, salesRate, revenueRate |
| `page.orders.direction` | `string` | 否 | 排序方向：DESC 倒序，ASC 正序。可选值 `DESC`、`ASC` |

#### 脚本选项与运行约定

[`seerfar_wb_shop_category_search.py`](../../scripts/seerfar_wb_shop_category_search.py) 接收上表所列的 JSON 对象。可选参数、缓存和文件保存方式见[执行方式](../../SKILL.md#执行方式)。

### 响应结构

从 `data.categories.records` 读取该店铺的类目明细，首页的 `data.top` 单独列出。

| 字段 | 类型 | 含义 |
|---|---|---|
| `data.categories` | `object` | 分页数据 |
| `data.categories.records` | `array` | 当前页记录 |
| `data.categories.total` | `integer` | 记录总数 |
| `data.categories.size` | `integer` | 每页条数 |
| `data.categories.current` | `integer` | 当前页码 |
| `data.categories.currentSize` | `integer` | 当前页记录数 |
| `data.categories.totalPages` | `integer` | 总页数 |
| `data.categories.orders` | `array` | 实际排序规则 |
| `data.categories.orders.field` | `string` | 排序字段 |
| `data.categories.orders.direction` | `string` | 排序方向 |
| `data.categories.records.id` | `string` | 分组 ID。官方标为字符串，网关实测也会返回数字，按标识符原样保留 |
| `data.categories.records.totalRevenues` | `number` | 销售额 |
| `data.categories.records.totalSales` | `integer` | 销量 |
| `data.categories.records.revenueRate` | `number` | 销售额增长率 |
| `data.categories.records.salesRate` | `number` | 销量增长率 |
| `data.categories.records.products` | `integer` | 商品数 |
| `data.categories.records.avgPrice` | `number` | 平均价格，单位卢布 |
| `data.categories.records.categoryInfo` | `object` | 完整类目路径信息 |
| `data.categories.records.categoryInfo.category` | `object` | 当前类目信息 |
| `data.categories.records.categoryInfo.category.id` | `string` | 类目 ID |
| `data.categories.records.categoryInfo.category.enTitle` | `string` | 类目英文名称 |
| `data.categories.records.categoryInfo.category.title` | `string` | 类目俄文名称 |
| `data.categories.records.categoryInfo.category.cnTitle` | `string` | 类目中文名称 |
| `data.categories.records.categoryInfo.category.pid` | `string` | 父类目 ID |
| `data.categories.records.categoryInfo.category.level` | `integer` | 类目层级 |
| `data.categories.records.categoryInfo.category.disabled` | `boolean` | 类目禁用标记 |
| `data.categories.records.categoryInfo.category.crossBorderSellable` | `boolean` | 是否支持跨境销售 |
| `data.categories.records.categoryInfo.category.children` | `array` | 子类目列表 |
| `data.categories.records.categoryInfo.fullCategoryId` | `array` | 完整类目 ID 路径 |
| `data.categories.records.categoryInfo.titlePath` | `string` | 完整俄文类目路径 |
| `data.categories.records.categoryInfo.cnTitlePath` | `string` | 完整中文类目路径 |
| `data.categories.records.categoryInfo.enTitlePath` | `string` | 完整英文类目路径 |
| `data.top` | `object` | 类目销售额/销量 Top 数据，仅在 pageNumber=1 时返回 |
| `data.top.revenues` | `array` | 销售额 Top 列表 |
| `data.top.revenues.id` | `string` | 类目 ID。官方标为字符串，网关实测也会返回数字，按标识符原样保留 |
| `data.top.revenues.name` | `string` | 类目名称 |
| `data.top.revenues.quantity` | `number` | 销售额 |
| `data.top.sales` | `array` | 销量 Top 列表 |
| `data.top.sales.id` | `string` | 类目 ID。官方标为字符串，网关实测也会返回数字，按标识符原样保留 |
| `data.top.sales.name` | `string` | 类目名称 |
| `data.top.sales.quantity` | `integer` | 销量 |

### 响应码规则

#### 基础规则

见[响应码基本规则](../api.md#响应码基本规则)。

#### 业务规则

只有第一页返回 `data.top`。其他页缺少此字段时，按 `data.categories.records` 展示当前页。

### curl 示例

```bash
curl -X POST --max-time 150 "${LINKFOX_TOOL_GATEWAY:-https://tool-gateway.linkfox.com}/seerfar/wb/shopCategorySearch" \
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
  "data": {"categories": {"records": [{"id": "100", "totalRevenues": 372460586, "totalSales": 91317}]}}
}
```

[Seerfar 官方接口文档](http://doc.seerfar.cn/api-docs.html?lang=en-US#wb-shop-category-search)
