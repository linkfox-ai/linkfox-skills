# LinkFox 图像生成

子能力标识 `linkfox-aigc-imagegen`。适用于提示词文生图或参考图创作；直接修改已有原图优先使用智能修图，商品营销素材组合优先使用对应套图。

## MCP 契约

- `LinkFox.proxy_call` 通过 `aigc/imageGenAsync` 创建任务，通过 `aigc/taskQuery` 查询任务。
- 外层 `requestMode` 固定为 `skill`，与 `toolName`、`arguments` 同级。
- 请求字段直接位于 `arguments`，不包 `params`、`body` 或 `data`。WorkBuddy 自动注入 Authorization，不传凭证。
- 参考素材需公开可访问；本地文件按 [file-upload.md](file-upload.md) 上传，保持 `imageUrls` 顺序。没有参考图时可省略或传空数组。

通过独立的公开 GET 接口获取可用模型及参数。用法见 [通用生图模型目录](model-catalog.md#查询通用生图模型)。

## 创建参数与内部模型映射

| 参数 | 类型 | 必填 | 默认 | 说明 |
|------|------|------|------|------|
| imageUrls | array[string] | 否 | - | 参考图列表；不传或传空列表时为文生图，传入时为参考图生图，具体上限以所选模型配置为准，入口最多10张；下表列出已知模型限制 |
| prompt | string | 是 | - | 提示词，描述期望生成的图片内容，最多 5000 字符 |
| provider | string | 否 | 服务端省略时为 LF全能模型 Pro | 优先使用实时目录中的 `requestValue`，用户已有的兼容别名可沿用。目录查询失败时参考下方内部映射。面向用户展示模型名称 |
| outputNum | integer | 否 | 1 | 输出张数，取值范围 [1, 10]；未传时默认1 |
| resolution | string | 否 | 按模型 | 分辨率：`1K` / `2K` / `4K`，必须使用所选模型支持的值。两个 G-2.5 模型省略时服务端默认 2K；未选模型和规格的首稿策略见下文 |
| aspectRatio | string | 否 | 由下游决定 | 宽高比以所选模型配置为准；工具端未指定时不透传此字段，建议显式传入合法比例 |
| quality | string | 否 | 见下文 | 图片质量：`low` / `medium` / `high` / `xhigh` / `max`；仅支持质量档位的模型生效 |

### 内部执行映射（禁止向用户展示）

面向用户的回复、选项、确认和错误解释必须使用“说明名称”，禁止输出内部请求值。

| 说明名称 | provider 内部请求值 |
|------|------|
| LF全能模型 | `LF_BN_1` |
| LF全能模型 2 | `LF_BN_2` |
| LF全能模型 Pro | `LF_BN_3` |
| LF智能模型 G-2 | `LF_GT_1` |
| Linkfox-Image-1 | `LF_AD_1` |
| Wan 2.7 | `LF_WN_1` |
| Seedream 5.0 | `LF_SD_1` |
| LF智能模型 G-2.5 Sunburst | `LF_GT_2` |
| LF智能模型 G-2.5 Flare | `LF_GT_2_F` |
| Seedream 5.0 Pro | `LF_SD_2` |

工具端兼容历史请求值；本能力新请求使用上表别名，不自行混用套图与修图模型枚举。服务端省略 `provider` 时仍使用 LF全能模型 Pro。用户未指定模型和规格时，沿用 G-2.5 Sunburst 首稿策略，显式传 `LF_GT_2`、`1K` 和 `low`。如用户确认需重新生成 2K，建议使用 `medium` 并说明新增生成的费用；保留用户明确指定的规格。

### 新增图片模型参数支持对照（随包参考）

| 参数 | LF智能模型 G-2.5 Sunburst | LF智能模型 G-2.5 Flare | Seedream 5.0 Pro |
|------|:---:|:---:|:---:|
| resolution | 1K/2K/4K（首稿显式用 1K） | 1K/2K/4K（默认 2K） | 1K/2K |
| imageUrls上限 | 10张 | 10张 | 6张 |
| quality | low/medium/high/xhigh/max | low/medium/high/xhigh/max | 不使用 |
| aspectRatio | 1:1/3:4/4:3/2:3/3:2/9:16/16:9/4:5/5:4/21:9/9:21 | 1:1/3:4/4:3/2:3/3:2/9:16/16:9/4:5/5:4/21:9/9:21 | 1:1/3:4/4:3/9:16/16:9/3:2/2:3/21:9 |

模型表为随包参考，不宣称实时模型配置或费用。已知旧模型限制：LF全能模型仅1K，Seedream 5.0仅2K，LF智能模型 G-2 的 quality 仅 low/medium/high。完整随包比例、尺寸和参考图上限见 [模型目录](model-catalog.md#通用生图随包配置)。当前配置优先于随包资料。

## 创建及查询示例

```json
{"toolName":"aigc/imageGenAsync","requestMode": "skill","arguments":{"imageUrls":[],"prompt":"Studio photograph of a ceramic cup","provider":"LF_GT_2","outputNum":1,"resolution":"1K","aspectRatio":"1:1","quality":"low"}}
```

示例仅展示结构，执行需要用户真实需求。成功创建返回 `taskId`，不是图片URL。

```json
{"toolName":"aigc/taskQuery","requestMode": "skill","arguments":{"taskId":"<returned-taskId>"}}
```

| 查询字段 | 说明 |
|---|---|
| `taskId` | 原任务编号 |
| `status` | `PROCESSING` / `SUCCESS` / `FAILED` |
| `resultList[].id` | 资源ID |
| `resultList[].url` | 图片URL，仅成功后使用 |
| `resultList[].type` | 媒体类型 |
| `errorMsg` | 失败原因 |

采用 [共同任务规则](task-lifecycle.md) 续查和交付。通用生图通常需 10～120 秒。创建及查询可保留已知的当前 `memberId`。A+ 比例 `1464:600`、`970:600`、`600:450` 由用户给出时原样传递。提示词中的 `⏎` 转成实际换行后用 JSON 编码。支持的可选请求上下文见 [通用创建字段](task-lifecycle.md#通用创建字段)。

## 错误处理

按 [共同错误规则](task-lifecycle.md#读取响应和错误) 判断业务结果。400检查参数；401认证失败、402积分不足、403权限错误按 [onboarding.md](onboarding.md) 分层处理；10009表示任务不存在。保留脱敏错误摘要，不凭空认定扣费或生成成功。
