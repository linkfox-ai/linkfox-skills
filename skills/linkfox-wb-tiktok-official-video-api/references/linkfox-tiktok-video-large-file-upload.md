# TikTok 可购物视频大文件上传

适用于大于 10 MiB、最大 500 MiB 的视频。当前源契约走初始化与顺序分片两个阶段。最后一片返回合并资源 ID，直接供预检或发布使用。

## 通用调用规范

- 只有当前连接器已暴露初始化能力和分片端点，且能处理实际请求体大小时才调用。部署未开放 `open/` 或无分片能力时，使用已有 `file_id`，或请用户在 TikTok 界面完成上传。
- 使用 `LinkFox.proxy_call`。外层 `requestMode` 固定为 `skill`，与 `toolName`、`arguments` 同级。
- 使用同一已授权达人和地区。WorkBuddy 自动处理连接认证。初始化返回的短期上传凭证仅用于本次分片，不展示、不记录完整上传地址、短期凭证或 Base64。

## 初始化

用 `tiktokVideo/developerProxy` 发送 `path: "open/202512/file/init"`、`method: "POST"`、实际 `openId` 与 `region`。业务对象序列化为 `body` 字符串：

| 字段 | 说明 |
|---|---|
| `file_name` | 实际文件名 |
| `file_type` | `video` |
| `file_size` | 文件原始字节数 |
| `total_chunk_count` | 按实际分片布局计算的片数 |
| `target_path` | 默认 `[POST]/affiliate_creator/202607/videos` |

检查代理成功、上游 HTTP 2xx 和 TikTok 业务 `code=0`。初始化返回的 `data.upload_url` 与 `data.upload_token` 均须存在。

## 上传分片

源专用端点是 `tiktokVideo/uploadLargeFileChunk`。通过已支持的连接器路由执行，逐片发送如下业务字段：

| 字段 | 说明 |
|---|---|
| `openId`、`region` | 与初始化一致 |
| `uploadUrl` | 初始化返回的官方 TikTok Shop HTTPS 地址，路径须为 `/file/202512/upload` 或兼容 `/file/v1/upload` |
| `uploadToken` | 初始化得到的短期分片票据 |
| `chunkNum` | 从 1 起，按顺序递增 |
| `chunkBase64` | 当前分片的纯 Base64 |
| `contentType` | 默认 `video/mp4`，还支持 `video/quicktime`、`video/webm` |

默认每片 10 MiB，常规 5–30 MiB。尾片不足 5 MiB 时与前一片合并。合并将超过 30 MiB 时，从前一片分出所需字节补足尾片。初始化前确定实际片数。按顺序确认中间片返回 `part_id` 或资源标识。最后一片必须返回 `resource_id` 或 `resourceId`，用其作为后续 `file_id`。无需单独 Bind，也不对上传地址执行本机直传。

失败时保留脱敏错误、请求标识和已确认片号，不自动重建任务、继续上传或重放请求。工具未公开时无需试发来验证。
