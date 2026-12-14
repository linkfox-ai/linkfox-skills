# YouTube 接口参考

[返回接口总览](../api.md)

<a id="youtube-comments"></a>

## 接口：YouTube 评论（`comments`）

### 调用规范

- 基本规则见[公共规则](../api.md#common-rules)。
- LinkFox 请求为 `POST /pangolinfo/social/youtube/comments`。
- Pangolinfo 上游请求为 `POST /api/v1/social/youtube-comments`。

### 请求参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `target` | string | 是 | 帖子链接。 也可直接传视频 id (如 dQw4w9WgXcQ) 最短 1，最长 2048。 |
| `options` | object | 否 | 该操作支持的分页和筛选参数。 |
| `options.maxPages` | integer | 否 | 每次请求采集的最大页数。默认 1，最大 5。仍有后续时，按对应游标续页。 |
| `options.cursor` | string / null | 否 | 续取评论: 上次输出的 pagination.comments.cursor (top:/new: 前缀)。 回复模式: 必填, 评论输出的 replyCursor, 或上次输出的 pagination.cursor。 |
| `options.sort` | string | 否 | 不指定: 热门前两页 + 最新补齐。 指定则只采该排序。可选值：top / new。 取值为 `top`、`new`。 |
| `options.commentId` | string | 否 | 回复模式: 主评论 commentId (评论输出的 commentId) 最短 1。 |

### 响应结构

根层级字段及成本响应头见[公共响应结构](../api.md#response-envelope)。以下是本操作的 `data` 字段。

| 字段 | 类型 | 说明 |
|------|------|------|
| `data` | object | 该操作的业务结果。 |
| `data.type` | string | comments = 评论模式。 replies = 回复模式 (传了 options.commentId) 取值为 `comments`、`replies`。 |
| `data.commentsCount` | number / null | 评论模式: 评论总数。 |
| `data.comments` | object[] | 评论模式: 评论, 与 youtube-post 同形。 |
| `data.comments[].timeText` | object | 评论时间 (注意键是 timestamp 不是 value) |
| `data.comments[].timeText.text` | string / null | 相对时间原文, 如 "6 years ago (edited)"。 |
| `data.comments[].timeText.timestamp` | number / null | 按相对时间推算的毫秒时间戳 (近似值) |
| `data.comments[].content` | string / null | 评论内容。 |
| `data.comments[].likeCount` | number / null | 点赞数。 |
| `data.comments[].replyCount` | number / null | 回复数。 |
| `data.comments[].avatar` | string / null | 评论者头像。 |
| `data.comments[].nickname` | string / null | 评论者显示名 (@handle) |
| `data.comments[].profileUrl` | string / null | 评论者频道链接。 |
| `data.comments[].commentId` | string | 评论 id。 回复模式传 options.commentId 用它。 |
| `data.comments[].parentId` | string / null | 父评论 id。 顶层为 null。 |
| `data.comments[].authorChannelId` | string / null | 评论者频道 id。 |
| `data.comments[].authorIsVerified` | boolean | 评论者是否认证。 |
| `data.comments[].authorIsCreator` | boolean | 是否视频作者本人。 |
| `data.comments[].authorIsArtist` | boolean | 是否官方艺人频道。 |
| `data.comments[].replyLevel` | number / null | 层级: 0 顶层, 1 回复。 |
| `data.comments[].timestamps` | object[] | 正文里提到的视频时间点。 |
| `data.comments[].timestamps[].text` | string | 原文, 如 1:23。 |
| `data.comments[].timestamps[].seconds` | number | 秒数。 |
| `data.comments[].replyCursor` | string / null | 回复首页游标: 回复模式传 options.cursor (与 commentId 一起)。 无回复为 null。 |
| `data.comments[].replys` | object[] | 附带的一级回复。视频详情不主动展开回复，普通评论模式每条评论最多自动附带200条回复。 |
| `data.comments[].replys[].timeText` | object | 评论时间 (注意键是 timestamp 不是 value) |
| `data.comments[].replys[].timeText.text` | string / null | 相对时间原文, 如 "6 years ago (edited)"。 |
| `data.comments[].replys[].timeText.timestamp` | number / null | 按相对时间推算的毫秒时间戳 (近似值) |
| `data.comments[].replys[].content` | string / null | 评论内容。 |
| `data.comments[].replys[].likeCount` | number / null | 点赞数。 |
| `data.comments[].replys[].replyCount` | number / null | 回复数。 |
| `data.comments[].replys[].avatar` | string / null | 评论者头像。 |
| `data.comments[].replys[].nickname` | string / null | 评论者显示名 (@handle) |
| `data.comments[].replys[].profileUrl` | string / null | 评论者频道链接。 |
| `data.comments[].replys[].commentId` | string | 评论 id。 回复模式传 options.commentId 用它。 |
| `data.comments[].replys[].parentId` | string / null | 父评论 id。 顶层为 null。 |
| `data.comments[].replys[].authorChannelId` | string / null | 评论者频道 id。 |
| `data.comments[].replys[].authorIsVerified` | boolean | 评论者是否认证。 |
| `data.comments[].replys[].authorIsCreator` | boolean | 是否视频作者本人。 |
| `data.comments[].replys[].authorIsArtist` | boolean | 是否官方艺人频道。 |
| `data.comments[].replys[].replyLevel` | number / null | 层级: 0 顶层, 1 回复。 |
| `data.comments[].replys[].timestamps` | object[] | 正文里提到的视频时间点。 |
| `data.comments[].replys[].timestamps[].text` | string | 原文, 如 1:23。 |
| `data.comments[].replys[].timestamps[].seconds` | number | 秒数。 |
| `data.comments[].replys[].replyCursor` | string / null | 回复首页游标: 回复模式传 options.cursor (与 commentId 一起)。 无回复为 null。 |
| `data.comments[].replys[].replys` | any[] | 不再向下展开, 恒为空。 |
| `data.commentId` | string | 回复模式: 父评论 id。 |
| `data.replies` | object[] | 回复模式: 回复, 与评论 replys[] 同形。 |
| `data.replies[].timeText` | object | 评论时间 (注意键是 timestamp 不是 value) |
| `data.replies[].timeText.text` | string / null | 相对时间原文, 如 "6 years ago (edited)"。 |
| `data.replies[].timeText.timestamp` | number / null | 按相对时间推算的毫秒时间戳 (近似值) |
| `data.replies[].content` | string / null | 评论内容。 |
| `data.replies[].likeCount` | number / null | 点赞数。 |
| `data.replies[].replyCount` | number / null | 回复数。 |
| `data.replies[].avatar` | string / null | 评论者头像。 |
| `data.replies[].nickname` | string / null | 评论者显示名 (@handle) |
| `data.replies[].profileUrl` | string / null | 评论者频道链接。 |
| `data.replies[].commentId` | string | 评论 id。 回复模式传 options.commentId 用它。 |
| `data.replies[].parentId` | string / null | 父评论 id。 顶层为 null。 |
| `data.replies[].authorChannelId` | string / null | 评论者频道 id。 |
| `data.replies[].authorIsVerified` | boolean | 评论者是否认证。 |
| `data.replies[].authorIsCreator` | boolean | 是否视频作者本人。 |
| `data.replies[].authorIsArtist` | boolean | 是否官方艺人频道。 |
| `data.replies[].replyLevel` | number / null | 层级: 0 顶层, 1 回复。 |
| `data.replies[].timestamps` | object[] | 正文里提到的视频时间点。 |
| `data.replies[].timestamps[].text` | string | 原文, 如 1:23。 |
| `data.replies[].timestamps[].seconds` | number | 秒数。 |
| `data.replies[].replyCursor` | string / null | 回复首页游标: 回复模式传 options.cursor (与 commentId 一起)。 无回复为 null。 |
| `data.replies[].replys` | any[] | 不再向下展开, 恒为空。 |
| `data.pagination` | object | 评论模式: {comments: {cursor, hasMore}}。 回复模式: {cursor, hasMore}。 |
| `data.pagination.comments` | object | 来源定义字段，保留原值。 |
| `data.pagination.comments.cursor` | string / null | 下一页游标 (带排序前缀 top: / new:), 传回 options.cursor 续取。 |
| `data.pagination.comments.hasMore` | boolean | 是否还有更多。 |
| `data.pagination.cursor` | string / null | 下一页游标, 传回 options.cursor 续取。 |
| `data.pagination.hasMore` | boolean | 是否还有更多。 |

### 响应码规则

#### 基础规则

- 静态状态和错误恢复见[公共响应码基本规则](../api.md#response-codes)。

#### 业务规则

- `options.commentId` 可切换回复模式。以该模式对应的分页字段为准，独立调用按实际主体记录计点。
- Pango 按本次返回的有效评论或单独请求的有效回复计点。响应里的评论总量不可作为本次成本。

### 请求示例

```json
{
  "target": "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
  "options": {
    "maxPages": 1
  }
}
```

---

<a id="youtube-home"></a>

## 接口：YouTube 频道资料（`home`）

### 调用规范

- 基本规则见[公共规则](../api.md#common-rules)。
- LinkFox 请求为 `POST /pangolinfo/social/youtube/home`。
- Pangolinfo 上游请求为 `POST /api/v1/social/youtube-home`。

### 请求参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `target` | string | 是 | 主页链接。 也可直接传频道 id (UC...) 或 @handle。 最短 1，最长 2048。 |
| `options` | object | 否 | 该操作支持的分页和筛选参数。 |
| `options.tab` | string | 否 | 作品 tab, 默认按 URL 或 videos。可选值：videos / shorts / streams / playlists / featured / home。 取值为 `videos`、`shorts`、`streams`、`playlists`、`featured`、`home`。 |
| `options.includeAbout` | boolean | 否 | 额外拉 about 面板 (简介 / 国家 / 链接), 默认 true。 |
| `options.includeFeatured` | boolean | 否 | 额外拉首页 tab: profile.featured = {trailer 预告片, channels 精选频道, shelves 首页货架}。 默认 false。 |

### 响应结构

根层级字段及成本响应头见[公共响应结构](../api.md#response-envelope)。以下是本操作的 `data` 字段。

| 字段 | 类型 | 说明 |
|------|------|------|
| `data` | object | 该操作的业务结果。 |
| `data.type` | string | 结果或来源对象类型。 取值为 `home`。 |
| `data.profile` | object | 来源定义字段，保留原值。 |
| `data.profile.avatar` | string / null | 头像。 |
| `data.profile.nickname` | string / null | 频道名。 |
| `data.profile.handle` | string / null | @handle。 |
| `data.profile.accountId` | string / null | 频道 id。 |
| `data.profile.channelId` | string / null | 频道 id (同 accountId) |
| `data.profile.profileUrl` | string | 频道链接。 |
| `data.profile.verified` | boolean | 是否认证。 |
| `data.profile.subscriber` | number / null | 订阅数。 |
| `data.profile.videos` | number / null | 视频数。 |
| `data.profile.play` | number / null | 总播放数。 |
| `data.profile.introText` | string / null | 简介。 |
| `data.profile.bio` | string / null | 简介 (同 introText) |
| `data.profile.country` | string / null | 国家 / 地区。 |
| `data.profile.registerTime` | object | 注册时间。 |
| `data.profile.registerTime.text` | string / null | 原文, 如 Joined Jun 3, 2008。 |
| `data.profile.registerTime.timestamp` | number / null | 毫秒时间戳。 |
| `data.profile.links` | object[] | 频道外链。 |
| `data.profile.links[].title` | string / null | 链接标题。 |
| `data.profile.links[].url` | string / null | 链接。 |
| `data.profile.links[].favicon` | string / null | 图标。 |
| `data.profile.externalLinks` | string[] | 外链地址。 |
| `data.profile.businessEmail` | string / null | 商务邮箱。 匿名需人机验证, 通常为 null。 |
| `data.profile.contactEmail` | string / null | 同 businessEmail。 |
| `data.profile.businessEmailRequiresLogin` | boolean / null | 商务邮箱是否需要登录查看。 |
| `data.profile.keywords` | string / null | 频道关键词 (空格分隔) |
| `data.profile.familySafe` | boolean / null | 是否适合家庭。 |
| `data.profile.unlisted` | boolean / null | 是否不公开。 |
| `data.profile.banner` | object[] | 横幅图各尺寸。 |
| `data.profile.banner[].url` | string | 来源 URL。 |
| `data.profile.banner[].width` | number | 宽。 |
| `data.profile.banner[].height` | number | 高。 |
| `data.profile.tabs` | object[] | 频道 tab 列表。 |
| `data.profile.tabs[].title` | string / null | tab 名。 |
| `data.profile.tabs[].url` | string / null | tab 链接。 |
| `data.profile.hasPodcasts` | boolean | 是否有 Podcasts tab。 |
| `data.profile.featured` | object / null | 频道首页内容。 只有 options.includeFeatured 才有, 取不到为 null。 |
| `data.profile.featured.trailer` | object / null | 频道预告片。 |
| `data.profile.featured.trailer.videoId` | string / null | 视频 id。 |
| `data.profile.featured.trailer.url` | string / null | 视频链接。 |
| `data.profile.featured.trailer.title` | string / null | 标题。 |
| `data.profile.featured.trailer.description` | string / null | 简介。 |
| `data.profile.featured.trailer.views` | number / null | 播放数。 |
| `data.profile.featured.trailer.publishTime` | string / null | 发布时间文案。 |
| `data.profile.featured.channels` | object[] | 首页推荐的其他频道。 |
| `data.profile.featured.channels[].channelId` | string / null | 频道 id。 |
| `data.profile.featured.channels[].title` | string / null | 频道名。 |
| `data.profile.featured.channels[].url` | string / null | 频道链接。 |
| `data.profile.featured.channels[].avatar` | string / null | 头像。 |
| `data.profile.featured.channels[].subscriber` | number / null | 订阅数。 |
| `data.profile.featured.channels[].videos` | number / null | 视频数。 |
| `data.profile.featured.channels[].shelf` | string / null | 所在货架标题。 |
| `data.profile.featured.shelves` | object[] | 首页各货架 (热门视频 / 直播 / 播放列表 …) |
| `data.profile.featured.shelves[].title` | string / null | 货架标题。 |
| `data.profile.featured.shelves[].items` | object[] | 货架条目。 |
| `data.profile.featured.shelves[].items[].workId` | string / null | 作品 id (视频 id / 播放列表 id) |
| `data.profile.featured.shelves[].items[].videoId` | string / null | 视频 id。 播放列表为 null。 |
| `data.profile.featured.shelves[].items[].workType` | string | 作品类型。 取值为 `video`、`short`、`playlist`、`lockup`。 |
| `data.profile.featured.shelves[].items[].kind` | string | 同 workType。 取值为 `video`、`short`、`playlist`、`lockup`。 |
| `data.profile.featured.shelves[].items[].url` | string / null | 链接。 |
| `data.profile.featured.shelves[].items[].title` | string / null | 标题。 |
| `data.profile.featured.shelves[].items[].thumbnail` | string / null | 封面 (最大尺寸) |
| `data.profile.featured.shelves[].items[].cover` | string / null | 封面 (同 thumbnail) |
| `data.profile.featured.shelves[].items[].views` | number / null | 播放数 (由文案解析, 如 1.2M → 1200000) |
| `data.profile.featured.shelves[].items[].publishTime` | string / null | 发布时间文案, 如 7 days ago。 Shorts 没有。 |
| `data.profile.featured.shelves[].items[].durationText` | string / null | 时长文案, 如 9:18。 Shorts 没有。 |
| `data.profile.featured.shelves[].items[].durationSec` | number / null | 时长 (秒)。 Shorts 没有。 |
| `data.profile.featured.shelves[].items[].playlistId` | string / null | 播放列表 id。 视频为 null。 |
| `data.profile.featured.shelves[].items[].contentId` | string / null | 上游内容 id。 |
| `data.profile.featured.shelves[].items[].contentType` | string / null | 上游内容类型, 如 LOCKUP_CONTENT_TYPE_VIDEO。 |
| `data.profile.featured.shelves[].items[].channelId` | string / null | 所属频道 id (推荐视频才有。 频道自己的作品为 null) |
| `data.profile.featured.shelves[].items[].channelHandle` | string / null | 所属频道 @handle。 |
| `data.profile.featured.shelves[].items[].channelName` | string / null | 所属频道名 (推荐视频的第一行文案。 直播预告可能是 "12 waiting") |
| `data.profile.featured.shelves[].items[].accessibilityText` | string / null | 仅 Shorts: 无障碍描述。 |
| `data.profile.targetUrl` | string | 请求的链接。 |
| `data.profile.tab` | string | 作品取自哪个 tab: videos / shorts / streams / playlists …。 |
| `data.works` | object[] | 作品 (默认 videos tab, URL 或 options.tab 指定) |
| `data.works[].workId` | string / null | 作品 id (视频 id / 播放列表 id) |
| `data.works[].videoId` | string / null | 视频 id。 播放列表为 null。 |
| `data.works[].workType` | string | 作品类型。 取值为 `video`、`short`、`playlist`、`lockup`。 |
| `data.works[].kind` | string | 同 workType。 取值为 `video`、`short`、`playlist`、`lockup`。 |
| `data.works[].url` | string / null | 链接。 |
| `data.works[].title` | string / null | 标题。 |
| `data.works[].thumbnail` | string / null | 封面 (最大尺寸) |
| `data.works[].cover` | string / null | 封面 (同 thumbnail) |
| `data.works[].views` | number / null | 播放数 (由文案解析, 如 1.2M → 1200000) |
| `data.works[].publishTime` | string / null | 发布时间文案, 如 7 days ago。 Shorts 没有。 |
| `data.works[].durationText` | string / null | 时长文案, 如 9:18。 Shorts 没有。 |
| `data.works[].durationSec` | number / null | 时长 (秒)。 Shorts 没有。 |
| `data.works[].playlistId` | string / null | 播放列表 id。 视频为 null。 |
| `data.works[].contentId` | string / null | 上游内容 id。 |
| `data.works[].contentType` | string / null | 上游内容类型, 如 LOCKUP_CONTENT_TYPE_VIDEO。 |
| `data.works[].channelId` | string / null | 所属频道 id (推荐视频才有。 频道自己的作品为 null) |
| `data.works[].channelHandle` | string / null | 所属频道 @handle。 |
| `data.works[].channelName` | string / null | 所属频道名 (推荐视频的第一行文案。 直播预告可能是 "12 waiting") |
| `data.works[].accessibilityText` | string / null | 仅 Shorts: 无障碍描述。 |
| `data.pagination` | object | 作品分页。 |
| `data.pagination.cursor` | string / null | 下一页游标, 传回 options.cursor 续取。 |
| `data.pagination.hasMore` | boolean | 是否还有更多。 |

### 响应码规则

#### 基础规则

- 静态状态和错误恢复见[公共响应码基本规则](../api.md#response-codes)。

#### 业务规则

- 资料和作品受选择的频道页面分类及 `includeAbout`、`includeFeatured` 影响。
- Pango 通常按有效主页主体计点。附带的首屏作品以 `billing` 的计量口径为准。

### 请求示例

```json
{
  "target": "https://www.youtube.com/@NASA"
}
```

---

<a id="youtube-post"></a>

## 接口：YouTube 视频详情（`post`）

### 调用规范

- 基本规则见[公共规则](../api.md#common-rules)。
- LinkFox 请求为 `POST /pangolinfo/social/youtube/post`。
- Pangolinfo 上游请求为 `POST /api/v1/social/youtube-post`。

### 请求参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `target` | string | 是 | 帖子链接 (支持短链)。 也可直接传视频 id (如 dQw4w9WgXcQ) 最短 1，最长 2048。 |
| `options` | object | 否 | 该操作支持的分页和筛选参数。 |
| `options.includeFormats` | boolean | 否 | 额外返回画质 / 编码 / 音轨列表 post.formats。 直链约 6 小时过期且绑定出口 IP。 默认 false。 |

### 响应结构

根层级字段及成本响应头见[公共响应结构](../api.md#response-envelope)。以下是本操作的 `data` 字段。

| 字段 | 类型 | 说明 |
|------|------|------|
| `data` | object | 该操作的业务结果。 |
| `data.type` | string | 结果或来源对象类型。 取值为 `post`。 |
| `data.poster` | object | 作者。 |
| `data.poster.nickname` | string / null | 频道名。 |
| `data.poster.avatar` | string / null | 视频首张缩略图 (兼容旧键。 接口不给频道头像) |
| `data.poster.profileUrl` | string / null | 频道 @handle 链接。 |
| `data.poster.channelId` | string / null | 频道 id。 |
| `data.poster.handle` | string / null | @handle。 |
| `data.poster.channelUrl` | string / null | 频道 id 链接。 |
| `data.post` | object | 来源定义字段，保留原值。 |
| `data.post.title` | string / null | 标题。 |
| `data.post.captionText` | string / null | 简介。 |
| `data.post.publishedAt` | object / null | 发布时间 (text 为带时区的 ISO) |
| `data.post.publishedAt.text` | string / null | 上游原始时间文本。 |
| `data.post.publishedAt.value` | number / null | 解析后的毫秒时间戳。 解析失败为 null。 |
| `data.post.views` | number | 播放数。 |
| `data.post.likes` | number | 点赞数。 |
| `data.post.commentsCount` | number | 评论数。 |
| `data.post.videoId` | string | 视频 id。 |
| `data.post.url` | string | 视频链接 (Shorts 为 /shorts/ 链接) |
| `data.post.isShort` | boolean | 是否 Shorts。 |
| `data.post.durationSec` | number / null | 时长 (秒) |
| `data.post.uploadDate` | string / null | 上传时间。 |
| `data.post.category` | string / null | 分类。 |
| `data.post.keywords` | string[] | 标签。 |
| `data.post.thumbnails` | object[] | 缩略图各尺寸。 |
| `data.post.thumbnails[].url` | string | 来源 URL。 |
| `data.post.thumbnails[].width` | number | 宽。 |
| `data.post.thumbnails[].height` | number | 高。 |
| `data.post.isLiveContent` | boolean | 是否直播内容。 |
| `data.post.isLiveNow` | boolean | 是否正在直播。 |
| `data.post.liveStartTimestamp` | string / null | 直播开始时间。 |
| `data.post.liveEndTimestamp` | string / null | 直播结束时间。 |
| `data.post.isPrivate` | boolean | 是否私享。 |
| `data.post.isUnlisted` | boolean | 是否不公开 (仅链接可见) |
| `data.post.isFamilySafe` | boolean | 是否适合家庭。 |
| `data.post.allowRatings` | boolean | 是否允许点赞。 |
| `data.post.playabilityStatus` | string / null | 播放状态 (匿名网页端常为 UNPLAYABLE, 不影响采集) |
| `data.post.availableCountriesCount` | number / null | 可播放的国家 / 地区数。 |
| `data.post.chapters` | object[] | 章节。 没有为空。 |
| `data.post.chapters[].title` | string / null | 章节标题。 |
| `data.post.chapters[].startMs` | number | 开始毫秒。 |
| `data.post.chapters[].thumbnail` | string / null | 章节缩略图。 |
| `data.post.related` | object[] | 相关推荐视频。 |
| `data.post.related[].workId` | string / null | 作品 id (视频 id / 播放列表 id) |
| `data.post.related[].videoId` | string / null | 视频 id。 播放列表为 null。 |
| `data.post.related[].workType` | string | 作品类型。 取值为 `video`、`short`、`playlist`、`lockup`。 |
| `data.post.related[].kind` | string | 同 workType。 取值为 `video`、`short`、`playlist`、`lockup`。 |
| `data.post.related[].url` | string / null | 链接。 |
| `data.post.related[].title` | string / null | 标题。 |
| `data.post.related[].thumbnail` | string / null | 封面 (最大尺寸) |
| `data.post.related[].cover` | string / null | 封面 (同 thumbnail) |
| `data.post.related[].views` | number / null | 播放数 (由文案解析, 如 1.2M → 1200000) |
| `data.post.related[].publishTime` | string / null | 发布时间文案, 如 7 days ago。 Shorts 没有。 |
| `data.post.related[].durationText` | string / null | 时长文案, 如 9:18。 Shorts 没有。 |
| `data.post.related[].durationSec` | number / null | 时长 (秒)。 Shorts 没有。 |
| `data.post.related[].playlistId` | string / null | 播放列表 id。 视频为 null。 |
| `data.post.related[].contentId` | string / null | 上游内容 id。 |
| `data.post.related[].contentType` | string / null | 上游内容类型, 如 LOCKUP_CONTENT_TYPE_VIDEO。 |
| `data.post.related[].channelId` | string / null | 所属频道 id (推荐视频才有。 频道自己的作品为 null) |
| `data.post.related[].channelHandle` | string / null | 所属频道 @handle。 |
| `data.post.related[].channelName` | string / null | 所属频道名 (推荐视频的第一行文案。 直播预告可能是 "12 waiting") |
| `data.post.related[].accessibilityText` | string / null | 仅 Shorts: 无障碍描述。 |
| `data.post.formats` | object[] | 画质 / 编码 / 音轨列表。 只有 options.includeFormats 才有。 |
| `data.post.formats[].itag` | number | 格式编号。 |
| `data.post.formats[].mimeType` | string / null | MIME 类型, 如 video/mp4。 |
| `data.post.formats[].codecs` | string / null | 编码, 如 avc1.42001E, mp4a.40.2。 |
| `data.post.formats[].hasVideo` | boolean | 是否含视频。 |
| `data.post.formats[].hasAudio` | boolean | 是否含音频。 |
| `data.post.formats[].qualityLabel` | string / null | 清晰度, 如 1080p。 纯音频为 null。 |
| `data.post.formats[].width` | number / null | 宽。 |
| `data.post.formats[].height` | number / null | 高。 |
| `data.post.formats[].fps` | number / null | 帧率。 |
| `data.post.formats[].bitrate` | number / null | 码率。 |
| `data.post.formats[].contentLength` | number / null | 文件大小 (字节) |
| `data.post.formats[].audioQuality` | string / null | 音质: AUDIO_QUALITY_LOW / MEDIUM …。 |
| `data.post.formats[].audioSampleRate` | number / null | 采样率。 |
| `data.post.formats[].audioChannels` | number / null | 声道数。 |
| `data.post.formats[].audioTrack` | object / null | 多音轨视频的音轨。 单音轨为 null。 |
| `data.post.formats[].audioTrack.id` | string / null | 音轨 id。 |
| `data.post.formats[].audioTrack.name` | string / null | 音轨名。 |
| `data.post.formats[].audioTrack.isDefault` | boolean | 是否默认音轨。 |
| `data.post.formats[].url` | string / null | 直链 (约 6 小时过期, 绑定出口 IP) |
| `data.comments` | object[] | 顶层评论 (回复挂在 replys 下) |
| `data.comments[].timeText` | object | 评论时间 (注意键是 timestamp 不是 value) |
| `data.comments[].timeText.text` | string / null | 相对时间原文, 如 "6 years ago (edited)"。 |
| `data.comments[].timeText.timestamp` | number / null | 按相对时间推算的毫秒时间戳 (近似值) |
| `data.comments[].content` | string / null | 评论内容。 |
| `data.comments[].likeCount` | number / null | 点赞数。 |
| `data.comments[].replyCount` | number / null | 回复数。 |
| `data.comments[].avatar` | string / null | 评论者头像。 |
| `data.comments[].nickname` | string / null | 评论者显示名 (@handle) |
| `data.comments[].profileUrl` | string / null | 评论者频道链接。 |
| `data.comments[].commentId` | string | 评论 id。 回复模式传 options.commentId 用它。 |
| `data.comments[].parentId` | string / null | 父评论 id。 顶层为 null。 |
| `data.comments[].authorChannelId` | string / null | 评论者频道 id。 |
| `data.comments[].authorIsVerified` | boolean | 评论者是否认证。 |
| `data.comments[].authorIsCreator` | boolean | 是否视频作者本人。 |
| `data.comments[].authorIsArtist` | boolean | 是否官方艺人频道。 |
| `data.comments[].replyLevel` | number / null | 层级: 0 顶层, 1 回复。 |
| `data.comments[].timestamps` | object[] | 正文里提到的视频时间点。 |
| `data.comments[].timestamps[].text` | string | 原文, 如 1:23。 |
| `data.comments[].timestamps[].seconds` | number | 秒数。 |
| `data.comments[].replyCursor` | string / null | 回复首页游标: 回复模式传 options.cursor (与 commentId 一起)。 无回复为 null。 |
| `data.comments[].replys` | object[] | 附带的一级回复。视频详情不主动展开回复，普通评论模式每条评论最多自动附带200条回复。 |
| `data.comments[].replys[].timeText` | object | 评论时间 (注意键是 timestamp 不是 value) |
| `data.comments[].replys[].timeText.text` | string / null | 相对时间原文, 如 "6 years ago (edited)"。 |
| `data.comments[].replys[].timeText.timestamp` | number / null | 按相对时间推算的毫秒时间戳 (近似值) |
| `data.comments[].replys[].content` | string / null | 评论内容。 |
| `data.comments[].replys[].likeCount` | number / null | 点赞数。 |
| `data.comments[].replys[].replyCount` | number / null | 回复数。 |
| `data.comments[].replys[].avatar` | string / null | 评论者头像。 |
| `data.comments[].replys[].nickname` | string / null | 评论者显示名 (@handle) |
| `data.comments[].replys[].profileUrl` | string / null | 评论者频道链接。 |
| `data.comments[].replys[].commentId` | string | 评论 id。 回复模式传 options.commentId 用它。 |
| `data.comments[].replys[].parentId` | string / null | 父评论 id。 顶层为 null。 |
| `data.comments[].replys[].authorChannelId` | string / null | 评论者频道 id。 |
| `data.comments[].replys[].authorIsVerified` | boolean | 评论者是否认证。 |
| `data.comments[].replys[].authorIsCreator` | boolean | 是否视频作者本人。 |
| `data.comments[].replys[].authorIsArtist` | boolean | 是否官方艺人频道。 |
| `data.comments[].replys[].replyLevel` | number / null | 层级: 0 顶层, 1 回复。 |
| `data.comments[].replys[].timestamps` | object[] | 正文里提到的视频时间点。 |
| `data.comments[].replys[].timestamps[].text` | string | 原文, 如 1:23。 |
| `data.comments[].replys[].timestamps[].seconds` | number | 秒数。 |
| `data.comments[].replys[].replyCursor` | string / null | 回复首页游标: 回复模式传 options.cursor (与 commentId 一起)。 无回复为 null。 |
| `data.comments[].replys[].replys` | any[] | 不再向下展开, 恒为空。 |
| `data.pagination` | object | 评论分页。 |
| `data.pagination.comments` | object | 来源定义字段，保留原值。 |
| `data.pagination.comments.cursor` | string / null | 下一页游标 (带排序前缀 top: / new:), 传回 options.cursor 续取。 |
| `data.pagination.comments.hasMore` | boolean | 是否还有更多。 |

### 响应码规则

#### 基础规则

- 静态状态和错误恢复见[公共响应码基本规则](../api.md#response-codes)。

#### 业务规则

- 用于视频详情和首屏评论。可用媒体格式信息受 `includeFormats` 和来源可用性影响。
- Pango 通常按一个有效主体计点。附带首屏评论或回复以 `billing` 的计量口径为准。

### 请求示例

```json
{
  "target": "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
}
```

---

<a id="youtube-search"></a>

## 接口：YouTube 关键词搜索（`search`）

### 调用规范

- 基本规则见[公共规则](../api.md#common-rules)。
- LinkFox 请求为 `POST /pangolinfo/social/youtube/search`。
- Pangolinfo 上游请求为 `POST /api/v1/social/youtube-search`。

### 请求参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `target` | string | 是 | 搜索关键词。 最短 1，最长 2048。 |
| `options` | object | 否 | 该操作支持的分页和筛选参数。 |
| `options.maxPages` | integer | 否 | 每次请求采集的最大页数。默认 1，最大 5。仍有后续时，按对应游标续页。 |
| `options.type` | string | 否 | 只搜某类结果。 不传为综合结果 (以视频为主, 夹带少量频道)。可选值：video / channel。 取值为 `video`、`channel`。 |
| `options.params` | string | 否 | 搜索 filter (base64 protobuf), 如 'EgIQAQ%3D%3D' 仅视频。 给了以它为准, 忽略 type。 |
| `options.cursor` | string / null | 否 | 续页: 上次输出的 pagination.cursor。 |

### 响应结构

根层级字段及成本响应头见[公共响应结构](../api.md#response-envelope)。以下是本操作的 `data` 字段。

| 字段 | 类型 | 说明 |
|------|------|------|
| `data` | object | 该操作的业务结果。 |
| `data.videos` | object[] | 视频结果。 options.type=channel 时为空。 |
| `data.videos[].url` | string / null | 视频链接。 |
| `data.videos[].title` | string / null | 标题。 |
| `data.videos[].duration` | number / null | 时长 (秒)。 直播为 null。 |
| `data.videos[].videoId` | string | 视频 id。 |
| `data.videos[].isShort` | boolean | 是否 Shorts。 |
| `data.videos[].descriptionSnippet` | string / null | 简介片段。 |
| `data.videos[].durationText` | string / null | 时长文案。 直播为 null。 |
| `data.videos[].views` | number / null | 播放数 (直播为观看人数) |
| `data.videos[].shortViewCountText` | string / null | 播放数短文案, 如 58M views。 |
| `data.videos[].publishedTimeText` | string / null | 发布时间文案。 直播为 null。 |
| `data.videos[].thumbnails` | object[] | 缩略图各尺寸。 |
| `data.videos[].thumbnails[].url` | string | 来源 URL。 |
| `data.videos[].thumbnails[].width` | number | 宽。 |
| `data.videos[].thumbnails[].height` | number | 高。 |
| `data.videos[].cover` | string / null | 最大缩略图。 |
| `data.videos[].badges` | string[] | 徽章, 如 LIVE / 4K / CC。 |
| `data.videos[].poster` | object | 作者。 |
| `data.videos[].poster.nickname` | string / null | 频道名。 |
| `data.videos[].poster.channelId` | string / null | 频道 id。 |
| `data.videos[].poster.handle` | string / null | @handle。 |
| `data.videos[].poster.avatar` | string / null | 频道头像。 |
| `data.videos[].poster.profileUrl` | string / null | 频道链接。 |
| `data.videos[].poster.badges` | string[] | 频道徽章, 如 Verified / Official Artist Channel。 |
| `data.channels` | object[] | 频道结果 (混在视频结果里的, 或 options.type=channel) |
| `data.channels[].channelId` | string | 频道 id。 |
| `data.channels[].title` | string / null | 频道名。 |
| `data.channels[].handle` | string / null | @handle。 |
| `data.channels[].url` | string | 频道链接。 |
| `data.channels[].thumbnails` | object[] | 头像各尺寸。 |
| `data.channels[].thumbnails[].url` | string | 来源 URL。 |
| `data.channels[].thumbnails[].width` | number | 宽。 |
| `data.channels[].thumbnails[].height` | number | 高。 |
| `data.channels[].descriptionSnippet` | string / null | 简介片段。 |
| `data.channels[].subscriberCountText` | string / null | 订阅数文案。 |
| `data.channels[].subscriberCount` | number / null | 订阅数。 |
| `data.channels[].videoCountText` | string / null | 视频数文案。 搜索结果通常不给。 |
| `data.channels[].videoCount` | number / null | 视频数。 |
| `data.channels[].badges` | string[] | 频道徽章。 |
| `data.count` | number | videos + channels 条数。 |
| `data.pagination` | object | 来源定义字段，保留原值。 |
| `data.pagination.cursor` | string / null | 下一页游标, 传回 options.cursor 续取。 |
| `data.pagination.hasMore` | boolean | 是否还有更多。 |

### 响应码规则

#### 基础规则

- 静态状态和错误恢复见[公共响应码基本规则](../api.md#response-codes)。

#### 业务规则

- 搜索结果可能是视频或频道，读取对应列表。
- Pango 按本次返回的有效搜索结果计点，翻页是独立请求。

### 请求示例

```json
{
  "target": "lofi hip hop",
  "options": {
    "maxPages": 1
  }
}
```

---

<a id="youtube-stats"></a>

## 接口：YouTube 互动统计（`stats`）

### 调用规范

- 基本规则见[公共规则](../api.md#common-rules)。
- LinkFox 请求为 `POST /pangolinfo/social/youtube/stats`。
- Pangolinfo 上游请求为 `POST /api/v1/social/youtube-stats`。

### 请求参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `target` | string | 是 | 帖子链接。 也可直接传视频 id (如 dQw4w9WgXcQ) 最短 1，最长 2048。 |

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
  "target": "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
}
```

---

<a id="youtube-transcript"></a>

## 接口：YouTube 字幕与逐字稿（`transcript`）

### 调用规范

- 基本规则见[公共规则](../api.md#common-rules)。
- LinkFox 请求为 `POST /pangolinfo/social/youtube/transcript`。
- Pangolinfo 上游请求为 `POST /api/v1/social/youtube-transcript`。

### 请求参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `target` | string | 是 | 视频链接。 也可直接传视频 id (如 dQw4w9WgXcQ) 最短 1，最长 2048。 |
| `options` | object | 否 | 该操作支持的分页和筛选参数。 |
| `options.lang` | string | 否 | 字幕语言代码, 如 en / zh-Hans。 人工字幕优先于自动字幕。 没有该语言时用默认轨 (人工优先) |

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
  "target": "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
}
```

---

<a id="youtube-works"></a>

## 接口：YouTube 频道作品（`works`）

### 调用规范

- 基本规则见[公共规则](../api.md#common-rules)。
- LinkFox 请求为 `POST /pangolinfo/social/youtube/works`。
- Pangolinfo 上游请求为 `POST /api/v1/social/youtube-works`。

### 请求参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `target` | string | 是 | 主页链接。 也可直接传频道 id (UC...) 或 @handle。 最短 1，最长 2048。 |
| `options` | object | 否 | 该操作支持的分页和筛选参数。 |
| `options.tab` | string | 否 | 作品 tab, 默认按 URL 或 videos。可选值：videos / shorts / streams / playlists / featured / home。 取值为 `videos`、`shorts`、`streams`、`playlists`、`featured`、`home`。 |
| `options.cursor` | string / null | 否 | 续取作品: 上次输出的 pagination.cursor。 |

### 响应结构

根层级字段及成本响应头见[公共响应结构](../api.md#response-envelope)。以下是本操作的 `data` 字段。

| 字段 | 类型 | 说明 |
|------|------|------|
| `data` | object | 该操作的业务结果。 |
| `data.type` | string | 结果或来源对象类型。 取值为 `works`。 |
| `data.works` | object[] | 作品。 |
| `data.works[].workId` | string / null | 作品 id (视频 id / 播放列表 id) |
| `data.works[].videoId` | string / null | 视频 id。 播放列表为 null。 |
| `data.works[].workType` | string | 作品类型。 取值为 `video`、`short`、`playlist`、`lockup`。 |
| `data.works[].kind` | string | 同 workType。 取值为 `video`、`short`、`playlist`、`lockup`。 |
| `data.works[].url` | string / null | 链接。 |
| `data.works[].title` | string / null | 标题。 |
| `data.works[].thumbnail` | string / null | 封面 (最大尺寸) |
| `data.works[].cover` | string / null | 封面 (同 thumbnail) |
| `data.works[].views` | number / null | 播放数 (由文案解析, 如 1.2M → 1200000) |
| `data.works[].publishTime` | string / null | 发布时间文案, 如 7 days ago。 Shorts 没有。 |
| `data.works[].durationText` | string / null | 时长文案, 如 9:18。 Shorts 没有。 |
| `data.works[].durationSec` | number / null | 时长 (秒)。 Shorts 没有。 |
| `data.works[].playlistId` | string / null | 播放列表 id。 视频为 null。 |
| `data.works[].contentId` | string / null | 上游内容 id。 |
| `data.works[].contentType` | string / null | 上游内容类型, 如 LOCKUP_CONTENT_TYPE_VIDEO。 |
| `data.works[].channelId` | string / null | 所属频道 id (推荐视频才有。 频道自己的作品为 null) |
| `data.works[].channelHandle` | string / null | 所属频道 @handle。 |
| `data.works[].channelName` | string / null | 所属频道名 (推荐视频的第一行文案。 直播预告可能是 "12 waiting") |
| `data.works[].accessibilityText` | string / null | 仅 Shorts: 无障碍描述。 |
| `data.pagination` | object | 来源定义字段，保留原值。 |
| `data.pagination.cursor` | string / null | 下一页游标, 传回 options.cursor 续取。 |
| `data.pagination.hasMore` | boolean | 是否还有更多。 |

### 响应码规则

#### 基础规则

- 静态状态和错误恢复见[公共响应码基本规则](../api.md#response-codes)。

#### 业务规则

- 按频道与 `options.tab` 浏览作品，对应的游标应留在同一个分类。
- Pango 按本次返回的有效作品计点，翻页是独立请求。

### 请求示例

```json
{
  "target": "https://www.youtube.com/@NASA"
}
```
