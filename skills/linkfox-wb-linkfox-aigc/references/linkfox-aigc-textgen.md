# LinkFox 生文与图片理解

用提示词和图片生成商品标题、五点描述、广告文案、翻译或分析摘要。创建使用 `aigc/textGenAsync`，查询使用 `aigc/textTaskQuery`。两者均通过 `LinkFox.proxy_call` 调用，`requestMode` 为 `skill`，字段直接放在 `arguments`。本地图片按 [文件上传](file-upload.md) 取得公开 URL，已有公开 URL 可以直接使用。

## 创建参数

| 字段 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `prompt` | string | 是 | 最多 100000 字符。写明任务目标、输出语言和已确认的商品事实 |
| `model` | string | 否 | 默认 `GEM_3_1_PRO`。建议按下表显式传入，模型码大小写不敏感 |
| `thinkingLevel` | string | 否 | 按下表选择。GT 缺省为 `medium`，GEM 缺省由模型处理 |
| `systemPrompt` | string | 否 | 仅 GT 支持。GEM 的系统指令写进 `prompt` |
| `imageUrlList` | array[string] | 否 | 标准图片字段，最多 10 张 HTTP(S) 图片，保留顺序。纯文本可省略或传 `[]` |
| `imageUrls` | array[string] | 否 | 兼容旧请求。两个图片字段同时提供时，内容及顺序须一致 |
| `memberId` | string | 否 | 当前已认证成员的已知关联标识。创建和查询沿用同一值 |

标准链路接收文本和图片。分析视频画面时，使用已取得的分镜或抽帧图，注明分析范围。帧图没有音轨信息，口播分析应使用已有字幕或转录。原生音视频仅能在已确认支持该输入的历史入口内使用，不能为新版模型自行添加 `videoUrl`、`videoUrls`、音频字段或把视频链接放进标准图片字段。GT 不支持原生音视频。

| 模型编码 | 场景 | 支持的 `thinkingLevel` |
|---|---|---|
| `GEM_3_1_PRO` | 高质量生成、复杂分析 | `low / medium / high` |
| `GEM_3_7_FLASH` | 常规文案、翻译、图片理解 | `minimal / low / medium / high` |
| `GEM_4_A` | 复杂推理和长文 | `low / medium / high` |
| `GT_6_1_S` | 复杂分析和文本生成 | `low / medium / high / xhigh / max` |
| `GT_6_1_T` | 图片理解和自然文本写作 | `none / low / medium / high / xhigh / max` |
| `GT_6_L` | 轻量、高频生文 | `none / low / medium / high / xhigh / max` |
| `GT_6_A` | 深度分析、高难度生成 | `low / medium / high / xhigh / max` |
| `GEM_3_FLASH` | 兼容历史请求 | `minimal / low / medium / high` |

`LF_GEM_1` 仍映射 `GEM_3_FLASH`，`LF_GEM_2` 仍映射 `GEM_3_1_PRO`。`none` 仅表中两款 GT 模型支持，GT 不接受 `minimal` 或 `ultra`。`xhigh` 和 `max` 可能需要更长等待并产生更多输出 Token。依部署和模型开通情况使用，失败时保留实际错误。

```json
{"toolName":"aigc/textGenAsync","requestMode":"skill","arguments":{"prompt":"根据已确认卖点编写三条英文短文案。","model":"GEM_3_7_FLASH","thinkingLevel":"minimal","imageUrlList":[]}}
```

```json
{"toolName":"aigc/textGenAsync","requestMode":"skill","arguments":{"prompt":"分析商品图片并总结三条可见卖点。","model":"GT_6_1_S","thinkingLevel":"xhigh","systemPrompt":"用中文，每条一句话。","imageUrlList":["https://example.com/product.jpg"]}}
```

## 查询、响应与恢复

创建成功时保存非空 `taskId`，按字符串记录。响应可直接返回业务对象，或放在 `data` / `result` 内。创建返回的 `costToken=0` 不能用于判断最终费用。

```json
{"toolName":"aigc/textTaskQuery","requestMode":"skill","arguments":{"taskId":"<returned-taskId>"}}
```

查询必须传原 `taskId`，有已知成员上下文时可沿用可选 `memberId`。按主文档的状态与错误规则续查原任务。客户端等待结束时保留最后已知状态；服务端返回 `FAILED` 时报告失败原因。任务编号缺失、网络结果不明或查询失败时避免重复创建。

| 返回字段 | 说明 |
|---|---|
| `taskId` | 原任务编号 |
| `status` | `PROCESSING / SUCCESS / FAILED` |
| `content` | 成功时读取。空内容视为结果异常 |
| `promptTokens` / `completionTokens` / `totalTokens` | 实报输入、输出和总 Token 数 |
| `count` | 新计费链路的实际扣点。历史任务可能缺失 |
| `points` | 按用量计算的应扣点数。实际扣点可能受余额或成员额度封顶 |
| `costToken` | 网关计费用量。新任务由 AI 结算，此字段为 0 避免网关二次扣点 |
| `billingStatus` | 计费状态，例如 `CALCULATED`、`USAGE_UNAVAILABLE`、`DEDUCTION_UNCONFIRMED` |
| `pricingVersion` | 服务端实际返回的定价版本 |
| `errorMsg` | 任务失败原因 |

## 计费与交付

- 新任务创建不预扣，执行前可用额度至少 100 点，受成员额度约束。成功后按实际输入输出用量一次结算，合计向上取整，应扣至少 1 点。正常生成失败不扣点。重复查询新任务不会新增扣点，历史任务沿用原计费链路和实际返回的 `costToken`。
- 只报告实际返回的费用和用量。新任务优先用 `count` 展示实扣，不用 `points` 替代，也不根据旧价格公式、缓存或长上下文规则重算。缺失值标为未知。
- `USAGE_UNAVAILABLE` 或 `DEDUCTION_UNCONFIRMED` 时保留成功内容和任务编号，提示核对用量或账本。不要把零点当作确认免费，避免为核对账单重复创建、反复查询或自动退款。
- 直接展示文本，将 `⏎` 还原为换行。继续用户已要求的图像或视频流程时，使用 JSON 编码器将结果传入下一步。生成的文案或图片分析应明确其性质，用户未确认的商品属性不要写成事实。
