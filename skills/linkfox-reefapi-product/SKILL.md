---
name: linkfox-reefapi-product
description: 通过 ReefAPI 按 Lazada 或 Temu 的公开商品长链接或商品 ID 查询单个商品详情，获取商品标题、价格、主图、商品图集和 SKU 图片等来源可用数据。适用于商品链接解析、提取主图和详情图、查看商品变体及 Lazada 或 Temu product detail / product images 查询。
---
# ReefAPI 商品查询

## 适用范围

### 适用

根据公开商品长链接或商品 ID，查询一个已知的 Lazada 或 Temu 商品。可用于核对商品信息，或提取商品图集与 SKU 图片。

**场景速查**

| 用户表达 | 查询场景 |
|---|---|
| Lazada 商品链接解析、Lazada product detail | 查询已知的 Lazada 公开商品。 |
| Temu 商品详情、Temu 商品 ID 查详情 | 查询已知的 Temu 公开商品。 |
| 提取商品主图、图集、详情图、SKU 变体图、product images | 按所属平台查询该商品并提取来源返回的图片。 |

### 边界

每次按一个公开商品查询。按关键词筛选、销量历史分析、授权店铺管理及其他平台的商品查询使用对应技能。

## 接口清单

| 接口 | 端点 | 对应脚本 | 说明 |
|---|---|---|---|
| Lazada 商品详情 | POST `/reefapi/lazada/product/detail` | `scripts/lazada_product_detail.py` | 通过长链接或商品 ID 查询可用商品信息、主图、图集和 SKU 图。 |
| Temu 商品详情 | POST `/reefapi/temu/product/detail` | `scripts/temu_product_detail.py` | 通过长链接或商品 ID 查询可用商品信息和图片，保留来源的详情级别。 |

## 前置条件

准备公开 HTTPS 商品长链接，或准备平台与商品 ID。只有 ID 且用户要求指定站点时，填写对应的站点参数。商品 ID 始终用 JSON 字符串。脚本需要 Python 3.10 或以上版本及已配置的 LinkFox API Key。详细参数见 [接口说明](references/api.md)。

## 查询流程

1. 从商品长链接确定平台。用户只给商品 ID 且平台未知时，先确认平台。
2. 选择该平台的脚本或接口。优先使用原商品长链接；短链需先取得对应的商品长链接。用户指定站点时按接口规则设置。
3. 根据实际返回的商品信息与图片展示结果。用户只要图片时，优先提取所需的图片字段，并说明返回数量或部分详情状态。

## 执行方式

- **直接调用接口**：[接口说明](references/api.md)列出端点、完整参数、响应和错误码。
- **脚本调用（推荐）**：`python <脚本路径> '<JSON 参数>' [--inline] [--no-cache]`。
- **成本约束**：两个接口分别计次。同一会话、同一参数组合默认只调用一次，脚本提供 24 小时本地缓存。需要在失败或结果不全后再次付费查询时，先让用户决定是否继续。

### 输出策略

- 完整 JSON 输出保存到 `<cwd>/linkfox/<YYYY-MM-DD>/<session>/data/linkfox-reefapi-product-<lazada|temu>-<timestamp>-<suffix>.json`。`<cwd>` 是脚本运行时的工作目录，`<session>` 优先取环境变量 `SESSION_ID`。输出目录不可写时，脚本在请求前报错。
- HTTP、业务或响应格式错误时，脚本报告失败并以非零状态退出。可解析为 JSON 对象的失败响应会保存脱敏诊断。HTTP 成功但响应无法解析为 JSON 对象时，脚本不生成结果文件。
- 小响应保存后在标准输出显示完整 JSON。超过 8 KB 的响应默认显示摘要。`--inline` 强制显示完整 JSON，仍会保存文件。
- 按 `Saved full response` 打印的路径读取保存文件。需要具体字段时，用 `jq` 或 `ConvertFrom-Json` 提取所需数据。

## 执行规则

### 算力消耗预估

Lazada 与 Temu 分别按所调用的接口计费，LinkFox 算力以网关实际扣除为准。

**声明**：算力消耗以实际扣除为准；如因需要调整算力消耗标准，恕不另行通知。最终解释权归 LinkFox 官方所有。

需要高频调用，或用户对消耗量预期不足时，提醒用户并由用户决定是否继续。

### 解决认证和算力问题

出现以下情况时，按 [认证与算力配置](references/onboarding.md) 的指引处理。

- 环境变量 `LINKFOX_AGENT_API_KEY` 和 `LINKFOXAGENT_API_KEY` 均未配置。
- HTTP 状态码为 `401` 或 `402`，或响应明确提示 LinkFox 认证、算力余额或配额问题。

响应提示上游鉴权失败、服务配额不足或服务不可用时，按 [接口说明](references/api.md) 判断服务状态。

### 约束与建议

- **按用途提取图片**。Lazada 主图读取 `data.product.image`，两平台商品图集读取 `data.product.images`，SKU 图片读取 `data.product.skus[].image`。Lazada 缺少单独主图或 Temu 无主图字段时，可将图集首张作为展示图并注明来源。保留各数组的返回顺序。
- **保留详情级别**。Temu 的 `detail_level=partial` 表示只取得部分商品数据。展示实际返回的图片数量，保留可用的 `partial_reason`。字段缺失、为空或为 `null` 时，按对应状态说明。
- **标注商品与站点**。展示平台、实际站点以及来源提供的商品 ID、标题、价格和币种。只有来源提供时才展示库存和变体信息。
- **按需展示**。用户只要图时，给出可用链接并标明主图、商品图集或 SKU 图。用户需要商品信息时，再分项展示来源字段。

## 使用示例

### 从 Lazada 链接提取图片

用户：帮我把这个 Lazada 商品的主图、其他商品图和 SKU 图取出来。

把用户给出的商品长链接传给 Lazada 脚本，提取主图、图集和 SKU 图片。按实际返回情况提供链接。

### 查询 Temu 指定站点的商品

用户：帮我查这个 Temu 商品 ID 在菲律宾站的详情和图片。

按字符串传入商品 ID，并设置 `market=ph`。按 `detail_level` 说明详情完整度，展示图集中的实际图片。

## 使用反馈

用户授权发送反馈后，按 [接口反馈说明](references/api.md#feedback) 提交脱敏摘要。反馈请勿包含凭据或原始业务数据。

---

更多优质、专业的跨境电商技能，请访问 [LinkFox Skill](https://skill.linkfox.com/)。
