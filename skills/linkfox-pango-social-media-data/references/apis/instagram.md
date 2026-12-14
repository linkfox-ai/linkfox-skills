# Instagram 接口参考

[返回接口总览](../api.md)

<a id="instagram-comments"></a>

## 接口：Instagram 评论（`comments`）

### 调用规范

- 基本规则见[公共规则](../api.md#common-rules)。
- LinkFox 请求为 `POST /pangolinfo/social/instagram/comments`。
- Pangolinfo 上游请求为 `POST /api/v1/social/instagram-comments`。

### 请求参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `target` | string | 是 | 帖子 / reel 链接，也可直接传 shortcode（链接 /p/ 或 /reel/ 后那段） 最短 1，最长 2048。 |
| `options` | object | 否 | 该操作支持的分页和筛选参数。 |
| `options.maxPages` | integer | 否 | 每次请求采集的最大页数。默认 1，最大 5。仍有后续时，按对应游标续页。 |
| `options.cursor` | string / null | 否 | 续取评论: 上次输出的 pagination.comments.cursor。 |

### 响应结构

根层级字段及成本响应头见[公共响应结构](../api.md#response-envelope)。以下是本操作的 `data` 字段。

| 字段 | 类型 | 说明 |
|------|------|------|
| `data` | object | 该操作的业务结果。 |
| `data.type` | string | 结果或来源对象类型。 取值为 `comments`。 |
| `data.commentsCount` | number / null | 评论总数。 |
| `data.comments` | object[] | 评论, 与 instagram-post 同形。 |
| `data.comments[].nativeId` | string | 评论 id。 |
| `data.comments[].avatar` | string / null | 评论者头像。 |
| `data.comments[].nickname` | string / null | 评论者用户名。 |
| `data.comments[].time` | string / null | 评论时间 ISO。 |
| `data.comments[].content` | string / null | 评论内容。 |
| `data.comments[].profileUrl` | string / null | 评论者主页。 |
| `data.comments[].pk` | string / number / null | 评论 id。 |
| `data.comments[].username` | string / null | 评论者用户名。 |
| `data.comments[].userPk` | string / number / null | 评论者 id。 |
| `data.comments[].isVerified` | boolean | 评论者是否认证。 |
| `data.comments[].isUnpublished` | boolean | 评论者账号是否已删除 / 隐藏。 |
| `data.comments[].likes` | number / null | 点赞数。 |
| `data.comments[].parentCommentId` | string / number / null | 父评论 id。 顶层评论为 null。 |
| `data.comments[].childCommentCount` | number / null | 回复数。 匿名接口常为 null。 |
| `data.comments[].hasTranslation` | boolean | 是否可自动翻译。 |
| `data.comments[].restrictedStatus` | number / null | 受限状态码 (抑制 / 警告)。 不受限为 null。 |
| `data.comments[].isCovered` | boolean | 是否被折叠的敏感评论。 |
| `data.pagination` | object | 评论分页。 |
| `data.pagination.comments` | object | 来源定义字段，保留原值。 |
| `data.pagination.comments.cursor` | string / null | 下一页游标, 传回 options.cursor 续取。 null + hasMore 表示从头取。 |
| `data.pagination.comments.hasMore` | boolean | 是否还有更多。 |

### 响应码规则

#### 基础规则

- 静态状态和错误恢复见[公共响应码基本规则](../api.md#response-codes)。

#### 业务规则

- 按帖子读取一级评论。这一接口的选项没有独立回复模式。评论记录可能没有可直接比对的帖子 ID。
- Pango 按本次返回的有效评论或单独请求的有效回复计点。响应里的评论总量不可作为本次成本。

### 请求示例

```json
{
  "target": "https://www.instagram.com/p/BsOGulcndj-/",
  "options": {
    "maxPages": 1
  }
}
```

---

<a id="instagram-home"></a>

## 接口：Instagram 主页资料（`home`）

### 调用规范

- 基本规则见[公共规则](../api.md#common-rules)。
- LinkFox 请求为 `POST /pangolinfo/social/instagram/home`。
- Pangolinfo 上游请求为 `POST /api/v1/social/instagram-home`。

### 请求参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `target` | string | 是 | 主页链接。 也可直接传用户名 (可带 @) 最短 1，最长 2048。 |

### 响应结构

根层级字段及成本响应头见[公共响应结构](../api.md#response-envelope)。以下是本操作的 `data` 字段。

| 字段 | 类型 | 说明 |
|------|------|------|
| `data` | object | 该操作的业务结果。 |
| `data.pagination` | object | 作品分页。 |
| `data.pagination.endCursor` | string / null | 作品下一页游标 (可传给 instagram-works 的 options.cursor) |
| `data.pagination.hasMore` | boolean | 是否还有更多。 |
| `data.home` | object | 来源定义字段，保留原值。 |
| `data.home.user` | object | 来源定义字段，保留原值。 |
| `data.home.user.id` | number | 用户 id (数字。 超出 JS 精度, 以 accountId 为准) |
| `data.home.user.accountId` | string | 用户 id。 |
| `data.home.user.username` | string / null | 用户名。 |
| `data.home.user.is_verified` | boolean / null | 是否认证。 |
| `data.home.user.is_private` | boolean / null | 是否私密账号。 |
| `data.home.user.avatar` | string / null | 头像 (高清) |
| `data.home.user.signature` | string / null | 显示名 (全名) |
| `data.home.user.post_count` | number / null | 帖子数。 |
| `data.home.user.follower_count` | number / null | 粉丝数。 |
| `data.home.user.following_count` | number / null | 关注数。 |
| `data.home.user.bio` | string / null | 简介。 |
| `data.home.user.category_name` | string / null | 账号类目 (商业 / 创作者账号) |
| `data.home.user.category_enum` | string / null | 账号类目枚举。 |
| `data.home.user.businessEmail` | string / null | 商业邮箱。 匿名通常为 null。 |
| `data.home.user.email` | string / null | 商业邮箱 (同 businessEmail) |
| `data.home.user.externalLinks` | any[] | 外链: 有 external_url 时为链接字符串数组, 否则同 bioLinks。 |
| `data.home.user.bioLinks` | object[] | 简介外链 (上游原样) |
| `data.home.user.bioLinks[].url` | string / null | 链接。 |
| `data.home.user.bioLinks[].title` | string / null | 标题。 |
| `data.home.user.bioLinks[].lynx_url` | string / null | Instagram 跳转链接。 |
| `data.home.user.bioLinks[].link_id` | string / null | 链接 id。 |
| `data.home.user.bioLinks[].link_type` | string / null | 链接类型, 如 external。 |
| `data.home.user.bioLinks[].is_pinned` | boolean | 是否置顶。 |
| `data.home.user.bioLinks[].image_url` | string / null | 图标。 |
| `data.home.user.bioLinks[].media_type` | string / null | 媒体类型。 |
| `data.home.user.bioLinks[].media_accent_color_hex` | string / null | 主题色。 |
| `data.home.user.bioLinks[].creation_source` | string / null | 创建来源。 |
| `data.home.posts` | object[] | 首屏作品 (最多 12 条) |
| `data.home.posts[].url` | string / null | 帖子链接。 |
| `data.home.posts[].type` | string | 作品类型。 取值为 `video`、`image`。 |
| `data.home.posts[].cover` | string / null | 封面。 |
| `data.home.posts[].copywriting` | string / null | 正文。 |
| `data.home.posts[].likes` | number / null | 点赞数。 匿名首屏 / 翻页不给, 为 null。 |
| `data.home.posts[].comments` | number / null | 评论数。 匿名首屏 / 翻页不给, 为 null。 |
| `data.home.posts[].is_pinned` | boolean | 是否置顶。 |
| `data.home.posts[].published_at` | number / null | 发布时间毫秒时间戳。 匿名常为 null。 |
| `data.home.posts[].video_view_count` | number / null | 播放数。 匿名常为 null。 |
| `data.home.posts[].mediaId` | string / null | 媒体 id。 |
| `data.home.posts[].pk` | string / null | 帖子数字 id。 |
| `data.home.posts[].shortcode` | string / null | 帖子 shortcode。 |
| `data.home.posts[].dimensions` | object | 尺寸。 匿名接口通常为空对象。 |
| `data.home.posts[].dimensions.width` | number | 宽度。 |
| `data.home.posts[].dimensions.height` | number | 高度。 |
| `data.home.posts[].isVideo` | boolean | 是否视频。 |
| `data.home.posts[].mediaType` | number / null | 1 图片 / 2 视频 / 8 轮播。 |
| `data.home.posts[].carouselMediaCount` | number / null | 轮播张数。 非轮播为 null。 |
| `data.home.posts[].videoUrl` | string / null | 视频地址。 匿名常为 null。 |
| `data.home.posts[].displayUrl` | string / null | 展示图。 |
| `data.home.posts[].accessibilityCaption` | string / null | 无障碍描述。 |
| `data.home.posts[].productType` | string / null | 产品类型: feed / clips / carousel_container。 |
| `data.home.posts[].location` | any | 地点 (上游原样)。 没有为 null。 |
| `data.home.posts[].commentsDisabled` | boolean / null | 是否关闭评论。 |

### 响应码规则

#### 基础规则

- 静态状态和错误恢复见[公共响应码基本规则](../api.md#response-codes)。

#### 业务规则

- 资料和首屏作品位于 `data.home`。后续作品用作品接口，并按文档传递游标。
- Pango 通常按有效主页主体计点。附带的首屏作品以 `billing` 的计量口径为准。

### 请求示例

```json
{
  "target": "https://www.instagram.com/nasa/"
}
```

---

<a id="instagram-post"></a>

## 接口：Instagram 帖子详情（`post`）

### 调用规范

- 基本规则见[公共规则](../api.md#common-rules)。
- LinkFox 请求为 `POST /pangolinfo/social/instagram/post`。
- Pangolinfo 上游请求为 `POST /api/v1/social/instagram-post`。

### 请求参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `target` | string | 是 | 帖子 / reel 链接，也可直接传 shortcode（链接 /p/ 或 /reel/ 后那段） 最短 1，最长 2048。 |

### 响应结构

根层级字段及成本响应头见[公共响应结构](../api.md#response-envelope)。以下是本操作的 `data` 字段。

| 字段 | 类型 | 说明 |
|------|------|------|
| `data` | object | 该操作的业务结果。 |
| `data.type` | string | 结果或来源对象类型。 取值为 `post`。 |
| `data.poster` | object | 作者。 |
| `data.poster.avatarCanvas` | string / null | 头像 (兼容旧键, 同 avatar) |
| `data.poster.nickname` | string / null | 用户名。 |
| `data.poster.profileUrl` | string / null | 主页链接。 |
| `data.poster.pk` | string / number / null | 用户 id。 |
| `data.poster.username` | string / null | 用户名。 |
| `data.poster.fullName` | string / null | 全名。 |
| `data.poster.avatar` | string / null | 头像。 |
| `data.poster.isVerified` | boolean | 是否认证。 |
| `data.poster.isPrivate` | boolean | 是否私密账号。 |
| `data.post` | object | 来源定义字段，保留原值。 |
| `data.post.captionText` | string / null | 正文。 |
| `data.post.hashtags` | string[] | 正文话题 (不含 #) |
| `data.post.mentions` | string[] | 正文提及 (不含 @) |
| `data.post.videoSrc` | null | 恒为 null (兼容旧键)。 视频地址见 videoUrl / videoVersions。 |
| `data.post.publishedAt` | object / null | 发布时间 (text 为 ISO) |
| `data.post.publishedAt.text` | string / null | 上游原始时间文本。 |
| `data.post.publishedAt.value` | number / null | 解析后的毫秒时间戳。 解析失败为 null。 |
| `data.post.likes` | number / null | 点赞数。 作者隐藏时为 null。 |
| `data.post.commentCount` | number / null | 评论数。 |
| `data.post.shortcode` | string / null | 帖子 shortcode。 |
| `data.post.pk` | string / number / null | 帖子数字 id。 |
| `data.post.url` | string | 帖子链接。 |
| `data.post.typename` | string / null | 上游媒体类型名, 如 XIGPolarisImageMedia。 |
| `data.post.productType` | string / null | 产品类型: feed / clips (Reels) / carousel_container …。 |
| `data.post.mediaType` | number / null | 媒体类型: 1 图片 / 2 视频 / 8 轮播。 |
| `data.post.captionIsEdited` | boolean | 正文是否编辑过。 |
| `data.post.captionCreatedAt` | string / null | 正文最后编辑时间 ISO。 |
| `data.post.plays` | number / null | 播放数 (视频)。 匿名常为 null。 |
| `data.post.views` | number / null | 浏览数 (视频)。 匿名常为 null。 |
| `data.post.likeAndViewCountsDisabled` | boolean | 作者是否隐藏了点赞 / 播放数。 |
| `data.post.commentsDisabled` | boolean / null | 帖子是否关闭评论。 |
| `data.post.commentingDisabledForViewer` | boolean / null | 匿名访客是否被禁评。 |
| `data.post.width` | number / null | 原始宽。 |
| `data.post.height` | number / null | 原始高。 |
| `data.post.isPaidPartnership` | boolean | 是否付费合作。 |
| `data.post.accessibilityCaption` | string / null | 无障碍描述 (平台自动生成) |
| `data.post.cover` | string / null | 封面 (第一张图) |
| `data.post.videoUrl` | string / null | 视频地址 (最高清晰度)。 图片为 null。 |
| `data.post.videoVersions` | object[] | 视频各清晰度。 图片为空。 |
| `data.post.videoVersions[].type` | number / null | 清晰度类型 (平台枚举) |
| `data.post.videoVersions[].width` | number / null | 宽。 |
| `data.post.videoVersions[].height` | number / null | 高。 |
| `data.post.videoVersions[].url` | string | 来源 URL。 |
| `data.post.imageCandidates` | object[] | 图片各尺寸。 |
| `data.post.imageCandidates[].width` | number / null | 宽。 匿名接口常为 null。 |
| `data.post.imageCandidates[].height` | number / null | 高。 |
| `data.post.imageCandidates[].url` | string | 来源 URL。 |
| `data.post.carousel` | object[] | 轮播子媒体。 非轮播为空。 |
| `data.post.carousel[].pk` | string / number / null | 子媒体 id。 |
| `data.post.carousel[].mediaType` | number / null | 1 图片 / 2 视频。 |
| `data.post.carousel[].width` | number / null | 宽。 |
| `data.post.carousel[].height` | number / null | 高。 |
| `data.post.carousel[].accessibilityCaption` | string / null | 无障碍描述。 |
| `data.post.carousel[].videoVersions` | object[] | 来源定义字段，保留原值。 |
| `data.post.carousel[].videoVersions[].type` | number / null | 清晰度类型 (平台枚举) |
| `data.post.carousel[].videoVersions[].width` | number / null | 宽。 |
| `data.post.carousel[].videoVersions[].height` | number / null | 高。 |
| `data.post.carousel[].videoVersions[].url` | string | 来源 URL。 |
| `data.post.carousel[].imageCandidates` | object[] | 来源定义字段，保留原值。 |
| `data.post.carousel[].imageCandidates[].width` | number / null | 宽。 匿名接口常为 null。 |
| `data.post.carousel[].imageCandidates[].height` | number / null | 高。 |
| `data.post.carousel[].imageCandidates[].url` | string | 来源 URL。 |
| `data.post.music` | object / null | 背景音乐 (引用音乐库时)。 没有为 null。 |
| `data.post.music.audioClusterId` | string / number / null | 音乐 id。 |
| `data.post.music.title` | string / null | 曲名。 |
| `data.post.music.artist` | string / null | 歌手。 |
| `data.post.music.coverArtUrl` | string / null | 封面。 |
| `data.post.originalSound` | object / null | 原创音轨。 没有为 null。 |
| `data.post.originalSound.audioAssetId` | string / number / null | 音轨 id。 |
| `data.post.originalSound.originalAudioTitle` | string / null | 音轨名。 |
| `data.post.originalSound.consumptionInfo` | object / null | 来源定义字段，保留原值。 |
| `data.post.originalSound.consumptionInfo.isTrendingInClips` | boolean | 是否 Reels 热门音轨。 |
| `data.post.coauthors` | object[] | 共同作者。 |
| `data.post.coauthors[].pk` | string / number / null | 用户 id。 |
| `data.post.coauthors[].username` | string / null | 用户名。 |
| `data.post.location` | object / null | 地点。 没有为 null。 |
| `data.post.location.pk` | string / number / null | 地点 id。 |
| `data.post.location.name` | string / null | 地点名。 |
| `data.post.location.slug` | string / null | 地点 slug。 |
| `data.comments` | object[] | 顶层评论。 |
| `data.comments[].nativeId` | string | 评论 id。 |
| `data.comments[].avatar` | string / null | 评论者头像。 |
| `data.comments[].nickname` | string / null | 评论者用户名。 |
| `data.comments[].time` | string / null | 评论时间 ISO。 |
| `data.comments[].content` | string / null | 评论内容。 |
| `data.comments[].profileUrl` | string / null | 评论者主页。 |
| `data.comments[].pk` | string / number / null | 评论 id。 |
| `data.comments[].username` | string / null | 评论者用户名。 |
| `data.comments[].userPk` | string / number / null | 评论者 id。 |
| `data.comments[].isVerified` | boolean | 评论者是否认证。 |
| `data.comments[].isUnpublished` | boolean | 评论者账号是否已删除 / 隐藏。 |
| `data.comments[].likes` | number / null | 点赞数。 |
| `data.comments[].parentCommentId` | string / number / null | 父评论 id。 顶层评论为 null。 |
| `data.comments[].childCommentCount` | number / null | 回复数。 匿名接口常为 null。 |
| `data.comments[].hasTranslation` | boolean | 是否可自动翻译。 |
| `data.comments[].restrictedStatus` | number / null | 受限状态码 (抑制 / 警告)。 不受限为 null。 |
| `data.comments[].isCovered` | boolean | 是否被折叠的敏感评论。 |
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
  "target": "https://www.instagram.com/p/BsOGulcndj-/"
}
```

---

<a id="instagram-search"></a>

## 接口：Instagram 关键词搜索（`search`）

### 调用规范

- 基本规则见[公共规则](../api.md#common-rules)。
- LinkFox 请求为 `POST /pangolinfo/social/instagram/search`。
- Pangolinfo 上游请求为 `POST /api/v1/social/instagram-search`。

### 请求参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `target` | string | 是 | 搜索关键词。 最短 1，最长 2048。 |
| `options` | object | 否 | 该操作支持的分页和筛选参数。 |
| `options.maxPages` | integer | 否 | 每次请求采集的最大页数。默认 1，最大 5。仍有后续时，按对应游标续页。 |
| `options.cursor` | string / null | 否 | 续取: 上次输出的 pagination.cursor。 null + hasMore 表示从首屏重取。 |

### 响应结构

根层级字段及成本响应头见[公共响应结构](../api.md#response-envelope)。以下是本操作的 `data` 字段。

| 字段 | 类型 | 说明 |
|------|------|------|
| `data` | object | 该操作的业务结果。 |
| `data.query` | string | 搜索关键词。 |
| `data.relatedKeywords` | string[] | 相关搜索关键词。 续页可能为空。 |
| `data.items` | object[] | 匿名 reels 搜索结果。 |
| `data.items[].id` | string | 媒体 id。 |
| `data.items[].shortcode` | string / null | reel shortcode。 |
| `data.items[].typename` | string / null | 媒体类型。 |
| `data.items[].caption` | string / null | 文案。 |
| `data.items[].playCount` | number / null | 播放数。 |
| `data.items[].publishedAt` | object / null | 发布时间。 由媒体 pk 推算 (pk &gt;&gt; 23) + 1314220021721, text 为 ISO。 |
| `data.items[].publishedAt.text` | string / null | 上游原始时间文本。 |
| `data.items[].publishedAt.value` | number / null | 解析后的毫秒时间戳。 解析失败为 null。 |
| `data.items[].displayUri` | string / null | 封面。 |
| `data.items[].user` | object | 来源定义字段，保留原值。 |
| `data.items[].user.pk` | string / number / null | 用户 pk。 |
| `data.items[].user.id` | string / null | 用户 id。 |
| `data.items[].user.username` | string / null | 用户名。 |
| `data.items[].user.fullName` | string / null | 全名。 |
| `data.items[].user.isVerified` | boolean | 是否认证。 |
| `data.items[].user.isPrivate` | boolean | 是否私密。 |
| `data.items[].user.profilePicUrl` | string / null | 头像。 |
| `data.items[].videoVersions` | object[] | 视频地址和清晰度。 |
| `data.items[].videoVersions[].type` | number / null | 清晰度类型 (平台枚举) |
| `data.items[].videoVersions[].width` | number / null | 宽。 |
| `data.items[].videoVersions[].height` | number / null | 高。 |
| `data.items[].videoVersions[].url` | string | 来源 URL。 |
| `data.items[].url` | string / null | reel 完整链接。 |
| `data.pagination` | object | 来源定义字段，保留原值。 |
| `data.pagination.cursor` | string / null | 传回 options.cursor。 null + hasMore 表示重取首屏, 可能重复。 |
| `data.pagination.hasMore` | boolean | 是否可续取。 |

### 响应码规则

#### 基础规则

- 静态状态和错误恢复见[公共响应码基本规则](../api.md#response-codes)。

#### 业务规则

- 保留响应原有字段及类型。
- Pango 按本次返回的有效搜索结果计点，翻页是独立请求。

### 请求示例

```json
{
  "target": "landscape",
  "options": {
    "maxPages": 1
  }
}
```

---

<a id="instagram-stats"></a>

## 接口：Instagram 互动统计（`stats`）

### 调用规范

- 基本规则见[公共规则](../api.md#common-rules)。
- LinkFox 请求为 `POST /pangolinfo/social/instagram/stats`。
- Pangolinfo 上游请求为 `POST /api/v1/social/instagram-stats`。

### 请求参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `target` | string | 是 | 帖子 / reel 链接，也可直接传 shortcode（链接 /p/ 或 /reel/ 后那段） 最短 1，最长 2048。 |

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
  "target": "https://www.instagram.com/p/BsOGulcndj-/"
}
```

---

<a id="instagram-works"></a>

## 接口：Instagram 作品列表（`works`）

### 调用规范

- 基本规则见[公共规则](../api.md#common-rules)。
- LinkFox 请求为 `POST /pangolinfo/social/instagram/works`。
- Pangolinfo 上游请求为 `POST /api/v1/social/instagram-works`。

### 请求参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `target` | string | 是 | 主页链接。 也可直接传用户名 (可带 @) 最短 1，最长 2048。 |
| `options` | object | 否 | 该操作支持的分页和筛选参数。 |
| `options.cursor` | string / null | 否 | 续页: 上次输出的 pagination.cursor, 或 instagram-home 的 pagination.endCursor。 |

### 响应结构

根层级字段及成本响应头见[公共响应结构](../api.md#response-envelope)。以下是本操作的 `data` 字段。

| 字段 | 类型 | 说明 |
|------|------|------|
| `data` | object | 该操作的业务结果。 |
| `data.type` | string | 结果或来源对象类型。 取值为 `works`。 |
| `data.pagination` | object | 作品分页。 |
| `data.pagination.cursor` | string / null | 下一页游标, 传回 options.cursor 续取。 null + hasMore 表示首屏被截断, 从头取。 |
| `data.pagination.hasMore` | boolean | 是否还有更多。 |
| `data.works` | object[] | 作品列表。 |
| `data.works[].url` | string / null | 帖子链接。 |
| `data.works[].type` | string | 作品类型。 取值为 `video`、`image`。 |
| `data.works[].cover` | string / null | 封面。 |
| `data.works[].copywriting` | string / null | 正文。 |
| `data.works[].likes` | number / null | 点赞数。 匿名首屏 / 翻页不给, 为 null。 |
| `data.works[].comments` | number / null | 评论数。 匿名首屏 / 翻页不给, 为 null。 |
| `data.works[].is_pinned` | boolean | 是否置顶。 |
| `data.works[].published_at` | number / null | 发布时间毫秒时间戳。 匿名常为 null。 |
| `data.works[].video_view_count` | number / null | 播放数。 匿名常为 null。 |
| `data.works[].mediaId` | string / null | 媒体 id。 |
| `data.works[].pk` | string / null | 帖子数字 id。 |
| `data.works[].shortcode` | string / null | 帖子 shortcode。 |
| `data.works[].dimensions` | object | 尺寸。 匿名接口通常为空对象。 |
| `data.works[].dimensions.width` | number | 宽度。 |
| `data.works[].dimensions.height` | number | 高度。 |
| `data.works[].isVideo` | boolean | 是否视频。 |
| `data.works[].mediaType` | number / null | 1 图片 / 2 视频 / 8 轮播。 |
| `data.works[].carouselMediaCount` | number / null | 轮播张数。 非轮播为 null。 |
| `data.works[].videoUrl` | string / null | 视频地址。 匿名常为 null。 |
| `data.works[].displayUrl` | string / null | 展示图。 |
| `data.works[].accessibilityCaption` | string / null | 无障碍描述。 |
| `data.works[].productType` | string / null | 产品类型: feed / clips / carousel_container。 |
| `data.works[].location` | any | 地点 (上游原样)。 没有为 null。 |
| `data.works[].commentsDisabled` | boolean / null | 是否关闭评论。 |

### 响应码规则

#### 基础规则

- 静态状态和错误恢复见[公共响应码基本规则](../api.md#response-codes)。

#### 业务规则

- 作品续页使用上一次响应的 `endCursor`，对应请求 `options.cursor`。
- Pango 按本次返回的有效作品计点，翻页是独立请求。

### 请求示例

```json
{
  "target": "https://www.instagram.com/nasa/"
}
```
