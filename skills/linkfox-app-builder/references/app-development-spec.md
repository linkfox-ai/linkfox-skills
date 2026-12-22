# 工作台应用工程开发规范（第三方 Agent 适用）

本规范用于指导第三方 Agent（如 Claude Code、Codex、Workbuddy、Cursor、OpenClaw 等）在用户本地电脑上对下载下来的 LinkFox 工作台应用源码（Next.js 工程）进行功能、逻辑、UI、交互与数据接入开发。

> 开始大改前，也请先快速浏览工作目录内自带的 `docs/`（如 `docs/README.md`、`docs/01-pages.md`～`docs/07-permissions.md`，若模板包含），本规范与模板内文档共同作为编码约束。

---

## 1. 运行环境、网关与工程骨架

### 1.1 运行边界与固定网关

- 第三方 Agent 运行在**用户本地电脑**上：改完代码后必须自行执行校验（`pnpm typecheck && pnpm build`，有测试则加跑 `pnpm test`）并在本地 `create_app.py dev` 验收，经用户明确确认后再通过 `create_app.py publish` 发布。
- 固定使用工具网关 `NEXT_PUBLIC_LINKFOX_TOOL_GATEWAY=https://agent-studio-api.linkfox.vip/tool-gateway`，修改应用时**不要改成其他域名**。
- **单一多维表归属原则**：本应用创建的所有多维表、数据表和工作流都必须隶属于同一个 `NEXT_PUBLIC_NOTE_BOOK_ID`（`nbk` 开头，由创建接口预填在 `.env` / `.env.local` 中）。页面打开时由 `lib/smart-table.ts` 按 `config/smart-table.json` 自动建表补列，工作流由 `lib/workflows.ts` 按模板版本自动部署——**不要绕开代码在别处另建一套散落的表或流**。
- 留空 `NEXT_PUBLIC_NOTE_BOOK_ID` 时，首次打开会按 `linkfox.config.ts` 的 `notebookName` 查找或新建多维表；**重命名应用时应同步更新 `linkfox.config.ts` 中的 `notebookName`**。

### 1.2 空白模板（`blank-template`）开箱骨架

基于 `blank-template` 创建的新应用开箱包含：
- **登录门禁**：`@linkfox-web/app-kit` 的 `AuthGate`（接线在 `lib/app-kit.ts`），本地与线上统一走 LinkFox SSO 登录（第三方本地开发与外发流程**禁止**往 `.env` / `.env.local` 写入 `NEXT_PUBLIC_LINKFOX_API_KEY`，避免打进线上产物）；
- **应用外壳**：左侧多级菜单、顶部面包屑、用户菜单、应用内置「LinkFox小助手」面板（`@linkfox-web/app-kit/components` 的 `AppShell`，由 `components/app-shell.tsx` 传入菜单与建议语）；
- **基础能力**：空白首页 `/`、shadcn/ui 基础组件与 `@linkfox-web/app-kit` 公共组件；
- **空白起点**：无预设业务页面、工作流和数据表，`config/smart-table.json` 的 `tables` 为空。

### 1.3 技术栈与框架约束

- **默认静态导出**：`next.config.ts` 默认 `output: 'export'`，浏览器直接调用工具网关（CORS 在服务端配置），**不新增自定义业务后端代码**。仅当 `TOOL_GATEWAY_REWRITE=true` 时启用同源 rewrite（`/api/linkfox/:path*`，超时 180 秒，关闭静态导出）。
- **环境变量机制**：
  - `pnpm build` 通过 `linkfox-app build` 读取 `.env`（忽略 `.env.local` 与 `.env.production*`；shell 显式变量优先级高于文件）；
  - 6 个运行时环境变量会输出到 `public/env-config.js`（静态导出同步到 `out/env-config.js`），部署后可直接替换该文件生效；
  - 构建期结构变量（`NEXT_PUBLIC_BASE_PATH`、`TOOL_GATEWAY_REWRITE`、`LINKFOX_TOOL_GATEWAY`）改动后必须重新构建；
  - 开发期修改 `.env.local` 后需重启 `pnpm dev`（但切勿覆盖其中的 `clientId` / `notebookId` / `applicationId`）。
- **锁定技术栈（包管理用 pnpm 10）**：Next.js 16（App Router）、React 19、TypeScript 5.9、Tailwind CSS 4。
- **UI 组件栈**：shadcn/ui（radix-nova 风格，`radix-ui`），图标用 `lucide-react`，提示用 `sonner`，命令面板用 `cmdk`。新增基础组件优先用 `pnpm dlx shadcn@latest add <组件>`。
- **常用校验命令**：
  ```bash
  pnpm typecheck   # tsc --noEmit
  pnpm lint        # eslint
  pnpm test        # node --test tests/*.test.mjs（存在测试时）
  pnpm build       # 构建校验
  ```

### 1.4 工程文件地图

| 位置 | 用途 | 改动规范 |
| --- | --- | --- |
| `app/` | Next.js App Router 页面 | 可自由新增/修改 `<路由>/page.tsx` |
| `lib/nav.ts` | 左侧菜单、菜单权限码与面包屑源 | 改菜单与路由映射 |
| `lib/agent-suggestions.ts` | 应用右上角内置小助手在各页面的推荐提问 | 按页面配置推荐提问（空白模板默认空） |
| `linkfox.config.ts` | `notebookName`、`APP_VERSION`、`THEME_COLOR` | 改名/发版/换默认主题色必改 |
| `config/smart-table.json` | 数据表结构**唯一来源** | 先登记表与列，再写业务代码 |
| `components/ui/*` | shadcn 基础原件 | 优先用 `pnpm dlx shadcn@latest add` 添加 |
| `components/app-shell.tsx` | 外壳薄壳（向 `AppShell` 传菜单/建议语/权限上下文） | 按需配置菜单或 `timezonePicker` |
| `lib/app-kit.ts` | `@linkfox-web/app-kit` 唯一接线点（`configureAppKit()` + `setActiveSmartTable`） | 不要在别处重复初始化 |
| `lib/smart-table.ts` | 多维表客户端再导出壳 | 业务代码统一从 `@/lib/smart-table` 导入 |
| `docs/` | 模板自带开发文档 | 修改前按需查阅 |

---

## 2. 页面、菜单、布局与交互规范

### 2.1 加菜单（`lib/nav.ts`）

在 `NAV` 中声明菜单组 `{ title, icon, items: [{ title, href }] }`，`href` 与 `app/` 下路由一致。面包屑由 `findNav` 按当前路径自动生成，无需手写；菜单组与页面同名时自动只显示一级。应用级菜单权限码写在对应项的 `permission` 字段上。

### 2.2 加页面（`app/<路由>/page.tsx`）

最小页面骨架（对应 `config/smart-table.json` 中已登记的 `tasks` 表）：

```tsx
"use client"

import { useEffect, useState } from "react"

import { DataTable, type DataColumn } from "@linkfox-web/app-kit/components"
import { ensureTable, listRecords, type SmartRecord } from "@/lib/smart-table"

const COLUMNS: DataColumn[] = [
  { key: "标题", label: "标题", width: 220 },
  { key: "状态", label: "状态", width: 104 },
]

export default function Page() {
  const [rows, setRows] = useState<SmartRecord[]>([])

  useEffect(() => {
    let alive = true
    ensureTable("tasks")
      .then((t) => listRecords({ tableId: t.tableId, page: 1, perPage: 20, fieldNames: ["标题", "状态"] }))
      .then((res) => alive && setRows(res.records))
      .catch(() => undefined) // 错误已由 lib/smart-table.ts 统一提示
    return () => {
      alive = false // 卸载/切换时作废在途请求
    }
  }, [])

  return (
    <DataTable
      columns={COLUMNS}
      rows={rows}
      rowKey={(r) => r.recordId}
      renderCell={(r, c) => String(r.fields[c.key] ?? "")}
      actions={() => <span className="text-muted-foreground">查看</span>}
    />
  )
}
```

### 2.3 布局、分页与交互硬约束

- **语言与时区**：默认仅中文（除非用户明确要求多语言）；所有日期时间按 `@linkfox-web/app-kit/react` 的 `useTimeZone` / `formatDateTime` 渲染（用户已保存时区 → 浏览器时区）；右上角时区选择器默认隐藏，需要切换时向 `AppShell` 传 `timezonePicker`。
- **响应式布局**：100% 宽度自适应、兼容手机端，保留左侧多级菜单与顶部面包屑。
- **搜索与筛选区**：
  - 日期区间统一用「从 xxx 到 xxx」；
  - 枚举筛选用支持手工输入的下拉框（`ComboInput`）；
  - 常用条件约 3 行直接展示，其余折叠进「更多条件」。
- **表格与弹窗**：
  - 每页固定 **20 条**，必须走**服务端分页**；
  - 核心列展示 5–10 个，其余放入「列设置」供用户自选；以用户易读为准（例如订单表关联显示商品名称）；
  - 列表必须有「操作」列；详情、新建、修改一律使用弹窗（`components/ui/dialog.tsx` + `@linkfox-web/app-kit/components` 的 `ConfirmDialog`），不要跳转新页面。
- **异步防竞态**：切换 Tab / 阶段 / 筛选条件时，必须用请求序号或 `AbortController` 作废在途请求，仅采用最后一次结果并先清空旧数据；依赖 `tableId` 等异步资源时，未就绪前不得发请求。

### 2.4 公共件与主题色

- 登录门禁、`AppShell`、`DataTable`、`FilterPanel`、`TaskCard`、`TaskLog`、`StageProgress`、`WordManager`（品牌词/敏感词管理，配合 `createWordTables()` / `buildWordMatcher()`）均直接复用 `@linkfox-web/app-kit`，不要把包内源码复制出来魔改；保留 `app/globals.css` 中的 `@import "@linkfox-web/app-kit/styles.css"`。
- **修改默认主题色**：**只修改 `linkfox.config.ts` 文件末尾的 `THEME_COLOR`**，严禁修改 `globals.css`、`layout.tsx` 或 app-kit 样式：
  ```ts
  export const THEME_COLOR: ThemeColor = "horizon"
  ```
  仅支持以下 5 个值（写错会 `pnpm typecheck` 报错；用户要其他颜色时说明仅支持这 5 种）：

| 值 | 名称 | 侧栏色值 |
| --- | --- | --- |
| `"horizon"` | 天际（默认） | `#F7F7F7` |
| `"sky"` | 晴空 | `#E2EFF2` |
| `"azure"` | 苍穹 | `#D7E2F4` |
| `"lake"` | 湖光 | `#3F69A0` |
| `"obsidian"` | 曜石 | `#4F5F77` |

  - 主题色只影响侧栏配色，按钮等主题主色固定为 `#1890FF`；优先级：用户在右上角已选颜色 > `THEME_COLOR` > `"horizon"`。

---

## 3. 权限接线与应用内置小助手上下文

### 3.1 按钮与页面权限（`usePermission`）

外壳已包裹 `PermissionProvider`，新增页面直接读取权限控制入口显示：

```tsx
import { usePermission } from "@linkfox-web/app-kit/react"

const { canCreateRecord, canDeleteRecord } = usePermission()
const canCreate = table ? canCreateRecord(table.tableId) : true // 新增 / 导入 / 上传入库 / 一键发现
const canDelete = table ? canDeleteRecord(table.tableId) : true // 删除 / 移除 / 批量移除
```

- **全入口守卫**：工具栏批量按钮、行内操作、详情弹窗底部按钮、空状态「去新建」，以及 URL 参数（如 `?new=1`）触发的新建弹窗（写成 `open={createOpen && canCreate}`）都要挡。
- **只挡增删**：不要用 `canDeleteRecord` 挡住「停用 / 启用 / 编辑 / 导出 / 刷新」。
- **Fail-open 与后端兜底**：无 `table.tableId` 时按表名从 `notebookPermission.tables` 反查；权限快照缺失时一律放行（`true`）；真实权限边界在后端，后端 `403` 必须经 `errorMessage()` 转成中文提示。
- 应用级菜单/区块权限使用 `lib/nav.ts` 的 `permission` 或 `<PermissionGate permission="...">`。

### 3.2 应用内置「LinkFox小助手」页面数据上下文

应用右上角自带多轮对话「LinkFox小助手」面板（依赖 `@linkfox-web/app-kit/runtime` 的 `runTask` 维护 `sessionId`），默认不感知页面当前数据。若希望用户勾选记录后直接让应用内小助手分析或操作，在页面中调用 `useAgentPageContext()`：

```tsx
import { useAgentPageContext } from "@linkfox-web/app-kit/react"

useAgentPageContext({
  source: "任务列表", // 必填：页面名
  table: { id: tableId, name: tableName }, // 页面绑定多维表时传入
  records: [...selected.values()].map((r) => ({
    id: r.recordId,
    label: String(r.fields["标题"] ?? r.recordId), // 一行摘要，不要塞整行 JSON
  })),
  idLabel: "recordId", // 可选：如 ASIN、policyId（实时接口无表时可只给 source + records + idLabel）
})
```

- 至少传入 `table` 或 `records` 之一才生效；页面绑定多维表时即使未勾选也建议传入 `table`；`records` 最多列 200 条；离开页面自动清空；各页推荐提问写在 `lib/agent-suggestions.ts`。

---

## 4. 数据存储：多维表规范（`config/smart-table.json` + `lib/smart-table.ts`）

`linkfox-smart-table` 充当应用的服务端数据库。**表结构唯一来源是 `config/smart-table.json`**，先登记表和列，再写业务代码（否则 `tables` 为空时 `TableKey` 为 `never`，类型检查不通过）：

```json
{
  "notebookName": "我的应用",
  "notebookId": "",
  "tables": {
    "tasks": {
      "name": "任务",
      "fields": [
        { "name": "标题", "type": "singleLineText" },
        { "name": "状态", "type": "singleSelect", "choices": [{ "name": "待处理" }, { "name": "已完成" }] },
        { "name": "推进", "type": "number" },
        { "name": "创建时间", "type": "date" }
      ]
    }
  }
}
```

- **仅允许 10 种字段类型**：`singleLineText`、`longText`、`number`、`singleSelect`、`multipleSelect`、`date`、`checkbox`、`rating`、`image`、`attachment`；其中 `singleSelect` / `multipleSelect` 必须声明 `choices`。
- **统一经 `@/lib/smart-table` 读写**：
  - `ensureTable("tasks")`：首次自动建表补列，之后按账号缓存，可重复调用；
  - `listRecords({ tableId, page: 1, perPage: 20, fieldNames, filter })`：分页查询；
  - `listAllRecords()` / `getRecord()`：全量读取 / 按 `recordId` 查单行；
  - `createRecords(tableId, rows)`（每批 50 条自动分批；**不是 upsert**，去重需先按业务文本键查再写）、`updateRecords`、`deleteRecords`；
  - 附件列读取用 `attachmentUrl(cell, "thumb" | "full")`（约 3 小时过期，不要落库），写入用 `uploadAttachment(tableId, recordId, "列名", imageUrl)`。
- **改列限制**：改列名须同步改全部引用处；已有列不要改类型（SDK 仅允许「主图」列删列重建，其他列改类型会报错防误删）。

---

## 5. 数据源优先原则、SDK 接入与算力合规

### 5.1 优先使用 LinkFox 数据源（核心原则）

当应用需要业务数据或外部数据服务（商品、关键词、评论、销量、趋势、1688 货源、店铺经营、AIGC 等）时，按以下顺序接入，**严禁擅自爬取外部网站、编造模拟假数据或绕过 LinkFox 网关手写第三方请求**：

1. **首选 `@linkfox-web/ai-tools` 子路径**：
   ```ts
   import { productSearch } from "@linkfox-web/ai-tools/keepa"
   import * as st from "@linkfox-web/ai-tools/smart-table"
   ```
   已内置子路径：`smart-table`、`keepa`、`aigc`、`fastmoss`、`echotik`、`google-trend`、`dld`、`alibaba1688`、`amazon`、`sellersprite`、`workflow`、`agent-os`、`chuhaijiang`，以及五大店铺数据中台：`amazon-auth-data`、`tiktok-shop-auth-data`、`temu-auth-data`、`shopee-auth-data`、`ozon-auth-data`。
   - 实际导出函数名与类型以项目内 `node_modules/@linkfox-web/ai-tools/dist` 为准；
   - 每次调用必须用 `@linkfox-web/app-kit/runtime` 的 `gateway()` 包装（或在 `try/catch` 中调 `handleGatewayError`），确保 `401`/会话过期正常触发登录；**不要自己手写 `fetch`**。
2. **SDK 未覆盖的数据源**：
   - 先通过 `linkfoxskill search <关键词>`（或 `e-commerce-find-skills`）以及外部工具 `linkfox-workflow/scripts/query_tools_matrix.py`（`catalog` / `endpoints` / `endpoint`）检索 LinkFox 已支持的数据源与工具网关端点；
   - 列出候选交给用户确认 → 按需 `linkfoxskill install <slug> --agents <agent>` 安装后读取对应 skill 的 `SKILL.md` 与 `references/api.md`，拿到真实网关路径、入参出参与算力扣费口径；
   - 仅当确认 LinkFox 生态确实未提供该数据源时，才向用户说明缺口并由用户拍板后续方案。

### 5.2 五大平台店铺数据禁止落多维表

亚马逊、TikTok Shop、Temu、Shopee、Ozon 授权店铺数据**必须直接调 `*-auth-data` 的 `query()` 实时查询**，**严禁同步或落库到多维表**（前端写入、工作流写入、定时写入均禁止，避免延迟与脏数据）：
- 卖家自填参数（成本、汇率、补货配置等）写入对应中台的 `userData`，不进多维表；
- 中台数据未最新时，允许调用 `tiktok-shop-auth-data` / `temu-auth-data` / `shopee-auth-data` / `ozon-auth-data` 的 `triggerSync()` 触发同步（一次一个域，需团队所有者/管理员；Amazon 无此接口）。

### 5.3 算力预估、告知与实扣记录

- 接入任何 LinkFox 计费能力前，先核对其对应 skill `SKILL.md` 的「算力消耗预估」口径（固定单次 / 按页倍率 / 动态计费 / 0 算力）；**动态计费不得编造固定单价，严禁把 `costToken` 当作算力**。
- 发起大额或批量算力任务前，用 `estimateCost()` + `<CostConfirmDialog />` 展示预算明细并告知「实际以网关实扣为准」（默认提醒阈值 `300` 算力，只告知不拦截；确需主动勾选时再传 `requireCheck`）。
- 网关计费调用会在响应头返回 `X-Cost-Credit`（及可选 `X-Cost-Token`）：页面直接调用使用 `createCostTracker()` + `tracker.options()` / `tracker.track()`，工作流沙箱同样按 `X-Cost-Credit` 累计记录；统一写入任务表标准列（`预估算力`、`实际消耗算力`、可选 `算力明细`，配套 `buildTaskCostFields()` / `parseTaskCostFields()` / `formatTaskCost()`）并在任务列表或 `TaskCard` 展示。

---

## 6. 后台长任务与工作流集成（配合 `linkfox-workflow`）

前端不跑长任务；耗时采集、批量分析、定时任务或表变更自动化一律放到 LinkFox 工作流执行（关闭网页仍继续运行）：

1. **应用内工作流结构与部署**：
   - 节点 Python 代码放在 `workflows/functions/*.py`（网关调用/写表/重试等公共方法放 `_common.py`），沙箱内网关 Key 由平台自动注入环境变量 `LINKFOXAGENT_API_KEY`，无需用户填写；
   - 模板 JSON 放 `workflows/templates/<key>.json`（含多维表/数据表/字段 ID 占位符，由构建脚本生成而非手改）；
   - 前端 `lib/workflows.ts` 在页面初始化时替换占位符为当前账号真实 ID，通过 `@linkfox-web/ai-tools/workflow`（`listChatflows` / `createChatflow` / `updateChatflow` / `listCredentials`）按模板版本号（description 里的「模板版本 xxxx」）创建或更新，并在工作流名中包含 `notebookId` 防止多实例互相覆盖。
2. **触发模式与续跑规范**：
   - **定时触发**：画布 `BusinessStart` 排期一律采用「一条工作流按小时跑，到点判断放在 Python 里」，不要一条任务建一条工作流；
   - **记录触发（`recordUpdated`）**：**新建行时直接带触发列初值不会触发 `recordUpdated`**，必须先建行再单独 update 一次触发列；
   - **长任务续跑与容错**：单轮上限约 25 分钟，未完成则把推进列 `+1` 触发下一轮续跑；加执行锁防并发；每轮结果与失败原因写回任务表，长日志用 `@linkfox-web/app-kit/components` 的 `TaskLog` 渲染；每轮续跑恢复并累加 `X-Cost-Credit` 实扣算力。
3. **配合外部工具 `linkfox-workflow`**：需要设计/校验/上传/调试独立 Agentflow v2 工作流、启停多维表自动化或查工具矩阵接口文档时，直接调用前置安装的 `linkfox-workflow` skill。
4. **部署前提**：账号需具备「Linkfox Agent API」凭据（在 LinkFox 工作流页面打开任意工作流或使用 `linkfox-workflow` 后台自动绑定即可创建）。

---

## 7. 访问登记、版本号与交付前自检

- **应用访问登记**：若 `.env` 配置了非空 `NEXT_PUBLIC_APPLICATION_ID`（`apl` 开头），SSO 就绪后会自动调用 `recordAppVisit` 刷新最近访问并在跳 SSO 前查 `team_id`（失败或超 3 秒自动降级不带），保留该接线即可。
- **更新应用版本号**：只要改动了应用内任何文件，务必将 `linkfox.config.ts` 中的 `APP_VERSION` 更新为当天日期（格式 `vYYYYMMDD`，显示在应用左上角）。
- **交付/发布前必跑检查**：
  ```bash
  pnpm typecheck && pnpm build
  # 若工程包含 tests/*.test.mjs，一并执行：
  pnpm test
  ```
  任何类型或构建错误必须先修通，再让用户在 `create_app.py dev` 验收并确认是否 `create_app.py publish`。（若工作目录初始化了 Git 且用户希望留档提交，仅提交本轮改动文件；未经用户明确要求不要执行 `git push`。）
