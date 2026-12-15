---
name: linkfox-seerfar-wildberries
description: 适用于通过 Seerfar 查询 Wildberries（WB）竞品、月销量、相似商品和变体，按店铺、品牌、类目或市场热词做俄罗斯电商选品，支持热销榜、俄语关键词挖掘和按 SKU 反查关键词。
---

# Seerfar Wildberries 选品与市场分析

## 适用范围

### 适用

查询 Wildberries（WB）的公开商品、店铺和关键词数据，用于选品与竞品分析。用户未指定数据源时，也可用于这类查询。

**场景速查**

| 用户表达 | 查询场景 |
|---|---|
| WB 哪些商品热销，这个类目卖得怎么样 | 按条件筛选热销商品，或按类目 ID 查看类目表现和商品列表。 |
| 这家店卖什么，哪些品牌或类目贡献最大 | 查店铺商品，按品牌或类目比较销量和销售额。 |
| 这个 SKU 近期表现如何，每月卖多少，有哪些相似商品 | 按问题选择商品详情、月度销量趋势或相似商品。 |
| 哪种颜色或规格最畅销 | 查变体特征排名。需要逐个 SKU 对比时，查变体明细。 |
| 市场在搜什么，种子词如何拓展，哪些搜索词给竞品带来曝光 | 分别使用市场热词、关键词挖掘、商品关键词反查。 |

### 边界

仅查询 WB 公开市场数据，不支持管理店铺、收藏商品或创建评论分析任务。查询 Ozon 时使用对应的 Seerfar Ozon 技能。仅有数字编号且平台不明确时，先确认平台，避免跨平台试查。

## 接口清单

| 接口 | 端点 | 接口文档 | 对应脚本 | 说明 |
|---|---|---|---|---|
| 店铺商品查询 | POST `/seerfar/wb/shopSearch` | [参数与响应](references/apis/shop-search.md) | [`seerfar_wb_shop_search.py`](scripts/seerfar_wb_shop_search.py) | 按店铺 ID 查看商品列表。首页还提供全店近 30 天的销售和配送数据。 |
| 店铺品牌分析 | POST `/seerfar/wb/shopBrandSearch` | [参数与响应](references/apis/shop-brand-search.md) | [`seerfar_wb_shop_brand_search.py`](scripts/seerfar_wb_shop_brand_search.py) | 按品牌比较同一店铺的销量、销售额及占比。 |
| 店铺类目分析 | POST `/seerfar/wb/shopCategorySearch` | [参数与响应](references/apis/shop-category-search.md) | [`seerfar_wb_shop_category_search.py`](scripts/seerfar_wb_shop_category_search.py) | 按类目查看店铺的销售构成。排名汇总见首页。 |
| 商品详情查询 | POST `/seerfar/wb/productDetailSearch` | [参数与响应](references/apis/product-detail-search.md) | [`seerfar_wb_product_detail_search.py`](scripts/seerfar_wb_product_detail_search.py) | 按 SKU 查看指定时间段的商品表现，查询时明确是否包含 FBS。 |
| 相似商品查询 | POST `/seerfar/wb/productSimilar` | [参数与响应](references/apis/product-similar.md) | [`seerfar_wb_product_similar.py`](scripts/seerfar_wb_product_similar.py) | 按主商品 SKU 查找相似商品，保留每个结果的 SKU 供后续对比。 |
| 商品变体特征查询 | POST `/seerfar/wb/productVariationsCharacteristics` | [参数与响应](references/apis/product-variations-characteristics.md) | [`seerfar_wb_product_variations_characteristics.py`](scripts/seerfar_wb_product_variations_characteristics.py) | 查询商品可用的变体特征名称，供查询特征排名时使用。 |
| 畅销变体特征排名 | POST `/seerfar/wb/productVariationsTop` | [参数与响应](references/apis/product-variations-top.md) | [`seerfar_wb_product_variations_top.py`](scripts/seerfar_wb_product_variations_top.py) | 按特征名称查看销量和销售额排名前十的特征值。 |
| 商品变体明细查询 | POST `/seerfar/wb/productVariationsSearch` | [参数与响应](references/apis/product-variations-search.md) | [`seerfar_wb_product_variations_search.py`](scripts/seerfar_wb_product_variations_search.py) | 按主商品 SKU 分页查看各变体明细，可指定语言和排序。 |
| 商品月度销量趋势 | POST `/seerfar/wb/productMonthlySalesTrend` | [参数与响应](references/apis/product-monthly-sales-trend.md) | [`seerfar_wb_product_monthly_sales_trend.py`](scripts/seerfar_wb_product_monthly_sales_trend.py) | 按月查看单个商品的销量和销售额，保留缺失值和零值。 |
| 类目商品查询 | POST `/seerfar/wb/categorySearch` | [参数与响应](references/apis/category-search.md) | [`seerfar_wb_category_search.py`](scripts/seerfar_wb_category_search.py) | 按类目 ID 查询商品，分别查看类目汇总和当页商品表现。 |
| 热销商品筛选 | POST `/seerfar/wb/productReportSearch` | [参数与响应](references/apis/product-report-search.md) | [`seerfar_wb_product_report_search.py`](scripts/seerfar_wb_product_report_search.py) | 按价格、销量、评分等条件筛选热销商品，并指定排名维度。 |
| 市场热词查询 | POST `/seerfar/wb/marketKeywordSearch` | [参数与响应](references/apis/market-keyword-search.md) | [`seerfar_wb_market_keyword_search.py`](scripts/seerfar_wb_market_keyword_search.py) | 按搜索量等指标筛选市场热门搜索词。 |
| 关键词挖掘 | POST `/seerfar/wb/keywordMining` | [参数与响应](references/apis/keyword-mining.md) | [`seerfar_wb_keyword_mining.py`](scripts/seerfar_wb_keyword_mining.py) | 从一个种子词出发，按相关度等维度查找更多关键词。 |
| 商品关键词反查 | POST `/seerfar/wb/keywordBackSearch` | [参数与响应](references/apis/keyword-back-search.md) | [`seerfar_wb_keyword_back_search.py`](scripts/seerfar_wb_keyword_back_search.py) | 根据商品 SKU 反查搜索词，一次最多查询 20 个 SKU。 |

## 前置条件

- 确认查询对象和统计区间。按任务准备商品 SKU、店铺 ID、类目 ID 或种子词。按[接口清单](#接口清单)选择对应的接口文档，核对必填项和取值限制。
- 业务查询使用 Python 3.9 或更高版本的标准库。配置 `LINKFOX_AGENT_API_KEY`，兼容 `LINKFOXAGENT_API_KEY`。可通过 `LINKFOX_TOOL_GATEWAY` 指定网关。
- `SESSION_ID`、`MESSAGE_ID`、`MODE_ID` 和 `APP_NAME` 随请求透传。辅助登录脚本可通过 `ACPX_WORKSPACES` 选择工作区，也支持 `LINKFOX_LOGIN_FIXED_UID`、`LINKFOX_AGENT_API_URL`、`LINKFOX_LOGIN_API_URL` 和 `LINKFOX_AGENT_USER_API_URL`。

## 查询流程

1. 按问题选择接口。已有 SKU 时直接查询所需数据。需要发现候选商品时，先按类目、店铺或热销条件筛选。
2. 查询变体排名时，若缺少特征原文，先查变体特征，将返回的 `sourceName` 原样传给排名接口的 `characteristic`。
3. 先展示本次结果。需要补充查询或翻页时，按用户实际需要选择后续调用，保持统计区间和币种一致。

## 执行方式

- **直接调用接口**　先查看[公共规则](references/api.md#公共规则)，再按需读取所选接口的参数、响应、错误码和调用示例。
- **脚本调用（推荐）**　在用户的工作目录运行 `python <脚本路径> '<JSON 参数>' [--inline] [--no-cache]`。每个脚本接收一个 JSON 对象，按接口要求保留字段类型和原始 ID。
- **成本约束**　同一会话、同一参数组合默认只调用一次。失败或空结果时，不自动更换关键词、修改筛选条件或翻页。继续查询前先说明额外消耗。
- **错误和缓存**　请求或业务失败时，脚本保存脱敏诊断并以非零状态退出。只缓存成功结果。相同网关、Key、接口和参数的结果可复用 24 小时，命中时 `localCacheHit` 为 `true`，本次不额外消耗算力。需要最新数据时使用 `--no-cache` 跳过缓存读写。

### 输出策略

- 脚本在发起请求前检查当前工作目录下的输出文件和会话索引是否可写。脱敏后的完整响应保存至 `<cwd>/linkfox/<YYYY-MM-DD>/<session>/data/linkfox-seerfar-wildberries-<接口标识>-<时间戳>-<随机标识>.json`。会话目录优先取 `SESSION_ID`，实际文件路径见 `Saved full response`。
- 响应不超过 8,000 字节时同时打印完整 JSON。更大的响应默认显示摘要，包含顶层字段和可用的诊断信息。若有列表，摘要可包含最长列表的路径、长度和最多 3 条样本。列表长度只代表当前响应中的条数。
- `--inline` 强制打印全文，仍会保存文件。先查看摘要，再用 `jq` 或 `ConvertFrom-Json` 按需读取文件。

## 执行规则

### 算力消耗预估

| 查询内容 | 预计消耗 |
|---|---|
| 月度销量趋势、变体特征 | 2 算力 / 次 |
| 商品详情、变体特征排名、变体明细 | 5 算力 / 次 |
| 店铺商品、店铺品牌、店铺类目、类目商品、热销榜单、市场热词 | 15 算力 / 次 |
| 相似商品、关键词挖掘、关键词反查 | 23 算力 / 次 |

**声明**　算力消耗以实际扣除为准。如因需要调整算力消耗标准，恕不另行通知。最终解释权归 LinkFox 官方所有。

用户会因算力消耗而支付费用。需要高频调用、连续翻页或用户对消耗量预期不足时，先说明预计调用次数和算力消耗，由用户决定是否继续。查询月销量时，商品不存在或各月数据均为空也会消耗算力。

### 解决认证和算力问题

遇到以下情况时，按[认证与充值指引](references/onboarding.md)处理。

- `LINKFOX_AGENT_API_KEY` 和 `LINKFOXAGENT_API_KEY` 均未配置。
- LinkFox 返回 HTTP `401` 或 `402`。
- LinkFox 提示算力或余额不足、配额超限、套餐到期或需要充值。英文错误消息也按其含义判断。

Seerfar 上游权限或额度不足时，提示用户联系数据服务方处理，避免重复充值。

### 约束与建议

- **展示查询结果**时，用表格列出商品 SKU、销量、销售额、价格和评分等已有字段，注明筛选条件、统计区间和返回范围。币种以响应或已确认的口径为准，缺失值不补零。
- 查询**商品详情**时用字符串 `sku`，明确是否包含 FBS。月销量、相似商品和变体接口使用数值型 `sku`。月销量按 `data[].date` 展示。
- 比较**变体排名**时，分别展示 `data.sales` 中的销量排名和 `data.revenues` 中的销售额排名。
- 分析**店铺与类目**时，分开展示首页汇总和当页明细。查询同一历史月份时注意日期差异。查 2026 年 6 月，店铺品牌和店铺类目传 `date="2026-07-01"`，类目商品传 `date="2026-06"`。
- 展示**关键词**时保留俄语原文，译文按返回值展示。若返回 `platform`，`1` 代表 WB，`0` 代表 Ozon。分别标注自然排名与广告排名，避免把曝光量当成成交量。
- **分页和排序**使用 `page.pageNumber` 和 `page.pageSize`。关键词反查的 `page.pageSize` 用字符串，市场热词与关键词挖掘用整数。排序字段和必填规则见具体接口。

## 使用示例

### 查询商品月度销量趋势

查询 WB 商品 23651254 的月度销量时，执行一次以下命令。示例中的脚本路径相对于 Skill 目录。

```shell
python scripts/seerfar_wb_product_monthly_sales_trend.py '{"sku":23651254}'
```

从 `data` 数组按 `date` 列出月份、销量 `sale` 和销售额 `revenue`。`null` 标为缺失，接口返回 `0` 时保留 `0`。

### 比较店铺品牌表现

查询店铺 `466700` 的品牌销售额，用以下参数按销售额降序查看第一页。

```json
{"id":466700,"page":{"pageNumber":1,"pageSize":10,"orders":[{"field":"totalRevenues","direction":"DESC"}]}}
```

使用 `data.brands.records` 比较各品牌的销量、销售额和占比，将首页的 `data.top` 汇总单独展示。

## 使用反馈

当技能存在错误，描述有疏漏或歧义，结果与用户预期不符，或用户提出表扬和改进意见时，征得用户同意后按 [Feedback](references/api.md#feedback) 的指引提交脱敏反馈，不要打断用户当前流程。

---

更多优质、专业的跨境电商技能，请访问 [LinkFox Skill](https://skill.linkfox.com/)。
