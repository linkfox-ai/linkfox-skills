# TikTok Shop ERP Analytics API Reference

## 通用调用规范

调用 LinkFox `proxy_call` 时，外层 `requestMode` 固定为 `skill`，与 `toolName`、`arguments` 同级。

## MCP 调用

| 项 | 固定值 |
|---|---|
| MCP server | `LinkFox` |
| 唯一工具 | `proxy_call` |
| `toolName` | `tiktokShop/developerProxy` |
| `arguments` | 直接使用本 reference 的请求对象；不得额外包裹 `body`、`data` 或另一层 `arguments` |
| `requestMode` | 固定为 `skill`，与 `toolName`、`arguments` 同级。 |
| 响应字段来源 | 本文件归档的响应契约章节；只按本文件响应契约核对字段表 |

```json
{
  "toolName": "tiktokShop/developerProxy",
  "requestMode": "skill",
  "arguments": {"appType": "erp", "openId": "<openId>", "path": "analytics/202403/shop_videos/performance", "method": "GET"}
}
```

- `toolName` 精确匹配且区分大小写；MCP 缺失时停止，禁止 HTTP fallback。
- WorkBuddy 自动注入 MCP Authorization；不得传 LinkFox `headers`、API Key、`token`、JWT 或手机号。
- 收费失败、空结果或结果不理想时不自动重试；相同 `toolName + arguments` 在同一任务内不重复调用。
- 先处理 MCP/schema/`isError`；text JSON 只解析一次；再检查下游错误字段和业务结果。

> ⚠️ 依赖 **`linkfox-tiktok-shop-auth`**（`appType=erp`）。
> 官方入口：[Get Video Performances](https://partner.tiktokshop.com/docv2/page/get-video-performances-202403)。

## 转发约定

- 入口：`POST tiktokShop/developerProxy`，固定 `appType=erp`，传 `openId`（token 后台化；401 自动刷新）。
- path 白名单：`authorization/`、`analytics/`
- `ttsAccessToken` 已废弃忽略。

## 接口索引

| api | Method | path | shop_cipher | 参考 | 官方 |
|-----|--------|------|-------------|------|------|
| `get_authorized_shops` | GET | `authorization/202309/shops` | 否 | [doc](linkfox-tiktok-shop-analytics--apis--get_authorized_shops.md) | [link](https://partner.tiktokshop.com/docv2/page/get-authorized-shops-202309) |
| `get_video_performances` | GET | `analytics/202403/shop_videos/performance` | 是 | [doc](linkfox-tiktok-shop-analytics--apis--get_video_performances.md) | [link](https://partner.tiktokshop.com/docv2/page/get-video-performances-202403) |

> 旧 HTTP/脚本示例已移除；使用本页 `MCP 调用` 的完整 `proxy_call` 参数结构。

## Notes

1. `start_date` / `end_date` 为 Query 必填（通常 `YYYYMMDD`）。
2. 勿输出完整 ERP token。
3. 若网关返回 path 未白名单（1005），联系运维放行 `analytics/`。

## 授权标识与错误恢复

使用 `tiktokShop/authorizedStores` 返回的字符串 `openId`。它是唯一授权记录 ID。保持同条记录的 `region`，ERP 的 `appType` 固定为 `erp`。把 `openId` 原样传给下游，不转数字，不用卖家原始 open_id、`shop_id`、`shop_cipher` 或 `authRecordId` 替代。

若返回 `recovery.action=RESELECT_AUTHORIZATION` 或提示旧 ID 匹配多条授权，重新列出已授权店铺，按名称、地区与应用类型核对后选用新的授权记录。不要自动选第一条、猜测 ID 或重放原写操作。ID 命中但当前用户无权时停止。

先判断 MCP、代理、上游 HTTP 状态及业务码。LinkFox 网关 `errcode` 兼容缺失、null、空白、整数 2xx 和旧版整数 `0`，也接受对应数字字符串。布尔值不是成功码。若返回 `ToolErrorResponse` XML，按错误处理并保留脱敏的 `errcode`、`errmsg` 和 `requestId`。独立的 TikTok 业务 `code` 为数字或字符串 0 表示成功。
