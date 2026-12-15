# Wildberries 商品变体特征查询接口参考

## 接口：商品变体特征查询

### 调用规范

- 请求方式、认证和请求头见[公共规则](../api.md#公共规则)。
- **请求地址** `${LINKFOX_TOOL_GATEWAY}/seerfar/wb/productVariationsCharacteristics`
- **对应上游** `POST /open-api/product/detail/variations/characteristics/wb`
- 按数字 SKU 获取可用的变体特征名称。后续按特征查 Top 时沿用返回的原文。

### 请求参数

| 字段 | 类型 | 必填 | 含义、取值与限制 |
|---|---|---|---|
| `sku` | `integer` | 是 | 目标商品 SKU，须为正的 64 位整数 |
| `clientLanguage` | `string` | 否 | 返回数据语言：zh-CN 中文、ru-RU 俄文、en-US 英文；不传时默认为 zh-CN。可选值 `zh-CN`、`ru-RU`、`en-US` |

#### 脚本选项与运行约定

[`seerfar_wb_product_variations_characteristics.py`](../../scripts/seerfar_wb_product_variations_characteristics.py) 接收上表所列的 JSON 对象。可选参数、缓存和文件保存方式见[执行方式](../../SKILL.md#执行方式)。

### 响应结构

`data` 是特征数组。分别展示 `sourceName` 和 `name`，按特征查排名时保留接口返回的特征原文。

| 字段 | 类型 | 含义 |
|---|---|---|
| `data` | `array` | 可用于变体筛选的特征列表 |
| `data.sourceName` | `string` | 原始特征名称；调用 Top 变体接口时传此值 |
| `data.name` | `string` | 按当前语言展示的特征名称 |

### 响应码规则

#### 基础规则

见[响应码基本规则](../api.md#响应码基本规则)。

#### 业务规则

没有返回可用的 `sourceName` 时，停止后续排名查询，避免用译名猜测特征值。

### curl 示例

```bash
curl -X POST --max-time 150 "${LINKFOX_TOOL_GATEWAY:-https://tool-gateway.linkfox.com}/seerfar/wb/productVariationsCharacteristics" \
  -H 'REQUEST_MODE: skill' \
  -H 'Accept: application/json' \
  -H 'Content-Type: application/json' \
  -H 'User-Agent: LinkFox-Skill/2.0' \
  -H "Authorization: ${LINKFOX_AGENT_API_KEY:-$LINKFOXAGENT_API_KEY}" \
  -H "SESSION_ID${SESSION_ID:+: }${SESSION_ID:-;}" \
  -H "MESSAGE_ID${MESSAGE_ID:+: }${MESSAGE_ID:-;}" \
  -H "MODE_ID${MODE_ID:+: }${MODE_ID:-;}" \
  -H "APP_NAME${APP_NAME:+: }${APP_NAME:-;}" \
  -d '{"sku":228911894,"clientLanguage":"zh-CN"}'
```

### 响应示例

```json
{
  "code": 200,
  "msg": "SUCCESS",
  "data": [{"sourceName": "Цвет", "name": "颜色"}]
}
```

[Seerfar 官方接口文档](http://doc.seerfar.cn/api-docs.html?lang=en-US#wb-product-variations-characteristics)
