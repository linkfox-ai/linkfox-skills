# Facebook 接口参考

[返回接口总览](../api.md)

<a id="facebook-comments"></a>

## 接口：Facebook 评论（`comments`）

### 调用规范

- 基本规则见[公共规则](../api.md#common-rules)。
- LinkFox 请求为 `POST /pangolinfo/social/facebook/comments`。
- Pangolinfo 上游请求为 `POST /api/v1/social/facebook-comments`。

### 请求参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `target` | string | 是 | 帖子链接（不支持直接传 id） 最短 1，最长 2048。 |
| `options` | object | 否 | 该操作支持的分页和筛选参数。 |
| `options.maxPages` | integer | 否 | 每次请求采集的最大页数。默认 1，最大 5。仍有后续时，按对应游标续页。 |
| `options.cursor` | string / null | 否 | 续取评论: 上次输出的 pagination.comments.cursor。 回复模式: 评论输出的 replyCursor, 或上次输出的 pagination.cursor。 首页不给时只在帖子首屏评论里查找。 |
| `options.sort` | string | 否 | 评论排序: top (热门, 默认) / new (最新)。可选值：top / new。 取值为 `top`、`new`。 |
| `options.commentId` | string | 否 | 回复模式: 主评论 id (评论输出的 id) 最短 1。 |

### 响应结构

根层级字段及成本响应头见[公共响应结构](../api.md#response-envelope)。以下是本操作的 `data` 字段。

| 字段 | 类型 | 说明 |
|------|------|------|
| `data` | object | 该操作的业务结果。 |
| `data.type` | string | comments = 评论模式。 replies = 回复模式 (传了 options.commentId) 取值为 `comments`、`replies`。 |
| `data.commentsCount` | number / null | 评论模式: 评论总数。 |
| `data.comments` | object[] | 评论模式: 评论, 与 facebook-post 同形。 |
| `data.comments[].avatar` | string / null | 评论者头像。 |
| `data.comments[].nickname` | string / null | 评论者名字。 |
| `data.comments[].profileUrl` | string / null | 评论者主页。 |
| `data.comments[].timeText` | object / null | 评论时间 (text 为 ISO) |
| `data.comments[].timeText.text` | string / null | 上游原始时间文本。 |
| `data.comments[].timeText.value` | number / null | 解析后的毫秒时间戳。 解析失败为 null。 |
| `data.comments[].content` | string / null | 评论内容。 |
| `data.comments[].mood` | number / null | 评论的回应 (点赞) 数。 0 时为 null。 |
| `data.comments[].id` | string / null | 评论 id (base64)。 回复模式传 options.commentId 用它。 |
| `data.comments[].legacyId` | string / null | 评论数字 id。 |
| `data.comments[].authorId` | string / null | 评论者 id (可能是 pfbid 加密 id) |
| `data.comments[].authorType` | string / null | 评论者类型: User / Page。 |
| `data.comments[].replyCount` | number | 回复数。 |
| `data.comments[].url` | string / null | 评论链接。 |
| `data.comments[].depth` | number | 层级: 0 顶层, 1 回复。 |
| `data.comments[].parentId` | string / null | 父评论 id。 顶层为 null。 |
| `data.comments[].replyCursor` | string / null | 回复首页游标: 回复模式传 options.cursor (与 commentId 一起)。 无回复为 null, 有时效。 |
| `data.commentId` | string | 回复模式: 父评论 id。 |
| `data.replies` | object[] | 回复模式: 回复, 与评论同形。 |
| `data.replies[].avatar` | string / null | 评论者头像。 |
| `data.replies[].nickname` | string / null | 评论者名字。 |
| `data.replies[].profileUrl` | string / null | 评论者主页。 |
| `data.replies[].timeText` | object / null | 评论时间 (text 为 ISO) |
| `data.replies[].timeText.text` | string / null | 上游原始时间文本。 |
| `data.replies[].timeText.value` | number / null | 解析后的毫秒时间戳。 解析失败为 null。 |
| `data.replies[].content` | string / null | 评论内容。 |
| `data.replies[].mood` | number / null | 评论的回应 (点赞) 数。 0 时为 null。 |
| `data.replies[].id` | string / null | 评论 id (base64)。 回复模式传 options.commentId 用它。 |
| `data.replies[].legacyId` | string / null | 评论数字 id。 |
| `data.replies[].authorId` | string / null | 评论者 id (可能是 pfbid 加密 id) |
| `data.replies[].authorType` | string / null | 评论者类型: User / Page。 |
| `data.replies[].replyCount` | number | 回复数。 |
| `data.replies[].url` | string / null | 评论链接。 |
| `data.replies[].depth` | number | 层级: 0 顶层, 1 回复。 |
| `data.replies[].parentId` | string / null | 父评论 id。 顶层为 null。 |
| `data.replies[].replyCursor` | string / null | 回复首页游标: 回复模式传 options.cursor (与 commentId 一起)。 无回复为 null, 有时效。 |
| `data.pagination` | object | 评论模式: {comments: {cursor, hasMore}}。 回复模式: {cursor, hasMore}。 |
| `data.pagination.comments` | object | 来源定义字段，保留原值。 |
| `data.pagination.comments.cursor` | string / null | 下一页游标, 传回 options.cursor 续取。 |
| `data.pagination.comments.hasMore` | boolean | 是否还有更多。 |
| `data.pagination.cursor` | string / null | 下一页游标, 传回 options.cursor 续取。 |
| `data.pagination.hasMore` | boolean | 是否还有更多。 |

### 响应码规则

#### 基础规则

- 静态状态和错误恢复见[公共响应码基本规则](../api.md#response-codes)。

#### 业务规则

- `options.commentId` 可切换到回复模式。主评论和明确请求的回复按实际有效条数计点。续页位置随模式变化，详见 `options.cursor`。评论记录的内部父级 ID 可能与输入视频 ID 口径不同，无法对应时标注归属待核。
- Pango 按本次返回的有效评论或单独请求的有效回复计点。响应里的评论总量不可作为本次成本。

### 请求示例

```json
{
  "target": "https://www.facebook.com/watch/?v=28751926967826750",
  "options": {
    "maxPages": 1
  }
}
```

---

<a id="facebook-home"></a>

## 接口：Facebook 主页资料（`home`）

### 调用规范

- 基本规则见[公共规则](../api.md#common-rules)。
- LinkFox 请求为 `POST /pangolinfo/social/facebook/home`。
- Pangolinfo 上游请求为 `POST /api/v1/social/facebook-home`。

### 请求参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `target` | string | 是 | 主页链接。 也可直接传主页数字 id 或主页名。 最短 1，最长 2048。 |
| `options` | object | 否 | 该操作支持的分页和筛选参数。 |
| `options.includeTransparency` | boolean | 否 | 额外取透明度 tab: 主页创建日期 / 主页 ID / 是否在投广告 / 负责实体。 默认 false。 |

### 响应结构

根层级字段及成本响应头见[公共响应结构](../api.md#response-envelope)。以下是本操作的 `data` 字段。

| 字段 | 类型 | 说明 |
|------|------|------|
| `data` | object | 该操作的业务结果。 |
| `data.type` | string | 结果或来源对象类型。 取值为 `home`。 |
| `data.profile` | object | 来源定义字段，保留原值。 |
| `data.profile.accountId` | string / null | 主页 id。 |
| `data.profile.id` | string / null | 主页 id (同 accountId) |
| `data.profile.nickname` | string / null | 名字。 |
| `data.profile.name` | string / null | 名字 (同 nickname) |
| `data.profile.username` | string / null | 用户名 (vanity, 链接里那段) |
| `data.profile.vanity` | string / null | 用户名。 |
| `data.profile.userId` | string / null | 用户 id。 |
| `data.profile.pageId` | string / null | 公共主页 id (SSR)。 常为 null, 透明度里有 transparency.pageId。 |
| `data.profile.entityId` | string / null | 实体 id。 |
| `data.profile.category` | string / null | 主页类目。 |
| `data.profile.category_name` | string / null | 主页类目 (同 category) |
| `data.profile.verified` | boolean | 是否认证。 |
| `data.profile.isVerified` | boolean | 是否认证 (同 verified) |
| `data.profile.gender` | string / null | 性别 (平台字段, 公共主页也有) |
| `data.profile.bio` | string / null | 简介。 |
| `data.profile.avatar` | string / null | 头像。 |
| `data.profile.cover` | string / null | 封面图。 |
| `data.profile.profileUrl` | string / null | 主页链接。 |
| `data.profile.followersCount` | number / null | 粉丝数。 |
| `data.profile.followingCount` | number / null | 关注数。 |
| `data.profile.friends` | number / null | 好友数 (个人主页) |
| `data.profile.likesCount` | number / null | 点赞数 (公共主页) |
| `data.profile.talkingAboutThis` | number / null | 正在讨论人数。 |
| `data.profile.contactEmail` | string / null | 邮箱。 |
| `data.profile.email` | string / null | 邮箱 (同 contactEmail) |
| `data.profile.externalLinks` | string[] | 外链。 |
| `data.profile.createdTimestamp` | number / null | 页面里第一个 created_time 的毫秒值。 实测多为最近帖子的时间, 不是注册时间 (主页创建日见 transparency.creationDate) |
| `data.profile.work` | string[] | 工作经历 (个人主页简介卡) |
| `data.profile.education` | string[] | 教育经历。 |
| `data.profile.currentCity` | string / null | 现居城市。 |
| `data.profile.hometown` | string / null | 家乡。 |
| `data.profile.relationship` | string / null | 感情状况。 |
| `data.profile.address` | string / null | 地址 (公共主页) |
| `data.profile.phone` | string / null | 电话。 |
| `data.profile.rating` | object / null | 评分 (商家主页) |
| `data.profile.rating.text` | string | 评分原文。 |
| `data.profile.rating.recommendPercent` | number | 推荐率 (%) |
| `data.profile.rating.reviewCount` | number / null | 评价数。 |
| `data.profile.priceRange` | string / null | 价格区间。 |
| `data.profile.businessHours` | string / null | 营业时间。 |
| `data.profile.services` | string[] | 服务项目。 |
| `data.profile.responsibleEntity` | string / null | 负责实体 / 确认的所有者。 |
| `data.profile.otherAccounts` | string[] | 关联的其他账号。 |
| `data.profile.introCards` | object | 简介卡原始文案, 键为卡片类型 (WEBSITE / PROFILE_EMAIL / CONFIRMED_OWNER_LABEL / INFLUENCER_CATEGORY …) |
| `data.profile.targetUrl` | string | 请求的链接。 |
| `data.profile.transparency` | object / null | 主页透明度。 只有 options.includeTransparency 才有, 取不到为 null。 |
| `data.profile.transparency.pageId` | string / null | 公共主页 id。 |
| `data.profile.transparency.creationDate` | object / null | 主页创建日期。 |
| `data.profile.transparency.creationDate.text` | string / null | 上游原始时间文本。 |
| `data.profile.transparency.creationDate.value` | number / null | 解析后的毫秒时间戳。 解析失败为 null。 |
| `data.profile.transparency.adStatus` | string / null | 广告投放状态。 |
| `data.profile.transparency.confirmedOwner` | string / null | 确认的所有者。 |
| `data.profile.transparency.fields` | object | 透明度页全部字段原文, 键为字段类型。 |
| `data.works` | any[] | 恒为空: 匿名拿不到主页帖子列表。 |

### 响应码规则

#### 基础规则

- 静态状态和错误恢复见[公共响应码基本规则](../api.md#response-codes)。

#### 业务规则

- 主要返回主页资料。`works` 为空时仍可使用已返回主页资料。
- Pango 通常按有效主页主体计点。附带的首屏作品以 `billing` 的计量口径为准。

### 请求示例

```json
{
  "target": "https://www.facebook.com/NASA"
}
```

---

<a id="facebook-post"></a>

## 接口：Facebook 帖子或视频详情（`post`）

### 调用规范

- 基本规则见[公共规则](../api.md#common-rules)。
- LinkFox 请求为 `POST /pangolinfo/social/facebook/post`。
- Pangolinfo 上游请求为 `POST /api/v1/social/facebook-post`。

### 请求参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `target` | string | 是 | 帖子链接（支持短链，不支持直接传 id） 最短 1，最长 2048。 |

### 响应结构

根层级字段及成本响应头见[公共响应结构](../api.md#response-envelope)。以下是本操作的 `data` 字段。

| 字段 | 类型 | 说明 |
|------|------|------|
| `data` | object | 该操作的业务结果。 |
| `data.type` | string | 结果或来源对象类型。 取值为 `post`。 |
| `data.poster` | object | 作者。 部分视频 (watch / reel) 匿名拿不到, 全为 null。 |
| `data.poster.nickname` | string / null | 作者名字。 |
| `data.poster.avatar` | string / null | 作者头像。 |
| `data.poster.profileUrl` | string / null | 作者主页。 |
| `data.poster.id` | string / null | 作者 id。 |
| `data.poster.type` | string / null | 作者类型: User / Page。 |
| `data.post` | object | 帖子。 解析失败时只有前 4 个字段。 |
| `data.post.likes` | number / null | 回应总数 (点赞 + 其他表情)。 匿名视频帖常为 null。 |
| `data.post.commentsCount` | number / null | 评论数。 |
| `data.post.views` | number / null | 播放数 (视频)。 非视频为 null。 |
| `data.post.publishedAt` | string / null | 发布时间 ISO (兼容旧格式, 是字符串) |
| `data.post.captionText` | string / null | 正文。 |
| `data.post.postId` | string / null | 帖子 id。 |
| `data.post.url` | string | 请求的链接。 |
| `data.post.createdTime` | number / null | 发布时间毫秒时间戳。 |
| `data.post.shares` | number / null | 分享数。 匿名通常拿不到。 |
| `data.post.plays` | number / null | 播放数 (play_count) |
| `data.post.videoViews` | number / null | 观看数 (video_view_count) |
| `data.post.feedbackId` | string / null | 评论接口用的 feedback id (base64) |
| `data.post.permalink` | string / null | 帖子规范链接。 |
| `data.post.title` | string / null | 标题。 Facebook 帖子一般没有, 为 null。 |
| `data.post.reactions` | object[] | 按表情的回应数 (前几名)。 拿不到为空。 |
| `data.post.reactions[].type` | string / null | 表情类型, 如 Like / Love / Haha。 |
| `data.post.reactions[].count` | number / null | 数量。 |
| `data.post.hashtags` | string[] | 正文话题 (不含 #) |
| `data.post.links` | string[] | 正文外链。 |
| `data.post.attachments` | object[] | 附件 (图片 / 视频 / 链接卡片) |
| `data.post.attachments[].type` | string / null | 附件类型: Video / Photo / ExternalUrl …。 |
| `data.post.attachments[].id` | string / null | 附件 id。 |
| `data.post.attachments[].url` | string / null | 链接。 |
| `data.post.attachments[].thumbnail` | string / null | 缩略图。 |
| `data.post.attachments[].width` | number / null | 宽。 |
| `data.post.attachments[].height` | number / null | 高。 |
| `data.post.video` | object / null | 视频信息。 非视频帖为 null。 |
| `data.post.video.id` | string | 视频 id。 |
| `data.post.video.durationSec` | number / null | 时长 (秒) |
| `data.post.video.width` | number / null | 宽。 |
| `data.post.video.height` | number / null | 高。 |
| `data.post.video.thumbnail` | string / null | 封面。 |
| `data.post.video.sdUrl` | string / null | 标清地址 (有时效) |
| `data.post.video.hdUrl` | string / null | 高清地址 (有时效) |
| `data.post.video.isLive` | boolean | 是否直播。 |
| `data.comments` | object[] | 顶层评论。 |
| `data.comments[].avatar` | string / null | 评论者头像。 |
| `data.comments[].nickname` | string / null | 评论者名字。 |
| `data.comments[].profileUrl` | string / null | 评论者主页。 |
| `data.comments[].timeText` | object / null | 评论时间 (text 为 ISO) |
| `data.comments[].timeText.text` | string / null | 上游原始时间文本。 |
| `data.comments[].timeText.value` | number / null | 解析后的毫秒时间戳。 解析失败为 null。 |
| `data.comments[].content` | string / null | 评论内容。 |
| `data.comments[].mood` | number / null | 评论的回应 (点赞) 数。 0 时为 null。 |
| `data.comments[].id` | string / null | 评论 id (base64)。 回复模式传 options.commentId 用它。 |
| `data.comments[].legacyId` | string / null | 评论数字 id。 |
| `data.comments[].authorId` | string / null | 评论者 id (可能是 pfbid 加密 id) |
| `data.comments[].authorType` | string / null | 评论者类型: User / Page。 |
| `data.comments[].replyCount` | number | 回复数。 |
| `data.comments[].url` | string / null | 评论链接。 |
| `data.comments[].depth` | number | 层级: 0 顶层, 1 回复。 |
| `data.comments[].parentId` | string / null | 父评论 id。 顶层为 null。 |
| `data.comments[].replyCursor` | string / null | 回复首页游标: 回复模式传 options.cursor (与 commentId 一起)。 无回复为 null, 有时效。 |
| `data.pagination` | object | 评论分页。 |
| `data.pagination.comments` | object | 来源定义字段，保留原值。 |
| `data.pagination.comments.cursor` | string / null | 下一页游标, 传回 options.cursor 续取。 |
| `data.pagination.comments.hasMore` | boolean | 是否还有更多。 |

### 响应码规则

#### 基础规则

- 静态状态和错误恢复见[公共响应码基本规则](../api.md#response-codes)。

#### 业务规则

- 详情可同时返回首屏评论。单独翻评论用本平台评论接口。
- Pango 通常按一个有效主体计点。附带首屏评论或回复以 `billing` 的计量口径为准。

### 请求示例

```json
{
  "target": "https://www.facebook.com/watch/?v=28751926967826750"
}
```

---

<a id="facebook-search"></a>

## 接口：Facebook 视频搜索（`search`）

### 调用规范

- 基本规则见[公共规则](../api.md#common-rules)。
- LinkFox 请求为 `POST /pangolinfo/social/facebook/search`。
- Pangolinfo 上游请求为 `POST /api/v1/social/facebook-search`。

### 请求参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `target` | string | 是 | 搜索关键词。 最短 1，最长 2048。 |
| `options` | object | 否 | 该操作支持的分页和筛选参数。 |
| `options.maxPages` | integer | 否 | 每次请求采集的最大页数。默认 1，最大 5。仍有后续时，按对应游标续页。 |
| `options.cursor` | string / null | 否 | 续取: 上次输出的 pagination.cursor。 null + hasMore 表示从首屏重取。 |
| `options.sort` | string | 否 | 排序: relevance (相关性, 默认) / recent (最新)。可选值：relevance / recent。 取值为 `relevance`、`recent`。 |
| `options.timeRange` | string | 否 | 发布时间: all (不限) / day (今天) / week (本周) / month (本月)。 未传保留 URL 筛选。可选值：all / day / week / month。 取值为 `all`、`day`、`week`、`month`。 |

### 响应结构

根层级字段及成本响应头见[公共响应结构](../api.md#response-envelope)。以下是本操作的 `data` 字段。

| 字段 | 类型 | 说明 |
|------|------|------|
| `data` | object | 该操作的业务结果。 |
| `data.query` | string | 搜索关键词。 |
| `data.items` | object[] | 视频搜索结果。 grid 缺少的字段为 null。 |
| `data.items[].videoId` | string | 视频 id。 |
| `data.items[].postId` | string / null | 帖子 id。 |
| `data.items[].storyId` | string / null | 来源定义字段，保留原值。 |
| `data.items[].role` | string / null | 搜索结果角色。 |
| `data.items[].url` | string / null | 视频链接。 |
| `data.items[].message` | string / null | 正文。 |
| `data.items[].owner` | object | 来源定义字段，保留原值。 |
| `data.items[].owner.id` | string / null | 作者 id。 |
| `data.items[].owner.name` | string / null | 作者名字。 |
| `data.items[].owner.type` | string / null | 作者类型。 |
| `data.items[].publishedAt` | object / null | 发布时间。 grid 只有相对时间原文, 毫秒为 null。 |
| `data.items[].publishedAt.text` | string / null | 上游原始时间文本。 |
| `data.items[].publishedAt.value` | number / null | 解析后的毫秒时间戳。 解析失败为 null。 |
| `data.items[].relativeTimeText` | string / null | 相对时间 / 浏览量原文。 |
| `data.items[].durationMs` | number / null | 视频时长, 毫秒。 |
| `data.items[].width` | number / null | 宽。 |
| `data.items[].height` | number / null | 高。 |
| `data.items[].thumbnailUrl` | string / null | 封面。 |
| `data.items[].reactionCount` | number / null | 回应数。 |
| `data.items[].commentCount` | number / null | 评论数。 |
| `data.items[].shareCount` | number / null | 分享数。 |
| `data.items[].viewCount` | number / null | 观看数。 |
| `data.pagination` | object | 来源定义字段，保留原值。 |
| `data.pagination.cursor` | string / null | 传回 options.cursor。 null + hasMore 表示重取首屏, 可能重复。 |
| `data.pagination.hasMore` | boolean | 是否可续取。 |

### 响应码规则

#### 基础规则

- 静态状态和错误恢复见[公共响应码基本规则](../api.md#response-codes)。

#### 业务规则

- 面向视频搜索。结果可能没有完整互动统计。
- Pango 按本次返回的有效搜索结果计点，翻页是独立请求。

### 请求示例

```json
{
  "target": "cat",
  "options": {
    "maxPages": 1
  }
}
```

---

<a id="facebook-stats"></a>

## 接口：Facebook 互动统计（`stats`）

### 调用规范

- 基本规则见[公共规则](../api.md#common-rules)。
- LinkFox 请求为 `POST /pangolinfo/social/facebook/stats`。
- Pangolinfo 上游请求为 `POST /api/v1/social/facebook-stats`。

### 请求参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `target` | string | 是 | 帖子链接（不支持直接传 id） 最短 1，最长 2048。 |

### 响应结构

根层级字段及成本响应头见[公共响应结构](../api.md#response-envelope)。以下是本操作的 `data` 字段。

| 字段 | 类型 | 说明 |
|------|------|------|
| `data` | object | 该操作的业务结果。 |
| `data.type` | string | 结果或来源对象类型。 取值为 `stats`。 |
| `data.url` | string / null | 帖子规范链接。 |
| `data.likes` | number / null | 点赞数。 |
| `data.comments` | number / null | 评论数。 |
| `data.shares` | number / null | 分享数。 |
| `data.reposts` | number / null | 转发数。 |
| `data.views` | number / null | 播放 / 浏览数。 |
| `data.saves` | number / null | 收藏 / 保存数。 |
| `data.publishedAt` | object / null | 发布时间。 |
| `data.publishedAt.text` | string / null | 上游原始时间文本。 |
| `data.publishedAt.value` | number / null | 解析后的毫秒时间戳。 解析失败为 null。 |

### 响应码规则

#### 基础规则

- 静态状态和错误恢复见[公共响应码基本规则](../api.md#response-codes)。

#### 业务规则

- 统计条目以当前平台返回为准。互动计数可为 `null`，保留为未知。
- Pango 通常按一个有效统计对象计点。互动指标缺失或为 `null` 时，保留来源口径。

### 请求示例

```json
{
  "target": "https://www.facebook.com/watch/?v=28751926967826750"
}
```
