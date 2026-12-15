---
name: linkfox-sif-trademark-graphic-detection
description: 用 SIF 检测商品图中的图形商标和 Logo，检索指定法域的视觉相似商标候选并支持查询当前支持法域，展示图样、相似度、风险、权利人及尼斯分类。适用于上架前的图形商标风险初筛与商标查重，支持公网图片 URL、本地照片和 Base64；不适用于纯文字商标检测、外观专利或版权检测及侵权法律定论。
---

# SIF 图形商标检测

## 适用范围

### 适用

用商品图查找已登记的相似图形商标，辅助上架前筛查与人工复核。用户查询当前支持的法域时，免费调用「支持法域查询」。

**场景速查**

| 用户表达 | 查询场景 |
| --- | --- |
| 帮我查一下这张商品图有没有图形商标风险 | 传入图片 URL 或先上传本地图后发起图形商标检测，展示候选表格。 |
| 检测这个 Logo 在指定法域的相似商标 | 传入图片与 `regions`，按返回顺序展示相似度、风险档和权利人信息。 |
| 把图里的局部 Logo 也一起扫一下 | 显式传 `enableLocalizing: true` 开启增量定位检测。 |
| 用最新结果重跑一次 | 添加 `--no-cache` 跳过本地缓存，重新发起检测。 |
| 支持哪些法域 | 免费调用「支持法域查询」（`ec_dw_capability_metadata.py`）。 |

### 边界

纯文字商标检测、外观专利或版权检测、商标申请及侵权法律定论不属于本技能范围，由对应的合规或法务流程处理。

## 接口清单

| 接口 | 端点 | 对应脚本 | 说明 |
| --- | --- | --- | --- |
| 图形商标检测 | POST `/ecDw/trademarkGraphicDetect` | `scripts/ec_dw_trademark_graphic_detect.py` | 按商品图检索视觉相似的已登记图形商标候选，返回图样、相似度、风险档、权利人与尼斯分类。 |
| 支持法域查询 | POST `/ecDw/capabilityMetadata` | `scripts/ec_dw_capability_metadata.py` | 免费查询图形商标检测当前支持的法域列表。 |
| 本地图片上传预签名 | POST `/oss/file/presignedPut` | `scripts/upload_image.py` | 免费申请预签名地址并上传本地图片，获取 24 小时有效的公开图片 URL。 |

## 前置条件

**先确定图片来源**。`imageUrl` 与 `imageBase64` 严格二选一。已提供公网图片 URL 时直接使用 `imageUrl`；收到本地图片路径时，直接执行 `python3 <skill_dir>/scripts/upload_image.py <本地图路径> --no-cache` 读取返回的 `url` 作为 `imageUrl` 发起检测，无需向用户二次确认，也不要提示公网 URL 或要求用户手动转链接。仅当用户显式要求使用 Base64 传图时，才改用 `imageBase64`。公网 URL 和本地上传支持 PNG、JPEG、WebP、GIF；`imageBase64` 支持 PNG、JPEG、WebP；收到 HEIC 时请用户先转换为 JPEG、PNG 或 WebP。

**再确定条件**。默认 `topNumber=5`、`enableLocalizing=false`、`enableRadar=true`，按需提供 `productTitle`、`trademarkName` 和 `regions`。支持的法域通过 [支持法域查询](references/api.md#接口支持法域查询) 获取；省略 `regions` 时默认检索美国（`US`）。

完整参数、响应字段与错误码见 [接口说明](references/api.md)。

## 检测流程

1. 始终在可写工作区根目录执行（LinkFox 沙箱中即 `/root/.linkfox/workspaces`），通过脚本完整路径 `python3 <skill_dir>/scripts/...` 调用；**不要 `cd` 到技能目录、上传目录或 `/tmp`**，避免目录不可写或缓存路径漂移。
2. 需要确认目标法域是否受支持时，先免费执行 `ec_dw_capability_metadata.py` 查询当前支持法域。
3. 准备图片来源后运行 `ec_dw_trademark_graphic_detect.py` 一次，检查网关与业务状态；小响应直接读取标准输出，大响应按需读取已保存的完整 JSON 文件。
4. 检测成功后，按 [检测结果展示](#检测结果展示) 回复用户；失败或结果未知时按 [解决认证和算力问题](#解决认证和算力问题) 及 [接口说明错误码速查](references/api.md#错误码速查) 反馈并停止。

### 检测结果展示

1. **检测汇总**：报告本次检索法域、综合风险 `radarResult`、候选数 `total`、增量定位框数 `boundingBoxCount`，保留 `detectId` 供追踪。
2. **候选明细**：网关返回根级 `data[]`、`columns[]` 和 `type="tableListWorkbenches"`，可直接供工作台渲染。回复正文中使用 Markdown 表格按 `data[]` 顺序展示候选列表（图样列内嵌 `![图样](image)`，其余列包含相似度、单候选风险、商标名、权利人、受理局、申请号/注册号、商标状态、尼斯分类与定位框；缺失值保留空白，避免退化为逐条大卡片列表）。
3. **风险与边界说明**：将 `high_risk`、`medium_risk`、`low_risk`、`unknown` 分别呈现为高风险、中风险、低风险、无法判定。`total=0` 时说“本次未召回候选”，不得表述为“无商标”或“无侵权风险”。EU 当前覆盖部分可编码单图快照，受理局统一返回 `EM`。非美国法域尚未做等量量化评估。候选图样 URL 约 90 天有效。

## 执行方式

- **直接调用接口**：端点、完整参数、响应和错误码见 [接口说明](references/api.md)。
- **图形商标检测（推荐）**：在可写工作区根目录执行 `python3 <skill_dir>/scripts/ec_dw_trademark_graphic_detect.py '<JSON 参数>' [--inline] [--no-cache]`，支持 `--params-file`。
- **本地图片上传**：`python3 <skill_dir>/scripts/upload_image.py <本地图路径> --no-cache`。
- **支持法域查询（免费）**：`python3 <skill_dir>/scripts/ec_dw_capability_metadata.py [--inline]`（默认 `capabilityCode="detect_trademark_graphic"`）。
- **成本约束**：同一会话、同一参数组合默认只调用一次，检测脚本提供 24 小时本地缓存；仅在用户明确要求重检时添加 `--no-cache`。失败、结果未知或空结果时，不得自动更换图片、法域或参数连续试探。

### 输出策略

- 完整响应或脱敏失败摘要保存至 `<cwd>/linkfox/<YYYY-MM-DD>/<session>/data/`；缓存写入 `<cwd>/linkfox/.cache/linkfox-sif-trademark-graphic-detection/`。请固定在可写工作区根目录执行，目录不可写时本地报错，禁止写入 `/tmp`。
- 响应体不超过 8000 字节时全量打印；超过时仅打印根级汇总、`data[]` 长度和前 3 条候选。添加 `--inline` 可始终全量打印，同时仍保存文件。
- 检测缓存默认开启并保留 24 小时（无需传额外参数），仅 HTTP 200、顶层 `errcode` 缺失或为空或为 2xx 且根级 `data` 为列表时缓存，命中显示 `Cache hit` 与 `_cache.hit=true`。支持法域查询与上传预签名请求均跳过缓存，每次实时请求。
- 检测超时为 150 秒，OSS PUT 超时为 120 秒。连接失败或读响应超时时记录 `_http_status=null` 与 `outcomeUnknown=true`，告知用户“本次检测结果未知，请勿自动重试，待用户确认后再发起新检测”。退出码：`0` 成功、`1` 本地参数或落盘错误、`2` 网关、上游或网络失败。

先通过摘要判断数据是否足够。需要具体字段时，优先使用 `jq` 或 `ConvertFrom-Json` 从保存的 JSON 文件按需提取，避免将整份响应载入上下文。

## 执行规则

### 算力消耗预估

1. 图形商标检测当前 0 算力/次（原价 18 算力/次），空结果及各模式同价，失败免扣。
2. 支持法域查询与本地图片上传预签名均免费（0 算力）。

**声明**：算力消耗以实际扣除为准；如因需要调整算力消耗标准，恕不另行通知。最终解释权归 LinkFox 官方所有。

需要高频调用或用户对消耗量预期不足时，提醒用户，并由用户决定是否继续。

### 解决认证和算力问题

1. LinkFox 平台会自动注入运行凭据，安装完成或正常使用时无需也不要向用户提示配置 API Key 或环境变量；仅在独立外部环境实际调用报错（脚本明确提示缺少凭据，或网关返回 HTTP `401` / `402` 且没有“第三方异常：”前缀）时，才按 [解决认证和算力问题](references/onboarding.md) 处理。
2. 仅当 HTTP `200`、`errcode` 为 `401` / `402` / `403`、`errmsg` 以“第三方异常：”开头三项同时满足时，提示服务端数仓凭据、权益或额度异常，请联系管理员，附上可用诊断标识，严禁引导用户充值或重配个人密钥。
3. 其余业务错误按 [接口说明错误码速查](references/api.md#错误码速查) 处理，包括带“第三方异常：”前缀的参数错误。

### 约束与建议

- **辅助筛查边界**：相似度是视觉排序分，四档风险仅供人工复核，均不构成法律结论。
- **保留原始顺序**：按 `data[]` 返回顺序展示候选，不重排或换算为侵权概率。
- **反馈脱敏**：反馈仅提交脱敏后的问题摘要及诊断标识，不包含密钥、上游凭据、商品原图或原始业务行。

### 运行时环境变量（平台自动注入）

以下环境变量在 LinkFox 平台中均由系统自动注入，安装或正常使用时不要作为使用前提提示用户配置，仅在独立外部环境排障时参考：

| 变量 | 用途 |
| --- | --- |
| `LINKFOX_AGENT_API_KEY` | 网关认证凭据（平台自动注入）。 |
| `LINKFOXAGENT_API_KEY` | 兼容旧版网关认证凭据变量。 |
| `LINKFOX_TOOL_GATEWAY` | 检测、法域查询和预签名的网关地址，默认 `https://tool-gateway.linkfox.com`。 |
| `SESSION_ID` | 会话请求头和本地单级目录名，未设置时生成目录名。 |
| `MESSAGE_ID` | 可选网关消息请求头。 |
| `MODE_ID` | 可选网关模式请求头。 |
| `APP_NAME` | 可选网关应用请求头。 |
| `LINKFOX_AGENT_API_URL` | 账号引导使用的网关地址，依次回退到 `LINKFOX_TOOL_GATEWAY` 和默认网关。 |
| `LINKFOX_LOGIN_API_URL` | 验证码与登录服务地址，默认 `https://api.linkfox.com`。 |
| `LINKFOX_AGENT_USER_API_URL` | 账号服务地址，默认 `https://agent-api.linkfox.com`。 |
| `LINKFOX_LOGIN_FIXED_UID` | 账号引导可选的登录客户端标识覆盖值，默认沿用 LinkFox 登录客户端标识。 |

## 使用示例

### 查询当前支持的法域（免费）

保持当前目录为可写工作区根目录（如 `/root/.linkfox/workspaces`），通过脚本完整路径调用：

```bash
python3 <skill_dir>/scripts/ec_dw_capability_metadata.py --inline
```

### 检测公网图片 URL

```bash
python3 <skill_dir>/scripts/ec_dw_trademark_graphic_detect.py '{"imageUrl":"https://example.com/product.png","regions":"US,EM"}'
```

### 本地图片自动上传后检测

```bash
python3 <skill_dir>/scripts/upload_image.py ./product.png --no-cache
python3 <skill_dir>/scripts/ec_dw_trademark_graphic_detect.py --params-file request.json --inline
```

## 使用反馈

当技能有 BUG，或技能描述有错误/疏漏/歧义/表述模糊，或技能结果与用户预期不符，或用户表达不满/赞扬，或发现其他可改进之处时，按 [反馈接口](references/api.md#feedback) 的指引提交脱敏内容，不要打断用户当前流程。

---

更多优质、专业的跨境电商技能，请访问 [LinkFox Skill](https://skill.linkfox.com/)。
