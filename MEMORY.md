# Jazz For Real 交接记忆

## 2026-12-13 · 规划基线

已从本地 bundle 导入 docs/jfr-taste-studio。f5b1ddf 基于 9fb41c7，新增 README、[规划](docs/TASTE-STUDIO.md)、[实验](lab/groove-01.md) 和 [试听表](core/templates/listening-round.md)。仅完成规划，Studio 尚未实现。原工作树有独立未提交内容，不自动纳入。

- Vol. 01 共 14 曲，首曲为本地录音，另有 13 个成功 r2a 任务。00:35–01:00 是生产参考段，未确认是最喜欢的片段。任务成功、人工喜欢、适合作参考分开记录。Groove 01 还没有评分。
- 下一步在独立工作分支做只读导入。按 release_id 和 track_no 对齐 [曲目](releases/2026-12-12_nocturnal-urban-jazz-v1/tracks.json)、[任务](releases/2026-12-12_nocturnal-urban-jazz-v1/manifest.json) 和 [时间轴](releases/2026-12-12_nocturnal-urban-jazz-v1/timestamps.txt)，校验标题和文件名。缺媒体显示待关联，未知参数留空，不反推 Prompt。
- Python 仅监听 127.0.0.1，SQLite 是唯一可写记录。按内容指纹重关联，片段引用起止毫秒，重复导入保留来源。原话与待验证推断分开，撤回保留证据。首版不接生成或登录。
- CURRENT.md 导出问题、ID、时间段、原话、决定、假设与下一步。新会话按 [协作约定](AGENTS.md) 恢复。开发后在这里更新分支、验证结果、阻塞和下一步，私人反馈只留本机。

## 2026-12-13 · codex/jfr-studio

[试听页与启动步骤](studio/README.md) 已实现 Vol. 01 只读关联、循环选段、原话与用途、草稿、撤回、恢复和 CURRENT.md 导出。原素材目录验证 14/14 可用。Chrome 临时库实测两种格式、两个草稿、刷新和撤回。回归测试见 studio/test_studio.py。尚未接生成，下一步收集首次试听反馈，验证操作耗时和移动文件后按指纹重关联。人工反馈仍仅保存在本机。

用户要求简化试听。取消选段步骤，新记录按整曲保存，时间可选写入原话，不自动解析。历史选段仍可复听。

第一步历史地图 /taste 已接入本地归档目录，未写入用户反馈。Chrome 验证 8 首播放、筛选、搜索、390px 宽度。19 类风格与 17 种主奏来自旧清单，EXP-005-P4 对应 G16/L09 标为已生成待确认。等本人看过再做下一步 Discover，保留自由输入，区分品类探索与听感描述。

试听优先。用户不需要回答编曲术语问题。P5 对照在 /compare，Seed-Audio-1.5 文本生成一条新版本，两份盲听副本均实测 -16.2 LUFS。选择仅用于版本比较，不能推断单一乐器偏好。下一步等待本人试听，不自动生成更多样本。

三曲盲听入口 /palms 与 /compare 独立。Chrome 验证三曲播放，单元测试覆盖选择隔离。用户选择仅保留本机。

## 常规长视频发行
用户给出拍摄地点后，按 [发行流程](docs/JFR-RELEASE.md) 处理已指定的发行目录。允许覆盖正式封面和正式视频，保留原素材，禁止自动发布。音乐开发暂停。

每次发行自动附上 YouTube 英文标题和说明文件链接，按 docs/JFR-RELEASE.md 操作。
