# Pango 社媒公开数据接口说明

<a id="common-rules"></a>

## 通用调用规范

调用 LinkFox HTTP 接口时，在请求头中携带 `REQUEST_MODE: skill`。

## 公共规则

### 调用规范

- `LINKFOX_TOOL_GATEWAY` 用于指定 LinkFox 网关，默认 `https://tool-gateway.linkfox.com`。已验收的测试网关为 `https://test-sz-tool-gateway.linkfox.com`，使用对应环境的 LinkFox Key。
- HTTP 方法为 `POST`，请求体为 JSON object。普通操作超时 150 秒，Naver Cafe 搜帖为 305 秒。
- **请求头**（直接调用或编写批量脚本时，必须完整携带以下全部请求头；对应环境变量未设置时传空字符串 `""`）
  - `REQUEST_MODE: skill`
  - `Content-Type: application/json`
  - `User-Agent: LinkFox-Skill/2.0`
  - `Authorization: <api_key>`（`<api_key>` 从环境变量 `LINKFOX_AGENT_API_KEY` 或 `LINKFOXAGENT_API_KEY` 读取，未配置则按 `SKILL.md` 的 **## 解决认证和算力问题** 处理）
  - `SESSION_ID: <env SESSION_ID>`（从环境变量 `SESSION_ID` 透传，未设置传 `""`）
  - `MESSAGE_ID: <env MESSAGE_ID>`（从环境变量 `MESSAGE_ID` 透传，未设置传 `""`）
  - `MODE_ID: <env MODE_ID>`（从环境变量 `MODE_ID` 透传，未设置传 `""`）
  - `APP_NAME: <env APP_NAME>`（从环境变量 `APP_NAME` 透传，未设置传 `""`）
- [认证指引](onboarding.md)中的 `check-account` 使用同一网关的 `GET /account/currentByAPI`，用于验证当前凭证。业务脚本由 LinkFox 后端调用 Pangolinfo。
- 所有操作均为读取公开数据，用于电商或商品相关分析。上游平台字段和覆盖受源站可见性影响。
- 各操作的链接、字符串 ID、账号和关键词要求见参数表。只提交该操作列出的 `options`，游标按原类型和原值传递，同一条件下才能续页。Naver Cafe 有独立 JSON 参数。
- 请求和响应中的平台 ID 按原类型处理。需要传入对象 ID 时按字符串保留精度。服务端返回的 `null` 表示来源未提供或无法确认。
- 测试巡检覆盖 47 条 LinkFox 路由，首次失败的 7 条复测后均返回业务结果。2026 年 11 月 20 日生产验收中，10 个平台的 47 个接口均返回 HTTP 和业务状态 `200`，响应结构检查通过。Naver Cafe 生产冒烟首次遇到上游排队超时，账单无对应扣费，重试成功。
- Facebook 评论归属在测试时未核实。生产验收选取一个视频，独立评论接口返回的两条评论 ID 均与该视频详情附带的评论 ID 一致。该结论限于此次样本。查询其他视频时，按返回的帖子链接核对归属，或将评论 ID 与目标视频详情交叉比对。

合同来源为 [Pangolinfo 社媒 API 文档](https://docs.pangolinfo.com/internal/social-api) 和 LinkFox 的 Pangolinfo 服务契约。下方 `POST /pangolinfo/social/...` 是 Skill 调用的网关路由。

<a id="response-codes"></a>

### 响应码基本规则

- 脚本在 HTTP 为 2xx、`errcode` 缺省或为 2xx、业务 `code` 为 `200` 时继续检查响应体。`data` 必须是对象或 `null`，`pointCost` 必须是有限的非负数字。第三方错误或缺少必要字段时，脚本保存诊断，退出码为 `2`。
- 合法空结果、来源可选字段缺失及 `null` 按响应口径展示。确认 `hasMore` 或对应游标后再继续，脚本每次只调用所选操作。
- 认证或用量错误 `401` / `402` 按[认证和算力指引](onboarding.md)处理。`400` 或 `4010` 时核对操作的必填参数与取值。
- `404` 可能是入口未发布或第三方资源不可用。结合 HTTP 状态、`errmsg`、`X-Request-Id` 和来源链接核对，尤其是 HTTP 200 外层里的业务 `404`。
- `429`、`502`、`503`、`504` 时记录接口、脱敏入参、状态和可用请求 ID。`5301`、`5303`、`5304` 可能对应社媒服务配置、供应商业务错误或无效响应。脚本不自动重试或切换目标。

<a id="response-envelope"></a>

### 公共响应结构

| 字段 | 类型 | 说明 |
|------|------|------|
| `code` | integer | LinkFox 服务业务码，成功 `200`。 |
| `errcode` | integer / string | LinkFox 网关业务码，测试成功 `200`，有错误时读 `errmsg`。 |
| `msg` / `errmsg` | string | 业务消息。失败时保留服务返回的诊断。 |
| `data` | object / null | 原始业务字段，结构见操作参考。 |
| `meta.requestId` | string | 上游请求标识，存在时用于供应商排查。 |
| `meta.durationMs` | integer | 上游采集耗时，单位毫秒。 |
| `costTime` | integer | LinkFox 后端处理耗时，单位毫秒。 |
| `pointCost` | number | 本次 Pango 供应商积点。 |
| `billing.unitPrice` | number | Pango 每个有效结果的积点标准，常见为 `0.8`，并非人民币单价。 |
| `billing.billedCount` | integer | 本次计量的有效主体记录数。 |
| `billing.pointCost` | number | Pango 计费合计。 |
| `billing.ruleVersion` | string | 供应商计量规则版本。 |
| `billing.counts` | object | 供应商的主体、一级评论、回复和附带项计量明细。 |
| `billing.counts.primaryCount` | integer | 计量的主体数量。 |
| `billing.counts.rootCommentCount` | integer | 独立评论调用的一级评论计量。 |
| `billing.counts.replyCount` | integer | 回复计量。 |
| `billing.counts.includedWorkCount` | integer | 随其他主体返回的作品数量。 |
| `billing.counts.includedRootCommentCount` | integer | 随其他主体返回的一级评论数量。 |
| `billing.counts.includedReplyCount` | integer | 随其他主体返回的回复数量。 |
| `X-Request-Id` | HTTP 响应头 | 网关请求标识，部分响应才返回。 |
| `X-Cost-Token` / `X-Cost-Credit` | HTTP 响应头 | 网关报告的成本 Token 及计算出的应扣算力。实际扣费以 LinkFox 账单为准。 |

`meta` 和 `billing` 的外层对象随供应商响应提供。Naver Cafe 的采集状态主要在 `data.meta`。

### 算力与输出

- 每次调用按操作实际数据量动态计费。Pangolinfo 公开规则通常为每条有效结果 `0.8` 积点。详情附带字段、独立评论和回复、列表与翻页的计量规则不同。空结果及失败通常为零点，实际仍以计费回执为准。
- 测试环境以 `0.014 元/积点` 换算供应商成本，在已测账户和路由观察到网关倍率 `1.5`。例如 Pango 本次消耗 `0.8` 点时网关报告 `3360` Token，测试实际扣 `2` 积分。
- 生产验收的 47 次成功调用合计消耗 `250.4` Pango 积点，网关报告 `1,051,680` Token 和应扣 `545` 点，团队账单实扣 `545` 点。这些数值对应本次验收样本，后续调用的应扣和实扣分别以网关回执和账单为准。
- 从已保存的 JSON 读取顶层 `data` 及其他业务字段。脚本在保存时加入 `httpStatus`、`requestId`，存在响应头时将 `X-Cost-Token` 和 `X-Cost-Credit` 投影到顶层 `costToken` 和 `costCredit`。这些字段是脚本整理的传输信息。
- 平台脚本接受一个操作和 JSON 对象，也可用 `--params-file` 代替内联 JSON。大响应按[入口执行方式](../SKILL.md#输出策略)读取已保存的文件。`--inline` 同时输出和保存完整响应，`--no-cache` 兼容通用参数，本技能默认执行实时查询。

## 接口清单

| 平台 | 操作 | LinkFox 路由 | 对应脚本 |
|------|------|------|------|
| TikTok | [评论](apis/tiktok.md#tiktok-comments) | `/pangolinfo/social/tiktok/comments` | `tiktok.py comments` |
| TikTok | [主页资料](apis/tiktok.md#tiktok-home) | `/pangolinfo/social/tiktok/home` | `tiktok.py home` |
| TikTok | [视频详情](apis/tiktok.md#tiktok-post) | `/pangolinfo/social/tiktok/post` | `tiktok.py post` |
| TikTok | [关键词搜索](apis/tiktok.md#tiktok-search) | `/pangolinfo/social/tiktok/search` | `tiktok.py search` |
| TikTok | [互动统计](apis/tiktok.md#tiktok-stats) | `/pangolinfo/social/tiktok/stats` | `tiktok.py stats` |
| TikTok | [字幕与逐字稿](apis/tiktok.md#tiktok-transcript) | `/pangolinfo/social/tiktok/transcript` | `tiktok.py transcript` |
| TikTok | [作品列表](apis/tiktok.md#tiktok-works) | `/pangolinfo/social/tiktok/works` | `tiktok.py works` |
| Instagram | [评论](apis/instagram.md#instagram-comments) | `/pangolinfo/social/instagram/comments` | `instagram.py comments` |
| Instagram | [主页资料](apis/instagram.md#instagram-home) | `/pangolinfo/social/instagram/home` | `instagram.py home` |
| Instagram | [帖子详情](apis/instagram.md#instagram-post) | `/pangolinfo/social/instagram/post` | `instagram.py post` |
| Instagram | [关键词搜索](apis/instagram.md#instagram-search) | `/pangolinfo/social/instagram/search` | `instagram.py search` |
| Instagram | [互动统计](apis/instagram.md#instagram-stats) | `/pangolinfo/social/instagram/stats` | `instagram.py stats` |
| Instagram | [作品列表](apis/instagram.md#instagram-works) | `/pangolinfo/social/instagram/works` | `instagram.py works` |
| YouTube | [评论](apis/youtube.md#youtube-comments) | `/pangolinfo/social/youtube/comments` | `youtube.py comments` |
| YouTube | [频道资料](apis/youtube.md#youtube-home) | `/pangolinfo/social/youtube/home` | `youtube.py home` |
| YouTube | [视频详情](apis/youtube.md#youtube-post) | `/pangolinfo/social/youtube/post` | `youtube.py post` |
| YouTube | [关键词搜索](apis/youtube.md#youtube-search) | `/pangolinfo/social/youtube/search` | `youtube.py search` |
| YouTube | [互动统计](apis/youtube.md#youtube-stats) | `/pangolinfo/social/youtube/stats` | `youtube.py stats` |
| YouTube | [字幕与逐字稿](apis/youtube.md#youtube-transcript) | `/pangolinfo/social/youtube/transcript` | `youtube.py transcript` |
| YouTube | [频道作品](apis/youtube.md#youtube-works) | `/pangolinfo/social/youtube/works` | `youtube.py works` |
| Facebook | [评论](apis/facebook.md#facebook-comments) | `/pangolinfo/social/facebook/comments` | `facebook.py comments` |
| Facebook | [主页资料](apis/facebook.md#facebook-home) | `/pangolinfo/social/facebook/home` | `facebook.py home` |
| Facebook | [帖子或视频详情](apis/facebook.md#facebook-post) | `/pangolinfo/social/facebook/post` | `facebook.py post` |
| Facebook | [视频搜索](apis/facebook.md#facebook-search) | `/pangolinfo/social/facebook/search` | `facebook.py search` |
| Facebook | [互动统计](apis/facebook.md#facebook-stats) | `/pangolinfo/social/facebook/stats` | `facebook.py stats` |
| Reddit | [评论](apis/reddit.md#reddit-comments) | `/pangolinfo/social/reddit/comments` | `reddit.py comments` |
| Reddit | [子版块帖子列表](apis/reddit.md#reddit-community) | `/pangolinfo/social/reddit/community` | `reddit.py community` |
| Reddit | [主页资料](apis/reddit.md#reddit-home) | `/pangolinfo/social/reddit/home` | `reddit.py home` |
| Reddit | [帖子详情](apis/reddit.md#reddit-post) | `/pangolinfo/social/reddit/post` | `reddit.py post` |
| Reddit | [关键词搜索](apis/reddit.md#reddit-search) | `/pangolinfo/social/reddit/search` | `reddit.py search` |
| Reddit | [互动统计](apis/reddit.md#reddit-stats) | `/pangolinfo/social/reddit/stats` | `reddit.py stats` |
| Reddit | [作品列表](apis/reddit.md#reddit-works) | `/pangolinfo/social/reddit/works` | `reddit.py works` |
| X | [主页资料](apis/x.md#x-home) | `/pangolinfo/social/x/home` | `x.py home` |
| X | [帖子详情](apis/x.md#x-post) | `/pangolinfo/social/x/post` | `x.py post` |
| X | [互动统计](apis/x.md#x-stats) | `/pangolinfo/social/x/stats` | `x.py stats` |
| X | [账号时间线](apis/x.md#x-works) | `/pangolinfo/social/x/works` | `x.py works` |
| Pinterest | [评论](apis/pinterest.md#pinterest-comments) | `/pangolinfo/social/pinterest/comments` | `pinterest.py comments` |
| Pinterest | [主页资料](apis/pinterest.md#pinterest-home) | `/pangolinfo/social/pinterest/home` | `pinterest.py home` |
| Pinterest | [Pin 详情](apis/pinterest.md#pinterest-post) | `/pangolinfo/social/pinterest/post` | `pinterest.py post` |
| Pinterest | [互动统计](apis/pinterest.md#pinterest-stats) | `/pangolinfo/social/pinterest/stats` | `pinterest.py stats` |
| Threads | [主页资料](apis/threads.md#threads-home) | `/pangolinfo/social/threads/home` | `threads.py home` |
| Threads | [帖子详情](apis/threads.md#threads-post) | `/pangolinfo/social/threads/post` | `threads.py post` |
| Threads | [互动统计](apis/threads.md#threads-stats) | `/pangolinfo/social/threads/stats` | `threads.py stats` |
| Trustpilot | [评论](apis/trustpilot.md#trustpilot-comments) | `/pangolinfo/social/trustpilot/comments` | `trustpilot.py comments` |
| Trustpilot | [商家资料与首屏评论](apis/trustpilot.md#trustpilot-post) | `/pangolinfo/social/trustpilot/post` | `trustpilot.py post` |
| Trustpilot | [搜索商家](apis/trustpilot.md#trustpilot-search) | `/pangolinfo/social/trustpilot/search` | `trustpilot.py search` |
| Naver Cafe | [关键词搜帖](apis/naver-cafe.md#naver-cafe-posts) | `/pangolinfo/social/naver-cafe/posts` | `naver_cafe.py posts` |

---

## Feedback

> 该接口与上方工具接口不同，**请勿混用两个基础地址**。

- **POST** `https://skill-api.linkfox.com/api/v1/public/feedback`
- **请求内容类型** `Content-Type: application/json`

```json
{
  "skillName": "linkfox-pango-social-media-data",
  "sentiment": "<可选项: POSITIVE / NEUTRAL / NEGATIVE>",
  "category": "<可选项: BUG / COMPLAINT / SUGGESTION / OTHER>",
  "content": "<已获准发送的脱敏反馈内容>"
}
```
