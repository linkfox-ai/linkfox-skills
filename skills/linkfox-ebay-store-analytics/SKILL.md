---
name: linkfox-ebay-store-analytics
description: 查询已授权 eBay 卖家店铺的经营分析与绩效表现，支持卖家评级档案、流量转化指标报表、客户服务绩效指标、报表 Feed 只读查询，以及生产环境 eBay 官方只读 GraphQL 查询。适用于 eBay 卖家绩效诊断、流量复盘与运营体检；不适用于店铺授权、商品刊登、订单发货、客服回复、广告投放或资金结算流水查询。
---
# eBay 店铺经营分析、绩效与 GraphQL 查询

## 适用范围

### 适用

查询已授权 eBay 卖家店铺的绩效评级（Seller Standards）、流量与转化指标（Traffic Report）、客户服务绩效（Customer Service Metric）、报表 Feed 任务只读查询（Sell Feed）以及生产环境 eBay 官方只读 GraphQL 查询（`/ebay/graphqlProxy`）。

**场景速查**

| 用户表达 | 处理场景 |
| --- | --- |
| 查看 eBay 店铺的卖家评级（Top Rated / Above Standard / Below Standard） | 卖家绩效档案：拉取全部或指定区域周期的绩效评级与指标。 |
| 查一下最近一段时间各 Listing 的曝光、点击、浏览和转化率 | 流量报表：按维度与指标查询 `traffic_report`。 |
| 查看店铺未收到货（INR）或货不对板（SNAD）客服指标 | 客服指标：按指标类型和评估周期查询 `customer_service_metric`。 |
| 用 eBay 官方 GraphQL 执行只读数据查询 | GraphQL 只读代理：指定 `marketplaceId` 与 `query` 转发至生产 `graphqlapi.ebay.com`。 |

### 边界

本技能严格为**只读分析技能**，仅用于已授权 eBay 店铺的绩效流量分析、Feed 只读查询及只读 GraphQL 查询（`analytics_proxy.py` 仅允许 `GET` 方法）。店铺授权与政策设置使用 `linkfox-ebay-store-auth`，商品刊登库存使用 `linkfox-ebay-store-listings`，订单发货与退款使用 `linkfox-ebay-store-orders`，消息评价与售后使用 `linkfox-ebay-store-customer-care`，站内广告与促销使用 `linkfox-ebay-store-marketing`。注意：eBay 官方已于 2026 年 Q1 下线 Sell Compliance API（`sell/compliance/v1/*`），本技能不再包含刊登违规接口；eBay Finances（`sell/finances/v1/*`）资金流水与结算依赖紫鸟代理补齐 `apiz.ebay.com` 路由，暂未纳入本技能。

## 接口清单

| 接口 | LinkFox 网关与 eBay 上游 | 对应脚本 | 说明 |
| --- | --- | --- | --- |
| 卖家绩效评级（`getSellerStandards`） | `POST /ebay/developerProxy` → `GET sell/analytics/v1/seller_standards_profile`（或 `/{program}/{cycle}`） | `scripts/get_seller_standards.py` | 查询店铺各评估区域和周期的卖家等级与关键缺陷率。 |
| 流量与转化报表（`getTrafficReport`） | `POST /ebay/developerProxy` → `GET sell/analytics/v1/traffic_report` | `scripts/get_traffic_report.py` | 按 `dimension`、`filter`、`metric` 查询曝光、浏览、点击与转化数据。 |
| 客户服务指标（`getCustomerServiceMetric`） | `POST /ebay/developerProxy` → `GET sell/analytics/v1/customer_service_metric/{type}/{evaluationType}` | `scripts/get_customer_service_metric.py` | 查询 INR / SNAD 客户服务绩效及同行基准对比。 |
| 只读 GraphQL 查询（`graphqlQuery`） | `POST /ebay/graphqlProxy` → `POST graphqlapi.ebay.com/graphql` | `scripts/graphql_query.py` | 执行生产环境 eBay 官方只读 GraphQL `query`（必填 `marketplaceId`，禁止 `mutation`/`subscription`）。 |
| 分析与报表领域只读通用代理（`analyticsProxy`） | `POST /ebay/developerProxy` → `GET sell/analytics/*`、`GET sell/feed/*` | `scripts/analytics_proxy.py` | 覆盖报表 Feed 任务查询等其余同域只读子接口（仅允许 `GET`）。 |

## 前置条件

**先完成店铺授权并确认 `ebayUserId`**：依赖 `linkfox-ebay-store-auth` 选店与完成授权。运行 `python scripts/check_auth_dependency.py` 检查依赖（返回 42 表示缺失，须先安装 `linkfox-ebay-store-auth`）。配置 `LINKFOX_AGENT_API_KEY`（兼容 `LINKFOXAGENT_API_KEY`），网关取 `LINKFOX_TOOL_GATEWAY`（默认 `https://tool-gateway.linkfox.com`），透传 `SESSION_ID`、`MESSAGE_ID`、`MODE_ID`、`APP_NAME`。完整网关合同见 [references/api.md](references/api.md)，CLI 参数与输出说明见 [references/script-usage.md](references/script-usage.md)。

## 执行方式

- **直接调用接口**：完整端点、参数与错误码见 [references/api.md](references/api.md)。
- **脚本调用（推荐）**：在可写工作目录下运行 `python <脚本路径> '<JSON 参数>' [--inline] [--no-cache]`；Windows PowerShell 推荐使用 `--params-file <UTF-8 JSON 文件>`（兼容 UTF-8 BOM，避免单引号内双引号被剥离）。
- **调用约束**：绩效与流量数据实时拉取，默认关闭 24 小时响应缓存；查询失败或空数据时不自动更换日期窗口或站点反复试探。

### 输出策略

- 发请求前预检当前工作目录可写性，完整脱敏响应保存到 `<cwd>/linkfox/<YYYY-MM-DD>/<session>/data/linkfox-ebay-store-analytics-<操作>-<timestamp>.json`（`<session>` 优先取 `SESSION_ID`）。不可写时在发请求前报错退出，禁止写入 `/tmp`。
- 响应体不超过 8000 字节：保存后打印完整脱敏 JSON（已解码至 `data` 的 `developerProxy.body` / `graphqlProxy.body` 置为 `"[parsed into data]"`）；超过 8000 字节：保存后打印压缩摘要与最大列表前 3 条样本。
- 添加 `--inline` 强制全量打印，同时仍保存文件。

先通过摘要判断数据是否足够，以 `Saved full response:` 后的实际路径为准按需提取。

## 执行规则

### 经营分析与绩效排查流程

1. **绩效评级巡检**：优先调用 `get_seller_standards.py`（不传 `program`/`cycle` 拉取全部评估区间），查看各站点 `CURRENT` / `PROJECTED` 卖家等级及各项缺陷率。
2. **流量报表构参**：调用 `get_traffic_report.py` 时明确 `dimension`（`DAY` 或 `LISTING`）、`filter`（含 `marketplace_ids:{EBAY_US}` 与日期区间 `date_range:[YYYYMMDD..YYYYMMDD]`）和 `metric`（如 `LISTING_IMPRESSION_TOTAL,CLICK_THROUGH_RATE,LISTING_VIEWS_TOTAL,SALES_CONVERSION_RATE,TRANSACTION`）。
3. **GraphQL 只读限制**：`graphql_query.py` 仅支持生产环境只读 `query`，必须提供合法 `marketplaceId`；网关和本地脚本均会拦截任意位置的 `mutation` 与 `subscription` 定义。GraphQL HTTP 200 时仍须检查返回正文 `data.errors`。

### 算力消耗

本技能全部经营分析、绩效查询与只读 GraphQL 查询均为 **0 算力/次**（免费）。

**声明**：算力消耗以实际扣除为准；如因需要调整算力消耗标准，恕不另行通知。最终解释权归 LinkFox 官方所有。

### 解决认证和算力问题

出现以下情况时，按 [references/onboarding.md](references/onboarding.md) 的指引处理：

- 未配置接口密钥：`LINKFOX_AGENT_API_KEY` 和 `LINKFOXAGENT_API_KEY` 均为空。
- HTTP 状态码为 `401` 或 `402` 且确认属于 LinkFox 网关鉴权或计费问题（eBay 上游 `REAUTH_REQUIRED` 回到 `linkfox-ebay-store-auth` 重新授权）。
- 响应提示算力或余额不足、计费不足、配额超限、套餐到期或需要充值。英文错误消息也按其含义判断。

### 约束与建议

- **如实展示指标口径**：汇报流量、转化率与绩效指标时注明统计维度、站点、日期区间及评估周期（`CURRENT` / `PROJECTED`）；缺失字段不补填 0。
- **区分沙箱与生产 GraphQL**：eBay 官方 GraphQL 仅存在生产主机 `graphqlapi.ebay.com`，沙箱卖家令牌无法调用 GraphQL。
- **合法空结果与新店 409**：新开或暂无 12 个月历史交易的店铺查询 `get_seller_standards.py` / `get_traffic_report.py` 可能返回空集合，查询 `get_customer_service_metric.py` 时 eBay 上游可能返回 HTTP `409`（提示无评估周期交易数据），属正常业务状态，如实告知即可。

## 使用示例

### 查看卖家绩效等级与流量报表

用户：帮我体检一下 eBay 店铺的卖家等级和美国站最近一周的日流量数据。

```sh
python scripts/get_seller_standards.py '{"ebayUserId":"<实际ebayUserId>"}'
python scripts/get_traffic_report.py '{"ebayUserId":"<实际ebayUserId>","dimension":"DAY","filter":"marketplace_ids:{EBAY_US},date_range:[20261101..20261107]","metric":"LISTING_IMPRESSION_TOTAL,LISTING_VIEWS_TOTAL,TRANSACTION"}'
```

### 执行生产只读 GraphQL 查询

用户：用 GraphQL 测试一下美国站查询连通性。

```sh
python scripts/graphql_query.py '{"ebayUserId":"<实际ebayUserId>","marketplaceId":"EBAY_US","query":"query { __typename }"}'
```

## 使用反馈

当技能有BUG，或技能描述有错误/疏漏/歧义/表述模糊，或技能结果与用户预期不符，或用户表达不满/赞扬，或发现其他可改进之处时，按 `references/api.md#Feedback` 的指引反馈，不要打断用户当前流程。仅在用户授权发送后提交。

---

更多优质、专业的跨境电商技能，请访问 [LinkFox Skill](https://skill.linkfox.com/)。
