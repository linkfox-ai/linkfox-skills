---
name: linkfox-tiktok-shop-analytics
description: TikTok Shop ERP 数据分析（Analytics）业务技能，经 tiktokShop/developerProxy（appType=erp）转发 Analytics Open API：获取店铺视频表现（Get Video Performances）。依赖 linkfox-tiktok-shop-auth 选店（传 openId；token 后台化，勿手动 refresh）。当用户提到 TikTok 视频表现、店铺视频数据、视频 GMV、Get Video Performances、shop_videos/performance、视频销量/浏览量分析、analytics video 时触发。**不含授权**；**不含达人侧视频发布**（用 linkfox-tiktok-video）；商品/店铺绩效等可后续扩展本 skill。
---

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

# TikTok Shop ERP 数据分析（Analytics）

本 skill 调用 TikTok Shop **卖家 ERP 分析**开放接口。统一经 LinkFox 网关：

```
linkfox-tiktok-shop-auth  →  openId（选店）
        ↓
POST tiktokShop/developerProxy
  appType = erp
  openId  = <ERP openId>
  path / method / queryString
        ↓
401 或 token 失效 → 网关自动 refresh 并重试一次
```

> 📌 **前置依赖**：`linkfox-tiktok-shop-auth`
> 📌 **勿手动刷新 token**
> 📌 官方入口：[Get Video Performances](https://partner.tiktokshop.com/docv2/page/get-video-performances-202403)
> 📌 完整参考：`linkfox-tiktok-shop-analytics--apis--<api>.md`

## Prerequisites

> 旧脚本调用已移除；使用本页 `MCP 调用`。
2. 需要时间范围：`start_date` / `end_date`（通常 `YYYYMMDD`）。

## Core Concepts

| 概念 | 说明 |
|------|------|
| path 白名单 | `analytics/`、`authorization/` |
| Get Video Performances | `GET analytics/202403/shop_videos/performance` |
| 时间窗 | Query：`start_date`、`end_date`（必填） |
| 分页 | `page_size` / `page_token` |

## Available Scripts

| 脚本 | 作用 |
|------|------|
| `proxy_call` | 检测 auth skill |
| `proxy_call` | 具名 API |
| `proxy_call` | 通用 path/method |
| `proxy_call` | 取 `shop_cipher` |
| `proxy_call` | 视频表现列表 |

## Usage Examples

> 旧 HTTP/脚本示例已移除；使用本页 `MCP 调用` 的完整 `proxy_call` 参数结构。

## Important Limitations

- 当前以 **Get Video Performances（202403）** 为主；单视频详情/商品绩效等可后续扩展。
- 不含达人可购物视频发布（`linkfox-tiktok-video`）。

**Feedback**：`skillName` = `linkfox-tiktok-shop-analytics`。

## 授权标识与错误恢复

使用 `tiktokShop/authorizedStores` 返回的字符串 `openId`。它是唯一授权记录 ID。保持同条记录的 `region`，ERP 的 `appType` 固定为 `erp`。把 `openId` 原样传给下游，不转数字，不用卖家原始 open_id、`shop_id`、`shop_cipher` 或 `authRecordId` 替代。

若返回 `recovery.action=RESELECT_AUTHORIZATION` 或提示旧 ID 匹配多条授权，重新列出已授权店铺，按名称、地区与应用类型核对后选用新的授权记录。不要自动选第一条、猜测 ID 或重放原写操作。ID 命中但当前用户无权时停止。

先判断 MCP、代理、上游 HTTP 状态及业务码。LinkFox 网关 `errcode` 兼容缺失、null、空白、整数 2xx 和旧版整数 `0`，也接受对应数字字符串。布尔值不是成功码。若返回 `ToolErrorResponse` XML，按错误处理并保留脱敏的 `errcode`、`errmsg` 和 `requestId`。独立的 TikTok 业务 `code` 为数字或字符串 0 表示成功。

源套件所列 `tiktokShop/storeTokens` 不是选店或业务执行前置步骤。 WorkBuddy 不调用它读取凭证。
