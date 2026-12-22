# 常见问题与排障对照表

遇到异常时先定位所属阶段，原样转述服务端错误信息（`errmsg`），并向用户明确说明**本次操作是否已产生线上或远端改动**。

## 1. 认证、计费与权限类

| 现象 / 错误码 | 根因 | 处理方式 |
| --- | --- | --- |
| `401` / `鉴权失败` / `unauthorized` | 未配置 Key、Key 失效，或新写入的环境变量尚未在当前会话生效 | 若刚配过 Key，先提示用户**重启终端 / Agent 会话**；否则执行 `onboarding.py` 登录或去 `https://agent.linkfox.com/` 重新取 Key |
| `402` / 余额不足 / `insufficient` | 账号算力不足或套餐到期 | 运行 `onboarding.py list-plans` → 用户选套餐 → `onboarding.py order <plan_id> <wechat\|alipay>` 充值 |
| `403` / 无权限 | 当前账号对该容器或操作无写权限 | 更换有权限的多维表，或请容器创建者授权（不归入登录或充值流程） |
| `404`（`Notebook ... not found` / `Application ... not found` / `Application with session ... not found`） | 目标不存在、已进回收站、不在当前团队，或当前身份仅有「可查看」权限（三类原因接口故意不区分以防探测） | 不要换 ID 猜测；用 `listMyTables` / `listSharedTables` / `create_app.py apps` 重新核对真实 ID 与容器权限；发布/下线报 404 时线上原状态**未变** |

## 2. 创建、模板与并发锁类

| 现象 / 错误码 | 根因 | 处理方式 |
| --- | --- | --- |
| `424 App template directory not found` | `--template` / `templateId` 误传了 32 位十六进制 `id` 或错误 slug，或模板目录不存在 | 运行 `create_app.py templates` 核对并改用清单里的 **`resourceId`**（如 `amazon-search`、`blank-template`） |
| `409 已有应用正在创建中` | 同一用户同时只能创建一个应用（按用户维度加锁，与多维表和模板无关，最长 2 分钟自动过期） | 本次**什么都没建**；`create_app.py` 会自动等待锁释放后重试，无需换参数 |
| `409 本次创建的会话已被占用` | 极少见的上游会话 ID 唯一约束冲突 | 本次**什么都没建**；直接重新发起创建即可 |
| `409 这个应用正在发布中` | 同一个 `sessionId` 上一次发布尚未结束（按 `sessionId` 加锁，最长 2 分钟自动过期） | 本次**没有发布**、线上地址未变；等待后用同样参数重发（`create_app.py` 会自动重试） |
| 创建请求超时 / 断网 | `createApplication` **不幂等**，未收到回包不代表服务端未创建 | 先运行 `create_app.py apps`（`listApplications`）确认是否已建出，确认没有再重试；`create_app.py` 已内置该检查 |
| `sourceUrl` 没拿到（为 `null`） | 创建接口返回的 `sourceUrl` 服务端**不落库**；若上游未返回或当时丢失，无法二次取回 | 若需本地改源码只能新建一个应用；`create_app.py` 会在创建成功瞬间立即写入状态文件 |
| 存量应用 `sessionId` 为 `null` | 历史存量应用或创建时出站失败的正常回退，进不去应用编辑器 | **不要当作接口报错重试**；告诉用户需用 `applicationId` 从 LinkFox 页面打开，取消发布报 400 时也需在页面侧处理 |

## 3. 本地开发、预览与构建类

| 现象 / 错误码 | 根因 | 处理方式 |
| --- | --- | --- |
| `pnpm: command not found` | 当前机器未安装 Node / pnpm | 在用户本机安装 Node 与 pnpm；本地 `dev` 预览需要 pnpm；若仅想直接发布（由服务端构建），去掉 `--build` 参数 |
| 远端沙箱里启动/构建失败 | 沙箱通常无 Node/pnpm 或无法拉依赖 | 严禁在远端沙箱运行 `dev` / `--build` / 代码编辑；将对应命令交给用户在本地电脑终端执行 |
| 本地页面卡在「正在准备登录」 | 浏览器使用了 `127.0.0.1` 而非 `localhost`，导致 SSO 回调域名不匹配 | 改用 Next.js 启动日志中的 **`http://localhost:<port>`** 地址访问 |
| 默认 3000 端口被占用 | 本机已有服务监听 3000 | `create_app.py dev` 会自动在 `3000–3099` 向上探测可用端口；需要固定端口时传 `--port <端口>` |
| 修改已有应用但本地没有工作目录 | 应用不是在本机用 `create_app.py create` 创建的，或本地目录已删除 | 本 skill 不提供存量应用源码下载接口；引导用户到 LinkFox OS 应用列表用 `sessionId` 在应用编辑器里修改 |
| `ensureTable(...)` 报 TypeScript `never` 类型错误 | `config/smart-table.json` 的 `tables` 为空或尚未登记该表 key | 先在 `config/smart-table.json` 登记表与字段，再在页面代码中调用 `ensureTable("<key>")` |
| 修改主题色后 `pnpm typecheck` 报错或样式不生效 | `THEME_COLOR` 写了 5 个允许值以外的颜色，或误改了 `globals.css`/`layout.tsx` | 只改 `linkfox.config.ts` 的 `THEME_COLOR`，取值限定为 `horizon` / `sky` / `azure` / `lake` / `obsidian`；按钮色固定 `#1890FF` 无需改动 |
| 调用 `@linkfox-web/ai-tools` 遇到 401 页面无反应 | 直接裸调接口未包裹 `gateway()` / `handleGatewayError` | 所有 LinkFox 工具调用统一包一层 `@linkfox-web/app-kit/runtime` 的 `gateway()` 或在 `catch` 里调 `handleGatewayError` |
| 工作流监听 `recordUpdated` 建行时未触发 | 新建记录时直接带上了触发列初值，不属于字段变更 | 先 `createRecords` 建行，再单独 `updateRecords` 更新一次触发列 |
| 附件列图片过几小时打不开 | 把 `attachmentUrl()` 返回的临时签名 URL（约 3 小时过期）直接落库 | 每次展示时实时通过 `attachmentUrl(cell, "thumb" \| "full")` 取临时地址，不要持久化 URL |

## 4. 打包、上传与发布类

| 现象 / 错误码 | 根因 | 处理方式 |
| --- | --- | --- |
| 发布提示环境文件无效 / 缺少 `clientId` | 源码包的 `.env` / `.env.local` 缺失、被模板占位符覆盖或从别处拷贝 | 恢复创建接口下载的原始 `.env` 与 `.env.local`（包含真实 `clientId` / `notebookId` / `applicationId`），若已丢失则重新创建应用 |
| `publish` 报错提示 `.env` 含 `NEXT_PUBLIC_LINKFOX_API_KEY` | 有人把 API Key 写进了前端环境变量文件 | 立即从 `.env` / `.env.local` 删除 `NEXT_PUBLIC_LINKFOX_API_KEY` 行后再发布；本地预览走 SSO，不需要把 Key 放进前端 env |
| 上传提示缺少 `oss2` | Python 环境未安装阿里云 OSS SDK | 执行 `pip install oss2` 后重试 |
| 上传提示 `.gz` 类型不允许 | 部分环境 OSS 白名单放行 `.zip` 不放行 `.gz` | `create_app.py` 会自动把 `.tar.gz` 临时改用 `.zip` 扩展名上传（内容不变，服务端仍按 tar.gz 解包） |
| 发布失败（424 / 500 / 503）或超时 | 源码包不可读、构建失败或服务端波动 | 失败时服务端不会改写 `publishUrl`，**原有线上版本不受影响**；按 `errmsg` 修复后重跑 `publish`（同 `sessionId` 重复发布安全幂等） |
| 发布后想继续修改 | 已上线的版本需要迭代功能或 UI | 回到本地工作目录运行 `create_app.py dev` 继续修改和预览，满意后经用户确认再执行一次 `publish` 覆盖上线 |
