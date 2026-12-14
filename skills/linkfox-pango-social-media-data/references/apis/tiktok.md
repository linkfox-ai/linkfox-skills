# TikTok 接口参考

[返回接口总览](../api.md)

<a id="tiktok-comments"></a>

## 接口：TikTok 评论（`comments`）

### 调用规范

- 基本规则见[公共规则](../api.md#common-rules)。
- LinkFox 请求为 `POST /pangolinfo/social/tiktok/comments`。
- Pangolinfo 上游请求为 `POST /api/v1/social/tiktok-comments`。

### 请求参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `target` | string | 是 | 帖子链接。 也可直接传视频 id (纯数字) 最短 1，最长 2048。 |
| `options` | object | 否 | 该操作支持的分页和筛选参数。 |
| `options.maxPages` | integer | 否 | 每次请求采集的最大页数。默认 1，最大 5。仍有后续时，按对应游标续页。 |
| `options.cursor` | string | 否 | 续取评论: 上次输出的 pagination.comments.cursor (offset)。 回复模式: 上次输出的 pagination.cursor (offset)。 缺省从头。 |
| `options.commentId` | string | 否 | 回复模式: 主评论 id (评论输出的 nativeId) 最短 1。 |

### 响应结构

根层级字段及成本响应头见[公共响应结构](../api.md#response-envelope)。以下是本操作的 `data` 字段。

| 字段 | 类型 | 说明 |
|------|------|------|
| `data` | object | 该操作的业务结果。 |
| `data.type` | string | comments = 评论模式。 replies = 回复模式 (传了 options.commentId) 取值为 `comments`、`replies`。 |
| `data.commentsCount` | number / null | 评论模式: 评论总数。 |
| `data.comments` | object[] | 评论模式: 评论, 与 tiktok-post 同形。 |
| `data.comments[].timeText` | object / null | 评论时间 (text 为 ISO) |
| `data.comments[].timeText.text` | string / null | 上游原始时间文本。 |
| `data.comments[].timeText.value` | number / null | 解析后的毫秒时间戳。 解析失败为 null。 |
| `data.comments[].content` | string / null | 评论内容。 |
| `data.comments[].likes` | number | 点赞数。 |
| `data.comments[].avatar` | string / null | 评论者头像。 |
| `data.comments[].nickname` | string / null | 评论者昵称, 没有时用用户名。 |
| `data.comments[].nativeId` | string | 评论 id。 回复模式传 options.commentId 用它。 |
| `data.comments[].replyCount` | number | 回复数。 |
| `data.comments[].profileUrl` | string / null | 评论者主页。 |
| `data.comments[].parentId` | string / null | 所属顶层评论 id。 顶层评论为 null。 |
| `data.comments[].replyToReplyId` | string / null | 被回复的那条回复 id (楼中楼)。 直接回复评论为 null。 |
| `data.comments[].username` | string / null | 评论者用户名 (@ 后面那段) |
| `data.comments[].userId` | string / null | 评论者 id。 |
| `data.comments[].secUid` | string / null | 评论者 secUid。 |
| `data.comments[].verified` | boolean | 评论者是否认证。 |
| `data.comments[].language` | string / null | 评论语言代码 (un = 未识别) |
| `data.comments[].isAuthorDigged` | boolean | 作者是否点赞了这条评论。 |
| `data.comments[].isPinned` | boolean | 是否置顶。 |
| `data.comments[].images` | string[] | 评论图片链接。 |
| `data.comments[].labels` | any[] | 评论标签 (上游原样) |
| `data.comments[].replys` | object[] | 随评论附带的一级回复。 |
| `data.comments[].replys[].timeText` | object / null | 评论时间 (text 为 ISO) |
| `data.comments[].replys[].timeText.text` | string / null | 上游原始时间文本。 |
| `data.comments[].replys[].timeText.value` | number / null | 解析后的毫秒时间戳。 解析失败为 null。 |
| `data.comments[].replys[].content` | string / null | 评论内容。 |
| `data.comments[].replys[].likes` | number | 点赞数。 |
| `data.comments[].replys[].avatar` | string / null | 评论者头像。 |
| `data.comments[].replys[].nickname` | string / null | 评论者昵称, 没有时用用户名。 |
| `data.comments[].replys[].nativeId` | string | 评论 id。 回复模式传 options.commentId 用它。 |
| `data.comments[].replys[].replyCount` | number | 回复数。 |
| `data.comments[].replys[].profileUrl` | string / null | 评论者主页。 |
| `data.comments[].replys[].parentId` | string / null | 所属顶层评论 id。 顶层评论为 null。 |
| `data.comments[].replys[].replyToReplyId` | string / null | 被回复的那条回复 id (楼中楼)。 直接回复评论为 null。 |
| `data.comments[].replys[].username` | string / null | 评论者用户名 (@ 后面那段) |
| `data.comments[].replys[].userId` | string / null | 评论者 id。 |
| `data.comments[].replys[].secUid` | string / null | 评论者 secUid。 |
| `data.comments[].replys[].verified` | boolean | 评论者是否认证。 |
| `data.comments[].replys[].language` | string / null | 评论语言代码 (un = 未识别) |
| `data.comments[].replys[].isAuthorDigged` | boolean | 作者是否点赞了这条评论。 |
| `data.comments[].replys[].isPinned` | boolean | 是否置顶。 |
| `data.comments[].replys[].images` | string[] | 评论图片链接。 |
| `data.comments[].replys[].labels` | any[] | 评论标签 (上游原样) |
| `data.comments[].replys[].replys` | any[] | 不再向下展开, 恒为空。 |
| `data.commentId` | string | 回复模式: 父评论 id。 |
| `data.replyCount` | number / null | 回复模式: 父评论的回复总数。 |
| `data.replies` | object[] | 回复模式: 回复, 与评论 replys[] 同形。 |
| `data.replies[].timeText` | object / null | 评论时间 (text 为 ISO) |
| `data.replies[].timeText.text` | string / null | 上游原始时间文本。 |
| `data.replies[].timeText.value` | number / null | 解析后的毫秒时间戳。 解析失败为 null。 |
| `data.replies[].content` | string / null | 评论内容。 |
| `data.replies[].likes` | number | 点赞数。 |
| `data.replies[].avatar` | string / null | 评论者头像。 |
| `data.replies[].nickname` | string / null | 评论者昵称, 没有时用用户名。 |
| `data.replies[].nativeId` | string | 评论 id。 回复模式传 options.commentId 用它。 |
| `data.replies[].replyCount` | number | 回复数。 |
| `data.replies[].profileUrl` | string / null | 评论者主页。 |
| `data.replies[].parentId` | string / null | 所属顶层评论 id。 顶层评论为 null。 |
| `data.replies[].replyToReplyId` | string / null | 被回复的那条回复 id (楼中楼)。 直接回复评论为 null。 |
| `data.replies[].username` | string / null | 评论者用户名 (@ 后面那段) |
| `data.replies[].userId` | string / null | 评论者 id。 |
| `data.replies[].secUid` | string / null | 评论者 secUid。 |
| `data.replies[].verified` | boolean | 评论者是否认证。 |
| `data.replies[].language` | string / null | 评论语言代码 (un = 未识别) |
| `data.replies[].isAuthorDigged` | boolean | 作者是否点赞了这条评论。 |
| `data.replies[].isPinned` | boolean | 是否置顶。 |
| `data.replies[].images` | string[] | 评论图片链接。 |
| `data.replies[].labels` | any[] | 评论标签 (上游原样) |
| `data.replies[].replys` | any[] | 不再向下展开, 恒为空。 |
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

- 评论接口可按 `commentId` 切换回复模式。视频详情用帖子接口读取。
- Pango 按本次返回的有效评论或单独请求的有效回复计点。响应里的评论总量不可作为本次成本。

### 请求示例

```json
{
  "target": "https://www.tiktok.com/@scout2015/video/6718335390845095173",
  "options": {
    "maxPages": 1
  }
}
```

---

<a id="tiktok-home"></a>

## 接口：TikTok 主页资料（`home`）

### 调用规范

- 基本规则见[公共规则](../api.md#common-rules)。
- LinkFox 请求为 `POST /pangolinfo/social/tiktok/home`。
- Pangolinfo 上游请求为 `POST /api/v1/social/tiktok-home`。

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
| `data.profile.accountId` | string / null | 用户 id (没有时用 secUid) |
| `data.profile.userId` | string / null | 用户 id。 |
| `data.profile.secUid` | string / null | secUid。 |
| `data.profile.username` | string | 用户名 (@ 后面那段) |
| `data.profile.handle` | string | @用户名。 |
| `data.profile.nickname` | string / null | 昵称。 |
| `data.profile.name` | string | 昵称, 没有时用用户名。 |
| `data.profile.profileUrl` | string | 主页链接。 |
| `data.profile.avatar` | string / null | 头像 (最大尺寸) |
| `data.profile.avatar_url` | string / null | 头像 (同 avatar, 兼容旧键) |
| `data.profile.profile_pic_url` | string / null | 头像大图 (兼容旧键) |
| `data.profile.avatarThumb` | string / null | 头像缩略图。 |
| `data.profile.verified` | boolean | 是否认证。 |
| `data.profile.isVerified` | boolean | 是否认证 (同 verified) |
| `data.profile.is_verified` | boolean | 是否认证 (兼容旧键) |
| `data.profile.isPrivate` | boolean | 是否私密账号。 |
| `data.profile.is_private` | boolean | 是否私密账号 (兼容旧键) |
| `data.profile.region` | string / null | 地区代码。 匿名通常为 null。 |
| `data.profile.country` | string / null | 地区代码 (同 region) |
| `data.profile.bio` | string / null | 简介。 |
| `data.profile.biography` | string / null | 简介 (同 bio) |
| `data.profile.description` | string / null | 简介 (同 bio) |
| `data.profile.signature` | string / null | 简介 (同 bio) |
| `data.profile.contactEmail` | string / null | 从简介里提取的邮箱。 |
| `data.profile.externalLinks` | string[] | 从简介里提取的链接。 |
| `data.profile.externalUrls` | string[] | 同 externalLinks。 |
| `data.profile.language` | string / null | 账号语言。 |
| `data.profile.registerTime` | object / null | 注册时间。 |
| `data.profile.registerTime.timestamp` | number | 秒级时间戳。 |
| `data.profile.registerTime.iso` | string / null | ISO 时间。 |
| `data.profile.createdAt` | string / null | 注册时间 ISO。 |
| `data.profile.createdTime` | number / null | 注册时间秒级时间戳。 |
| `data.profile.followersCount` | number / null | 粉丝数。 |
| `data.profile.follower_count` | number / null | 粉丝数 (兼容旧键) |
| `data.profile.followerCount` | number / null | 粉丝数 (兼容旧键) |
| `data.profile.followingCount` | number / null | 关注数。 |
| `data.profile.following_count` | number / null | 关注数 (兼容旧键) |
| `data.profile.likesCount` | number / null | 获赞数。 |
| `data.profile.heartCount` | number / null | 获赞数 (同 likesCount) |
| `data.profile.videosCount` | number / null | 作品数。 |
| `data.profile.videoCount` | number / null | 作品数 (同 videosCount) |
| `data.profile.diggCount` | number / null | 点赞过的作品数。 |
| `data.profile.friendCount` | number / null | 互关好友数。 |
| `data.profile.bioLinks` | object[] | 简介里的外链。 |
| `data.profile.bioLinks[].link` | string | 链接。 |
| `data.profile.bioLinks[].risk` | number / null | 平台风险等级。 |
| `data.profile.isOrganization` | boolean | 是否机构账号。 |
| `data.profile.ttSeller` | boolean | 是否 TikTok 卖家。 |
| `data.profile.commerceCategory` | string / null | 商业账号类目。 |
| `data.profile.openFavorite` | boolean | 是否公开收藏。 |
| `data.profile.followingVisibility` | number / null | 关注列表可见性 (平台枚举) |
| `data.profile.commentSetting` | number / null | 评论权限 (平台枚举) |
| `data.profile.duetSetting` | number / null | 合拍权限 (平台枚举) |
| `data.profile.stitchSetting` | number / null | 拼接权限 (平台枚举) |
| `data.profile.downloadSetting` | number / null | 下载权限 (平台枚举) |
| `data.profile.roomId` | string / null | 正在直播的直播间 id。 没在直播为 null。 |
| `data.profile.nickNameModifyTime` | number / null | 昵称修改时间 (秒级时间戳) |
| `data.profile.uniqueIdModifyTime` | number / null | 用户名修改时间 (秒级时间戳) |
| `data.profile.shareTitle` | string / null | 分享卡片标题。 |
| `data.profile.shareDesc` | string / null | 分享卡片描述。 |
| `data.profile.targetUrl` | string | 请求的链接。 |
| `data.works` | object[] | 主页 SSR 里带的作品。 匿名访问常为空, 作品请用 tiktok-works。 |
| `data.works[].workId` | string | 视频 id。 |
| `data.works[].parentId` | string | 作者 id。 |
| `data.works[].type` | string | 作品类型。 取值为 `video`。 |
| `data.works[].videoId` | string | 视频 id (同 workId) |
| `data.works[].url` | string | 视频链接。 |
| `data.works[].desc` | string / null | 正文。 |
| `data.works[].content` | string / null | 正文 (同 desc) |
| `data.works[].createTime` | number / null | 发布时间秒级时间戳。 |
| `data.works[].createdISO` | string / null | 发布时间 ISO。 |
| `data.works[].publishedAt` | number / null | 发布时间毫秒时间戳。 |
| `data.works[].cover` | string / null | 封面。 |
| `data.works[].playUrl` | string / null | 播放地址 (有时效) |
| `data.works[].duration` | number / null | 时长 (秒) |
| `data.works[].width` | number / null | 宽。 |
| `data.works[].height` | number / null | 高。 |
| `data.works[].stats` | object | 计数。 |
| `data.works[].stats.diggCount` | number / null | 点赞数。 |
| `data.works[].stats.shareCount` | number / null | 分享数。 |
| `data.works[].stats.commentCount` | number / null | 评论数。 |
| `data.works[].stats.playCount` | number / null | 播放数。 |
| `data.works[].stats.collectCount` | number / null | 收藏数。 |
| `data.works[].stats.repostCount` | number / null | 转发数。 |
| `data.works[].isPinned` | boolean | 是否置顶。 |
| `data.works[].isAd` | boolean | 是否广告。 |
| `data.works[].hashtags` | string[] | 话题名 (不含 #) |
| `data.works[].music` | object / null | 背景音乐。 |
| `data.works[].music.id` | string | 音乐 id。 |
| `data.works[].music.title` | string / null | 音乐名。 |
| `data.works[].music.authorName` | string / null | 音乐作者。 |

### 响应码规则

#### 基础规则

- 静态状态和错误恢复见[公共响应码基本规则](../api.md#response-codes)。

#### 业务规则

- 保留响应原有字段及类型。
- Pango 通常按有效主页主体计点。附带的首屏作品以 `billing` 的计量口径为准。

### 请求示例

```json
{
  "target": "https://www.tiktok.com/@scout2015"
}
```

---

<a id="tiktok-post"></a>

## 接口：TikTok 视频详情（`post`）

### 调用规范

- 基本规则见[公共规则](../api.md#common-rules)。
- LinkFox 请求为 `POST /pangolinfo/social/tiktok/post`。
- Pangolinfo 上游请求为 `POST /api/v1/social/tiktok-post`。

### 请求参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `target` | string | 是 | 帖子链接 (支持短链)。 也可直接传视频 id (纯数字) 最短 1，最长 2048。 |

### 响应结构

根层级字段及成本响应头见[公共响应结构](../api.md#response-envelope)。以下是本操作的 `data` 字段。

| 字段 | 类型 | 说明 |
|------|------|------|
| `data` | object | 该操作的业务结果。 |
| `data.type` | string | 结果或来源对象类型。 取值为 `post`。 |
| `data.poster` | object | 作者。 |
| `data.poster.nickname` | string / null | 昵称, 没有时用用户名。 |
| `data.poster.username` | string / null | 用户名 (@ 后面那段) |
| `data.poster.name` | string / null | 用户名 (同 username) |
| `data.poster.avatar` | string / null | 头像。 |
| `data.poster.profileUrl` | string / null | 主页链接。 |
| `data.poster.signature` | string / null | 简介。 |
| `data.poster.id` | string / null | 用户 id。 |
| `data.poster.secUid` | string / null | secUid (tiktok-works 可直接传 options.secUid) |
| `data.poster.verified` | boolean | 是否认证。 |
| `data.poster.privateAccount` | boolean | 是否私密账号。 |
| `data.post` | object | 来源定义字段，保留原值。 |
| `data.post.like` | number | 点赞数。 |
| `data.post.commentCount` | number | 评论数。 |
| `data.post.favorite` | number | 收藏数。 |
| `data.post.share` | number | 分享数。 |
| `data.post.playCount` | number | 播放数。 |
| `data.post.repostCount` | number | 转发数。 |
| `data.post.publishedAt` | object / null | 发布时间 (text 为 ISO) |
| `data.post.publishedAt.text` | string / null | 上游原始时间文本。 |
| `data.post.publishedAt.value` | number / null | 解析后的毫秒时间戳。 解析失败为 null。 |
| `data.post.captionText` | object | 正文。 |
| `data.post.captionText.desc` | string | 正文。 |
| `data.post.relatedTags` | object[] | 话题列表。 |
| `data.post.relatedTags[].text` | string / null | 话题 (含 #) |
| `data.post.relatedTags[].href` | string / null | 话题页链接。 |
| `data.post.durationSec` | number / null | 视频时长 (秒) |
| `data.post.videoId` | string | 视频 id。 |
| `data.post.url` | string | 视频链接。 |
| `data.post.challenges` | object[] | 话题详情。 |
| `data.post.challenges[].id` | string / null | 话题 id。 |
| `data.post.challenges[].title` | string / null | 话题名。 |
| `data.post.challenges[].desc` | string / null | 话题介绍。 |
| `data.post.challenges[].cover` | string / null | 话题封面。 |
| `data.post.mentions` | object[] | 正文里的 @ 提及。 |
| `data.post.mentions[].type` | string | 类型。 取值为 `hashtag`、`mention`、`other`。 |
| `data.post.mentions[].text` | string / null | 文本 (话题名 / 被提及用户名) |
| `data.post.mentions[].hashtagId` | string / null | 话题 id。 |
| `data.post.mentions[].userId` | string / null | 被提及用户 id。 |
| `data.post.mentions[].userUniqueId` | string / null | 被提及用户名。 |
| `data.post.mentions[].start` | number / null | 在正文中的起始位置。 |
| `data.post.mentions[].end` | number / null | 在正文中的结束位置。 |
| `data.post.hashtags` | object[] | 正文里的话题。 |
| `data.post.hashtags[].type` | string | 类型。 取值为 `hashtag`、`mention`、`other`。 |
| `data.post.hashtags[].text` | string / null | 文本 (话题名 / 被提及用户名) |
| `data.post.hashtags[].hashtagId` | string / null | 话题 id。 |
| `data.post.hashtags[].userId` | string / null | 被提及用户 id。 |
| `data.post.hashtags[].userUniqueId` | string / null | 被提及用户名。 |
| `data.post.hashtags[].start` | number / null | 在正文中的起始位置。 |
| `data.post.hashtags[].end` | number / null | 在正文中的结束位置。 |
| `data.post.video` | object | 视频信息。 |
| `data.post.video.width` | number / null | 宽 (px) |
| `data.post.video.height` | number / null | 高 (px) |
| `data.post.video.ratio` | string / null | 清晰度, 如 540p。 |
| `data.post.video.format` | string / null | 格式, 如 mp4。 |
| `data.post.video.bitrate` | number / null | 码率。 |
| `data.post.video.definition` | string / null | 清晰度。 |
| `data.post.video.cover` | string / null | 封面。 |
| `data.post.video.originCover` | string / null | 原始封面。 |
| `data.post.video.dynamicCover` | string / null | 动态封面。 |
| `data.post.video.playAddr` | string / null | 播放地址 (有时效) |
| `data.post.video.downloadAddr` | string / null | 下载地址 (匿名通常为 null) |
| `data.post.images` | object[] | 图文帖的图片。 普通视频为空。 |
| `data.post.images[].url` | string | 图片链接。 |
| `data.post.images[].width` | number / null | 宽。 |
| `data.post.images[].height` | number / null | 高。 |
| `data.post.music` | object / null | 背景音乐。 |
| `data.post.music.id` | string / null | 音乐 id。 |
| `data.post.music.title` | string / null | 音乐名。 |
| `data.post.music.authorName` | string / null | 音乐作者。 |
| `data.post.music.album` | string / null | 专辑。 |
| `data.post.music.original` | boolean | 是否原声。 |
| `data.post.music.durationSec` | number / null | 时长 (秒) |
| `data.post.music.playUrl` | string / null | 音频地址。 |
| `data.post.music.cover` | string / null | 音乐封面。 |
| `data.post.poi` | object / null | 标记的地点。 没有为 null。 |
| `data.post.poi.id` | string / null | 地点 id。 |
| `data.post.poi.name` | string / null | 地点名。 |
| `data.post.poi.address` | string / null | 地址。 |
| `data.post.poi.city` | string / null | 城市。 |
| `data.post.poi.country` | string / null | 国家。 |
| `data.post.locationCreated` | string / null | 发布地区代码。 |
| `data.post.textLanguage` | string / null | 正文语言代码。 |
| `data.post.categoryType` | number / null | 内容分类编号 (平台内部) |
| `data.post.diversificationLabels` | string[] | 内容分类标签。 |
| `data.post.suggestedWords` | string[] | 推荐搜索词。 |
| `data.post.aigcDescription` | string / null | AI 生成内容声明。 |
| `data.post.isAd` | boolean | 是否广告。 |
| `data.post.isPinned` | boolean | 是否在作者主页置顶。 |
| `data.post.privateItem` | boolean | 是否私密作品。 |
| `data.post.duetEnabled` | boolean | 是否允许合拍。 |
| `data.post.stitchEnabled` | boolean | 是否允许拼接。 |
| `data.post.shareEnabled` | boolean | 是否允许分享。 |
| `data.comments` | object[] | 顶层评论。 |
| `data.comments[].timeText` | object / null | 评论时间 (text 为 ISO) |
| `data.comments[].timeText.text` | string / null | 上游原始时间文本。 |
| `data.comments[].timeText.value` | number / null | 解析后的毫秒时间戳。 解析失败为 null。 |
| `data.comments[].content` | string / null | 评论内容。 |
| `data.comments[].likes` | number | 点赞数。 |
| `data.comments[].avatar` | string / null | 评论者头像。 |
| `data.comments[].nickname` | string / null | 评论者昵称, 没有时用用户名。 |
| `data.comments[].nativeId` | string | 评论 id。 回复模式传 options.commentId 用它。 |
| `data.comments[].replyCount` | number | 回复数。 |
| `data.comments[].profileUrl` | string / null | 评论者主页。 |
| `data.comments[].parentId` | string / null | 所属顶层评论 id。 顶层评论为 null。 |
| `data.comments[].replyToReplyId` | string / null | 被回复的那条回复 id (楼中楼)。 直接回复评论为 null。 |
| `data.comments[].username` | string / null | 评论者用户名 (@ 后面那段) |
| `data.comments[].userId` | string / null | 评论者 id。 |
| `data.comments[].secUid` | string / null | 评论者 secUid。 |
| `data.comments[].verified` | boolean | 评论者是否认证。 |
| `data.comments[].language` | string / null | 评论语言代码 (un = 未识别) |
| `data.comments[].isAuthorDigged` | boolean | 作者是否点赞了这条评论。 |
| `data.comments[].isPinned` | boolean | 是否置顶。 |
| `data.comments[].images` | string[] | 评论图片链接。 |
| `data.comments[].labels` | any[] | 评论标签 (上游原样) |
| `data.comments[].replys` | object[] | 随评论附带的一级回复。 |
| `data.comments[].replys[].timeText` | object / null | 评论时间 (text 为 ISO) |
| `data.comments[].replys[].timeText.text` | string / null | 上游原始时间文本。 |
| `data.comments[].replys[].timeText.value` | number / null | 解析后的毫秒时间戳。 解析失败为 null。 |
| `data.comments[].replys[].content` | string / null | 评论内容。 |
| `data.comments[].replys[].likes` | number | 点赞数。 |
| `data.comments[].replys[].avatar` | string / null | 评论者头像。 |
| `data.comments[].replys[].nickname` | string / null | 评论者昵称, 没有时用用户名。 |
| `data.comments[].replys[].nativeId` | string | 评论 id。 回复模式传 options.commentId 用它。 |
| `data.comments[].replys[].replyCount` | number | 回复数。 |
| `data.comments[].replys[].profileUrl` | string / null | 评论者主页。 |
| `data.comments[].replys[].parentId` | string / null | 所属顶层评论 id。 顶层评论为 null。 |
| `data.comments[].replys[].replyToReplyId` | string / null | 被回复的那条回复 id (楼中楼)。 直接回复评论为 null。 |
| `data.comments[].replys[].username` | string / null | 评论者用户名 (@ 后面那段) |
| `data.comments[].replys[].userId` | string / null | 评论者 id。 |
| `data.comments[].replys[].secUid` | string / null | 评论者 secUid。 |
| `data.comments[].replys[].verified` | boolean | 评论者是否认证。 |
| `data.comments[].replys[].language` | string / null | 评论语言代码 (un = 未识别) |
| `data.comments[].replys[].isAuthorDigged` | boolean | 作者是否点赞了这条评论。 |
| `data.comments[].replys[].isPinned` | boolean | 是否置顶。 |
| `data.comments[].replys[].images` | string[] | 评论图片链接。 |
| `data.comments[].replys[].labels` | any[] | 评论标签 (上游原样) |
| `data.comments[].replys[].replys` | any[] | 不再向下展开, 恒为空。 |
| `data.pagination` | object | 评论分页。 |
| `data.pagination.comments` | object | 来源定义字段，保留原值。 |
| `data.pagination.comments.cursor` | string / null | 下一页游标, 传回 options.cursor 续取。 |
| `data.pagination.comments.hasMore` | boolean | 是否还有更多。 |

### 响应码规则

#### 基础规则

- 静态状态和错误恢复见[公共响应码基本规则](../api.md#response-codes)。

#### 业务规则

- 保留响应原有字段及类型。
- Pango 通常按一个有效主体计点。附带首屏评论或回复以 `billing` 的计量口径为准。

### 请求示例

```json
{
  "target": "https://www.tiktok.com/@scout2015/video/6718335390845095173"
}
```

---

<a id="tiktok-search"></a>

## 接口：TikTok 关键词搜索（`search`）

### 调用规范

- 基本规则见[公共规则](../api.md#common-rules)。
- LinkFox 请求为 `POST /pangolinfo/social/tiktok/search`。
- Pangolinfo 上游请求为 `POST /api/v1/social/tiktok-search`。

### 请求参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `target` | string | 是 | 搜索关键词。 最短 1，最长 2048。 |
| `options` | object | 否 | 该操作支持的分页和筛选参数。 |
| `options.maxPages` | integer | 否 | 每次请求采集的最大页数。默认 1，最大 5。仍有后续时，按对应游标续页。 |
| `options.type` | string | 否 | 搜索类型, 默认 video。可选值：video / user。 取值为 `video`、`user`。 |
| `options.cursor` | string | 否 | 续页: 上次输出的 pagination.cursor。 |

### 响应结构

根层级字段及成本响应头见[公共响应结构](../api.md#response-envelope)。以下是本操作的 `data` 字段。

| 字段 | 类型 | 说明 |
|------|------|------|
| `data` | object | 该操作的业务结果。 |
| `data.videos` | object[] | 视频结果, 字段同 tiktok-works 作品。 options.type=user 时为空。 |
| `data.videos[].workId` | string | 视频 id。 |
| `data.videos[].parentId` | string | 作者 id。 |
| `data.videos[].type` | string | 作品类型。 取值为 `video`。 |
| `data.videos[].videoId` | string | 视频 id (同 workId) |
| `data.videos[].url` | string | 视频链接。 |
| `data.videos[].desc` | string / null | 正文。 |
| `data.videos[].content` | string / null | 正文 (同 desc) |
| `data.videos[].createTime` | number / null | 发布时间秒级时间戳。 |
| `data.videos[].createdISO` | string / null | 发布时间 ISO。 |
| `data.videos[].publishedAt` | number / null | 发布时间毫秒时间戳。 |
| `data.videos[].cover` | string / null | 封面。 |
| `data.videos[].playUrl` | string / null | 播放地址 (有时效) |
| `data.videos[].duration` | number / null | 时长 (秒) |
| `data.videos[].width` | number / null | 宽。 |
| `data.videos[].height` | number / null | 高。 |
| `data.videos[].stats` | object | 计数。 |
| `data.videos[].stats.diggCount` | number / null | 点赞数。 |
| `data.videos[].stats.shareCount` | number / null | 分享数。 |
| `data.videos[].stats.commentCount` | number / null | 评论数。 |
| `data.videos[].stats.playCount` | number / null | 播放数。 |
| `data.videos[].stats.collectCount` | number / null | 收藏数。 |
| `data.videos[].stats.repostCount` | number / null | 转发数。 |
| `data.videos[].isPinned` | boolean | 是否置顶。 |
| `data.videos[].isAd` | boolean | 是否广告。 |
| `data.videos[].hashtags` | string[] | 话题名 (不含 #) |
| `data.videos[].music` | object / null | 背景音乐。 |
| `data.videos[].music.id` | string | 音乐 id。 |
| `data.videos[].music.title` | string / null | 音乐名。 |
| `data.videos[].music.authorName` | string / null | 音乐作者。 |
| `data.videos[].author` | object | 作者。 |
| `data.videos[].author.id` | string / null | 作者 id。 |
| `data.videos[].author.uniqueId` | string / null | 用户名。 |
| `data.videos[].author.nickname` | string / null | 昵称。 |
| `data.videos[].author.secUid` | string / null | secUid。 |
| `data.videos[].author.avatar` | string / null | 头像。 |
| `data.videos[].author.verified` | boolean | 是否认证。 |
| `data.videos[].author.privateAccount` | boolean | 是否私密账号。 |
| `data.videos[].author.profileUrl` | string / null | 主页链接。 |
| `data.users` | object[] | 用户结果。 仅 options.type=user。 |
| `data.users[].userId` | string | 用户 id。 |
| `data.users[].secUid` | string / null | secUid (tiktok-works 可直接传 options.secUid) |
| `data.users[].username` | string / null | 用户名。 |
| `data.users[].nickname` | string / null | 昵称。 |
| `data.users[].signature` | string / null | 简介。 |
| `data.users[].avatar` | string / null | 头像。 |
| `data.users[].profileUrl` | string / null | 主页链接。 |
| `data.users[].followersCount` | number / null | 粉丝数。 |
| `data.users[].likesCount` | number / null | 获赞数。 |
| `data.users[].verifyReason` | string / null | 认证说明, 如 institution account。 未认证为 null。 |
| `data.count` | number | videos + users 条数。 |
| `data.pagination` | object | 下一页游标及是否还有数据。平台限制或到底时cursor为null、hasMore为false。 |
| `data.pagination.cursor` | string / null | 下一页游标, 传回 options.cursor 续取。 |
| `data.pagination.hasMore` | boolean | 是否还有更多。 |

### 响应码规则

#### 基础规则

- 静态状态和错误恢复见[公共响应码基本规则](../api.md#response-codes)。

#### 业务规则

- 按 `type` 区分视频和用户，读取对应列表。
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

<a id="tiktok-stats"></a>

## 接口：TikTok 互动统计（`stats`）

### 调用规范

- 基本规则见[公共规则](../api.md#common-rules)。
- LinkFox 请求为 `POST /pangolinfo/social/tiktok/stats`。
- Pangolinfo 上游请求为 `POST /api/v1/social/tiktok-stats`。

### 请求参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `target` | string | 是 | 帖子链接。 也可直接传视频 id (纯数字) 最短 1，最长 2048。 |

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
  "target": "https://www.tiktok.com/@scout2015/video/6718335390845095173"
}
```

---

<a id="tiktok-transcript"></a>

## 接口：TikTok 字幕与逐字稿（`transcript`）

### 调用规范

- 基本规则见[公共规则](../api.md#common-rules)。
- LinkFox 请求为 `POST /pangolinfo/social/tiktok/transcript`。
- Pangolinfo 上游请求为 `POST /api/v1/social/tiktok-transcript`。

### 请求参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `target` | string | 是 | 视频链接。 也可直接传视频 id (纯数字) 最短 1，最长 2048。 |
| `options` | object | 否 | 该操作支持的分页和筛选参数。 |
| `options.lang` | string | 否 | 字幕语言代码, 如 en。 没有该语言时用默认轨 (人工字幕优先) |

### 响应结构

根层级字段及成本响应头见[公共响应结构](../api.md#response-envelope)。以下是本操作的 `data` 字段。

| 字段 | 类型 | 说明 |
|------|------|------|
| `data` | object | 该操作的业务结果。 |
| `data.type` | string | 结果或来源对象类型。 取值为 `transcript`。 |
| `data.videoId` | string | 视频 id。 |
| `data.url` | string | 视频链接。 |
| `data.language` | object / null | 本次返回的字幕轨。 视频没有字幕为 null。 |
| `data.language.code` | string / null | 语言代码, 如 en。 |
| `data.language.name` | string / null | 语言名称 (平台原文) |
| `data.language.isAutoGenerated` | boolean | 是否自动生成 (语音识别) |
| `data.language.isTranslatable` | boolean | 仅 youtube: 是否支持机器翻译。 |
| `data.tracks` | object[] | 视频全部字幕轨。 |
| `data.tracks[].code` | string / null | 语言代码, 如 en。 |
| `data.tracks[].name` | string / null | 语言名称 (平台原文) |
| `data.tracks[].isAutoGenerated` | boolean | 是否自动生成 (语音识别) |
| `data.tracks[].isTranslatable` | boolean | 仅 youtube: 是否支持机器翻译。 |
| `data.segments` | object[] | 字幕分段。 没有字幕为空数组。 |
| `data.segments[].startMs` | number | 相对视频开头的毫秒数。 |
| `data.segments[].durationMs` | number | 持续毫秒数。 |
| `data.segments[].text` | string | 字幕文本。 |
| `data.text` | string | 全部分段拼接的纯文本。 |

### 响应码规则

#### 基础规则

- 静态状态和错误恢复见[公共响应码基本规则](../api.md#response-codes)。

#### 业务规则

- 可以指定字幕语言。缺少该语言时，以接口实际返回的 `language` 和 `tracks` 为准。
- Pango 每份非空字幕轨通常计 0.8 积点，同轨的片段不分开计量。优先按 `segments` 的时间顺序展示。

### 请求示例

```json
{
  "target": "https://www.tiktok.com/@nasa/video/7697300954667994381"
}
```

---

<a id="tiktok-works"></a>

## 接口：TikTok 作品列表（`works`）

### 调用规范

- 基本规则见[公共规则](../api.md#common-rules)。
- LinkFox 请求为 `POST /pangolinfo/social/tiktok/works`。
- Pangolinfo 上游请求为 `POST /api/v1/social/tiktok-works`。

### 请求参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `target` | string | 是 | 主页链接。 也可直接传用户名 (可带 @) 最短 1，最长 2048。 |
| `options` | object | 否 | 该操作支持的分页和筛选参数。 |
| `options.secUid` | string | 否 | 资料里的 secUid。 给了就不再请求主页。 |
| `options.cursor` | string | 否 | 续页: 上次输出的 pagination.cursor。 |

### 响应结构

根层级字段及成本响应头见[公共响应结构](../api.md#response-envelope)。以下是本操作的 `data` 字段。

| 字段 | 类型 | 说明 |
|------|------|------|
| `data` | object | 该操作的业务结果。 |
| `data.type` | string | 结果或来源对象类型。 取值为 `works`。 |
| `data.secUid` | string | 作者 secUid (续取时传 options.secUid 可省一次主页请求) |
| `data.works` | object[] | 作品列表。 |
| `data.works[].workId` | string | 视频 id。 |
| `data.works[].parentId` | string | 作者 id。 |
| `data.works[].type` | string | 作品类型。 取值为 `video`。 |
| `data.works[].videoId` | string | 视频 id (同 workId) |
| `data.works[].url` | string | 视频链接。 |
| `data.works[].desc` | string / null | 正文。 |
| `data.works[].content` | string / null | 正文 (同 desc) |
| `data.works[].createTime` | number / null | 发布时间秒级时间戳。 |
| `data.works[].createdISO` | string / null | 发布时间 ISO。 |
| `data.works[].publishedAt` | number / null | 发布时间毫秒时间戳。 |
| `data.works[].cover` | string / null | 封面。 |
| `data.works[].playUrl` | string / null | 播放地址 (有时效) |
| `data.works[].duration` | number / null | 时长 (秒) |
| `data.works[].width` | number / null | 宽。 |
| `data.works[].height` | number / null | 高。 |
| `data.works[].stats` | object | 计数。 |
| `data.works[].stats.diggCount` | number / null | 点赞数。 |
| `data.works[].stats.shareCount` | number / null | 分享数。 |
| `data.works[].stats.commentCount` | number / null | 评论数。 |
| `data.works[].stats.playCount` | number / null | 播放数。 |
| `data.works[].stats.collectCount` | number / null | 收藏数。 |
| `data.works[].stats.repostCount` | number / null | 转发数。 |
| `data.works[].isPinned` | boolean | 是否置顶。 |
| `data.works[].isAd` | boolean | 是否广告。 |
| `data.works[].hashtags` | string[] | 话题名 (不含 #) |
| `data.works[].music` | object / null | 背景音乐。 |
| `data.works[].music.id` | string | 音乐 id。 |
| `data.works[].music.title` | string / null | 音乐名。 |
| `data.works[].music.authorName` | string / null | 音乐作者。 |
| `data.pagination` | object | 游标为时间戳, 传 options.cursor 续取。 |
| `data.pagination.cursor` | string / null | 下一页游标, 传回 options.cursor 续取。 |
| `data.pagination.hasMore` | boolean | 是否还有更多。 |

### 响应码规则

#### 基础规则

- 静态状态和错误恢复见[公共响应码基本规则](../api.md#response-codes)。

#### 业务规则

- 优先保留响应中的 `secUid` 与游标供同一账号续页。
- Pango 按本次返回的有效作品计点，翻页是独立请求。

### 请求示例

```json
{
  "target": "https://www.tiktok.com/@scout2015"
}
```
