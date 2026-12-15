---
name: linkfox-pango-amazon
description: 通过 Pango（Pangolinfo）按站点和 ASIN 查询亚马逊商品详情、价格、变体、商品视频及页面 AI 评论摘要，或按类目和榜单链接获取 Amazon Best Sellers 畅销榜。适用于指定 Pango 数据源、区分本品与关联视频、查询类目热卖排名。不用于关键词搜索、逐条评论采集、销量估算或社媒查询。
---

# Pango 亚马逊数据

## 适用范围

### 适用

| 用户表达 | 查询场景 |
|---|---|
| 用 Pango 看这个 ASIN 的价格、图片、变体和 Item Highlights | 查单品详情。 |
| 查本品视频，看看页面上的 AI 评论摘要 | 查单品详情，按视频分区和摘要原文交付。 |
| 看美国站电子产品 Best Sellers，或查看指定榜单 URL | 只查用户指定的榜单页。 |

### 边界

用户指定 Pango 或已选择本技能时走下列接口。不把关键词搜索的畅销排序当作类目榜单，不抓取逐条评论，不处理店铺授权、社交媒体或历史排名。用户只要普通关键词搜索时使用对应搜索技能。

## 接口清单

| 接口 | 端点 | 对应脚本 | 说明 |
|---|---|---|---|
| [商品详情](references/api.md#接口商品详情) | POST `/amazon/pango/productDetail` | `scripts/amazon_pango_product_detail.py` | 一个 ASIN、一个站点。 |
| [类目畅销榜](references/api.md#接口类目畅销榜) | POST `/amazon/bestSellers` | `scripts/amazon_best_sellers.py` | 一次仅查一页。 |

## 前置条件

使用 Python 3.9+ 标准库。凭证优先取 `LINKFOX_AGENT_API_KEY`，回退 `LINKFOXAGENT_API_KEY`，无需 Pango 密钥。`LINKFOX_TOOL_GATEWAY` 指定网关；运行环境透传 `SESSION_ID`、`MESSAGE_ID`、`MODE_ID`、`APP_NAME`。

## 查询流程

1. 明确目标站点和 ASIN 或类目；榜单完整链接可确定站点。缺少必要参数时先问用户，不猜测站点或反复试类目。
2. 选择一个接口。查详情读取 `product`；查榜单读取 `products[]`，不要为榜中商品逐一补查详情。
3. 只有用户要求下一页且响应给出 `nextPage` 时才把它原样作为 `url` 另查一页。缺少续页链接即停止，不拼接页码。用户要求深查某件商品时，使用其 ASIN 和原站点另查详情。

## 执行方式

- **直接调用接口**：完整参数、站点、响应和错误码见 [接口说明](references/api.md)。
- **脚本调用（推荐）**：`python <脚本路径> '<JSON 参数>' [--inline] [--no-cache]`，也可用 `--params-file 文件路径` 代替 JSON。
- **成本约束**：同一任务同一参数只查询一次，读取已保存的结果补充字段。实时查询不读写缓存，不自动重试或切换数据源。失败、超时或空结果后，先说明已知状态和额外费用，再由用户决定是否重查。

### 输出策略

- 从可写的任务目录执行，不在 `/tmp` 运行。脱敏结果保存到 `<cwd>/linkfox/<日期>/<session>/data/linkfox-pango-amazon-<操作>-<时间戳>-<随机串>.json`。以 `Saved full response` 后的路径为准。
- 不超过 8000 字节时显示完整 JSON，超过时只显示摘要和最多 3 条样本。摘要中的最大列表不一定是用户要的字段。按需读取文件，`--inline` 可强制全量输出。
- 非零退出时仅用诊断排查，不能按成功结果交付。超时不代表未计费。

## 执行规则

### 算力消耗预估

商品详情 3 算力/个 ASIN；畅销榜 3 算力/页。查询详情确认本站没有商品（`9204`）或成功返回空榜时也可能计费。批量查询、续页和额外详情分别计次。

**声明**：算力消耗以实际扣除为准；如因需要调整算力消耗标准，恕不另行通知。最终解释权归 LinkFox 官方所有。

用户会因算力消耗而支付费用。需要高频调用或用户对消耗量预期不足时，提醒用户，并由用户决定是否继续。

### 解决认证和算力问题

缺少密钥、HTTP `401` / `402` 或余额不足时按[认证指引](references/onboarding.md)处理。供应商配额问题不引导用户重复充值。

### 约束与建议

- **商品**：标明站点和 ASIN，区分商品标题、独立亮点 `itemHighlights`、五点描述及页面 AI 摘要。区分本品、品牌和关联视频，不能把数组总长当作本品视频数量。
- **榜单**：保留原顺序和实际 `rank`，缺失排名留空。注明本次页内数量，不把一页当成完整 Top 100。价格为空或只有货币符号时标明未提供，不能当零元。
- **数据范围**：不把评分数当评论数，不推断销量。展示相对商品链接时，用本次站点的亚马逊域名补全。

## 使用示例

### 查询美国站一个 ASIN 的视频

`python scripts/amazon_pango_product_detail.py '{"marketplace":"US","asin":"B0BNSF38C9"}'`

### 查看美国站电子产品畅销榜首页

`python scripts/amazon_best_sellers.py '{"marketplace":"US","category":"electronics"}'`

## 使用反馈

结果异常或有改进建议时，经用户授权后按[反馈指引](references/api.md#feedback)提交脱敏摘要。

---

更多优质、专业的跨境电商技能，请访问 [LinkFox Skill](https://skill.linkfox.com/)。
