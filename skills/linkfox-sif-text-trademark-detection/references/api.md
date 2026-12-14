# SIF 文本商标检测 接口说明

## 公共规则

### 调用规范

- **请求基础地址**：`LINKFOX_TOOL_GATEWAY` 默认 `https://tool-gateway.linkfox.com`
- **请求方式**：POST, HTTP 超时 150s
- **请求头**（直接调用或编写批量脚本时，必须完整携带以下全部请求头；对应环境变量未设置时传空字符串 `""`）
  - `REQUEST_MODE: skill`
  - `Content-Type: application/json`
  - `User-Agent: LinkFox-Skill/2.0`
  - `Authorization: <api_key>`（`<api_key>` 从环境变量 `LINKFOX_AGENT_API_KEY` 或 `LINKFOXAGENT_API_KEY` 读取，未配置则按 `SKILL.md` 的 **## 解决认证和算力问题** 处理）
  - `SESSION_ID: <env SESSION_ID>`（从环境变量 `SESSION_ID` 透传，未设置传 `""`）
  - `MESSAGE_ID: <env MESSAGE_ID>`（从环境变量 `MESSAGE_ID` 透传，未设置传 `""`）
  - `MODE_ID: <env MODE_ID>`（从环境变量 `MODE_ID` 透传，未设置传 `""`）
  - `APP_NAME: <env APP_NAME>`（从环境变量 `APP_NAME` 透传，未设置传 `""`）

### 响应码基本规则

- **正常响应**: HTTP 状态码为 `200`–`299`，且响应体的 `errcode` 不存在、为 `null`、为空字符串（含纯空白）或为 `200`–`299`（数字或数字字符串）。
- **未正常响应**: HTTP 状态码不属于 `200`–`299`，或响应体的 `errcode` 为非空且不属于 `200`–`299` 的值；`0` 和 `false` 不视为空。
- **认证或用量错误**: HTTP 状态码为 `401` / `402`，按 onboarding.md 的指引处理
- **其他情况**: 依据响应体的 `errmsg` 判断具体原因

### 调用入口

| 动作 | POST 路径 | 入口脚本 | 计费方式 |
|---|---|---|---|
| 文本商标检测 | `/ecDw/trademarkTextDetect` | `ec_dw_trademark_text_detect.py` | 当前 0 算力/次，原价 18 算力/次 |
| 支持法域查询 | `/ecDw/capabilityMetadata` | `ec_dw_capability_metadata.py` | 免费 |
| 文本商标检测字段说明 | `/ecDw/trademarkTextSchema` | `ec_dw_trademark_text_schema.py` | 免费 |

## 接口：文本商标检测

检测商品标题或描述中的商标文字，返回匹配商标、法域、风险等级和匹配证据。

### 调用规范

- 基本规则参考 `公共规则` -> `调用规范`
- **请求地址**：`${LINKFOX_TOOL_GATEWAY}/ecDw/trademarkTextDetect`

### 请求参数

| 参数 | 类型 | 必填 | 默认值 | 说明 |
| --- | --- | --- | --- | --- |
| `productTitle` | string | 与 `productText` 至少传一项 | — | 要检测的商品标题，最多 5,000 个字符。 |
| `productText` | string | 与 `productTitle` 至少传一项 | — | 要检测的商品描述，可包含五点描述等补充文本，最多 50,000 个字符。 |
| `regions` | string[] | 否 | 默认检测范围 | 要检测的法域，填写两位英文字母代码数组，例如 `["US","EM"]`。支持的法域见 [接口：支持法域查询](#接口支持法域查询)。代码不区分大小写，归一去重后最多 20 项。省略或传 `[]` 时不限定法域。 |
| `mode` | string | 否 | `smart` | `smart` 在规则结果基础上按需做智能复核，可调整候选排序和筛选。`fast` 仅使用规则检测，适合快速初筛。 |
| `riskMode` | string | 否 | `balanced` | `smart` 模式的名称级风险榜筛选策略。使用 `fast` 时可省略，实际策略为 `full`。 |
| `limit` | integer | 否 | `100` | 本次最多返回的逐号明细条数，取值 1–500。 |
| `nameLimit` | integer | 否 | `100` | 名称级风险榜最多返回的商标名称数，取值 1–200。 |
| `evidenceLimit` | integer | 否 | `200` | 最多返回多少条匹配证据，取值 1–200。可单独调整。 |
| `includeDead` | boolean | 否 | `true` | 传 `false` 排除已失效商标。申请中或状态未知的商标仍可能返回。 |
| `includeNumberDetails` | boolean | 否 | `true` | 默认展开候选和证据的号码明细，最多 2,000 条。传 `false` 省略嵌套明细，逐号结果仍返回。 |

1. 标题和描述至少提供一项，未填写的字段可省略。填写的文本须非空且首尾无空白。
2. 使用表中的 camelCase 参数名。条数用 JSON 整数，布尔选项用 `true` 或 `false`，法域用数组。

#### 风险榜筛选策略

1. `balanced` 只移除复核判为排除的低风险候选。
2. `strict` 只保留复核通过或风险档为 `high` 的候选。
3. `full` 保留筛选前的候选，返回名称数受 `nameLimit` 限制。

`riskMode` 的筛选作用于名称级风险榜。匹配证据的返回条数由 `evidenceLimit` 控制。



### 响应结构

网关业务结果位于 `data.data`。检测成功且有逐号结果时，脚本生成表格预览。

1. 预览文件的根级 `data` 取 `data.data.data`，每个号码一行。
2. 检测状态、覆盖、版本、截断标记及匹配证据保存到 `dataMeta`。
3. 网关根级状态、请求标识和费用字段保留原路径。

预览文件根级 `columns` 用于渲染表格。脚本根据逐号结果生成表头。字段重名且无法合并时，文件保留网关结构。小响应或 `--inline` 的成功输出使用网关结构。


#### 响应外层字段

| 路径 | 类型 | 说明 |
| --- | --- | --- |
| `errcode` | integer | 外层结果码。成功示例为 `200`。 |
| `errmsg` | string | 外层提示消息。成功示例为 `ok`。 |
| `data.code` | string | 检测服务的业务状态码。成功时为 `OK`。 |
| `data.message` | string | 检测服务的业务消息。 |
| `data.request_id` | string | 检测服务的请求标识。 |
| `upstreamRequestId` | string | 响应外层的检测服务请求标识，取自 `data.request_id`。 |
| `requestId` | string | LinkFox 请求标识，用于定位错误。如网关通过 `X-Request-Id` 响应头提供，也可保存该值。 |

#### 业务字段（`data.data`）

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `detectId` | string | 本次检测标识。 |
| `releaseVersion` | string | 接口发布版本，例如 `v1.0.4`。 |
| `dataVersion` | string | 检测数据版本，例如 `trademark_text_v2.21.2`。 |
| `mode` | string | 实际生效的检测模式，取值为 `smart` 或 `fast`。 |
| `riskMode` | string | 实际生效的风险榜策略，取值为 `balanced`、`strict` 或 `full`。实际为 `fast` 时取 `full`。 |
| `fallbackReason` | string 或 null | `smart` 回退到 `fast` 的原因。未回退时可省略或为 `null`。 |
| `textTrademarkRadar` | integer | 整体风险等级。0 为低风险，1 为待核查，2 为高风险。 |
| `coverage` | object | 本次请求的法域覆盖。 |
| `data` | object[] | 逐号结果。将名称级风险候选与匹配证据按号码展开并去重。 |
| `total` | integer | 截断前匹配的逐号记录总数。 |
| `dataTruncated` | boolean | 逐号明细因 `limit` 截断时为 `true`。本次实际返回的条数取 `data.length`。 |
| `riskCandidates` | object[] | 名称级风险榜。同名商标合并为一条。 |
| `matchedEvidence` | object[] | 供人工复核的匹配证据，使用与风险候选相同的基础字段。 |
| `riskCandidatesTruncated` | boolean | 名称级风险榜是否被截断。 |
| `matchedEvidenceTruncated` | boolean | 证据榜是否因 `evidenceLimit` 截断。 |

#### 覆盖字段（`data.data.coverage`）

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `requestedRegions` | string[] | 归一化后的请求法域。传入 `EU` 时返回 `EM`。 |
| `supportedRegions` | string[] | 请求范围内支持文本检测的法域。 |
| `profileOnlyRegions` | string[] | 请求范围内仅提供商标注册资料的法域。 |
| `uncoveredRegions` | string[] | 请求范围内缺少数据覆盖的法域。 |
| `covered` | boolean | 请求法域内至少有一项支持文本检测或提供注册资料时为 `true`。判断文本覆盖需查看 `supportedRegions`。 |
| `note` | string | 本次覆盖或全法域回退说明。 |

#### 逐号结果（`data.data.data[]`）

风险榜和证据榜按号码展开并去重，按 `score` 降序返回。同分时 `risk` 优先于 `evidence_only`，随后按匹配层级和稳定的号码顺序排序。关闭 `includeNumberDetails` 时仍返回逐号数组。

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `trademarkName` | string | 商标名称。 |
| `holder` | string 或 null | 当前号码的权利人。德国记录会尝试去除名称中的地址和附注。 |
| `registrationNumber` | string 或 null | 当前注册号或派生号。按字符串处理以保留前导零。 |
| `applicationNumber` | string 或 null | 当前号码对应的申请号。 |
| `score` | integer | 名称级风险分，通常为 1–5，低风险通用词可为 0。 |
| `highestModeScore` | integer | 兼容评分，当前与 `score` 同值。 |
| `isFamous` | boolean 或 null | 知名品牌代理标记。 |
| `isAmazonBrand` | boolean 或 null | Amazon 品牌代理标记，依据现行校准集合。 |
| `isCompatibility` | boolean 或 null | 强兼容、替代或适配语境为 `true`。无法确认时为 `null` 或缺省。 |
| `isCommonSense` | boolean 或 null | 通用词标记，用于标识通用或低信号词。 |
| `isActiveHolder` | null | 权利人有效性暂未提供，返回 `null` 或省略。 |
| `trademarksStatus` | string | 同名商标的汇总状态，依次优先取 `active`、`pending`、`ended`、`unknown`。 |
| `regionStatus` | string | 当前注册号或派生号在对应法域的状态。无实际英国记录时，GB 派生号可能继承 EU 或 WO 来源号的状态。 |
| `niceClass` | object[] | 当前号码的尼斯分类。 |
| `originalTextMatches` | string[] | 原文命中片段列表。 |
| `region` | string | 当前号码所属法域，欧盟返回 `EM`。 |
| `riskLevel` | string | 风险档，取值为 `high`、`medium` 或 `low`。 |
| `matchTier` | string | 匹配层级，取值为 `full`、`phrase`、`token` 或 `fuzzy`。 |
| `matchedText` | string | 归一化命中词或词组。 |
| `riskVisibility` | string | 榜单归属。`risk` 为风险榜，用于风险判断。`evidence_only` 仅供核对匹配证据。 |

例如，`limit=10`、`total=1033`、`dataTruncated=true` 表示共匹配 1033 条，本次返回 10 条。单次最多返回 500 条，当前接口不提供分页或游标。

#### 名称级候选与匹配证据（`data.data.riskCandidates[]`、`data.data.matchedEvidence[]`）

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `trademarkName` | string | 商标名称。 |
| `holder` | string | 权利人。 |
| `riskLevel` | string | 风险档，取值为 `high`、`medium` 或 `low`。 |
| `score` | integer | 名称级风险分，通常为 1–5，低风险通用词可为 0。 |
| `highestModeScore` | integer | 兼容评分，当前与 `score` 同值。 |
| `matchTier` | string | 匹配层级，取值为 `full`、`phrase`、`token` 或 `fuzzy`。 |
| `matchedText` | string | 归一化命中词或词组。 |
| `originalTextMatches` | string[] | 原文命中片段列表。 |
| `region` | string | 代表记录的法域，欧盟返回 `EM`。 |
| `trademarksStatus` | string | 同名商标的汇总状态。 |
| `regionStatus` | string | 名称级结果的法域状态，当前与 `trademarksStatus` 同源。单个号码的状态见逐号结果。 |
| `registrationNumber` | string | 代表注册号。 |
| `applicationNumber` | string | 代表申请号。 |
| `registrationNumbers` | string[] | 同名候选下的注册号清单。 |
| `numberCount` | integer | 同名候选关联的号码总数。 |
| `niceClass` | object[] | 尼斯分类。 |
| `isFamous` | boolean 或 null | 知名品牌代理标记。 |
| `isAmazonBrand` | boolean 或 null | Amazon 品牌代理标记，依据现行校准集合。 |
| `isCompatibility` | boolean 或 null | 强兼容、替代或适配语境为 `true`。无法确认时为 `null` 或缺省。 |
| `isCommonSense` | boolean 或 null | 通用词标记，用于标识通用或低信号词。 |
| `isActiveHolder` | null | 权利人有效性暂未提供，返回 `null` 或省略。 |
| `applicationNumbers` | string[] | 同名候选关联的申请号列表。 |
| `statusCounts` | object | 按法律状态分组的号码计数。 |
| `statusSummary` | string | 号码状态摘要。 |
| `regions` | string[] | 同名候选涉及的法域，欧盟返回 `EM`。 |
| `ownerDistribution` | object[] | 权利人分布，含权利人、数量和占比。 |
| `ownerCount` | integer | 权利人数。 |
| `liveRegistrationCount` | integer | 有效号码数。 |
| `mixedOwners` | boolean | 同名候选是否涉及多个权利人。 |
| `niceClassDistribution` | object[] | 尼斯分类分布，含分类代码、数量和占比。 |
| `numberDetails` | object[] | 默认返回号码明细。传 `includeNumberDetails: false` 时省略。 |

#### 号码明细字段（`data.data.riskCandidates[].numberDetails[]`、`data.data.matchedEvidence[].numberDetails[]`）

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `region` | string | 号码所属法域，欧盟返回 `EM`。 |
| `registrationNumber` | string | 当前条目的号码，类型由 `numberType` 标明。 |
| `numberType` | string | 号码类型，例如 `registered` 表示注册号。 |
| `status` | string | 当前号码的状态。 |
| `applicationNumber` | string 或 null | 当前号码的申请号。 |
| `holder` | string 或 null | 当前号码的权利人。没有对应英国注册记录时，GB 派生号可沿用其欧盟或 WO 来源号的权利人。 |
| `statusLabel` | string | 当前号码的可读状态标签。 |
| `niceClass` | object[] | 当前号码的尼斯分类。没有对应英国注册记录时，GB 派生号可沿用其欧盟或 WO 来源号的尼斯分类。 |

号码按字符串处理，保留前导零。`numberCount` 表示候选关联的号码总数。

### 响应码规则

#### 基础规则

- 上游 HTTP 非 `2xx` 时，对应状态码作为 `errcode` 返回，`errmsg` 只包含安全错误码与上游请求标识，不含上游原文。
- 参数或类型错误返回 `errcode=400`。鉴权错误按实际状态和消息处理。
- HTTP 200 也可能返回业务失败，例如 `errcode=30001`。读取 `errmsg` 和可用的请求标识。

#### 业务规则

| 情况 | 表现 | 计费 |
|---|---|---|
| 正常检测 | `mode` 返回实际生效模式，`fallbackReason` 可为空或省略 | 当前 0 算力/次 |
| 智能复核异常后规则回退 | HTTP 200，`mode=fast`、`riskMode=full`、`fallbackReason` 非空 | 当前 0 算力/次 |
| 检测成功，目标法域未覆盖 | HTTP 200，`coverage` 标注未覆盖 | 当前 0 算力/次 |
| 空结果 | HTTP 200，`data`、`riskCandidates` 和 `matchedEvidence` 为空 | 当前 0 算力/次 |
| 参数、鉴权或真实失败 | 非 200 `errcode` 或业务失败 | 免扣 |
| 连接中断或网关未提供可确认结果 | 脚本记录 `outcomeUnknown=true` | 费用待核对，等用户明确要求后再重检 |

脚本完整保存成功响应。失败时保存安全摘要，包含可用的状态、业务码及请求标识。

### 费用与缓存解释

- 文本商标检测当前为 0 算力/次，原价 18 算力/次。字段说明查询免费。
- LinkFox 账本记录用户实际费用。
- 失败不返回成本头。
- 同一会话内优先复用已展示结果。脚本每次新检测直接调用网关。用户明确要求重检时按当时的价格处理。

### 响应示例

按实测响应结构节选，商标名称与编号为示例。

```json
{
  "errcode": 200,
  "errmsg": "ok",
  "upstreamRequestId": "req_example_detect",
  "data": {
    "code": "OK",
    "message": "success",
    "request_id": "req_example_detect",
    "data": {
      "detectId": "example-detect-id",
      "releaseVersion": "v1.0.4",
      "dataVersion": "trademark_text_v2.21.2",
      "mode": "fast",
      "riskMode": "full",
      "textTrademarkRadar": 2,
      "coverage": {
        "requestedRegions": [
          "EM"
        ],
        "supportedRegions": [
          "EM"
        ],
        "profileOnlyRegions": [],
        "uncoveredRegions": [],
        "covered": true,
        "note": "仅返回请求法域命中的证据行"
      },
      "data": [
        {
          "trademarkName": "EXAMPLE",
          "registrationNumber": "0123456",
          "applicationNumber": "0678901",
          "holder": "Example Brands LLC",
          "region": "EM",
          "regionStatus": "active",
          "trademarksStatus": "active",
          "score": 5,
          "highestModeScore": 5,
          "riskVisibility": "risk"
        }
      ],
      "total": 1,
      "dataTruncated": false,
      "riskCandidates": [
        {
          "trademarkName": "EXAMPLE",
          "riskLevel": "high",
          "numberCount": 1,
          "registrationNumbers": [
            "0123456"
          ],
          "applicationNumbers": [
            "0678901"
          ],
          "numberDetails": [
            {
              "registrationNumber": "0123456",
              "applicationNumber": "0678901",
              "region": "EM",
              "holder": "Example Brands LLC",
              "numberType": "registered",
              "status": "live",
              "statusLabel": "active",
              "niceClass": [
                {
                  "code": "25",
                  "full_name": "Clothing"
                }
              ]
            }
          ]
        }
      ],
      "matchedEvidence": [
        {
          "trademarkName": "EXAMPLE",
          "matchedText": "EXAMPLE",
          "region": "EM"
        }
      ],
      "riskCandidatesTruncated": false,
      "matchedEvidenceTruncated": false
    }
  }
}
```

### curl 示例

```bash
curl --location "${LINKFOX_TOOL_GATEWAY:-https://tool-gateway.linkfox.com}/ecDw/trademarkTextDetect" \
  --header "Authorization: $LINKFOX_AGENT_API_KEY" \
  --header 'Content-Type: application/json' \
  --header 'User-Agent: LinkFox-Skill/2.0' \
  --data '{"productTitle":"Nike Air Max Running Shoes","regions":["US"]}'
```

## 接口：文本商标检测字段说明

返回文本商标检测的输入、输出字段说明及支持的法域。

### 调用规范

- 请求地址为 `${LINKFOX_TOOL_GATEWAY}/ecDw/trademarkTextSchema`。请求方式、认证及响应码沿用公共规则。

### 请求参数

无需业务入参。请求体可省略或传 JSON 对象 `{}`。发起文本检测时，使用本文检测参数表中的 LinkFox 参数名及默认值。

### 响应结构

以下示例按字段说明接口的实测响应结构节选。

```json
{
  "errcode": 200,
  "errmsg": "ok",
  "upstreamRequestId": "req_example_schema",
  "data": {
    "code": "OK",
    "message": "success",
    "request_id": "req_example_schema",
    "data": {
      "release_version": "v1.0.4",
      "data_version": "trademark_text_v2.21.2",
      "input_fields": [{"name": "product_title", "comment": "要检测的商品标题"}],
      "output_contract": {"version": "business_compact_v2"},
      "candidate_fields": [{"name": "trademarkName", "comment": "商标名称"}],
      "data_fields": [{"name": "regionStatus", "comment": "当前号码的状态"}],
      "number_detail_fields": [{"name": "numberType", "comment": "当前号码的类型"}],
      "supported_regions": ["<法域代码>"],
      "profile_only_regions": []
    }
  }
}
```

### 响应字段

| 路径 | 类型 | 说明 |
| --- | --- | --- |
| `data.data.asset` | string | 字段说明对应的数据资产标识。 |
| `data.data.asset_code` | string | 对应的数据资产编码。 |
| `data.data.description` | string | 文本商标检测的用途和结果说明。 |
| `data.data.release_version` | string | 接口发布版本，例如 `v1.0.4`。 |
| `data.data.data_version` | string | 检测数据版本。 |
| `data.data.required_filters` | string[] | 检测服务的输入条件说明。 |
| `data.data.input_fields` | object[] | 输入字段定义。每项包含 `name` 字段名和 `comment` 字段含义。 |
| `data.data.input_aliases` | object | 输入字段与兼容名称的映射。 |
| `data.data.output_contract` | object | 输出结构说明和契约版本 `version`，包含主要业务字段的用途。 |
| `data.data.smart_mode` | object | 智能检测模式及默认策略说明。 |
| `data.data.risk_calibration` | object | 风险档校准的版本和规则说明。 |
| `data.data.risk_ranking` | object | 风险榜排序的版本和规则说明。 |
| `data.data.candidate_fields` | object[] | 名称候选和匹配证据的字段定义。每项包含 `name` 和 `comment`。 |
| `data.data.data_fields` | object[] | 逐号结果的字段定义。 |
| `data.data.number_detail_fields` | object[] | 号码级明细的字段定义。每项包含 `name` 和 `comment`。 |
| `data.data.limits` | object | 检测服务的输入和输出上限。 |
| `data.data.profile_hydration` | object | 候选注册资料的补充说明。 |
| `data.data.brand_dictionary` | object | 品牌标记的资料来源和适用范围。 |
| `data.data.supported_regions` | string[] | 支持文本检测的法域。 |
| `data.data.profile_only_regions` | string[] | 仅提供商标注册资料的法域。 |
| `data.data.region_coverage` | object[] | 各法域的覆盖状态说明。 |
| `data.data.unsupported_regions` | string[] | 未覆盖的法域列表。 |
| `data.data.data_sources` | string[] | 数据来源名称。 |
| `data.data.not_supported` | string | 数据覆盖限制说明。 |
| `data.data.scope_note` | string | 检测范围和结果使用说明。 |

在 `region_coverage[]` 中，可按 `region` 查找法域，通过 `status` 和可选的 `note` 查看覆盖说明。

字段说明保留检测服务提供的字段名和默认值描述。通过 LinkFox 发起检测时，以本文的参数表为准，例如 `productTitle`、`productText` 以及默认上限 `limit=100`、`nameLimit=100`、`evidenceLimit=200`。

### 响应码规则

状态判定沿用公共规则。

## 接口：支持法域查询

### 调用规范

- 请求地址为 `${LINKFOX_TOOL_GATEWAY}/ecDw/capabilityMetadata`。请求方式、认证及响应码沿用公共规则。
- 每次查询为实时请求（免费 0 算力），脚本调用：`python scripts/ec_dw_capability_metadata.py [--capability-code detect_trademark_text] [--inline]`。

### 请求参数

| 参数 | 类型 | 必填 | 默认值 | 说明 |
| --- | --- | --- | --- | --- |
| `capabilityCode` | string | 是 | — | 能力编码（2–64 位小写字母、数字或下划线，以小写字母开头）。文本商标检测传 `detect_trademark_text`。 |

### 响应结构

```json
{
  "errcode": 200,
  "errmsg": "ok",
  "upstreamRequestId": "req_example_metadata",
  "costToken": 0,
  "originalCostToken": 0,
  "data": {
    "capabilityCode": "detect_trademark_text",
    "regions": [
      {
        "value": "<法域代码>",
        "label": "<法域名称>",
        "description": "<法域说明>",
        "aliases": []
      }
    ]
  }
}
```

### 响应字段

| 路径 | 类型 | 说明 |
| --- | --- | --- |
| `errcode` | integer | 外层结果码，成功为 `200`。 |
| `errmsg` | string | 外层提示消息，成功为 `ok`。 |
| `upstreamRequestId` | string | 上游请求标识。 |
| `costToken` | integer | 本次扣费算力，免费固定为 `0`。 |
| `originalCostToken` | integer | 原价算力，免费固定为 `0`。 |
| `data.capabilityCode` | string | 本次查询的能力编码。 |
| `data.regions` | object[] | 当前支持的法域列表。 |
| `data.regions[].value` | string | 两位英文字母法域代码，可用于 `trademarkTextDetect` 的 `regions` 入参。 |
| `data.regions[].label` | string | 法域中文名称。 |
| `data.regions[].description` | string | 法域范围说明。 |
| `data.regions[].aliases` | string[] | 兼容的法域代码列表（可能为空数组）。 |

### curl 示例

```bash
curl --location "${LINKFOX_TOOL_GATEWAY:-https://tool-gateway.linkfox.com}/ecDw/capabilityMetadata" \
  --header "Authorization: $LINKFOX_AGENT_API_KEY" \
  --header 'Content-Type: application/json' \
  --header 'User-Agent: LinkFox-Skill/2.0' \
  --data '{"capabilityCode":"detect_trademark_text"}'
```

### 响应码规则

状态判定沿用公共规则。

## Feedback

> 该接口与上方工具接口不同，**请勿混用两个基础地址**。

- **POST** `https://skill-api.linkfox.com/api/v1/public/feedback`
- **请求内容类型**：`Content-Type: application/json`

```json
{
  "skillName": "linkfox-sif-text-trademark-detection",
  "sentiment": "<可选项: POSITIVE / NEUTRAL / NEGATIVE>",
  "category": "<可选项: BUG / COMPLAINT / SUGGESTION / OTHER>",
  "content": "<反馈内容>"
}
```
