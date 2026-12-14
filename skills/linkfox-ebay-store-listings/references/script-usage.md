# 脚本输入、构参与本地输出

网关合同见 [api.md](api.md)。本文件说明各业务脚本的 CLI 参数、构参映射与本地解码结果，不属于网关 DTO。

## 共享脚本选项

| 选项 | 类型 | 说明 |
| --- | --- | --- |
| `skipDepCheck` | boolean（JSON 内） | 默认 `false`；仅外部编排已确认安装 `linkfox-ebay-store-auth` 时可置 `true`，不绕过店铺授权。 |
| `--params-file <path>` | CLI flag | 从 UTF-8 JSON 文件读取参数对象（支持 UTF-8 BOM），推荐用于商品属性体、Base64 上传及 Windows PowerShell 终端。 |
| `--inline` | CLI flag | 强制完整打印脱敏 JSON，同时保存文件。 |
| `--no-cache` | CLI flag | 本技能所有操作默认实时不缓存，保留该选项以统一调用习惯。 |

## 各脚本参数映射

### 1. `scripts/get_inventory_items.py`
- 必填：`ebayUserId`
- 可选：`limit`（1–100）、`offset`（>=0）
- 映射：`GET sell/inventory/v1/inventory_item`，`query.limit` / `query.offset`。

### 2. `scripts/get_inventory_item.py`
- 必填：`ebayUserId`、`sku`
- 映射：`GET sell/inventory/v1/inventory_item/{url_encoded_sku}`。

### 3. `scripts/put_inventory_item.py`
- 必填：`ebayUserId`、`sku`、`contentLanguage`（如 `en-US`、`de-DE`）、`body`（库存商品 JSON 对象，含 `availability`、`condition`、`product` 等）
- 可选：`marketplaceId`、`acceptLanguage`
- 映射：`PUT sell/inventory/v1/inventory_item/{url_encoded_sku}`。

### 4. `scripts/delete_inventory_item.py`
- 必填：`ebayUserId`、`sku`
- 映射：`DELETE sell/inventory/v1/inventory_item/{url_encoded_sku}`。

### 5. `scripts/get_offers.py`
- 必填：`ebayUserId`、`sku`（eBay 上游强制按 SKU 过滤 Offer；若该 SKU 尚无 Offer，上游返回 `404`）
- 可选：`marketplaceId`（映射 `query.marketplace_id`）、`format`（`FIXED_PRICE` / `AUCTION`）、`limit`（1–200）、`offset`（>=0）
- 映射：`GET sell/inventory/v1/offer`。

### 6. `scripts/manage_offer.py <操作名> '<JSON 参数>'`

支持 `--help` 查看所有子命令。

| 操作名 | 上游方法与路径 | 脚本参数 |
| --- | --- | --- |
| `createOffer` | `POST sell/inventory/v1/offer` | `ebayUserId`、`contentLanguage`、`body`（必填），可选 `marketplaceId` |
| `updateOffer` | `PUT sell/inventory/v1/offer/{offerId}` | `ebayUserId`、`offerId`、`contentLanguage`、`body`（必填），可选 `marketplaceId` |
| `publishOffer` | `POST sell/inventory/v1/offer/{offerId}/publish` | `ebayUserId`、`offerId`（必填） |
| `withdrawOffer` | `POST sell/inventory/v1/offer/{offerId}/withdraw` | `ebayUserId`、`offerId`（必填） |
| `bulkUpdatePriceQuantity` | `POST sell/inventory/v1/bulk_update_price_quantity` | `ebayUserId`、`body`（必填，须包含非空 `requests[]`） |
| `getInventoryLocations` | `GET sell/inventory/v1/location` | `ebayUserId`（必填），可选 `limit`（1–100）、`offset`（>=0） |

### 7. `scripts/taxonomy_metadata.py <操作名> '<JSON 参数>'`

支持 `--help` 查看所有子命令。

| 操作名 | 上游方法与路径 | 脚本参数 |
| --- | --- | --- |
| `getDefaultCategoryTreeId` | `GET commerce/taxonomy/v1/get_default_category_tree_id` | `ebayUserId`、`marketplaceId`（必填，映射 `query.marketplace_id`） |
| `getCategorySuggestions` | `GET commerce/taxonomy/v1/category_tree/{categoryTreeId}/get_category_suggestions` | `ebayUserId`、`categoryTreeId`、`q`（关键词，必填） |
| `getItemAspects` | `GET commerce/taxonomy/v1/category_tree/{categoryTreeId}/get_item_aspects_for_category` | `ebayUserId`、`categoryTreeId`、`categoryId`（必填，映射 `query.category_id`）；大结果摘要自动提炼 `requiredAspects` 列表 |
| `getReturnPoliciesMetadata` | `GET sell/metadata/v1/marketplace/{marketplaceId}/get_return_policies` | `ebayUserId`、`marketplaceId`（必填），强烈推荐传 `filter`（如 `"categoryIds:{80077}"`）避免返回全站点约 30 MB 数据 |

### 8. `scripts/upload_media.py <操作名> '<JSON 参数>'`

支持 `--help` 查看所有子命令。

| 操作名 | 目标路径与模式 | 脚本参数 |
| --- | --- | --- |
| `uploadImage` | `commerce/media/v1_beta/image/create_image_from_file`（`multipart`，`partName=image`） | `ebayUserId`（必填）、`filePath` 或 `fileBase64`+`fileName`+`contentType`，可选 `marketplaceId` |
| `uploadVideo` | `commerce/media/v1_beta/video/{videoId}/upload`（`octet-stream`） | `ebayUserId`、`videoId`（必填）、`filePath` 或 `fileBase64`+`fileName`+`contentType`，可选 `marketplaceId` |

### 9. `scripts/listings_proxy.py`
- 必填：`ebayUserId`、`method`、`path`（限定 `sell/inventory/`、`sell/metadata/`、`sell/listing/`、`commerce/taxonomy/`、`commerce/catalog/`、`commerce/media/`）
- 可选：`query`（标量值自动转为单元素数组）、`marketplaceId`、`acceptLanguage`、`contentLanguage`、`headers`、`body`

## 本地解码输出字段

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `developerProxy` / `uploadMedia` | object | 网关原始响应对象；正文解码至 `data` 后 `body` 字段替换为 `"[parsed into data]"`。 |
| `resolvedMethod` / `resolvedPath` / `resolvedQuery` | string / object | 实际发送的上游方法、路径与查询参数。 |
| `marketplaceId` | string | 传入站点参数时存在。 |
| `transportHttpStatus` | integer / null | LinkFox 外层 HTTP 状态。 |
| `contentType` / `location` / `etag` / `retryAfter` | string | 上游返回对应响应头时提取展示。 |
| `data` | object / array / null | 网关成功且正文为合法 JSON 时的解析结果；空正文（如 204）时为 `null`。 |
| `dataRaw` | string | 仅非 JSON 或二进制响应时保留原文。 |
| `success` | boolean | 本地综合成功标记；失败时进程以非零退出码退出。 |
