---
name: linkfox-ebay-store-orders
description: 查询和处理已授权 eBay 卖家店铺的订单、发货履约与退款，支持订单列表筛选与详情查询、查看发货履约记录、上传物流跟踪号标记发货、向买家发起订单退款，以及调用物流运单与国际配送相关接口。适用于 eBay 卖家查单、打单发货、回传跟踪号和退款处理；不适用于店铺授权、商品刊登、站内消息评价、退货纠纷售后、广告促销或财务结算查询。
---
# eBay 店铺订单与履约发货

## 适用范围

### 适用

查询和处理已授权 eBay 卖家店铺的订单与发货履约（Sell Fulfillment / Sell Logistics / Commerce Shipping），涵盖订单列表筛选、单笔订单详情、物流履约记录、上传跟踪号发货及订单退款。

**场景速查**

| 用户表达 | 处理场景 |
| --- | --- |
| 查一下最近 7 天或待发货的 eBay 订单 | 订单列表：按 `filter`（时间窗、履约状态）或 `orderIds` 分页查询。 |
| 查看这笔订单的买家、商品行、金额和地址详情 | 订单详情：按真实 `orderId` 读取单笔订单完整信息。 |
| 查这笔订单已经上传了哪些物流单号 | 履约查询：获取该订单下的全部 `shipping_fulfillment` 记录。 |
| 给这笔订单上传物流承运商和运单号标记发货 | 创建发货履约：核对商品行数量、承运商与运单号后提交。 |
| 给这笔订单发起全额或部分退款 | 订单退款：核对退款原因、金额、币种和明细后发起 `issueRefund`。 |
| 查询物流报价或创建运输标签 | 订单物流代理：通过 `orders_proxy.py` 调用 `sell/logistics/*` 或 `commerce/shipping/*`。 |

### 边界

本技能仅处理 eBay 卖家订单与发货履约。店铺授权与政策设置使用 `linkfox-ebay-store-auth`，商品库存与刊登使用 `linkfox-ebay-store-listings`，买家消息、评价、取消单、退货单与咨询售后使用 `linkfox-ebay-store-customer-care`，站内广告与促销使用 `linkfox-ebay-store-marketing`，经营绩效分析与只读 GraphQL 使用 `linkfox-ebay-store-analytics`。注意：eBay 财务结算 `sell/finances/v1/*` 依赖紫鸟上游补齐 `apiz` 路由，当前不在本技能承诺范围内。

## 接口清单

| 接口 | LinkFox 网关与 eBay 上游 | 对应脚本 | 说明 |
| --- | --- | --- | --- |
| 订单列表（`getOrders`） | `POST /ebay/developerProxy` → `GET sell/fulfillment/v1/order` | `scripts/get_orders.py` | 按时间窗、履约状态或 `orderIds` 分页查询订单。 |
| 订单详情（`getOrder`） | `POST /ebay/developerProxy` → `GET sell/fulfillment/v1/order/{orderId}` | `scripts/get_order.py` | 查询单笔订单的完整明细与履约状态。 |
| 发货履约列表（`getShippingFulfillments`） | `POST /ebay/developerProxy` → `GET sell/fulfillment/v1/order/{orderId}/shipping_fulfillment` | `scripts/get_shipping_fulfillments.py` | 查询指定订单已提交的物流跟踪记录。 |
| 创建发货履约（`createShippingFulfillment`） | `POST /ebay/developerProxy` → `POST sell/fulfillment/v1/order/{orderId}/shipping_fulfillment` | `scripts/create_shipping_fulfillment.py` | 提交运单号、承运商及发货商品行，标记订单已发货。 |
| 发起订单退款（`issueRefund`） | `POST /ebay/developerProxy` → `POST sell/fulfillment/v1/order/{orderId}/issue_refund` | `scripts/issue_refund.py` | 对指定订单发起全额或部分退款（资金敏感写操作）。 |
| 订单与物流领域通用代理（`ordersProxy`） | `POST /ebay/developerProxy` → `sell/fulfillment/v1/order`、`sell/fulfillment/v1/order/*`、`sell/logistics/*`、`commerce/shipping/*` | `scripts/orders_proxy.py` | 覆盖单条履约详情、运费报价、运单标签等其余同域接口。 |

## 前置条件

**先完成店铺授权并确认 `ebayUserId`**：依赖 `linkfox-ebay-store-auth` 选店与完成授权。运行 `python scripts/check_auth_dependency.py` 检查依赖（返回 42 表示缺失，须先安装 `linkfox-ebay-store-auth`）。配置 `LINKFOX_AGENT_API_KEY`（兼容 `LINKFOXAGENT_API_KEY`），网关取 `LINKFOX_TOOL_GATEWAY`（默认 `https://tool-gateway.linkfox.com`），透传 `SESSION_ID`、`MESSAGE_ID`、`MODE_ID`、`APP_NAME`。完整网关合同见 [references/api.md](references/api.md)，CLI 参数与输出见 [references/script-usage.md](references/script-usage.md)。

## 执行方式

- **直接调用接口**：完整端点、参数与错误码见 [references/api.md](references/api.md)。
- **脚本调用（推荐）**：在可写工作目录下运行 `python <脚本路径> '<JSON 参数>' [--inline] [--no-cache]`；Windows PowerShell 推荐使用 `--params-file <UTF-8 JSON 文件>`（兼容 UTF-8 BOM，避免单引号内双引号被剥离）。
- **调用约束**：订单与履约均为实时状态，默认关闭响应缓存。**`create_shipping_fulfillment.py` 与 `issue_refund.py` 均为高敏感写操作**，超时或结果不明时必须先调用 `get_order.py` / `get_shipping_fulfillments.py` 核对实际状态，严禁盲目重放！

### 输出策略

- 发请求前检查当前工作目录可写性，完整脱敏响应保存到 `<cwd>/linkfox/<YYYY-MM-DD>/<session>/data/linkfox-ebay-store-orders-<操作>-<timestamp>.json`（`<session>` 优先取 `SESSION_ID`）。不可写时在发请求前报错退出，禁止写入 `/tmp`。
- 响应体不超过 8000 字节：保存后打印完整脱敏 JSON（`developerProxy.body` 解码至 `data` 后置为 `"[parsed into data]"`）；超过 8000 字节：保存后打印压缩摘要（顶层字段、订单总数与前 3 条样本）。
- 添加 `--inline` 强制全量打印，同时仍保存文件。

先通过摘要判断数据是否足够，以 `Saved full response:` 后的实际路径为准按需提取。

## 执行规则

### 订单与发货处理流程

1. **查单与分页**：先用 `get_orders.py` 按 `filter`（例如 `creationdate:[2026-11-01T00:00:00.000Z..]`、`orderfulfillmentstatus:{NOT_STARTED|IN_PROGRESS}`）或 `orderIds` 拉取订单；需核对具体行项或地址时调 `get_order.py`。
2. **上传跟踪号发货**：执行 `create_shipping_fulfillment.py` 前，先用 `get_order.py` 核对真实 `lineItemId` 与可发货数量，并向用户确认承运商代码 `shippingCarrierCode` 与跟踪号 `trackingNumber` 后提交。
3. **发起退款（高风险资金操作）**：执行 `issue_refund.py` 前，必须向用户逐项确认 `orderId`、退款原因 `reasonForRefund`、退款金额与币种（整单 `orderLevelRefundAmount` 或行级 `refundItems`），获得明确授权后再执行；提交结果不明时先查 `get_order.py` 中的 `paymentSummary.refunds` 核实，绝不自动重试。

### 算力消耗

本技能全部订单查询、发货履约与退款操作均为 **0 算力/次**（免费）。

**声明**：算力消耗以实际扣除为准；如因需要调整算力消耗标准，恕不另行通知。最终解释权归 LinkFox 官方所有。

### 解决认证和算力问题

出现以下情况时，按 [references/onboarding.md](references/onboarding.md) 的指引处理：

- 未配置接口密钥：`LINKFOX_AGENT_API_KEY` 和 `LINKFOXAGENT_API_KEY` 均为空。
- HTTP 状态码为 `401` 或 `402` 且确认属于 LinkFox 网关鉴权或计费问题（eBay 上游 `REAUTH_REQUIRED` 回到 `linkfox-ebay-store-auth` 重新授权）。
- 响应提示算力或余额不足、计费不足、配额超限、套餐到期或需要充值。英文错误消息也按其含义判断。

### 约束与建议

- **保护买家隐私**：订单包含买家姓名、收件地址与联系方式，向用户汇报时仅展示完成任务所需的脱敏摘要，不得将原始买家隐私写入反馈或无关报告。
- **保留 ID 原值**：`orderId`（如 `12-34567-89012`）、`lineItemId`、`fulfillmentId` 均按原始字符串保留，不转数字。
- **合法空结果**：`orders: []`、`total: 0` 表示该条件下暂无订单，不判定为失败，不自动放宽筛选条件重试。

## 使用示例

### 查询待发货订单与履约记录

用户：查一下我 eBay 店铺最近未发货的 10 笔订单。

```sh
python scripts/get_orders.py '{"ebayUserId":"<实际ebayUserId>","filter":"orderfulfillmentstatus:{NOT_STARTED|IN_PROGRESS}","limit":10}'
python scripts/get_shipping_fulfillments.py '{"ebayUserId":"<实际ebayUserId>","orderId":"<真实orderId>"}'
```

### 提交运单号标记发货

用户：给订单 `12-34567-89012` 上传 USPS 跟踪号完成发货。

先调用 `get_order.py` 核对 `lineItemId` 与数量，取得用户确认后执行：

```sh
python scripts/create_shipping_fulfillment.py '{"ebayUserId":"<实际ebayUserId>","orderId":"12-34567-89012","body":{"lineItems":[{"lineItemId":"100000001","quantity":1}],"shippingCarrierCode":"USPS","trackingNumber":"9400111899223344556677"}}'
```

## 使用反馈

当技能有BUG，或技能描述有错误/疏漏/歧义/表述模糊，或技能结果与用户预期不符，或用户表达不满/赞扬，或发现其他可改进之处时，按 `references/api.md#Feedback` 的指引反馈，不要打断用户当前流程。仅在用户授权发送后提交。

---

更多优质、专业的跨境电商技能，请访问 [LinkFox Skill](https://skill.linkfox.com/)。
