---
name: linkfox-sif-compliance-detection
description: SIF-外观专利检测，当前提供商品图片外观相似检索，返回相似外观登记候选，支持辅助标题、地区、来源归属、洛迦诺分类和法律状态筛选。用于以图查外观登记和产品外观风险候选排查；结果仅供候选审查，不作侵权判定。
---

# SIF 外观专利检测

## 适用范围

### 适用

使用用户提供或选定的商品图片查找相似外观登记，按返回顺序展示多视图、相似度、法律状态、保护法域和来源 TRO 线索，供人工审查。公开登记入口为图片检索。已有登记 ID 或主号码时，仍可按需使用兼容的详情脚本。

**场景速查**

| 用户表达 | 查询场景 |
|---|---|
| 用 SIF 查这个商品的外观相似候选 | 根据商品图片检索外观登记。 |
| 找这个产品的外观登记候选 | 展示登记标识与匹配证据。 |
| 按 USID 和洛迦诺分类筛相似外观 | 按用户明确的来源及分类条件检索。 |
| 查这个登记 ID 或主号码的详情 | 直接查询外观登记详情，无需重新图片检索。 |
| 支持哪些法域 | 免费调用「支持法域查询」，获取当前支持的法域列表。 |

## 前置条件

**先确定动作与输入**：图片检索使用用户提供或选定的图片，仅采用用户明确要求的地区、来源、分类和法律状态条件；登记详情使用用户提供或检索返回的登记 ID，或主号码及可选归属地区。图片输入、20 MiB Base64 字段上限和详情二选一规则见 [接口说明](references/api.md)。

填写 `regions` 时通过 [支持法域查询](references/api.md#接口支持法域查询) 获取当前支持的法域。

用户要求按外观特征复核候选时，可在图片检索中设置 `semanticRerank: true`。智能重排可能需要更长时间。

**准备图片来源**：已有公网可访问的 HTTP(S) 图片 URL，直接传 `imageUrl`。本地图片或附件优先用随 Skill 提供的 `scripts/upload_file.py` 上传原图。上传前说明文件将获得公开可访问的 URL，取得用户明确同意后再上传。读取成功项的 `url`，作为检索请求唯一的图片来源。敏感或私密图片不上传；用户不愿公开时，可按下方示例由脚本直接编码原图并用 `--params-file` 提交。

## 检索流程

1. 按用户目标选择图片检索或登记详情，按接口说明准备请求；已有登记标识时直接查详情，不静默选择法律状态或来源地区。
2. 运行入口脚本一次，按接口说明检查网关及上游业务结果；需要摘要之外的细节时读取已保存文件。错误响应不能当作候选列表。
3. 图片检索成功后，按根级 `data` 的类型取数，依次展示返回的候选与图片。
   1. **根级 `data` 是数组**时，直接读取该数组。新版表格预览的每行标题取 `designTitle`，列名和列序取 `columns`，总数取 `dataMeta.total`。
   2. **根级 `data` 是对象**时，从 `data.data.candidates` 取候选，每行标题取 `title`。直接 API、脚本的全量标准输出以及沿用网关原结构的文件走此分支。
4. 失败或候选为空时报告实际结果并停止。来源失败不能解释为零命中；不自动换图片、筛选条件或候选数量，也不拆分成探索请求。
5. 用户要求检索后查详情时，原样使用本次候选的 `design_registration_id` 组成一个详情批次，不额外检索或逐条循环。

## 执行方式

- **直接调用接口**：接口端点、完整参数、响应和错误码见 `references/api.md`。
- **脚本调用（推荐）**：图片检索用 `python scripts/ec_dw_design_similar_search.py '<JSON 参数>' [--inline]`；登记详情用 `python scripts/ec_dw_design_profile.py '<JSON 参数>' [--inline]`；支持法域查询（免费）用 `python scripts/ec_dw_capability_metadata.py [--inline]`（默认 `capabilityCode="search_similar_design"`）。业务入口均支持 `--params-file`。
- **调用约束**：同一会话、同一端点与参数组合默认只调用一次。普通检索和详情可复用 24 小时内的结果。启用智能重排的检索发送新请求，跳过缓存读写。失败或空结果时，不自动改换图片、筛选条件或候选数量。

### 输出策略

- 始终保存完整响应，目标路径为 `<cwd>/linkfox/<YYYY-MM-DD>/<session>/data/linkfox-sif-compliance-detection-<timestamp>.json`。`<cwd>` 为脚本运行时的工作目录，`<session>` 优先取环境变量 `SESSION_ID`，用于聚合同一任务的数据。禁止写入 `/tmp`，当前目录不可写时应报错。
- 响应体不超过 8 KB：保存后，将完整 JSON 打印到标准输出。
- 响应体超过 8 KB：保存后，标准输出仅展示摘要，包括顶层字段、常见计数（如 `total`、`costToken`）、最大列表字段的长度和前 3 条样本。
- 添加 `--inline` 可强制全量打印到标准输出，同时仍保存文件。

先通过摘要判断数据是否足够。需要具体字段时，优先使用 `jq` 或 `ConvertFrom-Json` 从保存的 JSON 文件按需提取，避免将整份响应载入上下文。

## 执行规则

### 算力消耗预估

检索、登记详情与支持法域查询当前均为 0 算力/次（￥0/次），详情单次支持 1–200 个登记 ID。以网关实际费用为准，若返回非零费用，原样展示并提示管理员核对网关配置。缓存命中不发新请求，缓存里的费用字段来自原始响应；支持法域查询每次实时请求，不走缓存。

**声明**：算力消耗以实际扣除为准；如因需要调整算力消耗标准，恕不另行通知。最终解释权归 LinkFox 官方所有。

### 解决认证和算力问题

出现以下情况时，按 `references/onboarding.md` 的指引处理：

- 未配置接口密钥：`LINKFOX_AGENT_API_KEY` 和 `LINKFOXAGENT_API_KEY` 均为空。
- 响应状态码为 `401` 或 `402`。
- 响应提示算力或余额不足、计费不足、配额超限、套餐到期或需要充值。英文错误消息也按其含义判断。

### 约束与建议

- **候选审查的边界**：匹配证据、来源风险等级和 TRO 线索仅供人工复核。空结果不证明可以自由实施，`tro_cases=[]` 仅表示当前 TRO 语料未关联。
- **保留原始顺序**：按候选数组顺序展示 Top-K，包括同分项。`similarity` 是最终 0–100 排序分，不重新排序、计算、乘以 100 或当作侵权概率。风险等级与法律状态分别展示。
- **说明重排状态**。传 `semanticRerank: true` 且结果无法确认是否执行时，只说明已请求智能重排，并按返回顺序展示。
- **按实际字段展示**：保留标题、权利人、设计人、地址、日期、分类和来源说明。缺省或 null 为“来源未提供”，保留原始 Locarno 代码并标明估算到期日及其依据。
- **区分登记与保护范围**：登记归属和请求地区不等同于保护法域。海牙登记按实际 `protected_jurisdictions` 展示指定保护地区；不自行重筛候选或推算来源覆盖。检索 v3 不返回旧版诊断信息。
- **展示返回的签名图片**：优先展示首图，其余按需加载。保留完整 URL 和图片数组顺序，`image_url` 与首张图片重复时只展示一次。签名有效期 7 天，缓存不能延长图片有效期。不批量下载或自动重复检索刷新链接。详情的媒体计数不能用来构造图片地址。
- **区分费用和来源用量**：按网关实际费用展示。候选数、后端成本、来源积分和缺失费用字段均不能推算用户扣费。来源账户用量在原响应的 `data.usage`，在检索表格产物的 `dataMeta.usage`。
- **反馈脱敏**：反馈遵守用户授权范围，仅发送问题摘要，不包含密钥、上游凭据、图片/Base64 或原始业务行。

## 使用示例

### 查询当前支持的法域（免费）

```bash
python scripts/ec_dw_capability_metadata.py --inline
```

默认查询 `capabilityCode="search_similar_design"`，从返回结果的 `data.regions` 获取当前支持的法域后再按需传入 `regions` 筛选条件。

### 上传本地图后检索

确认图片可公开后执行：

```bash
python scripts/upload_file.py "./product.jpg"
```

上传脚本使用现有 LinkFox 网关授权获取 OSS 临时凭证，需要 Python 和 `oss2`。如缺少依赖，提示用户或环境管理员安装。上传失败时停止，不把本地路径或错误信息作为图片地址。成功后将返回的 `url` 原样填入 `imageUrl`，运行一次检索，例如：

```bash
python scripts/ec_dw_design_similar_search.py '{"imageUrl":"<上传返回的 URL>","topK":20}'
```

### 用 Base64 检索本地图

用户提供瓶子图片并明确要求检索 US/EM 时，将下面的 `./product.png` 替换为实际图片路径，按真实商品调整标题。脚本直接读取原始字节并把完整 Base64 写入 UTF-8 JSON，然后用 `--params-file` 提交。不要打印、分段读取、复制或手工拼接 Base64，也无需转码。

```bash
python -c 'import base64,json,sys; from pathlib import Path; params={"imageBase64":base64.b64encode(Path(sys.argv[1]).read_bytes()).decode("ascii"),"title":"Bottle","regions":["US","EM"],"topK":20}; Path("request.json").write_text(json.dumps(params,ensure_ascii=False),encoding="utf-8")' ./product.png
python scripts/ec_dw_design_similar_search.py --params-file request.json
```

文件入参、缓存刷新及运行约定见 [接口说明](references/api.md#脚本选项与运行约定)。仅需查看完整结果时优先读取已保存文件；同一请求的成功缓存仍在有效期内时，也可带 `--inline` 查看，命中会输出 `Cache hit`。

### 直接查询登记详情

```bash
python scripts/ec_dw_design_profile.py '{"designRegistrationIds":["DSR:wipo_hague:EMID.001431738-0001"]}'
```

实际使用应替换为用户提供或检索返回的登记 ID；也可传 `{"primaryIdentifier":"001431738","jurisdictionIso2":"EM"}`，保留前导零。两种号码方式严格二选一，不将公开号拼成登记 ID，不为演示重复查询。详情不存在不表示不存在相关权利，参数及结果字段见 [外观专利详情](references/api.md#接口外观专利详情)。

## 使用反馈

当技能有BUG，或技能描述有错误/疏漏/歧义/表述模糊，或技能结果与用户预期不符，或用户表达不满/赞扬，或发现其他可改进之处时，按 `references/api.md#Feedback` 的指引反馈，不要打断用户当前流程。

---

更多优质、专业的跨境电商技能，请访问 [LinkFox Skill](https://skill.linkfox.com/)。
