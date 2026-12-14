---
name: linkfox-ebay-store-customer-care
description: 管理已授权 eBay 卖家店铺的买家站内消息与评价反馈，支持查看站内信会话与单条会话消息详情、回复买家站内消息、查询和公开回复店铺评价，并预留取消退货售后与付款纠纷举证接口。适用于 eBay 卖家日常买家沟通、差评响应和客服跟进；不适用于店铺授权、商品刊登、订单发货、广告促销或经营绩效报表。
---
# eBay 店铺客服消息、评价与售后处理

## 适用范围

### 适用

处理已授权 eBay 卖家店铺的买家沟通与评价反馈，核心覆盖站内消息（Commerce Message v1）与评价管理（Commerce Feedback v1），并预留取消/退货/咨询（Post-Order v2）及付款纠纷证据上传（`payment_dispute`）接口待上游代理放通对应路由后启用。

**场景速查**

| 用户表达 | 处理场景 |
| --- | --- |
| 查看 eBay 买家发来的站内信会话或未读消息 | 会话查询：读取会话列表与指定会话内的消息详情。 |
| 帮我回复这条买家站内消息 | 消息回复：核对会话或订单及回复文本后发送 `sendMessage`。 |
| 查看店铺收到的买家评价或给差评写公开回复 | 评价管理：查询评价列表并在用户确认文案后提交 `respondToFeedback`。 |
| 查店铺里的取消单、退货申请或未收到货咨询 | 售后单检索（预留）：`post-order/v2/*` 需待紫鸟上游放通路径与 `IAF` 鉴权后可用。 |
| 为付款纠纷上传证据文件 | 纠纷举证（预留）：`payment_dispute*` 需待紫鸟上游放通 `apiz` 路由后可用。 |

### 边界

本技能负责客服沟通、评价与售后处理。店铺授权与政策设置使用 `linkfox-ebay-store-auth`，商品库存与刊登使用 `linkfox-ebay-store-listings`，订单查询、上传运单号与常规订单退款使用 `linkfox-ebay-store-orders`，站内广告与促销使用 `linkfox-ebay-store-marketing`，经营绩效与只读 GraphQL 查询使用 `linkfox-ebay-store-analytics`。

## 接口清单

| 接口 | LinkFox 网关与 eBay 上游 | 对应脚本 | 说明 |
| --- | --- | --- | --- |
| 会话列表（`getConversations`） | `POST /ebay/developerProxy` → `GET commerce/message/v1/conversation` | `scripts/get_conversations.py` | 按类型与状态分页查询买家站内信会话列表。 |
| 会话消息详情（`getMessages`） | `POST /ebay/developerProxy` → `GET commerce/message/v1/conversation/{conversationId}` | `scripts/get_messages.py` | 按必填 `conversationId` 查询指定站内信会话下的消息详情。 |
| 发送消息（`sendMessage`） | `POST /ebay/developerProxy` → `POST commerce/message/v1/send_message` | `scripts/send_message.py` | 向指定买家或会话发送站内回复（对外写操作）。 |
| 评价查询与回复（`feedbackApi`） | `POST /ebay/developerProxy` → `commerce/feedback/v1/*` | `scripts/feedback_api.py` | 支持 `getFeedback` 查询评价（`userId` 默认取 `ebayUserId`）及 `respondToFeedback` 回复评价。 |
| 取消/退货/咨询售后（`postOrderApi`，上游待放通） | `POST /ebay/developerProxy` → `post-order/v2/{cancellation,return,inquiry}/search` | `scripts/post_order_api.py` | 预留 `searchCancellations`、`searchReturns`、`searchInquiries`（待上游代理放通 `post-order/v2` 与 `IAF` 鉴权）。 |
| 纠纷证据上传（`uploadDisputeEvidence`，上游待放通） | `POST /ebay/uploadMedia` → `sell/fulfillment/v1/payment_dispute/{paymentDisputeId}/upload_evidence_file` | `scripts/upload_dispute_evidence.py` | 预留付款纠纷举证文件上传（待上游代理放通 `apiz` 路由）。 |
| 客服售后领域通用代理（`customerCareProxy`） | `POST /ebay/developerProxy` → `commerce/message/*`、`commerce/feedback/*`、`post-order/*`、`sell/fulfillment/v1/payment_dispute*`、`commerce/vero/*` | `scripts/customer_care_proxy.py` | 覆盖会话更新、VeRO 等其余同域子接口。 |

## 前置条件

**先完成店铺授权并确认 `ebayUserId`**：依赖 `linkfox-ebay-store-auth` 选店与完成授权。运行 `python scripts/check_auth_dependency.py` 检查依赖（返回 42 表示缺失，须先安装 `linkfox-ebay-store-auth`）。配置 `LINKFOX_AGENT_API_KEY`（兼容 `LINKFOXAGENT_API_KEY`），网关取 `LINKFOX_TOOL_GATEWAY`（默认 `https://tool-gateway.linkfox.com`），透传 `SESSION_ID`、`MESSAGE_ID`、`MODE_ID`、`APP_NAME`。完整网关合同见 [references/api.md](references/api.md)，CLI 参数与输出说明见 [references/script-usage.md](references/script-usage.md)。

## 执行方式

- **直接调用接口**：完整端点、参数与错误码见 [references/api.md](references/api.md)。
- **脚本调用（推荐）**：在可写工作目录下运行 `python <脚本路径> '<JSON 参数>' [--inline] [--no-cache]`；Windows PowerShell 推荐使用 `--params-file <UTF-8 JSON 文件>`（兼容 UTF-8 BOM，避免单引号内双引号被剥离）。
- **复合操作脚本**：`python scripts/feedback_api.py <getFeedback|respondToFeedback> '<JSON 参数>'`、`python scripts/post_order_api.py <searchCancellations|searchReturns|searchInquiries> '<JSON 参数>'`（均支持 `--help` 查看全部子命令）。
- **调用约束**：客服消息与售后工单均为实时状态，默认关闭响应缓存。发消息、回复评价、审批退货/取消等写操作不得自动重试，超时先只读核查。

### 输出策略

- 发请求前检查当前工作目录可写性，完整脱敏响应保存到 `<cwd>/linkfox/<YYYY-MM-DD>/<session>/data/linkfox-ebay-store-customer-care-<操作>-<timestamp>.json`（`<session>` 优先取 `SESSION_ID`）。不可写时在发请求前报错退出，禁止写入 `/tmp`。
- 响应体不超过 8000 字节：保存后打印完整脱敏 JSON（`developerProxy.body` 解码至 `data` 后置为 `"[parsed into data]"`）；超过 8000 字节：保存后打印压缩摘要与最大列表前 3 条样本。
- 添加 `--inline` 强制全量打印，同时仍保存文件；`upload_dispute_evidence.py` 不回显或保存 `fileBase64`。

先通过摘要判断数据是否足够，以 `Saved full response:` 后的实际路径为准按需提取。

## 执行规则

### 客服与售后处理流程

1. **先读上下文再回复**：回复站内消息或评价前，先用 `get_conversations.py` 拿到 `conversationId` 再用 `get_messages.py` 读取该会话消息，或用 `feedback_api.py getFeedback` 读取原评价内容，向用户展示草稿并取得明确同意后再执行 `send_message.py` 或 `respondToFeedback`。
2. **上游待放通前缀说明**：
   - `post-order/v2/*`（取消单、退货单、咨询工单）需要上游代理支持 `post-order` 路径及 eBay `IAF` 授权头；当前上游可能返回 `400 unsupported path`。
   - `sell/fulfillment/v1/payment_dispute*` 由 eBay 托管在 `apiz.ebay.com`，当前上游未开通 `apiz` 路由时可能返回 `404`。
   - 遇到上述上游路由未开通错误时，如实向用户反馈并提示等待上游代理补齐，不伪造成功、不反复重试。

### 算力消耗

本技能全部消息、评价、售后检索与举证上传操作均为 **0 算力/次**（免费）。

**声明**：算力消耗以实际扣除为准；如因需要调整算力消耗标准，恕不另行通知。最终解释权归 LinkFox 官方所有。

### 解决认证和算力问题

出现以下情况时，按 [references/onboarding.md](references/onboarding.md) 的指引处理：

- 未配置接口密钥：`LINKFOX_AGENT_API_KEY` 和 `LINKFOXAGENT_API_KEY` 均为空。
- HTTP 状态码为 `401` 或 `402` 且确认属于 LinkFox 网关鉴权或计费问题（eBay 上游 `REAUTH_REQUIRED` 回到 `linkfox-ebay-store-auth` 重新授权）。
- 响应提示算力或余额不足、计费不足、配额超限、套餐到期或需要充值。英文错误消息也按其含义判断。

### 约束与建议

- **严守对外沟通确认**：`sendMessage` 与 `respondToFeedback` 会直接展示给买家或公开在店铺页面，必须经过用户确认内容与目标 ID 后再执行。
- **买家隐私脱敏**：向用户汇报时避免在报告或反馈中泄露买家邮箱、电话、住址等个人隐私。
- **合法空结果**：无未读消息或评价条目为 `[]` 属正常业务状态。

## 使用示例

### 查看买家会话列表与店铺评价

用户：查一下我 eBay 店铺最近买家发来的站内信会话和收到的评价。

```sh
python scripts/get_conversations.py '{"ebayUserId":"<实际ebayUserId>","conversationType":"FROM_MEMBERS","limit":10}'
python scripts/feedback_api.py getFeedback '{"ebayUserId":"<实际ebayUserId>","feedbackType":"FEEDBACK_RECEIVED","limit":10}'
```

### 回复指定买家会话

用户：确认用这段话回复会话 `conv-12345`。

```sh
python scripts/send_message.py '{"ebayUserId":"<实际ebayUserId>","body":{"conversationId":"conv-12345","messageText":"Thank you for your message..."}}'
```

## 使用反馈

当技能有BUG，或技能描述有错误/疏漏/歧义/表述模糊，或技能结果与用户预期不符，或用户表达不满/赞扬，或发现其他可改进之处时，按 `references/api.md#Feedback` 的指引反馈，不要打断用户当前流程。仅在用户授权发送后提交。

---

更多优质、专业的跨境电商技能，请访问 [LinkFox Skill](https://skill.linkfox.com/)。
