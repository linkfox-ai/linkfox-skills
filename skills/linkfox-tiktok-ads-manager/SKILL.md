---
name: linkfox-tiktok-ads-manager
description: 通过 TikTok 官方广告 API 查询和管理已授权广告账户的推广系列、广告组、广告、Smart+、受众定向、创意素材、商品库与购物广告、商务中心、转化事件、评论和线索。适用于 TikTok Ads 投放维护及广告资产管理；授权连接由广告授权技能处理，同步与异步数据报表由广告报表技能处理，不用于 TikTok Shop 卖家订单或竞品公开数据研究。
---
# TikTok 广告投放与资产管理

## 适用范围

### 适用

管理当前用户已授权的 TikTok Ads 广告账户及其可访问资产。使用包内操作目录选择固定 `operation`，将 TikTok 官方参数原样放入 `params`。

**场景速查**

| 用户表达 | 操作场景 |
|---|---|
| 看这个账户的广告系列、广告组或广告 | 查询指定广告账户，按用户范围处理筛选和分页。 |
| 修改这个广告系列的名称、预算或状态 | 核对目标、当前状态和用户提供的变更，调用对应更新操作。 |
| 管理 Smart+、GMV Max 或购物广告 | 按对应业务目录确认账户、店铺、身份与专属授权条件。 |
| 查素材、受众、商品库或商务中心资产 | 读取相关业务目录，核对实际资源及角色权限。 |
| 处理广告评论、线索或转化事件 | 区分查询、个人数据读取、事件发送与配置变更，执行已授权范围内的操作。 |

### 边界

授权、账号选择和连接管理使用 `linkfox-tiktok-ads-auth`；同步报表和异步报表任务使用 `linkfox-tiktok-ads-report`。本技能包含 408 个非报表业务操作，不承接卖家订单或公开竞品数据采集。

目录覆盖表示脚本能识别操作，不代表每项已取得应用权限、资源权限或完成生产联调。旧接口、文件传输、TIP Editor SDK 和订阅等受限能力以当前后端开放状态为准。

## 接口清单

以下为常用具名入口；完整 408 项按业务分组读取，不必一次加载全部资料。

| 操作 | 上游端点 | 接口文档 | 对应脚本 | 说明 |
|---|---|---|---|---|
| 获取推广系列 `v1_3.campaign.get` | GET `/open_api/v1.3/campaign/get/` | [广告投放](references/apis/campaigns.md) | `scripts/list_campaigns.py` | 按账户查询推广系列。 |
| 获取广告组 `v1_3.adgroup.get` | GET `/open_api/v1.3/adgroup/get/` | [广告投放](references/apis/campaigns.md) | `scripts/list_adgroups.py` | 按账户查询广告组。 |
| 获取广告 `v1_3.ad.get` | GET `/open_api/v1.3/ad/get/` | [广告投放](references/apis/campaigns.md) | `scripts/list_ads.py` | 按账户查询广告。 |
| 更新推广系列 `v1_3.campaign.update` | POST `/open_api/v1.3/campaign/update/` | [广告投放](references/apis/campaigns.md) | `scripts/update_campaign.py` | 按官方参数提交已明确的修改。 |
| 更新推广系列状态 `v1_3.campaign.status.update` | POST `/open_api/v1.3/campaign/status/update/` | [广告投放](references/apis/campaigns.md) | `scripts/update_campaign_status.py` | 更改目标推广系列的状态。 |
| 其余登记操作 | 由固定操作目录确定版本、method 和 path | [完整分组](references/api.md#业务操作目录) | `scripts/execute_operation.py` | 不接受任意 URL、path 或自选 HTTP 方法。 |
| 写操作回执 | LinkFox POST `/tiktokAds/operationStatus` | [回执接口](references/api.md#接口查询写操作回执operationstatus) | `scripts/operation_status.py` | 查询原 `connectionId` 与 `requestId` 的执行记录。 |

| 业务范围 | 操作数 | 按需阅读 |
|---|---:|---|
| 投放、Smart+、GMV Max | 109 | [campaigns.md](references/apis/campaigns.md) |
| 受众与定向 | 69 | [audiences.md](references/apis/audiences.md) |
| 商务中心及财务资产 | 77 | [businessCenter.md](references/apis/businessCenter.md) |
| 商品库、店铺与橱窗 | 48 | [commerce.md](references/apis/commerce.md) |
| 素材与创意 | 43 | [creative.md](references/apis/creative.md) |
| 评论与线索 | 32 | [engagement.md](references/apis/engagement.md) |
| 事件与转化 | 30 | [events.md](references/apis/events.md) |

## 前置条件

先通过广告授权技能确定当前用户的 `connectionId` 和可用 `advertiserIds`，再选择目标广告账户。未授权、账户发现失败或授权连接过期时，回到授权流程，不让用户提供 TikTok 或紫鸟令牌。

需要新授权或管理连接时，先确认 `linkfox-tiktok-ads-auth` 可用；缺失时提示安装该技能，不在本技能重写授权或令牌逻辑。已有已核实连接和目标账户时直接复用，查询原写回执时也不另行发起授权。

广告账户 ID 使用字符串，保持原值。商务中心、店铺、身份、事件源或素材等资源还需满足所选接口的权限条件；不能从广告账户可见推断全部关联资产可用。

## 执行方式

- **直接调用接口**：网关请求、响应和恢复规则见 [references/api.md](references/api.md)。
- **脚本调用（推荐）**：`python <脚本路径> '<JSON 参数>' [--inline] [--no-cache]`，输入示例及实际选项见 [references/script-usage.md](references/script-usage.md)。
- 同一任务先复用已取得的结果，按用户任务范围继续分页或查询。本技能不使用普通响应缓存，`--no-cache` 不等于允许重试。

### 输出策略

- 始终保存完整脱敏响应，目标路径为 `<cwd>/linkfox/<YYYY-MM-DD>/<session>/data/linkfox-tiktok-ads-manager-<操作标识>-<timestamp>.json`。`<session>` 优先取环境变量 `SESSION_ID`；当前目录不可写时应在请求前报错，不回退到临时目录。
- 响应体不超过 8 KB：保存后，将完整 JSON 打印到标准输出。
- 响应体超过 8 KB：保存后，标准输出仅展示摘要，包括顶层字段、常见计数、最大列表字段的长度和前 3 条样本。
- 添加 `--inline` 可强制全量打印，同时仍保存文件；秘密保护仍然生效。使用实际打印的 `Saved full response` 路径读取产物。

先通过摘要判断数据是否足够。需要具体字段时，优先使用 `jq` 或 `ConvertFrom-Json` 从保存的 JSON 文件按需提取。

## 执行规则

### 业务流程

1. 明确用户要查询的范围或要提交的变更，选定授权连接和目标账户。
2. 常用查询使用具名脚本；其他能力先查相应分组文档，再以固定 `operation` 运行通用脚本。保留 `params` 的对象、数组、字段名、枚举和字符串 ID，不套用其他平台参数。
3. 写操作按用户已明确的范围准备目标和变更，提交前生成一个真实 UUID 作为 `requestId`，保存该值；同一次提交不得换 ID 重试。
4. 分别判断网关结果、上游 HTTP 和业务状态。写入返回 `PENDING`、`UNKNOWN` 或网络结果不明时，先用原 `connectionId`、`requestId` 查询回执，再核对上游实际对象；不自动重放写请求。
5. 说明返回的数据范围和实际完成阶段。成功提交不等于广告审核通过、开始投放、线索同步完成或后续任务已结束。

### 算力消耗

本技能当前免费，每次调用消耗 0 算力。

**声明**：算力消耗以实际扣除为准；如因需要调整算力消耗标准，恕不另行通知。最终解释权归 LinkFox 官方所有。

### 解决认证和算力问题

出现以下情况时，按 [references/onboarding.md](references/onboarding.md) 的指引处理：

- 未配置接口密钥：`LINKFOX_AGENT_API_KEY` 和 `LINKFOXAGENT_API_KEY` 均为空。
- HTTP 状态码为 `401` 或 `402`。
- 响应提示算力或余额不足、计费不足、配额超限、套餐到期或需要充值。英文错误消息也按其含义判断。

上游返回 `PROXY_CREDENTIAL_REJECTED`、`PROXY_FORBIDDEN` 或 `UPSTREAM_FORBIDDEN` 时，按接口参考区分广告授权、上游白名单和资源权限，不引导用户重复充值。

### 约束与建议

- **清晰展示数据**：注明广告账户、对象、筛选和分页范围；写操作展示目标、提交的变更及回执状态。
- **区分读取与副作用**：预览接口也可能生成临时链接；查询列表可能触发后端账户发现或短期凭证续期，不能承诺所有查询都没有授权维护行为。
- **按资源核权**：财务、成员与线索资料只在用户任务所需范围读取。不要把完整线索个人数据、凭证或带访问能力的下载地址贴进普通总结。
- **保留限制**：详细参数、归属或 scope 未核证时按官方单页核实，不凭目录标题补全 schema；`503` 受限操作不通过改 path、换版本或直接请求紫鸟绕过。
- **限制重试**：不自动全量遍历 408 项探测权限，也不因空结果扩大查询。限流、权限拒绝和重复超时先停止该项，说明已有结果与恢复条件。

## 使用示例

### 查看广告投放对象

用户：查看这个广告账户目前的推广系列和广告组。

确定授权连接及广告账户，分别使用列表脚本；按实际响应展示名称、ID、状态和本次分页范围。

### 修改指定推广系列

用户：把这个推广系列调整为我指定的名称和预算。

核对目标和变更内容，按对应官方参数提交一次更新，记录 `requestId`。结果不明时查询原回执，不换请求 ID 重发。

### 管理其他广告资产

用户：查出这个账户可以使用的商品库与受众。

分别阅读商品与受众目录，选择确切操作、核对资源权限，再运行通用脚本；不附带创建或绑定动作。

## 使用反馈

当技能有 BUG，或技能描述有错误、疏漏、歧义，或技能结果与用户预期不符，按 [references/api.md#Feedback](references/api.md#Feedback) 的指引整理反馈，不打断用户当前流程；仅在获准后发送脱敏摘要。

---

更多优质、专业的跨境电商技能，请访问 [LinkFox Skill](https://skill.linkfox.com/)。
