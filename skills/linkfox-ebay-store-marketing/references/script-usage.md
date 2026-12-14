# 脚本输入、构参与本地输出

网关合同见 [api.md](api.md)。本文件说明本地脚本输入参数、构参映射与解码输出，不属于网关 DTO。

## 共享脚本选项

| 选项 | 类型 | 说明 |
| --- | --- | --- |
| `skipDepCheck` | boolean（JSON 内） | 默认 `false`；仅外部编排已确认安装 `linkfox-ebay-store-auth` 时设为 `true`。 |
| `--params-file <path>` | CLI flag | 从 UTF-8 JSON 文件读取参数对象（支持 UTF-8 BOM），Windows PowerShell 推荐使用，避免单引号内双引号被剥离。 |
| `--inline` | CLI flag | 强制打印完整脱敏 JSON，同时保存文件。 |
| `--no-cache` | CLI flag | 本技能所有操作默认实时不缓存。 |

## 各脚本参数映射

### 1. `scripts/get_campaigns.py`
- 必填：`ebayUserId`
- 可选：`marketplaceId`（映射 `query.marketplace_id`）、`campaignStatus`（字符串或字符串数组，如 `RUNNING`、`PAUSED`、`ENDED`）、`campaignName`、`startDateRange`、`endDateRange`、`limit`（1–500）、`offset`（>=0）
- 映射：`GET sell/marketing/v1/ad_campaign`。

### 2. `scripts/manage_campaign.py <操作名> '<JSON 参数>'`（支持 `--help`）
- `getCampaign`：`GET sell/marketing/v1/ad_campaign/{campaignId}`（必填 `ebayUserId`、`campaignId`）
- `createCampaign`：`POST sell/marketing/v1/ad_campaign`（必填 `ebayUserId`、`body` 非空 JSON 对象）
- `pauseCampaign`：`POST sell/marketing/v1/ad_campaign/{campaignId}/pause`（必填 `ebayUserId`、`campaignId`）
- `resumeCampaign`：`POST sell/marketing/v1/ad_campaign/{campaignId}/resume`（必填 `ebayUserId`、`campaignId`）
- `getAds`：`GET sell/marketing/v1/ad_campaign/{campaignId}/ad`（必填 `ebayUserId`、`campaignId`，可选 `listingIds` 字符串或数组、`limit`、`offset`）

### 3. `scripts/get_promotions.py`
- 必填：`ebayUserId`、`marketplaceId`（映射 `query.marketplace_id`）
- 可选：`promotionStatus`（字符串或数组）、`promotionType`（字符串或数组）、`limit`（1–200）、`offset`（>=0）、`sort`
- 映射：`GET sell/marketing/v1/promotion`（无促销时可能返回 `{"total":0}` 且无 `promotions` 键）。

### 4. `scripts/ad_reports.py <操作名> '<JSON 参数>'`（支持 `--help`）
- `getAdReportTasks`：`GET sell/marketing/v1/ad_report_task`（必填 `ebayUserId`，可选 `reportTaskStatuses` 字符串或数组、`limit`、`offset`）
- `createAdReportTask`：`POST sell/marketing/v1/ad_report_task`（必填 `ebayUserId`、`body` 非空 JSON 对象）
- `getAdReport`：`GET sell/marketing/v1/ad_report/{reportId}`（必填 `ebayUserId`、`reportId`；压缩二进制正文在输出中以 `base64Encoded=true` + `dataRaw` 保留）

### 5. `scripts/negotiation_api.py <操作名> '<JSON 参数>'`（支持 `--help`）
- `findEligibleItems`：`GET sell/negotiation/v1/find_eligible_items`（必填 `ebayUserId`、`marketplaceId`，可选 `limit` 1–200、`offset` >=0；无可议价商品时上游返回 HTTP 204，`data` 为 `null`）
- `sendOfferToInterestedBuyers`：`POST sell/negotiation/v1/send_offer_to_interested_buyers`（必填 `ebayUserId`、`marketplaceId`、`body` 非空 JSON 对象）

### 6. `scripts/marketing_proxy.py`
- 必填：`ebayUserId`、`method`、`path`（限定 `sell/marketing`、`sell/negotiation`、`sell/recommendation`）
- 示例（刊登推广建议）：`{"ebayUserId":"<实际ebayUserId>","method":"POST","path":"sell/recommendation/v1/find_listing_recommendations","marketplaceId":"EBAY_US","query":{"limit":["10"]},"body":{"listingIds":["<listingId>"]}}`

## 本地解码输出字段

同标准代理输出：`developerProxy`（解码至 `data` 后 `body` 替换为 `"[parsed into data]"`）、`resolvedMethod`、`resolvedPath`、`resolvedQuery`、`marketplaceId`（传站点时）、`transportHttpStatus`、`contentType`、`data`、`dataRaw`（非 JSON/二进制时）、`base64Encoded`、`location`、`etag`、`retryAfter`、`success`。
