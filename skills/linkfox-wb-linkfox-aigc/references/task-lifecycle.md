# 任务查询与交付

所有创建与查询调用使用 `LinkFox.proxy_call`，外层 `requestMode` 固定为 `skill`。创建前按当前能力确认素材、模型和规格，记录所用 `toolName` 与脱敏参数摘要。相同请求只创建一次。网络中断、超时或响应无任务编号时保留诊断，沿用已有 `taskId` 查询，避免重复提交。

## 通用创建字段

通用生图和两项通用视频创建支持以下可选字段，直接放在 `arguments`。九项套图、修图和专用视频的请求外层见 [原生请求](material-common.md)。

| 字段 | 类型 | 说明 |
|---|---|---|
| `requestId` | string | 每个新业务请求可使用唯一稳定值。缺省由服务端分配兼容标识，不能据此承诺跨请求去重 |
| `chatId` / `messageId` | string | 已知真实会话或消息标识，分别最多 128 字符 |
| `title` | string | 可选任务展示标题 |
| `memberId` | string | 当前已认证成员的已知标识，查询时沿用 |

## 读取响应和错误

1. 先检查 MCP 连接、工具 schema 及 `isError`，再读 structured content。只有 text JSON 时解析一次。业务对象可能位于顶层，也可能包在 `data` 或 `result`。保留最外层错误字段，不能看到嵌套任务数据就跳过错误判断。
2. 优先识别明确的 `error`、`success=false` 和业务错误码。网关 `errcode` 缺失、为 null 或空白时继续校验其他字段，非空时按 200～299（数字或数字字符串）判定，`0` 和 `false` 有明确值。通用生图和多参考图视频的兼容响应在缺少有效 `errcode` 时允许用 `code=0/200` 判定成功，亦缺少 `code` 时才检查 `errorCode`。生文的 `errcode` / `errorCode` / `code` 统一按 200～299 校验。其余接口按实际契约处理。
3. 创建必须取得非空 `taskId`，按字符串保存。保留可用的 `errmsg`、`msg`、`message`、`errorMsg`、错误码、`httpStatus`、`traceId` 以及脱敏的 `details`。参数错误（400 或具体模型参数错误）按当前模型约束解释。任务查询 404 或 10009 核对原任务编号，401、402、403 按 [认证与积分处理](onboarding.md) 分层。

## 查询与恢复

图片和视频使用 `aigc/taskQuery`，生文使用 `aigc/textTaskQuery`。查询参数为 `arguments.taskId`，可选 `memberId` 仅沿用已知的当前认证上下文。用户只提供任务编号时，先从原创建记录或明确的任务类型确认查询入口。

- 新图片和生文任务首次查询建议等待 10 秒，视频建议等待约 2 分钟。需要等成品时，在本次可用等待预算内仅查询同一编号。图像和生文可参考 600 秒等待预算、10 秒起逐步降至 5 秒的间隔；专用视频可参考 1200 秒等待预算和至少 10 秒的间隔。工作环境结束等待时报告原编号及最近状态，后续从该编号恢复。
- `PROCESSING` 表示继续处理中。已明确请求等待时，只有暂时性的查询传输故障才可在预算内重试原查询，并控制次数。认证、额度、参数错误、未知状态或响应结构异常时停止并保留原编号。始终以服务端返回的状态为准，客户端等待结束不能视为失败、取消或退费。
- `SUCCESS` 时读取实际媒体 `resultList[].url` 或生文的 `content`，在取得可用终态后结束查询。成功但结果为空时报告异常。图片套图按实际 `type` 分类并核对计划数量与结果数量。遇到 `FAILED`，保留脱敏的 `errorMsg` 及 `taskId`。
- 展示查询实际返回的费用和原单位。媒体优先保留终态 `costToken`，仅当连接器透出 `costCredit` 或费用头时保留该值。生文的 `count`、`points` 和历史费用按 [生文计费](linkfox-aigc-textgen.md#计费与交付) 解释。

## 本地下载和恢复

需要本地成品时，把已校验的成功查询业务对象保存为 UTF-8 JSON，运行：

```text
python <skill-root>/scripts/local/download_results.py <response.json> --out-dir <directory> --manifest <manifest.json>
```

`--manifest` 可选。清单保留任务状态、实报费用、成功文件路径数组 `mediaPaths` 及各结果项 `items`。每项保留已有标识和成功的 `localPath` 或 `downloadError`。标准输出是成功文件的绝对路径数组。部分失败时仍交付已下载文件，退出状态为非零。保留原查询 JSON，重试下载时把失败项的 URL 写成 JSON 数组，指定新清单路径或省略 `--manifest`。没有可用成品时报告出错的步骤和原任务编号。此脚本只下载实际成品 URL，无业务凭证，也不创建任务或查询状态。
