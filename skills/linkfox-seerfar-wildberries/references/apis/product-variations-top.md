# Wildberries 畅销变体特征排名接口参考

## 接口：畅销变体特征排名

### 调用规范

- 请求方式、认证和请求头见[公共规则](../api.md#公共规则)。
- **请求地址** `${LINKFOX_TOOL_GATEWAY}/seerfar/wb/productVariationsTop`
- **对应上游** `POST /open-api/product/detail/variations/top/wb`
- `characteristic` 填该商品已有的特征原文。`revenues` 与 `sales` 分别按销售额和销量列出前十特征值。

### 请求参数

| 字段 | 类型 | 必填 | 含义、取值与限制 |
|---|---|---|---|
| `sku` | `integer` | 是 | 目标商品 SKU，须为正的 64 位整数 |
| `characteristic` | `string` | 是 | 非空的原始特征名称，传入变体特征接口返回的 `sourceName` |
| `clientLanguage` | `string` | 否 | 返回数据语言：zh-CN 中文、ru-RU 俄文、en-US 英文；不传时默认为 zh-CN。可选值 `zh-CN`、`ru-RU`、`en-US` |

#### 脚本选项与运行约定

[`seerfar_wb_product_variations_top.py`](../../scripts/seerfar_wb_product_variations_top.py) 接收上表所列的 JSON 对象。可选参数、缓存和文件保存方式见[执行方式](../../SKILL.md#执行方式)。

### 响应结构

`data.revenues` 与 `data.sales` 属于不同排名。分别保留特征值和对应指标，注明所用特征原文。

| 字段 | 类型 | 含义 |
|---|---|---|
| `data.revenues` | `array` | 按销售额排序的前 10 个特征值 |
| `data.revenues.name` | `string` | 特征值 |
| `data.revenues.quantity` | `number` | 销售额 |
| `data.sales` | `array` | 按销量排序的前 10 个特征值 |
| `data.sales.name` | `string` | 特征值 |
| `data.sales.quantity` | `integer` | 销量 |

### 响应码规则

#### 基础规则

见[响应码基本规则](../api.md#响应码基本规则)。

#### 业务规则

若某一排名列表为空，只展示另一列表中实际返回的特征值，并注明缺失的排名维度。

### curl 示例

```bash
curl -X POST --max-time 150 "${LINKFOX_TOOL_GATEWAY:-https://tool-gateway.linkfox.com}/seerfar/wb/productVariationsTop" \
  -H 'REQUEST_MODE: skill' \
  -H 'Accept: application/json' \
  -H 'Content-Type: application/json' \
  -H 'User-Agent: LinkFox-Skill/2.0' \
  -H "Authorization: ${LINKFOX_AGENT_API_KEY:-$LINKFOXAGENT_API_KEY}" \
  -H "SESSION_ID${SESSION_ID:+: }${SESSION_ID:-;}" \
  -H "MESSAGE_ID${MESSAGE_ID:+: }${MESSAGE_ID:-;}" \
  -H "MODE_ID${MODE_ID:+: }${MODE_ID:-;}" \
  -H "APP_NAME${APP_NAME:+: }${APP_NAME:-;}" \
  --data-binary @- <<'JSON'
{"sku":228911894,"characteristic":"Цвет","clientLanguage":"zh-CN"}
JSON
```

### 响应示例

```json
{
  "code": 200,
  "msg": "SUCCESS",
  "data": {"revenues": [{"name": "Черный", "quantity": 652000}, {"name": "Белый", "quantity": 418000}], "sales": [{"name": "Черный", "quantity": 211}, {"name": "Белый", "quantity": 126}]}
}
```

[Seerfar 官方接口文档](http://doc.seerfar.cn/api-docs.html?lang=en-US#wb-product-variations-top)
