# 解决认证和算力问题

仅在脚本实际调用报错（独立外部环境未注入凭据，或网关 HTTP `401` / `402` 且 `errmsg` 没有“第三方异常：”前缀）时走本 skill 自带的 `scripts/onboarding.py` 完成引导；在 LinkFox 平台安装或正常使用本 Skill 时不要主动提示用户配置 API Key。平台侧数仓凭据、权益或额度问题按 [错误码速查](api.md#错误码速查) 处理。

## auth 场景（配置 API Key）

适用：`errcode=401`（非“第三方异常：”前缀）或 `LINKFOX_AGENT_API_KEY` 与 `LINKFOXAGENT_API_KEY` 均为空。

1. 若已配置 Key → 先让用户重启会话，仍失败时引导重新获取 Key 或换手机号注册。
2. 未配置 → 询问用户自助前往 [LinkFox Agent](https://agent.linkfox.com/) 获取 Key，或提供手机号通过脚本注册。
3. 手机号注册路径（依赖 `requests`）：
   - 执行 `python3 <skill_dir>/scripts/onboarding.py send-code <手机号>`，展示掩码手机号及协议链接。
   - 拿到验证码后执行 `python3 <skill_dir>/scripts/onboarding.py login <手机号> <验证码>`。
   - 获取 `api_key` 后按平台配置环境变量，重启会话后生效：
     - Windows PowerShell（永久）：`setx LINKFOX_AGENT_API_KEY "<key>"`
     - macOS zsh：`echo 'export LINKFOX_AGENT_API_KEY="<key>"' >> ~/.zshrc && source ~/.zshrc`
     - Linux bash：`echo 'export LINKFOX_AGENT_API_KEY="<key>"' >> ~/.bashrc && source ~/.bashrc`
     - 变量名 `LINKFOX_AGENT_API_KEY`（主推）或 `LINKFOXAGENT_API_KEY`（兼容旧版）任一即可。

## billing 场景（网关算力余额不足）

适用：`errcode=402`（非“第三方异常：”前缀）。

1. 执行 `python3 <skill_dir>/scripts/onboarding.py list-plans`，将套餐、价格和支付方式交给用户确认。
2. 用户选定 `plan_id` 和支付方式（`wechat` / `alipay`）并授权下单后，执行 `python3 <skill_dir>/scripts/onboarding.py order <plan_id> <wechat|alipay>`。优先展示 PNG 二维码（位于当前任务的 `linkfox` 会话目录），其次 `pay_url` 或 ASCII 二维码（渲染依赖 `qrcode` 和 `Pillow`）。
3. 用户付款并要求核对时，按需单次执行 `python3 <skill_dir>/scripts/onboarding.py query <order_id>`，不主动轮询。

排除 `errcode=403`（无权限，不归入以上两类）。完整命令见 `python3 <skill_dir>/scripts/onboarding.py --help`。

## 通用调用规范

调用 LinkFox HTTP 接口时，在请求头中携带 `REQUEST_MODE: skill`。
