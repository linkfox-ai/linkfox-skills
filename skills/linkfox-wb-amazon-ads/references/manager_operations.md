# 广告实体方法、路径和构参

以下是 Amazon Ads 各操作的原生上游 method、path、媒体类型及请求形状。所有示例通过 `LinkFox.proxy_call`，外层 `requestMode` 固定为 `skill`，精确 `toolName` 为 `amazonAds/developerProxy`。`arguments` 是原请求对象，包括被代理的 Amazon 路径和正文字符串。以用户授权的 profileId、region 与业务对象替换示例占位。写操作先核对受影响对象和字段，并取得用户确认，空批次示例只说明 JSON 形状。GET 和 DELETE 省略正文。保护状态按 [账号保护](ads-protection.md) 处理。

| 操作 | 上游方法 | 上游路径 | 媒体类型 |
|---|---|---|---|
| SP 创建广告组 | `POST` | `sp/adGroups` | `application/vnd.spAdGroup.v3+json` |
| SP 创建预算规则 | `POST` | `sp/budgetRules` | `application/json` |
| SP 创建预算规则关联 | `POST` | `sp/budgetRulesAssociation` | `application/json` |
| SP 创建活动级否定关键词 | `POST` | `sp/campaignNegativeKeywords` | `application/vnd.spCampaignNegativeKeyword.v3+json` |
| SP 创建活动级否定定向 | `POST` | `sp/campaignNegativeTargets` | `application/vnd.spCampaignNegativeTargetingClause.v3+json` |
| SP 创建广告活动 | `POST` | `sp/campaigns` | `application/vnd.spCampaign.v3+json` |
| SP 创建关键词 | `POST` | `sp/keywords` | `application/vnd.spKeyword.v3+json` |
| SP 创建否定关键词 | `POST` | `sp/negativeKeywords` | `application/vnd.spNegativeKeyword.v3+json` |
| SP 创建否定定向 | `POST` | `sp/negativeTargets` | `application/vnd.spNegativeTargetingClause.v3+json` |
| SP 创建商品广告 | `POST` | `sp/productAds` | `application/vnd.spProductAd.v3+json` |
| SP 创建商品定向 | `POST` | `sp/targets` | `application/vnd.spTargetingClause.v3+json` |
| SP 查询广告组 | `POST` | `sp/adGroups/list` | `application/vnd.spAdGroup.v3+json` |
| SP 查询预算规则 | `GET` | `sp/budgetRules` | `默认` |
| SP 查询广告活动 | `POST` | `sp/campaigns/list` | `application/vnd.spCampaign.v3+json` |
| SP 查询关键词 | `POST` | `sp/keywords/list` | `application/vnd.spKeyword.v3+json` |
| SP 查询否定关键词 | `POST` | `sp/negativeKeywords/list` | `application/vnd.spNegativeKeyword.v3+json` |
| SP 查询商品广告 | `POST` | `sp/productAds/list` | `application/vnd.spProductAd.v3+json` |
| SP 查询商品定向 | `POST` | `sp/targets/list` | `application/vnd.spTargetingClause.v3+json` |
| SP 修改广告组 | `PUT` | `sp/adGroups` | `application/vnd.spAdGroup.v3+json` |
| SP 修改预算规则 | `PUT` | `sp/budgetRules` | `application/json` |
| SP 修改活动级否定关键词 | `PUT` | `sp/campaignNegativeKeywords` | `application/vnd.spCampaignNegativeKeyword.v3+json` |
| SP 修改活动级否定定向 | `PUT` | `sp/campaignNegativeTargets` | `application/vnd.spCampaignNegativeTargetingClause.v3+json` |
| SP 修改广告活动 | `PUT` | `sp/campaigns` | `application/vnd.spCampaign.v3+json` |
| SP 修改关键词 | `PUT` | `sp/keywords` | `application/vnd.spKeyword.v3+json` |
| SP 修改否定关键词 | `PUT` | `sp/negativeKeywords` | `application/vnd.spNegativeKeyword.v3+json` |
| SP 修改否定定向 | `PUT` | `sp/negativeTargets` | `application/vnd.spNegativeTargetingClause.v3+json` |
| SP 修改商品广告 | `PUT` | `sp/productAds` | `application/vnd.spProductAd.v3+json` |
| SP 修改商品定向 | `PUT` | `sp/targets` | `application/vnd.spTargetingClause.v3+json` |
| SB V3 Legacy 创建广告活动 | `POST` | `sb/campaigns` | `application/json` |
| SB V3 Legacy 查询广告组 | `GET` | `sb/adGroups` | `默认` |
| SB V3 Legacy 查询广告活动 | `GET` | `sb/campaigns` | `默认` |
| SB V3 Legacy 修改广告活动 | `PUT` | `sb/campaigns` | `application/json` |
| SB V4 创建广告组 | `POST` | `sb/v4/adGroups` | `application/vnd.sbadgroupresource.v4+json` |
| SB V4 创建广告 | `POST` | `sb/v4/ads/productCollection` | `application/vnd.sbadresource.v4+json` |
| SB V4 创建预算规则 | `POST` | `sb/budgetRules` | `application/json` |
| SB V4 创建广告活动 | `POST` | `sb/v4/campaigns` | `application/vnd.sbcampaignresource.v4+json` |
| SB V4 创建创意 | `POST` | `sb/ads/creatives/productCollection` | `application/vnd.sbAdCreativeResource.v4+json` |
| SB V4 创建关键词 | `POST` | `sb/keywords` | `application/json` |
| SB V4 创建商品定向 | `POST` | `sb/targets` | `application/json` |
| SB V4 查询广告组 | `POST` | `sb/v4/adGroups/list` | `application/vnd.sbadgroupresource.v4+json` |
| SB V4 查询广告 | `POST` | `sb/v4/ads/list` | `application/vnd.sbadresource.v4+json` |
| SB V4 查询预算规则 | `GET` | `sb/budgetRules` | `默认` |
| SB V4 查询广告活动 | `POST` | `sb/v4/campaigns/list` | `application/vnd.sbcampaignresource.v4+json` |
| SB V4 查询创意 | `POST` | `sb/ads/creatives/list` | `application/vnd.sbAdCreativeResource.v4+json` |
| SB V4 查询关键词 | `GET` | `sb/keywords` | `默认` |
| SB V4 查询商品定向 | `POST` | `sb/targets/list` | `application/json` |
| SB V4 修改广告组 | `PUT` | `sb/v4/adGroups` | `application/vnd.sbadgroupresource.v4+json` |
| SB V4 修改广告 | `PUT` | `sb/v4/ads` | `application/vnd.sbadresource.v4+json` |
| SB V4 修改预算规则 | `PUT` | `sb/budgetRules` | `application/json` |
| SB V4 修改广告活动 | `PUT` | `sb/v4/campaigns` | `application/vnd.sbcampaignresource.v4+json` |
| SB V4 修改关键词 | `PUT` | `sb/keywords` | `application/json` |
| SB V4 修改商品定向 | `PUT` | `sb/targets` | `application/json` |
| SD 创建广告组 | `POST` | `sd/adGroups` | `application/json` |
| SD 创建预算规则 | `POST` | `sd/budgetRules` | `application/json` |
| SD 创建广告活动 | `POST` | `sd/campaigns` | `application/json` |
| SD 创建创意 | `POST` | `sd/creatives` | `application/json` |
| SD 创建否定定向 | `POST` | `sd/negativeTargets` | `application/json` |
| SD 创建商品广告 | `POST` | `sd/productAds` | `application/json` |
| SD 创建商品定向 | `POST` | `sd/targets` | `application/json` |
| SD 查询广告组 | `GET` | `sd/adGroups` | `默认` |
| SD 查询预算规则 | `GET` | `sd/budgetRules` | `默认` |
| SD 查询广告活动 | `GET` | `sd/campaigns` | `默认` |
| SD 查询创意 | `GET` | `sd/creatives` | `默认` |
| SD 查询否定定向 | `GET` | `sd/negativeTargets` | `默认` |
| SD 查询商品广告 | `GET` | `sd/productAds` | `默认` |
| SD 查询商品定向 | `GET` | `sd/targets` | `默认` |
| SD 修改广告组 | `PUT` | `sd/adGroups` | `application/json` |
| SD 修改预算规则 | `PUT` | `sd/budgetRules` | `application/json` |
| SD 修改广告活动 | `PUT` | `sd/campaigns` | `application/json` |
| SD 修改创意 | `PUT` | `sd/creatives` | `application/json` |
| SD 修改否定定向 | `PUT` | `sd/negativeTargets` | `application/json` |
| SD 修改商品广告 | `PUT` | `sd/productAds` | `application/json` |
| SD 修改商品定向 | `PUT` | `sd/targets` | `application/json` |

## SP 创建广告组

```json
{"toolName":"amazonAds/developerProxy","requestMode":"skill","arguments":{"region":"NA","profileId":1234567890,"path":"sp/adGroups","method":"POST","body":"{\"adGroups\":[]}","contentType":"application/vnd.spAdGroup.v3+json"}}
```

## SP 创建预算规则

```json
{"toolName":"amazonAds/developerProxy","requestMode":"skill","arguments":{"region":"NA","profileId":1234567890,"path":"sp/budgetRules","method":"POST","body":"{\"budgetRules\":[]}","contentType":"application/json"}}
```

## SP 创建预算规则关联

```json
{"toolName":"amazonAds/developerProxy","requestMode":"skill","arguments":{"region":"NA","profileId":1234567890,"path":"sp/budgetRulesAssociation","method":"POST","body":"{\"budgetRulesAssociations\":[{\"ruleId\":\"example-rule\",\"campaignIds\":[\"1122334455\"]}]}","contentType":"application/json"}}
```

## SP 创建活动级否定关键词

```json
{"toolName":"amazonAds/developerProxy","requestMode":"skill","arguments":{"region":"NA","profileId":1234567890,"path":"sp/campaignNegativeKeywords","method":"POST","body":"{\"campaignNegativeKeywords\":[]}","contentType":"application/vnd.spCampaignNegativeKeyword.v3+json"}}
```

## SP 创建活动级否定定向

```json
{"toolName":"amazonAds/developerProxy","requestMode":"skill","arguments":{"region":"NA","profileId":1234567890,"path":"sp/campaignNegativeTargets","method":"POST","body":"{\"campaignNegativeTargetingClauses\":[]}","contentType":"application/vnd.spCampaignNegativeTargetingClause.v3+json"}}
```

## SP 创建广告活动

```json
{"toolName":"amazonAds/developerProxy","requestMode":"skill","arguments":{"region":"NA","profileId":1234567890,"path":"sp/campaigns","method":"POST","body":"{\"campaigns\":[]}","contentType":"application/vnd.spCampaign.v3+json"}}
```

## SP 创建关键词

```json
{"toolName":"amazonAds/developerProxy","requestMode":"skill","arguments":{"region":"NA","profileId":1234567890,"path":"sp/keywords","method":"POST","body":"{\"keywords\":[]}","contentType":"application/vnd.spKeyword.v3+json"}}
```

## SP 创建否定关键词

```json
{"toolName":"amazonAds/developerProxy","requestMode":"skill","arguments":{"region":"NA","profileId":1234567890,"path":"sp/negativeKeywords","method":"POST","body":"{\"negativeKeywords\":[]}","contentType":"application/vnd.spNegativeKeyword.v3+json"}}
```

## SP 创建否定定向

```json
{"toolName":"amazonAds/developerProxy","requestMode":"skill","arguments":{"region":"NA","profileId":1234567890,"path":"sp/negativeTargets","method":"POST","body":"{\"negativeTargetingClauses\":[]}","contentType":"application/vnd.spNegativeTargetingClause.v3+json"}}
```

## SP 创建商品广告

```json
{"toolName":"amazonAds/developerProxy","requestMode":"skill","arguments":{"region":"NA","profileId":1234567890,"path":"sp/productAds","method":"POST","body":"{\"productAds\":[]}","contentType":"application/vnd.spProductAd.v3+json"}}
```

## SP 创建商品定向

```json
{"toolName":"amazonAds/developerProxy","requestMode":"skill","arguments":{"region":"NA","profileId":1234567890,"path":"sp/targets","method":"POST","body":"{\"targetingClauses\":[]}","contentType":"application/vnd.spTargetingClause.v3+json"}}
```

## SP 查询广告组

```json
{"toolName":"amazonAds/developerProxy","requestMode":"skill","arguments":{"region":"NA","profileId":1234567890,"path":"sp/adGroups/list","method":"POST","body":"{\"maxResults\":100}","contentType":"application/vnd.spAdGroup.v3+json"}}
```

## SP 查询预算规则

```json
{"toolName":"amazonAds/developerProxy","requestMode":"skill","arguments":{"region":"NA","profileId":1234567890,"path":"sp/budgetRules","method":"GET","queryString":""}}
```

## SP 查询广告活动

```json
{"toolName":"amazonAds/developerProxy","requestMode":"skill","arguments":{"region":"NA","profileId":1234567890,"path":"sp/campaigns/list","method":"POST","body":"{\"maxResults\":100}","contentType":"application/vnd.spCampaign.v3+json"}}
```

## SP 查询关键词

```json
{"toolName":"amazonAds/developerProxy","requestMode":"skill","arguments":{"region":"NA","profileId":1234567890,"path":"sp/keywords/list","method":"POST","body":"{\"maxResults\":100}","contentType":"application/vnd.spKeyword.v3+json"}}
```

## SP 查询否定关键词

```json
{"toolName":"amazonAds/developerProxy","requestMode":"skill","arguments":{"region":"NA","profileId":1234567890,"path":"sp/negativeKeywords/list","method":"POST","body":"{\"maxResults\":100}","contentType":"application/vnd.spNegativeKeyword.v3+json"}}
```

## SP 查询商品广告

```json
{"toolName":"amazonAds/developerProxy","requestMode":"skill","arguments":{"region":"NA","profileId":1234567890,"path":"sp/productAds/list","method":"POST","body":"{\"maxResults\":100}","contentType":"application/vnd.spProductAd.v3+json"}}
```

## SP 查询商品定向

```json
{"toolName":"amazonAds/developerProxy","requestMode":"skill","arguments":{"region":"NA","profileId":1234567890,"path":"sp/targets/list","method":"POST","body":"{\"maxResults\":100}","contentType":"application/vnd.spTargetingClause.v3+json"}}
```

## SP 修改广告组

```json
{"toolName":"amazonAds/developerProxy","requestMode":"skill","arguments":{"region":"NA","profileId":1234567890,"path":"sp/adGroups","method":"PUT","body":"{\"adGroups\":[]}","contentType":"application/vnd.spAdGroup.v3+json"}}
```

## SP 修改预算规则

```json
{"toolName":"amazonAds/developerProxy","requestMode":"skill","arguments":{"region":"NA","profileId":1234567890,"path":"sp/budgetRules","method":"PUT","body":"{\"budgetRules\":[]}","contentType":"application/json"}}
```

## SP 修改活动级否定关键词

```json
{"toolName":"amazonAds/developerProxy","requestMode":"skill","arguments":{"region":"NA","profileId":1234567890,"path":"sp/campaignNegativeKeywords","method":"PUT","body":"{\"campaignNegativeKeywords\":[]}","contentType":"application/vnd.spCampaignNegativeKeyword.v3+json"}}
```

## SP 修改活动级否定定向

```json
{"toolName":"amazonAds/developerProxy","requestMode":"skill","arguments":{"region":"NA","profileId":1234567890,"path":"sp/campaignNegativeTargets","method":"PUT","body":"{\"campaignNegativeTargetingClauses\":[]}","contentType":"application/vnd.spCampaignNegativeTargetingClause.v3+json"}}
```

## SP 修改广告活动

```json
{"toolName":"amazonAds/developerProxy","requestMode":"skill","arguments":{"region":"NA","profileId":1234567890,"path":"sp/campaigns","method":"PUT","body":"{\"campaigns\":[]}","contentType":"application/vnd.spCampaign.v3+json"}}
```

## SP 修改关键词

```json
{"toolName":"amazonAds/developerProxy","requestMode":"skill","arguments":{"region":"NA","profileId":1234567890,"path":"sp/keywords","method":"PUT","body":"{\"keywords\":[]}","contentType":"application/vnd.spKeyword.v3+json"}}
```

## SP 修改否定关键词

```json
{"toolName":"amazonAds/developerProxy","requestMode":"skill","arguments":{"region":"NA","profileId":1234567890,"path":"sp/negativeKeywords","method":"PUT","body":"{\"negativeKeywords\":[]}","contentType":"application/vnd.spNegativeKeyword.v3+json"}}
```

## SP 修改否定定向

```json
{"toolName":"amazonAds/developerProxy","requestMode":"skill","arguments":{"region":"NA","profileId":1234567890,"path":"sp/negativeTargets","method":"PUT","body":"{\"negativeTargetingClauses\":[]}","contentType":"application/vnd.spNegativeTargetingClause.v3+json"}}
```

## SP 修改商品广告

```json
{"toolName":"amazonAds/developerProxy","requestMode":"skill","arguments":{"region":"NA","profileId":1234567890,"path":"sp/productAds","method":"PUT","body":"{\"productAds\":[]}","contentType":"application/vnd.spProductAd.v3+json"}}
```

## SP 修改商品定向

```json
{"toolName":"amazonAds/developerProxy","requestMode":"skill","arguments":{"region":"NA","profileId":1234567890,"path":"sp/targets","method":"PUT","body":"{\"targetingClauses\":[]}","contentType":"application/vnd.spTargetingClause.v3+json"}}
```

## SB V3 Legacy 创建广告活动

```json
{"toolName":"amazonAds/developerProxy","requestMode":"skill","arguments":{"region":"NA","profileId":1234567890,"path":"sb/campaigns","method":"POST","body":"{}","contentType":"application/json"}}
```

## SB V3 Legacy 查询广告组

```json
{"toolName":"amazonAds/developerProxy","requestMode":"skill","arguments":{"region":"NA","profileId":1234567890,"path":"sb/adGroups","method":"GET","queryString":"startIndex=0&count=100"}}
```

## SB V3 Legacy 查询广告活动

```json
{"toolName":"amazonAds/developerProxy","requestMode":"skill","arguments":{"region":"NA","profileId":1234567890,"path":"sb/campaigns","method":"GET","queryString":"startIndex=0&count=100"}}
```

## SB V3 Legacy 修改广告活动

```json
{"toolName":"amazonAds/developerProxy","requestMode":"skill","arguments":{"region":"NA","profileId":1234567890,"path":"sb/campaigns","method":"PUT","body":"{}","contentType":"application/json"}}
```

## SB V4 创建广告组

```json
{"toolName":"amazonAds/developerProxy","requestMode":"skill","arguments":{"region":"NA","profileId":1234567890,"path":"sb/v4/adGroups","method":"POST","body":"{}","contentType":"application/vnd.sbadgroupresource.v4+json","accept":"application/vnd.sbadgroupresource.v4+json"}}
```

## SB V4 创建广告

```json
{"toolName":"amazonAds/developerProxy","requestMode":"skill","arguments":{"region":"NA","profileId":1234567890,"path":"sb/v4/ads/productCollection","method":"POST","body":"{}","contentType":"application/vnd.sbadresource.v4+json","accept":"application/vnd.sbadresource.v4+json"}}
```

## SB V4 创建预算规则

```json
{"toolName":"amazonAds/developerProxy","requestMode":"skill","arguments":{"region":"NA","profileId":1234567890,"path":"sb/budgetRules","method":"POST","body":"{\"budgetRules\":[]}","contentType":"application/json","accept":"application/json"}}
```

## SB V4 创建广告活动

```json
{"toolName":"amazonAds/developerProxy","requestMode":"skill","arguments":{"region":"NA","profileId":1234567890,"path":"sb/v4/campaigns","method":"POST","body":"{}","contentType":"application/vnd.sbcampaignresource.v4+json","accept":"application/vnd.sbcampaignresource.v4+json"}}
```

## SB V4 创建创意

```json
{"toolName":"amazonAds/developerProxy","requestMode":"skill","arguments":{"region":"NA","profileId":1234567890,"path":"sb/ads/creatives/productCollection","method":"POST","body":"{\"adId\":\"998877\",\"creative\":{\"asins\":[\"B0EXAMPLE\"],\"headline\":\"Example\"}}","contentType":"application/vnd.sbAdCreativeResource.v4+json","accept":"application/vnd.sbAdCreativeResource.v4+json"}}
```

## SB V4 创建关键词

```json
{"toolName":"amazonAds/developerProxy","requestMode":"skill","arguments":{"region":"NA","profileId":1234567890,"path":"sb/keywords","method":"POST","body":"{}","contentType":"application/json","accept":"application/vnd.sbkeywordresponse.v3+json"}}
```

## SB V4 创建商品定向

```json
{"toolName":"amazonAds/developerProxy","requestMode":"skill","arguments":{"region":"NA","profileId":1234567890,"path":"sb/targets","method":"POST","body":"{}","contentType":"application/json"}}
```

## SB V4 查询广告组

```json
{"toolName":"amazonAds/developerProxy","requestMode":"skill","arguments":{"region":"NA","profileId":1234567890,"path":"sb/v4/adGroups/list","method":"POST","body":"{\"maxResults\":100}","contentType":"application/vnd.sbadgroupresource.v4+json","accept":"application/vnd.sbadgroupresource.v4+json"}}
```

## SB V4 查询广告

```json
{"toolName":"amazonAds/developerProxy","requestMode":"skill","arguments":{"region":"NA","profileId":1234567890,"path":"sb/v4/ads/list","method":"POST","body":"{\"maxResults\":100}","contentType":"application/vnd.sbadresource.v4+json","accept":"application/vnd.sbadresource.v4+json"}}
```

## SB V4 查询预算规则

```json
{"toolName":"amazonAds/developerProxy","requestMode":"skill","arguments":{"region":"NA","profileId":1234567890,"path":"sb/budgetRules","method":"GET","queryString":"pageSize=100","accept":"application/json"}}
```

## SB V4 查询广告活动

```json
{"toolName":"amazonAds/developerProxy","requestMode":"skill","arguments":{"region":"NA","profileId":1234567890,"path":"sb/v4/campaigns/list","method":"POST","body":"{\"maxResults\":100}","contentType":"application/vnd.sbcampaignresource.v4+json","accept":"application/vnd.sbcampaignresource.v4+json"}}
```

## SB V4 查询创意

```json
{"toolName":"amazonAds/developerProxy","requestMode":"skill","arguments":{"region":"NA","profileId":1234567890,"path":"sb/ads/creatives/list","method":"POST","body":"{\"maxResults\":100,\"adId\":\"998877\"}","contentType":"application/vnd.sbAdCreativeResource.v4+json","accept":"application/vnd.sbAdCreativeResource.v4+json"}}
```

## SB V4 查询关键词

```json
{"toolName":"amazonAds/developerProxy","requestMode":"skill","arguments":{"region":"NA","profileId":1234567890,"path":"sb/keywords","method":"GET","queryString":"startIndex=0&count=100","accept":"application/vnd.sbkeyword.v3+json"}}
```

## SB V4 查询商品定向

```json
{"toolName":"amazonAds/developerProxy","requestMode":"skill","arguments":{"region":"NA","profileId":1234567890,"path":"sb/targets/list","method":"POST","body":"{\"maxResults\":100}","contentType":"application/json"}}
```

## SB V4 修改广告组

```json
{"toolName":"amazonAds/developerProxy","requestMode":"skill","arguments":{"region":"NA","profileId":1234567890,"path":"sb/v4/adGroups","method":"PUT","body":"{}","contentType":"application/vnd.sbadgroupresource.v4+json","accept":"application/vnd.sbadgroupresource.v4+json"}}
```

## SB V4 修改广告

```json
{"toolName":"amazonAds/developerProxy","requestMode":"skill","arguments":{"region":"NA","profileId":1234567890,"path":"sb/v4/ads","method":"PUT","body":"{}","contentType":"application/vnd.sbadresource.v4+json","accept":"application/vnd.sbadresource.v4+json"}}
```

## SB V4 修改预算规则

```json
{"toolName":"amazonAds/developerProxy","requestMode":"skill","arguments":{"region":"NA","profileId":1234567890,"path":"sb/budgetRules","method":"PUT","body":"{\"budgetRules\":[]}","contentType":"application/json","accept":"application/json"}}
```

## SB V4 修改广告活动

```json
{"toolName":"amazonAds/developerProxy","requestMode":"skill","arguments":{"region":"NA","profileId":1234567890,"path":"sb/v4/campaigns","method":"PUT","body":"{}","contentType":"application/vnd.sbcampaignresource.v4+json","accept":"application/vnd.sbcampaignresource.v4+json"}}
```

## SB V4 修改关键词

```json
{"toolName":"amazonAds/developerProxy","requestMode":"skill","arguments":{"region":"NA","profileId":1234567890,"path":"sb/keywords","method":"PUT","body":"{}","contentType":"application/json","accept":"application/vnd.sbkeywordresponse.v3+json"}}
```

## SB V4 修改商品定向

```json
{"toolName":"amazonAds/developerProxy","requestMode":"skill","arguments":{"region":"NA","profileId":1234567890,"path":"sb/targets","method":"PUT","body":"{}","contentType":"application/json"}}
```

## SD 创建广告组

```json
{"toolName":"amazonAds/developerProxy","requestMode":"skill","arguments":{"region":"NA","profileId":1234567890,"path":"sd/adGroups","method":"POST","body":"[]","contentType":"application/json"}}
```

## SD 创建预算规则

```json
{"toolName":"amazonAds/developerProxy","requestMode":"skill","arguments":{"region":"NA","profileId":1234567890,"path":"sd/budgetRules","method":"POST","body":"{\"budgetRulesDetails\":[]}","contentType":"application/json"}}
```

## SD 创建广告活动

```json
{"toolName":"amazonAds/developerProxy","requestMode":"skill","arguments":{"region":"NA","profileId":1234567890,"path":"sd/campaigns","method":"POST","body":"[]","contentType":"application/json"}}
```

## SD 创建创意

```json
{"toolName":"amazonAds/developerProxy","requestMode":"skill","arguments":{"region":"NA","profileId":1234567890,"path":"sd/creatives","method":"POST","body":"[]","contentType":"application/json"}}
```

## SD 创建否定定向

```json
{"toolName":"amazonAds/developerProxy","requestMode":"skill","arguments":{"region":"NA","profileId":1234567890,"path":"sd/negativeTargets","method":"POST","body":"[]","contentType":"application/json"}}
```

## SD 创建商品广告

```json
{"toolName":"amazonAds/developerProxy","requestMode":"skill","arguments":{"region":"NA","profileId":1234567890,"path":"sd/productAds","method":"POST","body":"[]","contentType":"application/json"}}
```

## SD 创建商品定向

```json
{"toolName":"amazonAds/developerProxy","requestMode":"skill","arguments":{"region":"NA","profileId":1234567890,"path":"sd/targets","method":"POST","body":"[]","contentType":"application/json"}}
```

## SD 查询广告组

```json
{"toolName":"amazonAds/developerProxy","requestMode":"skill","arguments":{"region":"NA","profileId":1234567890,"path":"sd/adGroups","method":"GET","queryString":"startIndex=0&count=100"}}
```

## SD 查询预算规则

```json
{"toolName":"amazonAds/developerProxy","requestMode":"skill","arguments":{"region":"NA","profileId":1234567890,"path":"sd/budgetRules","method":"GET","queryString":""}}
```

## SD 查询广告活动

```json
{"toolName":"amazonAds/developerProxy","requestMode":"skill","arguments":{"region":"NA","profileId":1234567890,"path":"sd/campaigns","method":"GET","queryString":"startIndex=0&count=100"}}
```

## SD 查询创意

```json
{"toolName":"amazonAds/developerProxy","requestMode":"skill","arguments":{"region":"NA","profileId":1234567890,"path":"sd/creatives","method":"GET","queryString":"startIndex=0&count=100"}}
```

## SD 查询否定定向

```json
{"toolName":"amazonAds/developerProxy","requestMode":"skill","arguments":{"region":"NA","profileId":1234567890,"path":"sd/negativeTargets","method":"GET","queryString":"startIndex=0&count=100"}}
```

## SD 查询商品广告

```json
{"toolName":"amazonAds/developerProxy","requestMode":"skill","arguments":{"region":"NA","profileId":1234567890,"path":"sd/productAds","method":"GET","queryString":"startIndex=0&count=100"}}
```

## SD 查询商品定向

```json
{"toolName":"amazonAds/developerProxy","requestMode":"skill","arguments":{"region":"NA","profileId":1234567890,"path":"sd/targets","method":"GET","queryString":"startIndex=0&count=100"}}
```

## SD 修改广告组

```json
{"toolName":"amazonAds/developerProxy","requestMode":"skill","arguments":{"region":"NA","profileId":1234567890,"path":"sd/adGroups","method":"PUT","body":"[]","contentType":"application/json"}}
```

## SD 修改预算规则

```json
{"toolName":"amazonAds/developerProxy","requestMode":"skill","arguments":{"region":"NA","profileId":1234567890,"path":"sd/budgetRules","method":"PUT","body":"{\"budgetRulesDetails\":[]}","contentType":"application/json"}}
```

## SD 修改广告活动

```json
{"toolName":"amazonAds/developerProxy","requestMode":"skill","arguments":{"region":"NA","profileId":1234567890,"path":"sd/campaigns","method":"PUT","body":"[]","contentType":"application/json"}}
```

## SD 修改创意

```json
{"toolName":"amazonAds/developerProxy","requestMode":"skill","arguments":{"region":"NA","profileId":1234567890,"path":"sd/creatives","method":"PUT","body":"[]","contentType":"application/json"}}
```

## SD 修改否定定向

```json
{"toolName":"amazonAds/developerProxy","requestMode":"skill","arguments":{"region":"NA","profileId":1234567890,"path":"sd/negativeTargets","method":"PUT","body":"[]","contentType":"application/json"}}
```

## SD 修改商品广告

```json
{"toolName":"amazonAds/developerProxy","requestMode":"skill","arguments":{"region":"NA","profileId":1234567890,"path":"sd/productAds","method":"PUT","body":"[]","contentType":"application/json"}}
```

## SD 修改商品定向

```json
{"toolName":"amazonAds/developerProxy","requestMode":"skill","arguments":{"region":"NA","profileId":1234567890,"path":"sd/targets","method":"PUT","body":"[]","contentType":"application/json"}}
```
