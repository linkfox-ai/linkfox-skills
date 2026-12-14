# TikTok Ads 事件与转化操作

LinkFox 入口统一为 `POST /tiktokAds/operations`。表中方法和路径属于 TikTok 上游。
操作入参按每条记录的官方文档构造，LinkFox 请求与响应字段见[接口说明](../api.md)。
生产已有上游响应表示代理已转发。参数、权限、资产或任务不足时，按表中状态继续核对。

| 操作 ID | 能力 | 上游方法和路径 | 效果 | 权限 | 验证 | 官方文档 |
| --- | --- | --- | --- | --- | --- | --- |
| `v1_3.app.create` | 创建移动应用 | `POST` `/open_api/v1.3/app/create/` | 写入 | App Management > Create and Update Apps | 隔离验证 | [官方文档](https://business-api.tiktok.com/portal/docs?id=1740859280958466) |
| `v1_3.app.info` | 获取应用的详细信息 | `GET` `/open_api/v1.3/app/info/` | 读取 | App Management > Read Apps | 生产权限受限 | [官方文档](https://business-api.tiktok.com/portal/docs?id=1740859272887297) |
| `v1_3.app.list` | 获取你的账号下的应用列表 | `GET` `/open_api/v1.3/app/list/` | 读取 | App Management > Read Apps | 生产权限受限 | [官方文档](https://business-api.tiktok.com/portal/docs?id=1740859313270786) |
| `v1_3.app.optimization_event` | 获取应用转化事件的相关信息 | `GET` `/open_api/v1.3/app/optimization_event/` | 读取 | App Management > Read Apps | 生产权限受限 | [官方文档](https://business-api.tiktok.com/portal/docs?id=1740859338750977) |
| `v1_3.app.optimization_event.retargeting` | 获取应用再营销事件的相关信息 | `GET` `/open_api/v1.3/app/optimization_event/retargeting/` | 读取 | App Management > Read Apps | 生产权限受限 | [官方文档](https://business-api.tiktok.com/portal/docs?id=1740859371033601) |
| `v1_3.app.update` | 更新移动应用 | `POST` `/open_api/v1.3/app/update/` | 写入 | App Management > Create and Update Apps | 隔离验证 | [官方文档](https://business-api.tiktok.com/portal/docs?id=1740859300069378) |
| `v1_3.crm.create` | 在广告主账号中创建 CRM 事件组 | `POST` `/open_api/v1.3/crm/create/` | 写入 | CRM Event Management > Create/Manage CRM Event Sets | 隔离验证 | [官方文档](https://business-api.tiktok.com/portal/docs/create-a-crm-event-set/v1.3) |
| `v1_3.crm.list` | 获取 CRM 事件组 | `GET` `/open_api/v1.3/crm/list/` | 读取 | CRM Event Management > Read CRM Event Sets | 生产权限受限 | [官方文档](https://business-api.tiktok.com/portal/docs/get-crm-event-sets/v1.3) |
| `v1_3.ctm.message_event_set.get` | 获取用于创建广告的消息事件组 | `GET` `/open_api/v1.3/ctm/message_event_set/get/` | 读取 | CTX Events Management > Create/Manage CTM event sets | 生产上游已响应，业务未通过 | [官方文档](https://business-api.tiktok.com/portal/docs/get-the-message-event-sets-for-ad-creation/v1.3) |
| `v1_3.custom_conversion.create` | 创建自定义转化 | `POST` `/open_api/v1.3/custom_conversion/create/` | 写入 | Custom Conversion Management > Create and Update Custom Conversion | 隔离验证 | [官方文档](https://business-api.tiktok.com/portal/docs/create-a-custom-conversion/v1.3) |
| `v1_3.custom_conversion.delete` | 删除自定义转化 | `POST` `/open_api/v1.3/custom_conversion/delete/` | 写入 | Custom Conversion Management > Create and Update Custom Conversion | 隔离验证 | [官方文档](https://business-api.tiktok.com/portal/docs/delete-a-custom-conversion/v1.3) |
| `v1_3.custom_conversion.get` | 获取自定义转化的详细信息 | `GET` `/open_api/v1.3/custom_conversion/get/` | 读取 | Custom Conversion Management > Read Custom Conversion | 生产上游已响应，业务未通过 | [官方文档](https://business-api.tiktok.com/portal/docs/get-the-details-of-a-custom-conversion/v1.3) |
| `v1_3.custom_conversion.list` | 获取与事件源关联的自定义转化 | `GET` `/open_api/v1.3/custom_conversion/list/` | 读取 | Custom Conversion Management > Read Custom Conversion | 生产上游已响应，业务未通过 | [官方文档](https://business-api.tiktok.com/portal/docs/get-custom-conversions-associated-with-an-event-source/v1.3) |
| `v1_3.custom_conversion.update` | 更新自定义转化 | `POST` `/open_api/v1.3/custom_conversion/update/` | 写入 | Custom Conversion Management > Create and Update Custom Conversion | 隔离验证 | [官方文档](https://business-api.tiktok.com/portal/docs/update-a-custom-conversion/v1.3) |
| `v1_3.event.track` | 报告单个应用、网站或线下事件，或批量报告多个应用、网站或线下事件 | `POST` `/open_api/v1.3/event/track/` | 写入 | Measurement > Report Conversion Event | 默认受限，隔离验证 | [官方文档](https://business-api.tiktok.com/portal/docs?id=1771101303285761) |
| `v1_3.offline.create` | 新建线下事件组 | `POST` `/open_api/v1.3/offline/create/` | 写入 | Offline Events Management > Create/Manage Offline Events | 隔离验证 | [官方文档](https://business-api.tiktok.com/portal/docs?id=1758427576470529) |
| `v1_3.offline.delete` | 删除线下事件组 | `POST` `/open_api/v1.3/offline/delete/` | 写入 | Offline Events Management > Create/Manage Offline Events | 隔离验证 | [官方文档](https://business-api.tiktok.com/portal/docs?id=1765596790860802) |
| `v1_3.offline.get` | 获取线下事件组 | `GET` `/open_api/v1.3/offline/get/` | 读取 | Offline Events Management > Read Offline Events | 生产权限受限 | [官方文档](https://business-api.tiktok.com/portal/docs?id=1765596808589313) |
| `v1_3.offline.update` | 更新线下事件组 | `POST` `/open_api/v1.3/offline/update/` | 写入 | Offline Events Management > Create/Manage Offline Events | 隔离验证 | [官方文档](https://business-api.tiktok.com/portal/docs?id=1765596741157889) |
| `v1_3.pixel.create` | 创建 Pixel | `POST` `/open_api/v1.3/pixel/create/` | 写入 | Pixel Management > Create and Update Pixels | 隔离验证 | [官方文档](https://business-api.tiktok.com/portal/docs?id=1740858779758593) |
| `v1_3.pixel.event.create` | 选择行业模板或自定义模板来定义你的事件 | `POST` `/open_api/v1.3/pixel/event/create/` | 写入 | Pixel Management > Create and Update Pixels | 隔离验证 | [官方文档](https://business-api.tiktok.com/portal/docs?id=1740858807646209) |
| `v1_3.pixel.event.delete` | 删除 Pixel 事件 | `POST` `/open_api/v1.3/pixel/event/delete/` | 写入 | Pixel Management > Create and Update Pixels | 隔离验证 | [官方文档](https://business-api.tiktok.com/portal/docs?id=1740858862104578) |
| `v1_3.pixel.event.stats` | 查看一段时间内的事件数据统计信息 | `GET` `/open_api/v1.3/pixel/event/stats/` | 读取 | Pixel Management > Pixel Level Reporting | 生产上游已响应，业务未通过 | [官方文档](https://business-api.tiktok.com/portal/docs?id=1740858904557570) |
| `v1_3.pixel.event.update` | 更新 Pixel 事件的名称和转化值 | `POST` `/open_api/v1.3/pixel/event/update/` | 写入 | Pixel Management > Create and Update Pixels | 隔离验证 | [官方文档](https://business-api.tiktok.com/portal/docs?id=1740858823774210) |
| `v1_3.pixel.instant_page.event` | 根据你的推广目标类型和优化目标，获取即时体验页面支持的事件 | `GET` `/open_api/v1.3/pixel/instant_page/event/` | 读取 | Pixel Management > Create and Update Pixels | 生产上游已响应，业务未通过 | [官方文档](https://business-api.tiktok.com/portal/docs/get-instant-page-events/v1.3) |
| `v1_3.pixel.list` | 获取 Pixel 信息列表 | `GET` `/open_api/v1.3/pixel/list/` | 读取 | Pixel Management > Read Pixels | 生产业务通过 | [官方文档](https://business-api.tiktok.com/portal/docs?id=1740858697598978) |
| `v1_3.pixel.update` | 更新 Pixel | `POST` `/open_api/v1.3/pixel/update/` | 写入 | Pixel Management > Create and Update Pixels | 隔离验证 | [官方文档](https://business-api.tiktok.com/portal/docs?id=1740858799524865) |
| `v1_3.subscription.get` | 获取订阅 | `GET` `/open_api/v1.3/subscription/get/` | 读取 | 按官方文档和实际授权核对 | 默认受限，隔离验证 | [官方文档](https://business-api.tiktok.com/portal/docs?id=1739093832125442) |
| `v1_3.subscription.subscribe` | 创建订阅 | `POST` `/open_api/v1.3/subscription/subscribe/` | 写入 | 按官方文档和实际授权核对 | 默认拦截注册，隔离验证 | [官方文档](https://business-api.tiktok.com/portal/docs?id=1739092028876801) |
| `v1_3.subscription.unsubscribe` | 取消订阅 | `POST` `/open_api/v1.3/subscription/unsubscribe/` | 写入 | 按官方文档和实际授权核对 | 默认受限，隔离验证 | [官方文档](https://business-api.tiktok.com/portal/docs?id=1739094758789122) |
