# Jazz For Real 交接记忆

## 2026-12-13 · 规划基线

已从本地 bundle 导入 docs/jfr-taste-studio。f5b1ddf 基于 9fb41c7，新增 README、[规划](docs/TASTE-STUDIO.md)、[实验](lab/groove-01.md) 和 [试听表](core/templates/listening-round.md)。仅完成规划，Studio 尚未实现。原工作树有独立未提交内容，不自动纳入。

- Vol. 01 共 14 曲，首曲为本地录音，另有 13 个成功 r2a 任务。00:35–01:00 是生产参考段，未确认是最喜欢的片段。任务成功、人工喜欢、适合作参考分开记录。Groove 01 还没有评分。
- 下一步在独立工作分支做只读导入。按 release_id 和 track_no 对齐 [曲目](releases/2026-12-12_nocturnal-urban-jazz-v1/tracks.json)、[任务](releases/2026-12-12_nocturnal-urban-jazz-v1/manifest.json) 和 [时间轴](releases/2026-12-12_nocturnal-urban-jazz-v1/timestamps.txt)，校验标题和文件名。缺媒体显示待关联，未知参数留空，不反推 Prompt。
- Python 仅监听 127.0.0.1，SQLite 是唯一可写记录。按内容指纹重关联，片段引用起止毫秒，重复导入保留来源。原话与待验证推断分开，撤回保留证据。首版不接生成或登录。
- CURRENT.md 导出问题、ID、时间段、原话、决定、假设与下一步。新会话按 [协作约定](AGENTS.md) 恢复。开发后在这里更新分支、验证结果、阻塞和下一步，私人反馈只留本机。
