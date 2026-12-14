# Pinterest 接口参考

[返回接口总览](../api.md)

<a id="pinterest-comments"></a>

## 接口：Pinterest 评论（`comments`）

### 调用规范

- 基本规则见[公共规则](../api.md#common-rules)。
- LinkFox 请求为 `POST /pangolinfo/social/pinterest/comments`。
- Pangolinfo 上游请求为 `POST /api/v1/social/pinterest-comments`。

### 请求参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `target` | string | 是 | 帖子链接。 也可直接传pin id (纯数字) 最短 1，最长 2048。 |
| `options` | object | 否 | 该操作支持的分页和筛选参数。 |
| `options.maxPages` | integer | 否 | 每次请求采集的最大页数。默认 1，最大 5。仍有后续时，按对应游标续页。 |
| `options.cursor` | string / null | 否 | 续取评论: 上次输出的 pagination.comments.bookmark。 |

### 响应结构

根层级字段及成本响应头见[公共响应结构](../api.md#response-envelope)。以下是本操作的 `data` 字段。

| 字段 | 类型 | 说明 |
|------|------|------|
| `data` | object | 该操作的业务结果。 |
| `data.type` | string | 结果或来源对象类型。 取值为 `comments`。 |
| `data.commentsCount` | number / null | 评论总数。 |
| `data.comments` | object[] | 评论, 与 pinterest-post 同形。 |
| `data.comments[].id` | string | 评论 id。 |
| `data.comments[].content` | string / null | 评论内容。 |
| `data.comments[].avatar` | string / null | 评论者头像。 |
| `data.comments[].nickname` | string / null | 评论者显示名。 |
| `data.comments[].profileUrl` | string / null | 评论者主页。 |
| `data.comments[].userId` | string / null | 评论者 id。 |
| `data.comments[].username` | string / null | 评论者用户名。 |
| `data.comments[].createdAt` | object / null | 评论时间。 |
| `data.comments[].createdAt.text` | string / null | 上游原始时间文本。 |
| `data.comments[].createdAt.value` | number / null | 解析后的毫秒时间戳。 解析失败为 null。 |
| `data.comments[].likes` | number | 回应数。 |
| `data.comments[].replyCount` | number | 回复数 (回复内容不展开) |
| `data.pagination` | object | 评论分页, 游标传 options.cursor 续取。 |
| `data.pagination.comments` | object | 来源定义字段，保留原值。 |
| `data.pagination.comments.bookmark` | string / null | 下一页游标, 传回对应 options 续取。 null = 没有下一页 (hasMore 为 true 时表示从头取) |
| `data.pagination.comments.hasMore` | boolean | 是否还有更多。 |

### 响应码规则

#### 基础规则

- 静态状态和错误恢复见[公共响应码基本规则](../api.md#response-codes)。

#### 业务规则

- 下一页使用 `data.pagination.comments.bookmark` 的原值填入 `options.cursor`。Pin 如被删除、转私密或来源不可读，可能返回业务 `404`。
- Pango 按本次返回的有效评论或单独请求的有效回复计点。响应里的评论总量不可作为本次成本。

### 请求示例

```json
{
  "target": "https://www.pinterest.com/pin/142567144449081155/",
  "options": {
    "maxPages": 1
  }
}
```

---

<a id="pinterest-home"></a>

## 接口：Pinterest 主页资料（`home`）

### 调用规范

- 基本规则见[公共规则](../api.md#common-rules)。
- LinkFox 请求为 `POST /pangolinfo/social/pinterest/home`。
- Pangolinfo 上游请求为 `POST /api/v1/social/pinterest-home`。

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
| `data.profile.accountId` | string / null | 用户 id。 |
| `data.profile.userId` | string / null | 用户 id (同 accountId) |
| `data.profile.username` | string / null | 用户名。 |
| `data.profile.nickname` | string / null | 显示名, 没有时用用户名。 |
| `data.profile.fullName` | string / null | 全名。 |
| `data.profile.firstName` | string / null | 名。 |
| `data.profile.profileUrl` | string | 主页链接。 |
| `data.profile.avatar` | string / null | 头像 (大图) |
| `data.profile.followersCount` | number / null | 粉丝数。 |
| `data.profile.followingCount` | number / null | 关注数。 |
| `data.profile.postsCount` | number / null | Pin 数。 |
| `data.profile.bio` | string / null | 简介。 |
| `data.profile.registerTime` | object | 注册时间。 |
| `data.profile.registerTime.text` | string / null | 原文 (RFC 2822) |
| `data.profile.registerTime.timestamp` | number / null | 毫秒时间戳。 |
| `data.profile.registerTime.iso` | string / null | ISO 时间。 |
| `data.profile.isPrivate` | boolean | 是否私密主页。 |
| `data.profile.verified` | boolean | 是否认证商家。 |
| `data.profile.contactEmail` | string / null | 从简介里提取的邮箱。 |
| `data.profile.externalLinks` | string[] | 外链 (网站 / 域名 / Impressum / Instagram) |
| `data.profile.boardCount` | number / null | 画板数。 |
| `data.profile.websiteUrl` | string / null | 个人网站。 |
| `data.profile.domainUrl` | string / null | 认领的域名。 |
| `data.profile.domainVerified` | boolean | 域名是否已验证。 |
| `data.profile.instagramUsername` | string / null | 绑定的 Instagram 用户名。 |
| `data.profile.targetUrl` | string | 请求的链接。 |
| `data.works` | object[] | 主页首屏 Pin (不翻页) |
| `data.works[].workId` | string | Pin id。 |
| `data.works[].pinId` | string | Pin id (同 workId) |
| `data.works[].workType` | string | 作品类型。 取值为 `pin`。 |
| `data.works[].url` | string | Pin 链接。 |
| `data.works[].title` | string / null | 标题。 |
| `data.works[].content` | string / null | 描述。 |
| `data.works[].description` | string / null | 描述 (同 content) |
| `data.works[].cover` | string / null | 封面图 (736 宽) |
| `data.works[].image` | string / null | 图片 (同 cover) |
| `data.works[].imageWidth` | number / null | 图片宽。 |
| `data.works[].imageHeight` | number / null | 图片高。 |
| `data.works[].comments` | number / null | 评论数。 主页首屏通常不给。 |
| `data.works[].repinCount` | number / null | 保存数。 主页首屏通常不给。 |
| `data.works[].createdAt` | string / null | 发布时间原文 (RFC 2822) |
| `data.works[].publishedAt` | number / null | 发布时间毫秒时间戳。 |
| `data.works[].link` | string / null | 外链。 |
| `data.works[].linkDomain` | string / null | 外链域名。 |
| `data.works[].isVideo` | boolean | 是否视频。 |
| `data.works[].dominantColor` | string / null | 主色。 |
| `data.works[].reactionCounts` | object / null | 按表情类型的回应数。 |
| `data.works[].board` | object / null | 所在画板 (上游原样) |

### 响应码规则

#### 基础规则

- 静态状态和错误恢复见[公共响应码基本规则](../api.md#response-codes)。

#### 业务规则

- 保留响应原有字段及类型。
- Pango 通常按有效主页主体计点。附带的首屏作品以 `billing` 的计量口径为准。

### 请求示例

```json
{
  "target": "https://www.pinterest.com/nasa/"
}
```

---

<a id="pinterest-post"></a>

## 接口：Pinterest Pin 详情（`post`）

### 调用规范

- 基本规则见[公共规则](../api.md#common-rules)。
- LinkFox 请求为 `POST /pangolinfo/social/pinterest/post`。
- Pangolinfo 上游请求为 `POST /api/v1/social/pinterest-post`。

### 请求参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `target` | string | 是 | 帖子链接 (支持短链)。 也可直接传pin id (纯数字) 最短 1，最长 2048。 |

### 响应结构

根层级字段及成本响应头见[公共响应结构](../api.md#response-envelope)。以下是本操作的 `data` 字段。

| 字段 | 类型 | 说明 |
|------|------|------|
| `data` | object | 该操作的业务结果。 |
| `data.type` | string | 结果或来源对象类型。 取值为 `post`。 |
| `data.poster` | object | 作者。 |
| `data.poster.id` | string / null | 用户 id。 |
| `data.poster.username` | string / null | 用户名 (主页链接里的那段) |
| `data.poster.nickname` | string / null | 显示名, 没有时用用户名。 |
| `data.poster.avatar` | string / null | 头像链接。 |
| `data.poster.profileUrl` | string / null | 主页链接。 |
| `data.post` | object | 来源定义字段，保留原值。 |
| `data.post.id` | string | Pin id。 |
| `data.post.url` | string | Pin 链接。 |
| `data.post.title` | string / null | 标题。 |
| `data.post.captionText` | string / null | 描述正文。 |
| `data.post.publishedAt` | object / null | 发布时间 (text 为 RFC 2822 原文) |
| `data.post.publishedAt.text` | string / null | 上游原始时间文本。 |
| `data.post.publishedAt.value` | number / null | 解析后的毫秒时间戳。 解析失败为 null。 |
| `data.post.likes` | number | 所有表情回应合计。 |
| `data.post.commentsCount` | number / null | 评论数。 搜索结果里通常为 null。 |
| `data.post.share` | number / null | 分享数。 没有时回退为 repins。 |
| `data.post.repins` | number / null | 保存 (repin) 数。 |
| `data.post.reactions` | object | 按表情类型的回应数, 键为类型编号 (1 = 喜欢, 2 = 爱心 …) |
| `data.post.link` | string / null | 外链 (Pin 指向的网站) |
| `data.post.domain` | string / null | 外链域名。 用户上传为 "Uploaded by user"。 |
| `data.post.isVideo` | boolean | 是否视频。 |
| `data.post.cover` | string / null | 封面 (第一个媒体) |
| `data.post.media` | object[] | 媒体列表 (轮播全部展开) |
| `data.post.media[].type` | string | 媒体类型。 取值为 `image`、`video`。 |
| `data.post.media[].url` | string | 原图 / 视频链接。 |
| `data.post.media[].width` | number / null | 宽 (px) |
| `data.post.media[].height` | number / null | 高 (px) |
| `data.post.media[].cover` | string / null | 仅视频: 封面图。 |
| `data.post.media[].durationMs` | number / null | 仅视频: 时长 (毫秒) |
| `data.post.board` | object / null | 所在画板。 |
| `data.post.board.id` | string / null | 画板 id。 |
| `data.post.board.name` | string / null | 画板名。 |
| `data.post.board.url` | string / null | 画板链接。 |
| `data.post.altText` | string / null | 图片替代文本 (平台自动生成或作者填写) |
| `data.post.dominantColor` | string / null | 主色, 如 #7c796e。 |
| `data.comments` | object[] | 评论 (Pinterest 只有顶层评论) |
| `data.comments[].id` | string | 评论 id。 |
| `data.comments[].content` | string / null | 评论内容。 |
| `data.comments[].avatar` | string / null | 评论者头像。 |
| `data.comments[].nickname` | string / null | 评论者显示名。 |
| `data.comments[].profileUrl` | string / null | 评论者主页。 |
| `data.comments[].userId` | string / null | 评论者 id。 |
| `data.comments[].username` | string / null | 评论者用户名。 |
| `data.comments[].createdAt` | object / null | 评论时间。 |
| `data.comments[].createdAt.text` | string / null | 上游原始时间文本。 |
| `data.comments[].createdAt.value` | number / null | 解析后的毫秒时间戳。 解析失败为 null。 |
| `data.comments[].likes` | number | 回应数。 |
| `data.comments[].replyCount` | number | 回复数 (回复内容不展开) |
| `data.pagination` | object | 评论分页, 游标传 options.cursor 续取。 |
| `data.pagination.comments` | object | 来源定义字段，保留原值。 |
| `data.pagination.comments.bookmark` | string / null | 下一页游标, 传回对应 options 续取。 null = 没有下一页 (hasMore 为 true 时表示从头取) |
| `data.pagination.comments.hasMore` | boolean | 是否还有更多。 |

### 响应码规则

#### 基础规则

- 静态状态和错误恢复见[公共响应码基本规则](../api.md#response-codes)。

#### 业务规则

- 有效 Pin 可返回详情和首屏评论。详情附带的评论与独立评论调用的计量口径不同。
- Pango 通常按一个有效主体计点。附带首屏评论或回复以 `billing` 的计量口径为准。

### 请求示例

```json
{
  "target": "https://www.pinterest.com/pin/142567144449081155/"
}
```

---

<a id="pinterest-stats"></a>

## 接口：Pinterest 互动统计（`stats`）

### 调用规范

- 基本规则见[公共规则](../api.md#common-rules)。
- LinkFox 请求为 `POST /pangolinfo/social/pinterest/stats`。
- Pangolinfo 上游请求为 `POST /api/v1/social/pinterest-stats`。

### 请求参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `target` | string | 是 | 帖子链接。 也可直接传pin id (纯数字) 最短 1，最长 2048。 |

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
  "target": "https://www.pinterest.com/pin/142567144449081155/"
}
```
