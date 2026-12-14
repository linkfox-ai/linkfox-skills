---
name: linkfox-tiktok-shop-fulfillment
description: TikTok Shop ERP 履约（Fulfillment）业务技能，经 tiktokShop/developerProxy（appType=erp）转发 Fulfillment Open API：查询订单拆单属性（Get Order Split Attributes）。依赖 linkfox-tiktok-shop-auth 选店（传 openId；token 后台化，勿手动 refresh）。当用户提到 TikTok 小店拆单、订单能否拆分、拆单属性、must_split、can_split、Get Order Split Attributes、split_attributes、订单拆包裹、TikTok Shop fulfillment split 时触发。**不含授权**（用 linkfox-tiktok-shop-auth）；**不含订单列表/详情**（用 linkfox-tiktok-shop-order）；发货/包裹后续可继续扩展本 skill。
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
  "arguments": {"appType": "erp", "openId": "<openId>", "path": "fulfillment/202309/orders/split_attributes", "method": "GET"}
}
```

- `toolName` 精确匹配且区分大小写；MCP 缺失时停止，禁止 HTTP fallback。
- WorkBuddy 自动注入 MCP Authorization；不得传 LinkFox `headers`、API Key、`token`、JWT 或手机号。
- 收费失败、空结果或结果不理想时不自动重试；相同 `toolName + arguments` 在同一任务内不重复调用。
- 先处理 MCP/schema/`isError`；text JSON 只解析一次；再检查下游错误字段和业务结果。

# TikTok Shop ERP 履约（Fulfillment）

本 skill 调用 TikTok Shop **卖家 ERP 履约**开放接口。统一经 LinkFox 网关：

```
linkfox-tiktok-shop-auth  →  openId（选店）
        ↓
POST tiktokShop/developerProxy
  appType = erp
  openId  = <ERP openId>     # 网关从库取 token；ttsAccessToken 已废弃
  path / method / queryString / body
        ↓
401 或 token 失效 → 网关自动 refresh 并重试一次
        ↓
TikTok Open API → 网关透传 httpStatus + body
```

> 📌 **前置依赖**：`linkfox-tiktok-shop-auth`（固定 ERP）。
> 📌 **勿手动刷新 token**：业务调用只需 `openId`；网关遇 401/过期会自动续签。
> 📌 **转发说明 + 索引**：`linkfox-tiktok-shop-fulfillment--api.md`
> 📌 **完整官方参数/响应**：`linkfox-tiktok-shop-fulfillment--apis--<api>.md`
> 📌 官方入口：[Get Order Split Attributes](https://partner.tiktokshop.com/docv2/page/get-order-split-attributes-202309)

## Prerequisites

> 旧脚本调用已移除；使用本页 `MCP 调用`。
2. 本 skill **不实现**授权；也**不必**在调用前手动 `/refreshToken`。
3. 查订单号请用 **`linkfox-tiktok-shop-order`**，再对本 skill 传 `order_ids`。

## Core Concepts

| 概念 | 说明 |
|------|------|
| 转发入口 | 仅 `POST tiktokShop/developerProxy`，**固定 `appType=erp`** |
| path | 相对路径，如 `fulfillment/202309/orders/split_attributes`；白名单 `fulfillment/`、`authorization/` |
| shop_cipher | 来自 `get_authorized_shops`；单店也须显式传入 |
| Get Order Split Attributes | Query `order_ids`（可数组，脚本拼逗号）+ `shop_cipher` |
| 与订单 skill 分工 | list/detail → `shop-order`；拆单属性/履约 → 本 skill |

## Available Scripts

| 脚本 | 作用 |
|------|------|
| `proxy_call` | 检测 `linkfox-tiktok-shop-auth` |
| `proxy_call` | 具名 API |
| `proxy_call` | 通用 path/method |
| `proxy_call` | 取 `shop_cipher` |
| `proxy_call` | 拆单属性（[202309](https://partner.tiktokshop.com/docv2/page/get-order-split-attributes-202309)） |

共享模块：`proxy_call`、`proxy_call`、`proxy_call`。

## 标准流程

1. **`linkfox-tiktok-shop-auth`** 选 ERP 店 → `openId`
2. （可选）**`linkfox-tiktok-shop-order`** 查到目标订单号
3. `get_authorized_shops` → `shop_cipher`（多店必传）
4. `get_order_split_attributes` 传入 `order_ids`，查看 `can_split` / `must_split` 等

## Usage Examples

> 旧 HTTP/脚本示例已移除；使用本页 `MCP 调用` 的完整 `proxy_call` 参数结构。

## Display Rules

1. 勿输出完整 accessToken。
2. 优先展示每个 `order_id` 的 `can_split` / `must_split` / `reason` / `must_split_reasons`。
3. 网关 `errcode=1005` → 需放行 `fulfillment/`、`authorization/`。

## Important Limitations

- **仅 ERP 履约域**（当前以拆单属性为主；发货/包裹后续扩展）。
- **不含**订单 list/detail（用 `linkfox-tiktok-shop-order`）。
- **不含**取消/退款（`return_refund/`）。
- **不含授权**。

## 积分消耗规则

不消耗积分（以网关实际为准）。

**Feedback**：`skillName` = `linkfox-tiktok-shop-fulfillment`。

---
*More skills: [LinkFox Skills](https://skill.linkfox.com/)*

## 授权标识与错误恢复

使用 `tiktokShop/authorizedStores` 返回的字符串 `openId`。它是唯一授权记录 ID。保持同条记录的 `region`，ERP 的 `appType` 固定为 `erp`。把 `openId` 原样传给下游，不转数字，不用卖家原始 open_id、`shop_id`、`shop_cipher` 或 `authRecordId` 替代。

若返回 `recovery.action=RESELECT_AUTHORIZATION` 或提示旧 ID 匹配多条授权，重新列出已授权店铺，按名称、地区与应用类型核对后选用新的授权记录。不要自动选第一条、猜测 ID 或重放原写操作。ID 命中但当前用户无权时停止。

先判断 MCP、代理、上游 HTTP 状态及业务码。LinkFox 网关 `errcode` 兼容缺失、null、空白、整数 2xx 和旧版整数 `0`，也接受对应数字字符串。布尔值不是成功码。若返回 `ToolErrorResponse` XML，按错误处理并保留脱敏的 `errcode`、`errmsg` 和 `requestId`。独立的 TikTok 业务 `code` 为数字或字符串 0 表示成功。

源套件所列 `tiktokShop/storeTokens` 不是选店或业务执行前置步骤。 WorkBuddy 不调用它读取凭证。
