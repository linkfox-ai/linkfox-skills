# TikTok Ads 广告报表操作

LinkFox 入口统一为 `POST /tiktokAds/operations`。表中方法和路径属于 TikTok 上游。
操作入参按每条记录的官方文档构造，LinkFox 请求与响应字段见[接口说明](../api.md)。
生产已有上游响应表示代理已转发。参数、权限、资产或任务不足时，按表中状态继续核对。

| 操作 ID | 能力 | 上游方法和路径 | 效果 | 权限 | 验证 | 官方文档 |
| --- | --- | --- | --- | --- | --- | --- |
| `v1_3.bc.advertiser.attribute` | 获取广告账号的币种和注册地区 | `GET` `/open_api/v1.3/bc/advertiser/attribute/` | 读取 | Ad Account Management > Business Center > Create Ad Account | 生产上游已响应，业务未通过 | [官方文档](https://business-api.tiktok.com/portal/docs?id=1775752357139457) |
| `v1_3.creative.report.get` | 获取创意素材的投放数据 | `GET` `/open_api/v1.3/creative/report/get/` | 读取 | Creative Management > Get Creative Report | 生产上游已响应，业务未通过 | [官方文档](https://business-api.tiktok.com/portal/docs?id=1740662135093314) |
| `v1_3.mmm.api.check` | 查看 MMM 数据请求状态 | `GET` `/open_api/v1.3/mmm/api/check/` | 读取 | Reporting > MMM Data Report | 生产上游已响应，业务未通过 | [官方文档](https://business-api.tiktok.com/portal/docs/check-the-status-of-an-mmm-data-request/v1.3) |
| `v1_3.mmm.api.create` | 创建 MMM 数据请求 | `POST` `/open_api/v1.3/mmm/api/create/` | 写入 | Reporting > MMM Data Report | 隔离验证 | [官方文档](https://business-api.tiktok.com/portal/docs/create-an-mmm-data-request/v1.3) |
| `v1_3.mmm.api.download` | 获取 MMM 数据的下载 URL | `GET` `/open_api/v1.3/mmm/api/download/` | 读取 | Reporting > MMM Data Report | 生产上游已响应，业务未通过 | [官方文档](https://business-api.tiktok.com/portal/docs/obtain-the-download-url-for-mmm-data/v1.3) |
| `v1_3.mmm.api.history` | 获取 MMM 数据请求历史记录 | `GET` `/open_api/v1.3/mmm/api/history/` | 读取 | Reporting > MMM Data Report | 生产上游已响应，业务未通过 | [官方文档](https://business-api.tiktok.com/portal/docs/get-the-mmm-data-request-history/v1.3) |
| `v1_3.report.integrated.get` | 获取广告支出和表现、受众数据、可播放广告或DSA的数据。这是一个`GET`请求，仅用于获取同步报告数据 | `GET` `/open_api/v1.3/report/integrated/get/` | 读取 | Reporting > Consolidated Report | 生产业务通过 | [官方文档](https://business-api.tiktok.com/portal/docs?id=1740302848100353) |
| `v1_3.report.task.cancel` | 取消异步报表任务 | `POST` `/open_api/v1.3/report/task/cancel/` | 写入 | Reporting > Consolidated Report | 隔离验证 | [官方文档](https://business-api.tiktok.com/portal/docs?id=1803615367145537) |
| `v1_3.report.task.check` | 获取异步报表任务状态 | `GET` `/open_api/v1.3/report/task/check/` | 读取 | Reporting > Consolidated Report | 需要真实任务，隔离验证 | [官方文档](https://business-api.tiktok.com/portal/docs?id=1740302781443073) |
| `v1_3.report.task.create` | 创建一个标准（同步）报表和一个异步报表 | `POST` `/open_api/v1.3/report/task/create/` | 写入 | Reporting > Consolidated Report | 隔离验证 | [官方文档](https://business-api.tiktok.com/portal/docs?id=1740302766489602) |
| `v1_3.report.task.download` | 下载异步报表任务结果 | `GET` `/open_api/v1.3/report/task/download/` | 读取 | Reporting > Consolidated Report | 默认受限，隔离验证 | [官方文档](https://business-api.tiktok.com/portal/docs?id=1740302808815618) |
| `v2_0.report.integrated.get` | 运行同步报表 | `POST，405 时回退 GET，生产已确认 GET` `/open_api/v2.0/report/integrated/get/` | 读取 | Reporting > Consolidated Report | 生产业务通过 | [官方文档](https://business-api.tiktok.com/portal/docs/run-a-synchronous-report/v2.0) |
| `v2_0.report.task.cancel` | 取消异步报表任务 | `POST` `/open_api/v2.0/report/task/cancel/` | 写入 | Reporting > Consolidated Report | 隔离验证 | [官方文档](https://business-api.tiktok.com/portal/docs/cancel-an-asynchronous-report-task/v2.0) |
| `v2_0.report.task.check` | 查询异步报表任务状态 | `GET` `/open_api/v2.0/report/task/check/` | 读取 | Reporting > Consolidated Report | 需要真实任务，隔离验证 | [官方文档](https://business-api.tiktok.com/portal/docs/get-the-status-of-an-async-report-task/v2.0) |
| `v2_0.report.task.create` | 创建异步报表任务 | `POST` `/open_api/v2.0/report/task/create/` | 写入 | Reporting > Consolidated Report | 隔离验证 | [官方文档](https://business-api.tiktok.com/portal/docs/create-an-asynchronous-report-task/v2.0) |
| `v2_0.report.task.download` | 获取异步报表下载地址 | `GET` `/open_api/v2.0/report/task/download/` | 读取 | Reporting > Consolidated Report | 需要真实任务，隔离验证 | [官方文档](https://business-api.tiktok.com/portal/docs/download-the-output-of-an-async-report-task/v2.0) |
