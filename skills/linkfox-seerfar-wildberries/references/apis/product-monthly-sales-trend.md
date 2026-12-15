# Wildberries 商品月度销量趋势接口参考

## 接口：商品月度销量趋势

### 调用规范

- 请求方式、认证和请求头见[公共规则](../api.md#公共规则)。
- **请求地址** `${LINKFOX_TOOL_GATEWAY}/seerfar/wb/productMonthlySalesTrend`
- **对应上游** `POST /open-api/product/monthlySalesTrend/wb`
- 按数字 SKU 查逐月销量和销售额。区分缺失值和零值。

### 请求参数

| 字段 | 类型 | 必填 | 含义、取值与限制 |
|---|---|---|---|
| `sku` | `integer` | 是 | 商品 SKU（64 位整数），必填且大于 0 |

#### 脚本选项与运行约定

[`seerfar_wb_product_monthly_sales_trend.py`](../../scripts/seerfar_wb_product_monthly_sales_trend.py) 接收上表所列的 JSON 对象。可选参数、缓存和文件保存方式见[执行方式](../../SKILL.md#执行方式)。

### 响应结构

按 `data[].date` 展示月份、销量 `sale` 和销售额 `revenue`。`null` 表示暂无数据，返回 `0` 时保留 `0`。

| 字段 | 类型 | 含义 |
|---|---|---|
| `data` | `array 或 null` | 月度销量趋势记录数组 |
| `data.date` | `string` | 月份，格式 yyyy-MM |
| `data.sale` | `integer 或 null` | 月销量（64 位整数）；null 表示暂无数据，字段仍保留 |
| `data.revenue` | `number 或 null` | 月销售额；null 表示暂无数据，字段仍保留 |

### 响应码规则

#### 基础规则

见[响应码基本规则](../api.md#响应码基本规则)。

#### 业务规则

| 上游 HTTP | 业务码 | 含义 |
|---|---|---|
| 400 | `400` | 参数错误。`sku` 必填且大于 0 |
| 403 | `8000` | Seerfar 服务额度已用尽，请联系数据服务方处理 |
| 200 | `5001` | 商品不存在。告知用户本次查询仍会消耗算力，不自动重试 |

网关返回 `errcode=30001` 时，需结合 `errmsg` 判断原因，不能仅凭该码认定商品不存在。即使各月数据均为空，本次月销量查询仍会消耗算力，请勿自动重试。

### curl 示例

```bash
curl -X POST --max-time 150 "${LINKFOX_TOOL_GATEWAY:-https://tool-gateway.linkfox.com}/seerfar/wb/productMonthlySalesTrend" \
  -H 'REQUEST_MODE: skill' \
  -H 'Accept: application/json' \
  -H 'Content-Type: application/json' \
  -H 'User-Agent: LinkFox-Skill/2.0' \
  -H "Authorization: ${LINKFOX_AGENT_API_KEY:-$LINKFOXAGENT_API_KEY}" \
  -H "SESSION_ID${SESSION_ID:+: }${SESSION_ID:-;}" \
  -H "MESSAGE_ID${MESSAGE_ID:+: }${MESSAGE_ID:-;}" \
  -H "MODE_ID${MODE_ID:+: }${MODE_ID:-;}" \
  -H "APP_NAME${APP_NAME:+: }${APP_NAME:-;}" \
  -d '{"sku":23651254}'
```

### 响应示例

```json
{
  "code": 200,
  "msg": "SUCCESS",
  "data": [{"date": "2026-09", "sale": 12, "revenue": 1234.56}, {"date": "2026-08", "sale": null, "revenue": null}]
}
```

[Seerfar 官方接口文档](http://doc.seerfar.cn/api-docs.html?lang=en-US#wb-product-monthly-sales-trend)
