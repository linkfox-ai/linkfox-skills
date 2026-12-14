# 模型目录与配置

同一请求中复用已取得的当前环境模型配置。缺少实时配置时引用本页及对应业务页的随包参数，并说明其来源。

## 查询通用生图模型

执行以下命令，从公开 API 读取实时目录：

```text
python -X utf8 <skill-root>/scripts/local/list_image_models.py
```

- 请求为 `GET ${LINKFOX_AI_API_URL}/image/model/config/list?bizType=201`，超时 5 秒，无请求体。默认配置地址为 `https://ai-api.linkfox.com`，测试环境使用 `https://test-ai-api.linkfox.com`。已设置配置地址的环境查询失败时在该环境内使用随包参考。
- 请求头为 `Referer: https://wiki.linkfox.com/`、`User-Agent: LinkFox-Skill/2.0` 和 `REQUEST_MODE: skill`。这是公开 API，调用无需会话或授权凭证。
- 响应以 HTTP 成功、业务 `code=200`（兼容字符串 `"200"`）和 `data` 数组为准。脚本筛除维护模型并按模型请求值去重，输出 `source=remote` 和 `models`。展示名称、分辨率、宽高比、质量档位和参考图上限。内部用 `requestValue` 构造 `provider`。成功返回空目录或未列出所问模型时，如实说明当前目录情况。
- 请求超时、HTTP 错误或响应结构无效时，脚本以非零状态退出。报告实时查询不可用，按 [通用生图随包配置](#通用生图随包配置) 提供参考。
- 需要继续用户已授权的生图任务时，沿用用户明确选择或参考本页已知参数。调用生成接口会创建任务，不应用于探测目录。

## 查询业务模型配置

描述或选择套图、修图、图转视频、口播、复刻、编辑或翻译模型前，针对当前业务查一次配置并复用。按下表选 `bizType`，例如查询图转视频模型：

```text
python -X utf8 <skill-root>/scripts/local/list_image_models.py --biz-type 30
```

业务需要限定可选模型时，可传 `--allowed-models` 加 JSON 字符串数组。脚本对本次查询直接读取公开配置，图片入口使用 `/image/model/config/list`，视频入口使用 `/image/video/model/config/list`。配置查询不创建任务。网络失败后按当前业务 reference 内的随包配置继续说明并标注来源。实时目录正常返回空列表、停用模型或未给出可下发值时应照实说明；未知 `requestValue` 保留为 `null`，不得猜测并试投任务。

## 按业务类型选择模型

| 业务类型 `bizType` | 能力 | 当前配置中的请求值与限制 |
|---|---|---|
| 201 | [通用生图](linkfox-aigc-imagegen.md) | 图片 `apiCode` 或已知兼容别名，入口上限 10 张 |
| 71 | [商品营销套图](linkfox-aigc-product-suite.md) | 对应入口图片 `apiCode`，同时遵守套图素材数量约束 |
| 69 | [服装营销套图](linkfox-aigc-clothing-suite.md) | 对应入口图片 `apiCode`，同时遵守服装素材数量约束 |
| 61 | [智能修图](linkfox-aigc-image-edit.md) | 对应入口图片 `apiCode`，仅一张原图 |
| 62 | [多图融合](linkfox-aigc-multi-image-edit.md) | 对应入口图片 `apiCode`，以模型和融合入口的参考图上限为准 |
| 88 | [通用单图视频](linkfox-aigc-videogen.md)、[多参考图视频](linkfox-aigc-videogen-multi.md) | 按视频 `code` 或已知兼容值选取，依据两种入口各自的模式和素材限制 |
| 30 | [图转视频](linkfox-aigc-image-to-video.md) | 图转视频的 `videoType`，同时检查模板、首尾帧、参考图和参考视频的组合 |
| 73 | [带货口播](linkfox-aigc-sales-video.md) | 带货口播的 `videoType`，按当前能力配时长和分辨率 |
| 89 | [视频复刻](linkfox-aigc-video-reclone.md) | 复刻的 `videoType`，按当前能力判断生视频时长 |
| 95 | [视频编辑](linkfox-aigc-video-edit.md) | 编辑的 `videoType`，核对跟随原视频或固定时长模式 |
| 96 | [视频翻译](linkfox-aigc-video-translate.md) | 翻译的 `videoType`，跟随原视频时长 |

生文按 [生文模型表](linkfox-aigc-textgen.md#创建参数) 选择，不走图片或视频目录。

已有配置时按 `name` 展示可读名称，按 `code`、`apiCode` 或既有映射构参。检查 `supportedRatios`、`supportedResolutions`、`supportedDurations`、`supportedQualities`、`defaultResolution` 和 `refImageCount`。视频另核对 `supportVoice`、`supportLastFrame`、`supportCamera`、`supportEcoMode`、`supportPromptExpand`、`extraConfig.supportModes`。动态配置给出的参考图上限仍受业务接口上限约束。过滤 `isMaintenance=true`，同一模型有多个渠道时保留一份适用配置，避免合并出不存在的参数组合。成功返回空列表、模型缺失或维护是有效结果，不能用静态表恢复该模型。有效的实时配置优先于随包表；用户已选模型时按其需要履行，参数非法时报告实际原因。

## 通用生图随包配置

| 模型 | 内部请求值 | 分辨率 | 画面比例 | 质量档位 | 参考图上限 |
|---|---|---|---|---|---|
| LF全能模型 | `LF_BN_1` | 1K | 1:1 / 16:9 / 9:16 / 3:4 / 4:3 / 3:2 / 2:3 / 4:5 / 5:4 / 21:9 | — | 6 |
| LF全能模型 2 | `LF_BN_2` | 1K / 2K / 4K | 1:1 / 16:9 / 9:16 / 3:4 / 4:3 / 3:2 / 2:3 / 4:5 / 5:4 / 21:9 | — | 10 |
| LF全能模型 Pro | `LF_BN_3` | 1K / 2K / 4K | 1:1 / 16:9 / 9:16 / 3:4 / 4:3 / 3:2 / 2:3 / 4:5 / 5:4 / 21:9 | — | 10 |
| LF智能模型 G-2 | `LF_GT_1` | 1K / 2K / 4K | 1:1 / 3:4 / 4:3 / 2:3 / 3:2 / 9:16 / 16:9 / 4:5 / 5:4 / 21:9 / 9:21 | low / medium / high | 10 |
| Linkfox-Image-1 | `LF_AD_1` | 2K | 1:1 / 2:3 / 3:2 / 3:4 / 4:3 / 9:16 / 16:9 / 21:9 | — | 4 |
| Wan 2.7 | `LF_WN_1` | 1K / 2K | 1:1 / 1:4 / 4:1 / 3:2 / 2:3 / 3:4 / 4:3 / 4:5 / 5:4 / 16:9 / 9:16 / 21:9 | — | 6 |
| Seedream 5.0 | `LF_SD_1` | 2K | 1:1 / 3:4 / 4:3 / 9:16 / 16:9 / 3:2 / 2:3 / 21:9 | — | 6 |
| LF智能模型 G-2.5 Sunburst | `LF_GT_2` | 1K / 2K / 4K | 1:1 / 3:4 / 4:3 / 2:3 / 3:2 / 9:16 / 16:9 / 4:5 / 5:4 / 21:9 / 9:21 | low / medium / high / xhigh / max | 10 |
| LF智能模型 G-2.5 Flare | `LF_GT_2_F` | 1K / 2K / 4K | 1:1 / 3:4 / 4:3 / 2:3 / 3:2 / 9:16 / 16:9 / 4:5 / 5:4 / 21:9 / 9:21 | low / medium / high / xhigh / max | 10 |
| Seedream 5.0 Pro | `LF_SD_2` | 1K / 2K | 1:1 / 3:4 / 4:3 / 9:16 / 16:9 / 3:2 / 2:3 / 21:9 | — | 6 |
