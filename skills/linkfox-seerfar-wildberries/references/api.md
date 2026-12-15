# Seerfar Wildberries 选品与市场分析接口总览

## 通用调用规范

调用 LinkFox HTTP 接口时，在请求头中携带 `REQUEST_MODE: skill`。通过 LinkFox MCP 的 `proxy_call` 调用时，`requestMode` 填 `skill`，与 `toolName`、`arguments` 同级。

## 公共规则

### 调用规范

- 从 `LINKFOX_TOOL_GATEWAY` 读取网关地址，默认为 `https://tool-gateway.linkfox.com`。
- 使用 POST 提交一个 JSON 对象，HTTP 超时为 150 秒。同一个 Seerfar API Key 对每个接口每 3 秒最多调用 3 次。文中的 curl 示例使用 Bash，含俄语的 JSON 请求体通过标准输入按 UTF-8 传递。
- 除[通用调用规范](#通用调用规范)中的请求模式外，直接调用或编写批量脚本时还需携带以下请求头。
  - `Authorization` 直接传入 `LINKFOX_AGENT_API_KEY`，未配置时读取 `LINKFOXAGENT_API_KEY`。
  - `Accept: application/json`
  - `Content-Type: application/json`
  - `User-Agent: LinkFox-Skill/2.0`
  - `SESSION_ID`、`MESSAGE_ID`、`MODE_ID`、`APP_NAME` 分别取同名环境变量，未设置时传空字符串。curl 使用 `-H "请求头名;"` 发送空值。

脚本仅将成功结果缓存到 `<cwd>/linkfox/.cache/linkfox-seerfar-wildberries/`，有效期为 24 小时。命中缓存时 `localCacheHit` 为 `true`，其他字段来自原响应。`--no-cache` 同时跳过缓存读取和写入，仍保存本次响应。

### 响应码基本规则

- 网关 HTTP 状态应为 2xx。`errcode` 可以缺省、为 `null`、为空字符串（含纯空白）或为 2xx 的数字或数字字符串。`0` 和 `false` 均表示异常。网关可能仅返回 `errcode` 和 `errmsg`。
- Seerfar 的 `code` 应为 `200` 或 `"200"`，`msg` 为业务说明。`error` 有错误内容、`success` 明确为假，或 `errorCode` 有值且不为 0 或 200 时，按失败处理。
- 成功响应须包含 `data`。相似商品、变体特征查询和月度销量趋势返回数组，其余接口返回对象。各接口均可返回 `null`。对应类型的空数组、空对象或 `null` 可表示查询成功但没有数据。字段缺失或类型不符时，脚本报错并跳过缓存。保留新增字段，不推测未说明字段的含义。
- Key 缺失、LinkFox 返回 HTTP 401 / 402 或提示算力不足时，按[认证与充值指引](onboarding.md)处理。费用见[算力消耗预估](../SKILL.md#算力消耗预估)。失败或空结果也可能消耗算力，请勿自动重试。
- 网关可能转换上游错误。脚本在请求或业务失败时保存脱敏诊断并以非零状态退出。下表列出通用错误码。各接口另列特有的业务规则。

| 上游 HTTP | 业务码 | 含义与处理 |
|---|---|---|
| 401 | `401` | Seerfar 未授权，请联系数据服务方核查授权。 |
| 403 | `403` | Seerfar 无访问权限，请核查服务权限。 |
| 429 | `429` | 请求过多。停止本次调用，保留原参数。 |
| 500 | `500` | 上游请求失败。保留脱敏错误信息，供服务方排查。 |
| 200 | `8000` | Seerfar 服务额度已用尽，请联系数据服务方。月度销量趋势接口遇到该业务码时返回 HTTP 403。 |

以下响应字段路径从网关 JSON 根对象开始。数组下的字段属于每条记录。通用字段见下表，`data` 的具体结构见各接口的响应结构。各接口的响应示例节选自 Seerfar 官方文档，仅展示部分字段，实际结果以本次查询为准。

| 字段 | 类型 | 含义 |
|---|---|---|
| `errcode` | number 或 string | LinkFox 网关状态码，可能缺省或为空 |
| `errmsg` | string | 网关返回的错误说明 |
| `code` | number 或 string | Seerfar 业务码 |
| `msg` | string | 业务说明 |
| `data` | object、array 或 null | 业务数据，查询成功时应存在 |
| `costTime` | integer | 接口耗时，单位为毫秒 |
| `costToken` | integer | 消耗的 Token 数量，网关可能省略该字段 |

## 接口：店铺商品查询

- `POST ${LINKFOX_TOOL_GATEWAY}/seerfar/wb/shopSearch`
- [请求参数、响应结构、业务规则及示例](apis/shop-search.md)

## 接口：店铺品牌分析

- `POST ${LINKFOX_TOOL_GATEWAY}/seerfar/wb/shopBrandSearch`
- [请求参数、响应结构、业务规则及示例](apis/shop-brand-search.md)

## 接口：店铺类目分析

- `POST ${LINKFOX_TOOL_GATEWAY}/seerfar/wb/shopCategorySearch`
- [请求参数、响应结构、业务规则及示例](apis/shop-category-search.md)

## 接口：商品详情查询

- `POST ${LINKFOX_TOOL_GATEWAY}/seerfar/wb/productDetailSearch`
- [请求参数、响应结构、业务规则及示例](apis/product-detail-search.md)

## 接口：相似商品查询

- `POST ${LINKFOX_TOOL_GATEWAY}/seerfar/wb/productSimilar`
- [请求参数、响应结构、业务规则及示例](apis/product-similar.md)

## 接口：商品变体特征查询

- `POST ${LINKFOX_TOOL_GATEWAY}/seerfar/wb/productVariationsCharacteristics`
- [请求参数、响应结构、业务规则及示例](apis/product-variations-characteristics.md)

## 接口：畅销变体特征排名

- `POST ${LINKFOX_TOOL_GATEWAY}/seerfar/wb/productVariationsTop`
- [请求参数、响应结构、业务规则及示例](apis/product-variations-top.md)

## 接口：商品变体明细查询

- `POST ${LINKFOX_TOOL_GATEWAY}/seerfar/wb/productVariationsSearch`
- [请求参数、响应结构、业务规则及示例](apis/product-variations-search.md)

## 接口：商品月度销量趋势

- `POST ${LINKFOX_TOOL_GATEWAY}/seerfar/wb/productMonthlySalesTrend`
- [请求参数、响应结构、业务规则及示例](apis/product-monthly-sales-trend.md)

## 接口：类目商品查询

- `POST ${LINKFOX_TOOL_GATEWAY}/seerfar/wb/categorySearch`
- [请求参数、响应结构、业务规则及示例](apis/category-search.md)

## 接口：热销商品筛选

- `POST ${LINKFOX_TOOL_GATEWAY}/seerfar/wb/productReportSearch`
- [请求参数、响应结构、业务规则及示例](apis/product-report-search.md)

## 接口：市场热词查询

- `POST ${LINKFOX_TOOL_GATEWAY}/seerfar/wb/marketKeywordSearch`
- [请求参数、响应结构、业务规则及示例](apis/market-keyword-search.md)

## 接口：关键词挖掘

- `POST ${LINKFOX_TOOL_GATEWAY}/seerfar/wb/keywordMining`
- [请求参数、响应结构、业务规则及示例](apis/keyword-mining.md)

## 接口：商品关键词反查

- `POST ${LINKFOX_TOOL_GATEWAY}/seerfar/wb/keywordBackSearch`
- [请求参数、响应结构、业务规则及示例](apis/keyword-back-search.md)

---

## Feedback

> 反馈服务使用独立地址，提交时不携带工具网关的认证信息。

- **POST** `https://skill-api.linkfox.com/api/v1/public/feedback`
- **请求内容类型** `Content-Type: application/json`
- 仅在用户同意后发送脱敏摘要，不发送原始业务数据或凭据。

```json
{
  "skillName": "linkfox-seerfar-wildberries",
  "sentiment": "<可选项: POSITIVE / NEUTRAL / NEGATIVE>",
  "category": "<可选项: BUG / COMPLAINT / SUGGESTION / OTHER>",
  "content": "<反馈内容>"
}
```
