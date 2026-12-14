---
name: linkfox-wb-shopee-product-selection
display_name: LinkFox Shopee选品
display_name_en: LinkFox Shopee Product Selection
description: Shopee商品搜索、筛选与单品深查能力，用于发现候选商品、比较市场指标并核验指定listing的当前详情。
description_zh: 面向跨境卖家的 Shopee 商品选品与竞品调研能力：按 11 个站点的关键词、类目、价格、销量、评价、店铺和商品属性筛选候选商品，并对支持站点的单个商品直链读取当前价格、销量、库存、SKU、图片、品牌、店铺与评分等详情。当用户需要 Shopee 选品、爆款发现、价格销量比较、竞品列表或指定商品深查时触发；完整参数与错误处理见 references/。
description_en: Shopee product selection and competitor research across 11 marketplaces, with filtered candidate search and current detail inspection for one supported product URL.
icon: icons/logo.png
version: 2.1.3
author: Linkfox
---

# LinkFox Shopee选品

通过 WorkBuddy 的 `LinkFox` 搜索 Shopee 候选商品或核验一个指定 listing 的当前详情。

在线查询使用已授权的 LinkFox 连接器。连接器未挂载时，先根据[现有资料分析与连接恢复](references/onboarding.md)处理已有证据，并说明可交付的范围。

## 能力边界

- 商品列表：按必填站点、关键词、类目、价格、近 30 天销量、累计销量、销售额、评价、店铺和商品属性筛选、排序与分页。
- 单品详情：用包含 `-i.<shopId>.<itemId>` 的受支持 Shopee HTTPS 直链读取价格、销量、库存、变体、图片、品牌、类目、店铺和评分等当前信息。
- 列表数据依赖友鹰抓取周期；单品详情是请求时的公共页面快照。字段缺失不能跨端点补齐。
- 不提供广告、授权卖家账户、刊登、订单、物流、店铺运营、历史趋势、完整评论或情感分析。

## 工具选择指南

需要在站点内筛选候选时查商品列表，用户给出已有直链时查单品。先说明各自的数据时间与使用范围。

## 业务需求路由速查

| 子能力 | 业务能力 | reference | 原 endpoint | 精确 `toolName` | 本地辅助脚本 |
|---|---|---|---|---|---|
| `linkfox-youying-shopee-get-product-infos` | Shopee 商品列表检索与筛选 | `references/linkfox-youying-shopee-get-product-infos.md` | `/youying/shopee/getProductInfos` | `youying/shopee/getProductInfos` | 无 |
| `linkfox-shopee-product-detail` | Shopee 单品详情 | `references/linkfox-shopee-product-detail.md` | `/shopee/product/detail` | `shopee/product/detail` | 无 |

只允许以上两个精确且区分大小写的 `toolName`。列表发现后若用户要深查，必须取得有效商品直链并由用户确认第二次收费调用（若用户已明确要求一轮直查/免确认且已给出全部有效直链，可直接按有效直链执行）；不得自行拼接链接、编造 `shopId`/`itemId` 或自动联查。

## MCP 调用方式

业务调用使用 `LinkFox.proxy_call`。

- MCP Server：`LinkFox`
- 唯一工具：`proxy_call`
- `toolName` 使用上文路由表中的精确值，区分大小写。
- 调用 LinkFox `proxy_call` 时，外层 `requestMode` 固定为 `skill`，与 `toolName`、`arguments` 同级。
- 原业务请求对象直接放入 `arguments`，不得增加 `body`、`params`、`data` 或嵌套 `arguments`。
- WorkBuddy 自动注入授权信息；调用参数中不得添加认证字段或凭据。
- 禁止 curl、`urllib`、`requests`、`httpx` 或其他方式直连工具网关；MCP 缺失时禁止静默 HTTP fallback。[连接器不可用时](references/onboarding.md)可先分析真实商品清单或原始商品页。
- 收费调用失败、空结果或不理想时不得自动重试、换词、换站、放宽条件或翻页。同一任务内相同 `toolName + arguments` 不得重复调用。

## 使用示例

按站点筛选商品：

```json
{
  "toolName": "youying/shopee/getProductInfos",
  "requestMode": "skill",
  "arguments": {
    "station": "malaysia",
    "keyword": "Storage Box",
    "soldMin": 100,
    "orderBy": "sold",
    "orderByType": "DESC",
    "page": 1,
    "pageSize": 50
  }
}
```

## 响应处理

1. 检查 MCP 连接、工具可用性、schema 错误和 `isError`。
2. 代理成功后读取 text 或 structured content；text 是 JSON 字符串时只解析一次。
3. 再检查下游 `errcode`、`errorCode`、`errmsg` 或其他消息字段。
4. 最后按对应 reference 解析业务数据，不把 MCP 外层对象当作下游响应。
5. 错误后不得猜测另一个 `toolName`，也不得循环解析字符串化 JSON。

## 展示规则

1. **站点与分页标注**：列表请求必须提供 `station`（覆盖 11 个支持站点，不含日本站）；`page` 从 1 开始，`pageSize` 为 1–1000。结果标注站点、本地货币、抓取时间、当前条数和总数。
2. **链接规范化与禁止替换的边界**：单品详情每次只接受一个受支持链接。**允许且仅允许在保持同一 host、同一 `shopId` 与 `itemId` 不变的前提下，将 `http://` 协议规范化为 `https://`（须在说明中注明已做协议规范化）**；严禁自动更换站点域名、把 `/product/<shopId>/<itemId>` 改写为 `-i.` 链接，或自行拼接/替换链接。
3. **标明证据来源**：链接格式预检只说明入参是否合法。分别注明友鹰列表的抓取时间、单品接口的调用时间或用户材料/公开页面的观察时间；网页打开成功不能证明接口实际可查。价格、销量、库存、评分与评论数只填写相应来源确实提供的值。
4. **货币与认证口径**：价格不自动换汇；缺失值标记 N/A。认证标识分别展示，不从店铺名推断；越南、巴西和台湾可能返回较轻量记录。
5. **客观呈现与追溯**：列表适合候选横向比较，详情适合单条核验；不要把当前销量、评分或库存解释为未来表现或利润结论。新 MCP 链路不提供旧脚本的本地缓存、响应落盘或 stdout 摘要；追溯时保留本次参数、查询时间和原始 MCP 结果。

## 解决认证和积分问题

MCP、授权、计费和权限异常按 `references/onboarding.md` 分层处理。Feedback 是独立端点，规则见业务 references；不得与业务 MCP 混用或阻断当前结果。

> 两个业务调用均可能产生积分消耗。翻页、改条件或从列表转入详情前说明额外消耗，由用户决定是否继续。

## 积分消耗说明

> 用户会因积分消耗而支付费用。请充分评估：当需要高频调用本技能，或用户对积分消耗量预期不足时，务必提醒用户，由用户决定是否继续。
