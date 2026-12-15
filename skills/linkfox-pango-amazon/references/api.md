# Pango 亚马逊数据 接口说明

## 通用调用规范

调用 LinkFox HTTP 接口时，在请求头中携带 `REQUEST_MODE: skill`。

## 公共规则

### 调用规范

- **请求基础地址**：`LINKFOX_TOOL_GATEWAY` 默认 `https://tool-gateway.linkfox.com`
- **请求方式**：POST, HTTP 超时 150s
- **请求头**（直接调用或编写批量脚本时，必须完整携带以下全部请求头；对应环境变量未设置时传空字符串 `""`）
  - `REQUEST_MODE: skill`
  - `Content-Type: application/json`、`Accept: application/json`
  - `X-Request-Id: <本次请求的唯一标识>`（脚本自动生成）
  - `User-Agent: LinkFox-Skill/2.0`
  - `Authorization: <api_key>`（`<api_key>` 从环境变量 `LINKFOX_AGENT_API_KEY` 或 `LINKFOXAGENT_API_KEY` 读取，未配置则按 `SKILL.md` 的 **### 解决认证和算力问题** 处理）
  - `SESSION_ID: <env SESSION_ID>`（从环境变量 `SESSION_ID` 透传，未设置传 `""`）
  - `MESSAGE_ID: <env MESSAGE_ID>`（从环境变量 `MESSAGE_ID` 透传，未设置传 `""`）
  - `MODE_ID: <env MODE_ID>`（从环境变量 `MODE_ID` 透传，未设置传 `""`）
  - `APP_NAME: <env APP_NAME>`（从环境变量 `APP_NAME` 透传，未设置传 `""`）

### 响应码基本规则

- **正常响应**: HTTP 状态码为 `200`–`299`，且响应体的 `errcode` 不存在、为 `null`、为空字符串（含纯空白）或为 `200`–`299`（数字或数字字符串）。
- **未正常响应**: HTTP 状态码不属于 `200`–`299`，或响应体的 `errcode` 为非空且不属于 `200`–`299` 的值；`0` 和 `false` 不视为空。
- **认证或用量错误**: HTTP 状态码为 `401` / `402`，按 onboarding.md 的指引处理
- **其他情况**: 依据响应体的 `errmsg` 判断具体原因

### 脚本结果与计费

业务请求均为只读、同步、单次查询。每个详情或每页榜单消耗 3 算力。脚本在保存的 JSON 中补充实际 `httpStatus` 和可追踪的 `requestId`，并在网关返回 `X-Cost-Token`、`X-Cost-Credit` 时分别记录为 `costToken`、`costCredit`。这些字段用于核对，实际扣款以消费记录为准。退出码 0 表示查询完成，1 表示配置、输入或本地处理失败，2 表示请求失败或返回结果不符合业务约定。

## 接口：商品详情

### 调用规范

- 同[公共规则](#公共规则)，POST `/amazon/pango/productDetail`，同步返回单个商品。不接受批量参数。

### 请求参数

| 字段 | 类型 | 必填 | 说明 |
|---|---|---|---|
| marketplace | string | 是 | 站点代码：US、UK（亦可传 GB）、DE、JP、FR、IT、ES、CA、AU、MX、SA、AE、BR。不传域名。 |
| asin | string | 是 | 单个 10 位字母数字 ASIN，不传普通详情的 `asins`、数组或链接。 |
| zipcode | string | 否 | 配送邮编，最长 80 个字符，保留前导零；省略时由上游选择。 |

#### 脚本选项与运行约定

除内联 JSON 外可用 `--params-file 文件路径` 读取 UTF-8 JSON（兼容 BOM），两者二选一。支持 `--inline`；实时查询始终不读写缓存，`--no-cache` 为兼容选项。每次执行仅请求一次，保存完整响应，失败时以非零状态退出。

### 响应结构

| 顶层字段 | 类型 | 说明 |
|---|---|---|
| code / msg | integer / string | 业务状态和说明，查询完成为 `code=200`。 |
| marketplace / asin | string / string | 规范化站点和请求的 ASIN。 |
| found / upstreamCode | boolean / integer | 找到为 `true / 0`；本站确认无商品为 `false / 9204`。 |
| product | object 或 null | 找到时读取 `product.asin`、`title`、`itemHighlights`、`price`、`star`（评分）、`rating`（评分数）、`parentAsin`、`variantDetails`、`videos`、`aiReviewsSummary` 等，不是普通详情的 `products[]`。可选字段按实际返回展示。 |
| taskId / costToken | string / integer | 如有，任务号仅供追踪，不轮询。费用可能只在网关响应头；正文没有费用字段不代表免费。 |

#### product 商品字段

| 字段 | 类型 | 含义 |
|---|---|---|
| asin / parentAsin | string | 当前 ASIN 和父 ASIN，不能互换。 |
| title / itemHighlights / features | string / string / array | 标题、独立亮点和商品要点。 |
| price / star / rating | string | 价格、星级、评分数。保留币种，不将缺价当 0。 |
| variantDetails / images | array | 变体与图片；变体按实际返回的 asin、name、type 展示。 |
| videos | object[] | 按 section 区分 product 本品、brand 品牌、related 关联；未知分区不归入本品。用 mp4 或 m3u8 展示播放地址，previewMp4 仅是预览。 |
| aiReviewsSummary | object | 页面 AI 摘要，按实际返回的 content 和 items 展示，不是逐条买家评论。 |

### 响应码规则

#### 基础规则

按[响应码基本规则](#响应码基本规则)检查 HTTP 和网关状态，再核对业务状态、站点及商品 ASIN。脚本非零退出时仅用已保存的响应排查，不作为有效商品交付。

#### 业务规则

- `found=false` 且 `upstreamCode=9204` 是已完成的查询，`product` 可为空或缺失，可能计费。仅说明该站点无此商品。
- 上游 `9200` 表示未取得页面内容，不能据此认定商品不存在。页面指向另一 ASIN 时提示用户核对。均不得自行重试、改站点或切换为普通详情。

### 调用示例

```bash
python scripts/amazon_pango_product_detail.py '{"marketplace":"US","asin":"B0BNSF38C9","zipcode":"02108"}'
```

字段来源：[Pangolinfo 商品详情](https://docs.pangolinfo.com/cn-api-reference/amazonApi/product-detail)。上游抓取参数由后端组装。

## 接口：类目畅销榜

### 调用规范

- 同[公共规则](#公共规则)，POST `/amazon/bestSellers`，同步返回一页榜单。与关键词搜索的畅销排序不同，不传 `keyword`、`node`、`sort`、`page` 或补全开关。

### 请求参数

| 字段 | 类型 | 必填 | 说明 |
|---|---|---|---|
| marketplace | string | 按类目必填 | US、UK（亦可传 GB）、DE、JP、FR、IT、ES、CA、AU、MX、SA、AE、BR。按 URL 查询可省略；传入时必须与链接站点一致。 |
| category | string | 与 url 二选一 | 榜单类目标识，例如 `electronics`，最长 256 个字符，须与站点同时提供。不是商品搜索词。 |
| url | string | 与 category 二选一 | 支持站点的 Amazon Best Sellers HTTPS 链接，路径为 `/gp/bestsellers`、`/zgbs` 或 `/类目名/zgbs` 及其子路径；不带片段、账号或非默认端口。 |
| zipcode | string | 否 | 配送邮编，最长 80 个字符，保留前导零；省略时由上游选择。 |

#### 脚本选项与运行约定

除内联 JSON 外可用 `--params-file 文件路径` 读取 UTF-8 JSON（兼容 BOM），两者二选一。支持 `--inline`；实时查询始终不读写缓存，`--no-cache` 为兼容选项。每次执行仅请求一次，保存完整响应，失败时以非零状态退出。

### 响应结构

| 顶层字段 | 类型 | 说明 |
|---|---|---|
| code / msg | integer / string | 业务状态和说明，查询完成为 `code=200`。 |
| marketplace / zipcode | string / string | 规范化站点；如有，邮编为本次查询所用邮编。 |
| products | object[] | 本页原始顺序的商品列表。常见字段为 `rank`、`asin`、`title`、`price`、`star`、`rating`、`image`、`link`。只用实际返回的排名，不按数组位置补造。 |
| nextPage | string 或 null | 可选的同站下一页链接。为空或缺失时停止，不能拼接页码。 |
| taskId / costToken | string / integer | 任务号如有仅供追踪，不轮询。费用可能只在网关响应头；正文没有费用字段不代表免费。 |

#### products[] 商品字段

| 字段 | 类型 | 含义 |
|---|---|---|
| asin / title | string | 商品 ASIN、页面标题。 |
| rank | string 或 number | 原始名次，缺失时留空。 |
| star / rating | string | 星级 / 评分数，后者可能有千分位符。 |
| price | string | 带币种的价格文本，可为空。 |
| image / link | string | 商品图片与商品链接，链接可为相对路径。 |

### 响应码规则

#### 基础规则

按[响应码基本规则](#响应码基本规则)检查 HTTP 和网关状态，业务成功且站点匹配后再读取 `products`。脚本非零退出时仅用已保存的响应排查，不作为有效榜单交付。

#### 业务规则

- `products=[]` 表示本页无记录，仍可能计费；不能推断整个类目无商品。请求失败或缺少列表均不按空榜处理。
- `star` 是星级，`rating` 是评分数。`price` 为空或只有货币符号时显示“价格未提供”，不按零元计算。展示以单个 `/` 开头的商品 `link` 时，用本次站点的 Amazon 域名补全。
- 用户要求继续且 `nextPage` 有值时，将其原样作为下次的 `url`，可保留原邮编，不再传 `category`。续页另计费，不自动翻页、改用搜索或补查商品详情。

### 调用示例

以下两种入口择一调用：

```bash
python scripts/amazon_best_sellers.py '{"marketplace":"US","category":"electronics"}'
python scripts/amazon_best_sellers.py '{"url":"https://www.amazon.com/gp/bestsellers/electronics"}'
```

字段来源：[Pangolinfo 热卖榜](https://docs.pangolinfo.com/cn-api-reference/amazonApi/best-sellers)。

## Feedback

> 该接口与上方工具接口不同，**请勿混用两个基础地址**。

- **POST** `https://skill-api.linkfox.com/api/v1/public/feedback`
- **请求内容类型**：`Content-Type: application/json`

```json
{
  "skillName": "linkfox-pango-amazon",
  "sentiment": "<可选项: POSITIVE / NEUTRAL / NEGATIVE>",
  "category": "<可选项: BUG / COMPLAINT / SUGGESTION / OTHER>",
  "content": "<反馈内容>"
}
```
