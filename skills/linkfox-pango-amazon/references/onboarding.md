# 解决认证和算力问题

本 Skill 采用只读认证检查。账号、API Key 和算力由用户在 [LinkFox Agent 控制台](https://agent.linkfox.com/) 中管理。

## 通用调用规范

调用 LinkFox HTTP 接口时，在请求头中携带 `REQUEST_MODE: skill`。

## 检查 LinkFox API Key

1. 在控制台切换到当前团队，从「API 设置」获取现有 Key。测试环境使用对应测试团队的 Key。
2. 将 Key 配置给运行脚本的进程。脚本优先读取 `LINKFOX_AGENT_API_KEY`，回退 `LINKFOXAGENT_API_KEY`。凭证放在本机环境变量中。
3. 在 Skill 目录运行 `python scripts/onboarding.py check-key` 检查进程是否能读取配置，再运行 `python scripts/onboarding.py check-account` 验证当前网关是否接受凭证。后者调用一次 `GET /account/currentByAPI`，通过时只返回认证结果和账户类型。

使用测试环境时，将 `LINKFOX_TOOL_GATEWAY` 设置为对应的测试网关，核对 Key、团队和网关环境一致。Pangolinfo 的供应商凭证由 LinkFox 服务端管理。

## 处理权限和算力问题

| 情况 | 处理 |
|---|---|
| 未配置 Key 或 HTTP `401` | 核对当前进程的凭证和网关环境，验证账号后再决定是否重发。 |
| HTTP `402` 或提示余额不足 | 在控制台当前团队的算力页面核对余额，是否充值由用户决定。 |
| HTTP `403` 或供应商授权、套餐、额度问题 | 记录以请求 ID 关联的错误，核对账号权限或联系维护方。 |
| 第三方超时或业务失败 | 保留脱敏错误和请求 ID。若结果未知，先查本次调用记录，由用户决定是否重试。 |
