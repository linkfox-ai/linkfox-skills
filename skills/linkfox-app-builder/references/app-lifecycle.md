# 应用全生命周期操作指南

本参考文件涵盖 LinkFox 工作台应用的全部实操命令、参数说明、自然语言改代码规范、发布策略、存量应用修改以及维护操作（下线、重命名、删除与内置文件上传）。

> **核心前置约束**：
> - **本机执行**：代码编辑、`pnpm`、`pnpm dev`、`--build` 必须在用户自己的电脑上执行，不要放进远端沙箱。
> - **本地优先**：`create` 默认只建应用 + 下载源码、不发布；先在 `dev` 模式修改和本地确认，经用户明确同意后再 `publish`。

---

## 1. 列出与筛选官方应用模板（`templates`）

公开接口，不需要 API Key，只读不增加使用计数。

```bash
# 查看全部应用模板
python "<SMART_TABLE_SCRIPTS>/create_app.py" templates

# 按平台与阶段筛选（例：亚马逊选品）
python "<SMART_TABLE_SCRIPTS>/create_app.py" templates --platform amazon --stage selection

# 按关键词模糊搜索（匹配名称/简介）
python "<SMART_TABLE_SCRIPTS>/create_app.py" templates --keyword 选品

# 输出结构化 JSON 供 Agent 解析
python "<SMART_TABLE_SCRIPTS>/create_app.py" templates --json
```

支持的参数：

| 参数 | 取值说明 |
| --- | --- |
| `--platform` | `amazon` / `walmart` / `tiktok` / `ozon`，留空不限 |
| `--stage` | `selection`（选品） / `procurement`（采购） / `listing`（上架） / `fulfillment`（履约），留空不限 |
| `--keyword` | 关键词模糊匹配模板名或简介 |
| `--first-page` | 仅拉第一页（默认分页拉全） |
| `--brief` | 不显示模板简介 |
| `--json` | 输出 JSON 数组 |

**选型与主动推荐指引**：
- **用户未指定模板**：结合用户提到的平台、阶段或业务需求，先拉取并筛选官方模板，重点推荐最匹配的 **1–3 个模板**（说明模板名、`resourceId` 与匹配原因），附上其余相关模板及空白模板 `blank-template`，明确询问用户是否采用某个推荐模板搭建。
- **用户指定空白模板（`blank-template`）**：若用户同时给出了具体业务场景，仍先查一次官方模板库；存在高度相近模板时，主动推荐并询问「是否先基于该官方模板改造，还是坚持用 `blank-template` 从零搭建」；若无相近模板或用户明确坚持从零搭建，则直接采用 `blank-template`。
- **不代用户拍板**：始终展示清晰清单（模板名 / 平台 / 阶段 / 使用次数 / `resourceId`）并等用户选定 **`resourceId`** 后再执行 `create`。
- **空白模板核对提醒**：空白模板 `blank-template`（模板名「新建应用」）未限定 `platform` / `stage` 且可能位于分页靠后位置，核对时请运行不带 `--platform` / `--stage` / `--first-page` 筛选的 `templates` 全量拉取。

---

## 2. 建应用并下载源码（`create`，默认不发布）

```bash
python "<SMART_TABLE_SCRIPTS>/create_app.py" create \
  --template amazon-search \
  --name "我的选品库"
```

空白应用从零搭建示例：

```bash
python "<SMART_TABLE_SCRIPTS>/create_app.py" create \
  --template blank-template \
  --name "定制经营看板" \
  --notebook-name "经营数据多维表"
```

### 参数说明

| 参数 | 必填 | 用途 |
| --- | --- | --- |
| `--template` | 是 | 模板 `resourceId`（如 `amazon-search`、`blank-template`）；脚本也兼容把 32 位 `id` 转成 `resourceId`，但强烈建议直接使用 `resourceId` |
| `--name` | 是 | 应用名（可中文）；未传 `--notebook-id` / `--notebook-name` 时也作为默认多维表名 |
| `--notebook-id` | 否 | 建到指定多维表（`nbk` 开头，**优先级最高**；不能传 `tbl` 开头的数据表 ID） |
| `--notebook-name` | 否 | 按名称查找多维表；不存在会自动创建一个；若命中多个同名多维表会报错列出 ID 让用户指定 |
| `--dir` | 否 | 本地工作目录；默认纯英文 `./linkfox-apps/<templateId>-<applicationId>`（自定义路径也建议用纯英文，避免 pnpm / tar / Windows 路径异常） |
| `--force-new` | 否 | 同名应用已存在时仍然强制新建（默认复用同多维表下同名应用） |
| `--publish` | 否 | 建好后立即发布（**不建议**：默认应先本地预览，经用户确认后再发布） |
| `--build` | 否 | 仅配合 `--publish` 生效：发布前在本机跑 `pnpm install && pnpm build` 校验 |
| `--force-upload` | 否 | 始终重新打包上传，不尝试复用创建接口返回的原始 `sourceUrl` |

### 脚本自动完成的步骤

1. 校验模板 `resourceId`（避免误传 32 位 `id` 触发 `424 App template directory not found`）；
2. 查找或自动创建目标多维表（同名多个会停下让用户挑，不猜测）；
3. 同名应用防重（同多维表已有同名应用时默认复用，需另建则传 `--force-new`）；
4. 调用 `createApplication`（自动等待 `409 已有应用正在创建中` 锁并在超时后先 `listApplications` 核验避免非幂等重创）；
5. 立刻落盘 `applicationId` / `sessionId` / `sourceUrl`（服务端不落库 `sourceUrl`）；
6. 下载并安全解压源码包到本地工作目录；
7. 打印下一步 `create_app.py dev` 本地预览命令。

### 输出与状态文件

成功输出示例（`publishUrl` 为 `null` 表示尚未发布）：

```json
{
  "applicationId": "aplXxx",
  "sessionId": "anXxx",
  "name": "我的选品库",
  "notebookId": "nbkXxx",
  "notebookName": "亚马逊选品",
  "templateId": "amazon-search",
  "publishUrl": null,
  "workdir": "/Users/you/linkfox-apps/amazon-search-aplXxx"
}
```

状态文件位置：
- 全局索引：`~/.linkfox-skill/apps/<applicationId>.json`
- 工作目录本地状态：`<工作目录>/.linkfox-app.json`（`dev` / `publish` / `status` 直接读取）

---

## 3. 本地启动预览（`dev`）

在**用户自己的电脑**上执行（不要在远端沙箱跑）：

```bash
python "<SMART_TABLE_SCRIPTS>/create_app.py" dev --dir "<工作目录>"
```

也支持按 `--application-id aplXxx`、`--name "<应用名>"` 或 `--state <状态文件>` 定位应用。可选参数：
- `--port <1-65535>`：固定预览端口（该端口被占用时会报错）；省略时自动在 `3000–3099` 从低到高选择可用端口；
- `--install`：强制重新执行 `pnpm install`。

### 运行机制与要点

1. 首次运行自动执行 `pnpm install --frozen-lockfile --prefer-offline`；
2. 启动 `pnpm dev`（Next.js Node server），等就绪后从启动日志获取实际 `http://localhost:<port>` 地址给用户；
3. **不要改 `.env`、不要注入 API Key**：应用默认直连 `https://agent-studio-api.linkfox.vip/tool-gateway`，未登录会自动跳转 SSO，使用 LinkFox 账号登录后即可正常调用多维表 `listRecords` 等工具接口；
4. **必须用 `localhost` 打开，切勿用 `127.0.0.1`**，否则页面会卡在「正在准备登录」；
5. 下载包中的 `.env` 与 `.env.local` 已由服务端预填 `NEXT_PUBLIC_LINKFOX_SSO_CLIENT_ID`、`NEXT_PUBLIC_NOTE_BOOK_ID`、`NEXT_PUBLIC_APPLICATION_ID`，严禁覆盖回模板占位符；
6. 代码修改会自动热更新；若用户仅想本地预览体验，停在本步即可，无需发布。

---

## 4. 自然语言修改应用（功能 / 逻辑 / UI / 交互）

在本地 `<工作目录>` 下开发或修改代码时，完整工程编码规范见 [app-development-spec.md](app-development-spec.md)（包含技术栈、目录地图、页面/弹窗/分页、权限、多维表 `config/smart-table.json`、LinkFox 数据源优先与 `@linkfox-web/ai-tools`、店铺数据不落表、算力追踪、工作流长任务与主题色约束）。开发闭环如下：

### 4.1 推荐开发流程

1. **摸清代码结构**：读取 `package.json`、`linkfox.config.ts`、`config/smart-table.json`、`lib/nav.ts`、`app/` 及工作目录内的 `docs/`（如有）。
2. **按规范落地改动**：
   - **页面与菜单**：路由放 `app/<路由>/page.tsx`，菜单配 `lib/nav.ts`，CRUD 用弹窗、列表每页 20 条服务端分页且必带「操作」列，切换筛选/Tab 作废在途请求；
   - **数据与接口**：表结构先登记 `config/smart-table.json` 再由 `@/lib/smart-table` 自动初始化与读写；LinkFox 数据服务优先调 `@linkfox-web/ai-tools`（经 `gateway()` 包装，禁手写 `fetch`），缺失数据源先通过 `linkfoxskill search` 或 `linkfox-workflow/scripts/query_tools_matrix.py` 检索 LinkFox 数据源；五大店铺数据实时调 `*-auth-data` 的 `query()`、禁止落多维表；
   - **权限、主题与版本**：用 `usePermission()` 守卫全部增删入口；改默认主题色只改 `linkfox.config.ts` 的 `THEME_COLOR`（5 选 1）；每次改动同步更新 `APP_VERSION`（`vYYYYMMDD`）。
3. **构建校验与热更新验收**：改完后先在用户本机执行 `pnpm typecheck && pnpm build`（有测试再跑 `pnpm test`）修清报错，再让用户在本地 `http://localhost:<port>` 实时验收；支持多轮打磨后再统一发布。

### 4.2 联动两个外部工具 skill

- **`linkfox-smart-table`**：除承担 `create_app.py` 生命周期命令外，开发调试期可用于查现有多维表/表头/记录、验证写入结果、上传公开文件；注意应用正式依赖的数据表结构仍应声明在 `config/smart-table.json` 中由代码自动初始化，不要只手工建散表。
- **`linkfox-workflow`**：用于查询 LinkFox 工具矩阵接口文档（`query_tools_matrix.py`）、设计/校验/上传/调试后台长任务工作流以及查看或启停多维表自动化。

### 4.3 修改与打包红线

- **严禁删除或覆写 `.env` / `.env.local`** 中的 `clientId` / `notebookId` / `applicationId`（发布侧 `verifyProjectEnv` 要求两个文件均存在且不含占位符 `clientId`），且不要把工具网关改成非 `https://agent-studio-api.linkfox.vip/tool-gateway` 的域名；
- **严禁写入 `NEXT_PUBLIC_LINKFOX_API_KEY`** 到 `.env` / `.env.local` 或前端代码（会被打进线上前端产物造成泄漏，`create_app.py publish` 会在上传前硬拦截）；
- 打包时 `create_app.py` 会自动排除 `node_modules`、`.next`、`out`、`dist`、`.git`、`.turbo`、`.vercel`、`.linkfox-app.json`、`.DS_Store`、`.env.development*` 及 `.tar.gz` / `.tgz`，不要在源码目录堆积无关大文件。

---

## 5. 用户确认后发布与重新发布（`publish`）

### 5.1 发布前必做确认

执行前必须明确询问用户：
> 要不要发布到线上？发布后同一个团队 / 拿到链接的人可以访问，线上地址不变，内容会替换成当前版本。

### 5.2 发布命令

用户明确同意后执行：

```bash
# 可选：先在用户本机执行 pnpm install && pnpm build 校验，再上传发布（切勿在远端沙箱加 --build）
python "<SMART_TABLE_SCRIPTS>/create_app.py" publish --dir "<工作目录>" --build

# 直接打包、上传 OSS 并由服务端构建发布（复用创建时的 sessionId）
python "<SMART_TABLE_SCRIPTS>/create_app.py" publish --dir "<工作目录>"
```

也支持 `--application-id`、`--name`、`--state` 定位应用。

### 5.3 发布关键特性

- **原位更新**：复用同一个 `sessionId`，无需重新建应用，线上 `publishUrl` 地址不变、内容替换为最新版本；
- **内部自动处理**：校验 `.env`/`.env.local` 与无 API Key 泄漏 → 打包 `tar.gz` → 通过内置 OSS 直传上传（白名单不含 `.gz` 时自动改 `.zip` 扩展名上传，内容不变）→ 调用 `publishApplication`（遇 409 发布锁自动等待重试）→ `listApplications` 回查校验 `publishUrl`；
- **失败不破坏线上版本**：若发布接口失败（如 424），服务端不会改写 `publishUrl`，原有线上版本保持原样，**不要**把发布失败误报为「已下线」；
- 成功后将 `publishUrl` 发给用户。

---

## 6. 修改已有应用与状态查询（`apps` / `status`）

```bash
# 列出当前账号可见应用（含协作给我的）
python "<SMART_TABLE_SCRIPTS>/create_app.py" apps
python "<SMART_TABLE_SCRIPTS>/create_app.py" apps --name "<关键词>" --notebook "<多维表名>" --source all --json

# 查看某个应用的本地状态与最新远端 publishUrl
python "<SMART_TABLE_SCRIPTS>/create_app.py" status --dir "<工作目录>"
```

按是否存在本地工作目录分流处理：
- **有本地工作目录**（`本地工作目录` 列不为 `-`）：直接运行 `create_app.py dev --dir "<工作目录>"` 启动本地预览 → 通过自然语言修改源码并验收 → 经用户确认后执行 `create_app.py publish --dir "<工作目录>"`。
- **没有本地工作目录**：说明当前**不提供存量应用的源码下载接口**。请引导用户到 LinkFox OS 的应用列表打开对应应用（使用 `sessionId` 定位进应用编辑器修改并发布；如果 `sessionId` 为 `null`，属于存量应用正常回退，请用 `applicationId` 从页面打开，不要当作错误重试）。

---

## 7. 应用运维操作（下线 / 重命名 / 删除）

以上操作使用 `<SMART_TABLE_SCRIPTS>/smart_table.py`，需先通过 `create_app.py apps --json` 或 `smart_table.py listApplications` 拿到准确的 `applicationId`（`apl` 开头）。

### 7.1 下线 / 取消发布（`unpublishApplication`）

```bash
python "<SMART_TABLE_SCRIPTS>/smart_table.py" unpublishApplication '{"applicationId":"aplXxx"}'
```

- **入参必须是 `applicationId`，禁止传 `sessionId`**；
- **不可逆风险（操作前必须告知并确认）**：如果该应用曾开启公开分享，下线会一并永久撤销公开凭据（`publicShareId`），旧公开链接**永久失效**；之后重新发布公开会生成全新链接；
- 幂等操作，重复调用安全；下线只清空 `publishUrl` 并把可见性重置为 `private`，**不会删除应用和本地源码**，可随时再次 `publish`；
- 失败时线上状态不变，不等于已下线。

### 7.2 重命名应用（`renameNotebookItem`）

```bash
python "<SMART_TABLE_SCRIPTS>/smart_table.py" renameNotebookItem '{"itemType":"application","itemId":"aplXxx","name":"新应用名"}'
```

- 可逆操作，无需 `--yes`；
- **注意**：仅修改多维表侧栏显示名称，应用服务上游会话标题不跟着同步变化。

### 7.3 删除应用（`deleteNotebookItem`）

```bash
# 必须先向用户复述具体应用名与 applicationId，得到明确确认后再加 --yes
python "<SMART_TABLE_SCRIPTS>/smart_table.py" deleteNotebookItem '{"itemType":"application","itemId":"aplXxx"}' --yes
```

- 移入回收站，仅能由用户在网页端左侧栏「回收站」手动还原，本 skill 不提供还原接口；
- 回收站满 **30 天**会被自动彻底删除且无法找回，向用户说明「可还原」时必须附带该提醒。

---

## 8. 内置文件上传（`upload_file.py`）

当应用产物或素材需要公网 HTTPS URL（图片、视频、报告、Excel、压缩包等）时，直接使用内置上传脚本，**不需要安装 `linkfox-file-upload`**：

```bash
python "<SMART_TABLE_SCRIPTS>/upload_file.py" "<本地文件1>" ["<本地文件2>" ...]
```

- **依赖**：`pip install oss2` + 环境变量 `LINKFOX_AGENT_API_KEY`（兼容 `LINKFOXAGENT_API_KEY`）；
- **输出**：stdout 打印 JSON 数组（成功项含 `url` / `path` / `name` / `size` / `ext` / `localPath`，失败项含 `message`），并为每个成功项附带 `Saved full response` 与 `Uploaded` 行；任一失败返回非零退出码（已成功项无需重传）；
- **约束**：上传后即获得公开可访问 URL，**上传前务必确认内容可公开**；支持类型与单文件大小上限（当前约 50 MB）由服务端 STS 凭证动态下发。
