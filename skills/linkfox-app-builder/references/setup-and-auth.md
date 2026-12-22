# 环境安装、Agent 映射与认证引导

本参考文件融合 LinkFox CLI 安装指引、应用开发关联技能安装清单，以及 API Key 检查、内置手机号登录（onboarding）与算力充值全流程。

---

## 1. 检查前置依赖目录

本 skill **不内置**依赖脚本，而是要求本机先安装 **`linkfox-smart-table`** 和 **`linkfox-workflow`** 两个前置依赖 skill，再通过 `linkfox-smart-table/scripts/` 执行应用管理、登录与文件上传。优先按以下顺序检查依赖目录（并定位 `<SMART_TABLE_SCRIPTS>`）：

1. 当前 `linkfox-app-builder` 所在技能根目录下的同级路径：`<skills_root>/linkfox-smart-table/scripts` 与 `<skills_root>/linkfox-workflow`
2. 按当前 Agent 对应的默认安装路径查找：

| Agent | `--agents` 取值 | 默认 skill 安装目录 |
| --- | --- | --- |
| Claude Code | `claude-code` | `~/.claude/skills` |
| Codex | `codex` | `~/.codex/skills` |
| workbuddy | `workbuddy` | `~/.workbuddy/skills` |
| Cursor | `cursor` | `~/.cursor/skills` |
| OpenClaw | `openclaw` | `~/.openclaw/skills` |

其他 `linkfoxskill` 支持的常见 Agent 枚举还包括：`gemini`、`trae`、`qwen-code`、`opencode`、`hermes`、`qclaw`、`easyclaw` 等，完整清单通过 `linkfoxskill agentlist` 查看。

> 仅当本地**同时存在** `linkfox-smart-table/scripts/create_app.py` 与 `linkfox-workflow` 时，才跳过第 2、3 节直接进入第 4 节检查 API Key；缺少任一依赖都必须先安装。

---

## 2. 安装与初始化 `linkfoxskill` CLI

```bash
# 安装 CLI
npm install -g linkfoxskill

# 验证安装
linkfoxskill --version

# 查看全部支持的 Agent 枚举
linkfoxskill agentlist

# 初始化（安装 e-commerce-find-skills 并初始化配置）
linkfoxskill init --agents <agent>
```

说明：
- 一次为多个 Agent 安装可用逗号分隔：`--agents claude-code,codex,workbuddy`。
- CLI 有新版本时执行 `linkfoxskill upgrade`。
- 如需配置电商技能路由，可在对应 Agent 记忆文件（如 Claude Code 的 `~/.claude/CLAUDE.md`、OpenClaw 的 `~/.openclaw/workspace*/AGENTS.md`）中配置优先使用 `/e-commerce-find-skills` 查找电商与跨境相关技能。
- v0.1.14+ 起 CLI 还支持 `linkfoxskill install-all` 与 `linkfoxskill install-groups <groups>` 批量安装。

---

## 3. 安装两个前置依赖 skill（必需）

应用搭建与管理强依赖以下 **2 个 skill**，未装齐前必须先安装：

| slug | 作用 |
| --- | --- |
| `linkfox-smart-table` | **必需**：提供 `create_app.py`、`smart_table.py`、`onboarding.py`、`upload_file.py` 与多维表读写能力 |
| `linkfox-workflow` | **必需**：提供应用关联工作流与自动化编排能力 |

> **不需要单独安装 `linkfox-onboarding` 或 `linkfox-file-upload`：**
> - 登录与充值能力已内置在 `linkfox-smart-table/scripts/onboarding.py`；
> - 文件上传能力已内置在 `linkfox-smart-table/scripts/upload_file.py`（应用发布上传源码包也复用同套实现）。

### 3.1 逐个安装

```bash
linkfoxskill install linkfox-smart-table --agents claude-code
linkfoxskill install linkfox-workflow    --agents claude-code
```

### 3.2 macOS / Linux 一键安装

```bash
for slug in linkfox-smart-table linkfox-workflow
do
  linkfoxskill install "$slug" --agents claude-code
done
```

### 3.3 Windows PowerShell 一键安装

```powershell
$skills = @('linkfox-smart-table', 'linkfox-workflow')
foreach ($slug in $skills) {
  linkfoxskill install $slug --agents claude-code
}
```

安装参数说明：
- `--agents` 必须与实际使用的 Agent 对上，不确定时先跑 `linkfoxskill agentlist`。
- 已安装过会提示「已安装」，需覆盖重装时加 `--force`。
- 安装到自定义目录用 `--workdir <agent 根目录>`（会在其下创建 `skills/`）。
- 装完不需要重启 Agent，下一次对话即可读取新安装的 skill。

---

## 4. 检查 API Key 与内置 onboarding

### 4.1 环境变量说明

| 环境变量 | 说明 |
| --- | --- |
| `LINKFOX_AGENT_API_KEY` | **推荐**：LinkFox API 鉴权 Key（传入 `Authorization` 请求头，不带 `Bearer` 前缀） |
| `LINKFOXAGENT_API_KEY` | 老规范兼容变量名，与 `LINKFOX_AGENT_API_KEY` 任一非空即生效 |
| `LINKFOX_TOOL_GATEWAY` | 可选：工具网关地址，缺省使用正式网关 `https://tool-gateway.linkfox.com` |
| `LINKFOX_AGENT_USER_API_URL` | 可选：Agent 用户与公开模板接口地址，缺省 `https://agent-api.linkfox.com` |

### 4.2 检查 Key 是否已配置

macOS / Linux：

```bash
[ -n "$LINKFOX_AGENT_API_KEY$LINKFOXAGENT_API_KEY" ] && echo ok || echo missing
```

Windows PowerShell：

```powershell
if ($env:LINKFOX_AGENT_API_KEY -or $env:LINKFOXAGENT_API_KEY) { 'ok' } else { 'missing' }
```

判定规则：
- 任一变量非空视为已配置。
- 如果接口返回 `errcode=401` 或消息含 `authorized error` / `鉴权失败` / `未授权` / `unauthorized`，也按「鉴权异常 / 缺 Key」处理：
  1. 若用户已配过 Key，先提示**重启终端或 Agent 会话**再试（最常见误判）；
  2. 仍失败则引导重新取 Key 或走手机号登录。

### 4.3 缺 Key 引导（两条路径）

先询问用户希望：
1. **手机号短信登录（内置脚本）**：自动注册/登录并拿到 API Key；
2. **自助取 Key**：自行登录 `https://agent.linkfox.com/` →「个人中心 / API 设置」复制 Key。

手机号脚本路径（`--channel`：workbuddy 传 `workbuddy`，其他默认 `skill`）：

```bash
# 1. 发送短信验证码（展示返回的脱敏手机号与协议链接）
python "<SMART_TABLE_SCRIPTS>/onboarding.py" send-code "<手机号>"

# 2. 用验证码登录获取 API Key
python "<SMART_TABLE_SCRIPTS>/onboarding.py" login "<手机号>" "<验证码>" --channel skill
```

脚本 stdout 输出 JSON：

```json
{
  "api_key": "<key>",
  "phone": "188****1234",
  "group_id": "...",
  "member_id": "...",
  "source": "existing|generated",
  "is_new_user": false
}
```

### 4.4 写入环境变量（严禁在聊天中回显 Key 原文）

拿到 `api_key` 后协助用户写入环境变量，并提示**重启终端 / Agent 会话**使其生效：

- **macOS（zsh）**：
  ```bash
  echo 'export LINKFOX_AGENT_API_KEY="<key>"' >> ~/.zshrc && source ~/.zshrc
  ```
- **Linux（bash）**：
  ```bash
  echo 'export LINKFOX_AGENT_API_KEY="<key>"' >> ~/.bashrc && source ~/.bashrc
  ```
- **Windows PowerShell（永久）**：
  ```powershell
  setx LINKFOX_AGENT_API_KEY "<key>"
  ```

### 4.5 余额不足（`402`）充值流程

当接口返回 `errcode=402` 或消息含 `算力` / `余额` / `quota` / `insufficient` / `充值` / `套餐到期`（注意 `403` 是无权限，不归入充值）：

```bash
# 1. 查看当前用户可购套餐
python "<SMART_TABLE_SCRIPTS>/onboarding.py" list-plans

# 2. 让用户选 plan_id 与支付方式（wechat 或 alipay），下单生成二维码
python "<SMART_TABLE_SCRIPTS>/onboarding.py" order "<plan_id>" wechat

# 3. 用户付款后可选查询订单状态（不主动无限轮询）
python "<SMART_TABLE_SCRIPTS>/onboarding.py" query "<order_id>"
```

二维码展示优先级：`png_path` 图片 > `pay_url` 链接 > `ascii_qr`（兜底展示）。完整帮助：`python "<SMART_TABLE_SCRIPTS>/onboarding.py" --help`。

> **通用请求头约定**：调用 LinkFox HTTP 接口时统一携带 `REQUEST_MODE: skill`。
