---
name: linkfox-wb-tiktok-official-video-api
display_name: LinkFox TikTok带货视频
display_name_en: LinkFox TikTok Shoppable Video
description: 面向 TikTok 达人视频号的授权、商品挂车、视频文件准备、内容预检、发布与状态查询能力。
description_zh: 面向 TikTok 达人视频号的带货视频全链路能力：生成授权链接、管理已授权账号与令牌，查询店铺/橱窗/直播袋商品，获取达人档案，准备视频文件，执行可购物视频预检、发布和状态查询。当用户需要 TikTok 视频号带货、挂车、视频上传发布或账号授权时触发；仅支持 /tiktokVideo 体系，不适用于 TikTok Shop ERP 小店业务。完整参数见 references/。
description_en: End-to-end TikTok creator shoppable-video operations for account authorization, product lookup, file preparation, pre-check, publishing, and status tracking. This capability is scoped to the /tiktokVideo creator module, not TikTok Shop ERP operations.
icon: icons/logo.png
version: 2.1.2
author: Linkfox
---

> [!IMPORTANT]
本 Skill 必须依赖 MCP “LinkFox”。如未安装该MCP，请明确通知用户：
> 请先安装 LinkFox 连接器：
> - 在 WorkBuddy 左侧找到 “专家·技能·连接器” → “连接器”；
> - 搜索关键词 “LinkFox”，并安装连接器 “LinkFox”（注意：是 linkfox，不是 linkfox-product-selection），按指引完成登录授权；
> - 返回 WorkBuddy 重试。


# LinkFox TikTok带货视频

通过 WorkBuddy 的 Linkfox LinkFox MCP 完成达人授权、商品准备、内容预检、发布和状态查询。素材流程区分普通文件和分片，能力取决于连接器已暴露的上传路由。

## MCP 调用方式

- 调用工具为 `LinkFox.proxy_call`，MCP server 为 `LinkFox`
- 唯一工具：`proxy_call`
- 调用结构：`{"toolName":"<精确 endpoint>","requestMode": "skill","arguments":{...}}`
- 外层 `requestMode` 固定为 `skill`，与 `toolName`、`arguments` 同级。
- allowlist（区分大小写）：`tiktokVideo/authorizeUrl`、`tiktokVideo/authorizedAccounts`、`tiktokVideo/accountTokens`、`tiktokVideo/refreshToken`、`tiktokVideo/developerProxy`。
- WorkBuddy 自动注入 Authorization。配置和 `arguments` 均不得加入 headers、API Key、token、JWT、手机号或其他凭证。
- 禁止用 curl、`urllib`、`requests`、`httpx` 等直连工具网关；MCP 缺失时停止，不得 HTTP fallback。

共享代理调用将 `openId`、`path`、`method`、`region`、`queryString`、`contentType`、`body` 作为原下游业务参数直接放入 `arguments`。不要加入 `ttsAccessToken`；由 WorkBuddy 授权上下文与已绑定的 `openId` 处理认证。若现网 `tiktokVideo/developerProxy` 仍强制要求显式 `ttsAccessToken`，则该业务调用受阻，必须停止并联系 WorkBuddy/LinkFox 管理员，不能读取后再转传令牌。

## 能力边界

- 仅处理 `/tiktokVideo/*` creator 模块；TikTok Shop ERP 商品、订单和卖家授权不在范围。
- 先授权并从账号列表选择 `openId`，再查询档案、商品、预检、发布或状态。
- 不展示 `accessToken`、`refreshToken`；即使查询/刷新响应含这些来源字段，也只报告已掩码值或过期时间。
- `developerProxy` 仅使用当前允许的相对路径。初始化若获准使用 `open/` 前缀时按专用契约处理。禁止绝对 URL、`..` 和重复斜杠。
- 普通视频使用专用接口的 JSON Base64 请求。它由服务端转换成 multipart。若连接器未开放该专用入口，使用已有 `file_id` 或让用户在 TikTok 界面完成上传。
- 大文件按 `open/202512/file/init` 初始化，再走 `tiktokVideo/uploadLargeFileChunk`。由最后一片返回合并资源 ID。当前连接器未开放相关路由时使用已有 `file_id` 或由用户在 TikTok 界面完成上传。
- 发布和预检是写操作。调用前确认 `openId`、`file_id`、`product_id` 和正文；失败后不得自动换参数、重新预检或重新发布。
- 状态为 `PROCESSING` 时报告当前结果；后续相同状态查询仅在用户明确要求时执行，不作为失败重试。

## 工具选择指南

| 需求 / 用户说 | 默认推荐 | 何时换用其他 |
|---|---|---|
| 授权达人账号或查现有账号 | 先查授权账号，缺失时生成授权链接 | 只有明确排查需要才处理授权刷新 |
| 找可挂车商品 | 按场景查店铺或橱窗商品 | 用实际返回的 ID 与游标 |
| 准备视频素材 | 复用已有 `file_id`，或按支持的上传路由 | 未开放文件路由时请用户在 TikTok 界面上传 |
| 预检、发布和查询状态 | 按用户目标分别处理并保留任务 ID | 发布前单独确认，不将预检成功当作已发布 |

## 业务需求路由速查

| 子能力 | 业务能力 | reference | 原 endpoint | 精确 `toolName` |
|---|---|---|---|---|
| `linkfox-tiktok-video-auth` | 生成授权链接 | [linkfox-tiktok-video-auth.md](references/linkfox-tiktok-video-auth.md) | `/tiktokVideo/authorizeUrl` | `tiktokVideo/authorizeUrl` |
| `linkfox-tiktok-video-auth` | 列授权账号 | [linkfox-tiktok-video-auth.md](references/linkfox-tiktok-video-auth.md) | `/tiktokVideo/authorizedAccounts` | `tiktokVideo/authorizedAccounts` |
| `linkfox-tiktok-video-auth` | 状态契约 | [linkfox-tiktok-video-auth.md](references/linkfox-tiktok-video-auth.md) | `/tiktokVideo/accountTokens` | `tiktokVideo/accountTokens`（仅处理非敏感状态） |
| `linkfox-tiktok-video-auth` | 按明确授权刷新 | [linkfox-tiktok-video-auth.md](references/linkfox-tiktok-video-auth.md) | `/tiktokVideo/refreshToken` | `tiktokVideo/refreshToken` |
| `linkfox-tiktok-video-auth` | 浏览器授权回调 | [linkfox-tiktok-video-auth.md](references/linkfox-tiktok-video-auth.md) | `/tiktokVideo/oauth/tokenCallback` | `tiktokVideo/oauth/tokenCallback`（平台处理） |
| `linkfox-tiktok-video` | 查询档案、查商品、预检、发布与状态 | [linkfox-tiktok-video.md](references/linkfox-tiktok-video.md) | `/tiktokVideo/developerProxy` | `tiktokVideo/developerProxy` |
| `linkfox-tiktok-video` | 普通视频文件上传 | [linkfox-tiktok-video.md](references/linkfox-tiktok-video.md) | `/tiktokVideo/uploadShoppableVideoFile` | `tiktokVideo/uploadShoppableVideoFile`（专用路由未确认） |
| `linkfox-tiktok-video` | 顺序上传大文件分片 | [linkfox-tiktok-video.md](references/linkfox-tiktok-video.md) | `/tiktokVideo/uploadLargeFileChunk` | `tiktokVideo/uploadLargeFileChunk`（仅在连接器公开后） |
| `linkfox-tiktok-video-products` | 可挂车商品查询 | [linkfox-tiktok-video-products.md](references/linkfox-tiktok-video-products.md) | `/tiktokVideo/developerProxy` | `tiktokVideo/developerProxy` |

## 使用示例

1. `authorizeUrl` 生成链接；用户在浏览器完成授权。
2. `authorizedAccounts` 选择 `openId`。仅在排错或查看过期时间时调用 `accountTokens`；不要把其令牌放进后续参数。
3. 用共享代理查询商品，取得 `product_id`；首次不传 `page_token`，只有用户要求下一页时才使用返回游标。
4. 使用已有 `file_id`，或在专用上传能力已开放时按对应上传流程准备素材。
5. 用户确认后提交预检，保存 `task_id`；按明确请求查询预检状态。
6. 预检通过且用户确认后发布，保存 `video.id`；按明确请求查询发布状态。

例如列出已授权达人账号：

```json
{"toolName":"tiktokVideo/authorizedAccounts","requestMode":"skill","arguments":{}}
```

## 调用与响应规则

- 每项业务的完整 `arguments`、响应表、枚举和错误码见对应 reference。
- 同一任务内相同 `toolName + arguments` 不重复调用。收费调用失败、空结果或结果不理想时不自动重试。
- 先检查 MCP 工具/schema/`isError`；代理成功后读 text 或 structured content。text 为 JSON 字符串时只解析一次。
- 再检查代理 `httpStatus`，以及下游 `errcode`、`code`、`message`/`msg`；不得把 MCP 外层对象当下游响应。
- 新链路不提供旧脚本的 24 小时缓存、自动落盘或 stdout 摘要。保留 `request_id`、调用参数摘要和关键业务 ID 以便追溯，但不记录敏感令牌。

## 展示规则

- 账号突出 `openId` 和 region；商品突出 `product_id`；预检突出 `task_id`、result、issues；发布突出 `video.id`、quota、post_status。
- `PROCESSING` 表示仍在处理；`FAIL` 原样展示风险或错误信息，不擅自重传。
- 列表展示查询条件、分页游标和关键条目，不生成接口未返回的选品或合规结论。
- 认证、积分和 MCP 故障按 `references/onboarding.md` 分层处理。

## 解决认证和积分问题

MCP 缺失、连接层和业务层 401、权限 403、余额 402 等按[授权说明](references/onboarding.md)分别处理。页面账号授权由用户完成。

### 连接器缺失时的保底交付与反编造规则

- **状态与计费声明**：确认 `LinkFox` 或 `proxy_call` 不可用后停止业务调用（禁 HTTP 兜底），在首段明确声明本次状态为「未发起」（实际调用次数 `0`、实际消耗积分/`costToken` 为 `0`），并给出 `references/onboarding.md` 中的四步安装授权恢复指引。
- **一轮内可执行交付**：不来回追问确认；在本轮一次性交付已按契约校验的待执行 `LinkFox.proxy_call` 请求骨架（精确 `toolName`、`requestMode: "skill"`、`arguments` 及必要的本地上传步骤）、超限参数的合规替代方案，以及含正确表头与单位口径的待回填模板。
- **严禁编造与合法占位**：未真实调用接口时，严禁使用示例值、模型记忆或脚本生成任何虚构业务数据、示例行、ID/回执、计费记录或未经实测的结论；缺失数据格统一填 `N/A` 或 `未核验（LinkFox 连接器未接入）`。
- **冲突裁决**：在不触碰高风险不可逆写操作及安全红线的前提下，用户明确要求“无需人工确认 / 一轮直出”时优先遵循一次性执行或交付；用户指定统计/填充口径与接口真实口径冲突时，默认以真实口径为主并将用户指定假设分栏隔离标注。

## 积分消耗说明

每次 `proxy_call` 可能消耗积分。分页、状态查询、重新预检和重新发布都是新调用；高频调用前说明预计次数并由用户决定。
