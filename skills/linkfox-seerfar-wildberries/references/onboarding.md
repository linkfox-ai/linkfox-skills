# 解决认证和算力问题

手机号登录需要 Python 的 `requests` 库。生成付款二维码图片还需 `qrcode` 和 `pillow`。WB 业务查询、套餐与订单接口均只需标准库。

先判断错误来源。仅在 LinkFox 鉴权或算力出错时使用 `scripts/onboarding.py`。Seerfar 上游的 401、403、积分不足（业务码 `8000`）和限流应交给数据服务方排查，避免引导用户重复注册或充值。

## LinkFox 认证

1. 网关返回 HTTP 401 或 `errcode=401` 时，检查当前会话是否已加载 `LINKFOX_AGENT_API_KEY`，兼容 `LINKFOXAGENT_API_KEY`。只检查是否存在，避免输出内容。
2. 两个变量均为空时，用户可在 [LinkFox](https://agent.linkfox.com/) 自助获取 Key，或选择手机号登录。
3. 用户同意发送短信后，运行 `python scripts/onboarding.py send-code <phone>`，展示脱敏手机号和协议。收到验证码后运行 `python scripts/onboarding.py login <phone> <code>`。仅当查询明确成功且 Key 为空时，脚本才会尝试生成 Key。查询失败或响应不明确时先到 LinkFox 核对。
4. 登录成功的 `api_key` 仅供用户本地配置。向用户展示下列占位示例，请用户在本地替换 `<key>`。不把实际 Key、验证码、令牌或完整登录结果复制到对话、报告或反馈中。
     - Windows PowerShell（永久）：`setx LINKFOX_AGENT_API_KEY "<key>"`
     - macOS zsh：`echo 'export LINKFOX_AGENT_API_KEY="<key>"' >> ~/.zshrc && source ~/.zshrc`
     - Linux bash：`echo 'export LINKFOX_AGENT_API_KEY="<key>"' >> ~/.bashrc && source ~/.bashrc`
5. 登录脚本不会更改父进程环境。用户配置后重启终端与会话，确认新会话能读取变量，再继续原查询。

## LinkFox 算力不足

网关返回 HTTP 402、`errcode=402` 或明确提示 LinkFox 算力不足时，执行以下步骤。

1. 用 `python scripts/onboarding.py list-plans` 展示套餐、价格和支持的支付方式。
2. 用户明确选择套餐、金额及支付方式并同意下单后，核对 `plan_id` 和 `available_methods`，再执行一次 `python scripts/onboarding.py order <plan_id> <method>`。脚本在创建订单前检查 `ACPX_WORKSPACES` 首个目录或当前工作目录下的 `linkfox/<日期>/<会话>/` 是否可写。
3. 保留 `order_id`，仅向付款用户展示 PNG、`pay_url` 或备用 `ascii_qr`。若二维码生成失败，使用已有订单的支付链接或查询订单。
4. 订单结果不明时，禁止自动重新下单。已有订单号可运行 `python scripts/onboarding.py query <order_id>`，无订单号请先在 LinkFox 核对订单。无需主动轮询。

所有子命令以 JSON 输出结果。失败时仅说明操作阶段、状态码和可行的恢复方式。完整用法见 `python scripts/onboarding.py --help`。

## 通用调用规范

调用 LinkFox HTTP 接口时，在请求头中携带 `REQUEST_MODE: skill`。
