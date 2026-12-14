---
name: linkfox-sif-text-trademark-detection
description: 检测商品标题或描述中的商标文字，支持按法域和模式筛查，返回匹配商标、风险等级和匹配证据，可查看权利人及注册号明细。
---

# SIF 文本商标检测

## 适用范围

### 适用

把用户提供的商品标题、描述或五点卖点提交给 SIF 文本商标检测，按返回顺序展示逐号结果和匹配证据。只使用用户明确提供的文本和条件，不替用户补写商品文案或臆断法域。

用户查询支持法域时，免费调用「支持法域查询」；查询输入、输出字段说明或数据版本时，调用「文本商标检测字段说明」。

**场景速查**

| 用户表达 | 查询场景 |
|---|---|
| 查这个标题有没有商标风险 | 用 `productTitle` 提交标题，展示逐号检测结果。 |
| 帮我扫一下这段描述里的商标 | 用 `productText` 提交描述，标题和描述至少提供一个。 |
| 只看美国站的商标 | 传 `regions:["US"]`，法域覆盖以响应 `coverage` 为准。 |
| 用快速模式再跑一次 | 显式传 `mode:"fast"`，发起新检测。 |
| 查看匹配商标的号码、法域和状态 | 读取逐号结果，每行按当前号码展示。 |
| 支持哪些法域 | 免费调用「支持法域查询」（`ec_dw_capability_metadata.py`）；查字段说明可用「文本商标检测字段说明」。 |

## 前置条件

**先确定输入**。`productTitle` 与 `productText` 至少提供一项，未填写的字段可省略。填写的文本须非空且首尾无空白。标题最多 5,000 个字符，描述最多 50,000 个字符。五点卖点可合并进描述。

**再确定条件**。指定法域时传两位英文字母代码数组，支持的法域通过 [支持法域查询](references/api.md#接口支持法域查询) 获取。省略 `regions` 或传 `[]` 时不限定法域。常规筛查用默认 `smart`，快速初筛可选 `fast`。

完整参数、响应字段与错误码见 [接口说明](references/api.md)。

## 检测流程

1. 同一次检测或补看详情优先复用本会话的结果，用户明确要求重检时再发起新请求。
2. 按接口说明准备标题与描述。用户未指定法域时省略 `regions`。
3. 运行入口脚本一次，检查网关与业务状态。需要更多细节时读取已保存文件。
4. 检测成功后，按[检测结果展示](#检测结果展示)回复用户。
   1. 预览文件的根级 `data` 是本次返回的逐号记录。`dataMeta` 包含整体风险、覆盖、匹配总数 `total` 和截断标记 `dataTruncated`。读取原响应时，这些业务字段在 `data.data`。
   2. 「商标整体状态」是同名商标的汇总状态。「当前号码状态」对应这一行的号码。解读英国派生号时，提示其状态可能继承自 EU 或 WO 来源号。
5. 候选和证据默认带 `numberDetails`。需要精简嵌套明细时传 `includeNumberDetails:false`，逐号表格照常返回。
6. 按会话语言说明实际覆盖及检测状态。空结果标明覆盖范围。失败时显示安全错误和请求标识，然后停止。

### 检测结果展示

常规检测成功后，回复只包含以下三部分。重点命中仅统计本次返回的逐号记录。网关地址、调用参数和请求标识仅在用户明确要求核对执行细节时提供。

1. **检测结果**。用一两句话说明检测了哪段商品文本、实际覆盖的法域和整体风险。整体风险取 `textTrademarkRadar`（0 低风险、1 待核查、2 高风险）。目标法域未覆盖时，先说明覆盖限制。可附本次返回的风险候选名称数。逐号匹配总数取 `total`。
2. **重点命中**。从 `riskVisibility=risk` 的记录中按 `trademarkName` 合并同名商标，按 `riskLevel` 从高到低列出最多 3 个，展示「商标名称、风险等级、本次涉及号码数」。每个商标的号码按法域和注册号或派生号去重。`evidence_only` 仅供核对证据。确认文本覆盖且名称级风险榜为空时，写明「本次覆盖范围内未发现风险候选」。
3. **逐号明细**。用一句话结束答复。若 `dataTruncated=true`，写「共匹配 T 条，本次展示 N 条，详见任务产出中的 `文件名.json`。」T 取 `total`，N 取逐号数组长度。未截断时只写本次记录数和文件名。从脚本输出的 `Saved full response:` 行提取真实文件名。该行和完整路径仅供平台定位文件，勿复制到回复或附在文末。

### 法域与检测状态

| 响应情况 | 中文示例 | English example |
|---|---|---|
| `supportedRegions` 有 US，`uncoveredRegions` 有 JP | 本次文本检测覆盖美国，日本未覆盖。 | This text check covered the US. Japanese marks were outside its coverage. |
| `profileOnlyRegions` 有 RU | 俄罗斯仅有注册资料可查。 | Only registration records are available for Russia. |
| 仅请求 JP 且响应回退至全法域 | 日本未覆盖。以下是其他法域的参考候选。 | Japanese marks were outside the coverage. The results from other jurisdictions are for reference. |
| 覆盖 US 且风险榜为空 | 在本次美国文本覆盖范围内未发现风险候选。 | No candidates were found within this check’s US coverage. |

1. 用 `coverage` 的法域列表确认覆盖，用 `coverage.note` 确认回退。响应缺少覆盖信息时说明范围未知。
2. 返回 `mode=fast` 且 `fallbackReason` 非空时，在检测结果中说明已完成规则检测及回退原因。
3. 请求失败时引用响应提供的安全错误及请求标识。连接中断等结果未知时提示「检测结果未知，费用待核对」或 “The outcome is unknown. Check the billing record.” 等待用户明确要求后再发起新请求。

## 执行方式

- **直接调用接口**：端点、完整参数、响应和错误码见 `references/api.md`。
- **脚本调用（推荐）**：`python scripts/ec_dw_trademark_text_detect.py '<JSON 参数>' [--inline]`，也支持 `--params-file`。
- **支持法域查询（免费）**：运行 `python scripts/ec_dw_capability_metadata.py [--inline]`（默认 `capabilityCode="detect_trademark_text"`）。
- **文本商标检测字段说明（免费）**。运行 `python scripts/ec_dw_trademark_text_schema.py [--inline]`，无需业务参数。

### 输出策略

- 保存完整成功响应或脱敏失败摘要，目标路径为 `<cwd>/linkfox/<YYYY-MM-DD>/<session>/data/linkfox-sif-text-trademark-detection-<timestamp>.json`。`<session>` 优先取环境变量 `SESSION_ID`。当前目录不可写时报错。
- 响应体不超过 8 KB：保存后将完整网关响应打印到标准输出。
- 响应体超过 8 KB：保存后标准输出只展示摘要，包括顶层字段、常见计数、最大列表字段长度和前 3 条样本。
- 添加 `--inline` 可完整打印网关响应。
- 退出码：`0` 成功；`1` 本地参数或输出错误；`2` 网关或业务失败，响应仍已保存。

先通过摘要判断数据是否足够，需要具体字段时用 `jq` 从保存的 JSON 按需提取，避免整份响应进入上下文。

## 执行规则

### 算力消耗

1. 文本商标检测当前为 0 算力/次，原价 18 算力/次。空结果、降级后成功及目标法域未覆盖的成功检测均使用当前价格。
2. 支持法域查询与文本商标检测字段说明均免费（0 算力）。参数错误、鉴权失败或检测失败免扣。
3. 按网关实际扣除记录展示费用。出现非零扣费时，保留请求标识供核对。

### 解决认证和算力问题

出现以下情况时，按 `references/onboarding.md` 的指引处理：

- 未配置接口密钥：`LINKFOX_AGENT_API_KEY` 和 `LINKFOXAGENT_API_KEY` 均为空。
- 响应状态码为 `401` 或 `402`。
- 响应提示算力或余额不足、计费不足、配额超限、套餐到期或需要充值。英文错误消息也按其含义判断。

### 约束与建议

- **辅助筛查的边界**：风险榜、风险档和匹配证据仅供人工复核，不构成法律意见或侵权结论；空结果不证明可以自由使用该名称。
- **保留原始顺序**：按逐号数组顺序展示，保留同名的不同号码。风险档 `high`／`medium`／`low` 与匹配层级 `full`／`phrase`／`token`／`fuzzy` 分别展示，不换算成概率。
- **按实际字段展示**。名称、权利人、号码、法域和分类以当前行的返回值为准。
- **反馈脱敏**：反馈遵守用户授权范围，仅发送问题摘要，不包含密钥、上游凭据、商品全文或原始业务行。

## 使用示例

### 查询当前支持的法域（免费）

```bash
python scripts/ec_dw_capability_metadata.py --inline
```

默认查询 `capabilityCode="detect_trademark_text"`，从返回结果的 `data.regions` 读取当前支持的法域后再按需填入 `regions` 入参。

### 只检标题

```bash
python scripts/ec_dw_trademark_text_detect.py '{"productTitle":"Nike Air Max Running Shoes"}'
```

### 标题与描述一起检，只看美国站

```bash
python scripts/ec_dw_trademark_text_detect.py '{"productTitle":"Wireless Earbuds Pro","productText":"Bluetooth 5.3 sport earphones with charging case","regions":["US"]}'
```

实际使用时替换为用户自己的商品文案；描述较长时用 `--params-file` 传入 UTF-8 JSON 文件，避免命令行转义。

### 查看完整结果

查看本次返回的完整响应时，优先读取已保存的 JSON。首次调用也可用 `--inline` 打印全部返回字段：

```bash
python scripts/ec_dw_trademark_text_detect.py '{"productTitle":"..."}' --inline
```

## 使用反馈

当技能有BUG，或技能描述有错误/疏漏/歧义/表述模糊，或技能结果与用户预期不符，或用户表达不满/赞扬，或发现其他可改进之处时，按 `references/api.md#Feedback` 的指引反馈，不要打断用户当前流程。

---

更多优质、专业的跨境电商技能，请访问 [LinkFox Skill](https://skill.linkfox.com/)。
