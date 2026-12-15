# Wildberries 商品变体明细查询接口参考

## 接口：商品变体明细查询

### 调用规范

- 请求方式、认证和请求头见[公共规则](../api.md#公共规则)。
- **请求地址** `${LINKFOX_TOOL_GATEWAY}/seerfar/wb/productVariationsSearch`
- **对应上游** `POST /open-api/product/detail/variations/search/wb`
- 按主商品 SKU 分页取变体明细，可指定结果语言和排序。

### 请求参数

| 字段 | 类型 | 必填 | 含义、取值与限制 |
|---|---|---|---|
| `sku` | `integer` | 是 | 目标商品 SKU，须为正的 64 位整数 |
| `page` | `object` | 是 | 分页参数 |
| `page.pageNumber` | `integer` | 是 | 页码，从 1 开始 |
| `page.pageSize` | `integer` | 是 | 每页条数，传正整数 |
| `page.isExpand` | `boolean` | 否 | 是否按变体特征值扩展排序；为 true 时 orders.field 应传变体特征的 sourceName |
| `page.orders` | `array` | 否 | 可省略排序。传入时，每个排序项都要同时填写 `field` 和 `direction` |
| `page.orders.field` | `string` | 否 | 排序字段；普通排序支持 price、upTime、sales、revenue、reviewCount、reviewRating，扩展排序传特征 sourceName |
| `page.orders.direction` | `string` | 否 | 排序方向：DESC 倒序，ASC 正序。可选值 `DESC`、`ASC` |
| `clientLanguage` | `string` | 否 | 返回数据语言：zh-CN 中文、ru-RU 俄文、en-US 英文；不传时默认为 zh-CN。可选值 `zh-CN`、`ru-RU`、`en-US` |

#### 脚本选项与运行约定

[`seerfar_wb_product_variations_search.py`](../../scripts/seerfar_wb_product_variations_search.py) 接收上表所列的 JSON 对象。可选参数、缓存和文件保存方式见[执行方式](../../SKILL.md#执行方式)。

### 响应结构

从 `data.records` 读取本页变体，展示各自的 SKU、特征和销售表现。分页信息取 `data.total` 和 `data.current`。

| 字段 | 类型 | 含义 |
|---|---|---|
| `data.records` | `array` | 当前页变体记录 |
| `data.total` | `integer` | 记录总数 |
| `data.size` | `integer` | 每页条数 |
| `data.current` | `integer` | 当前页码 |
| `data.currentSize` | `integer` | 当前页记录数（已弃用） |
| `data.totalPages` | `integer` | 总页数 |
| `data.orders` | `array` | 排序规则（已弃用） |
| `data.timeInterval` | `object` | 时间范围（已弃用） |
| `data.records.characteristics` | `array` | 变体特征列表 |
| `data.records.characteristics.sourceName` | `string` | 原始特征名称 |
| `data.records.characteristics.name` | `string` | 按当前语言展示的特征名称 |
| `data.records.characteristics.value` | `string` | 当前变体的特征值 |
| `data.records.sku` | `integer` | 变体商品 SKU |
| `data.records.price` | `number` | 价格，单位卢布 |
| `data.records.upTime` | `integer` | 上架时间（毫秒时间戳） |
| `data.records.title` | `string` | 商品标题 |
| `data.records.productUrl` | `string` | 商品详情 URL |
| `data.records.brandId` | `integer` | 品牌 ID |
| `data.records.brandName` | `string` | 品牌名称 |
| `data.records.imageUrl` | `string` | 商品图片 URL |
| `data.records.sellerId` | `integer` | 卖家 ID |
| `data.records.sellerName` | `string` | 卖家名称 |
| `data.records.sales` | `integer` | 销量 |
| `data.records.revenue` | `number` | 销售额 |
| `data.records.reviewCount` | `integer` | 评价数 |
| `data.records.reviewRating` | `number` | 评价星级 |
| `data.records.categoryInfo` | `object` | 类目信息 |
| `data.records.categoryInfo.category` | `object` | 当前类目信息 |
| `data.records.categoryInfo.category.id` | `string` | 类目 ID |
| `data.records.categoryInfo.category.enTitle` | `string` | 类目英文名称 |
| `data.records.categoryInfo.category.title` | `string` | 类目俄文名称 |
| `data.records.categoryInfo.category.cnTitle` | `string` | 类目中文名称 |
| `data.records.categoryInfo.category.pid` | `string` | 父类目 ID |
| `data.records.categoryInfo.category.level` | `integer` | 类目层级 |
| `data.records.categoryInfo.category.disabled` | `boolean` | 类目禁用标记 |
| `data.records.categoryInfo.category.crossBorderSellable` | `boolean` | 是否支持跨境销售 |
| `data.records.categoryInfo.category.children` | `array` | 子类目列表 |
| `data.records.categoryInfo.fullCategoryId` | `array` | 完整类目 ID 路径 |
| `data.records.categoryInfo.titlePath` | `string` | 完整俄文类目路径 |
| `data.records.categoryInfo.cnTitlePath` | `string` | 完整中文类目路径 |
| `data.records.categoryInfo.enTitlePath` | `string` | 完整英文类目路径 |

### 响应码规则

#### 基础规则

见[响应码基本规则](../api.md#响应码基本规则)。

#### 业务规则

若 `data.records` 为空，只说明当前页没有变体记录。判断是否还有其他页时查看分页字段。

### curl 示例

```bash
curl -X POST --max-time 150 "${LINKFOX_TOOL_GATEWAY:-https://tool-gateway.linkfox.com}/seerfar/wb/productVariationsSearch" \
  -H 'REQUEST_MODE: skill' \
  -H 'Accept: application/json' \
  -H 'Content-Type: application/json' \
  -H 'User-Agent: LinkFox-Skill/2.0' \
  -H "Authorization: ${LINKFOX_AGENT_API_KEY:-$LINKFOXAGENT_API_KEY}" \
  -H "SESSION_ID${SESSION_ID:+: }${SESSION_ID:-;}" \
  -H "MESSAGE_ID${MESSAGE_ID:+: }${MESSAGE_ID:-;}" \
  -H "MODE_ID${MODE_ID:+: }${MODE_ID:-;}" \
  -H "APP_NAME${APP_NAME:+: }${APP_NAME:-;}" \
  -d '{"sku":228911894,"page":{"pageNumber":1,"pageSize":1,"isExpand":false,"orders":[{"field":"revenue","direction":"DESC"}]},"clientLanguage":"zh-CN"}'
```

### 响应示例

```json
{
  "code": 200,
  "msg": "SUCCESS",
  "data": {"records": [{"sku": 228911894, "sales": 14252, "revenue": 79596034}]}
}
```

[Seerfar 官方接口文档](http://doc.seerfar.cn/api-docs.html?lang=en-US#wb-product-variations-search)
