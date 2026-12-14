# TikTok Ads 评论与线索操作

LinkFox 入口统一为 `POST /tiktokAds/operations`。表中方法和路径属于 TikTok 上游。
操作入参按每条记录的官方文档构造，LinkFox 请求与响应字段见[接口说明](../api.md)。
生产已有上游响应表示代理已转发。参数、权限、资产或任务不足时，按表中状态继续核对。

| 操作 ID | 能力 | 上游方法和路径 | 效果 | 权限 | 验证 | 官方文档 |
| --- | --- | --- | --- | --- | --- | --- |
| `v1_3.ad.review_info` | 获取广告审核信息 | `GET` `/open_api/v1.3/ad/review_info/` | 读取 | Ads Management > Ad > Read Ads | 生产上游已响应，业务未通过 | [官方文档](https://business-api.tiktok.com/portal/docs?id=1740559669226498) |
| `v1_3.adgroup.appeal` | 如果广告组在审核期间被拒，可以对这一决定提交申诉 | `POST` `/open_api/v1.3/adgroup/appeal/` | 写入 | No permission needed. | 隔离验证 | [官方文档](https://business-api.tiktok.com/portal/docs?id=1740571821728770) |
| `v1_3.adgroup.review_info` | 获取广告组审核信息 | `GET` `/open_api/v1.3/adgroup/review_info/` | 读取 | Ads Management > Ad Group> Read Ad Groups | 生产上游已响应，业务未通过 | [官方文档](https://business-api.tiktok.com/portal/docs?id=1740554277061634) |
| `v1_3.blockedword.check` | 检查一组字词是否被屏蔽 | `GET` `/open_api/v1.3/blockedword/check/` | 读取 | Ad Comments > Blocked Word Management > Read Blocked Words | 生产上游已响应，业务未通过 | [官方文档](https://business-api.tiktok.com/portal/docs?id=1739029247961089) |
| `v1_3.blockedword.create` | 将字词添加到屏蔽列表 | `POST` `/open_api/v1.3/blockedword/create/` | 写入 | Ad Comments > Blocked Word Management > Write Blocked Words | 隔离验证 | [官方文档](https://business-api.tiktok.com/portal/docs?id=1739029218470913) |
| `v1_3.blockedword.delete` | 删除一个或多个屏蔽词 | `POST` `/open_api/v1.3/blockedword/delete/` | 写入 | Ad Comments > Blocked Word Management > Write Blocked Words | 隔离验证 | [官方文档](https://business-api.tiktok.com/portal/docs?id=1739029277346817) |
| `v1_3.blockedword.list` | 获取广告账号的屏蔽词列表 | `GET` `/open_api/v1.3/blockedword/list/` | 读取 | Ad Comments > Blocked Word Management > Read Blocked Words | 生产业务通过 | [官方文档](https://business-api.tiktok.com/portal/docs?id=1739029260837889) |
| `v1_3.blockedword.task.check` | 查看导出任务的状态 | `GET` `/open_api/v1.3/blockedword/task/check/` | 读取 | Ad Comments > Blocked Word Management > Read Blocked Words | 生产上游已响应，业务未通过 | [官方文档](https://business-api.tiktok.com/portal/docs?id=1739029311687681) |
| `v1_3.blockedword.task.create` | 创建导出屏蔽词的任务 | `POST` `/open_api/v1.3/blockedword/task/create/` | 写入 | Ad Comments > Blocked Word Management > Read Blocked Words | 隔离验证 | [官方文档](https://business-api.tiktok.com/portal/docs?id=1739029296119809) |
| `v1_3.blockedword.task.download` | 下载导出的屏蔽词 | `GET` `/open_api/v1.3/blockedword/task/download/` | 读取 | Ad Comments > Blocked Word Management > Read Blocked Words | 默认受限，隔离验证 | [官方文档](https://business-api.tiktok.com/portal/docs?id=1739029325203457) |
| `v1_3.blockedword.update` | 更新屏蔽词 | `POST` `/open_api/v1.3/blockedword/update/` | 写入 | Ad Comments > Blocked Word Management > Write Blocked Words | 隔离验证 | [官方文档](https://business-api.tiktok.com/portal/docs?id=1739029234526209) |
| `v1_3.comment.delete` | 对于在 TikTok 广告下发表评论的用户，如果该广告由已关联自定义用户或 TTBA 广告发布身份类型的用户创建，他们可… | `POST` `/open_api/v1.3/comment/delete/` | 写入 | Ad Comments > Ad Comment Management > Write Comments | 隔离验证 | [官方文档](https://business-api.tiktok.com/portal/docs?id=1738957772267522) |
| `v1_3.comment.list` | 获取对你的广告发表的评论 | `GET` `/open_api/v1.3/comment/list/` | 读取 | Ad Comments > Ad Comment Management > Read Comments | 生产上游已响应，业务未通过 | [官方文档](https://business-api.tiktok.com/portal/docs?id=1738086301876225) |
| `v1_3.comment.post` | 回复评论 | `POST` `/open_api/v1.3/comment/post/` | 写入 | Ad Comments > Ad Comment Management > Write Comments | 隔离验证 | [官方文档](https://business-api.tiktok.com/portal/docs?id=1738957702411265) |
| `v1_3.comment.reference` | 获取相关评论 | `GET` `/open_api/v1.3/comment/reference/` | 读取 | Ad Comments > Ad Comment Management > Read Comments | 生产上游已响应，业务未通过 | [官方文档](https://business-api.tiktok.com/portal/docs?id=1738086824859650) |
| `v1_3.comment.status.update` | 此接口可用于将一组评论的状态从公开更改为隐藏，或从隐藏更改为公开 | `POST` `/open_api/v1.3/comment/status/update/` | 写入 | Ad Comments > Ad Comment Management > Write Comments | 隔离验证 | [官方文档](https://business-api.tiktok.com/portal/docs?id=1738086844585985) |
| `v1_3.comment.task.check` | 获取评论导出状态 | `GET` `/open_api/v1.3/comment/task/check/` | 读取 | Ad Comments > Ad Comment Management > Read Comments | 生产上游已响应，业务未通过 | [官方文档](https://business-api.tiktok.com/portal/docs/get-the-status-of-a-comment-export-task/v1.3) |
| `v1_3.comment.task.create` | 创建评论导出任务 | `POST` `/open_api/v1.3/comment/task/create/` | 写入 | Ad Comments > Ad Comment Management > Read Comments | 隔离验证 | [官方文档](https://business-api.tiktok.com/portal/docs?id=1738088144215041) |
| `v1_3.comment.task.download` | 下载导出的评论 | `GET` `/open_api/v1.3/comment/task/download/` | 读取 | Ad Comments > Ad Comment Management > Read Comments | 生产上游已响应，业务未通过 | [官方文档](https://business-api.tiktok.com/portal/docs?id=1738088341958658) |
| `v1_3.creative.auto_message.create` | 在广告账户中创建欢迎消息 | `POST` `/open_api/v1.3/creative/auto_message/create/` | 写入 | Creative Management > TikTok Message Management | 隔离验证 | [官方文档](https://business-api.tiktok.com/portal/docs/create-a-welcome-message-within-an-ad-account/v1.3) |
| `v1_3.creative.auto_message.get` | 获取广告账户中的欢迎消息 | `GET` `/open_api/v1.3/creative/auto_message/get/` | 读取 | Creative Management > TikTok Message Management | 生产上游已响应，业务未通过 | [官方文档](https://business-api.tiktok.com/portal/docs/get-welcome-messages-within-an-ad-account/v1.3) |
| `v1_3.lead.field.get` | 获取即时表单或私信线索的字段值 | `GET` `/open_api/v1.3/lead/field/get/` | 读取 | Lead Management > Leads Retrieval | 生产权限受限 | [官方文档](https://business-api.tiktok.com/portal/docs/get-fields-of-an-instant-form-or-direct-message-leads/v1.3) |
| `v1_3.lead.get` | 获取即时表单线索或私信线索 | `GET` `/open_api/v1.3/lead/get/` | 读取 | Lead Management > Leads Retrieval | 生产权限受限 | [官方文档](https://business-api.tiktok.com/portal/docs/get-an-instant-form-lead-or-a-direct-message-lead/v1.3) |
| `v1_3.page.field.get` | 获取即时体验页面字段值 | `GET` `/open_api/v1.3/page/field/get/` | 读取 | Lead Management > Test Leads | 生产权限受限 | [官方文档](https://business-api.tiktok.com/portal/docs?id=1739054080455681) |
| `v1_3.page.lead.mock.create` | 创建测试线索 | `POST` `/open_api/v1.3/page/lead/mock/create/` | 写入 | Lead Management > Test Leads | 隔离验证 | [官方文档](https://business-api.tiktok.com/portal/docs?id=1739047132614722) |
| `v1_3.page.lead.mock.delete` | 删除测试线索 | `POST` `/open_api/v1.3/page/lead/mock/delete/` | 写入 | Lead Management > Test Leads | 隔离验证 | [官方文档](https://business-api.tiktok.com/portal/docs?id=1739049313198081) |
| `v1_3.page.lead.mock.get` | 获取测试线索 | `GET` `/open_api/v1.3/page/lead/mock/get/` | 读取 | Lead Management > Test Leads | 生产权限受限 | [官方文档](https://business-api.tiktok.com/portal/docs?id=1739048460493826) |
| `v1_3.page.lead.task` | 创建线索下载任务 | `POST` `/open_api/v1.3/page/lead/task/` | 写入 | Lead Management > Test Leads | 隔离验证 | [官方文档](https://business-api.tiktok.com/portal/docs?id=1739052936772610) |
| `v1_3.page.lead.task.download` | 下载线索 | `GET` `/open_api/v1.3/page/lead/task/download/` | 读取 | Lead Management > Test Leads | 默认受限，隔离验证 | [官方文档](https://business-api.tiktok.com/portal/docs?id=1739053563877378) |
| `v1_3.page.library.get` | 获取表单库 | `GET` `/open_api/v1.3/page/library/get/` | 读取 | Creative Management > Instant Page Management | 生产业务通过 | [官方文档](https://business-api.tiktok.com/portal/docs?id=1740029915327489) |
| `v1_3.page.library.transfer` | 迁移线索到商务中心 | `POST` `/open_api/v1.3/page/library/transfer/` | 写入 | 按官方文档和实际授权核对 | 隔离验证 | [官方文档](https://business-api.tiktok.com/portal/docs?id=1740029931324417) |
| `v1_3.tool.diagnosis.get` | 获取针对投放中广告组的诊断，包括可能存在的问题以及修正或改进建议 | `GET` `/open_api/v1.3/tool/diagnosis/get/` | 读取 | Ad Diagnosis > Get and Adopt Diagnosis Suggestion | 生产业务通过 | [官方文档](https://business-api.tiktok.com/portal/docs?id=1738674986981378) |
