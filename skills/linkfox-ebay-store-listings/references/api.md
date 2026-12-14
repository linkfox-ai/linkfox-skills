# eBay 店铺商品刊登、库存与媒体管理 接口说明

## 通用调用规范

调用 LinkFox HTTP 接口时，在请求头中携带 `REQUEST_MODE: skill`。

## 公共规则

### 调用规范

- **请求基础地址**：`LINKFOX_TOOL_GATEWAY` 默认 `https://tool-gateway.linkfox.com`
- **请求方式**：POST JSON，HTTP 超时 150s（外层 POST 不代表上游是写操作）
- **请求头**
  - `REQUEST_MODE: skill`
  - `Content-Type: application/json`
  - `Accept: application/json`
  - `User-Agent: LinkFox-Skill/2.0`
  - `Authorization: <api_key>`（优先读取 `LINKFOX_AGENT_API_KEY`，回退 `LINKFOXAGENT_API_KEY`）
  - 透传 `SESSION_ID`、`MESSAGE_ID`、`MODE_ID`、`APP_NAME`（缺省空串）

### 响应码基本规则

- **正常响应**：HTTP 状态码 `200`–`299`，且 `errcode` 缺失、为 `null`、为空字符串或为 `200`–`299`（整数或三位数字字符串）。
- **未正常响应**：HTTP 非 `200`–`299` 或 `errcode` 为其他非空值（`0` 和 `false` 不视为空）。XML `ToolErrorResponse` 或非 JSON 正文视为失败。
- **认证或用量错误**：LinkFox `401` / `402` 按 [onboarding.md](onboarding.md) 处理；eBay 上游 `REAUTH_REQUIRED` 回到 `linkfox-ebay-store-auth` 重新授权。

### 网关错误响应

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `errcode` | integer | 网关错误码或上游透传状态码（如 `400`/`401`/`403`/`404`/`409`/`429`/`1002`/`1003`）。 |
| `errmsg` | string | 网关或上游错误说明原文。 |
| `requestId` | string | 网关请求编号（部分错误返回）。 |

## 接口：商品库存、报价与类目元数据代理（developerProxy）

> 官方：[Sell Inventory API](https://developer.ebay.com/api-docs/sell/inventory/overview.html)、[Commerce Taxonomy API](https://developer.ebay.com/api-docs/commerce/taxonomy/overview.html)、[Sell Metadata API](https://developer.ebay.com/api-docs/sell/metadata/overview.html)

### 调用规范

- 基本规则参考 `公共规则` -> `调用规范`
- **请求地址**：`${LINKFOX_TOOL_GATEWAY}/ebay/developerProxy`

### 请求参数

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `ebayUserId` | string | 是 | 已授权 eBay 卖家用户标识，最长 255 字符。 |
| `method` | string | 是 | 上游 HTTP 方法：`GET` / `POST` / `PUT` / `PATCH` / `DELETE`。 |
| `path` | string | 是 | eBay REST 相对路径（最长 2048 字符，不含域名和查询串），本技能范围：`sell/inventory/*`、`sell/metadata/*`、`sell/listing/*`、`commerce/taxonomy/*`、`commerce/catalog/*`、`commerce/media/*`。 |
| `query` | map\<string, array\<string\>\> | 否 | 查询参数；值为字符串数组（支持重复键），单个列表上限 50 项，总长上限 8192 字符。 |
| `marketplaceId` | string | 否 | 站点头 `X-EBAY-C-MARKETPLACE-ID`（如 `EBAY_US`、`EBAY_GB`、`EBAY_DE`、`EBAY_AU` 等 25 个站点）。 |
| `acceptLanguage` | string | 否 | 响应语言 `Accept-Language`，与 `marketplaceId` 同传时须匹配该站点。 |
| `contentLanguage` | string | 否 | 写入语言 `Content-Language`（如 `PUT inventory_item/{sku}`、`POST offer` 时必填，如 `en-US`）。 |
| `headers` | map\<string, string\> | 否 | 允许附加头：`Accept`、`If-Match`、`X-EBAY-C-ENDUSERCTX`、`X-EBAY-C-MARKETPLACE-ID`、`X-EBAY-C-CURRENCY`、`Accept-Language`、`Content-Language`。 |
| `body` | string | 否 | 单个合法 JSON 字符串（最大 2 MiB；`GET` 不允许传 `body`；无体 `POST/PUT/PATCH` 可省略）。 |

常用上游路径清单：

| 业务操作 | 上游方法与路径 | 读写 |
| --- | --- | --- |
| 库存列表 | `GET sell/inventory/v1/inventory_item` | 只读 |
| 单条库存 | `GET sell/inventory/v1/inventory_item/{sku}` | 只读 |
| 创建或替换库存 | `PUT sell/inventory/v1/inventory_item/{sku}` | 写入 |
| 删除库存 | `DELETE sell/inventory/v1/inventory_item/{sku}` | 写入 |
| 批量改价调库存 | `POST sell/inventory/v1/bulk_update_price_quantity` | 写入 |
| 查询 Offer 列表 | `GET sell/inventory/v1/offer` | 只读 |
| 创建 Offer | `POST sell/inventory/v1/offer` | 写入 |
| 更新 Offer | `PUT sell/inventory/v1/offer/{offerId}` | 写入 |
| 发布 Offer | `POST sell/inventory/v1/offer/{offerId}/publish` | 写入 |
| 下架 Offer | `POST sell/inventory/v1/offer/{offerId}/withdraw` | 写入 |
| 仓库地点列表 | `GET sell/inventory/v1/location` | 只读 |
| 默认类目树 ID | `GET commerce/taxonomy/v1/get_default_category_tree_id` | 只读 |
| 类目建议 | `GET commerce/taxonomy/v1/category_tree/{categoryTreeId}/get_category_suggestions` | 只读 |
| 类目商品属性 | `GET commerce/taxonomy/v1/category_tree/{categoryTreeId}/get_item_aspects_for_category` | 只读 |
| 站点退货政策元数据 | `GET sell/metadata/v1/marketplace/{marketplaceId}/get_return_policies` | 只读 |

### 响应结构

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `contentType` | string | 上游响应 MIME 类型。 |
| `body` | string | 上游原始正文（`204 No Content` 时为空字符串）。 |
| `base64Encoded` | boolean | 正文是否为 Base64 编码。 |
| `retryAfter` | string | 上游 `Retry-After` 头（如有）。 |
| `location` | string | 上游 `Location` 头（如有）。 |
| `etag` | string | 上游 `ETag` 头（如有）。 |

### 响应码规则

- 基本规则参考 `公共规则` -> `响应码基本规则`。

#### 业务规则

- `PUT sell/inventory/v1/inventory_item/{sku}`、`DELETE sell/inventory/v1/inventory_item/{sku}` 在 eBay 成功时常返回空正文（HTTP 204 经网关返回 `errcode=200` 且 `body=""`），属业务成功。
- `GET sell/inventory/v1/offer` 在 eBay 上游强制要求 `sku` 查询参数；若该 SKU 下暂无 Offer，上游返回 HTTP `404`。
- `GET sell/metadata/v1/marketplace/{marketplaceId}/get_return_policies` 不传 `filter` 时会返回全站点 15,000+ 类目元数据（约 30 MB）；生产查询建议携带 `query.filter=["categoryIds:{<类目ID>}"]`（例如 `categoryIds:{80077}`）。
- 详细脚本 CLI 参数映射和本地解码结构见 [script-usage.md](script-usage.md)。

### curl 示例

```bash
curl -H 'REQUEST_MODE: skill' -sS -X POST "${LINKFOX_TOOL_GATEWAY:-https://tool-gateway.linkfox.com}/ebay/developerProxy" \
  -H "Authorization: ${LINKFOX_AGENT_API_KEY:-$LINKFOXAGENT_API_KEY}" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json" \
  -H "User-Agent: LinkFox-Skill/2.0" \
  -H "SESSION_ID: ${SESSION_ID:-}" \
  -H "MESSAGE_ID: ${MESSAGE_ID:-}" \
  -H "MODE_ID: ${MODE_ID:-}" \
  -H "APP_NAME: ${APP_NAME:-}" \
  -d '{"ebayUserId":"<实际ebayUserId>","method":"GET","path":"sell/inventory/v1/inventory_item","query":{"limit":["10"]}}'
```

## 接口：上传商品图片与视频媒体（uploadMedia）

> 官方：[Commerce Media API](https://developer.ebay.com/api-docs/commerce/media/overview.html)

### 调用规范

- 基本规则参考 `公共规则` -> `调用规范`
- **请求地址**：`${LINKFOX_TOOL_GATEWAY}/ebay/uploadMedia`

### 请求参数

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `ebayUserId` | string | 是 | 已授权 eBay 卖家用户标识，最长 255 字符。 |
| `path` | string | 是 | 白名单上传路径：`commerce/media/v1_beta/image/create_image_from_file` 或 `commerce/media/v1_beta/video/{videoId}/upload`。 |
| `marketplaceId` | string | 否 | 站点标识 `X-EBAY-C-MARKETPLACE-ID`。 |
| `uploadMode` | string | 否 | `multipart`（图片上传默认）或 `octet-stream`（视频上传使用）。 |
| `partName` | string | 否 | `multipart` 表单字段名，默认 `image`。 |
| `fileName` | string | 是 | 原文件名，最长 200 字符，不能含 `/`、`\`、`..` 或 `"`。 |
| `contentType` | string | 是 | MIME 类型：`image/jpeg`、`image/jpg`、`image/png`、`image/gif`、`image/webp`、`video/mp4`、`application/pdf`、`application/octet-stream`。 |
| `fileBase64` | string | 是 | 文件原始内容纯 Base64（不含 `data:` 前缀），解码后须为 1 字节–10 MiB。 |

### 响应结构

同 `developerProxy` 的 `ProxyVo`：图片上传成功时返回 `location` 与正文中的 `imageUrl`（如 `https://i.ebayimg.com/...`）。

### 响应码规则

- 基本规则参考 `公共规则` -> `响应码基本规则`。

#### 业务规则

- 上传视频前须先通过 `listings_proxy.py` 调用 `POST commerce/media/v1_beta/video` 创建视频元数据拿到 `videoId`，再调用 `uploadMedia` 以 `uploadMode="octet-stream"` 上传二进制视频文件。

### curl 示例

```bash
curl -H 'REQUEST_MODE: skill' -sS -X POST "${LINKFOX_TOOL_GATEWAY:-https://tool-gateway.linkfox.com}/ebay/uploadMedia" \
  -H "Authorization: ${LINKFOX_AGENT_API_KEY:-$LINKFOXAGENT_API_KEY}" \
  -H "Content-Type: application/json" \
  -H "Accept: application/json" \
  -H "User-Agent: LinkFox-Skill/2.0" \
  -H "SESSION_ID: ${SESSION_ID:-}" \
  -H "MESSAGE_ID: ${MESSAGE_ID:-}" \
  -H "MODE_ID: ${MODE_ID:-}" \
  -H "APP_NAME: ${APP_NAME:-}" \
  -d '{"ebayUserId":"<实际ebayUserId>","path":"commerce/media/v1_beta/image/create_image_from_file","uploadMode":"multipart","partName":"image","fileName":"main.png","contentType":"image/png","fileBase64":"<Base64内容>"}'
```

---

## Feedback

> 该接口与上方工具接口不同，**请勿混用两个基础地址**。

- **POST** `https://skill-api.linkfox.com/api/v1/public/feedback`
- **请求内容类型**：`Content-Type: application/json`

```json
{
  "skillName": "linkfox-ebay-store-listings",
  "sentiment": "<可选项: POSITIVE / NEUTRAL / NEGATIVE>",
  "category": "<可选项: BUG / COMPLAINT / SUGGESTION / OTHER>",
  "content": "<反馈内容>"
}
```
