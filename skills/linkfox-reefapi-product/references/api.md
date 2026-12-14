# Lazada 与 Temu 商品详情接口说明

## 公共规则

### 调用规范

- **请求基础地址**：`LINKFOX_TOOL_GATEWAY`，默认 `https://tool-gateway.linkfox.com`。
- **请求方式**：POST JSON，HTTP 超时 150 秒。每个请求查询一个商品。
- **请求头**（直接调用或编写批量脚本时，必须完整携带以下全部请求头；对应环境变量未设置时传空字符串 `""`）
  - `REQUEST_MODE: skill`
  - `Content-Type: application/json`
  - `User-Agent: LinkFox-Skill/2.0`
  - `Authorization: <api_key>`（`<api_key>` 从环境变量 `LINKFOX_AGENT_API_KEY` 或 `LINKFOXAGENT_API_KEY` 读取，未配置则按 `SKILL.md` 的 **## 解决认证和算力问题** 处理）
  - `SESSION_ID: <env SESSION_ID>`（从环境变量 `SESSION_ID` 透传，未设置传 `""`）
  - `MESSAGE_ID: <env MESSAGE_ID>`（从环境变量 `MESSAGE_ID` 透传，未设置传 `""`）
  - `MODE_ID: <env MODE_ID>`（从环境变量 `MODE_ID` 透传，未设置传 `""`）
  - `APP_NAME: <env APP_NAME>`（从环境变量 `APP_NAME` 透传，未设置传 `""`）
- **脚本**：使用 Python 3.10 或以上版本，传入一个 JSON 对象作为位置参数。`--inline` 强制在标准输出显示完整 JSON，同时保存结果。24 小时缓存按网关、接口、请求参数和用户隔离。`--no-cache` 跳过缓存读写，仍保存结果。`--help` 查看用法。脚本以 `Saved full response` 显示实际保存路径。
- **计费口径**。Lazada 和 Temu 各接口按实际发起的查询计量，LinkFox 算力以网关实际扣除为准。

### 响应码基本规则

- 脚本按 HTTP 2xx 和 LinkFox `errcode` 为 2xx 判断调用成功。正常网关响应使用 `errcode: 200`，并提供 `data` 对象。
- HTTP 非 2xx，或 HTTP 2xx 但网关 `errcode` 指示业务失败时，查看 `errmsg`。脚本以非零状态退出。响应可解析为 JSON 对象时，保存脱敏诊断。
- HTTP `401` 或 `402` 时，按 [认证与算力配置](onboarding.md) 核对 LinkFox API Key 或余额。上游鉴权、服务配额及来源站点问题按各接口的业务规则处理。
- HTTP 成功但响应无法解析为 JSON 对象时，脚本报错退出。脚本不会自动重试计费请求。

## 接口：Lazada 商品详情

### 调用规范

- 基本规则见 [公共规则](#公共规则)。
- **请求地址**：`POST /reefapi/lazada/product/detail`。
- **上游接口**。 `POST /lazada/v1/product`。 [ReefAPI Lazada 文档](https://reefapi.com/docs/lazada)

### 请求参数

| 字段 | 类型 | 必填 | 默认值 | 说明 |
|---|---|---|---|---|
| `url` | string | 与 `itemId` 至少提供一个 | 无 | 公开 HTTPS 商品长链接。兼容别名 `productUrl`。 |
| `itemId` | string | 与 `url` 至少提供一个 | 无 | 数字格式的商品 ID，也可填完整 HTTPS 商品长链接。请保留为字符串。 |
| `country` | string | 否 | 链接对应站点，否则为 `sg` | 支持 `sg`、`my`、`th`、`id`、`vn`、`ph`，大小写均可。有链接时须和链接站点一致。 |

#### 参数约束与接口使用限制

| 国家代码 | 域名 |
|---|---|
| `sg` | `lazada.sg` |
| `my` | `lazada.com.my` |
| `th` | `lazada.co.th` |
| `id` | `lazada.co.id` |
| `vn` | `lazada.vn` |
| `ph` | `lazada.com.ph` |

- 域名可带 `www.`。商品路径格式为 `/products/<名称>-i<商品ID>.html` 或 `/products/i<商品ID>.html`，也可带 `-s<SKU ID>` 段，例如 `/products/example-i3492111551-s123456789.html`。请先取得短链对应的商品长链接。
- 同时提供数字 `itemId` 和链接时，ID 要与链接一致。`itemId` 与 `url` 都填链接时，须提供同一个链接。

#### 脚本选项与运行约定

```bash
python scripts/lazada_product_detail.py '{"url":"https://www.lazada.com.my/products/example-i3492111551.html"}' --inline
```

需要跳过默认缓存时使用 `--no-cache`。完整响应按 `Saved full response` 给出的路径读取。

### 响应结构

| 字段 | 类型 | 说明 |
|---|---|---|
| `errcode` | integer | LinkFox 业务状态码，成功示例为 `200`。 |
| `errmsg` | string | LinkFox 状态说明，成功示例为 `ok`。 |
| `data` | object | ReefAPI 返回的数据。以实际返回的商品字段为准。 |
| `data.product` | object | 供应商提供的商品详情。 |
| `meta` | object 或 null | ReefAPI 请求元数据，来源未返回时可能缺省。 |
| `meta.charged_credits` | integer | 供应商实扣积分，可为 0，来源未返回时可能缺省。 |
| `meta.request_id` | string | 来源请求编号，按实际响应提供。 |

#### data.product 已知字段

| 字段 | 类型 | 说明 |
|---|---|---|
| `item_id` | string | 来源返回的商品 ID。 |
| `title` | string | 商品标题。 |
| `country` | string | 来源返回的国家代码。 |
| `currency` | string | 价格币种，例如 `SGD`。 |
| `price` | number | 来源显示的商品价格，按实际响应提供。 |
| `price_display` | string | 来源提供的价格显示文本。 |
| `in_stock` | boolean | 来源给出的是否有库存状态。 |
| `image` | string | 主图 URL，按来源可用性返回。 |
| `images` | array of string | 商品图集 URL。按实际数组展示。 |
| `description` | string | 来源可用的商品文字描述。 |
| `description_html` | string | 来源可用的商品 HTML 描述。 |
| `skus` | array of object | 来源可用的销售规格；可包含价格与规格图片。 |
| `skus[].sku_id` | string | 销售规格编号。 |
| `skus[].image` | string 或 null | 单个销售规格的图片 URL。 |

### 响应码规则

#### 基础规则

按 [响应码基本规则](#响应码基本规则) 判断 HTTP 状态和网关业务状态。

#### 业务规则

- `400` 时核对站点域名、商品长链接及字段是否一致。`404` 表示在指定站点未找到商品。
- `429` 表示来源限流，先等候或说明情况。`502`、`503`、`504` 等来源异常按 `errmsg` 识别阻断、服务配额或超时问题。
- 返回商品但未取得部分图片时，按实际字段展示。缺少独立主图且图集有内容时，可使用第一张作展示图并标明来源。

### curl 示例

```bash
curl --request POST "${LINKFOX_TOOL_GATEWAY:-https://tool-gateway.linkfox.com}/reefapi/lazada/product/detail" \
  --header "Authorization: ${LINKFOX_AGENT_API_KEY:-${LINKFOXAGENT_API_KEY}}" \
  --header 'Content-Type: application/json' \
  --header 'User-Agent: LinkFox-Skill/2.0' \
  --header "REQUEST_MODE: skill" \
  --header "SESSION_ID: ${SESSION_ID:-}" \
  --header "MESSAGE_ID: ${MESSAGE_ID:-}" \
  --header "MODE_ID: ${MODE_ID:-}" \
  --header "APP_NAME: ${APP_NAME:-}" \
  --data '{"url":"https://www.lazada.com.my/products/example-i3492111551.html"}'
```

### 响应示例

以下为缩减的成功响应结构示例，图片使用占位 URL。

```json
{
  "errcode": 200,
  "errmsg": "ok",
  "data": {
    "product": {
      "item_id": "3492111551",
      "title": "示例商品",
      "country": "my",
      "currency": "MYR",
      "price": 35.52,
      "image": "https://cdn.example.test/lazada-main.jpg",
      "images": ["https://cdn.example.test/lazada-main.jpg", "https://cdn.example.test/lazada-02.jpg"],
      "skus": [{"image": "https://cdn.example.test/lazada-sku.jpg"}]
    }
  },
  "meta": {"request_id": "example-lazada"}
}
```

## 接口：Temu 商品详情

### 调用规范

- 基本规则见 [公共规则](#公共规则)。
- **请求地址**：`POST /reefapi/temu/product/detail`。
- **上游接口**。 `POST /temu/v1/product/detail`。 [ReefAPI Temu 文档](https://reefapi.com/docs/temu)

### 请求参数

| 字段 | 类型 | 必填 | 默认值 | 说明 |
|---|---|---|---|---|
| `url` | string | 与 `goodsId` 至少提供一个 | 无 | 公开 HTTPS 商品长链接。兼容别名 `productUrl`。 |
| `goodsId` | string | 与 `url` 至少提供一个 | 无 | 数字格式的商品 ID。兼容别名 `goods_id`。请保留为字符串。 |
| `market` | string | 否 | 优先从链接路径推断，无法推断时为 `us` | 显式传入受支持的市场会优先于链接推断。大小写均可。 |

#### 参数约束与接口使用限制

- 商品长链接的域名为 `temu.com` 或 `m.temu.com`，可带 `www.`。链接末段含 `-g-<商品ID>.html`，或查询参数含 `goods_id=<商品ID>`。链接中各处 ID，以及另传的 `goodsId`，须一致。请先取得短链对应的商品长链接。
- 网关接受的站点代码为 `us`、`uk`、`de`、`tr`、`fr`、`es`、`it`、`ca`、`au`、`mx`、`nl`、`pl`、`be`、`at`、`pt`、`se`、`ch`、`dk`、`no`、`fi`、`ie`、`cz`、`gr`、`ro`、`hu`、`il`、`za`、`sa`、`ae`、`nz`、`br`、`ph`、`my`、`th`、`sg`、`jp`、`kr`、`cl`。完整度取决于该次来源响应。

#### 脚本选项与运行约定

```bash
python scripts/temu_product_detail.py '{"goodsId":"601099632276331","market":"ph"}' --inline
```

需要跳过默认缓存时使用 `--no-cache`。完整响应按 `Saved full response` 给出的路径读取。

### 响应结构

| 字段 | 类型 | 说明 |
|---|---|---|
| `errcode` | integer | LinkFox 业务状态码，成功示例为 `200`。 |
| `errmsg` | string | LinkFox 状态说明，成功示例为 `ok`。 |
| `data` | object | ReefAPI 返回的数据。以实际返回的商品字段为准。 |
| `data.product` | object | 供应商提供的商品详情，可能是完整或部分数据。 |
| `meta` | object 或 null | ReefAPI 请求元数据，来源未返回时可能缺省。 |
| `meta.charged_credits` | integer | 供应商实扣积分，可为 0，来源未返回时可能缺省。 |
| `meta.request_id` | string | 来源请求编号，按实际响应提供。 |

#### data.product 已知字段

| 字段 | 类型 | 说明 |
|---|---|---|
| `goods_id` | string | 来源返回的商品 ID。 |
| `title` | string | 可用的商品标题。 |
| `market` | string | 来源返回的站点代码。 |
| `currency` | string | 来源返回的价格币种，例如 `USD`。 |
| `price` | number 或 null | 来源展示的主价格。部分详情按来源实际取值。 |
| `max_price` | number 或 null | 来源提供的最高展示价，可能缺省。 |
| `price_display` | string | 来源提供的主价格显示文本，可能缺省。 |
| `detail_level` | string | 来源标记，例如 `full`（完整详情）、`partial`（部分详情）。 |
| `partial_reason` | string | 来源提供的部分详情原因，可能缺省。 |
| `sold_out` | boolean | 来源提供的售罄标记，可能缺省。 |
| `images` | array of string | 商品图集 URL。空数组表示这次响应无图片。 |
| `skus` | array of object | 来源可用的销售规格；可包含价格与规格图片。 |
| `skus[].sku_id` | string | 销售规格编号。 |
| `skus[].price` | number 或 null | 来源可用的销售规格价格。 |
| `skus[].image` | string 或 null | 单个销售规格的图片 URL。 |

### 响应码规则

#### 基础规则

按 [响应码基本规则](#响应码基本规则) 判断 HTTP 状态和网关业务状态。

#### 业务规则

- `400` 时核对商品 ID、链接和站点代码。`404` 表示在指定站点未找到商品。`429`、`502`、`503`、`504` 等根据 `errmsg` 核对来源限流、阻断、服务不可用或超时。上游限流或服务配额不足也可能由 HTTP 200 携带相应业务码。
- `detail_level=partial` 且网关业务状态成功时，仍可使用这次返回的图片和字段。图集可能有多张图片。保存全部可用链接，展示 `partial_reason`（如有），按返回情况说明其他字段是否可用。
- 来源返回 `sold_out: true`、`images: []` 或缺少 SKU 等字段时，按实际状态展示。再次查询前由用户决定。

### curl 示例

```bash
curl --request POST "${LINKFOX_TOOL_GATEWAY:-https://tool-gateway.linkfox.com}/reefapi/temu/product/detail" \
  --header "Authorization: ${LINKFOX_AGENT_API_KEY:-${LINKFOXAGENT_API_KEY}}" \
  --header 'Content-Type: application/json' \
  --header 'User-Agent: LinkFox-Skill/2.0' \
  --header "REQUEST_MODE: skill" \
  --header "SESSION_ID: ${SESSION_ID:-}" \
  --header "MESSAGE_ID: ${MESSAGE_ID:-}" \
  --header "MODE_ID: ${MODE_ID:-}" \
  --header "APP_NAME: ${APP_NAME:-}" \
  --data '{"goodsId":"601099632276331","market":"ph"}'
```

### 响应示例

以下为缩减的部分详情结构示例，图片使用占位 URL。完整详情还可能包含 `skus` 等字段。

```json
{
  "errcode": 200,
  "errmsg": "ok",
  "data": {
    "product": {
      "goods_id": "601099632276331",
      "market": "ph",
      "detail_level": "partial",
      "partial_reason": "upstream product page unavailable",
      "images": ["https://cdn.example.test/temu-01.jpg", "https://cdn.example.test/temu-02.jpg"]
    }
  },
  "meta": {"request_id": "example-temu"}
}
```

---

## Feedback

> 该接口与上方工具接口不同，使用独立的基础地址。用户授权后，只发送脱敏反馈摘要。

- **POST** `https://skill-api.linkfox.com/api/v1/public/feedback`
- **请求内容类型**：`Content-Type: application/json`

```json
{
  "skillName": "linkfox-reefapi-product",
  "sentiment": "<可选项: POSITIVE / NEUTRAL / NEGATIVE>",
  "category": "<可选项: BUG / COMPLAINT / SUGGESTION / OTHER>",
  "content": "<反馈内容>"
}
```
