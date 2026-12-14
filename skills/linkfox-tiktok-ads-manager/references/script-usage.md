# 脚本输入、构参与本地输出

网关参数与响应定义见 [api.md](api.md)。本文件说明本地 CLI 的输入、固定操作映射与产物；本地补充字段不属于网关 DTO。脚本使用 Python 3.10+ 和标准库，包内调用链为具名入口 → `_tiktok_ads_cli.py` → `call_api.py`，不依赖开发工作区中的后端代码。

## 通用调用规范

调用 LinkFox HTTP 接口时，在请求头中携带 `REQUEST_MODE: skill`。

## 共享脚本约定

### 脚本输入与构参

所有脚本接收一个 JSON 对象参数，不接收文件路径、Python 字面量或任意 URL。JSON 参数可先从本地文件读取为字符串再传入；不把 `@filename` 当成已实现的选项。

| 参数 / 选项 | 类型 | 说明 |
|---|---|---|
| `<JSON 参数>` | CLI positional | 完整 JSON 对象。保留官方 `params` 的对象、数组、枚举、字符串 ID、前导零及大整数。 |
| --inline | CLI flag | 强制打印完整脱敏响应，同时保存文件。 |
| --no-cache | CLI flag | 兼容选项。本包原本就不读取或写入普通响应缓存，不改变执行次数或输出保存。 |
| --help / -h | CLI flag | 单独使用时显示输入用法，不发请求。 |

业务调用输入：

| 字段 | 必填 | 说明 |
|---|---|---|
| connectionId | 是 | 授权技能返回的当前用户连接 UUID。 |
| operation | 通用脚本必填 | `execute_operation.py` 必须提供固定目录 ID；具名脚本自动补充，显式提供时必须与具名操作一致。 |
| params | 按操作条件 | 官方参数对象；省略为 `{}`，不转换或展平。三个具名列表要求 `params.advertiser_id` 为非空字符串。 |
| requestId | 写操作必填 | 客户端真实 UUID。只读操作不要提供；脚本不会自动生成或替换该值。 |
| files | 条件必填 | 仅适用且后端已开放的 multipart 操作使用网关文件数组；字段和限制见 [api.md](api.md)。 |

不接受其他顶层字段。官方参数都放入 `params`，不能将 `advertiser_id`、筛选或分页字段移到顶层，也不将 ID 转成浮点数。

从当前环境读取 Key 和网关，优先级为 `LINKFOX_AGENT_API_KEY` → `LINKFOXAGENT_API_KEY`；网关为 `LINKFOX_TOOL_GATEWAY`，默认 `https://tool-gateway.linkfox.com`。请求前预检当前工作目录会话产物和元数据可写，不回退到临时目录。认证引导见 [onboarding.md](onboarding.md)；Key 的配置需在后续调用进程中实际生效。

### 脚本输出与业务结果

完整脱敏网关响应保存为 JSON，并增加本地 `_linkfox` 对象。业务对象通常平铺，也兼容 `result` 或 `data` 包装；按实际字段层次取数，不假设固定多包一层。

| 本地字段 | 类型 | 说明 |
|---|---|---|
| _linkfox.gatewayHttpStatus | integer | LinkFox 实际传输 HTTP 状态，未取得响应时为 `0`；与业务对象 `httpStatus` 分开判断。 |
| _linkfox.clientRequestId | string | 写请求或回执查询使用的原客户端 UUID，适用时提供。 |
| _linkfox.connectionId | string | 与上述原请求对应的连接 UUID，适用时提供。 |

除此之外不人为增加 `campaigns`、`ads`、`result` 等业务别名。广告系列列表通常读取业务对象 `data.list`，其他操作按官方 `data` 结构读取，不能一律当成列表。

输出位置为 `<cwd>/linkfox/<日期>/<session>/data/`，文件名包含本技能 slug、固定操作 ID、时间及唯一后缀；回执使用 `operation-status` 标识。`SESSION_ID` 为空时为本次调用生成会话目录名。使用 stdout 中实际的 `Saved full response` 路径，不按示例拼接文件名。

| 退出码 | 含义 |
|---|---|
| 0 | 网关和对应业务状态通过检查；文件响应仍需检查实际内容。 |
| 1 | 网络、网关、业务失败，未完成状态或响应保存/元数据登记失败；查看脱敏诊断。 |
| 2 | 输入、目录、Key 或请求前输出条件不满足，没有完成正常业务调用。 |

`PENDING`、`UNKNOWN`、限流、权限拒绝和缺失成功条件不以 0 退出。`dataUnavailable=true` 只表示历史结果不可读，不把已记录成功改判为未执行。脚本本身不自动重试或轮询；调用方不得因非零退出重放写操作。

## 接口：获取推广系列（list_campaigns）

### 脚本输入与构参

| 项目 | 约定 |
|---|---|
| 脚本 | `scripts/list_campaigns.py` |
| 固定 operation | `v1_3.campaign.get` |
| 上游 | GET `/open_api/v1.3/campaign/get/` |
| 原生参数 | `params.advertiser_id` 必填且为字符串；`page`、`page_size`、筛选与返回字段按官方单页使用。 |

```bash
python scripts/list_campaigns.py '{"connectionId":"<实际connectionId>","params":{"advertiser_id":"<实际advertiserId>","page":1,"page_size":10}}'
```

已知推广系列 ID 时，用 `filtering.campaign_ids` 指定目标。预算更新前后都可以用同一查询核对。

```bash
python scripts/list_campaigns.py '{"connectionId":"<实际connectionId>","params":{"advertiser_id":"<实际advertiserId>","filtering":{"campaign_ids":["<实际campaignId>"]}}}'
```

### 脚本输出与业务结果

沿用共享输出，保留原始列表和分页对象。`data.list` 必须是数组，合法的 `[]` 可成功。缺少 `data.list` 或其类型错误时退出 `1`，列表范围无法确认。按实际 `page_info` 说明本次结果，空列表时保留用户指定的账户和筛选范围。

## 接口：获取广告组（list_adgroups）

### 脚本输入与构参

| 项目 | 约定 |
|---|---|
| 脚本 | `scripts/list_adgroups.py` |
| 固定 operation | `v1_3.adgroup.get` |
| 上游 | GET `/open_api/v1.3/adgroup/get/` |
| 原生参数 | `params.advertiser_id` 必填且为字符串；按官方参数提供筛选、分页和字段。 |

```bash
python scripts/list_adgroups.py '{"connectionId":"<实际connectionId>","params":{"advertiser_id":"<实际advertiserId>","page":1,"page_size":10}}'
```

### 脚本输出与业务结果

沿用共享输出。用实际广告组 ID 与状态展示结果，不以广告系列 ID 代替广告组 ID。

## 接口：获取广告（list_ads）

### 脚本输入与构参

| 项目 | 约定 |
|---|---|
| 脚本 | `scripts/list_ads.py` |
| 固定 operation | `v1_3.ad.get` |
| 上游 | GET `/open_api/v1.3/ad/get/` |
| 原生参数 | `params.advertiser_id` 必填且为字符串；筛选、分页与可选字段保持原生。 |

```bash
python scripts/list_ads.py '{"connectionId":"<实际connectionId>","params":{"advertiser_id":"<实际advertiserId>","page":1,"page_size":10}}'
```

### 脚本输出与业务结果

沿用共享输出，区分广告配置、审核状态和实际投放状态，不从名称或单一状态推断最终投放。

## 接口：更新推广系列（update_campaign）

### 脚本输入与构参

| 项目 | 约定 |
|---|---|
| 脚本 | `scripts/update_campaign.py` |
| 固定 operation | `v1_3.campaign.update` |
| 上游 | POST `/open_api/v1.3/campaign/update/` |
| 目标 | `params.advertiser_id` 和 `params.campaign_id` 必填，均为十进制数字组成的字符串，保持实际 ID 原值。 |
| 预算 | 只修改预算时传 `params.budget`，使用有限的 JSON 数值，金额以目标广告账户的币种主单位表示。改名等其他更新可省略该字段。 |
| 幂等记录 | 顶层 `requestId` 为本次提交生成的真实 UUID。 |

先按 ID 查询目标及其现有 `budget_mode`，核对系列类型和用户要求的预算口径。下面的调用适用于普通推广系列，且仅改变当前预算模式下的金额。Smart+、GMV Max 的操作见[预算操作分流](apis/campaigns.md#推广系列预算更新)。

币种需要核实时，使用目标连接查询该广告账户的 `currency`。如果用户给出的币种与账户币种不同，先与用户确认账户币种下的金额。

```bash
python scripts/execute_operation.py '{"connectionId":"<实际connectionId>","operation":"v1_3.advertiser.info","params":{"advertiser_ids":["<实际advertiserId>"],"fields":["advertiser_id","currency"]}}'
```

运行 `python -c "import uuid; print(uuid.uuid4())"` 为本次更新生成 UUID，提交前保存带有该 UUID 的请求 JSON。下例中的 `180.75` 在 USD 账户中表示 180.75 美元。实际请求使用用户确认的金额和实际 ID。

```bash
python scripts/update_campaign.py '{"connectionId":"<实际connectionId>","requestId":"<本次更新保存的UUID>","params":{"advertiser_id":"<实际advertiserId>","campaign_id":"<实际campaignId>","budget":180.75}}'
```

### 脚本输出与业务结果

`SUCCEEDED` 表示该更新请求成功。超时、`PENDING`、`UNKNOWN` 或响应保存失败后，用原 `connectionId` 和 `requestId` 查询回执，再按原广告账户与推广系列 ID 读取当前预算。回执为 `404` 时，仍按目标 ID 核对；仅能确认当前金额时，把已核实的对象状态和仍未确认的执行回执分别说明。结果不明确时禁止重放写请求。

## 接口：更新推广系列状态（update_campaign_status）

### 脚本输入与构参

| 项目 | 约定 |
|---|---|
| 脚本 | `scripts/update_campaign_status.py` |
| 固定 operation | `v1_3.campaign.status.update` |
| 上游 | POST `/open_api/v1.3/campaign/status/update/` |
| 原生参数 | 按官方单页提供目标推广系列及状态参数，不把自然语言状态自行翻译成未经核证的枚举。 |
| 幂等记录 | 顶层 `requestId` 必填，沿用同一提交的原 UUID。 |

该操作可能改变真实投放，按用户明确的目标和状态执行；不是权限探测接口。

### 脚本输出与业务结果

沿用共享输出与写操作恢复规则；需要确认最终状态时查询原目标，而不是重复提交状态更新。

## 接口：执行登记操作（execute_operation）

### 脚本输入与构参

| 项目 | 约定 |
|---|---|
| 脚本 | `scripts/execute_operation.py` |
| operation | 必填，从包内 408 项非报表目录选取；不接受未登记 ID 或 reporting 分组。 |
| params / files | 保持对应接口的原生参数和已开放传输合同。 |
| requestId | 目录标记为 `write` 时必填，读取操作不传。 |

```bash
python scripts/execute_operation.py '{"connectionId":"<实际connectionId>","operation":"v1_3.campaign.get","params":{"advertiser_id":"<实际advertiserId>","page":1,"page_size":10}}'
```

操作索引见 [api.md 的业务操作目录](api.md#业务操作目录)。目录里的旧接口、特殊传输或权限未知项仍可能被后端阻止；本地可识别不代表生产可执行。不要将全部 408 项依次运行作为发现能力的步骤。

通用入口选择 `v1_3.campaign.get` 或 `v1_3.campaign.update` 时，与对应具名脚本使用同样的账户、目标、预算及列表响应校验。

### 脚本输出与业务结果

采用实际操作 ID 命名产物，业务状态统一判断，具体 `data` 保持原样。预览链接、财务与个人数据需要按任务范围展示；不输出秘密或访问链接来证明接口成功。

## 接口：查询写操作回执（operation_status）

### 脚本输入与构参

| 字段 | 必填 | 说明 |
|---|---|---|
| connectionId | 是 | 原操作连接 UUID。 |
| requestId | 是 | 原写操作客户端 UUID；不是 `upstreamRequestId`。 |

只接受这两个业务字段，不接受 `operation`、`params`、`files`。脚本调用 LinkFox `/tiktokAds/operationStatus`，不会调用原上游接口。

```bash
python scripts/operation_status.py '{"connectionId":"<原connectionId>","requestId":"<原requestId>"}' --no-cache
```

### 脚本输出与业务结果

沿用共享输出。仍为 `PENDING` / `UNKNOWN` 时停止自动调用，交代原请求 ID 和下一步所需核实；`404` 不足以证明上游从未执行。`replayed=true` 是已存回执，不是上游再次执行。
