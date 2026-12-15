# SIF 图形商标检测 接口说明

## 通用调用规范

调用 LinkFox HTTP 接口时，在请求头中携带 `REQUEST_MODE: skill`。预签名 OSS `PUT` 上传为第三方直传，不携带该头。

## 公共规则

### 调用规范

- **请求基础地址**：`LINKFOX_TOOL_GATEWAY` 默认 `https://tool-gateway.linkfox.com`
- **请求方式**：`POST`，HTTP 超时 150s（OSS PUT 上传超时 120s）
- **请求头**（直接调用或编写批量脚本时，必须完整携带以下全部请求头；对应环境变量未设置时传空字符串 `""`）
  - `REQUEST_MODE: skill`
  - `Content-Type: application/json`
  - `User-Agent: LinkFox-Skill/2.0`
  - `Authorization: <api_key>`（从环境变量 `LINKFOX_AGENT_API_KEY` 或 `LINKFOXAGENT_API_KEY` 读取，仅独立外部环境缺失凭据或鉴权失败时按 [onboarding.md](onboarding.md) 处理）
  - `SESSION_ID: <env SESSION_ID>`（从环境变量 `SESSION_ID` 透传，未设置传 `""`）
  - `MESSAGE_ID: <env MESSAGE_ID>`（从环境变量 `MESSAGE_ID` 透传，未设置传 `""`）
  - `MODE_ID: <env MODE_ID>`（从环境变量 `MODE_ID` 透传，未设置传 `""`）
  - `APP_NAME: <env APP_NAME>`（从环境变量 `APP_NAME` 透传，未设置传 `""`）

### 响应码基本规则

- **正常响应**：HTTP 状态码为 `200`–`299`，且响应体顶层 `errcode` 不存在、为 `null`、为空字符串（含纯空白）或为 `200`–`299`（数字或数字字符串）。
- **未正常响应**：HTTP 状态码不属于 `200`–`299`，或顶层 `errcode` 为非空且不属于 `200`–`299`；`0` 和 `false` 不视为空。
- **认证或用量错误**：网关 HTTP `401` / `402` 且 `errmsg` 不带“第三方异常：”前缀时，按 [onboarding.md](onboarding.md) 指引处理；HTTP `200`、`errcode` 为 `401` / `402` / `403` 且 `errmsg` 以“第三方异常：”开头时，属平台数仓凭据、权益或额度异常，联系管理员，严禁引导用户充值或重配个人密钥。
- **其他情况**：按各接口业务规则与下方 [错误码速查](#错误码速查) 判断。

### 调用入口

| 动作 | POST 路径 | 入口脚本 | 计费方式 |
| --- | --- | --- | --- |
| 图形商标检测 | `/ecDw/trademarkGraphicDetect` | `scripts/ec_dw_trademark_graphic_detect.py` | 当前 0 算力/次，原价 18 算力/次 |
| 支持法域查询 | `/ecDw/capabilityMetadata` | `scripts/ec_dw_capability_metadata.py` | 免费（0 算力） |
| 本地图片上传预签名 | `/oss/file/presignedPut` | `scripts/upload_image.py` | 免费 |

## 接口：图形商标检测

### 调用规范

- 基本规则参考 `公共规则` -> `调用规范`
- **请求地址**：`${LINKFOX_TOOL_GATEWAY}/ecDw/trademarkGraphicDetect`
- **脚本调用**：在可写工作区根目录执行 `python3 <skill_dir>/scripts/ec_dw_trademark_graphic_detect.py '<JSON 参数>' [--inline] [--no-cache]`；使用 `--params-file` 时，UTF-8 JSON 须为不超过 22 MiB 的普通文件。

### 请求参数

| 参数 | 类型 | 必填 | 默认值 | 说明 |
| --- | --- | --- | --- | --- |
| `imageUrl` | string | 与 `imageBase64` 二选一 | — | 上游可访问的 HTTP(S) URL，长度 8–4096，首尾无空白，不含用户凭据。本地不做 DNS 或可达性探测。 |
| `imageBase64` | string | 与 `imageUrl` 二选一 | — | 裸 Base64 或 MIME data-URL，长度 16–20,971,520，首尾无空白。 |
| `topNumber` | integer | 否 | `5` | 返回候选数量，取值 1–100。 |
| `productTitle` | string | 否 | — | 可选商品标题，作为软提示。传入时长度 1–4096，首尾无空白。 |
| `trademarkName` | string | 否 | — | 可选疑似商标名称，作为软提示。传入时长度 1–4096，首尾无空白。 |
| `regions` | string | 否 | `US` | 逗号分隔的两位英文字母代码，每段无空白；省略、传 `null`、空字符串或纯空白时默认检索美国（`US`）。支持的法域见 [接口：支持法域查询](#接口支持法域查询)。传入未开放法域会被上游在计费前拒绝（400）。 |
| `enableLocalizing` | boolean | 否 | `false` | 开启时保留全图召回，再增量追加最多 3 个局部框的候选，按 `bid` 全局去重。 |
| `enableRadar` | boolean | 否 | `true` | 对前 5 条候选执行 Decision 重排和风险复核，失败时回退到阈值风险。 |

| 图片来源 | 支持格式 |
| --- | --- |
| 公网 URL 或本地上传 | PNG、JPEG（`.jpg` 或 `.jpeg`）、WebP、GIF |
| Base64 | PNG、JPEG、WebP |

上传脚本在本地拒绝 HEIC，检测脚本也会在发送前拒绝能从 URL 路径、MIME 或 Base64 文件头识别的 HEIC，退出码为 1。请先转成 JPEG、PNG 或 WebP。

#### 脚本选项与运行约定

| 选项 / 约定 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| JSON 参数 / `--params-file` | JSON object / path | 二选一 | 顶层必须为 JSON 对象，拒绝未知字段；`--params-file` 须为不超过 22 MiB 的普通 UTF-8 文件。 |
| `--inline` | CLI flag | 否 | 强制全量打印到标准输出，同时仍保存完整 JSON 文件。 |
| `--no-cache` | CLI flag | 否 | 跳过本地缓存读取与写入，直接发起实时请求。 |
| 24 小时缓存 | 本地行为 | 默认启用 | 位于 `<cwd>/linkfox/.cache/linkfox-sif-trademark-graphic-detection/`，仅缓存 HTTP 200 且 `data` 为列表的正常响应；命中时附 `_cache.hit=true`，原 Key 不写入缓存。 |
| 会话目录 | path | 自动 | 固定使用当前工作区目录的 `<cwd>/linkfox/<YYYY-MM-DD>/<session>/data/`；禁止写入 `/tmp`，目录不可写时在请求前本地报错（退出码 `1`）。 |

### 响应结构

网关返回睿观兼容的扁平响应。根级 `data[]` 为候选列表，根级 `columns[]` 为列表列配置，`type="tableListWorkbenches"` 可用于渲染工作台表格。

| 路径 | 类型 | 说明 |
| --- | --- | --- |
| `errcode` | integer | 外层结果码，成功为 `200`。 |
| `errmsg` | string | 外层提示消息，成功为 `ok`。 |
| `detectId` | string | 本次检测追踪标识。 |
| `radarResult` | string | 综合风险，取候选最高档：`high_risk` 高风险、`medium_risk` 中风险、`low_risk` 低风险、`unknown` 无法判定；无候选时可为空。 |
| `total` | integer | 根级候选总数。`total=0` 表示“本次未召回候选”，不得表述为“无商标”或“无侵权风险”。 |
| `boundingBoxCount` | integer | 增量定位框数量（0–3）。 |
| `type` | string | 表格渲染类型，固定为 `tableListWorkbenches`。 |
| `columns` | object[] | 工作台表格列定义。 |
| `data` | object[] | 候选商标列表，按返回顺序展示；元素字段见下表。 |
| `originalCostToken` | integer | 原价算力（18）；实际扣费以响应头 `X-Cost-Token` 为准。 |

#### data[*] 候选明细

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `bid` | string | 商标唯一标识。 |
| `image` | string | 候选图样短期签名链接，约 90 天有效，以链接 `Expires` 为准。 |
| `similarity` | number | 视觉排序分，仅供人工复核，不构成法律结论。 |
| `subRadarResult` | string | 单候选风险档（`high_risk` / `medium_risk` / `low_risk` / `unknown`）。 |
| `trademarkName` | string | 商标名称。 |
| `applicantName` | string | 权利人名称。 |
| `registrationOfficeCode` | string | 受理局代码；欧盟受理局统一返回 `EM`。EU 覆盖部分可编码单图快照，非美国法域尚未做等量量化评估。 |
| `applicationNumber` | string | 申请号。 |
| `registrationNumber` | string | 注册号。 |
| `tradeMarkStatus` | string | 商标状态，常见值 `Registered`（已注册）、`Filed`（已提交申请）、`Ended`（已终止），也可能为空或保留源系统值。 |
| `niceClassName` | string | 尼斯分类名称（逗号分隔）。 |
| `niceClass` | object[] | 尼斯分类明细（含 `code`、`name`）。 |
| `applicationDate` | string | 申请日期。 |
| `registrationDate` | string | 注册日期。 |
| `boundingBox` | string | 局部定位框像素坐标 `x0,y0,x1,y1`，全图候选可为空。 |

### 响应码规则

#### 基础规则

- 基本规则参考 `公共规则` -> `响应码基本规则`。

#### 业务规则

- `HTTP 200` 且 `data` 为 `null`、`total=0` 视为合法零候选成功，不写入本地缓存。
- 仅当 HTTP `200`、`errcode` 为 `401` / `402` / `403`、`errmsg` 以“第三方异常：”开头三项同时满足时，属服务端数仓凭据、权益或额度异常，联系管理员并附脱敏诊断标识，严禁引导用户充值或重配个人密钥。
- 连接中断或读响应超时记录 `_http_status=null` 与 `outcomeUnknown=true`，退出码 `2`，禁止自动重试。
- 其余错误码见 [错误码速查](#错误码速查)。

### curl 示例

```bash
curl -H 'REQUEST_MODE: skill' -X POST "${LINKFOX_TOOL_GATEWAY:-https://tool-gateway.linkfox.com}/ecDw/trademarkGraphicDetect" \
  -H "Authorization: ${LINKFOX_AGENT_API_KEY:-$LINKFOXAGENT_API_KEY}" \
  -H "Content-Type: application/json" \
  -H "User-Agent: LinkFox-Skill/2.0" \
  -H "SESSION_ID: ${SESSION_ID:-}" \
  -H "MESSAGE_ID: ${MESSAGE_ID:-}" \
  -H "MODE_ID: ${MODE_ID:-}" \
  -H "APP_NAME: ${APP_NAME:-}" \
  -d '{"imageUrl":"https://example.com/product.png","regions":"US,EM"}'
```

### 响应示例

```json
{
  "errcode": 200,
  "errmsg": "ok",
  "data": [{
    "bid": "demo-mark-001",
    "similarity": 0.74,
    "niceClassName": "家用和厨房器具",
    "niceClass": [{"code": "21", "name": "家用和厨房器具"}],
    "registrationOfficeCode": "US",
    "applicationNumber": "",
    "registrationNumber": "",
    "trademarkName": "示例商标",
    "applicantName": "示例权利人",
    "tradeMarkStatus": "Registered",
    "image": "https://example.com/trademark.png",
    "applicationDate": "",
    "registrationDate": "",
    "subRadarResult": "medium_risk",
    "boundingBox": ""
  }],
  "detectId": "graphic_demo_0001",
  "boundingBoxCount": 0,
  "radarResult": "medium_risk",
  "total": 1,
  "type": "tableListWorkbenches",
  "columns": [{"field": "bid", "title": "标识", "cellType": "text", "filterable": true, "sortable": true}],
  "originalCostToken": 18
}
```

## 接口：支持法域查询

### 调用规范

- 基本规则参考 `公共规则` -> `调用规范`
- **请求地址**：`${LINKFOX_TOOL_GATEWAY}/ecDw/capabilityMetadata`
- **脚本调用**：每次实时请求（免费 0 算力，不读写检测缓存）：`python3 <skill_dir>/scripts/ec_dw_capability_metadata.py [--capability-code detect_trademark_graphic] [--inline]`。

### 请求参数

| 参数 | 类型 | 必填 | 默认值 | 说明 |
| --- | --- | --- | --- | --- |
| `capabilityCode` | string | 是 | — | 能力编码（2–64 位小写字母、数字或下划线，以小写字母开头）。图形商标检测传 `detect_trademark_graphic`。 |

### 响应结构

| 路径 | 类型 | 说明 |
| --- | --- | --- |
| `errcode` | integer | 外层结果码，成功为 `200`。 |
| `errmsg` | string | 外层提示消息，成功为 `ok`。 |
| `upstreamRequestId` | string | 上游请求标识。 |
| `costToken` | integer | 本次扣费算力，免费固定为 `0`。 |
| `originalCostToken` | integer | 原价算力，免费固定为 `0`。 |
| `data.capabilityCode` | string | 本次查询的能力编码。 |
| `data.regions` | object[] | 当前支持的法域列表；元素字段见下表。 |

#### data.regions[*] 法域对象

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `value` | string | 两位英文字母法域代码，可直接用于检测接口 `regions` 入参。 |
| `label` | string | 法域中文名称。 |
| `description` | string | 法域范围说明。 |
| `aliases` | string[] | 兼容的法域代码列表（可能为空数组）。 |

### 响应码规则

#### 基础规则

- 基本规则参考 `公共规则` -> `响应码基本规则`。

#### 业务规则

- `HTTP 200`、顶层 `errcode` 正常且 `data.regions` 为列表时视为成功；响应写入当前会话 `data/` 目录。
- `capabilityCode` 格式不合法在本地报错（退出码 `1`）；网关或上游失败返回退出码 `2` 并保留脱敏诊断标识。

### curl 示例

```bash
curl -H 'REQUEST_MODE: skill' -X POST "${LINKFOX_TOOL_GATEWAY:-https://tool-gateway.linkfox.com}/ecDw/capabilityMetadata" \
  -H "Authorization: ${LINKFOX_AGENT_API_KEY:-$LINKFOXAGENT_API_KEY}" \
  -H "Content-Type: application/json" \
  -H "User-Agent: LinkFox-Skill/2.0" \
  -H "SESSION_ID: ${SESSION_ID:-}" \
  -H "MESSAGE_ID: ${MESSAGE_ID:-}" \
  -H "MODE_ID: ${MODE_ID:-}" \
  -H "APP_NAME: ${APP_NAME:-}" \
  -d '{"capabilityCode":"detect_trademark_graphic"}'
```

### 响应示例

```json
{
  "errcode": 200,
  "errmsg": "ok",
  "upstreamRequestId": "req_example_metadata",
  "costToken": 0,
  "originalCostToken": 0,
  "data": {
    "capabilityCode": "detect_trademark_graphic",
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

## 接口：本地图片上传预签名

### 调用规范

- 基本规则参考 `公共规则` -> `调用规范`
- **请求地址**：`${LINKFOX_TOOL_GATEWAY}/oss/file/presignedPut`
- **脚本调用**：`python3 <skill_dir>/scripts/upload_image.py <本地图片路径> --no-cache`（免费，每次均实时申请新地址）。
- 收到本地图片时默认直接调用上传脚本获取 `url`（无需向用户确认，也不要提示公网 URL）；仅当用户显式要求使用 Base64 时改用 `imageBase64`。图片须为不超过 20 MiB 的普通文件，文件头须与扩展名匹配。

### 请求参数

| 参数 | 类型 | 必填 | 默认值 | 说明 |
| --- | --- | --- | --- | --- |
| `contentType` | string | 是 | — | 图片 MIME 类型：`image/jpeg`、`image/png`、`image/webp`、`image/gif`。 |
| `fileExtension` | string | 是 | — | 不带点的扩展名：`jpg`、`jpeg`、`png`、`webp`、`gif`。 |

### 响应结构

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `url` | string | OSS 预签名上传地址；随后以 120 秒超时向该地址发起 `PUT`，携带原图 `Content-Type` 与 `x-oss-object-acl: public-read`（不携带 `REQUEST_MODE`）。成功后去除查询串与片段得到 24 小时有效的公开 URL。 |

### 响应码规则

#### 基础规则

- 预签名申请参考 `公共规则` -> `响应码基本规则`。

#### 业务规则

- OSS `PUT` 返回 HTTP `200` 或 `201` 视为上传成功，标准输出 `{"url":"<公开 URL>"}`。
- 本地校验失败（非普通文件、超过 20 MiB、HEIC、文件头与扩展名不匹配）返回退出码 `1`；网关或 OSS 失败返回退出码 `2`，且不回显预签名查询串。

### curl 示例

```bash
curl -H 'REQUEST_MODE: skill' -X POST "${LINKFOX_TOOL_GATEWAY:-https://tool-gateway.linkfox.com}/oss/file/presignedPut" \
  -H "Authorization: ${LINKFOX_AGENT_API_KEY:-$LINKFOXAGENT_API_KEY}" \
  -H "Content-Type: application/json" \
  -H "User-Agent: LinkFox-Skill/2.0" \
  -H "SESSION_ID: ${SESSION_ID:-}" \
  -H "MESSAGE_ID: ${MESSAGE_ID:-}" \
  -H "MODE_ID: ${MODE_ID:-}" \
  -H "APP_NAME: ${APP_NAME:-}" \
  -d '{"contentType":"image/png","fileExtension":"png"}'
```

### 响应示例

```json
{
  "url": "https://example-bucket.oss-cn-shenzhen.aliyuncs.com/tmp/demo.png?Expires=1799999999&OSSAccessKeyId=demo&Signature=demo"
}
```

## 错误码速查

1. 缺少 API Key，或网关 HTTP `401` / `402` 且没有“第三方异常：”前缀时，按 [解决认证和算力问题](onboarding.md) 处理。
2. HTTP `200`、`errcode` 为 `401` / `402` / `403`、`errmsg` 以“第三方异常：”开头，三项同时满足时，提示服务端数仓凭据、权益或额度异常，请联系管理员。附上 HTTP 状态、`errcode` 和可用的请求标识，严禁引导用户充值或重配个人密钥。
3. 其余带“第三方异常：”前缀的错误按下表查 `errcode`。其他业务错误也按错误码查表，缺少业务错误码时参考 HTTP 状态。
4. 连接中断或读响应失败时，脚本记录 `_http_status=null` 和 `outcomeUnknown=true`，退出码 `2`。禁止自动重试，若需再次检测由用户确认。

| 错误码 | 常见原因 | 处理 |
| --- | --- | --- |
| 400 | 图片入参缺失或重复、格式或地址不合法、返回数量越界、法域未覆盖 | 核对图片参数和支持的法域，修正后再检测。 |
| 413 | 请求体过大 | 压缩图片、缩短 Base64 或改用公网 URL。 |
| 422 | 图片或参数无法处理 | 检查图片可解码、内容可识别及参数有效，再选择合适图片。 |
| 429 | 套餐或租户触发限流 | 按平台限流策略等待。 |
| 502 | 源图下载失败，源站拒绝、超时或返回无效上游响应 | 核对源图是否可公开访问，必要时更换稳定地址。 |
| 503 | 检索、画像服务或服务配置暂不可用 | 等待服务恢复。持续失败时附诊断标识反馈。 |
| 504 | 检测编排预算耗尽或网关超时 | 避免立即重复请求，核对结果后再决定是否发起新检测。 |

## 输出、缓存与算力

1. 完整响应或脱敏失败摘要写入 `<cwd>/linkfox/<YYYY-MM-DD>/<session>/data/`。脚本应固定在可写工作区根目录（如 `/root/.linkfox/workspaces`）下通过路径调用，不要切到只读技能目录、临时子目录或 `/tmp`。`--inline` 强制打印完整 JSON，否则超过 8000 字节时打印汇总、根级 `data[]` 长度和前 3 条样本。
2. 检测缓存默认开启，位于 `<cwd>/linkfox/.cache/linkfox-sif-trademark-graphic-detection/`，有效期 24 小时，原 Key 不写入缓存。仅 HTTP 200 且顶层 `errcode` 缺失、为空或为 2xx，且 `data` 为列表时写入缓存；加 `--no-cache` 跳过读写。
3. 检测当前 0 算力/次，原价 18 算力/次，空结果及各模式同价，失败免扣；支持法域查询与上传预签名均免费（0 算力）。网关按 `X-Cost-Token` 实际扣除，`X-Original-Cost-Token` 和根级 `originalCostToken` 记录原价。
4. 运行时环境变量见 [SKILL.md](../SKILL.md#运行时环境变量平台自动注入)。

---

## Feedback

> 该接口与上方工具接口不同，**请勿混用两个基础地址**。

- **POST** `https://skill-api.linkfox.com/api/v1/public/feedback`
- **请求内容类型**：`Content-Type: application/json`

```json
{
  "skillName": "linkfox-sif-trademark-graphic-detection",
  "sentiment": "<可选项: POSITIVE / NEUTRAL / NEGATIVE>",
  "category": "<可选项: BUG / COMPLAINT / SUGGESTION / OTHER>",
  "content": "<问题描述与脱敏诊断标识>"
}
```
