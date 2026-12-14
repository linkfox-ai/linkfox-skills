---
name: linkfox-pango-social-media-data
description: 通过 Pango 查询电商商品、品牌和竞品在 TikTok、Instagram、YouTube、Facebook、Reddit、X（Twitter）、Pinterest、Threads、Trustpilot、Naver Cafe 的公开社媒数据。适用于根据链接或 ID 查帖子、视频与评论，按平台查看账号主页、公开作品、互动统计、字幕，或按关键词搜索商品口碑与社区帖子。支持的操作和分页方式因平台而异。
---

# Pango 社媒公开数据

## 适用范围

### 适用

用公开社媒、社区和评论数据做选品调研、品牌口碑分析、竞品内容研究和售后反馈整理。

| 用户表达 | 查询场景 |
|---|---|
| 看一下这条 TikTok 视频或 Instagram 帖子的具体内容 | 用已有链接查询单帖详情。 |
| 找这个产品在 Reddit 上的讨论，想看用户反馈 | 先用关键词找帖子，或在已知子版块查看列表；选定帖子后查询评论。 |
| 这个品牌在 YouTube 上都发了什么，视频讲了哪些卖点 | 按需查频道、作品或视频字幕。 |
| 看这个商家在 Trustpilot 上的一星评价 | 使用商家域名或页面链接查询评论，按星级筛选。 |
| 看韩国 Naver Cafe 上有没有讨论这款产品的帖子 | 使用关键词搜索韩国公开社区帖子，按需附带评论。 |

### 边界

适用对象是商品和电商相关的公开内容。私密内容、账号登录、发帖、评论、点赞、广告投放和店铺运营请使用对应的授权工具。TikTok Shop 销售、订单、GMV 和广告归因使用对应电商或广告数据技能。

## 接口清单

下表中的操作是脚本的第一个参数。每个链接对应具体请求和响应合同，完整的网关路径见[接口总览](references/api.md)。

| 平台 | 接口文档与操作 | 对应脚本 |
|---|---|---|
| TikTok | [帖子 `post`](references/apis/tiktok.md#tiktok-post)、[评论 `comments`](references/apis/tiktok.md#tiktok-comments)、[主页 `home`](references/apis/tiktok.md#tiktok-home)、[作品 `works`](references/apis/tiktok.md#tiktok-works)、[搜索 `search`](references/apis/tiktok.md#tiktok-search)、[统计 `stats`](references/apis/tiktok.md#tiktok-stats)、[字幕 `transcript`](references/apis/tiktok.md#tiktok-transcript) | `scripts/tiktok.py` |
| Instagram | [帖子 `post`](references/apis/instagram.md#instagram-post)、[评论 `comments`](references/apis/instagram.md#instagram-comments)、[主页 `home`](references/apis/instagram.md#instagram-home)、[作品 `works`](references/apis/instagram.md#instagram-works)、[搜索 `search`](references/apis/instagram.md#instagram-search)、[统计 `stats`](references/apis/instagram.md#instagram-stats) | `scripts/instagram.py` |
| YouTube | [视频 `post`](references/apis/youtube.md#youtube-post)、[评论 `comments`](references/apis/youtube.md#youtube-comments)、[频道 `home`](references/apis/youtube.md#youtube-home)、[作品 `works`](references/apis/youtube.md#youtube-works)、[搜索 `search`](references/apis/youtube.md#youtube-search)、[统计 `stats`](references/apis/youtube.md#youtube-stats)、[字幕 `transcript`](references/apis/youtube.md#youtube-transcript) | `scripts/youtube.py` |
| Facebook | [帖子 `post`](references/apis/facebook.md#facebook-post)、[评论 `comments`](references/apis/facebook.md#facebook-comments)、[主页 `home`](references/apis/facebook.md#facebook-home)、[搜索 `search`](references/apis/facebook.md#facebook-search)、[统计 `stats`](references/apis/facebook.md#facebook-stats) | `scripts/facebook.py` |
| Reddit | [帖子 `post`](references/apis/reddit.md#reddit-post)、[评论 `comments`](references/apis/reddit.md#reddit-comments)、[主页 `home`](references/apis/reddit.md#reddit-home)、[作品 `works`](references/apis/reddit.md#reddit-works)、[社区 `community`](references/apis/reddit.md#reddit-community)、[搜索 `search`](references/apis/reddit.md#reddit-search)、[统计 `stats`](references/apis/reddit.md#reddit-stats) | `scripts/reddit.py` |
| X（Twitter） | [帖子 `post`](references/apis/x.md#x-post)、[主页 `home`](references/apis/x.md#x-home)、[作品 `works`](references/apis/x.md#x-works)、[统计 `stats`](references/apis/x.md#x-stats) | `scripts/x.py` |
| Pinterest | [Pin `post`](references/apis/pinterest.md#pinterest-post)、[评论 `comments`](references/apis/pinterest.md#pinterest-comments)、[主页 `home`](references/apis/pinterest.md#pinterest-home)、[统计 `stats`](references/apis/pinterest.md#pinterest-stats) | `scripts/pinterest.py` |
| Threads | [帖子 `post`](references/apis/threads.md#threads-post)、[主页 `home`](references/apis/threads.md#threads-home)、[统计 `stats`](references/apis/threads.md#threads-stats) | `scripts/threads.py` |
| Trustpilot | [商家 `post`](references/apis/trustpilot.md#trustpilot-post)、[评论 `comments`](references/apis/trustpilot.md#trustpilot-comments)、[搜索 `search`](references/apis/trustpilot.md#trustpilot-search) | `scripts/trustpilot.py` |
| Naver Cafe | [搜帖 `posts`](references/apis/naver-cafe.md#naver-cafe-posts) | `scripts/naver_cafe.py` |

## 前置条件

确认平台、操作和公开目标。常规操作以 `target` 传入对应资源的链接、ID 或关键词，支持的形式以单接口文档为准。Naver Cafe 使用独立的 `country` 和 `keyword`，目前站点为 `KR`。脚本需要 Python 3.9 或更高版本和已配置的 LinkFox API Key。凭证和算力问题见[认证指引](references/onboarding.md)。

## 查询流程

1. 已有目标时，按平台选择所需操作。需要发现候选时，只在提供 `search` 或 `community` 的平台使用相应入口。
2. 评论优先使用独立 `comments` 操作。若已有详情附带评论，先判断这些数据是否够用。X 的 `post` 只带首屏回复，Threads 的 `post` 返回内联回复，两者都没有独立评论续页。Naver Cafe 的评论随帖子返回。
3. 查询评论、搜索或列表时从首屏开始。若用户需要更多页，按对应文档从保存的 JSON 读取 `cursor`、`bookmark`、`after` 或 `nextPage`，游标原样回传。核对是否仍有下一页，缺少可用游标时停止翻页。
4. 检查响应状态、目标身份、数据数量和分页。展示本次实际取得的结果，明确标出空列表、部分采集或字段缺失。第三方失败或超时后先记录错误及请求 ID，避免重复采集产生额外费用。

## 执行方式

- **直接调用接口**：请求地址、参数、响应和错误码见[接口参考](references/api.md)。
- **脚本调用（推荐）**：`python scripts/<平台>.py <操作> '<JSON 参数>' [--inline] [--no-cache]`。也可使用 `--params-file <JSON 文件>` 代替命令行 JSON。
- 在 Windows PowerShell 中可通过 UTF-8 参数文件传入 JSON，例如 `py -3 scripts/pinterest.py stats --params-file params.json`。已配置 `python` 时也可直接使用。
- **成本约束**：每次调用按返回结果结算。同一任务先复用已有结果，再根据用户需要继续采集。脚本执行实时查询，无自动重试或自动翻页。失败或空结果后若要换目标或继续翻页，先说明可能增加的算力消耗。

### 输出策略

- 业务响应和脱敏失败诊断以 JSON 保存至当前工作目录的 `linkfox/<YYYY-MM-DD>/<session>/data/`，标准输出标明 `Saved full response` 路径。`SESSION_ID` 用于归集同一任务的文件。
- 响应不超过 8 KB 时输出完整 JSON，超过 8 KB 时默认输出摘要。`--inline` 可输出完整 JSON，同时保留保存文件。用 `jq` 或 PowerShell 的 `ConvertFrom-Json` 按需读取字段。
- 保存文件使用 UTF-8。终端无法直接显示输出字符时，JSON 使用 Unicode 转义。若 `Saved full response` 后的路径带双引号，先按 JSON 字符串解码再读取文件。
- HTTP、业务或响应格式异常以非零状态退出。先看错误类型和请求 ID，再决定下一次动作。`--no-cache` 可按通用调用约定传入，本技能的实时查询已默认关闭本地缓存。

## 执行规则

### 算力消耗预估

按返回结果动态计算。详情、主页和统计通常以本次查询的主体计量，评论、作品和搜索列表通常按有效返回条目计量。字幕、Naver Cafe 附带评论及 Facebook 回复以各接口的计量说明为准。Pangolinfo `pointCost` 是供应商积点，LinkFox 端以网关计费和实际扣除为准。

**声明**：算力消耗以实际扣除为准；如因需要调整算力消耗标准，恕不另行通知。最终解释权归 LinkFox 官方所有。

用户会因算力消耗而支付费用。需要高频调用或用户对消耗量预期不足时，提醒用户，并由用户决定是否继续。

### 解决认证和算力问题

- 缺少 LinkFox API Key、HTTP `401`、`402` 或响应提示算力不足时，按[认证指引](references/onboarding.md)处理。
- 平台资源不可访问、第三方故障或供应商账号受限时，保留错误码及请求 ID，并按接口文档处理。

### 约束与建议

- **确认资源归属**。优先核对返回的原生 ID、帖子链接或账号名。评论和作品接口有时缺少父目标标识，只有在可核对时才确认具体归属。
- **保留字段语义**。原生 ID 和游标按字符串处理。`null`、缺失和明确返回的 `0` 分开呈现。平台互动总数与本页返回条数分别标注。
- **说明数据范围**。按本次实际采集范围展示帖子、评论或作品。部分回复可能未展开，字幕取决于上游可用轨道。Naver Cafe 结果若标明缓存、陈旧或部分失败，保留这些信息。

## 使用示例

### 用 Pin 链接查看商品相关帖子的详情

```bash
python scripts/pinterest.py post '{"target":"https://www.pinterest.com/pin/<Pin ID>/"}'
```

### 查询指定 YouTube 视频的首屏评论

```bash
python scripts/youtube.py comments '{"target":"https://www.youtube.com/watch?v=<视频 ID>","options":{"maxPages":1}}'
```

### 搜索韩国 Naver Cafe 的商品讨论

```bash
python scripts/naver_cafe.py posts '{"country":"KR","keyword":"로보락","page":1,"pageSize":1,"commentPages":1}'
```

## 使用反馈

当结果与用户预期不符或发现改进点时，可整理脱敏摘要。经用户授权后，按[反馈指引](references/api.md#feedback)提交。

---

更多优质、专业的跨境电商技能，请访问 [LinkFox Skill](https://skill.linkfox.com/)。
