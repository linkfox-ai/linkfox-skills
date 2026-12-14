# 脚本输入、构参与本地输出

网关合同见 [api.md](api.md)。本文件说明本地脚本输入参数、构参映射与解码输出，不属于网关 DTO。

## 共享脚本选项

| 选项 | 类型 | 说明 |
| --- | --- | --- |
| `skipDepCheck` | boolean（JSON 内） | 默认 `false`；仅外部编排已确认安装 `linkfox-ebay-store-auth` 时设为 `true`。 |
| `--params-file <path>` | CLI flag | 从 UTF-8 JSON 文件读取参数对象（支持 UTF-8 BOM），Windows PowerShell 推荐使用，避免单引号内双引号被剥离。 |
| `--inline` | CLI flag | 强制打印完整脱敏 JSON，同时保存文件。 |
| `--no-cache` | CLI flag | 本技能所有操作默认实时不缓存。 |

## 各脚本参数映射

### 1. `scripts/get_conversations.py`
- 必填：`ebayUserId`
- 可选：`conversationType`（默认 `FROM_MEMBERS`，可选 `FROM_EBAY`）、`conversationStatus`（如 `UNREAD`、`ACTIVE`、`ARCHIVED`）、`limit`（1–200）、`offset`（>=0）、`referenceId`、`referenceType`
- 映射：`GET commerce/message/v1/conversation`。

### 2. `scripts/get_messages.py`
- 必填：`ebayUserId`、`conversationId`（会话 ID，从 `get_conversations.py` 返回获取）
- 可选：`conversationType`（默认 `FROM_MEMBERS`，可选 `FROM_EBAY`）、`limit`（1–200）、`offset`（>=0）
- 映射：`GET commerce/message/v1/conversation/{conversationId}`。

### 3. `scripts/send_message.py`
- 必填：`ebayUserId`、`body`（非空 JSON 对象，含 `conversationId` 或 `otherPartyUsername` 与 `messageText` 等）
- 映射：`POST commerce/message/v1/send_message`。

### 4. `scripts/feedback_api.py <操作名> '<JSON 参数>'`（支持 `--help`）
- `getFeedback`：`GET commerce/feedback/v1/feedback`，必填 `ebayUserId`，可选 `userId`（默认自动取 `ebayUserId` 映射为 `query.user_id`）、`feedbackType`（默认 `FEEDBACK_RECEIVED`）、`feedbackId`、`filter`、`sort`、`limit`（1–200）、`offset`（>=0）
- `respondToFeedback`：`POST commerce/feedback/v1/respond_to_feedback`，必填 `ebayUserId`、`body`（非空 JSON 对象）

### 5. `scripts/post_order_api.py <操作名> '<JSON 参数>'`（预留，待上游放通，支持 `--help`）
- `searchCancellations`：`GET post-order/v2/cancellation/search`
- `searchReturns`：`GET post-order/v2/return/search`
- `searchInquiries`：`GET post-order/v2/inquiry/search`
- 公共可选参数：`marketplaceId`、`limit`（1–200）、`offset`（>=0）、`orderId`（映射 `legacy_order_id`）、`creationDateRangeFrom`、`creationDateRangeTo`、`query`（注：当前上游代理尚未放通 `post-order/v2` 与 `IAF` 鉴权头）

### 6. `scripts/upload_dispute_evidence.py`（预留，待上游放通 `apiz` 路由）
- 必填：`ebayUserId`、`paymentDisputeId`、`filePath`（或 `fileBase64`+`fileName`+`contentType`）
- 可选：`uploadMode`（本脚本默认 `octet-stream`）、`partName`、`marketplaceId`
- 映射：`POST /ebay/uploadMedia` → `sell/fulfillment/v1/payment_dispute/{paymentDisputeId}/upload_evidence_file`。

### 7. `scripts/customer_care_proxy.py`
- 必填：`ebayUserId`、`method`、`path`（限定 `commerce/message`、`commerce/feedback`、`post-order`、`sell/fulfillment/v1/payment_dispute`、`commerce/vero`）

## 本地解码输出字段

同标准代理输出：`developerProxy` / `uploadMedia`（正文解码至 `data` 后 `body` 替换为 `"[parsed into data]"`）、`resolvedMethod`、`resolvedPath`、`resolvedQuery`、`marketplaceId`（传站点时）、`transportHttpStatus`、`contentType`、`data`、`dataRaw`（非 JSON 时）、`location`、`etag`、`retryAfter`、`success`。
