# 解决认证和算力问题

**检查 LinkFox 认证**。运行 `python scripts/onboarding.py check`，只显示当前进程能否读取已配置的 LinkFox Key。业务请求优先读取 `LINKFOX_AGENT_API_KEY`，兼容 `LINKFOXAGENT_API_KEY`。如果 Key 尚未配置，在 [LinkFox](https://agent.linkfox.com/) 获取并配置现有 Key，重新打开客户端或终端后执行检查。脚本检查环境配置，密钥有效性由实际网关调用验证。Key 仅在本机环境配置使用。

**遇到网关权限或算力错误**。HTTP 401 或 LinkFox 身份错误时核对 Key 与网关是否属于同一环境。HTTP 402 或余额错误时请在 [LinkFox](https://agent.linkfox.com/) 查看账户余额、权限和套餐。算力以网关实际扣除为准。上游 TikTok Ads 的授权、scope、代理凭证或白名单错误按业务响应处理。

更多优质、专业的跨境电商技能，请访问 [LinkFox Skill](https://skill.linkfox.com/)。

## 通用调用规范

调用 LinkFox HTTP 接口时，在请求头中携带 `REQUEST_MODE: skill`。
