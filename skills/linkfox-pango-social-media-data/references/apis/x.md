# X 接口参考

[返回接口总览](../api.md)

<a id="x-home"></a>

## 接口：X 主页资料（`home`）

### 调用规范

- 基本规则见[公共规则](../api.md#common-rules)。
- LinkFox 请求为 `POST /pangolinfo/social/x/home`。
- Pangolinfo 上游请求为 `POST /api/v1/social/x-home`。

### 请求参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `target` | string | 是 | 主页链接，也可直接传用户名（可带 @） 最短 1，最长 2048。 |

### 响应结构

根层级字段及成本响应头见[公共响应结构](../api.md#response-envelope)。以下是本操作的 `data` 字段。

| 字段 | 类型 | 说明 |
|------|------|------|
| `data` | object | 该操作的业务结果。 |
| `data.type` | string | 结果或来源对象类型。 取值为 `home`。 |
| `data.profile` | object | 资料。 前半为整理后的字段, 后半为 FxTwitter 原始字段原样展开 (上游新增字段也会出现) |
| `data.profile.username` | string / null | 用户名。 |
| `data.profile.screen_name` | string / null | 用户名 (同 username) |
| `data.profile.displayName` | string / null | 显示名。 |
| `data.profile.name` | string / null | 显示名 (同 displayName) |
| `data.profile.bio` | string / null | 简介。 |
| `data.profile.description` | string / null | 简介 (t.co 已展开) |
| `data.profile.avatar` | string / null | 头像。 |
| `data.profile.avatar_url` | string / null | 头像 (同 avatar) |
| `data.profile.profileUrl` | string / null | 主页链接。 |
| `data.profile.url` | string / null | 主页链接 (同 profileUrl) |
| `data.profile.isVerified` | boolean | 是否认证。 |
| `data.profile.verified` | boolean | 是否认证 (同 isVerified) |
| `data.profile.followersCount` | number / null | 粉丝数。 |
| `data.profile.followers_count` | number / null | 粉丝数 (兼容旧键) |
| `data.profile.followingCount` | number / null | 关注数。 |
| `data.profile.friends_count` | number / null | 关注数 (兼容旧键) |
| `data.profile.accountId` | string / null | 用户 id。 |
| `data.profile.id` | string / null | 用户 id (同 accountId) |
| `data.profile.isPrivate` | boolean | 是否锁推。 |
| `data.profile.externalLinks` | object[] | 个人网站。 |
| `data.profile.externalLinks[].url` | string / null | 链接。 |
| `data.profile.externalLinks[].display_url` | string / null | 显示文本。 |
| `data.profile.likesCount` | number / null | 点赞过的帖子数。 |
| `data.profile.mediaCount` | number / null | 媒体帖数。 |
| `data.profile.statusesCount` | number / null | 发帖数。 |
| `data.profile.location` | string / null | 所在地 (用户填写) |
| `data.profile.bannerUrl` | string / null | 横幅图。 |
| `data.profile.joinedAt` | object / null | 注册时间。 |
| `data.profile.joinedAt.text` | string / null | 上游原始时间文本。 |
| `data.profile.joinedAt.value` | number / null | 解析后的毫秒时间戳。 解析失败为 null。 |
| `data.profile.verificationType` | string / null | 认证类型: individual / business / government。 |
| `data.profile.verifiedAt` | string / null | 认证时间。 |
| `data.profile.basedIn` | string / null | 账号所在国家 / 地区 (关于此账号) |
| `data.profile.usernameChanges` | number / null | 用户名修改次数。 |
| `data.profile.followers` | number / null | 粉丝数 (FxTwitter 原始) |
| `data.profile.following` | number / null | 关注数 (FxTwitter 原始) |
| `data.profile.likes` | number / null | 点赞数 (FxTwitter 原始) |
| `data.profile.media_count` | number / null | 媒体帖数 (FxTwitter 原始) |
| `data.profile.statuses` | number / null | 发帖数 (FxTwitter 原始) |
| `data.profile.raw_description` | object / null | 简介原文 (FxTwitter 原始) |
| `data.profile.raw_description.text` | string / null | 简介原文。 |
| `data.profile.raw_description.facets` | any[] | 简介里的链接 / 提及位置。 |
| `data.profile.banner_url` | string / null | 横幅图 (FxTwitter 原始) |
| `data.profile.joined` | string / null | 注册时间原文, 如 Wed Dec 19 20:20:32 +0000 2007。 |
| `data.profile.protected` | boolean | 是否锁推 (FxTwitter 原始) |
| `data.profile.website` | object / null | 个人网站 (FxTwitter 原始) |
| `data.profile.website.url` | string / null | 链接。 |
| `data.profile.website.display_url` | string / null | 显示文本。 |
| `data.profile.verification` | object | 认证信息 (FxTwitter 原始) |
| `data.profile.verification.verified` | boolean | 是否认证。 |
| `data.profile.verification.verified_at` | string / null | 认证时间。 |
| `data.profile.verification.type` | string / null | 认证类型。 |
| `data.profile.type` | string / null | FxTwitter 对象类型, 固定 profile。 |
| `data.profile.about_account` | object | 关于此账号 (FxTwitter 原始) |
| `data.profile.about_account.location_accurate` | boolean | 所在地是否准确。 |
| `data.profile.about_account.based_in` | string / null | 所在国家 / 地区。 |
| `data.profile.about_account.username_changes` | object | 用户名修改记录。 |
| `data.profile.about_account.username_changes.count` | number / null | 修改次数。 |
| `data.profile.about_account.username_changes.last_changed_at` | string / null | 最近修改时间。 |
| `data.works` | object[] | 时间线首页帖子 (含转推) |
| `data.works[].id` | string / null | 帖子 id。 |
| `data.works[].url` | string / null | 帖子链接。 |
| `data.works[].content` | string | 正文 (t.co 短链已展开) |
| `data.works[].rawText` | string / null | 原始正文 (含 t.co 短链) |
| `data.works[].publishedAt` | object / null | 发布时间 (text 为 ISO) |
| `data.works[].publishedAt.text` | string / null | 上游原始时间文本。 |
| `data.works[].publishedAt.value` | number / null | 解析后的毫秒时间戳。 解析失败为 null。 |
| `data.works[].likes` | number / null | 点赞数。 |
| `data.works[].commentsCount` | number / null | 回复数。 |
| `data.works[].reposts` | number / null | 转发数。 |
| `data.works[].quotes` | number / null | 引用数。 |
| `data.works[].bookmarks` | number / null | 书签数。 |
| `data.works[].views` | number / null | 浏览数。 老帖子没有为 null。 |
| `data.works[].lang` | string / null | 语言代码。 |
| `data.works[].possiblySensitive` | boolean | 是否可能含敏感内容。 |
| `data.works[].isNoteTweet` | boolean | 是否长文 (Note Tweet) |
| `data.works[].communityNote` | any | 社区注释 (上游原样)。 没有为 null。 |
| `data.works[].replyingTo` | string / null | 回复的用户名。 不是回复为 null。 |
| `data.works[].replyingToStatus` | string / null | 回复的帖子 id。 |
| `data.works[].source` | string / null | 发布来源客户端。 通常为 null。 |
| `data.works[].media` | object[] | 媒体。 |
| `data.works[].media[].type` | string / null | 媒体类型: photo / video / gif。 |
| `data.works[].media[].id` | string / null | 媒体 id。 |
| `data.works[].media[].url` | string / null | 图片 / 视频链接。 |
| `data.works[].media[].thumbnailUrl` | string / null | 视频封面。 图片为 null。 |
| `data.works[].media[].width` | number / null | 宽 (px) |
| `data.works[].media[].height` | number / null | 高 (px) |
| `data.works[].media[].durationSec` | number / null | 视频时长 (秒)。 图片为 null。 |
| `data.works[].media[].format` | string / null | 视频格式, 如 video/mp4。 图片为 null。 |
| `data.works[].media[].variants` | object[] | 视频各清晰度。 图片为空。 |
| `data.works[].media[].variants[].url` | string / null | 链接。 |
| `data.works[].media[].variants[].container` | string / null | 容器: mp4 / m3u8。 |
| `data.works[].media[].variants[].bitrate` | number / null | 码率。 m3u8 为 null。 |
| `data.works[].mentions` | object[] | 正文里的 @ 提及。 |
| `data.works[].mentions[].username` | string / null | 被提及用户名。 |
| `data.works[].mentions[].id` | string / null | 被提及用户 id。 |
| `data.works[].hashtags` | (string / null)[] | 正文里的话题 (不含 #) |
| `data.works[].urls` | object[] | 正文里的链接。 |
| `data.works[].urls[].url` | string / null | 完整链接。 |
| `data.works[].urls[].display` | string / null | 显示文本。 |
| `data.works[].repostedBy` | object / null | 时间线里的转推: 转发者。 原创为 null。 |
| `data.works[].repostedBy.nickname` | string / null | 显示名, 没有时用用户名。 |
| `data.works[].repostedBy.username` | string / null | 用户名 (@ 后面那段) |
| `data.works[].repostedBy.avatar` | string / null | 头像。 |
| `data.works[].repostedBy.profileUrl` | string / null | 主页链接。 |
| `data.works[].repostedBy.id` | string / null | 用户 id。 |
| `data.works[].repostedBy.verified` | boolean | 是否认证 (蓝标 / 金标 / 灰标) |
| `data.works[].repostedBy.verificationType` | string / null | 认证类型: individual / business / government。 未认证为 null。 |
| `data.works[].repostedBy.followersCount` | number / null | 粉丝数。 转发者信息里为 null。 |
| `data.works[].repostedBy.followingCount` | number / null | 关注数。 转发者信息里为 null。 |
| `data.works[].repostedBy.protected` | boolean | 是否锁推 (私密) |
| `data.works[].quote` | object / null | 引用的帖子 (字段同本帖, 另带 poster)。 没有为 null。 |
| `data.works[].quote.id` | string / null | 帖子 id。 |
| `data.works[].quote.url` | string / null | 帖子链接。 |
| `data.works[].quote.content` | string | 正文 (t.co 短链已展开) |
| `data.works[].quote.rawText` | string / null | 原始正文 (含 t.co 短链) |
| `data.works[].quote.publishedAt` | object / null | 发布时间 (text 为 ISO) |
| `data.works[].quote.publishedAt.text` | string / null | 上游原始时间文本。 |
| `data.works[].quote.publishedAt.value` | number / null | 解析后的毫秒时间戳。 解析失败为 null。 |
| `data.works[].quote.likes` | number / null | 点赞数。 |
| `data.works[].quote.commentsCount` | number / null | 回复数。 |
| `data.works[].quote.reposts` | number / null | 转发数。 |
| `data.works[].quote.quotes` | number / null | 引用数。 |
| `data.works[].quote.bookmarks` | number / null | 书签数。 |
| `data.works[].quote.views` | number / null | 浏览数。 老帖子没有为 null。 |
| `data.works[].quote.lang` | string / null | 语言代码。 |
| `data.works[].quote.possiblySensitive` | boolean | 是否可能含敏感内容。 |
| `data.works[].quote.isNoteTweet` | boolean | 是否长文 (Note Tweet) |
| `data.works[].quote.communityNote` | any | 社区注释 (上游原样)。 没有为 null。 |
| `data.works[].quote.replyingTo` | string / null | 回复的用户名。 不是回复为 null。 |
| `data.works[].quote.replyingToStatus` | string / null | 回复的帖子 id。 |
| `data.works[].quote.source` | string / null | 发布来源客户端。 通常为 null。 |
| `data.works[].quote.media` | object[] | 媒体。 |
| `data.works[].quote.media[].type` | string / null | 媒体类型: photo / video / gif。 |
| `data.works[].quote.media[].id` | string / null | 媒体 id。 |
| `data.works[].quote.media[].url` | string / null | 图片 / 视频链接。 |
| `data.works[].quote.media[].thumbnailUrl` | string / null | 视频封面。 图片为 null。 |
| `data.works[].quote.media[].width` | number / null | 宽 (px) |
| `data.works[].quote.media[].height` | number / null | 高 (px) |
| `data.works[].quote.media[].durationSec` | number / null | 视频时长 (秒)。 图片为 null。 |
| `data.works[].quote.media[].format` | string / null | 视频格式, 如 video/mp4。 图片为 null。 |
| `data.works[].quote.media[].variants` | object[] | 视频各清晰度。 图片为空。 |
| `data.works[].quote.media[].variants[].url` | string / null | 链接。 |
| `data.works[].quote.media[].variants[].container` | string / null | 容器: mp4 / m3u8。 |
| `data.works[].quote.media[].variants[].bitrate` | number / null | 码率。 m3u8 为 null。 |
| `data.works[].quote.mentions` | object[] | 正文里的 @ 提及。 |
| `data.works[].quote.mentions[].username` | string / null | 被提及用户名。 |
| `data.works[].quote.mentions[].id` | string / null | 被提及用户 id。 |
| `data.works[].quote.hashtags` | (string / null)[] | 正文里的话题 (不含 #) |
| `data.works[].quote.urls` | object[] | 正文里的链接。 |
| `data.works[].quote.urls[].url` | string / null | 完整链接。 |
| `data.works[].quote.urls[].display` | string / null | 显示文本。 |
| `data.works[].quote.repostedBy` | object / null | 时间线里的转推: 转发者。 原创为 null。 |
| `data.works[].quote.repostedBy.nickname` | string / null | 显示名, 没有时用用户名。 |
| `data.works[].quote.repostedBy.username` | string / null | 用户名 (@ 后面那段) |
| `data.works[].quote.repostedBy.avatar` | string / null | 头像。 |
| `data.works[].quote.repostedBy.profileUrl` | string / null | 主页链接。 |
| `data.works[].quote.repostedBy.id` | string / null | 用户 id。 |
| `data.works[].quote.repostedBy.verified` | boolean | 是否认证 (蓝标 / 金标 / 灰标) |
| `data.works[].quote.repostedBy.verificationType` | string / null | 认证类型: individual / business / government。 未认证为 null。 |
| `data.works[].quote.repostedBy.followersCount` | number / null | 粉丝数。 转发者信息里为 null。 |
| `data.works[].quote.repostedBy.followingCount` | number / null | 关注数。 转发者信息里为 null。 |
| `data.works[].quote.repostedBy.protected` | boolean | 是否锁推 (私密) |
| `data.works[].quote.quote` | any | 引用帖里的引用 (同形) |
| `data.works[].quote.poster` | object | 来源定义字段，保留原值。 |
| `data.works[].quote.poster.nickname` | string / null | 显示名, 没有时用用户名。 |
| `data.works[].quote.poster.username` | string / null | 用户名 (@ 后面那段) |
| `data.works[].quote.poster.avatar` | string / null | 头像。 |
| `data.works[].quote.poster.profileUrl` | string / null | 主页链接。 |
| `data.works[].quote.poster.id` | string / null | 用户 id。 |
| `data.works[].quote.poster.verified` | boolean | 是否认证 (蓝标 / 金标 / 灰标) |
| `data.works[].quote.poster.verificationType` | string / null | 认证类型: individual / business / government。 未认证为 null。 |
| `data.works[].quote.poster.followersCount` | number / null | 粉丝数。 转发者信息里为 null。 |
| `data.works[].quote.poster.followingCount` | number / null | 关注数。 转发者信息里为 null。 |
| `data.works[].quote.poster.protected` | boolean | 是否锁推 (私密) |
| `data.works[].poster` | object | 作者 (转推时为原帖作者) |
| `data.works[].poster.nickname` | string / null | 显示名, 没有时用用户名。 |
| `data.works[].poster.username` | string / null | 用户名 (@ 后面那段) |
| `data.works[].poster.avatar` | string / null | 头像。 |
| `data.works[].poster.profileUrl` | string / null | 主页链接。 |
| `data.works[].poster.id` | string / null | 用户 id。 |
| `data.works[].poster.verified` | boolean | 是否认证 (蓝标 / 金标 / 灰标) |
| `data.works[].poster.verificationType` | string / null | 认证类型: individual / business / government。 未认证为 null。 |
| `data.works[].poster.followersCount` | number / null | 粉丝数。 转发者信息里为 null。 |
| `data.works[].poster.followingCount` | number / null | 关注数。 转发者信息里为 null。 |
| `data.works[].poster.protected` | boolean | 是否锁推 (私密) |
| `data.pagination` | object | 作品分页。 |
| `data.pagination.cursor` | string / null | 下一页游标, 传回 options.cursor 续取。 |
| `data.pagination.hasMore` | boolean | 是否还有更多。 |

### 响应码规则

#### 基础规则

- 静态状态和错误恢复见[公共响应码基本规则](../api.md#response-codes)。

#### 业务规则

- 可一并返回首屏时间线。继续获取时间线用作品接口。
- Pango 通常按有效主页主体计点。附带的首屏作品以 `billing` 的计量口径为准。

### 请求示例

```json
{
  "target": "https://x.com/nasa"
}
```

---

<a id="x-post"></a>

## 接口：X 帖子详情（`post`）

### 调用规范

- 基本规则见[公共规则](../api.md#common-rules)。
- LinkFox 请求为 `POST /pangolinfo/social/x/post`。
- Pangolinfo 上游请求为 `POST /api/v1/social/x-post`。

### 请求参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `target` | string | 是 | 帖子链接，也可直接传帖子 id（纯数字，如 20） 最短 1，最长 2048。 |

### 响应结构

根层级字段及成本响应头见[公共响应结构](../api.md#response-envelope)。以下是本操作的 `data` 字段。

| 字段 | 类型 | 说明 |
|------|------|------|
| `data` | object | 该操作的业务结果。 |
| `data.type` | string | 结果或来源对象类型。 取值为 `post`。 |
| `data.poster` | object | 作者。 |
| `data.poster.nickname` | string / null | 显示名, 没有时用用户名。 |
| `data.poster.username` | string / null | 用户名 (@ 后面那段) |
| `data.poster.avatar` | string / null | 头像。 |
| `data.poster.profileUrl` | string / null | 主页链接。 |
| `data.poster.id` | string / null | 用户 id。 |
| `data.poster.verified` | boolean | 是否认证 (蓝标 / 金标 / 灰标) |
| `data.poster.verificationType` | string / null | 认证类型: individual / business / government。 未认证为 null。 |
| `data.poster.followersCount` | number / null | 粉丝数。 转发者信息里为 null。 |
| `data.poster.followingCount` | number / null | 关注数。 转发者信息里为 null。 |
| `data.poster.protected` | boolean | 是否锁推 (私密) |
| `data.post` | object | 来源定义字段，保留原值。 |
| `data.post.id` | string / null | 帖子 id。 |
| `data.post.url` | string / null | 帖子链接。 |
| `data.post.content` | string | 正文 (t.co 短链已展开) |
| `data.post.rawText` | string / null | 原始正文 (含 t.co 短链) |
| `data.post.publishedAt` | object / null | 发布时间 (text 为 ISO) |
| `data.post.publishedAt.text` | string / null | 上游原始时间文本。 |
| `data.post.publishedAt.value` | number / null | 解析后的毫秒时间戳。 解析失败为 null。 |
| `data.post.likes` | number / null | 点赞数。 |
| `data.post.commentsCount` | number / null | 回复数。 |
| `data.post.reposts` | number / null | 转发数。 |
| `data.post.quotes` | number / null | 引用数。 |
| `data.post.bookmarks` | number / null | 书签数。 |
| `data.post.views` | number / null | 浏览数。 老帖子没有为 null。 |
| `data.post.lang` | string / null | 语言代码。 |
| `data.post.possiblySensitive` | boolean | 是否可能含敏感内容。 |
| `data.post.isNoteTweet` | boolean | 是否长文 (Note Tweet) |
| `data.post.communityNote` | any | 社区注释 (上游原样)。 没有为 null。 |
| `data.post.replyingTo` | string / null | 回复的用户名。 不是回复为 null。 |
| `data.post.replyingToStatus` | string / null | 回复的帖子 id。 |
| `data.post.source` | string / null | 发布来源客户端。 通常为 null。 |
| `data.post.media` | object[] | 媒体。 |
| `data.post.media[].type` | string / null | 媒体类型: photo / video / gif。 |
| `data.post.media[].id` | string / null | 媒体 id。 |
| `data.post.media[].url` | string / null | 图片 / 视频链接。 |
| `data.post.media[].thumbnailUrl` | string / null | 视频封面。 图片为 null。 |
| `data.post.media[].width` | number / null | 宽 (px) |
| `data.post.media[].height` | number / null | 高 (px) |
| `data.post.media[].durationSec` | number / null | 视频时长 (秒)。 图片为 null。 |
| `data.post.media[].format` | string / null | 视频格式, 如 video/mp4。 图片为 null。 |
| `data.post.media[].variants` | object[] | 视频各清晰度。 图片为空。 |
| `data.post.media[].variants[].url` | string / null | 链接。 |
| `data.post.media[].variants[].container` | string / null | 容器: mp4 / m3u8。 |
| `data.post.media[].variants[].bitrate` | number / null | 码率。 m3u8 为 null。 |
| `data.post.mentions` | object[] | 正文里的 @ 提及。 |
| `data.post.mentions[].username` | string / null | 被提及用户名。 |
| `data.post.mentions[].id` | string / null | 被提及用户 id。 |
| `data.post.hashtags` | (string / null)[] | 正文里的话题 (不含 #) |
| `data.post.urls` | object[] | 正文里的链接。 |
| `data.post.urls[].url` | string / null | 完整链接。 |
| `data.post.urls[].display` | string / null | 显示文本。 |
| `data.post.repostedBy` | object / null | 时间线里的转推: 转发者。 原创为 null。 |
| `data.post.repostedBy.nickname` | string / null | 显示名, 没有时用用户名。 |
| `data.post.repostedBy.username` | string / null | 用户名 (@ 后面那段) |
| `data.post.repostedBy.avatar` | string / null | 头像。 |
| `data.post.repostedBy.profileUrl` | string / null | 主页链接。 |
| `data.post.repostedBy.id` | string / null | 用户 id。 |
| `data.post.repostedBy.verified` | boolean | 是否认证 (蓝标 / 金标 / 灰标) |
| `data.post.repostedBy.verificationType` | string / null | 认证类型: individual / business / government。 未认证为 null。 |
| `data.post.repostedBy.followersCount` | number / null | 粉丝数。 转发者信息里为 null。 |
| `data.post.repostedBy.followingCount` | number / null | 关注数。 转发者信息里为 null。 |
| `data.post.repostedBy.protected` | boolean | 是否锁推 (私密) |
| `data.post.quote` | object / null | 引用的帖子 (字段同本帖, 另带 poster)。 没有为 null。 |
| `data.post.quote.id` | string / null | 帖子 id。 |
| `data.post.quote.url` | string / null | 帖子链接。 |
| `data.post.quote.content` | string | 正文 (t.co 短链已展开) |
| `data.post.quote.rawText` | string / null | 原始正文 (含 t.co 短链) |
| `data.post.quote.publishedAt` | object / null | 发布时间 (text 为 ISO) |
| `data.post.quote.publishedAt.text` | string / null | 上游原始时间文本。 |
| `data.post.quote.publishedAt.value` | number / null | 解析后的毫秒时间戳。 解析失败为 null。 |
| `data.post.quote.likes` | number / null | 点赞数。 |
| `data.post.quote.commentsCount` | number / null | 回复数。 |
| `data.post.quote.reposts` | number / null | 转发数。 |
| `data.post.quote.quotes` | number / null | 引用数。 |
| `data.post.quote.bookmarks` | number / null | 书签数。 |
| `data.post.quote.views` | number / null | 浏览数。 老帖子没有为 null。 |
| `data.post.quote.lang` | string / null | 语言代码。 |
| `data.post.quote.possiblySensitive` | boolean | 是否可能含敏感内容。 |
| `data.post.quote.isNoteTweet` | boolean | 是否长文 (Note Tweet) |
| `data.post.quote.communityNote` | any | 社区注释 (上游原样)。 没有为 null。 |
| `data.post.quote.replyingTo` | string / null | 回复的用户名。 不是回复为 null。 |
| `data.post.quote.replyingToStatus` | string / null | 回复的帖子 id。 |
| `data.post.quote.source` | string / null | 发布来源客户端。 通常为 null。 |
| `data.post.quote.media` | object[] | 媒体。 |
| `data.post.quote.media[].type` | string / null | 媒体类型: photo / video / gif。 |
| `data.post.quote.media[].id` | string / null | 媒体 id。 |
| `data.post.quote.media[].url` | string / null | 图片 / 视频链接。 |
| `data.post.quote.media[].thumbnailUrl` | string / null | 视频封面。 图片为 null。 |
| `data.post.quote.media[].width` | number / null | 宽 (px) |
| `data.post.quote.media[].height` | number / null | 高 (px) |
| `data.post.quote.media[].durationSec` | number / null | 视频时长 (秒)。 图片为 null。 |
| `data.post.quote.media[].format` | string / null | 视频格式, 如 video/mp4。 图片为 null。 |
| `data.post.quote.media[].variants` | object[] | 视频各清晰度。 图片为空。 |
| `data.post.quote.media[].variants[].url` | string / null | 链接。 |
| `data.post.quote.media[].variants[].container` | string / null | 容器: mp4 / m3u8。 |
| `data.post.quote.media[].variants[].bitrate` | number / null | 码率。 m3u8 为 null。 |
| `data.post.quote.mentions` | object[] | 正文里的 @ 提及。 |
| `data.post.quote.mentions[].username` | string / null | 被提及用户名。 |
| `data.post.quote.mentions[].id` | string / null | 被提及用户 id。 |
| `data.post.quote.hashtags` | (string / null)[] | 正文里的话题 (不含 #) |
| `data.post.quote.urls` | object[] | 正文里的链接。 |
| `data.post.quote.urls[].url` | string / null | 完整链接。 |
| `data.post.quote.urls[].display` | string / null | 显示文本。 |
| `data.post.quote.repostedBy` | object / null | 时间线里的转推: 转发者。 原创为 null。 |
| `data.post.quote.repostedBy.nickname` | string / null | 显示名, 没有时用用户名。 |
| `data.post.quote.repostedBy.username` | string / null | 用户名 (@ 后面那段) |
| `data.post.quote.repostedBy.avatar` | string / null | 头像。 |
| `data.post.quote.repostedBy.profileUrl` | string / null | 主页链接。 |
| `data.post.quote.repostedBy.id` | string / null | 用户 id。 |
| `data.post.quote.repostedBy.verified` | boolean | 是否认证 (蓝标 / 金标 / 灰标) |
| `data.post.quote.repostedBy.verificationType` | string / null | 认证类型: individual / business / government。 未认证为 null。 |
| `data.post.quote.repostedBy.followersCount` | number / null | 粉丝数。 转发者信息里为 null。 |
| `data.post.quote.repostedBy.followingCount` | number / null | 关注数。 转发者信息里为 null。 |
| `data.post.quote.repostedBy.protected` | boolean | 是否锁推 (私密) |
| `data.post.quote.quote` | any | 引用帖里的引用 (同形) |
| `data.post.quote.poster` | object | 来源定义字段，保留原值。 |
| `data.post.quote.poster.nickname` | string / null | 显示名, 没有时用用户名。 |
| `data.post.quote.poster.username` | string / null | 用户名 (@ 后面那段) |
| `data.post.quote.poster.avatar` | string / null | 头像。 |
| `data.post.quote.poster.profileUrl` | string / null | 主页链接。 |
| `data.post.quote.poster.id` | string / null | 用户 id。 |
| `data.post.quote.poster.verified` | boolean | 是否认证 (蓝标 / 金标 / 灰标) |
| `data.post.quote.poster.verificationType` | string / null | 认证类型: individual / business / government。 未认证为 null。 |
| `data.post.quote.poster.followersCount` | number / null | 粉丝数。 转发者信息里为 null。 |
| `data.post.quote.poster.followingCount` | number / null | 关注数。 转发者信息里为 null。 |
| `data.post.quote.poster.protected` | boolean | 是否锁推 (私密) |
| `data.thread` | object[] | 作者自己的连续推文 (含本帖), 按时间顺序。 |
| `data.thread[].id` | string / null | 帖子 id。 |
| `data.thread[].url` | string / null | 帖子链接。 |
| `data.thread[].content` | string | 正文 (t.co 短链已展开) |
| `data.thread[].rawText` | string / null | 原始正文 (含 t.co 短链) |
| `data.thread[].publishedAt` | object / null | 发布时间 (text 为 ISO) |
| `data.thread[].publishedAt.text` | string / null | 上游原始时间文本。 |
| `data.thread[].publishedAt.value` | number / null | 解析后的毫秒时间戳。 解析失败为 null。 |
| `data.thread[].likes` | number / null | 点赞数。 |
| `data.thread[].commentsCount` | number / null | 回复数。 |
| `data.thread[].reposts` | number / null | 转发数。 |
| `data.thread[].quotes` | number / null | 引用数。 |
| `data.thread[].bookmarks` | number / null | 书签数。 |
| `data.thread[].views` | number / null | 浏览数。 老帖子没有为 null。 |
| `data.thread[].lang` | string / null | 语言代码。 |
| `data.thread[].possiblySensitive` | boolean | 是否可能含敏感内容。 |
| `data.thread[].isNoteTweet` | boolean | 是否长文 (Note Tweet) |
| `data.thread[].communityNote` | any | 社区注释 (上游原样)。 没有为 null。 |
| `data.thread[].replyingTo` | string / null | 回复的用户名。 不是回复为 null。 |
| `data.thread[].replyingToStatus` | string / null | 回复的帖子 id。 |
| `data.thread[].source` | string / null | 发布来源客户端。 通常为 null。 |
| `data.thread[].media` | object[] | 媒体。 |
| `data.thread[].media[].type` | string / null | 媒体类型: photo / video / gif。 |
| `data.thread[].media[].id` | string / null | 媒体 id。 |
| `data.thread[].media[].url` | string / null | 图片 / 视频链接。 |
| `data.thread[].media[].thumbnailUrl` | string / null | 视频封面。 图片为 null。 |
| `data.thread[].media[].width` | number / null | 宽 (px) |
| `data.thread[].media[].height` | number / null | 高 (px) |
| `data.thread[].media[].durationSec` | number / null | 视频时长 (秒)。 图片为 null。 |
| `data.thread[].media[].format` | string / null | 视频格式, 如 video/mp4。 图片为 null。 |
| `data.thread[].media[].variants` | object[] | 视频各清晰度。 图片为空。 |
| `data.thread[].media[].variants[].url` | string / null | 链接。 |
| `data.thread[].media[].variants[].container` | string / null | 容器: mp4 / m3u8。 |
| `data.thread[].media[].variants[].bitrate` | number / null | 码率。 m3u8 为 null。 |
| `data.thread[].mentions` | object[] | 正文里的 @ 提及。 |
| `data.thread[].mentions[].username` | string / null | 被提及用户名。 |
| `data.thread[].mentions[].id` | string / null | 被提及用户 id。 |
| `data.thread[].hashtags` | (string / null)[] | 正文里的话题 (不含 #) |
| `data.thread[].urls` | object[] | 正文里的链接。 |
| `data.thread[].urls[].url` | string / null | 完整链接。 |
| `data.thread[].urls[].display` | string / null | 显示文本。 |
| `data.thread[].repostedBy` | object / null | 时间线里的转推: 转发者。 原创为 null。 |
| `data.thread[].repostedBy.nickname` | string / null | 显示名, 没有时用用户名。 |
| `data.thread[].repostedBy.username` | string / null | 用户名 (@ 后面那段) |
| `data.thread[].repostedBy.avatar` | string / null | 头像。 |
| `data.thread[].repostedBy.profileUrl` | string / null | 主页链接。 |
| `data.thread[].repostedBy.id` | string / null | 用户 id。 |
| `data.thread[].repostedBy.verified` | boolean | 是否认证 (蓝标 / 金标 / 灰标) |
| `data.thread[].repostedBy.verificationType` | string / null | 认证类型: individual / business / government。 未认证为 null。 |
| `data.thread[].repostedBy.followersCount` | number / null | 粉丝数。 转发者信息里为 null。 |
| `data.thread[].repostedBy.followingCount` | number / null | 关注数。 转发者信息里为 null。 |
| `data.thread[].repostedBy.protected` | boolean | 是否锁推 (私密) |
| `data.thread[].quote` | object / null | 引用的帖子 (字段同本帖, 另带 poster)。 没有为 null。 |
| `data.thread[].quote.id` | string / null | 帖子 id。 |
| `data.thread[].quote.url` | string / null | 帖子链接。 |
| `data.thread[].quote.content` | string | 正文 (t.co 短链已展开) |
| `data.thread[].quote.rawText` | string / null | 原始正文 (含 t.co 短链) |
| `data.thread[].quote.publishedAt` | object / null | 发布时间 (text 为 ISO) |
| `data.thread[].quote.publishedAt.text` | string / null | 上游原始时间文本。 |
| `data.thread[].quote.publishedAt.value` | number / null | 解析后的毫秒时间戳。 解析失败为 null。 |
| `data.thread[].quote.likes` | number / null | 点赞数。 |
| `data.thread[].quote.commentsCount` | number / null | 回复数。 |
| `data.thread[].quote.reposts` | number / null | 转发数。 |
| `data.thread[].quote.quotes` | number / null | 引用数。 |
| `data.thread[].quote.bookmarks` | number / null | 书签数。 |
| `data.thread[].quote.views` | number / null | 浏览数。 老帖子没有为 null。 |
| `data.thread[].quote.lang` | string / null | 语言代码。 |
| `data.thread[].quote.possiblySensitive` | boolean | 是否可能含敏感内容。 |
| `data.thread[].quote.isNoteTweet` | boolean | 是否长文 (Note Tweet) |
| `data.thread[].quote.communityNote` | any | 社区注释 (上游原样)。 没有为 null。 |
| `data.thread[].quote.replyingTo` | string / null | 回复的用户名。 不是回复为 null。 |
| `data.thread[].quote.replyingToStatus` | string / null | 回复的帖子 id。 |
| `data.thread[].quote.source` | string / null | 发布来源客户端。 通常为 null。 |
| `data.thread[].quote.media` | object[] | 媒体。 |
| `data.thread[].quote.media[].type` | string / null | 媒体类型: photo / video / gif。 |
| `data.thread[].quote.media[].id` | string / null | 媒体 id。 |
| `data.thread[].quote.media[].url` | string / null | 图片 / 视频链接。 |
| `data.thread[].quote.media[].thumbnailUrl` | string / null | 视频封面。 图片为 null。 |
| `data.thread[].quote.media[].width` | number / null | 宽 (px) |
| `data.thread[].quote.media[].height` | number / null | 高 (px) |
| `data.thread[].quote.media[].durationSec` | number / null | 视频时长 (秒)。 图片为 null。 |
| `data.thread[].quote.media[].format` | string / null | 视频格式, 如 video/mp4。 图片为 null。 |
| `data.thread[].quote.media[].variants` | object[] | 视频各清晰度。 图片为空。 |
| `data.thread[].quote.media[].variants[].url` | string / null | 链接。 |
| `data.thread[].quote.media[].variants[].container` | string / null | 容器: mp4 / m3u8。 |
| `data.thread[].quote.media[].variants[].bitrate` | number / null | 码率。 m3u8 为 null。 |
| `data.thread[].quote.mentions` | object[] | 正文里的 @ 提及。 |
| `data.thread[].quote.mentions[].username` | string / null | 被提及用户名。 |
| `data.thread[].quote.mentions[].id` | string / null | 被提及用户 id。 |
| `data.thread[].quote.hashtags` | (string / null)[] | 正文里的话题 (不含 #) |
| `data.thread[].quote.urls` | object[] | 正文里的链接。 |
| `data.thread[].quote.urls[].url` | string / null | 完整链接。 |
| `data.thread[].quote.urls[].display` | string / null | 显示文本。 |
| `data.thread[].quote.repostedBy` | object / null | 时间线里的转推: 转发者。 原创为 null。 |
| `data.thread[].quote.repostedBy.nickname` | string / null | 显示名, 没有时用用户名。 |
| `data.thread[].quote.repostedBy.username` | string / null | 用户名 (@ 后面那段) |
| `data.thread[].quote.repostedBy.avatar` | string / null | 头像。 |
| `data.thread[].quote.repostedBy.profileUrl` | string / null | 主页链接。 |
| `data.thread[].quote.repostedBy.id` | string / null | 用户 id。 |
| `data.thread[].quote.repostedBy.verified` | boolean | 是否认证 (蓝标 / 金标 / 灰标) |
| `data.thread[].quote.repostedBy.verificationType` | string / null | 认证类型: individual / business / government。 未认证为 null。 |
| `data.thread[].quote.repostedBy.followersCount` | number / null | 粉丝数。 转发者信息里为 null。 |
| `data.thread[].quote.repostedBy.followingCount` | number / null | 关注数。 转发者信息里为 null。 |
| `data.thread[].quote.repostedBy.protected` | boolean | 是否锁推 (私密) |
| `data.thread[].quote.quote` | any | 引用帖里的引用 (同形) |
| `data.thread[].quote.poster` | object | 来源定义字段，保留原值。 |
| `data.thread[].quote.poster.nickname` | string / null | 显示名, 没有时用用户名。 |
| `data.thread[].quote.poster.username` | string / null | 用户名 (@ 后面那段) |
| `data.thread[].quote.poster.avatar` | string / null | 头像。 |
| `data.thread[].quote.poster.profileUrl` | string / null | 主页链接。 |
| `data.thread[].quote.poster.id` | string / null | 用户 id。 |
| `data.thread[].quote.poster.verified` | boolean | 是否认证 (蓝标 / 金标 / 灰标) |
| `data.thread[].quote.poster.verificationType` | string / null | 认证类型: individual / business / government。 未认证为 null。 |
| `data.thread[].quote.poster.followersCount` | number / null | 粉丝数。 转发者信息里为 null。 |
| `data.thread[].quote.poster.followingCount` | number / null | 关注数。 转发者信息里为 null。 |
| `data.thread[].quote.poster.protected` | boolean | 是否锁推 (私密) |
| `data.comments` | object[] | 首屏回复。 |
| `data.comments[].id` | string / null | 帖子 id。 |
| `data.comments[].url` | string / null | 帖子链接。 |
| `data.comments[].content` | string | 正文 (t.co 短链已展开) |
| `data.comments[].rawText` | string / null | 原始正文 (含 t.co 短链) |
| `data.comments[].publishedAt` | object / null | 发布时间 (text 为 ISO) |
| `data.comments[].publishedAt.text` | string / null | 上游原始时间文本。 |
| `data.comments[].publishedAt.value` | number / null | 解析后的毫秒时间戳。 解析失败为 null。 |
| `data.comments[].likes` | number / null | 点赞数。 |
| `data.comments[].commentsCount` | number / null | 回复数。 |
| `data.comments[].reposts` | number / null | 转发数。 |
| `data.comments[].quotes` | number / null | 引用数。 |
| `data.comments[].bookmarks` | number / null | 书签数。 |
| `data.comments[].views` | number / null | 浏览数。 老帖子没有为 null。 |
| `data.comments[].lang` | string / null | 语言代码。 |
| `data.comments[].possiblySensitive` | boolean | 是否可能含敏感内容。 |
| `data.comments[].isNoteTweet` | boolean | 是否长文 (Note Tweet) |
| `data.comments[].communityNote` | any | 社区注释 (上游原样)。 没有为 null。 |
| `data.comments[].replyingTo` | string / null | 回复的用户名。 不是回复为 null。 |
| `data.comments[].replyingToStatus` | string / null | 回复的帖子 id。 |
| `data.comments[].source` | string / null | 发布来源客户端。 通常为 null。 |
| `data.comments[].media` | object[] | 媒体。 |
| `data.comments[].media[].type` | string / null | 媒体类型: photo / video / gif。 |
| `data.comments[].media[].id` | string / null | 媒体 id。 |
| `data.comments[].media[].url` | string / null | 图片 / 视频链接。 |
| `data.comments[].media[].thumbnailUrl` | string / null | 视频封面。 图片为 null。 |
| `data.comments[].media[].width` | number / null | 宽 (px) |
| `data.comments[].media[].height` | number / null | 高 (px) |
| `data.comments[].media[].durationSec` | number / null | 视频时长 (秒)。 图片为 null。 |
| `data.comments[].media[].format` | string / null | 视频格式, 如 video/mp4。 图片为 null。 |
| `data.comments[].media[].variants` | object[] | 视频各清晰度。 图片为空。 |
| `data.comments[].media[].variants[].url` | string / null | 链接。 |
| `data.comments[].media[].variants[].container` | string / null | 容器: mp4 / m3u8。 |
| `data.comments[].media[].variants[].bitrate` | number / null | 码率。 m3u8 为 null。 |
| `data.comments[].mentions` | object[] | 正文里的 @ 提及。 |
| `data.comments[].mentions[].username` | string / null | 被提及用户名。 |
| `data.comments[].mentions[].id` | string / null | 被提及用户 id。 |
| `data.comments[].hashtags` | (string / null)[] | 正文里的话题 (不含 #) |
| `data.comments[].urls` | object[] | 正文里的链接。 |
| `data.comments[].urls[].url` | string / null | 完整链接。 |
| `data.comments[].urls[].display` | string / null | 显示文本。 |
| `data.comments[].repostedBy` | object / null | 时间线里的转推: 转发者。 原创为 null。 |
| `data.comments[].repostedBy.nickname` | string / null | 显示名, 没有时用用户名。 |
| `data.comments[].repostedBy.username` | string / null | 用户名 (@ 后面那段) |
| `data.comments[].repostedBy.avatar` | string / null | 头像。 |
| `data.comments[].repostedBy.profileUrl` | string / null | 主页链接。 |
| `data.comments[].repostedBy.id` | string / null | 用户 id。 |
| `data.comments[].repostedBy.verified` | boolean | 是否认证 (蓝标 / 金标 / 灰标) |
| `data.comments[].repostedBy.verificationType` | string / null | 认证类型: individual / business / government。 未认证为 null。 |
| `data.comments[].repostedBy.followersCount` | number / null | 粉丝数。 转发者信息里为 null。 |
| `data.comments[].repostedBy.followingCount` | number / null | 关注数。 转发者信息里为 null。 |
| `data.comments[].repostedBy.protected` | boolean | 是否锁推 (私密) |
| `data.comments[].quote` | object / null | 引用的帖子 (字段同本帖, 另带 poster)。 没有为 null。 |
| `data.comments[].quote.id` | string / null | 帖子 id。 |
| `data.comments[].quote.url` | string / null | 帖子链接。 |
| `data.comments[].quote.content` | string | 正文 (t.co 短链已展开) |
| `data.comments[].quote.rawText` | string / null | 原始正文 (含 t.co 短链) |
| `data.comments[].quote.publishedAt` | object / null | 发布时间 (text 为 ISO) |
| `data.comments[].quote.publishedAt.text` | string / null | 上游原始时间文本。 |
| `data.comments[].quote.publishedAt.value` | number / null | 解析后的毫秒时间戳。 解析失败为 null。 |
| `data.comments[].quote.likes` | number / null | 点赞数。 |
| `data.comments[].quote.commentsCount` | number / null | 回复数。 |
| `data.comments[].quote.reposts` | number / null | 转发数。 |
| `data.comments[].quote.quotes` | number / null | 引用数。 |
| `data.comments[].quote.bookmarks` | number / null | 书签数。 |
| `data.comments[].quote.views` | number / null | 浏览数。 老帖子没有为 null。 |
| `data.comments[].quote.lang` | string / null | 语言代码。 |
| `data.comments[].quote.possiblySensitive` | boolean | 是否可能含敏感内容。 |
| `data.comments[].quote.isNoteTweet` | boolean | 是否长文 (Note Tweet) |
| `data.comments[].quote.communityNote` | any | 社区注释 (上游原样)。 没有为 null。 |
| `data.comments[].quote.replyingTo` | string / null | 回复的用户名。 不是回复为 null。 |
| `data.comments[].quote.replyingToStatus` | string / null | 回复的帖子 id。 |
| `data.comments[].quote.source` | string / null | 发布来源客户端。 通常为 null。 |
| `data.comments[].quote.media` | object[] | 媒体。 |
| `data.comments[].quote.media[].type` | string / null | 媒体类型: photo / video / gif。 |
| `data.comments[].quote.media[].id` | string / null | 媒体 id。 |
| `data.comments[].quote.media[].url` | string / null | 图片 / 视频链接。 |
| `data.comments[].quote.media[].thumbnailUrl` | string / null | 视频封面。 图片为 null。 |
| `data.comments[].quote.media[].width` | number / null | 宽 (px) |
| `data.comments[].quote.media[].height` | number / null | 高 (px) |
| `data.comments[].quote.media[].durationSec` | number / null | 视频时长 (秒)。 图片为 null。 |
| `data.comments[].quote.media[].format` | string / null | 视频格式, 如 video/mp4。 图片为 null。 |
| `data.comments[].quote.media[].variants` | object[] | 视频各清晰度。 图片为空。 |
| `data.comments[].quote.media[].variants[].url` | string / null | 链接。 |
| `data.comments[].quote.media[].variants[].container` | string / null | 容器: mp4 / m3u8。 |
| `data.comments[].quote.media[].variants[].bitrate` | number / null | 码率。 m3u8 为 null。 |
| `data.comments[].quote.mentions` | object[] | 正文里的 @ 提及。 |
| `data.comments[].quote.mentions[].username` | string / null | 被提及用户名。 |
| `data.comments[].quote.mentions[].id` | string / null | 被提及用户 id。 |
| `data.comments[].quote.hashtags` | (string / null)[] | 正文里的话题 (不含 #) |
| `data.comments[].quote.urls` | object[] | 正文里的链接。 |
| `data.comments[].quote.urls[].url` | string / null | 完整链接。 |
| `data.comments[].quote.urls[].display` | string / null | 显示文本。 |
| `data.comments[].quote.repostedBy` | object / null | 时间线里的转推: 转发者。 原创为 null。 |
| `data.comments[].quote.repostedBy.nickname` | string / null | 显示名, 没有时用用户名。 |
| `data.comments[].quote.repostedBy.username` | string / null | 用户名 (@ 后面那段) |
| `data.comments[].quote.repostedBy.avatar` | string / null | 头像。 |
| `data.comments[].quote.repostedBy.profileUrl` | string / null | 主页链接。 |
| `data.comments[].quote.repostedBy.id` | string / null | 用户 id。 |
| `data.comments[].quote.repostedBy.verified` | boolean | 是否认证 (蓝标 / 金标 / 灰标) |
| `data.comments[].quote.repostedBy.verificationType` | string / null | 认证类型: individual / business / government。 未认证为 null。 |
| `data.comments[].quote.repostedBy.followersCount` | number / null | 粉丝数。 转发者信息里为 null。 |
| `data.comments[].quote.repostedBy.followingCount` | number / null | 关注数。 转发者信息里为 null。 |
| `data.comments[].quote.repostedBy.protected` | boolean | 是否锁推 (私密) |
| `data.comments[].quote.quote` | any | 引用帖里的引用 (同形) |
| `data.comments[].quote.poster` | object | 来源定义字段，保留原值。 |
| `data.comments[].quote.poster.nickname` | string / null | 显示名, 没有时用用户名。 |
| `data.comments[].quote.poster.username` | string / null | 用户名 (@ 后面那段) |
| `data.comments[].quote.poster.avatar` | string / null | 头像。 |
| `data.comments[].quote.poster.profileUrl` | string / null | 主页链接。 |
| `data.comments[].quote.poster.id` | string / null | 用户 id。 |
| `data.comments[].quote.poster.verified` | boolean | 是否认证 (蓝标 / 金标 / 灰标) |
| `data.comments[].quote.poster.verificationType` | string / null | 认证类型: individual / business / government。 未认证为 null。 |
| `data.comments[].quote.poster.followersCount` | number / null | 粉丝数。 转发者信息里为 null。 |
| `data.comments[].quote.poster.followingCount` | number / null | 关注数。 转发者信息里为 null。 |
| `data.comments[].quote.poster.protected` | boolean | 是否锁推 (私密) |
| `data.comments[].time` | object / null | 回复时间 (同 publishedAt) |
| `data.comments[].time.text` | string / null | 上游原始时间文本。 |
| `data.comments[].time.value` | number / null | 解析后的毫秒时间戳。 解析失败为 null。 |
| `data.comments[].avatar` | string / null | 回复者头像。 |
| `data.comments[].nickname` | string / null | 回复者显示名。 |
| `data.comments[].profileUrl` | string / null | 回复者主页。 |
| `data.comments[].replys` | any[] | 不展开楼中楼, 恒为空。 |
| `data.comments[].replyCount` | number / null | 该回复的回复数 (同 commentsCount) |
| `data.comments[].poster` | object | 回复者。 |
| `data.comments[].poster.nickname` | string / null | 显示名, 没有时用用户名。 |
| `data.comments[].poster.username` | string / null | 用户名 (@ 后面那段) |
| `data.comments[].poster.avatar` | string / null | 头像。 |
| `data.comments[].poster.profileUrl` | string / null | 主页链接。 |
| `data.comments[].poster.id` | string / null | 用户 id。 |
| `data.comments[].poster.verified` | boolean | 是否认证 (蓝标 / 金标 / 灰标) |
| `data.comments[].poster.verificationType` | string / null | 认证类型: individual / business / government。 未认证为 null。 |
| `data.comments[].poster.followersCount` | number / null | 粉丝数。 转发者信息里为 null。 |
| `data.comments[].poster.followingCount` | number / null | 关注数。 转发者信息里为 null。 |
| `data.comments[].poster.protected` | boolean | 是否锁推 (私密) |
| `data.pagination` | object | 评论分页 (只能看是否还有更多, 不能续取) |
| `data.pagination.comments` | object | 来源定义字段，保留原值。 |
| `data.pagination.comments.cursor` | null | 恒为 null: FxTwitter 游客态回复续页不可用。 |
| `data.pagination.comments.hasMore` | boolean | 是否还有更多回复。 |

### 响应码规则

#### 基础规则

- 静态状态和错误恢复见[公共响应码基本规则](../api.md#response-codes)。

#### 业务规则

- 可同时返回当前帖、作者自串及首屏回复。该平台这组接口没有单独的评论续页接口。
- Pango 通常按一个有效主体计点。附带首屏评论或回复以 `billing` 的计量口径为准。

### 请求示例

```json
{
  "target": "https://x.com/jack/status/20"
}
```

---

<a id="x-stats"></a>

## 接口：X 互动统计（`stats`）

### 调用规范

- 基本规则见[公共规则](../api.md#common-rules)。
- LinkFox 请求为 `POST /pangolinfo/social/x/stats`。
- Pangolinfo 上游请求为 `POST /api/v1/social/x-stats`。

### 请求参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `target` | string | 是 | 帖子链接，也可直接传帖子 id（纯数字，如 20） 最短 1，最长 2048。 |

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
  "target": "https://x.com/jack/status/20"
}
```

---

<a id="x-works"></a>

## 接口：X 账号时间线（`works`）

### 调用规范

- 基本规则见[公共规则](../api.md#common-rules)。
- LinkFox 请求为 `POST /pangolinfo/social/x/works`。
- Pangolinfo 上游请求为 `POST /api/v1/social/x-works`。

### 请求参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `target` | string | 是 | 主页链接，也可直接传用户名（可带 @） 最短 1，最长 2048。 |
| `options` | object | 否 | 该操作支持的分页和筛选参数。 |
| `options.cursor` | string | 否 | 续取时间线: 上次输出的 pagination.cursor。 |

### 响应结构

根层级字段及成本响应头见[公共响应结构](../api.md#response-envelope)。以下是本操作的 `data` 字段。

| 字段 | 类型 | 说明 |
|------|------|------|
| `data` | object | 该操作的业务结果。 |
| `data.type` | string | 结果或来源对象类型。 取值为 `works`。 |
| `data.works` | object[] | 时间线帖子 (含转推) |
| `data.works[].id` | string / null | 帖子 id。 |
| `data.works[].url` | string / null | 帖子链接。 |
| `data.works[].content` | string | 正文 (t.co 短链已展开) |
| `data.works[].rawText` | string / null | 原始正文 (含 t.co 短链) |
| `data.works[].publishedAt` | object / null | 发布时间 (text 为 ISO) |
| `data.works[].publishedAt.text` | string / null | 上游原始时间文本。 |
| `data.works[].publishedAt.value` | number / null | 解析后的毫秒时间戳。 解析失败为 null。 |
| `data.works[].likes` | number / null | 点赞数。 |
| `data.works[].commentsCount` | number / null | 回复数。 |
| `data.works[].reposts` | number / null | 转发数。 |
| `data.works[].quotes` | number / null | 引用数。 |
| `data.works[].bookmarks` | number / null | 书签数。 |
| `data.works[].views` | number / null | 浏览数。 老帖子没有为 null。 |
| `data.works[].lang` | string / null | 语言代码。 |
| `data.works[].possiblySensitive` | boolean | 是否可能含敏感内容。 |
| `data.works[].isNoteTweet` | boolean | 是否长文 (Note Tweet) |
| `data.works[].communityNote` | any | 社区注释 (上游原样)。 没有为 null。 |
| `data.works[].replyingTo` | string / null | 回复的用户名。 不是回复为 null。 |
| `data.works[].replyingToStatus` | string / null | 回复的帖子 id。 |
| `data.works[].source` | string / null | 发布来源客户端。 通常为 null。 |
| `data.works[].media` | object[] | 媒体。 |
| `data.works[].media[].type` | string / null | 媒体类型: photo / video / gif。 |
| `data.works[].media[].id` | string / null | 媒体 id。 |
| `data.works[].media[].url` | string / null | 图片 / 视频链接。 |
| `data.works[].media[].thumbnailUrl` | string / null | 视频封面。 图片为 null。 |
| `data.works[].media[].width` | number / null | 宽 (px) |
| `data.works[].media[].height` | number / null | 高 (px) |
| `data.works[].media[].durationSec` | number / null | 视频时长 (秒)。 图片为 null。 |
| `data.works[].media[].format` | string / null | 视频格式, 如 video/mp4。 图片为 null。 |
| `data.works[].media[].variants` | object[] | 视频各清晰度。 图片为空。 |
| `data.works[].media[].variants[].url` | string / null | 链接。 |
| `data.works[].media[].variants[].container` | string / null | 容器: mp4 / m3u8。 |
| `data.works[].media[].variants[].bitrate` | number / null | 码率。 m3u8 为 null。 |
| `data.works[].mentions` | object[] | 正文里的 @ 提及。 |
| `data.works[].mentions[].username` | string / null | 被提及用户名。 |
| `data.works[].mentions[].id` | string / null | 被提及用户 id。 |
| `data.works[].hashtags` | (string / null)[] | 正文里的话题 (不含 #) |
| `data.works[].urls` | object[] | 正文里的链接。 |
| `data.works[].urls[].url` | string / null | 完整链接。 |
| `data.works[].urls[].display` | string / null | 显示文本。 |
| `data.works[].repostedBy` | object / null | 时间线里的转推: 转发者。 原创为 null。 |
| `data.works[].repostedBy.nickname` | string / null | 显示名, 没有时用用户名。 |
| `data.works[].repostedBy.username` | string / null | 用户名 (@ 后面那段) |
| `data.works[].repostedBy.avatar` | string / null | 头像。 |
| `data.works[].repostedBy.profileUrl` | string / null | 主页链接。 |
| `data.works[].repostedBy.id` | string / null | 用户 id。 |
| `data.works[].repostedBy.verified` | boolean | 是否认证 (蓝标 / 金标 / 灰标) |
| `data.works[].repostedBy.verificationType` | string / null | 认证类型: individual / business / government。 未认证为 null。 |
| `data.works[].repostedBy.followersCount` | number / null | 粉丝数。 转发者信息里为 null。 |
| `data.works[].repostedBy.followingCount` | number / null | 关注数。 转发者信息里为 null。 |
| `data.works[].repostedBy.protected` | boolean | 是否锁推 (私密) |
| `data.works[].quote` | object / null | 引用的帖子 (字段同本帖, 另带 poster)。 没有为 null。 |
| `data.works[].quote.id` | string / null | 帖子 id。 |
| `data.works[].quote.url` | string / null | 帖子链接。 |
| `data.works[].quote.content` | string | 正文 (t.co 短链已展开) |
| `data.works[].quote.rawText` | string / null | 原始正文 (含 t.co 短链) |
| `data.works[].quote.publishedAt` | object / null | 发布时间 (text 为 ISO) |
| `data.works[].quote.publishedAt.text` | string / null | 上游原始时间文本。 |
| `data.works[].quote.publishedAt.value` | number / null | 解析后的毫秒时间戳。 解析失败为 null。 |
| `data.works[].quote.likes` | number / null | 点赞数。 |
| `data.works[].quote.commentsCount` | number / null | 回复数。 |
| `data.works[].quote.reposts` | number / null | 转发数。 |
| `data.works[].quote.quotes` | number / null | 引用数。 |
| `data.works[].quote.bookmarks` | number / null | 书签数。 |
| `data.works[].quote.views` | number / null | 浏览数。 老帖子没有为 null。 |
| `data.works[].quote.lang` | string / null | 语言代码。 |
| `data.works[].quote.possiblySensitive` | boolean | 是否可能含敏感内容。 |
| `data.works[].quote.isNoteTweet` | boolean | 是否长文 (Note Tweet) |
| `data.works[].quote.communityNote` | any | 社区注释 (上游原样)。 没有为 null。 |
| `data.works[].quote.replyingTo` | string / null | 回复的用户名。 不是回复为 null。 |
| `data.works[].quote.replyingToStatus` | string / null | 回复的帖子 id。 |
| `data.works[].quote.source` | string / null | 发布来源客户端。 通常为 null。 |
| `data.works[].quote.media` | object[] | 媒体。 |
| `data.works[].quote.media[].type` | string / null | 媒体类型: photo / video / gif。 |
| `data.works[].quote.media[].id` | string / null | 媒体 id。 |
| `data.works[].quote.media[].url` | string / null | 图片 / 视频链接。 |
| `data.works[].quote.media[].thumbnailUrl` | string / null | 视频封面。 图片为 null。 |
| `data.works[].quote.media[].width` | number / null | 宽 (px) |
| `data.works[].quote.media[].height` | number / null | 高 (px) |
| `data.works[].quote.media[].durationSec` | number / null | 视频时长 (秒)。 图片为 null。 |
| `data.works[].quote.media[].format` | string / null | 视频格式, 如 video/mp4。 图片为 null。 |
| `data.works[].quote.media[].variants` | object[] | 视频各清晰度。 图片为空。 |
| `data.works[].quote.media[].variants[].url` | string / null | 链接。 |
| `data.works[].quote.media[].variants[].container` | string / null | 容器: mp4 / m3u8。 |
| `data.works[].quote.media[].variants[].bitrate` | number / null | 码率。 m3u8 为 null。 |
| `data.works[].quote.mentions` | object[] | 正文里的 @ 提及。 |
| `data.works[].quote.mentions[].username` | string / null | 被提及用户名。 |
| `data.works[].quote.mentions[].id` | string / null | 被提及用户 id。 |
| `data.works[].quote.hashtags` | (string / null)[] | 正文里的话题 (不含 #) |
| `data.works[].quote.urls` | object[] | 正文里的链接。 |
| `data.works[].quote.urls[].url` | string / null | 完整链接。 |
| `data.works[].quote.urls[].display` | string / null | 显示文本。 |
| `data.works[].quote.repostedBy` | object / null | 时间线里的转推: 转发者。 原创为 null。 |
| `data.works[].quote.repostedBy.nickname` | string / null | 显示名, 没有时用用户名。 |
| `data.works[].quote.repostedBy.username` | string / null | 用户名 (@ 后面那段) |
| `data.works[].quote.repostedBy.avatar` | string / null | 头像。 |
| `data.works[].quote.repostedBy.profileUrl` | string / null | 主页链接。 |
| `data.works[].quote.repostedBy.id` | string / null | 用户 id。 |
| `data.works[].quote.repostedBy.verified` | boolean | 是否认证 (蓝标 / 金标 / 灰标) |
| `data.works[].quote.repostedBy.verificationType` | string / null | 认证类型: individual / business / government。 未认证为 null。 |
| `data.works[].quote.repostedBy.followersCount` | number / null | 粉丝数。 转发者信息里为 null。 |
| `data.works[].quote.repostedBy.followingCount` | number / null | 关注数。 转发者信息里为 null。 |
| `data.works[].quote.repostedBy.protected` | boolean | 是否锁推 (私密) |
| `data.works[].quote.quote` | any | 引用帖里的引用 (同形) |
| `data.works[].quote.poster` | object | 来源定义字段，保留原值。 |
| `data.works[].quote.poster.nickname` | string / null | 显示名, 没有时用用户名。 |
| `data.works[].quote.poster.username` | string / null | 用户名 (@ 后面那段) |
| `data.works[].quote.poster.avatar` | string / null | 头像。 |
| `data.works[].quote.poster.profileUrl` | string / null | 主页链接。 |
| `data.works[].quote.poster.id` | string / null | 用户 id。 |
| `data.works[].quote.poster.verified` | boolean | 是否认证 (蓝标 / 金标 / 灰标) |
| `data.works[].quote.poster.verificationType` | string / null | 认证类型: individual / business / government。 未认证为 null。 |
| `data.works[].quote.poster.followersCount` | number / null | 粉丝数。 转发者信息里为 null。 |
| `data.works[].quote.poster.followingCount` | number / null | 关注数。 转发者信息里为 null。 |
| `data.works[].quote.poster.protected` | boolean | 是否锁推 (私密) |
| `data.works[].poster` | object | 作者 (转推时为原帖作者) |
| `data.works[].poster.nickname` | string / null | 显示名, 没有时用用户名。 |
| `data.works[].poster.username` | string / null | 用户名 (@ 后面那段) |
| `data.works[].poster.avatar` | string / null | 头像。 |
| `data.works[].poster.profileUrl` | string / null | 主页链接。 |
| `data.works[].poster.id` | string / null | 用户 id。 |
| `data.works[].poster.verified` | boolean | 是否认证 (蓝标 / 金标 / 灰标) |
| `data.works[].poster.verificationType` | string / null | 认证类型: individual / business / government。 未认证为 null。 |
| `data.works[].poster.followersCount` | number / null | 粉丝数。 转发者信息里为 null。 |
| `data.works[].poster.followingCount` | number / null | 关注数。 转发者信息里为 null。 |
| `data.works[].poster.protected` | boolean | 是否锁推 (私密) |
| `data.pagination` | object | 来源定义字段，保留原值。 |
| `data.pagination.cursor` | string / null | 下一页游标, 传回 options.cursor 续取。 |
| `data.pagination.hasMore` | boolean | 是否还有更多。 |

### 响应码规则

#### 基础规则

- 静态状态和错误恢复见[公共响应码基本规则](../api.md#response-codes)。

#### 业务规则

- 用于账号时间线续页，继续请求时使用同一账号和返回游标。
- Pango 按本次返回的有效作品计点，翻页是独立请求。

### 请求示例

```json
{
  "target": "https://x.com/nasa"
}
```
