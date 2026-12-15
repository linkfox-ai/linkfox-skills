# Wildberries 商品详情查询接口参考

## 接口：商品详情查询

### 调用规范

- 请求方式、认证和请求头见[公共规则](../api.md#公共规则)。
- **请求地址** `${LINKFOX_TOOL_GATEWAY}/seerfar/wb/productDetailSearch`
- **对应上游** `POST /open-api/product/detail/search/wb`
- 商品 SKU 用字符串，`includeFbs` 显式传布尔值。输出时注明起止日期及是否包含 FBS。

### 请求参数

| 字段 | 类型 | 必填 | 含义、取值与限制 |
|---|---|---|---|
| `sku` | `string` | 是 | 非空商品 SKU，按原始字符串传入 |
| `dateRange` | `string` | 否 | 日期范围，默认为近 30 天。可选值 `past_30_days`、`past_7_days`、`past_60_days`、`past_90_days`、`past_180_days`、`past_365_days` |
| `includeFbs` | `boolean` | 是 | 是否包含 FBS |

#### 脚本选项与运行约定

[`seerfar_wb_product_detail_search.py`](../../scripts/seerfar_wb_product_detail_search.py) 接收上表所列的 JSON 对象。可选参数、缓存和文件保存方式见[执行方式](../../SKILL.md#执行方式)。

### 响应结构

保留 `data.product` 的 SKU，给出统计窗口、是否包含 FBS，并区分窗口汇总和日趋势。

| 字段 | 类型 | 含义 |
|---|---|---|
| `data` | `object` | 返回数据 |
| `data.product` | `object` | 商品数据 |
| `data.product.sku` | `number` | 商品 SKU |
| `data.product.title` | `string` | 商品标题 |
| `data.product.productUrl` | `string` | 商品url |
| `data.product.brandId` | `number` | 品牌 ID |
| `data.product.brandName` | `string` | 品牌名称 |
| `data.product.brandUrl` | `string` | 品牌链接 |
| `data.product.imageUrls` | `array` | 商品图片url |
| `data.product.sellerId` | `number` | 卖家 ID |
| `data.product.sellerName` | `string` | 卖家名称 |
| `data.product.fulfillment` | `array` | 配送方式 |
| `data.product.weight` | `number` | 商品重量，单位g |
| `data.product.questionsAndAnswers` | `number` | 问答数 |
| `data.product.upTime` | `number` | 上架时间（毫秒时间戳） |
| `data.product.upDays` | `number` | 上架天数 |
| `data.product.upMonths` | `number` | 上架月数 |
| `data.product.price` | `number` | 价格 |
| `data.product.grossMargin` | `number` | 毛利率 |
| `data.product.reviewCount` | `number` | 评论数 |
| `data.product.reviewRating` | `number` | 评分 |
| `data.product.categoryInfo` | `object` | 类目信息 |
| `data.product.categoryInfo.category` | `object` | 类目信息 |
| `data.product.categoryInfo.category.id` | `string` | 类目id（seerfar自定义） |
| `data.product.categoryInfo.category.enTitle` | `string` | 类目英文名称 |
| `data.product.categoryInfo.category.title` | `string` | 类目俄文名称 |
| `data.product.categoryInfo.category.cnTitle` | `string` | 类目中文名称 |
| `data.product.categoryInfo.category.pid` | `string` | 父类目id |
| `data.product.categoryInfo.category.level` | `number` | 类目层级 |
| `data.product.categoryInfo.category.disabled` | `boolean` | 类目禁用标记 |
| `data.product.categoryInfo.category.crossBorderSellable` | `boolean` | 是否跨境可售 |
| `data.product.categoryInfo.category.children` | `array` | 子类目信息 |
| `data.product.categoryInfo.fullCategoryId` | `array` | 类目id路径 |
| `data.product.categoryInfo.titlePath` | `string` | 俄文类目路径 |
| `data.product.categoryInfo.cnTitlePath` | `string` | 中文类目路径 |
| `data.product.categoryInfo.enTitlePath` | `string` | 英文类目路径 |
| `data.product.volume` | `number` | 体积，单位L |
| `data.product.dimension` | `string` | 尺寸，单位厘米 |
| `data.product.variants` | `number` | 变体数 |
| `data.product.sellerType` | `number` | 卖家类型，0：本土，1：跨境 |
| `data.totalSales` | `number` | 销量 |
| `data.totalRevenue` | `number` | 销售额 |
| `data.dailySales` | `number` | 平均每天销量 |
| `data.stock` | `number` | 库存 |
| `data.startDate` | `string` | 起始日期 |
| `data.endDate` | `string` | 结束日期 |
| `data.categoryRanks` | `array` | 商品类目排名 |
| `data.categoryRanks.date` | `string` | 日期 |
| `data.categoryRanks.rank` | `number` | 类目排名；当 rank=5001 时，表示该商品的类目排名在 5000 名以外，5000 名以外不返回具体排名 |
| `data.categoryRanks.count` | `number` | 类目商品数 |
| `data.salesTrendVO` | `object` | 每天销售数据 |
| `data.salesTrendVO.sizes` | `array` | 尺寸 |
| `data.salesTrendVO.sizeSalesTrends` | `array` | 尺寸销售数据 |
| `data.salesTrendVO.sizeSalesTrends.optionId` | `number` | 尺寸id |
| `data.salesTrendVO.sizeSalesTrends.salesTrends` | `array` | 销售趋势数据 |
| `data.salesTrendVO.sizeSalesTrends.salesTrends.date` | `string` | 日期 |
| `data.salesTrendVO.sizeSalesTrends.salesTrends.sales` | `number` | 销量 |
| `data.salesTrendVO.sizeSalesTrends.salesTrends.revenue` | `number` | 销售额 |
| `data.salesTrendVO.sizeSalesTrends.salesTrends.price` | `number` | 价格 |
| `data.salesTrendVO.sizeSalesTrends.salesTrends.reviewCount` | `number` | 评论数 |
| `data.salesTrendVO.sizeSalesTrends.salesTrends.reviewRating` | `number` | 评分 |
| `data.salesTrendVO.sizeSalesTrends.salesTrends.stock` | `number` | 库存 |

### 响应码规则

#### 基础规则

见[响应码基本规则](../api.md#响应码基本规则)。

#### 业务规则

`data.product` 为空时说明本次未取得商品明细，不能将缺失的销量或价格写成零。

### curl 示例

```bash
curl -X POST --max-time 150 "${LINKFOX_TOOL_GATEWAY:-https://tool-gateway.linkfox.com}/seerfar/wb/productDetailSearch" \
  -H 'REQUEST_MODE: skill' \
  -H 'Accept: application/json' \
  -H 'Content-Type: application/json' \
  -H 'User-Agent: LinkFox-Skill/2.0' \
  -H "Authorization: ${LINKFOX_AGENT_API_KEY:-$LINKFOXAGENT_API_KEY}" \
  -H "SESSION_ID${SESSION_ID:+: }${SESSION_ID:-;}" \
  -H "MESSAGE_ID${MESSAGE_ID:+: }${MESSAGE_ID:-;}" \
  -H "MODE_ID${MODE_ID:+: }${MODE_ID:-;}" \
  -H "APP_NAME${APP_NAME:+: }${APP_NAME:-;}" \
  -d '{"sku":"228911894","includeFbs":true,"dateRange":"past_30_days"}'
```

### 响应示例

```json
{
  "code": 200,
  "msg": "SUCCESS",
  "data": {"product": {"sku": 228911894, "price": 7845, "reviewRating": 4.8}}
}
```

[Seerfar 官方接口文档](http://doc.seerfar.cn/api-docs.html?lang=en-US#wb-product-detail-search)
