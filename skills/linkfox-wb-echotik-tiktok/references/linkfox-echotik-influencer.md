# EchoTik TikTok Influencer Profiles and Trends API 参考

## 通用调用规范

调用 `LinkFox.proxy_call`，在工具参数外层设置 `requestMode: skill`，原请求对象直接放入 `arguments`。WorkBuddy 提供授权。日期为有效 `yyyy-MM-dd`，ID 必须是字符串。只在必要且用户允许时读取联系人信息。

## 批量达人详情

- 精确 `toolName`：`echotik/influencer/detail`
- 上游：`GET /api/v3/echotik/influencer/detail`
- 官方文档：https://opendocs.echotik.live/echotik/influencer/detail.md

### 请求参数

| 参数 | 类型 | 必填 | 默认值 | 说明 |
|---|---|---|---|---|
| `userIds` | array<string> | 否 | - | 两组列表必须二选一；最多10个，去重后以英文逗号传给上游。userIds为数字ID；uniqueIds为账号，不带@或URL。 |
| `uniqueIds` | array<string> | 否 | - | 两组列表必须二选一；最多10个，去重后以英文逗号传给上游。userIds为数字ID；uniqueIds为账号，不带@或URL。 |

`userIds` 每项须为1到100位数字字符串；`uniqueIds` 每项为1到100位字母、数字、句点或下划线。去除首尾空白后校验，不能传 `@账号` 或URL。单次输入条数在去重前不得超过10。

### data 对象字段

| 字段 | 类型 | 说明 |
|---|---|---|
| `avatar` | string | avatar |
| `avg30dPrice` | number | avg_30d_price |
| `category` | string | category |
| `contactEmail` | string | contact_email |
| `ecScore` | number | ec_score |
| `firstCrawlDt` | integer (64-bit) | first_crawl_dt |
| `gender` | string | gender |
| `influencerVideoDurationLevel` | string | influencer_video_duration_level |
| `influencerVideoPublishHour` | string | influencer_video_publish_hour |
| `influencerVideoPublishWeek` | string | influencer_video_publish_week |
| `interactionRate` | number | interaction_rate |
| `language` | string | language |
| `mostCategoryProduct` | string | most_category_product |
| `mostViewsVideo` | string | most_views_video |
| `nickName` | string | nick_name |
| `offMark` | integer (64-bit) | off_mark |
| `perVideoProductViewsAvg7dCnt` | integer (64-bit) | per_video_product_views_avg_7d_cnt |
| `region` | string | region |
| `salesFlag` | integer (64-bit) | sales_flag |
| `sellerId` | string | seller_id |
| `showCaseFlag` | integer (64-bit) | show_case_flag |
| `signature` | string | signature |
| `totalCommentsCnt` | integer (64-bit) | total_comments_cnt |
| `totalDigg1dCnt` | integer (64-bit) | total_digg_1d_cnt |
| `totalDigg30dCnt` | integer (64-bit) | total_digg_30d_cnt |
| `totalDigg7dCnt` | integer (64-bit) | total_digg_7d_cnt |
| `totalDigg90dCnt` | integer (64-bit) | total_digg_90d_cnt |
| `totalDiggCnt` | integer (64-bit) | total_digg_cnt |
| `totalFollowers1dCnt` | integer (64-bit) | total_followers_1d_cnt |
| `totalFollowers30dCnt` | integer (64-bit) | total_followers_30d_cnt |
| `totalFollowers7dCnt` | integer (64-bit) | total_followers_7d_cnt |
| `totalFollowers90dCnt` | integer (64-bit) | total_followers_90d_cnt |
| `totalFollowersCnt` | integer (64-bit) | total_followers_cnt |
| `totalFollowingCnt` | integer (64-bit) | total_following_cnt |
| `totalLikesCnt` | integer (64-bit) | total_likes_cnt |
| `totalLiveCnt` | integer (64-bit) | total_live_cnt |
| `totalPostVideoCnt` | integer (64-bit) | total_post_video_cnt |
| `totalProduct30dCnt` | integer (64-bit) | total_product_30d_cnt |
| `totalProductCnt` | integer (64-bit) | total_product_cnt |
| `totalSaleCnt` | integer (64-bit) | total_sale_cnt |
| `totalSaleGmv30dAmt` | number | total_sale_gmv_30d_amt |
| `totalSaleGmvAmt` | number | total_sale_gmv_amt |
| `totalSharesCnt` | integer (64-bit) | total_shares_cnt |
| `totalVideoProduct30dCnt` | integer (64-bit) | total_video_product_30d_cnt |
| `totalVideoSale30dCnt` | integer (64-bit) | total_video_sale_30d_cnt |
| `totalViewsCnt` | integer (64-bit) | total_views_cnt |
| `uniqueId` | string | unique_id |
| `userId` | string | user_id |

## 达人历史趋势

- 精确 `toolName`：`echotik/influencer/trend`
- 上游：`GET /api/v3/echotik/influencer/trend`
- 官方文档：https://opendocs.echotik.live/echotik/influencer/trend.md

### 请求参数

| 参数 | 类型 | 必填 | 默认值 | 说明 |
|---|---|---|---|---|
| `userId` | string | 是 | - | 达人ID |
| `startDate` | string | 是 | - | 筛选时间范围，yyyy-MM-dd格式 |
| `endDate` | string | 是 | - | 筛选时间范围，yyyy-MM-dd格式 |
| `pageNum` | integer | 否 | 1 | 本服务范围1到100000 |
| `pageSize` | integer | 否 | 10 | 本服务范围1到10；一次只查询一页 |

`userId` 须为1到100位数字字符串。仅支持最近180天历史，开始日期不得早于服务端当天减180天，结束日期不得晚于当天，且开始日期不得晚于结束日期；必须为有效日历日期，不自动翻页。分页默认值用于字段省略；显式null不使用默认值。

### data 对象字段

| 字段 | 类型 | 说明 |
|---|---|---|
| `dt` | string | 日期 |
| `totalCommentsCnt` | integer (64-bit) | 总评论量 |
| `totalDigg1dCnt` | integer (64-bit) | 近1天点赞增量 |
| `totalDiggCnt` | integer (64-bit) | 总点赞量 |
| `totalFollowers1dCnt` | integer (64-bit) | 近1天粉丝增量 |
| `totalFollowersCnt` | integer (64-bit) | 总粉丝量 |
| `totalLiveCnt` | integer (64-bit) | 总直播场次 |
| `totalPostVideoCnt` | integer (64-bit) | 总发布视频数 |
| `totalSale1dCnt` | integer (64-bit) | 近1天销量（预估） |
| `totalSaleGmv1dAmt` | number | 近1天GMV（预估） |
| `totalSharesCnt` | integer (64-bit) | 总分享量 |
| `totalViewsCnt` | integer (64-bit) | 总播放量 |
| `userId` | string | 达人ID |

## 公共响应

| 字段 | 类型 | 说明 |
|---|---|---|
| errcode | integer | 网关成功为200；必须结合响应体判断 |
| errmsg | string | 网关安全提示 |
| data | array<object> | 当前请求返回的记录列表 |
| total | integer | 本次记录数，不是全量匹配数 |
| requestId | string/null | 上游请求ID |
| costToken | integer / decimal string | 实际返回的计费 Token；小数Token保留为十进制字符串，不取整 |
| costCredit | integer | 实际返回的算力，最终以当前请求为准 |
| columns | array<object> | 渲染列元数据 |
| type | string | `tableListWorkbenches` |

结构示例：`{"errcode":200,"data":[{"userId":"6787875411281134598","uniqueId":"jeffreestar"}],"total":1,"requestId":"example","costToken":9000,"costCredit":5}`。示例仅展示形状，非完整生产响应；实际记录字段以上述各端点定义为准。

公开网关使用camelCase请求/记录字段；达人批量查询接收数组，由后端转为供应商GET的逗号分隔 `user_ids` 或 `unique_ids`。不要直接传逗号字符串或供应商 `code=0` 包络。记录中缺失或null的字段均按未知处理；金额字段保留原数值，未明确币种或金额单位时不自行换算。

## 错误处理与计费

先区分 MCP/代理错误，再解析业务 JSON。`errcode=200` 且响应结构有效才作为成功。`400` 修正参数，`10006` 表示本次无数据，`30001` 为上游业务拒绝。未经用户明确要求，不翻页、不换参数或自动重试。每次成功查询预计消耗 5 算力，按实际返回的费用呈现；缺失费用字段不补写、不从旧客户端推断。401/402 依 [onboarding.md](onboarding.md) 分流。

## MCP 示例

### 批量达人画像

```json
{"toolName":"echotik/influencer/detail","requestMode":"skill","arguments":{"uniqueIds":["example_creator"]}}
```

### 单个达人历史趋势

```json
{"toolName":"echotik/influencer/trend","requestMode":"skill","arguments":{"userId":"6787875411281134598","startDate":"2026-11-01","endDate":"2026-11-07","pageNum":1,"pageSize":10}}
```
