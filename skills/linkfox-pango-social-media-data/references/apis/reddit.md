# Reddit 接口参考

[返回接口总览](../api.md)

<a id="reddit-comments"></a>

## 接口：Reddit 评论（`comments`）

### 调用规范

- 基本规则见[公共规则](../api.md#common-rules)。
- LinkFox 请求为 `POST /pangolinfo/social/reddit/comments`。
- Pangolinfo 上游请求为 `POST /api/v1/social/reddit-comments`。

### 请求参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `target` | string | 是 | 帖子链接。 也可直接传帖子 id (如 z1c9z 或 t3_z1c9z) 最短 1，最长 2048。 |
| `options` | object | 否 | 该操作支持的分页和筛选参数。 |
| `options.maxPages` | integer | 否 | 每次请求采集的最大页数。默认 1，最大 5。仍有后续时，按对应游标续页。 |
| `options.cursor` | string / null | 否 | 续取顶层评论: 上次输出的 pagination.comments.cursor。 回复模式: 上次输出的 pagination.cursor。 缺省从头。 |
| `options.sort` | string | 否 | 评论排序: confidence (默认) / top / new / controversial / old / qa。 回复模式: 同评论。 |
| `options.commentId` | string | 否 | 回复模式: 主评论 id (评论输出的 id, t1_xxx 或 xxx) 最短 1。 |

### 响应结构

根层级字段及成本响应头见[公共响应结构](../api.md#response-envelope)。以下是本操作的 `data` 字段。

| 字段 | 类型 | 说明 |
|------|------|------|
| `data` | object | 该操作的业务结果。 |
| `data.type` | string | comments = 评论模式。 replies = 回复模式 (传了 options.commentId) 取值为 `comments`、`replies`。 |
| `data.commentsCount` | number / null | 评论模式: 评论总数。 |
| `data.comments` | object[] | 评论模式: 评论, 与 reddit-post 同形。 |
| `data.comments[].time` | object / null | 评论时间 (text 为 ISO) |
| `data.comments[].time.text` | string / null | 上游原始时间文本。 |
| `data.comments[].time.value` | number / null | 解析后的毫秒时间戳。 解析失败为 null。 |
| `data.comments[].content` | string / null | 评论内容 (纯文本) |
| `data.comments[].score` | number / null | 得分。 |
| `data.comments[].avatar` | null | 恒为 null (匿名拿不到) |
| `data.comments[].nickname` | string / null | 评论者用户名。 |
| `data.comments[].profileUrl` | string / null | 评论者主页。 |
| `data.comments[].id` | string | 评论 id (t1_)。 回复模式传 options.commentId 用它。 |
| `data.comments[].parentId` | string / null | 父级 id: 顶层评论为帖子 id (t3_), 回复为父评论 id (t1_) |
| `data.comments[].depth` | number | 层级: 0 顶层, 1 一级回复, 2 …。 |
| `data.comments[].replyCount` | number | 回复总数 (含未展开的) |
| `data.comments[].url` | string / null | 评论链接。 |
| `data.comments[].replys` | object[] | 页内附带的回复，按层嵌套。普通模式最多一层回复，独立回复模式沿用回复接口的层级。 |
| `data.comments[].replys[].time` | object / null | 评论时间 (text 为 ISO) |
| `data.comments[].replys[].time.text` | string / null | 上游原始时间文本。 |
| `data.comments[].replys[].time.value` | number / null | 解析后的毫秒时间戳。 解析失败为 null。 |
| `data.comments[].replys[].content` | string / null | 评论内容 (纯文本) |
| `data.comments[].replys[].score` | number / null | 得分。 |
| `data.comments[].replys[].avatar` | null | 恒为 null (匿名拿不到) |
| `data.comments[].replys[].nickname` | string / null | 评论者用户名。 |
| `data.comments[].replys[].profileUrl` | string / null | 评论者主页。 |
| `data.comments[].replys[].id` | string | 评论 id (t1_)。 回复模式传 options.commentId 用它。 |
| `data.comments[].replys[].parentId` | string / null | 父级 id: 顶层评论为帖子 id (t3_), 回复为父评论 id (t1_) |
| `data.comments[].replys[].depth` | number | 层级: 0 顶层, 1 一级回复, 2 …。 |
| `data.comments[].replys[].replyCount` | number | 回复总数 (含未展开的) |
| `data.comments[].replys[].url` | string / null | 评论链接。 |
| `data.comments[].replys[].replys` | object[] | 下一层回复。 |
| `data.comments[].replys[].replys[].time` | object / null | 评论时间 (text 为 ISO) |
| `data.comments[].replys[].replys[].time.text` | string / null | 上游原始时间文本。 |
| `data.comments[].replys[].replys[].time.value` | number / null | 解析后的毫秒时间戳。 解析失败为 null。 |
| `data.comments[].replys[].replys[].content` | string / null | 评论内容 (纯文本) |
| `data.comments[].replys[].replys[].score` | number / null | 得分。 |
| `data.comments[].replys[].replys[].avatar` | null | 恒为 null (匿名拿不到) |
| `data.comments[].replys[].replys[].nickname` | string / null | 评论者用户名。 |
| `data.comments[].replys[].replys[].profileUrl` | string / null | 评论者主页。 |
| `data.comments[].replys[].replys[].id` | string | 评论 id (t1_)。 回复模式传 options.commentId 用它。 |
| `data.comments[].replys[].replys[].parentId` | string / null | 父级 id: 顶层评论为帖子 id (t3_), 回复为父评论 id (t1_) |
| `data.comments[].replys[].replys[].depth` | number | 层级: 0 顶层, 1 一级回复, 2 …。 |
| `data.comments[].replys[].replys[].replyCount` | number | 回复总数 (含未展开的) |
| `data.comments[].replys[].replys[].url` | string / null | 评论链接。 |
| `data.comments[].replys[].replys[].replys` | any[] | 页内附带的回复，按层嵌套。普通模式最多一层回复，独立回复模式沿用回复接口的层级。 |
| `data.commentId` | string | 回复模式: 父评论 id (t1_) |
| `data.replies` | object[] | 回复模式: 直接回复 (depth 为绝对层级), 与评论 replys[] 同形。 |
| `data.replies[].time` | object / null | 评论时间 (text 为 ISO) |
| `data.replies[].time.text` | string / null | 上游原始时间文本。 |
| `data.replies[].time.value` | number / null | 解析后的毫秒时间戳。 解析失败为 null。 |
| `data.replies[].content` | string / null | 评论内容 (纯文本) |
| `data.replies[].score` | number / null | 得分。 |
| `data.replies[].avatar` | null | 恒为 null (匿名拿不到) |
| `data.replies[].nickname` | string / null | 评论者用户名。 |
| `data.replies[].profileUrl` | string / null | 评论者主页。 |
| `data.replies[].id` | string | 评论 id (t1_)。 回复模式传 options.commentId 用它。 |
| `data.replies[].parentId` | string / null | 父级 id: 顶层评论为帖子 id (t3_), 回复为父评论 id (t1_) |
| `data.replies[].depth` | number | 层级: 0 顶层, 1 一级回复, 2 …。 |
| `data.replies[].replyCount` | number | 回复总数 (含未展开的) |
| `data.replies[].url` | string / null | 评论链接。 |
| `data.replies[].replys` | object[] | 下一层回复。 |
| `data.replies[].replys[].time` | object / null | 评论时间 (text 为 ISO) |
| `data.replies[].replys[].time.text` | string / null | 上游原始时间文本。 |
| `data.replies[].replys[].time.value` | number / null | 解析后的毫秒时间戳。 解析失败为 null。 |
| `data.replies[].replys[].content` | string / null | 评论内容 (纯文本) |
| `data.replies[].replys[].score` | number / null | 得分。 |
| `data.replies[].replys[].avatar` | null | 恒为 null (匿名拿不到) |
| `data.replies[].replys[].nickname` | string / null | 评论者用户名。 |
| `data.replies[].replys[].profileUrl` | string / null | 评论者主页。 |
| `data.replies[].replys[].id` | string | 评论 id (t1_)。 回复模式传 options.commentId 用它。 |
| `data.replies[].replys[].parentId` | string / null | 父级 id: 顶层评论为帖子 id (t3_), 回复为父评论 id (t1_) |
| `data.replies[].replys[].depth` | number | 层级: 0 顶层, 1 一级回复, 2 …。 |
| `data.replies[].replys[].replyCount` | number | 回复总数 (含未展开的) |
| `data.replies[].replys[].url` | string / null | 评论链接。 |
| `data.replies[].replys[].replys` | any[] | 页内附带的回复，按层嵌套。普通模式最多一层回复，独立回复模式沿用回复接口的层级。 |
| `data.pagination` | object | 评论模式: {comments: {cursor, hasMore}}。 回复模式: {cursor, hasMore}。 |
| `data.pagination.comments` | object | 来源定义字段，保留原值。 |
| `data.pagination.comments.cursor` | string / null | 下一页游标, 传回 options.cursor 续取。 null + hasMore 表示从头取。 |
| `data.pagination.comments.hasMore` | boolean | 是否还有更多。 |
| `data.pagination.cursor` | string / null | 下一页游标。 |
| `data.pagination.hasMore` | boolean | 是否还有更多。 |

### 响应码规则

#### 基础规则

- 静态状态和错误恢复见[公共响应码基本规则](../api.md#response-codes)。

#### 业务规则

- 普通评论与按 `commentId` 查询回复有不同返回结构。续页使用原模式对应字段。
- Pango 按本次返回的有效评论或单独请求的有效回复计点。响应里的评论总量不可作为本次成本。

### 请求示例

```json
{
  "target": "https://www.reddit.com/r/IAmA/comments/z1c9z/i_am_barack_obama_president_of_the_united_states/",
  "options": {
    "maxPages": 1
  }
}
```

---

<a id="reddit-community"></a>

## 接口：Reddit 子版块帖子列表（`community`）

### 调用规范

- 基本规则见[公共规则](../api.md#common-rules)。
- LinkFox 请求为 `POST /pangolinfo/social/reddit/community`。
- Pangolinfo 上游请求为 `POST /api/v1/social/reddit-community`。

### 请求参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `target` | string | 是 | 子版块链接。 也可直接传子版块名 (可带 r/) 最短 1，最长 2048。 |
| `options` | object | 否 | 该操作支持的分页和筛选参数。 |
| `options.sort` | string | 否 | 排序, 默认按 URL 或 hot。可选值：hot / new / top / rising / controversial。 取值为 `hot`、`new`、`top`、`rising`、`controversial`。 |
| `options.t` | string | 否 | top / controversial 的时间范围。可选值：hour / day / week / month / year / all。 取值为 `hour`、`day`、`week`、`month`、`year`、`all`。 |
| `options.limit` | integer | 否 | 每页条数, 默认 25, 最大 100。 默认 `25`。 最小值 1，最大值 100。 |
| `options.after` | string / null | 否 | 续页: 上次输出的 pagination.after。 |
| `options.includeCommunity` | boolean | 否 | 拉子版块卡片, 默认 true。 |

### 响应结构

根层级字段及成本响应头见[公共响应结构](../api.md#response-envelope)。以下是本操作的 `data` 字段。

| 字段 | 类型 | 说明 |
|------|------|------|
| `data` | object | 该操作的业务结果。 |
| `data.type` | string | 结果或来源对象类型。 取值为 `community`。 |
| `data.subreddit` | string | 子版块名。 |
| `data.sort` | string | 排序: hot / new / top / rising / controversial。 |
| `data.community` | object / null | 子版块摘要。 拉取失败为 null。 |
| `data.community.url` | string | 子版块链接。 |
| `data.community.name` | string | 子版块名。 |
| `data.community.desc` | string / null | 简介。 |
| `data.community.weeklyVisitors` | number / null | 周访客数。 |
| `data.community.weeklyContributions` | number / null | 周贡献数 (发帖 + 评论) |
| `data.community.subredditId` | string / null | 子版块 id (t5_) |
| `data.posts` | object[] | 含完整帖子字段的子版块帖子列表。 |
| `data.posts[].title` | string / null | 标题。 |
| `data.posts[].captionText` | string | 正文 (Markdown)。 链接帖为空串。 |
| `data.posts[].publishedAt` | object / null | 发布时间 (text 为 ISO) |
| `data.posts[].publishedAt.text` | string / null | 上游原始时间文本。 |
| `data.posts[].publishedAt.value` | number / null | 解析后的毫秒时间戳。 解析失败为 null。 |
| `data.posts[].likes` | number / null | 得分 (赞 - 踩) |
| `data.posts[].commentsCount` | number / null | 评论数。 |
| `data.posts[].video` | object / null | Reddit 托管视频。 非视频帖为 null。 |
| `data.posts[].video.src` | string / null | 视频地址 (HLS 优先) |
| `data.posts[].video.preview` | string / null | 预览图。 |
| `data.posts[].video.poster` | string / null | 封面。 |
| `data.posts[].redditPostId` | string | 帖子 id (t3_) |
| `data.posts[].id36` | string / null | 帖子短 id (链接里那段) |
| `data.posts[].url` | string / null | 帖子链接。 |
| `data.posts[].linkUrl` | string / null | 帖子指向的链接 (自帖为帖子本身) |
| `data.posts[].domain` | string / null | 链接域名 (自帖为 self.&lt;子版块&gt;) |
| `data.posts[].subreddit` | string / null | 子版块名。 |
| `data.posts[].flair` | string / null | 帖子标签 (flair) |
| `data.posts[].ups` | number / null | 赞数。 |
| `data.posts[].upvoteRatio` | number / null | 好评率 (0 ~ 1) |
| `data.posts[].numCrossposts` | number / null | 被交叉转发次数。 |
| `data.posts[].editedAt` | object / null | 最后编辑时间。 没编辑过 text / value 为 null。 |
| `data.posts[].editedAt.text` | string / null | 上游原始时间文本。 |
| `data.posts[].editedAt.value` | number / null | 解析后的毫秒时间戳。 解析失败为 null。 |
| `data.posts[].isSelf` | boolean | 是否自帖 (纯文字) |
| `data.posts[].isVideo` | boolean | 是否视频帖。 |
| `data.posts[].over18` | boolean | 是否 NSFW。 |
| `data.posts[].spoiler` | boolean | 是否剧透。 |
| `data.posts[].stickied` | boolean | 是否置顶。 |
| `data.posts[].locked` | boolean | 是否锁定 (禁止评论) |
| `data.posts[].archived` | boolean | 是否已归档 (不能投票 / 评论) |
| `data.posts[].distinguished` | string / null | 特殊身份标记: moderator / admin。 普通为 null。 |
| `data.posts[].postHint` | string / null | 内容类型提示: self / link / image / hosted:video …。 |
| `data.posts[].thumbnail` | string / null | 缩略图。 |
| `data.posts[].previewImage` | string / null | 预览大图。 |
| `data.posts[].redditVideo` | object / null | 视频原始信息。 非视频帖为 null。 |
| `data.posts[].redditVideo.hlsUrl` | string | HLS 地址。 |
| `data.posts[].redditVideo.fallbackUrl` | string | MP4 地址 (无声) |
| `data.posts[].redditVideo.dashUrl` | string | DASH 地址。 |
| `data.posts[].redditVideo.width` | number | 宽。 |
| `data.posts[].redditVideo.height` | number | 高。 |
| `data.posts[].redditVideo.duration` | number | 时长 (秒) |
| `data.posts[].gallery` | object[] | 图集帖的图片。 非图集为空。 |
| `data.posts[].gallery[].url` | string | 图片链接。 |
| `data.posts[].gallery[].width` | number / null | 宽。 |
| `data.posts[].gallery[].height` | number / null | 高。 |
| `data.posts[].gallery[].caption` | string / null | 图注。 |
| `data.posts[].content` | string / null | 正文。 没有为 null。 |
| `data.posts[].poster` | object | 作者。 |
| `data.posts[].poster.nickname` | string / null | 作者用户名。 |
| `data.posts[].poster.profileUrl` | string / null | 作者主页。 |
| `data.posts[].poster.id` | string / null | 作者 id (t2_) |
| `data.count` | number | 本次返回条数。 |
| `data.pagination` | object | 来源定义字段，保留原值。 |
| `data.pagination.after` | string / null | 下一页游标, 传回 options.after 续取。 |
| `data.pagination.hasMore` | boolean | 是否还有更多。 |

### 响应码规则

#### 基础规则

- 静态状态和错误恢复见[公共响应码基本规则](../api.md#response-codes)。

#### 业务规则

- 传入 subreddit 名称或链接读取子版块帖子，续页使用 `pagination.after`。
- Pango 按本次返回的有效帖子计点。子版块资料与附带项以 `billing` 的计量口径为准。

### 请求示例

```json
{
  "target": "https://www.reddit.com/r/programming/",
  "options": {
    "limit": 1
  }
}
```

---

<a id="reddit-home"></a>

## 接口：Reddit 主页资料（`home`）

### 调用规范

- 基本规则见[公共规则](../api.md#common-rules)。
- LinkFox 请求为 `POST /pangolinfo/social/reddit/home`。
- Pangolinfo 上游请求为 `POST /api/v1/social/reddit-home`。

### 请求参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `target` | string | 是 | 主页链接。 也可直接传用户名 (可带 u/) 最短 1，最长 2048。 |
| `options` | object | 否 | 该操作支持的分页和筛选参数。 |
| `options.tab` | string | 否 | 作品类型, 默认按 URL 或 overview。可选值：submitted / comments / overview。 取值为 `submitted`、`comments`、`overview`。 |

### 响应结构

根层级字段及成本响应头见[公共响应结构](../api.md#response-envelope)。以下是本操作的 `data` 字段。

| 字段 | 类型 | 说明 |
|------|------|------|
| `data` | object | 该操作的业务结果。 |
| `data.type` | string | 结果或来源对象类型。 取值为 `home`。 |
| `data.user` | object | 来源定义字段，保留原值。 |
| `data.user.accountId` | string / null | 用户名 (兼容旧键。 数字 id 见 id36) |
| `data.user.userId` | string / null | 用户名 (同 accountId) |
| `data.user.id36` | string / null | 用户 id (t2_ 后面那段) |
| `data.user.username` | string / null | 个人版块名, 如 u_spez。 没有个人版块时为用户名。 |
| `data.user.nickname` | string / null | 显示名。 没有时用用户名。 |
| `data.user.accountName` | string / null | 用户名。 |
| `data.user.profileUrl` | string | 主页链接。 |
| `data.user.avatar` | string / null | 头像。 |
| `data.user.banner` | string / null | 横幅图。 |
| `data.user.bio` | string / null | 简介。 |
| `data.user.isVerified` | boolean / null | 邮箱是否已验证。 取不到为 null。 |
| `data.user.isSuspended` | boolean / null | 是否被封禁。 取不到为 null。 |
| `data.user.isDeleted` | boolean / null | 是否已注销。 取不到为 null。 |
| `data.user.postsCount` | number / null | 发帖总数。 |
| `data.user.commentsCount` | number / null | 评论总数。 |
| `data.user.contributions` | number | 发帖 + 评论总数 (贡献数接口失败时没有这个键) |
| `data.user.linkKarma` | number / null | 发帖 karma。 |
| `data.user.commentKarma` | number / null | 评论 karma。 |
| `data.user.totalKarma` | number / null | 总 karma。 |
| `data.user.contribution` | number / null | 评论 karma (兼容旧键) |
| `data.user.merits` | number / null | 发帖 karma (兼容旧键) |
| `data.user.registerTime` | object / null | 注册时间。 |
| `data.user.registerTime.text` | string | ISO (只精确到天) |
| `data.user.registerTime.timestamp` | number | 毫秒时间戳。 |
| `data.user.targetUrl` | string | 请求的链接。 |
| `data.works` | object[] | 作品 (帖子 / 评论, 按时间倒序) |
| `data.works[].workId` | string / null | 作品 id (帖子 t3_ / 评论 t1_) |
| `data.works[].workType` | string | 作品类型。 取值为 `post`、`comment`。 |
| `data.works[].type` | string | 同 workType。 取值为 `post`、`comment`。 |
| `data.works[].id36` | string | 短 id。 |
| `data.works[].authorId` | string / null | 作者 id (t2_) |
| `data.works[].url` | string / null | 链接。 |
| `data.works[].content` | string / null | 帖子: 正文, 没有时用标题。 评论: 评论内容。 |
| `data.works[].score` | number / null | 得分。 |
| `data.works[].likes` | number / null | 得分 (同 score) |
| `data.works[].createdUtc` | number / null | 发布时间秒级时间戳。 |
| `data.works[].createdISO` | string / null | 发布时间 ISO。 |
| `data.works[].subreddit` | string / null | 子版块名。 |
| `data.works[].subredditPrefixed` | string / null | 带前缀的子版块名, 如 r/pics。 |
| `data.works[].stickied` | boolean | 是否置顶。 |
| `data.works[].title` | string / null | 仅帖子: 标题。 |
| `data.works[].selftext` | string / null | 仅帖子: 正文。 |
| `data.works[].comments` | number / null | 仅帖子: 评论数。 |
| `data.works[].domain` | string / null | 仅帖子: 链接域名。 |
| `data.works[].thumbnail` | string / null | 仅帖子: 缩略图。 |
| `data.works[].isSelf` | boolean | 仅帖子: 是否自帖。 |
| `data.works[].isVideo` | boolean | 仅帖子: 是否视频。 |
| `data.works[].over18` | boolean | 仅帖子: 是否 NSFW。 |
| `data.works[].spoiler` | boolean | 仅帖子: 是否剧透。 |
| `data.works[].flair` | string / null | 仅帖子: 标签。 |
| `data.works[].upvoteRatio` | number / null | 仅帖子: 好评率。 |
| `data.works[].body` | string / null | 仅评论: 评论内容。 |
| `data.works[].linkId` | string / null | 仅评论: 所在帖子 id (t3_) |
| `data.works[].linkTitle` | string / null | 仅评论: 所在帖子标题。 |
| `data.works[].linkPermalink` | string / null | 仅评论: 所在帖子链接。 |
| `data.works[].isSubmitter` | boolean | 仅评论: 是否楼主。 |
| `data.works[].distinguished` | string / null | 仅评论: 特殊身份标记 (moderator / admin) |
| `data.works[].controversiality` | number / null | 仅评论: 是否有争议 (0 / 1) |
| `data.pagination` | object | 来源定义字段，保留原值。 |
| `data.pagination.after` | string / null | 下一页游标, 传回 options.after 续取。 |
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
  "target": "https://www.reddit.com/user/spez/"
}
```

---

<a id="reddit-post"></a>

## 接口：Reddit 帖子详情（`post`）

### 调用规范

- 基本规则见[公共规则](../api.md#common-rules)。
- LinkFox 请求为 `POST /pangolinfo/social/reddit/post`。
- Pangolinfo 上游请求为 `POST /api/v1/social/reddit-post`。

### 请求参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `target` | string | 是 | 帖子链接 (支持短链)。 也可直接传帖子 id (如 z1c9z 或 t3_z1c9z) 最短 1，最长 2048。 |
| `options` | object | 否 | 该操作支持的分页和筛选参数。 |
| `options.includeCommunity` | boolean | 否 | 拉子版块卡片, 默认 true。 |

### 响应结构

根层级字段及成本响应头见[公共响应结构](../api.md#response-envelope)。以下是本操作的 `data` 字段。

| 字段 | 类型 | 说明 |
|------|------|------|
| `data` | object | 该操作的业务结果。 |
| `data.type` | string | 结果或来源对象类型。 取值为 `post`。 |
| `data.poster` | object | 作者。 |
| `data.poster.nickname` | string / null | 作者用户名。 |
| `data.poster.avatar` | null | 恒为 null。 |
| `data.poster.profileUrl` | string / null | 作者主页。 |
| `data.poster.id` | string / null | 作者 id (t2_) |
| `data.community` | object / null | 子版块摘要。 拉取失败为 null。 |
| `data.community.url` | string | 子版块链接。 |
| `data.community.name` | string | 子版块名。 |
| `data.community.desc` | string / null | 简介。 |
| `data.community.weeklyVisitors` | number / null | 周访客数。 |
| `data.community.weeklyContributions` | number / null | 周贡献数 (发帖 + 评论) |
| `data.community.subredditId` | string / null | 子版块 id (t5_) |
| `data.post` | object / null | 来源定义字段，保留原值。 |
| `data.post.title` | string / null | 标题。 |
| `data.post.captionText` | string | 正文 (Markdown)。 链接帖为空串。 |
| `data.post.publishedAt` | object / null | 发布时间 (text 为 ISO) |
| `data.post.publishedAt.text` | string / null | 上游原始时间文本。 |
| `data.post.publishedAt.value` | number / null | 解析后的毫秒时间戳。 解析失败为 null。 |
| `data.post.likes` | number / null | 得分 (赞 - 踩) |
| `data.post.commentsCount` | number / null | 评论数。 |
| `data.post.video` | object / null | Reddit 托管视频。 非视频帖为 null。 |
| `data.post.video.src` | string / null | 视频地址 (HLS 优先) |
| `data.post.video.preview` | string / null | 预览图。 |
| `data.post.video.poster` | string / null | 封面。 |
| `data.post.redditPostId` | string | 帖子 id (t3_) |
| `data.post.id36` | string / null | 帖子短 id (链接里那段) |
| `data.post.url` | string / null | 帖子链接。 |
| `data.post.linkUrl` | string / null | 帖子指向的链接 (自帖为帖子本身) |
| `data.post.domain` | string / null | 链接域名 (自帖为 self.&lt;子版块&gt;) |
| `data.post.subreddit` | string / null | 子版块名。 |
| `data.post.flair` | string / null | 帖子标签 (flair) |
| `data.post.ups` | number / null | 赞数。 |
| `data.post.upvoteRatio` | number / null | 好评率 (0 ~ 1) |
| `data.post.numCrossposts` | number / null | 被交叉转发次数。 |
| `data.post.editedAt` | object / null | 最后编辑时间。 没编辑过 text / value 为 null。 |
| `data.post.editedAt.text` | string / null | 上游原始时间文本。 |
| `data.post.editedAt.value` | number / null | 解析后的毫秒时间戳。 解析失败为 null。 |
| `data.post.isSelf` | boolean | 是否自帖 (纯文字) |
| `data.post.isVideo` | boolean | 是否视频帖。 |
| `data.post.over18` | boolean | 是否 NSFW。 |
| `data.post.spoiler` | boolean | 是否剧透。 |
| `data.post.stickied` | boolean | 是否置顶。 |
| `data.post.locked` | boolean | 是否锁定 (禁止评论) |
| `data.post.archived` | boolean | 是否已归档 (不能投票 / 评论) |
| `data.post.distinguished` | string / null | 特殊身份标记: moderator / admin。 普通为 null。 |
| `data.post.postHint` | string / null | 内容类型提示: self / link / image / hosted:video …。 |
| `data.post.thumbnail` | string / null | 缩略图。 |
| `data.post.previewImage` | string / null | 预览大图。 |
| `data.post.redditVideo` | object / null | 视频原始信息。 非视频帖为 null。 |
| `data.post.redditVideo.hlsUrl` | string | HLS 地址。 |
| `data.post.redditVideo.fallbackUrl` | string | MP4 地址 (无声) |
| `data.post.redditVideo.dashUrl` | string | DASH 地址。 |
| `data.post.redditVideo.width` | number | 宽。 |
| `data.post.redditVideo.height` | number | 高。 |
| `data.post.redditVideo.duration` | number | 时长 (秒) |
| `data.post.gallery` | object[] | 图集帖的图片。 非图集为空。 |
| `data.post.gallery[].url` | string | 图片链接。 |
| `data.post.gallery[].width` | number / null | 宽。 |
| `data.post.gallery[].height` | number / null | 高。 |
| `data.post.gallery[].caption` | string / null | 图注。 |
| `data.comments` | object[] | 评论 (顶层 + 页内嵌套回复) |
| `data.comments[].time` | object / null | 评论时间 (text 为 ISO) |
| `data.comments[].time.text` | string / null | 上游原始时间文本。 |
| `data.comments[].time.value` | number / null | 解析后的毫秒时间戳。 解析失败为 null。 |
| `data.comments[].content` | string / null | 评论内容 (纯文本) |
| `data.comments[].score` | number / null | 得分。 |
| `data.comments[].avatar` | null | 恒为 null (匿名拿不到) |
| `data.comments[].nickname` | string / null | 评论者用户名。 |
| `data.comments[].profileUrl` | string / null | 评论者主页。 |
| `data.comments[].id` | string | 评论 id (t1_)。 回复模式传 options.commentId 用它。 |
| `data.comments[].parentId` | string / null | 父级 id: 顶层评论为帖子 id (t3_), 回复为父评论 id (t1_) |
| `data.comments[].depth` | number | 层级: 0 顶层, 1 一级回复, 2 …。 |
| `data.comments[].replyCount` | number | 回复总数 (含未展开的) |
| `data.comments[].url` | string / null | 评论链接。 |
| `data.comments[].replys` | object[] | 页内附带的回复，按层嵌套。普通模式最多一层回复，独立回复模式沿用回复接口的层级。 |
| `data.comments[].replys[].time` | object / null | 评论时间 (text 为 ISO) |
| `data.comments[].replys[].time.text` | string / null | 上游原始时间文本。 |
| `data.comments[].replys[].time.value` | number / null | 解析后的毫秒时间戳。 解析失败为 null。 |
| `data.comments[].replys[].content` | string / null | 评论内容 (纯文本) |
| `data.comments[].replys[].score` | number / null | 得分。 |
| `data.comments[].replys[].avatar` | null | 恒为 null (匿名拿不到) |
| `data.comments[].replys[].nickname` | string / null | 评论者用户名。 |
| `data.comments[].replys[].profileUrl` | string / null | 评论者主页。 |
| `data.comments[].replys[].id` | string | 评论 id (t1_)。 回复模式传 options.commentId 用它。 |
| `data.comments[].replys[].parentId` | string / null | 父级 id: 顶层评论为帖子 id (t3_), 回复为父评论 id (t1_) |
| `data.comments[].replys[].depth` | number | 层级: 0 顶层, 1 一级回复, 2 …。 |
| `data.comments[].replys[].replyCount` | number | 回复总数 (含未展开的) |
| `data.comments[].replys[].url` | string / null | 评论链接。 |
| `data.comments[].replys[].replys` | object[] | 下一层回复。 |
| `data.comments[].replys[].replys[].time` | object / null | 评论时间 (text 为 ISO) |
| `data.comments[].replys[].replys[].time.text` | string / null | 上游原始时间文本。 |
| `data.comments[].replys[].replys[].time.value` | number / null | 解析后的毫秒时间戳。 解析失败为 null。 |
| `data.comments[].replys[].replys[].content` | string / null | 评论内容 (纯文本) |
| `data.comments[].replys[].replys[].score` | number / null | 得分。 |
| `data.comments[].replys[].replys[].avatar` | null | 恒为 null (匿名拿不到) |
| `data.comments[].replys[].replys[].nickname` | string / null | 评论者用户名。 |
| `data.comments[].replys[].replys[].profileUrl` | string / null | 评论者主页。 |
| `data.comments[].replys[].replys[].id` | string | 评论 id (t1_)。 回复模式传 options.commentId 用它。 |
| `data.comments[].replys[].replys[].parentId` | string / null | 父级 id: 顶层评论为帖子 id (t3_), 回复为父评论 id (t1_) |
| `data.comments[].replys[].replys[].depth` | number | 层级: 0 顶层, 1 一级回复, 2 …。 |
| `data.comments[].replys[].replys[].replyCount` | number | 回复总数 (含未展开的) |
| `data.comments[].replys[].replys[].url` | string / null | 评论链接。 |
| `data.comments[].replys[].replys[].replys` | any[] | 页内附带的回复，按层嵌套。普通模式最多一层回复，独立回复模式沿用回复接口的层级。 |
| `data.others` | any[] | 恒为空 (兼容旧键) |
| `data.pagination` | object | 评论分页。 |
| `data.pagination.comments` | object | 来源定义字段，保留原值。 |
| `data.pagination.comments.cursor` | string / null | 下一页游标, 传回 options.cursor 续取。 null + hasMore 表示从头取。 |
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
  "target": "https://www.reddit.com/r/IAmA/comments/z1c9z/i_am_barack_obama_president_of_the_united_states/"
}
```

---

<a id="reddit-search"></a>

## 接口：Reddit 关键词搜索（`search`）

### 调用规范

- 基本规则见[公共规则](../api.md#common-rules)。
- LinkFox 请求为 `POST /pangolinfo/social/reddit/search`。
- Pangolinfo 上游请求为 `POST /api/v1/social/reddit-search`。

### 请求参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `target` | string | 是 | 搜索关键词。 最短 1，最长 2048。 |
| `options` | object | 否 | 该操作支持的分页和筛选参数。 |
| `options.maxPages` | integer | 否 | 每次请求采集的最大页数。默认 1，最大 5。仍有后续时，按对应游标续页。 |
| `options.subreddit` | string | 否 | 子版块名 (不带 r/) |
| `options.sort` | string | 否 | relevance (默认) / hot / top / new / comments。 |
| `options.t` | string | 否 | 时间范围: hour / day / week / month / year / all。 |
| `options.includeOver18` | boolean | 否 | 包含 NSFW, 默认 false。 |
| `options.after` | string / null | 否 | 续页: 原样传入 pagination.after 的游标。 |
| `options.since` | string / number | 否 | 只要该时间之后发布的帖子: ISO 日期 (2026-10-01) 或秒 / 毫秒时间戳。 没传 t 时自动用覆盖它的最小时间窗。 |
| `options.until` | string / number | 否 | 只要该时间之前发布的帖子, 格式同 since。 |

### 响应结构

根层级字段及成本响应头见[公共响应结构](../api.md#response-envelope)。以下是本操作的 `data` 字段。

| 字段 | 类型 | 说明 |
|------|------|------|
| `data` | object | 该操作的业务结果。 |
| `data.posts` | object[] | 仅返回当前搜索 HTML 支持的字段。 含已有缩略图、预览图和图集。 |
| `data.posts[].title` | string / null | 标题。 |
| `data.posts[].publishedAt` | object / null | 发布时间 (text 为 ISO) |
| `data.posts[].publishedAt.text` | string / null | 上游原始时间文本。 |
| `data.posts[].publishedAt.value` | number / null | 解析后的毫秒时间戳。 解析失败为 null。 |
| `data.posts[].likes` | number / null | 得分 (赞 - 踩) |
| `data.posts[].commentsCount` | number / null | 评论数。 |
| `data.posts[].redditPostId` | string | 帖子 id (t3_) |
| `data.posts[].id36` | string / null | 帖子短 id (链接里那段) |
| `data.posts[].url` | string / null | 帖子链接。 |
| `data.posts[].subreddit` | string / null | 子版块名。 |
| `data.posts[].over18` | boolean | 是否 NSFW。 |
| `data.posts[].spoiler` | boolean | 是否剧透。 |
| `data.posts[].thumbnail` | string / null | 缩略图。 |
| `data.posts[].previewImage` | string / null | 预览大图。 |
| `data.posts[].gallery` | object[] | 搜索页已有的图集图片。 |
| `data.posts[].gallery[].url` | string | 图片链接。 |
| `data.posts[].gallery[].width` | number / null | 宽。 |
| `data.posts[].gallery[].height` | number / null | 高。 |
| `data.posts[].content` | string / null | 搜索摘要 (并非完整正文) |
| `data.posts[].snippetId` | string / null | 搜索命中摘要 id。 |
| `data.posts[].subredditId` | string / null | 子版块 id (t5_) |
| `data.posts[].safeSearch` | string / null | 搜索安全状态 (上游原值) |
| `data.posts[].structureType` | string / null | 搜索结果结构类型 (上游原值) |
| `data.posts[].subredditNsfw` | boolean / null | 子版块是否 NSFW。 与帖子 over18 分开。 |
| `data.posts[].subredditQuarantined` | boolean / null | 子版块是否被隔离。 |
| `data.posts[].actionInfo` | object / null | 选定摘要来源的事件信息。 |
| `data.posts[].actionInfo.position` | number / null | 结果位置。 |
| `data.posts[].actionInfo.relativePosition` | number / null | 相对位置。 |
| `data.posts[].actionInfo.type` | string / null | 事件类型。 |
| `data.posts[].poster` | object | 作者。 |
| `data.posts[].poster.nickname` | string / null | 作者用户名。 |
| `data.posts[].poster.profileUrl` | string / null | 作者主页。 |
| `data.posts[].poster.id` | string / null | 作者 id (t2_) |
| `data.count` | number | 本次返回条数。 |
| `data.pagination` | object | 来源定义字段，保留原值。 |
| `data.pagination.after` | string / null | Base64 编码的搜索续页游标, 原样传回 options.after。 |
| `data.pagination.hasMore` | boolean | 是否还有更多。 |

### 响应码规则

#### 基础规则

- 静态状态和错误恢复见[公共响应码基本规则](../api.md#response-codes)。

#### 业务规则

- 可按社区与时间筛选帖子，续页使用 `pagination.after`。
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

<a id="reddit-stats"></a>

## 接口：Reddit 互动统计（`stats`）

### 调用规范

- 基本规则见[公共规则](../api.md#common-rules)。
- LinkFox 请求为 `POST /pangolinfo/social/reddit/stats`。
- Pangolinfo 上游请求为 `POST /api/v1/social/reddit-stats`。

### 请求参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `target` | string | 是 | 帖子链接。 也可直接传帖子 id (如 z1c9z 或 t3_z1c9z) 最短 1，最长 2048。 |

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
  "target": "https://www.reddit.com/r/IAmA/comments/z1c9z/i_am_barack_obama_president_of_the_united_states/"
}
```

---

<a id="reddit-works"></a>

## 接口：Reddit 作品列表（`works`）

### 调用规范

- 基本规则见[公共规则](../api.md#common-rules)。
- LinkFox 请求为 `POST /pangolinfo/social/reddit/works`。
- Pangolinfo 上游请求为 `POST /api/v1/social/reddit-works`。

### 请求参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `target` | string | 是 | 主页链接。 也可直接传用户名 (可带 u/) 最短 1，最长 2048。 |
| `options` | object | 否 | 该操作支持的分页和筛选参数。 |
| `options.tab` | string | 否 | 作品类型, 默认按 URL 或 overview。可选值：submitted / comments / overview。 取值为 `submitted`、`comments`、`overview`。 |
| `options.limit` | integer | 否 | 每页条数, 默认 / 最大 100。 默认 `100`。 最小值 1，最大值 100。 |
| `options.after` | string / null | 否 | 续取作品: 上次输出的 pagination.after。 |

### 响应结构

根层级字段及成本响应头见[公共响应结构](../api.md#response-envelope)。以下是本操作的 `data` 字段。

| 字段 | 类型 | 说明 |
|------|------|------|
| `data` | object | 该操作的业务结果。 |
| `data.type` | string | 结果或来源对象类型。 取值为 `works`。 |
| `data.works` | object[] | 作品。 |
| `data.works[].workId` | string / null | 作品 id (帖子 t3_ / 评论 t1_) |
| `data.works[].workType` | string | 作品类型。 取值为 `post`、`comment`。 |
| `data.works[].type` | string | 同 workType。 取值为 `post`、`comment`。 |
| `data.works[].id36` | string | 短 id。 |
| `data.works[].authorId` | string / null | 作者 id (t2_) |
| `data.works[].url` | string / null | 链接。 |
| `data.works[].content` | string / null | 帖子: 正文, 没有时用标题。 评论: 评论内容。 |
| `data.works[].score` | number / null | 得分。 |
| `data.works[].likes` | number / null | 得分 (同 score) |
| `data.works[].createdUtc` | number / null | 发布时间秒级时间戳。 |
| `data.works[].createdISO` | string / null | 发布时间 ISO。 |
| `data.works[].subreddit` | string / null | 子版块名。 |
| `data.works[].subredditPrefixed` | string / null | 带前缀的子版块名, 如 r/pics。 |
| `data.works[].stickied` | boolean | 是否置顶。 |
| `data.works[].title` | string / null | 仅帖子: 标题。 |
| `data.works[].selftext` | string / null | 仅帖子: 正文。 |
| `data.works[].comments` | number / null | 仅帖子: 评论数。 |
| `data.works[].domain` | string / null | 仅帖子: 链接域名。 |
| `data.works[].thumbnail` | string / null | 仅帖子: 缩略图。 |
| `data.works[].isSelf` | boolean | 仅帖子: 是否自帖。 |
| `data.works[].isVideo` | boolean | 仅帖子: 是否视频。 |
| `data.works[].over18` | boolean | 仅帖子: 是否 NSFW。 |
| `data.works[].spoiler` | boolean | 仅帖子: 是否剧透。 |
| `data.works[].flair` | string / null | 仅帖子: 标签。 |
| `data.works[].upvoteRatio` | number / null | 仅帖子: 好评率。 |
| `data.works[].body` | string / null | 仅评论: 评论内容。 |
| `data.works[].linkId` | string / null | 仅评论: 所在帖子 id (t3_) |
| `data.works[].linkTitle` | string / null | 仅评论: 所在帖子标题。 |
| `data.works[].linkPermalink` | string / null | 仅评论: 所在帖子链接。 |
| `data.works[].isSubmitter` | boolean | 仅评论: 是否楼主。 |
| `data.works[].distinguished` | string / null | 仅评论: 特殊身份标记 (moderator / admin) |
| `data.works[].controversiality` | number / null | 仅评论: 是否有争议 (0 / 1) |
| `data.pagination` | object | 来源定义字段，保留原值。 |
| `data.pagination.after` | string / null | 下一页游标, 传回 options.after 续取。 |
| `data.pagination.hasMore` | boolean | 是否还有更多。 |

### 响应码规则

#### 基础规则

- 静态状态和错误恢复见[公共响应码基本规则](../api.md#response-codes)。

#### 业务规则

- 按用户及 `tab` 读作品。续页使用 `pagination.after`。
- Pango 按本次返回的有效作品计点，翻页是独立请求。

### 请求示例

```json
{
  "target": "https://www.reddit.com/user/spez/",
  "options": {
    "limit": 1
  }
}
```
