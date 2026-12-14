# Trustpilot 接口参考

[返回接口总览](../api.md)

<a id="trustpilot-comments"></a>

## 接口：Trustpilot 评论（`comments`）

### 调用规范

- 基本规则见[公共规则](../api.md#common-rules)。
- LinkFox 请求为 `POST /pangolinfo/social/trustpilot/comments`。
- Pangolinfo 上游请求为 `POST /api/v1/social/trustpilot-comments`。

### 请求参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `target` | string | 是 | Trustpilot 商家页链接，也可直接传商家域名（如 roborock.com.au）或官网任意链接（如 https://www.roborock.com/en） 最短 1，最长 2048。 |
| `options` | object | 否 | 该操作支持的分页和筛选参数。 |
| `options.maxPages` | integer | 否 | 每次请求采集的最大页数。默认 1，最大 5。仍有后续时，按对应游标续页。 |
| `options.cursor` | string / null | 否 | 续取评论: 上次输出的 pagination.comments.cursor。 |
| `options.sort` | string | 否 | 评论排序, 默认 recency (最新) |
| `options.languages` | string | 否 | 评论语言, 如 en / de。 默认 all (全部语言) |
| `options.stars` | integer | 否 | 只要某个星级的评论 (1-5) 最小值 1，最大值 5。 |
| `options.date` | string | 否 | 发布时间范围: last30days / last3months / last6months / last12months。 默认不限。可选值：last30days / last3months / last6months / last12months。 取值为 `last30days`、`last3months`、`last6months`、`last12months`。 |
| `options.topics` | string[] / string | 否 | 评论主题ID，最多10项，多个取交集。接受字符串数组或英文逗号分隔字符串，去除空白与空项。ID来自trustpilot-post返回的post.topics[].id。 |

### 响应结构

根层级字段及成本响应头见[公共响应结构](../api.md#response-envelope)。以下是本操作的 `data` 字段。

| 字段 | 类型 | 说明 |
|------|------|------|
| `data` | object | 该操作的业务结果。 |
| `data.type` | string | 结果或来源对象类型。 取值为 `comments`。 |
| `data.commentsCount` | number / null | 当前筛选下的评论数。 |
| `data.comments` | object[] | 评论, 与 trustpilot-post 同形。 |
| `data.comments[].id` | string | 评论 id。 |
| `data.comments[].url` | string | 评论链接。 |
| `data.comments[].title` | string / null | 评论标题。 |
| `data.comments[].content` | string / null | 评论正文。 |
| `data.comments[].rating` | number / null | 星级 (1-5) |
| `data.comments[].likes` | number / null | 有用数。 |
| `data.comments[].language` | string / null | 语言代码。 |
| `data.comments[].source` | string / null | 来源, 如 Organic / BannerRedirect。 |
| `data.comments[].time` | object / null | 发布时间。 |
| `data.comments[].time.text` | string / null | 上游原始时间文本。 |
| `data.comments[].time.value` | number / null | 解析后的毫秒时间戳。 解析失败为 null。 |
| `data.comments[].experiencedAt` | object / null | 消费日期。 |
| `data.comments[].experiencedAt.text` | string / null | 上游原始时间文本。 |
| `data.comments[].experiencedAt.value` | number / null | 解析后的毫秒时间戳。 解析失败为 null。 |
| `data.comments[].updatedAt` | object / null | 修改时间。 没改过为 null。 |
| `data.comments[].updatedAt.text` | string / null | 上游原始时间文本。 |
| `data.comments[].updatedAt.value` | number / null | 解析后的毫秒时间戳。 解析失败为 null。 |
| `data.comments[].nickname` | string / null | 评论者显示名。 |
| `data.comments[].avatar` | string / null | 评论者头像。 |
| `data.comments[].profileUrl` | string / null | 评论者主页。 |
| `data.comments[].poster` | object | 评论者。 |
| `data.comments[].poster.id` | string / null | 评论者 id。 |
| `data.comments[].poster.countryCode` | string / null | 评论者国家代码。 |
| `data.comments[].poster.reviewsCount` | number / null | 评论者写过的评论数。 |
| `data.comments[].poster.verified` | boolean | 评论者是否认证。 |
| `data.comments[].verification` | object | 评论验证。 |
| `data.comments[].verification.isVerified` | boolean | 是否验证过的评论。 |
| `data.comments[].verification.level` | string / null | 验证级别, 如 invited / not-verified。 |
| `data.comments[].verification.source` | string / null | 验证来源。 |
| `data.comments[].location` | any | 门店 (多门店商家)。 没有为 null。 |
| `data.comments[].productReviews` | any[] | 商品评价 (上游原样) |
| `data.comments[].consumersReviewCountOnSameDomain` | number / null | 评论者对该商家写过的评论数。 |
| `data.comments[].merchantReply` | object / null | 商家回复。 没有为 null。 |
| `data.comments[].merchantReply.content` | string / null | 回复内容。 |
| `data.comments[].merchantReply.time` | object / null | 回复时间。 |
| `data.comments[].merchantReply.time.text` | string / null | 上游原始时间文本。 |
| `data.comments[].merchantReply.time.value` | number / null | 解析后的毫秒时间戳。 解析失败为 null。 |
| `data.comments[].merchantReply.updatedAt` | object / null | 回复修改时间。 |
| `data.comments[].merchantReply.updatedAt.text` | string / null | 上游原始时间文本。 |
| `data.comments[].merchantReply.updatedAt.value` | number / null | 解析后的毫秒时间戳。 解析失败为 null。 |
| `data.pagination` | object | 评论分页。 |
| `data.pagination.comments` | object | 来源定义字段，保留原值。 |
| `data.pagination.comments.cursor` | string / null | 下一页游标, 传回 options.cursor 续取。 到底 (或匿名 10 页上限) 为 null。 |
| `data.pagination.comments.hasMore` | boolean | 是否还有更多。 |

### 响应码规则

#### 基础规则

- 静态状态和错误恢复见[公共响应码基本规则](../api.md#response-codes)。

#### 业务规则

- 按商家读取评价，支持文档内已列出的语言、评级、日期和主题等条件。
- Pango 按本次返回的有效评论或单独请求的有效回复计点。响应里的评论总量不可作为本次成本。

### 请求示例

```json
{
  "target": "https://www.trustpilot.com/review/trustpilot.com",
  "options": {
    "maxPages": 1
  }
}
```

---

<a id="trustpilot-post"></a>

## 接口：Trustpilot 商家资料与首屏评论（`post`）

### 调用规范

- 基本规则见[公共规则](../api.md#common-rules)。
- LinkFox 请求为 `POST /pangolinfo/social/trustpilot/post`。
- Pangolinfo 上游请求为 `POST /api/v1/social/trustpilot-post`。

### 请求参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `target` | string | 是 | Trustpilot 商家页链接，也可直接传商家域名（如 roborock.com.au）或官网任意链接（如 https://www.roborock.com/en） 最短 1，最长 2048。 |
| `options` | object | 否 | 该操作支持的分页和筛选参数。 |
| `options.includeTopics` | boolean | 否 | 是否返回商家热门提及（post 里的热门提及列表），默认 true，不需要时传 false 可以更快返回。 |

### 响应结构

根层级字段及成本响应头见[公共响应结构](../api.md#response-envelope)。以下是本操作的 `data` 字段。

| 字段 | 类型 | 说明 |
|------|------|------|
| `data` | object | 该操作的业务结果。 |
| `data.type` | string | 结果或来源对象类型。 取值为 `post`。 |
| `data.post` | object | 商家资料。 |
| `data.post.id` | string / null | 商家 id (businessUnitId) |
| `data.post.title` | string / null | 商家名。 |
| `data.post.identifyingName` | string / null | 商家域名, 如 trustpilot.com。 |
| `data.post.url` | string / null | Trustpilot 商家页。 |
| `data.post.websiteUrl` | string / null | 商家官网。 |
| `data.post.websiteTitle` | string / null | 官网标题。 |
| `data.post.profileImageUrl` | string / null | 商家 logo。 |
| `data.post.customHeaderUrl` | string / null | 商家页横幅图。 |
| `data.post.trustScore` | number / null | TrustScore (1-5) |
| `data.post.stars` | number / null | 星级 (0.5 一档) |
| `data.post.numberOfReviews` | number / null | 评论总数 (全部语言 / 星级) |
| `data.post.numberOfReviewsLast12Months` | number / null | 近 12 个月评论数。 |
| `data.post.commentsCount` | number / null | languages / stars 筛选下的评论数 (Trustpilot 不按 date / topics 重算) |
| `data.post.ratings` | object / null | 星级分布。 |
| `data.post.ratings.total` | number / null | 总数。 |
| `data.post.ratings.one` | number / null | 1 星。 |
| `data.post.ratings.two` | number / null | 2 星。 |
| `data.post.ratings.three` | number / null | 3 星。 |
| `data.post.ratings.four` | number / null | 4 星。 |
| `data.post.ratings.five` | number / null | 5 星。 |
| `data.post.reviewLanguages` | object[] | 各语言评论数 (options.languages 可选值) |
| `data.post.reviewLanguages[].isoCode` | string / null | 语言代码。 |
| `data.post.reviewLanguages[].reviewCount` | number / null | 评论数。 |
| `data.post.reviewLanguages[].displayName` | string / null | 语言名。 |
| `data.post.categories` | object[] | 类目。 |
| `data.post.categories[].id` | string / null | 类目 id。 |
| `data.post.categories[].name` | string / null | 类目名。 |
| `data.post.categories[].isPrimary` | boolean | 是否主类目。 |
| `data.post.breadcrumb` | any | 类目层级 (上游原样) |
| `data.post.countryCode` | string / null | 商家国家代码。 |
| `data.post.contactInfo` | any | 联系方式: email / phone / address / city / country / zipCode (上游原样) |
| `data.post.isClaimed` | boolean | 商家是否已认领主页。 |
| `data.post.isClosed` | boolean | 是否已关闭。 |
| `data.post.isTemporarilyClosed` | boolean | 是否暂停营业。 |
| `data.post.isMerged` | boolean | 是否已合并到其他商家。 |
| `data.post.isCollectingReviews` | boolean | 是否在主动邀请评论。 |
| `data.post.locationsCount` | number / null | 门店数。 |
| `data.post.verification` | any | 商家认证情况 (上游原样) |
| `data.post.consumerAlerts` | any[] | Trustpilot 对消费者的警示 (上游原样) |
| `data.post.claimedAt` | object / null | 认领时间。 |
| `data.post.claimedAt.text` | string / null | 上游原始时间文本。 |
| `data.post.claimedAt.value` | number / null | 解析后的毫秒时间戳。 解析失败为 null。 |
| `data.post.isUsingPaidFeatures` | boolean | 是否使用付费功能。 |
| `data.post.replyBehavior` | any | 回复情况: averageDaysToReply / replyPercentage / 差评回复数 (上游原样) |
| `data.post.topics` | object[] | 热门提及 (站点 Top mentions, 按热度排序)。 商家级, 不随筛选变化。 |
| `data.post.topics[].id` | string | 提及 id, 传回 options.topics 筛评论。 |
| `data.post.topics[].name` | string / null | 显示名。 |
| `data.comments` | object[] | 评论。 |
| `data.comments[].id` | string | 评论 id。 |
| `data.comments[].url` | string | 评论链接。 |
| `data.comments[].title` | string / null | 评论标题。 |
| `data.comments[].content` | string / null | 评论正文。 |
| `data.comments[].rating` | number / null | 星级 (1-5) |
| `data.comments[].likes` | number / null | 有用数。 |
| `data.comments[].language` | string / null | 语言代码。 |
| `data.comments[].source` | string / null | 来源, 如 Organic / BannerRedirect。 |
| `data.comments[].time` | object / null | 发布时间。 |
| `data.comments[].time.text` | string / null | 上游原始时间文本。 |
| `data.comments[].time.value` | number / null | 解析后的毫秒时间戳。 解析失败为 null。 |
| `data.comments[].experiencedAt` | object / null | 消费日期。 |
| `data.comments[].experiencedAt.text` | string / null | 上游原始时间文本。 |
| `data.comments[].experiencedAt.value` | number / null | 解析后的毫秒时间戳。 解析失败为 null。 |
| `data.comments[].updatedAt` | object / null | 修改时间。 没改过为 null。 |
| `data.comments[].updatedAt.text` | string / null | 上游原始时间文本。 |
| `data.comments[].updatedAt.value` | number / null | 解析后的毫秒时间戳。 解析失败为 null。 |
| `data.comments[].nickname` | string / null | 评论者显示名。 |
| `data.comments[].avatar` | string / null | 评论者头像。 |
| `data.comments[].profileUrl` | string / null | 评论者主页。 |
| `data.comments[].poster` | object | 评论者。 |
| `data.comments[].poster.id` | string / null | 评论者 id。 |
| `data.comments[].poster.countryCode` | string / null | 评论者国家代码。 |
| `data.comments[].poster.reviewsCount` | number / null | 评论者写过的评论数。 |
| `data.comments[].poster.verified` | boolean | 评论者是否认证。 |
| `data.comments[].verification` | object | 评论验证。 |
| `data.comments[].verification.isVerified` | boolean | 是否验证过的评论。 |
| `data.comments[].verification.level` | string / null | 验证级别, 如 invited / not-verified。 |
| `data.comments[].verification.source` | string / null | 验证来源。 |
| `data.comments[].location` | any | 门店 (多门店商家)。 没有为 null。 |
| `data.comments[].productReviews` | any[] | 商品评价 (上游原样) |
| `data.comments[].consumersReviewCountOnSameDomain` | number / null | 评论者对该商家写过的评论数。 |
| `data.comments[].merchantReply` | object / null | 商家回复。 没有为 null。 |
| `data.comments[].merchantReply.content` | string / null | 回复内容。 |
| `data.comments[].merchantReply.time` | object / null | 回复时间。 |
| `data.comments[].merchantReply.time.text` | string / null | 上游原始时间文本。 |
| `data.comments[].merchantReply.time.value` | number / null | 解析后的毫秒时间戳。 解析失败为 null。 |
| `data.comments[].merchantReply.updatedAt` | object / null | 回复修改时间。 |
| `data.comments[].merchantReply.updatedAt.text` | string / null | 上游原始时间文本。 |
| `data.comments[].merchantReply.updatedAt.value` | number / null | 解析后的毫秒时间戳。 解析失败为 null。 |
| `data.pagination` | object | 评论分页。 |
| `data.pagination.comments` | object | 来源定义字段，保留原值。 |
| `data.pagination.comments.cursor` | string / null | 下一页游标, 传回 options.cursor 续取。 到底 (或匿名 10 页上限) 为 null。 |
| `data.pagination.comments.hasMore` | boolean | 是否还有更多。 |

### 响应码规则

#### 基础规则

- 静态状态和错误恢复见[公共响应码基本规则](../api.md#response-codes)。

#### 业务规则

- 目标为商家或商家链接，返回商家资料及首屏评论。
- Pango 通常按一个有效主体计点。附带首屏评论或回复以 `billing` 的计量口径为准。

### 请求示例

```json
{
  "target": "https://www.trustpilot.com/review/trustpilot.com"
}
```

---

<a id="trustpilot-search"></a>

## 接口：Trustpilot 搜索商家（`search`）

### 调用规范

- 基本规则见[公共规则](../api.md#common-rules)。
- LinkFox 请求为 `POST /pangolinfo/social/trustpilot/search`。
- Pangolinfo 上游请求为 `POST /api/v1/social/trustpilot-search`。

### 请求参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `target` | string | 是 | 搜索关键词。 最短 1，最长 2048。 |
| `options` | object | 否 | 该操作支持的分页和筛选参数。 |
| `options.maxPages` | integer | 否 | 每次请求采集的最大页数。默认 1，最大 5。仍有后续时，按对应游标续页。 |
| `options.cursor` | string / null | 否 | 续页: 上次输出的 pagination.cursor。 |
| `options.semantic` | boolean | 否 | 语义搜索 (experiment=semantic_search_enabled), 召回更宽。 默认 false (关键词) |

### 响应结构

根层级字段及成本响应头见[公共响应结构](../api.md#response-envelope)。以下是本操作的 `data` 字段。

| 字段 | 类型 | 说明 |
|------|------|------|
| `data` | object | 该操作的业务结果。 |
| `data.businesses` | object[] | 搜索结果。 |
| `data.businesses[].id` | string / null | 商家 id。 |
| `data.businesses[].name` | string / null | 商家名。 |
| `data.businesses[].identifyingName` | string / null | 商家域名。 |
| `data.businesses[].url` | string / null | Trustpilot 商家页, 可传给 trustpilot-post。 |
| `data.businesses[].trustScore` | number / null | TrustScore。 |
| `data.businesses[].stars` | number / null | 星级。 |
| `data.businesses[].reviewsCount` | number / null | 评论数。 |
| `data.businesses[].location` | any | 地址 (上游原样) |
| `data.businesses[].contact` | any | website / email / phone (上游原样) |
| `data.businesses[].categories` | object[] | 类目。 |
| `data.businesses[].categories[].id` | string / null | 类目 id。 |
| `data.businesses[].categories[].name` | string / null | 类目名。 |
| `data.businesses[].categories[].isPrimary` | boolean | 是否主类目。 |
| `data.businesses[].categories[].isPredicted` | boolean | 是否推测类目。 |
| `data.businesses[].isRecommendedInCategories` | boolean | 是否类目推荐。 |
| `data.businesses[].rank` | number | 结果排名 (从 1 开始) |
| `data.count` | number | 本次返回条数。 |
| `data.query` | string | 搜索词。 |
| `data.searchMode` | string / null | keyword / semantic。 |
| `data.totalResults` | number / null | 结果总数。 |
| `data.pagination` | object | 来源定义字段，保留原值。 |
| `data.pagination.cursor` | string / null | 下一页游标, 传回 options.cursor 续取。 |
| `data.pagination.hasMore` | boolean | 是否还有更多。 |

### 响应码规则

#### 基础规则

- 静态状态和错误恢复见[公共响应码基本规则](../api.md#response-codes)。

#### 业务规则

- 搜索目标是商家，着重核对品牌和站点。
- Pango 按本次返回的有效搜索结果计点，翻页是独立请求。

### 请求示例

```json
{
  "target": "Roborock",
  "options": {
    "maxPages": 1
  }
}
```
