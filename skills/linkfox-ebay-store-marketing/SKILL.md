---
name: linkfox-ebay-store-marketing
description: 管理已授权 eBay 卖家店铺的站内广告、促销活动与买家定向报价，支持 Promoted Listings 广告活动查询、创建、暂停与恢复、推广商品列表查询、异步广告报表任务创建与查询、店铺折扣促销查询，以及向感兴趣买家发送定向议价优惠。适用于 eBay 卖家站内推广投放、促销核查与转化提升；不适用于店铺授权、商品刊登、订单发货、客服售后或店铺绩效分析。
---
# eBay 店铺营销促销与站内广告

## 适用范围

### 适用

管理已授权 eBay 卖家店铺的站内广告（Promoted Listings）、促销活动（Sell Marketing）、买家定向优惠报价（Sell Negotiation）及刊登优化建议（Sell Recommendation）。

**场景速查**

| 用户表达 | 处理场景 |
| --- | --- |
| 查一下我 eBay 店铺正在投放的广告活动 | 广告列表：分页查询指定站点或状态的 Promoted Listings 活动。 |
| 查看、新建、暂停或恢复某个广告活动 | 广告管理：核对站点、预算、出价与时间范围后执行对应操作。 |
| 拉取站内广告投放报表任务 | 广告报表：查询已有报表任务或创建异步广告报表任务，再用原 ID 续查。 |
| 查看店铺当前的满减折扣或优惠券促销活动 | 促销查询：按站点和促销状态查询店铺促销列表。 |
| 查哪些在售商品可以给感兴趣买家发议价优惠，并发送报价 | 买家议价：先查 `findEligibleItems`，确认折扣与商品后发 `sendOfferToInterestedBuyers`。 |

### 边界

本技能仅负责 eBay 店铺营销、广告与议价促销。店铺授权与政策设置使用 `linkfox-ebay-store-auth`，商品库存与刊登使用 `linkfox-ebay-store-listings`，订单发货与退款使用 `linkfox-ebay-store-orders`，站内消息评价与售后使用 `linkfox-ebay-store-customer-care`，店铺绩效评级与流量分析使用 `linkfox-ebay-store-analytics`。

## 接口清单

| 接口 | LinkFox 网关与 eBay 上游 | 对应脚本 | 说明 |
| --- | --- | --- | --- |
| 广告活动列表（`getCampaigns`） | `POST /ebay/developerProxy` → `GET sell/marketing/v1/ad_campaign` | `scripts/get_campaigns.py` | 按站点、活动名称或状态分页查询站内广告活动。 |
| 广告活动管理（`manageCampaign`） | `POST /ebay/developerProxy` → `sell/marketing/v1/ad_campaign*` | `scripts/manage_campaign.py` | 支持 `getCampaign`、`createCampaign`、`pauseCampaign`、`resumeCampaign`、`getAds`。 |
| 店铺促销列表（`getPromotions`） | `POST /ebay/developerProxy` → `GET sell/marketing/v1/promotion` | `scripts/get_promotions.py` | 按站点查询店铺满减、折扣或优惠券等促销活动。 |
| 广告报表任务（`adReports`） | `POST /ebay/developerProxy` → `sell/marketing/v1/ad_report_task*` / `ad_report/*` | `scripts/ad_reports.py` | 支持 `getAdReportTasks`、`createAdReportTask`、`getAdReport`。 |
| 买家定向报价（`negotiationApi`） | `POST /ebay/developerProxy` → `sell/negotiation/v1/*` | `scripts/negotiation_api.py` | 支持 `findEligibleItems` 与 `sendOfferToInterestedBuyers`。 |
| 营销广告领域通用代理（`marketingProxy`） | `POST /ebay/developerProxy` → `sell/marketing/*`、`sell/negotiation/*`、`sell/recommendation/*` | `scripts/marketing_proxy.py` | 覆盖广告组、关键词竞价、促销创建修改、建议查询等其余同域子接口。 |

## 前置条件

**先完成店铺授权并确认 `ebayUserId`**：依赖 `linkfox-ebay-store-auth` 选店与完成授权。运行 `python scripts/check_auth_dependency.py` 检查依赖（返回 42 表示缺失，须先安装 `linkfox-ebay-store-auth`）。配置 `LINKFOX_AGENT_API_KEY`（兼容 `LINKFOXAGENT_API_KEY`），网关取 `LINKFOX_TOOL_GATEWAY`（默认 `https://tool-gateway.linkfox.com`），透传 `SESSION_ID`、`MESSAGE_ID`、`MODE_ID`、`APP_NAME`。完整网关合同见 [references/api.md](references/api.md)，CLI 参数与输出说明见 [references/script-usage.md](references/script-usage.md)。

## 执行方式

- **直接调用接口**：完整端点、参数与错误码见 [references/api.md](references/api.md)。
- **脚本调用（推荐）**：在可写工作目录下运行 `python <脚本路径> '<JSON 参数>' [--inline] [--no-cache]`；Windows PowerShell 推荐使用 `--params-file <UTF-8 JSON 文件>`（兼容 UTF-8 BOM，避免单引号内双引号被剥离）。
- **复合操作脚本**：`python scripts/manage_campaign.py <操作名> '<JSON 参数>'`、`python scripts/ad_reports.py <操作名> '<JSON 参数>'`、`python scripts/negotiation_api.py <操作名> '<JSON 参数>'`（均支持 `--help` 查看所有子命令）。
- **调用约束**：广告投放与促销状态实时变动，默认关闭响应缓存。创建/暂停/恢复广告活动与发送买家报价均涉及投放预算或价格承诺，须先经用户明确确认，超时或 5xx 时先只读核对原状态，绝不自动重放写入。

### 输出策略

- 发请求前预检当前工作目录可写性，完整脱敏响应保存到 `<cwd>/linkfox/<YYYY-MM-DD>/<session>/data/linkfox-ebay-store-marketing-<操作>-<timestamp>.json`（`<session>` 优先取 `SESSION_ID`）。不可写时在发请求前报错退出，禁止写入 `/tmp`。
- 响应体不超过 8000 字节：保存后打印完整脱敏 JSON（`developerProxy.body` 解码至 `data` 后置为 `"[parsed into data]"`）；超过 8000 字节：保存后打印压缩摘要与最大列表前 3 条样本。
- 添加 `--inline` 强制全量打印，同时仍保存文件。

先通过摘要判断数据是否足够，以 `Saved full response:` 后的实际路径为准按需提取。

## 执行规则

### 营销投放与报表流程

1. **查状态再操作**：修改、暂停或恢复广告活动前，先用 `get_campaigns.py` 或 `manage_campaign.py getCampaign` 核对活动 ID、站点、投放模式（CPS/CPC）与当前状态。
2. **创建广告确认预算**：执行 `createCampaign` 前须向用户确认站点、活动名称、起止时间、资金模式与出价/预算，避免产生预期外广告费。
3. **异步广告报表**：`createAdReportTask` 返回成功仅表示任务已受理（从 `location` 或任务列表中取 `reportTaskId`），须后续调用 `getAdReportTasks` 查看状态为 `SUCCESS` 后再取 `reportId` 调用 `getAdReport` 下载；未完成时保留原 `reportTaskId` 供续查，不无限轮询。
4. **买家议价报价**：先调用 `negotiation_api.py findEligibleItems`（必填 `marketplaceId`）查看可发起议价的商品列表，向用户确认目标商品与折扣比例后再执行 `sendOfferToInterestedBuyers`。

### 算力消耗

本技能全部广告查询、促销管理、广告报表与定向报价操作均为 **0 算力/次**（免费）。

**声明**：算力消耗以实际扣除为准；如因需要调整算力消耗标准，恕不另行通知。最终解释权归 LinkFox 官方所有。

### 解决认证和算力问题

出现以下情况时，按 [references/onboarding.md](references/onboarding.md) 的指引处理：

- 未配置接口密钥：`LINKFOX_AGENT_API_KEY` 和 `LINKFOXAGENT_API_KEY` 均为空。
- HTTP 状态码为 `401` 或 `402` 且确认属于 LinkFox 网关鉴权或计费问题（eBay 上游 `REAUTH_REQUIRED` 回到 `linkfox-ebay-store-auth` 重新授权）。
- 响应提示算力或余额不足、计费不足、配额超限、套餐到期或需要充值。英文错误消息也按其含义判断。

### 约束与建议

- **明确站点与币种**：Promoted Listings 与促销活动强依赖站点 `marketplaceId`，展示预算、出价与折扣时保留原始币种与比例。
- **区分任务受理与完成**：`createAdReportTask` 受理成功不代表报表已生成，按任务状态逐步推进。
- **合法空结果**：未投放广告或无促销/议价商品时属正常业务状态——例如 `getPromotions` 无数据时可能仅返回 `{"total":0}`（不含 `promotions` 键），`findEligibleItems` 无可议价商品时上游返回 HTTP 204 空正文（本地解码 `data: null`），均如实展示为空结果，不报错。

## 使用示例

### 查询店铺广告活动与促销列表

用户：查一下我 eBay 美国站当前的站内广告活动和促销活动。

```sh
python scripts/get_campaigns.py '{"ebayUserId":"<实际ebayUserId>","marketplaceId":"EBAY_US","limit":10}'
python scripts/get_promotions.py '{"ebayUserId":"<实际ebayUserId>","marketplaceId":"EBAY_US","limit":10}'
```

### 查询可议价商品

用户：看看我美国站有哪些商品可以给关注买家发优惠报价。

```sh
python scripts/negotiation_api.py findEligibleItems '{"ebayUserId":"<实际ebayUserId>","marketplaceId":"EBAY_US","limit":10}'
```

## 使用反馈

当技能有BUG，或技能描述有错误/疏漏/歧义/表述模糊，或技能结果与用户预期不符，或用户表达不满/赞扬，或发现其他可改进之处时，按 `references/api.md#Feedback` 的指引反馈，不要打断用户当前流程。仅在用户授权发送后提交。

---

更多优质、专业的跨境电商技能，请访问 [LinkFox Skill](https://skill.linkfox.com/)。
