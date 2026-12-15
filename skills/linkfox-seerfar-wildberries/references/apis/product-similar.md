# Wildberries 相似商品查询接口参考

## 接口：相似商品查询

### 调用规范

- 请求方式、认证和请求头见[公共规则](../api.md#公共规则)。
- **请求地址** `${LINKFOX_TOOL_GATEWAY}/seerfar/wb/productSimilar`
- **对应上游** `POST /open-api/product/detail/similar/wb`
- 按数字型主商品 SKU 返回相似商品数组，保留每条记录的 SKU。

### 请求参数

| 字段 | 类型 | 必填 | 含义、取值与限制 |
|---|---|---|---|
| `sku` | `integer` | 是 | 目标商品 SKU，须为正的 64 位整数 |

#### 脚本选项与运行约定

[`seerfar_wb_product_similar.py`](../../scripts/seerfar_wb_product_similar.py) 接收上表所列的 JSON 对象。可选参数、缓存和文件保存方式见[执行方式](../../SKILL.md#执行方式)。

### 响应结构

`data` 是商品数组。将参照 SKU 与结果 SKU 分列，只报告返回的相似商品。

| 字段 | 类型 | 含义 |
|---|---|---|
| `data` | `array` | 相似商品列表，最多返回 21 条（包含目标商品） |
| `data.sku` | `integer` | 商品 SKU |
| `data.sales` | `integer` | 近 30 天销量 |
| `data.revenue` | `number` | 近 30 天销售额 |
| `data.stock` | `integer` | 库存 |
| `data.title` | `string` | 商品标题 |
| `data.brandId` | `integer` | 品牌 ID |
| `data.brandName` | `string` | 品牌名称 |
| `data.imageUrl` | `string` | 商品图片 URL |
| `data.sellerId` | `integer` | 卖家 ID |
| `data.sellerName` | `string` | 卖家名称 |
| `data.fulfillment` | `array` | 配送方式 |
| `data.questionsAndAnswers` | `integer` | 问答数 |
| `data.upTime` | `integer` | 上架时间（毫秒时间戳） |
| `data.upDays` | `integer` | 上架天数 |
| `data.upMonths` | `integer` | 上架月数 |
| `data.price` | `number` | 最新价格，单位卢布 |
| `data.grossMargin` | `number` | 毛利率 |
| `data.reviewCount` | `integer` | 评价数 |
| `data.reviewRating` | `number` | 评价星级 |
| `data.categoryInfo` | `object` | 类目信息 |
| `data.categoryInfo.category` | `object` | 当前类目信息 |
| `data.categoryInfo.category.id` | `string` | 类目 ID |
| `data.categoryInfo.category.enTitle` | `string` | 类目英文名称 |
| `data.categoryInfo.category.title` | `string` | 类目俄文名称 |
| `data.categoryInfo.category.cnTitle` | `string` | 类目中文名称 |
| `data.categoryInfo.category.pid` | `string` | 父类目 ID |
| `data.categoryInfo.category.level` | `integer` | 类目层级 |
| `data.categoryInfo.category.disabled` | `boolean` | 类目禁用标记 |
| `data.categoryInfo.category.crossBorderSellable` | `boolean` | 是否支持跨境销售 |
| `data.categoryInfo.category.children` | `array` | 子类目列表 |
| `data.categoryInfo.fullCategoryId` | `array` | 完整类目 ID 路径 |
| `data.categoryInfo.titlePath` | `string` | 完整俄文类目路径 |
| `data.categoryInfo.cnTitlePath` | `string` | 完整中文类目路径 |
| `data.categoryInfo.enTitlePath` | `string` | 完整英文类目路径 |
| `data.volume` | `number` | 体积，单位 L |
| `data.variants` | `integer` | 变体数 |
| `data.sellerType` | `integer` | 卖家类型：0 本土，1 跨境 |

### 响应码规则

#### 基础规则

见[响应码基本规则](../api.md#响应码基本规则)。

#### 业务规则

结果可能包含目标 SKU。剔除目标 SKU 后若没有其他条目，说明本次未找到可比较的商品。

### curl 示例

```bash
curl -X POST --max-time 150 "${LINKFOX_TOOL_GATEWAY:-https://tool-gateway.linkfox.com}/seerfar/wb/productSimilar" \
  -H 'REQUEST_MODE: skill' \
  -H 'Accept: application/json' \
  -H 'Content-Type: application/json' \
  -H 'User-Agent: LinkFox-Skill/2.0' \
  -H "Authorization: ${LINKFOX_AGENT_API_KEY:-$LINKFOXAGENT_API_KEY}" \
  -H "SESSION_ID${SESSION_ID:+: }${SESSION_ID:-;}" \
  -H "MESSAGE_ID${MESSAGE_ID:+: }${MESSAGE_ID:-;}" \
  -H "MODE_ID${MODE_ID:+: }${MODE_ID:-;}" \
  -H "APP_NAME${APP_NAME:+: }${APP_NAME:-;}" \
  -d '{"sku":228911894}'
```

### 响应示例

```json
{
  "code": 200,
  "msg": "SUCCESS",
  "data": [{"sku": 228911894, "sales": 14252, "revenue": 79596034}]
}
```

[Seerfar 官方接口文档](http://doc.seerfar.cn/api-docs.html?lang=en-US#wb-product-similar)
