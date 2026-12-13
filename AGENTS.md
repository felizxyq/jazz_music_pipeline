# Jazz For Real 协作约定

启动时运行 git status -sb、git log -3 --oneline、git worktree list。读 [交接记忆](MEMORY.md)、[路线图](ROADMAP.md) 和 [详细规划](docs/TASTE-STUDIO.md)。若有本地 CURRENT.md，用它恢复试听进度。历史生产流程见 PIPELINE.md。

- Astra 负责规划和验收，执行任务优先交给 ferry-claude-sonnet-5.5。只传完成任务所需的最小授权上下文，受限时说明。不要外发私人资料或凭据。
- 保留 main 和用户已有变更。功能开发从规划分支最新提交创建独立 codex/ 工作分支。每次完成后更新 MEMORY.md，运行相关测试、git diff --check 并复核暂存差异。仅提交任务文件，通过后自动 commit 并经 SSH push 当前工作分支，核对远端 SHA。测试失败先修复，禁止强推。
- 未经本人同意不得删除素材或发布视频。新实验独立目录和 manifest，禁止覆盖原件。未确认不调用生成服务。
- 音乐、视频、数据库、私人笔记和 CURRENT.md 留在本机非同步目录。Git 仅保存审查过的代码、交接文档、脱敏模板和获准公开的案例。Drive 摄影素材只读。
