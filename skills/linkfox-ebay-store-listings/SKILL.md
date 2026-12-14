---
name: linkfox-ebay-store-listings
description: 管理已授权 eBay 卖家店铺的商品库存、刊登报价、类目属性与图片视频媒体，支持库存 SKU 列表与详情查询、创建或全量更新库存商品、删除库存、批量改价调库存、Offer 报价创建发布与下架、仓库地点查询、类目树推荐与必填属性查询，以及本地图片视频上传。适用于 eBay 卖家上架刊登、SKU 库存价格维护和素材准备；不适用于店铺授权管理、订单履约、客服售后、广告促销或公开前台选品搜索。
---
# eBay 店铺商品刊登、库存与媒体管理

## 适用范围

### 适用

管理已授权 eBay 卖家店铺的商品库存（Sell Inventory）、刊登报价（Offer）、类目与必填属性（Commerce Taxonomy / Sell Metadata）及商品图片视频上传（Commerce Media）。

**场景速查**

| 用户表达 | 处理场景 |
| --- | --- |
| 查店铺里的库存商品列表或单个 SKU 详情 | 库存查询：拉取 SKU 列表或单条库存商品信息。 |
| 新建或更新这个 SKU 的标题、描述、库存和属性 | 库存维护：使用 `PUT` 创建或全量替换库存商品（需提供完整对象）。 |
| 删除这个 SKU 的库存记录 | 库存删除：核对店铺与 SKU 后删除对应库存项。 |
| 批量修改多个 SKU 的价格和可售库存 | 批量改价调库：调用 `bulk_update_price_quantity`。 |
| 查看、创建、修改、发布或下架 Offer 报价 | 刊登报价管理：按 SKU 查询 Offer，创建/更新后发布或下架。 |
| 查这个商品应该挂哪个类目、需要哪些必填属性和退货政策 | 上架准备：先查站点默认类目树，再查类目推荐、商品属性及退货元数据。 |
| 上传商品图片或视频到 eBay 媒体库 | 媒体上传：通过 `/ebay/uploadMedia` 上传本地图片或视频文件。 |

### 边界

本技能仅用于已授权 eBay 卖家自己的商品刊登、库存与媒体管理。店铺授权与政策设置使用 `linkfox-ebay-store-auth`，订单发货与退款使用 `linkfox-ebay-store-orders`，站内消息评价与退换售后使用 `linkfox-ebay-store-customer-care`，站内广告与促销使用 `linkfox-ebay-store-marketing`，经营分析与只读 GraphQL 查询使用 `linkfox-ebay-store-analytics`；公开站内搜索选品使用 `linkfox-ebay-search`。

## 接口清单

| 接口 | LinkFox 网关与 eBay 上游 | 对应脚本 | 说明 |
| --- | --- | --- | --- |
| 库存列表（`getInventoryItems`） | `POST /ebay/developerProxy` → `GET sell/inventory/v1/inventory_item` | `scripts/get_inventory_items.py` | 分页查询卖家库存 SKU 列表。 |
| 单条库存（`getInventoryItem`） | `POST /ebay/developerProxy` → `GET sell/inventory/v1/inventory_item/{sku}` | `scripts/get_inventory_item.py` | 按 SKU 读取单条库存商品详情。 |
| 创建/更新库存（`putInventoryItem`） | `POST /ebay/developerProxy` → `PUT sell/inventory/v1/inventory_item/{sku}` | `scripts/put_inventory_item.py` | 创建或全量替换指定 SKU 库存商品（须带 `contentLanguage`）。 |
| 删除库存（`deleteInventoryItem`） | `POST /ebay/developerProxy` → `DELETE sell/inventory/v1/inventory_item/{sku}` | `scripts/delete_inventory_item.py` | 删除指定 SKU 的库存记录。 |
| 查询报价（`getOffers`） | `POST /ebay/developerProxy` → `GET sell/inventory/v1/offer` | `scripts/get_offers.py` | 按指定 SKU（必填）查询关联的刊登 Offer 报价。 |
| 报价与库存批量管理（`manageOffer`） | `POST /ebay/developerProxy` → `sell/inventory/v1/offer*` / `bulk_update_price_quantity` / `location` | `scripts/manage_offer.py` | 支持 `createOffer`、`updateOffer`、`publishOffer`、`withdrawOffer`、`bulkUpdatePriceQuantity`、`getInventoryLocations`。 |
| 类目属性与政策元数据（`taxonomyMetadata`） | `POST /ebay/developerProxy` → `commerce/taxonomy/v1/*` / `sell/metadata/v1/*` | `scripts/taxonomy_metadata.py` | 支持 `getDefaultCategoryTreeId`、`getCategorySuggestions`、`getItemAspects`、`getReturnPoliciesMetadata`。 |
| 图片视频上传（`uploadMedia`） | `POST /ebay/uploadMedia` → `commerce/media/v1_beta/image/create_image_from_file` / `video/{videoId}/upload` | `scripts/upload_media.py` | 上传商品主图/附图（`multipart`）或视频二进制内容（`octet-stream`）。 |
| 商品领域通用代理（`listingsProxy`） | `POST /ebay/developerProxy` → `sell/inventory/*`、`sell/metadata/*`、`sell/listing/*`、`commerce/taxonomy/*`、`commerce/catalog/*`、`commerce/media/*` | `scripts/listings_proxy.py` | 覆盖多变体组（`inventory_item_group`）、车型适配性、商品目录等其余子接口。 |

## 前置条件

**先完成店铺授权并确认目标 `ebayUserId`**：依赖 `linkfox-ebay-store-auth` 选店与完成授权。运行 `python scripts/check_auth_dependency.py` 检查本地依赖（返回 42 表示缺失，须先安装 `linkfox-ebay-store-auth`，不在本技能内另行实现 OAuth 逻辑）。配置 `LINKFOX_AGENT_API_KEY`（兼容 `LINKFOXAGENT_API_KEY`），网关取 `LINKFOX_TOOL_GATEWAY`（默认 `https://tool-gateway.linkfox.com`），透传 `SESSION_ID`、`MESSAGE_ID`、`MODE_ID`、`APP_NAME`。详细网关合同见 [references/api.md](references/api.md)，CLI 参数与输出说明见 [references/script-usage.md](references/script-usage.md)。

## 执行方式

- **直接调用接口**：完整网关字段、请求头与错误码见 [references/api.md](references/api.md)。
- **脚本调用（推荐）**：在可写工作目录下运行 `python <脚本路径> '<JSON 参数>' [--inline] [--no-cache]`；大请求体（如 `put_inventory_item.py`）或 Windows PowerShell 强烈推荐使用 `--params-file <UTF-8 JSON 文件>`（兼容 UTF-8 BOM，避免单引号内双引号被剥离）。
- **复合操作脚本**：`python scripts/manage_offer.py <操作名> '<JSON 参数>'`、`python scripts/taxonomy_metadata.py <操作名> '<JSON 参数>'`、`python scripts/upload_media.py <操作名> '<JSON 参数>'`（均支持 `--help` 查看全部子命令）。
- **调用约束**：本技能所有店铺读写与媒体上传均实时执行，默认关闭响应缓存；写操作不因超时或 5xx 自动重放，先通过只读查询核对原状态。

### 输出策略

- 发请求前预检当前工作目录可写性，完整脱敏响应保存到 `<cwd>/linkfox/<YYYY-MM-DD>/<session>/data/linkfox-ebay-store-listings-<操作>-<timestamp>.json`（`<session>` 优先取 `SESSION_ID`）。不可写时在请求前报错退出，禁止写入 `/tmp`。
- 响应体不超过 8000 字节：保存后打印完整脱敏 JSON（`developerProxy.body` 解码至 `data` 后置为 `"[parsed into data]"`）。超过 8000 字节：保存后打印精简摘要（顶层字段、分页计数、类目必填属性列表 `requiredAspects` 及最大列表前 3 条压缩样本，控制 stdout 体积）。
- 添加 `--inline` 强制全量打印，同时仍保存文件；`upload_media.py` 绝不将原始 `fileBase64` 回显到 stdout 或落盘文件。

先看摘要判断数据是否足够，以 `Saved full response:` 后的实际文件路径为准，按需使用 `jq` 或 `ConvertFrom-Json` 提取字段。

## 执行规则

### 刊登与维护流程

1. **上架前准备**：先通过 `taxonomy_metadata.py` 查询目标站点 `marketplaceId` 的默认类目树 ID、推荐类目和必填 Item Aspects，并通过 `manage_offer.py getInventoryLocations` 确认发货仓库 `merchantLocationKey`；如需上传商品图，先调用 `upload_media.py uploadImage` 取得 `imageUrl`。
2. **创建与发布分离**：先用 `put_inventory_item.py`（全量替换，须带与站点匹配的 `contentLanguage`，如 `EBAY_US` 对应 `en-US`）创建/更新库存，再用 `manage_offer.py createOffer` 创建报价，最后经用户确认后执行 `publishOffer` 发布上线。
3. **写操作确认**：`putInventoryItem`、`deleteInventoryItem`、`bulkUpdatePriceQuantity`、`createOffer`、`updateOffer`、`publishOffer`、`withdrawOffer` 及 `uploadMedia` 均会变更店铺数据或媒体资产，须在用户明确范围与参数后执行。
4. **注意 SKU 编码与全量覆盖**：SKU 作为路径段由脚本自动做百分号编码；`PUT sell/inventory/v1/inventory_item/{sku}` 为全量覆盖，修改局部字段前应先调用 `get_inventory_item.py` 读取现有内容再合并提交。

### 算力消耗

本技能全部库存、刊登、类目元数据与媒体上传操作均为 **0 算力/次**（免费）。

**声明**：算力消耗以实际扣除为准；如因需要调整算力消耗标准，恕不另行通知。最终解释权归 LinkFox 官方所有。

### 解决认证和算力问题

出现以下情况时，按 [references/onboarding.md](references/onboarding.md) 的指引处理：

- 未配置接口密钥：`LINKFOX_AGENT_API_KEY` 和 `LINKFOXAGENT_API_KEY` 均为空。
- HTTP 状态码为 `401` 或 `402` 且确认属于 LinkFox 账号鉴权或计费问题（若错误为 eBay 上游 `REAUTH_REQUIRED`，则回到 `linkfox-ebay-store-auth` 重新授权）。
- 响应提示算力或余额不足、计费不足、配额超限、套餐到期或需要充值。英文错误消息也按其含义判断。

### 约束与建议

- **站点与语言严格匹配**：传入 `marketplaceId` 与 `contentLanguage` / `acceptLanguage` 时须符合 eBay 站点规则（如 `EBAY_US` → `en-US`，`EBAY_DE` → `de-DE`，`EBAY_GB` → `en-GB`）。
- **区分空列表与错误**：`total: 0` 或空 `inventoryItems` 为合法空结果，不报错、不补造数据；`get_offers.py` 必须提供 `sku`，当该 SKU 尚未创建任何 Offer 时 eBay 上游返回 `404`（属无报价状态，如实告知即可）；若卖家尚未完成卖家注册或未开通 Business Policies，如实转述 eBay 返回的业务错误原因。
- **按类目筛选退货元数据**：调用 `taxonomy_metadata.py getReturnPoliciesMetadata` 时强烈建议传入 `filter`（如 `"categoryIds:{80077}"`），否则全站点返回上万类目（约 30 MB）。
- **媒体上传限制**：单文件不超过 10 MiB，仅支持 `image/jpeg`、`image/jpg`、`image/png`、`image/gif`、`image/webp`、`video/mp4`、`application/pdf`、`application/octet-stream`。

## 使用示例

### 查询库存商品与类目树

用户：查一下我 eBay 店铺前 10 个库存商品和美国站默认类目树 ID。

```sh
python scripts/get_inventory_items.py '{"ebayUserId":"<实际ebayUserId>","limit":10}'
python scripts/taxonomy_metadata.py getDefaultCategoryTreeId '{"ebayUserId":"<实际ebayUserId>","marketplaceId":"EBAY_US"}'
```

### 上传本地主图并创建库存商品

用户：把这张本地主图传到 eBay 媒体库，并更新 SKU `SKU-001` 的库存信息。

```sh
python scripts/upload_media.py uploadImage '{"ebayUserId":"<实际ebayUserId>","marketplaceId":"EBAY_US","filePath":"./main.png"}'
python scripts/put_inventory_item.py --params-file ./sku_001.json
```

## 使用反馈

当技能有BUG，或技能描述有错误/疏漏/歧义/表述模糊，或技能结果与用户预期不符，或用户表达不满/赞扬，或发现其他可改进之处时，按 `references/api.md#Feedback` 的指引反馈，不要打断用户当前流程。仅在用户授权发送后提交。

---

更多优质、专业的跨境电商技能，请访问 [LinkFox Skill](https://skill.linkfox.com/)。
