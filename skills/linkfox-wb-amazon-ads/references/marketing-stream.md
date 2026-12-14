# Amazon Marketing Stream 订阅和查询

仅按主 Skill 的 AMS 选用条件或用户明确请求进入此流程。使用 `LinkFox.proxy_call`，精确 `toolName` 为 `amazonStream/subscription` 和 `amazonStream/query`。外层 `requestMode` 固定为 `skill`，原请求对象进入 `arguments`。先验证 MCP/代理与业务响应；WorkBuddy 管理授权。Amazon 持续投递，Skill 按请求取已落盘的数据。

| 可订阅的数据集 | 粒度 | 常用数据 | 适用查询 |
| --- | --- | --- | --- |
| 广告绩效 `ads-performance-v1` | 小时 | 包含花费、曝光、点击、归因购买、归因销售额等。 | 当天必须反复查看最新已投递的数据，并按小时跟踪花费或效果。 |
| 成交商品 `ads-converted-product-v1` | 自然日 | 按实际成交 ASIN 查看归因购买次数、售出件数和归因销售额，可区分直接推广商品与关联成交。 | 必须持续按日跟踪成交商品，且普通购买商品报表无法满足已确认的时效或覆盖要求。 |

两档按广告账号和数据集独立开通计费。历史范围以实际投递和留存为准。用户只需过去某天的数据且尚未订阅时，先核实所需日期能否取得。覆盖范围无法核实就暂缓报价。用户明确限定 AMS 来源时，改用普通报表前先取得同意。需要原始 Parquet 或逐条投递记录时，先说明本流程返回报表维度的汇总，确认用户接受该口径后再继续。

## 确定 AMS 查询范围

- 按店铺名称 `accountName` 和国家站点 `countryCode` 匹配当前授权。用户已明确两项且唯一匹配时直接使用，继续同一查询或刷新时沿用原范围。
- 缺少店铺或站点时只问缺失项，展示已授权候选。即使只有一组候选，用户还没说清店铺和站点时也请他确认。北美等大区需确认到具体国家站点。仍有多个匹配时请用户按店铺、站点或广告账号显示名 `accountInfoName` 选定。目标明确但未授权时，引导授权该店铺和站点。
- 按用户明确指定或本次任务已有约定的时区理解时间。「今天」「昨天」先确定当地日期，再换算为站点报表时区。用户时区和报表时区会得出不同日期或截取时段且上下文无法确定时，先确认时区。

## 找到广告账号和订阅

用户只咨询可订阅的数据集或价格时，只调 `terms`，展示两档粒度和当前月费。用户只要求查看或取消自己的订阅时，从 `list` 开始，按数据集和广告账号定位。需要将账号 ID 对应到用户所说的店铺和站点时，再用 `profiles` 和 `accounts` 确认。查询及开通时，按下列步骤确定账号。

1. 调 `subscription` 的 `{"action":"terms"}` 核对环境状态。在 `datasets` 中按 `datasetId` 找目标档位的条款、粒度和月费。环境不可用时说明原因，只有普通报表能满足原需求或用户同意调整需求时才切换。
2. 用 `{"action":"profiles"}` 列出已授权站点，按 [确定 AMS 查询范围](#确定-ams-查询范围) 匹配店铺与站点。查询时区取同一 `profileId` 的广告报表时区，可读授权查询返回的 `timezone`。
3. 用目标 `profileId` 和 `realm` 调 `{"action":"accounts",...}`，确定目标 `advertiserAccountId`。用 `{"action":"list"}` 同时按广告账号和 `datasetId` 选订阅。若多个账号或数据集仍无法唯一定位，先确认目标。其他已授权站点映射到同一全球广告账号时可沿用对应数据集的有效订阅，查询仍使用目标站点的 `profileId`。
4. 以 `usable` 判断能否查询。`usable=true` 时可直接查询，包含已付账期和续费宽限期。续费宽限期可用 `renewalGraceUntil` 说明能查到何时。`usable=false` 且待续费时，提示查看订阅状态和下一次每日检查时间。查询和翻页均为取数，续费由每日任务处理。

## 开通、续费与取消

1. **第一次确认是否愿意看报价。** 明确店铺、站点、广告账号和一个数据集，从 `terms.datasets` 取该档的当前月费。先说明这是较高的持续费用，按广告账号和数据集每月自动扣费。首次开通后须等 Amazon 投递，历史覆盖以实际收到的数据为准，后续也可能延迟、补传或修正。只有用户明确同意看这项报价，才调 `quote`。初次说「开通」可以进入说明和报价确认流程。
2. **展示完整的实际报价。** `quote` 明确传选定的 `datasetId`。核对 `chargeNowPoints`（首扣）、`monthlyPoints`（月费）、`expiresAt`（有效期）、`termsVersion` 和报价范围。任一项缺失或无效时暂停，等拿到完整新报价再展示。写明粒度、账号和站点、首扣、以后每月自动扣费、有效期和取消规则。取消后本期仍可用，下期停止扣费。若恢复自动续费的报价为 0，明确说明这次扣 0、下期仍会按月扣费。
3. **第二次确认是否批准该报价。** 展示完整报价后，等用户在新消息中明确同意该范围的首扣和每月自动续费。先前的确认、询问价格、同意查询、含糊回复或其他档位的确认均不能作为开通授权。用户选择两档时，分别报价并分别取得明确确认。报价过期或金额、账号、数据集、条款变化时，重新展示完整报价并再次确认。

> 为「A 店 · 美国站 · 广告账号 A」开通〔数据集名称及粒度〕。本次扣〔实际首扣〕积分，以后每月自动扣〔实际月费〕积分。取消后本期到期前仍可用，下期停止扣费。报价有效至〔到期时间〕。请回复「确认开通，同意本次扣费和每月自动续费」。

4. 留存刚确认的报价范围、首扣金额、月费、quoteId、termsVersion 和有效期。核对仍是同一有效报价后，按确认的月费传 acceptedMonthlyPoints，填 acceptedTerms=true，只提交一次 confirm。首扣金额用于本地核对，不写入业务请求。
5. `ACTIVE` 且 `usable=true` 时报告开通成功。已确认的部分扣款可开通或续期。超时、处理中或扣费结果未知时，只用 `list` 核对，暂停再次提交确认和重新报价。确认未扣且用户仍要求开通时，再重新报价和确认。恢复续费时核对 `autoRenew` 和剩余账期。查已有订阅的数据不恢复自动续费。
6. 用户要求取消时，按账号和数据集定位唯一订阅，说明取消后本期仍可用、下期停止扣费。用户已明确要求取消该笔时提交 `cancel`，目标有歧义时先确认。以 `list` 返回的 `autoRenew`、`usable` 和到期时间为准。

调用前以实际授权、数据集及报价为准。示例的月费仅为位置示意，实际调用必须使用获用户确认的报价值。

```json
{"toolName":"amazonStream/subscription","requestMode":"skill","arguments":{"action":"terms"}}
```

```json
{"toolName":"amazonStream/subscription","requestMode":"skill","arguments":{"action":"profiles"}}
```

```json
{"toolName":"amazonStream/subscription","requestMode":"skill","arguments":{"action":"accounts","profileId":"<profileId>","realm":"NA"}}
```

```json
{"toolName":"amazonStream/subscription","requestMode":"skill","arguments":{"action":"list"}}
```

```json
{"toolName":"amazonStream/subscription","requestMode":"skill","arguments":{"action":"quote","datasetId":"ads-performance-v1","profileId":"<profileId>","realm":"NA","advertiserAccountId":"<advertiserAccountId>"}}
```

```json
{"toolName":"amazonStream/subscription","requestMode":"skill","arguments":{"action":"confirm","quoteId":"<已明确批准的 quoteId>","termsVersion":"<当前条款版本>","acceptedTerms":true,"acceptedMonthlyPoints":100}}
```

```json
{"toolName":"amazonStream/subscription","requestMode":"skill","arguments":{"action":"cancel","subscriptionId":"<subscriptionId>"}}
```

## 选择指标

1. 用户已点名指标时，直接使用该数据集对应的字段。遇到陌生字段或用户问有哪些指标时，用 `query` 的 `{"action":"metrics","datasetId":"<所选数据集>"}` 查当前支持的 `metrics`、常用组 `metricPresets` 和 `officialMetricReferenceUrl`。
2. 用户已选定数据集、还没说要看哪些指标时（如「过去四小时广告表现怎么样」），展示该数据集的 A、B、C 三组，每组写清包含哪些指标，并给该数据集的 Amazon 官方字段链接。支持选择控件时可多选，普通对话中让用户回复「A 和 B」或「A 再加加购」。用户说「用默认」「你帮我选」或明确要求跳过选指标时使用 A，并在结果中标明所查指标。刷新同一查询时沿用已经选定的指标。
3. 点击率、ROAS 等派生指标与 Amazon 投递的原始字段要分开。用户点名派生指标且可以按明确口径算出时，查所需基础指标，并用合计分子与分母计算区间比率、注明计算口径。分母为零或缺数据时留空。需要该数据集以外的字段时，说明支持范围，由用户选择是否调整需求。
4. 只有明确要求「查全部指标」时传 `allMetrics: true`。要求「全部广告」「所有商品」指查询范围，「详细一点」可先从指标组引导。全量结果可能有较多空白或零值，正文仍展示常用项，完整指标由文件交付。

从 `metrics` action 返回的 `metricPresets` 读出 A／B／C 对应的指标标识。显式字段例如 `metric.addtocart`。可以组合后去重，最多 20 项。先展开指标组为其对应字段，再将精确字段列表放入 `metrics`。超出时请用户缩小范围。全量仅传 `allMetrics: true`，省略指标组和自选指标。

在官方文档查看完整字段，在帮助中心查看指标定义。 [广告绩效字段](https://advertising.amazon.com/API/docs/en-us/guides/amazon-marketing-stream/v2/datasets/ads-performance) · [成交商品字段](https://advertising.amazon.com/API/docs/en-us/guides/amazon-marketing-stream/v2/datasets/ads-converted-product) · [流量指标定义](https://advertising.amazon.co.uk/help/GL6STWQ5KA6FQEEM) · [转化指标定义](https://advertising.amazon.co.uk/help/G5VUHPGJD5SCT7DZ)

## 运行查询

- 按 [确定 AMS 查询范围](#确定-ams-查询范围) 解析用户所指时区，并按目标 `profileId` 的报表时区传参。时间范围开始包含、结束排除，单次最长 31 天。广告绩效用无 UTC 偏移的本地整点。成交商品用 `YYYY-MM-DD` 或报表时区的本地零点。用户说当天 `24:00` 时，按次日 `00:00` 传参，跨月和跨年也沿用这个规则。分钟级范围、夏令时歧义或无法对齐日界时，先确认可用范围。区间全部或部分尚未开始时，说明对应时段。
- 两档均支持 `campaignId`、`adGroupId`、`adId` 和 `productId` 筛选。`productId` 对应投放商品。成交商品档可另传 `convertedProductId` 匹配实际成交商品。用现有广告管理能力解析用户给出的实体名称。
- 按 [选择指标](#选择指标) 提交查询。选项均省略且用户同意按默认指标查询时用概览组 A。全量模式先从 metrics 查询支持状态与完整指标清单，提交后将完整清单交给本地整理器核对返回列。查询使用 `pullSqs: false`，只读已投递数据。
- `start` 提交一次，记录 `requestId`、`subscriptionId`、`queryId`、所选指标、查询范围和时区。请求超时则核对后用相同 `requestId` 恢复，用户主动刷新才使用新 ID。用 `status` 查看同一任务，`state=SUCCEEDED` 后按 `nextCursor` 传 `cursor` 读取同一次查询的其余页。每页均核验订阅可用性、数据集、查询 ID、列一致性与完整性。已就绪页和剩余页可汇总为同一交付；仍在运行时保留 ID，按用户请求续查。

```json
{"toolName":"amazonStream/query","requestMode":"skill","arguments":{"action":"metrics","datasetId":"ads-performance-v1"}}
```

```json
{"toolName":"amazonStream/query","requestMode":"skill","arguments":{"action":"start","datasetId":"ads-performance-v1","subscriptionId":"<subscriptionId>","profileId":"<profileId>","requestId":"<uniqueRequestId>","start":"2026-11-19T13:00:00","end":"2026-11-19T18:00:00","timezone":"America/Los_Angeles","metrics":["metric.totalcost","metric.impressions","metric.clicks","metric.purchases","metric.sales"],"pullSqs":false}}
```

```json
{"toolName":"amazonStream/query","requestMode":"skill","arguments":{"action":"start","datasetId":"ads-converted-product-v1","subscriptionId":"<convertedProductSubscriptionId>","profileId":"<profileId>","requestId":"<uniqueRequestId>","start":"2026-11-19","end":"2026-11-20","timezone":"America/Los_Angeles","metrics":["metric.unitssold","metric.sales"],"pullSqs":false}}
```

```json
{"toolName":"amazonStream/query","requestMode":"skill","arguments":{"action":"status","queryId":"<queryId>","pageSize":500}}
```

## 输出格式

以 UTF-8 JSON 对象将 `requestScope` 与顺序排列的 `pages` 通过标准输入交给本地 `python scripts/format_ams.py --output-dir "<本次报告目录>"`。`requestScope` 使用实际请求的 `datasetId`、`subscriptionId`、`profileId`、`start`、`end`、`timezone` 和指标，`pages` 为逐页解包后的业务对象。全量查询同时在输入外层提供 `expectedMetrics` 字符串数组。此步骤只处理已取得的数据。回复写清店铺、站点、数据集、所选时段和报表时区。用户指定的时区与报表时区不同时，写出原时段和换算后的时段。

- **正文顶部显示所选时段合计。** 从 `periodTotal.byCurrency[].metrics` 取本次选查的指标合计。查询包含广告花费时，用 `metric.totalcost` 显示区间总花费。曝光、点击、归因购买和归因销售额等按本次实际返回的指标展示。金额按币种分别显示。说明已收到多少个小时或自然日，缺失的时段留空。只有从报表时区当天零点开始查询时才用「今日累计」。
- 合计下方展示每小时或逐日、逐商品明细。用户只要总数时，正文保留合计与覆盖情况，完整明细留在 JSON 中。全量查询时，`metricCount` 给出导出包含的指标数量，`metricsPreviewOnly=true` 表示正文只展示常用指标。交付实际返回的 JSON、明细 CSV 和字段对照 CSV。区间完整合计见 JSON 的 `periodTotal`，明细 CSV 包含所有指标。Amazon 未提供数值的指标在 JSON 中保留 `null`，在 CSV 中留空，有明确零值时显示零。
- 明细 CSV 只有一行表头。有中文名的列使用中文名，其余列使用 Amazon 原始字段名。字段对照 CSV 的路径见 `fieldMappingCsvPath`，按明细列的顺序列出列序号、CSV 表头、Amazon 原始字段和来源说明。系统生成的投递状态和商品关联说明在来源中单独标注。

### 广告绩效

用 `hourlyDetails` 展示逐小时明细，按实际查出的指标选列。

| 日期 | 小时（报表时区） | 币种 | 广告花费 | 曝光 | 点击 | 归因购买 | 归因销售额 | 投递状态 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |

- CSV 的「小时起点」用报表时区的 0–23 表示，`15` 代表 15:00–16:00。
- 小时状态以 `periodTotal.asOf`（毫秒时间戳，优先采用 `queryTime`）为准。`NOT_STARTED` 展示为「尚未开始」，`NO_RECEIVED_ROWS` 展示为「尚未收到」。指标都留空，分别计入 `notStartedHours` 和 `missingHours`。夏令时跳过的整小时从覆盖范围中排除，回拨重复小时沿用 Amazon 合并后的单个小时。

### 成交商品

逐日表取 `dailyDetails`，同日多币种各占一行。商品表用 `productDetails` 展示所选时段的累计结果，按成交商品 ASIN / ID、成交商品站点、商品关联和币种分组。用户要求逐日商品列表时，取 `dailyDetails[].records` 或提供完整 CSV。正文只展示查询返回的指标。

| 日期 | 数据状态 | 币种 | 归因购买次数 | 归因售出件数 | 归因销售额 |
| --- | --- | --- | --- | --- | --- |

| 成交商品 ASIN / ID | 成交商品站点 | 商品关联 | 币种 | 归因购买次数 | 归因售出件数 | 归因销售额 |
| --- | --- | --- | --- | --- | --- | --- |

- `dailyDetails[].byCurrency` 为当天已收到的数据小计。没有匹配行时为 `null`，已开始的日期显示「当前暂无匹配记录」，未来日期显示「尚未开始」，数字列都留空。收到的零值按零展示。
- 投放商品是广告展示的商品，成交商品是广告归因到实际购买的商品。商品关联字段区分直接推广商品和广告带动的相关商品成交（Halo），无法识别时保留 Amazon 原值。按某投放 ASIN 筛选时，可在查询范围注明 `requestScope.productId`。响应按成交商品分组，同一行可能汇集多个投放 ASIN。 [Amazon Ads 商品关联定义](https://advertising.amazon.com/help/G9GZFET7Q5EN4LBR)
- 合计购买数是各商品行归因购买次数之和。一笔订单可能包含多个商品，整店去重订单数另需能提供这一口径的报表。
- 需要下载完整明细时，整理已返回页面时使用 `--csv`。CSV 保留逐日商品行、无匹配或未来日期的空指标行，以及商品关联原值和中文说明。导出时命令只预览少量日期和商品。用户问到特定日期或 ASIN 时，读取 `jsonPath` 的完整明细后再判断是否有记录。

### 文件与口径

- 每次查询完成后交付 `jsonPath` 指向的完整结构化 JSON。`periodTotal` 包含时间覆盖和 `byCurrency`，合计采用精确数值字符串。每个币种的 `metricReceivedRows` 给出各指标实际参与合计的行数。指标没有收到任何值时合计为 `null`，整个时段没有收到数据时 `byCurrency` 为空。原始 `columns`、`rows` 和 `records` 可继续使用，`columnLabels` 提供中文显示名。
- `requestScope` 记录站点 `profileId`、查询时段和筛选条件。新查询也记录订阅返回的广告账号 ID。用 `queryTime`、`fetchedAt` 和 `dataStatus` 查看查询时间、取数时间和数据状态。数据量大时交付实际返回的 `csvPath`，正文展示汇总与少量样例。下载链接以工具实际返回为准。
- 「数据版本号」用于核对 Amazon 的补传和修订。新投递、补传和归因调整都可能改变后续快照。对比普通报表时对齐账号、站点、范围、时区、归因窗口和数据截止时间。
- 缺少 IANA 时区数据时，可为当前 Python 安装 `tzdata`。`timeZoneRulesApplied=false` 时，没收到记录的时段标为 `TIME_STATUS_UNKNOWN`，计入 `unknownHours` 或 `unknownDays`。先核对时区，再判断是否已开始。
