# Naver Cafe 接口参考

[返回接口总览](../api.md)

<a id="naver-cafe-posts"></a>

## 接口：Naver Cafe 关键词搜帖（`posts`）

### 调用规范

- 基本规则见[公共规则](../api.md#common-rules)。
- LinkFox 请求为 `POST /pangolinfo/social/naver-cafe/posts`。
- Pangolinfo 上游请求为 `POST /api/v1/social/naver-cafe/posts`。

### 请求参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `country` | string | 是 | 仅接受韩国站点 `KR`，输入小写会归一为大写。 |
| `keyword` | string | 是 | 搜索关键词，1–100字符。 最短 1，最长 100。 |
| `page` | integer | 否 | 从1开始。用响应pagination.nextPage续页。汇总仅page=1。 最小值 1，最大值 1020。 |
| `pageSize` | integer | 否 | 韩国站每页帖子数，范围为 1 至 30。省略时由上游采用站点默认值。 |
| `includeComments` | boolean | 否 | 默认true，返回帖子附带评论。 |
| `commentPage` | integer | 否 | 起始评论页，1–20。 最小值 1，最大值 20。 |
| `commentPageSize` | integer | 否 | 每页20或100条，默认100。 取值为 `20`、`100`。 |
| `commentPages` | integer | 否 | 连续采集评论页数，默认1，最多20。从commentPage起。 最小值 1，最大值 20。 |
| `includeNative` | boolean | 否 | 默认true，保留原始平台字段。 |
| `refresh` | boolean | 否 | 默认false。true跳过新鲜缓存。 |
| `allowStale` | boolean | 否 | 默认false。true允许失败时返回旧缓存，meta会注明。 |

### 响应结构

根层级字段及成本响应头见[公共响应结构](../api.md#response-envelope)。以下是本操作的 `data` 字段。

| 字段 | 类型 | 说明 |
|------|------|------|
| `data` | object | 该操作的业务结果。 |
| `data.country` | string | 采集站点国家，不代表评论作者的国家。 |
| `data.pagination` | object | 分页结果，续页时使用 nextPage。 |
| `data.failures` | any[] | 失败条目。需结合 meta.status 判断部分失败。 |
| `data.query` | object | 本次生效的检索参数。 |
| `data.warnings` | string[] | 采集范围及数据口径提示。 |
| `data.totals` | object | 平台报告总量与本次返回数量，口径可能不同。 |
| `data.platform` | string | 平台标识。 |
| `data.sourceUrl` | string | 来源页面地址。 |
| `data.provider` | string | 来源定义字段，保留原值。 |
| `data.meta` | object | 采集状态、缓存信息等元数据。 |
| `data.capturedAt` | string | 本次数据采集时间。 |
| `data.results` | object[] | 本次返回的主体记录数组。 |
| `data.limits` | object | 已验证的搜索及评论分页范围。 |
| `data.pagination.stopReason` | string | 停止采集或分页的原因。 |
| `data.pagination.nextPage` | integer / null | 下一页页码。null 表示结束。 |
| `data.pagination.totalPages` | integer / null | 总页数。未知时为 null。 |
| `data.pagination.pageSize` | integer | 每页记录数。 |
| `data.pagination.upstreamPagesFetched` | integer | 采集的上游分页数。 |
| `data.pagination.hasNext` | boolean | 是否还有下一页。 |
| `data.pagination.page` | integer | 本次页码。 |
| `data.totals.discovered` | integer | 来源定义字段，保留原值。 |
| `data.totals.comments` | integer | 帖子附带的评论及回复。 |
| `data.totals.replies` | integer | 来源返回的回复记录或回复计数。 |
| `data.totals.query` | null | 本次生效的检索参数。 |
| `data.totals.reported` | null | 来源定义字段，保留原值。 |
| `data.totals.returned` | integer | 来源定义字段，保留原值。 |
| `data.totals.selected` | integer | 来源定义字段，保留原值。 |
| `data.meta.cache` | string | 来源返回的缓存状态。 |
| `data.meta.stale` | boolean | 返回内容是否来自过期缓存。 |
| `data.meta.ageSeconds` | integer | 缓存结果的年龄，单位秒。 |
| `data.meta.operationId` | string | 采集操作标识。 |
| `data.meta.upstreamAttempts` | integer | 上游尝试次数。 |
| `data.meta.coalesced` | boolean | 是否复用了同类请求。 |
| `data.meta.status` | string | 采集完成状态。 |
| `data.results[].comments` | object[] | 帖子附带的评论及回复。 |
| `data.results[].commentPagination` | object | 该帖评论分页状态。 |
| `data.results[].author` | string | 作者名称。 |
| `data.results[].articleId` | string | 站点文章 ID。 |
| `data.results[].title` | string / null | 评论或帖子标题，缺失时为 null。 |
| `data.results[].contentHtml` | string | 原始 HTML 正文。展示前须清理不可信 HTML。 |
| `data.results[].readCount` | integer | 来源提供的阅读次数。 |
| `data.results[].content` | string | 正文，保留平台原文。 |
| `data.results[].commentCount` | integer | 来源标注的评论数。 |
| `data.results[].sourceUrl` | string | 来源页面地址。 |
| `data.results[].createdAt` | string / null | 发布时间，保留完整时间。不可用时为 null。 |
| `data.results[].cafe` | object | 帖子所属社区。 |
| `data.results[].native` | object | 平台原始字段。includeNative 控制是否返回。 |
| `data.results[].id` | string | 记录唯一标识。 |
| `data.results[].comments[].createdAt` | string / null | 发布时间，保留完整时间。不可用时为 null。 |
| `data.results[].comments[].deleted` | boolean | 来源标注的删除状态。 |
| `data.results[].comments[].native` | object | 平台原始字段。includeNative 控制是否返回。 |
| `data.results[].comments[].author` | string | 作者名称。 |
| `data.results[].comments[].id` | string | 记录唯一标识。 |
| `data.results[].comments[].type` | string | comment 为评论，reply 为回复。 |
| `data.results[].comments[].photos` | any[] | 保留图片各尺寸的原始对象。 |
| `data.results[].comments[].parentId` | string / null | 所属评论 ID。一级评论为 null。 |
| `data.results[].comments[].content` | string | 正文，保留平台原文。 |
| `data.results[].comments[].updatedAt` | string | 更新时间。 |
| `data.results[].commentPagination.stopReason` | string | 停止采集或分页的原因。 |
| `data.results[].commentPagination.lastPage` | integer | 该次结果到达的最后一页。 |
| `data.results[].commentPagination.nextPage` | integer / null | 下一页页码。null 表示结束。 |
| `data.results[].commentPagination.pagesFetched` | integer | 实际获取的页数。 |
| `data.results[].commentPagination.upstreamHasNext` | boolean | 来源定义字段，保留原值。 |
| `data.results[].commentPagination.totalPages` | integer / null | 总页数。未知时为 null。 |
| `data.results[].commentPagination.pageSize` | integer | 每页记录数。 |
| `data.results[].commentPagination.hasNext` | boolean | 是否还有下一页。 |
| `data.results[].commentPagination.page` | integer | 本次页码。 |
| `data.results[].commentPagination.status` | string | 采集完成状态。 |
| `data.results[].cafe.name` | string | 来源定义字段，保留原值。 |
| `data.results[].cafe.id` | string | 记录唯一标识。 |
| `data.results[].cafe.slug` | string | 来源定义字段，保留原值。 |
| `data.results[].cafe.url` | string | 来源 URL。 |

### 响应码规则

#### 基础规则

- 静态状态和错误恢复见[公共响应码基本规则](../api.md#response-codes)。

#### 业务规则

- 按韩国 Naver Cafe 公开帖检索。`data.pagination.nextPage` 是帖子页码，帖内评论另有分页信息。检查 `data.meta.status`、`data.failures` 和 `data.warnings`，结果可能部分完成。临时需要新数据时可设置 `refresh`，允许旧数据回退时才设置 `allowStale`。
- Pango 按有效帖子主体计点，评论随帖子采集。实际费用以 `pointCost` 为准。

### 请求示例

```json
{
  "country": "KR",
  "keyword": "로보락",
  "pageSize": 1,
  "commentPageSize": 20,
  "page": 1,
  "includeComments": true,
  "commentPage": 1,
  "commentPages": 1
}
```
