---
name: linkfox-wb-fastmoss-tiktok
display_name: LinkFox FastMoss TikTok选品
display_name_en: LinkFox FastMoss TikTok Product Selection
description: 面向 TikTok Shop 的 FastMoss 商品搜索与热销榜选品数据能力。
description_zh: 面向 TikTok Shop 选品与市场研究，使用 FastMoss 按关键词、市场、类目、店铺类型、销量、GMV、佣金率和达人带货等条件搜索商品，并按日、周、月查看热销榜。
description_en: FastMoss data for TikTok Shop product search, filtering, and daily, weekly, or monthly top-selling rankings.
icon: icons/logo.png
version: 2.1.3
author: Linkfox
---

> [!IMPORTANT]
本 Skill 必须依赖 MCP “LinkFox”。如未安装该MCP，请明确通知用户：
> 请先安装 LinkFox 连接器：
> - 在 WorkBuddy 左侧找到 “专家·技能·连接器” → “连接器”；
> - 搜索关键词 “LinkFox”，并安装连接器 “LinkFox”（注意：是 linkfox，不是 linkfox-product-selection），按指引完成登录授权；
> - 返回 WorkBuddy 重试。


# LinkFox FastMoss TikTok选品

通过 WorkBuddy 的 `LinkFox` 查询 FastMoss 商品搜索与热销榜数据。完整请求、响应字段和展示规则见对应 reference。

## 能力边界

- 商品搜索：按关键词、市场、类目、店铺类型、销量、佣金和达人带货等条件筛选商品。
- 热销榜：按市场、日/周/月、类目以及销量、GMV 或增长率查看榜单。
- 不提供达人画像、视频详情、广告、Listing 编辑、订单、库存、物流或利润与法律结论。
- 商品搜索支持 15 个市场；热销榜支持 9 个市场且存在 T+1 统计延迟。具体枚举以 reference 为准。

## 工具选择指南

| 需求 / 用户说 | 默认推荐 | 何时换用其他 |
|---|---|---|
| “按关键词、类目、价格、销量或佣金筛选 TikTok 商品” | `linkfox-fastmoss-product-search` | 需要看日/周/月热销榜与增长排行时换用 `linkfox-fastmoss-product-rank-top-selling` |
| “看 TikTok 日/周/月热销榜、类目爆品榜” | `linkfox-fastmoss-product-rank-top-selling` | 需要按关键词或多维筛选条件找具体商品时换用 `linkfox-fastmoss-product-search` |

选择时先区分是“多条件商品搜索”还是“周期热销榜单”；商品搜索至少提供 `keyword` 或 `category`，热销榜必须提供 `region` 和格式匹配的 `dateInfo`。

## 业务需求路由速查

| 子能力 | 业务能力 | reference | 原 endpoint | 精确 `toolName` |
|---|---|---|---|---|
| `linkfox-fastmoss-product-search` | 关键词搜索、多维筛选、排序与分页 | `references/linkfox-fastmoss-product-search.md` | `/fastmoss/productSearch` | `fastmoss/productSearch` |
| `linkfox-fastmoss-product-rank-top-selling` | 日/周/月热销榜、类目榜与趋势排序 | `references/linkfox-fastmoss-product-rank-top-selling.md` | `/fastmoss/productRankTopSelling` | `fastmoss/productRankTopSelling` |

质量反馈是独立能力，规则见 `references/feedback.md`，不得与上述 MCP 端点混用。

## MCP 调用方式

- MCP Server：`LinkFox`
- MCP Tool：`LinkFox.proxy_call`
- `toolName` 必须严格使用路由表中的精确值（区分大小写、不带前导 `/`）。
- 调用 LinkFox `proxy_call` 时，外层 `requestMode` 固定为 `skill`，与 `toolName`、`arguments` 同级。
- `arguments` 必须直接放业务请求对象，禁止增加 `body`、`data` 或 `params` 包装层。
- WorkBuddy 自动注入授权信息；调用参数中不得添加认证字段或凭据。
- 每次只调用选定端点一次。失败、空结果或字段缺失时，不得自动改参数、翻页、切换端点或以相同参数重试；不使用旧网关、本地调用脚本、本地缓存或落盘结果作为替代路径。连接器缺失时按 `references/onboarding.md` 声明「未发起（调用 0 次、`costToken: 0`）」并交付合规待执行请求骨架与连接器恢复指引。

## 使用示例

```json
{
  "toolName": "fastmoss/productSearch",
  "requestMode": "skill",
  "arguments": {
    "keyword": "phone case",
    "region": "US",
    "page": 1,
    "pageSize": 10
  }
}
```

```json
{
  "toolName": "fastmoss/productRankTopSelling",
  "requestMode": "skill",
  "arguments": {
    "region": "US",
    "dateType": "week",
    "dateInfo": "2026-04-06",
    "page": 1,
    "pageSize": 10
  }
}
```

## 展示规则

1. **三层响应校验**：先检查 MCP 调用是否成功，再检查代理层返回（`text` 为 JSON 字符串时只解析一次），最后按业务响应的状态字段、消息字段和数据字段判断结果。
2. **保留字段与口径**：保留原始字段名、数值单位、市场、时间窗口和分页信息；缺失值标记为 N/A 或 `未核验（LinkFox 连接器未接入）`，不跨端点补齐，不编造商品行。
3. **分页与计数**：两个端点的 `pageSize` 最大为 `10`，页码从 `1` 开始；`total` 是符合条件的记录数，不等于当前页条数。
4. **金额与佣金率单位**：展示价格与 GMV 时保留货币；搜索响应的佣金率为小数（`0.10` 表示 10%），榜单响应的佣金率为基点（`1000` 表示 10%），不得混淆。
5. **费用提示**：调用会产生积分消耗；翻页、改参数或联查另一个端点前说明额外消耗，由用户决定是否继续。

## 解决认证和积分问题

授权、计费、连接器缺失与权限异常按 `references/onboarding.md` 分层处理。能力行为异常、结果偏离用户意图或用户明确反馈时，按 `references/feedback.md` 上报；反馈失败不得影响当前查询。

## 积分消耗说明

> 用户会因积分消耗而支付费用。高频调用或用户对消耗预期不明确时，先说明可能的额外消耗，由用户决定是否继续。
