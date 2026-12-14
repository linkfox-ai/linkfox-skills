---
name: linkfox-wb-shopify-data
display_name: LinkFox Shopify选品数据
display_name_en: LinkFox Shopify Product Selection Data
description: 面向独立站卖家的 Shopify 商品与店铺选品和市场研究能力。
description_zh: 面向独立站卖家的 Shopify 商品与店铺选品和市场研究能力。当用户需要按关键词、URL、价格、周销量、上架时间、广告、竞争度、货源、发货国家，或按店名、域名、国家、店铺年限、产品数、广告数、月访问量、月订单量和社媒指标筛选 Shopify 市场数据时触发；返回可审计的商品/店铺列表、指标和链接。仅覆盖 Shopify 市场数据查询，不执行店铺后台管理、刊登编辑、订单库存、广告投放或跨平台结论；完整参数见 references/。
description_en: Shopify product and store selection and market research for independent-site sellers, covering product and store filters, public metrics, and links without backend management.
icon: icons/logo.png
version: 2.1.3
author: Linkfox
---

# LinkFox Shopify选品数据

通过 WorkBuddy 的 `LinkFox` 查询 Shopify 商品或店铺市场数据。查询前检查会话中已挂载 `LinkFox.proxy_call`。连接器不可用时，按 `references/onboarding.md` 处理用户提供的导出，或在任务允许时用网页工具核验公开来源。

## 能力边界

- 商品查询：按关键词或 URL、价格、周销量、上架日期、Facebook 广告、竞争度、货源、下架状态、发货国家和排序筛选商品。
- 店铺查询：按名称或域名、国家、创建年限、产品数、广告数、月访问量、月订单量和排序筛选店铺。
- 返回当前可用的市场快照，不提供 Shopify 后台管理、刊登、订单、库存、广告投放、历史趋势或经营结果保证。
- 商品与店铺是不同粒度；从商品转向店铺研究属于第二次收费调用，需由用户决定。

## 工具选择指南

比较价格、周销量和商品竞争度时查商品数据。评估店铺规模与流量时查店铺数据。

按某类在售商品和发货地找店时，先用商品查询的 `searchKey`、`country`、`showDeleted: 0` 筛选，核对返回的 `products[].country`（商品发货国），按 `products[].storeLink` 或 `products[].storeId` 汇总同店商品，保留对应商品链接。默认 `sortBy: 14` 按商品周销量降序，不能据此断定店铺周销量或排名。店铺查询的 `country` 表示店铺国家，不能用于判定商品发货地。一页 20 件商品可能来自同一家店，按去重后实际店数交付。

## 业务需求路由速查

| 子能力 | 业务能力 | reference | 原 endpoint | 精确 `toolName` | 本地辅助脚本 |
|---|---|---|---|---|---|
| `linkfox-shopify-product-query` | Shopify 商品查询 | `references/linkfox-shopify-product-query.md` | `/ehunt/shopify/productQuery` | `ehunt/shopify/productQuery` | 无 |
| `linkfox-shopify-store-query` | Shopify 店铺查询 | `references/linkfox-shopify-store-query.md` | `/ehunt/shopify/storeQuery` | `ehunt/shopify/storeQuery` | 无 |

只允许以上两个精确且区分大小写的 `toolName`。商品级需求使用商品查询，店铺级需求使用店铺查询，不用另一类结果补猜。

## MCP 调用方式

业务调用使用 `LinkFox.proxy_call`。

- MCP Server：`LinkFox`
- LinkFox 业务查询工具：`proxy_call`
- `toolName` 使用上文路由表中的精确值，区分大小写。
- 调用 LinkFox `proxy_call` 时，外层 `requestMode` 固定为 `skill`，与 `toolName`、`arguments` 同级。
- 原业务请求对象直接放入 `arguments`，不得增加 `body`、`params`、`data` 或嵌套 `arguments`。
- WorkBuddy 自动注入授权信息；调用参数中不得添加认证字段或凭据。
- 禁止 curl、`urllib`、`requests`、`httpx` 或其他方式直连工具网关；MCP 缺失时禁止以 HTTP 绕过连接器。说明 LinkFox 实际调用次数和积分均为 0，按 `references/onboarding.md` 交付来源可追溯的研究结果或恢复步骤。
- 收费调用失败、空结果或不理想时不得自动重试、改词、换 URL、放宽条件或翻页。同一任务内相同 `toolName + arguments` 不得重复调用；当用户明确授权只读查询“无需人工确认 / 一轮直出”时，按既定范围直接执行只读查询（对超出能力边界的改价、查单、查库存等后台写操作仍直接说明不支持，不反复追问确认）。

## 使用示例

```json
{
  "toolName": "ehunt/shopify/productQuery",
  "requestMode": "skill",
  "arguments": {
    "searchKey": "phone case",
    "country": "US",
    "sortBy": 14,
    "page": 1,
    "pageSize": 20
  }
}
```

## 响应处理

1. 检查 MCP 连接、工具可用性、schema 错误和 `isError`。
2. 代理成功后读取 text 或 structured content；text 是 JSON 字符串时只解析一次。
3. 再检查下游 `errcode`、`errorCode`、`code`、`errmsg` 或消息字段。
4. 最后按对应 reference 读取商品或店铺列表，不把 MCP 外层对象当作业务响应。
5. 错误后不得猜测另一个 `toolName`，不得循环解析字符串化 JSON。

## 展示规则

- 两类查询的 `page` 从 1 开始，`pageSize` 默认 20、最大 100；范围条件只填一侧时由上游解释为开放区间。
- 商品 `sortBy` 默认 14；未知编码不得猜测。店铺排序枚举与方向见对应 reference。
- 展示查询范围、本页条数、总数、当前页和消耗；商品价格以 USD 口径展示，格式化指标按返回值保留。
- 区分估算、格式化值与明确数值；缺失字段标记 N/A，不推导销量保证、利润或经营结论。
- 新 MCP 链路不提供旧脚本的本地缓存、响应落盘或 stdout 摘要；追溯时保留本次参数、查询时间和原始 MCP 结果。

## 解决认证和积分问题

商品与店铺查询的动态计费均为“本页返回数 × 1.8 积分”，实际以响应和当前计费规则为准。翻页、增大页数或第二次联查前说明额外消耗，由用户决定。

MCP、授权、计费和权限异常按 `references/onboarding.md` 分层处理。Feedback 是独立端点，规则见业务 references；不得与业务 MCP 混用或阻断当前结果。

## 积分消耗说明

> 用户会因积分消耗而支付费用。请充分评估：当需要高频调用本技能，或用户对积分消耗量预期不足时，务必提醒用户，由用户决定是否继续。
