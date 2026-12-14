# Threads 接口参考

[返回接口总览](../api.md)

<a id="threads-home"></a>

## 接口：Threads 主页资料（`home`）

### 调用规范

- 基本规则见[公共规则](../api.md#common-rules)。
- LinkFox 请求为 `POST /pangolinfo/social/threads/home`。
- Pangolinfo 上游请求为 `POST /api/v1/social/threads-home`。

### 请求参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `target` | string | 是 | 主页链接。 也可直接传用户名 (可带 @) 最短 1，最长 2048。 |

### 响应结构

根层级字段及成本响应头见[公共响应结构](../api.md#response-envelope)。以下是本操作的 `data` 字段。

| 字段 | 类型 | 说明 |
|------|------|------|
| `data` | object | 该操作的业务结果。 |
| `data.type` | string | 结果或来源对象类型。 取值为 `home`。 |
| `data.profile` | object | 来源定义字段，保留原值。 |
| `data.profile.accountId` | string / number / null | Threads 用户 id。 |
| `data.profile.userId` | string / number / null | Threads 用户 id (同 accountId) |
| `data.profile.igUserId` | string / number / null | 关联的 Instagram 用户 id。 |
| `data.profile.username` | string / null | 用户名。 |
| `data.profile.nickname` | string / null | 显示名, 没有时用用户名。 |
| `data.profile.fullName` | string / null | 全名。 |
| `data.profile.profileUrl` | string | 主页链接。 |
| `data.profile.avatar` | string / null | 头像 (最大尺寸) |
| `data.profile.avatarThumb` | string / null | 头像缩略图。 |
| `data.profile.verified` | boolean | 是否认证。 |
| `data.profile.isVerified` | boolean | 是否认证 (同 verified) |
| `data.profile.isPrivate` | boolean | 是否私密账号。 |
| `data.profile.followersCount` | number / null | 粉丝数。 |
| `data.profile.bio` | string / null | 简介。 |
| `data.profile.biography` | string / null | 简介 (同 bio) |
| `data.profile.contactEmail` | string / null | 从简介里提取的邮箱。 |
| `data.profile.externalLinks` | string[] | 简介外链 (bioLinks 的 url) |
| `data.profile.bioLinks` | object[] | 简介外链详情。 |
| `data.profile.bioLinks[].url` | string / null | 链接。 |
| `data.profile.bioLinks[].lynxUrl` | string / null | Meta 跳转链接。 |
| `data.profile.bioLinks[].linkId` | string / number / null | 链接 id。 |
| `data.profile.bioLinks[].title` | string / null | 链接标题。 |
| `data.profile.bioLinks[].isVerified` | boolean | 是否已验证。 |
| `data.profile.profileTags` | string[] | 主页标签。 |
| `data.profile.hasOnboardedToTextPostApp` | boolean | 是否已开通 Threads。 |
| `data.profile.showTextPostAppBadge` | boolean | 是否显示 Threads 徽章。 |
| `data.profile.targetUrl` | string | 请求的链接。 |
| `data.works` | object[] | 主页首屏帖子。 |
| `data.works[].workId` | string / number / null | 帖子数字主键。 |
| `data.works[].postId` | string / number / null | 帖子数字主键 (同 workId) |
| `data.works[].code` | string | 帖子 shortcode。 |
| `data.works[].workType` | string | 作品类型: 视频 / 图片 / 纯文字。 取值为 `video`、`image`、`post`。 |
| `data.works[].url` | string | 帖子链接。 |
| `data.works[].caption` | string / null | 正文。 |
| `data.works[].content` | string / null | 正文 (同 caption) |
| `data.works[].takenAt` | number / null | 发布时间毫秒时间戳。 |
| `data.works[].publishedAt` | number / null | 发布时间毫秒时间戳 (同 takenAt) |
| `data.works[].takenAtISO` | string / null | 发布时间 ISO。 |
| `data.works[].likes` | number / null | 点赞数。 |
| `data.works[].likeCount` | number / null | 点赞数 (同 likes) |
| `data.works[].replyCount` | number / null | 回复数。 |
| `data.works[].repostCount` | number / null | 转发数。 |
| `data.works[].quoteCount` | number / null | 引用数。 |
| `data.works[].isReply` | boolean | 本身是否一条回复。 |
| `data.works[].hasVideo` | boolean | 是否有视频。 |
| `data.works[].cover` | string / null | 封面 (最大尺寸图片) |
| `data.works[].image` | string / null | 图片 (同 cover) |
| `data.works[].imageWidth` | number / null | 图片宽。 |
| `data.works[].imageHeight` | number / null | 图片高。 |
| `data.works[].videoUrl` | string / null | 视频链接。 |
| `data.works[].accessibilityCaption` | string / null | 无障碍描述。 |
| `data.works[].audience` | string / null | 可见范围 (上游原样, 公开帖通常为 null) |
| `data.works[].shareCount` | number / null | 分享数。 |
| `data.works[].media` | object[] | 媒体列表 (轮播全部展开) |
| `data.works[].media[].type` | string | 媒体类型。 取值为 `image`、`video`。 |
| `data.works[].media[].imageUrl` | string / null | 图片 / 视频封面链接。 |
| `data.works[].media[].videoUrl` | string / null | 视频链接 (图片为 null) |
| `data.works[].media[].width` | number / null | 宽 (px) |
| `data.works[].media[].height` | number / null | 高 (px) |
| `data.works[].media[].accessibilityCaption` | string / null | 无障碍描述 (平台自动生成或作者填写) |
| `data.works[].hashtags` | string[] | 正文话题 (含 #) |
| `data.works[].mentions` | string[] | 正文提及 (含 @) |
| `data.works[].links` | string[] | 正文外链。 |
| `data.works[].linkPreview` | object / null | 外链预览卡片。 没有为 null。 |
| `data.works[].linkPreview.url` | string / null | 链接。 |
| `data.works[].linkPreview.displayUrl` | string / null | 显示用的短域名。 |
| `data.works[].linkPreview.title` | string / null | 卡片标题。 |
| `data.works[].linkPreview.imageUrl` | string / null | 卡片图片。 |
| `data.pagination` | object | 作品分页。 |
| `data.pagination.endCursor` | string / null | 上游下一页游标 (目前没有续取接口, 仅透出) |
| `data.pagination.hasMore` | boolean | 是否还有更多。 |

### 响应码规则

#### 基础规则

- 静态状态和错误恢复见[公共响应码基本规则](../api.md#response-codes)。

#### 业务规则

- 保留响应原有字段及类型。
- Pango 通常按有效主页主体计点。附带的首屏作品以 `billing` 的计量口径为准。

### 请求示例

```json
{
  "target": "https://www.threads.com/@zuck"
}
```

---

<a id="threads-post"></a>

## 接口：Threads 帖子详情（`post`）

### 调用规范

- 基本规则见[公共规则](../api.md#common-rules)。
- LinkFox 请求为 `POST /pangolinfo/social/threads/post`。
- Pangolinfo 上游请求为 `POST /api/v1/social/threads-post`。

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
| `data.poster` | object | 作者。 |
| `data.poster.username` | string / null | 用户名。 |
| `data.poster.fullName` | string / null | 显示名。 |
| `data.poster.avatar` | string / null | 头像。 |
| `data.poster.profileUrl` | string / null | 主页链接。 |
| `data.poster.isVerified` | boolean | 是否认证。 |
| `data.poster.pk` | string / number / null | 用户数字 id。 |
| `data.post` | object | 来源定义字段，保留原值。 |
| `data.post.code` | string | 帖子 shortcode。 |
| `data.post.postUrl` | string / null | 帖子链接。 |
| `data.post.captionText` | string / null | 正文。 |
| `data.post.hashtags` | string[] | 正文话题 (含 #) |
| `data.post.mentions` | string[] | 正文提及 (含 @) |
| `data.post.media` | object[] | 媒体列表 (轮播全部展开) |
| `data.post.media[].type` | string | 媒体类型。 取值为 `image`、`video`。 |
| `data.post.media[].imageUrl` | string / null | 图片 / 视频封面链接。 |
| `data.post.media[].videoUrl` | string / null | 视频链接 (图片为 null) |
| `data.post.media[].width` | number / null | 宽 (px) |
| `data.post.media[].height` | number / null | 高 (px) |
| `data.post.media[].accessibilityCaption` | string / null | 无障碍描述 (平台自动生成或作者填写) |
| `data.post.publishedAt` | object / null | 发布时间 (text 为 ISO) |
| `data.post.publishedAt.text` | string / null | 上游原始时间文本。 |
| `data.post.publishedAt.value` | number / null | 解析后的毫秒时间戳。 解析失败为 null。 |
| `data.post.likes` | number / null | 点赞数。 |
| `data.post.commentsCount` | number / null | 直接回复数。 |
| `data.post.repostsCount` | number / null | 转发数。 |
| `data.post.sharesCount` | number / null | 分享数。 匿名常为 null。 |
| `data.post.quotesCount` | number / null | 引用数。 |
| `data.post.views` | number / null | 浏览数。 |
| `data.post.pk` | string / number / null | 帖子数字主键。 |
| `data.post.isReply` | boolean | 本身是否一条回复。 |
| `data.post.replyTo` | string / null | 被回复的用户名 (isReply 时) |
| `data.post.accessibilityCaption` | string / null | 无障碍描述。 |
| `data.post.linkPreview` | object / null | 外链预览卡片。 没有为 null。 |
| `data.post.linkPreview.url` | string / null | 链接。 |
| `data.post.linkPreview.displayUrl` | string / null | 显示用的短域名。 |
| `data.post.linkPreview.title` | string / null | 卡片标题。 |
| `data.post.linkPreview.imageUrl` | string / null | 卡片图片。 |
| `data.post.links` | string[] | 正文外链。 |
| `data.comments` | object[] | 页面内联的回复, 一次性返回, 没有分页。 条数少于 commentsCount 说明未取全。 |
| `data.comments[].code` | string | 回复帖子 shortcode。 |
| `data.comments[].avatar` | string / null | 回复者头像。 |
| `data.comments[].username` | string / null | 回复者用户名。 |
| `data.comments[].fullName` | string / null | 回复者显示名。 |
| `data.comments[].profileUrl` | string / null | 回复者主页。 |
| `data.comments[].content` | string / null | 回复内容。 |
| `data.comments[].time` | object / null | 回复时间 (text 为 ISO) |
| `data.comments[].time.text` | string / null | 上游原始时间文本。 |
| `data.comments[].time.value` | number / null | 解析后的毫秒时间戳。 解析失败为 null。 |
| `data.comments[].likes` | number / null | 点赞数。 |
| `data.comments[].replyCount` | number | 该回复下的二级回复数 (内容不展开) |
| `data.comments[].replyTo` | string / null | 被回复的用户名。 |
| `data.comments[].isAuthorReply` | boolean | 是否主帖作者的回复。 |
| `data.comments[].pk` | string / number / null | 回复数字主键。 |
| `data.comments[].commentUrl` | string / null | 回复链接。 |
| `data.comments[].authorPk` | string / number / null | 回复者数字 id。 |
| `data.comments[].isVerified` | boolean | 回复者是否认证。 |
| `data.comments[].hashtags` | string[] | 正文话题 (含 #) |
| `data.comments[].mentions` | string[] | 正文提及 (含 @) |
| `data.comments[].media` | object[] | 回复附带的媒体。 |
| `data.comments[].media[].type` | string | 媒体类型。 取值为 `image`、`video`。 |
| `data.comments[].media[].imageUrl` | string / null | 图片 / 视频封面链接。 |
| `data.comments[].media[].videoUrl` | string / null | 视频链接 (图片为 null) |
| `data.comments[].media[].width` | number / null | 宽 (px) |
| `data.comments[].media[].height` | number / null | 高 (px) |
| `data.comments[].media[].accessibilityCaption` | string / null | 无障碍描述 (平台自动生成或作者填写) |
| `data.comments[].links` | string[] | 正文外链。 |

### 响应码规则

#### 基础规则

- 静态状态和错误恢复见[公共响应码基本规则](../api.md#response-codes)。

#### 业务规则

- 回复来自帖子内联数据。该平台这组接口没有独立评论接口或回复翻页能力。
- Pango 通常按一个有效主体计点。附带首屏评论或回复以 `billing` 的计量口径为准。

### 请求示例

```json
{
  "target": "https://www.threads.com/@africanboheme/post/DeK1ANDGbkP/"
}
```

---

<a id="threads-stats"></a>

## 接口：Threads 互动统计（`stats`）

### 调用规范

- 基本规则见[公共规则](../api.md#common-rules)。
- LinkFox 请求为 `POST /pangolinfo/social/threads/stats`。
- Pangolinfo 上游请求为 `POST /api/v1/social/threads-stats`。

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
  "target": "https://www.threads.com/@africanboheme/post/DeK1ANDGbkP/"
}
```
