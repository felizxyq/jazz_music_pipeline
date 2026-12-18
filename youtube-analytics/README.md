# YouTube Channel Analytics & Strategy Pipeline

全自动（云端 GitHub Actions）拉取 YouTube 频道与单视频数据，结合你的内容策略标签（系列 / 标题策略 / 封面风格 / 音乐风格），生成**基础数据统计 + 四象限归因与 Insights** 的日报/周报。

## 目录结构

```
youtube-analytics/
├── OAUTH_SETUP.md                    # OAuth 2.0 配置指南（首次只需做一次）
├── requirements.txt                  # Python 依赖
├── .gitignore                        # 防止密钥/token 误提交
├── .github/workflows/
│   └── youtube_analytics.yml         # 云端定时任务（每天快照 + 每周一出周报）
├── scripts/
│   ├── auth_init.py                  # 本地首次 OAuth 授权，获取 REFRESH_TOKEN
│   ├── fetch_youtube.py              # 拉取 Data API + Analytics API + 合并 Studio CSV
│   └── generate_report.py            # 生成基础统计表 + 策略对比 + 四象限 Insights
├── data/
│   ├── video_tags.csv                # 你的策略标签表（新视频自动追加，手动或让AI补标签）
│   ├── snapshots/                    # 每日原始快照 YYYY-MM-DD.json（用于同龄期对比）
│   └── studio_exports/               # 可选：放入 YouTube Studio 导出的 CSV 补齐展示次数 & CTR
└── reports/                          # 生成的日报 / 周报 Markdown
```

## 快速上手

### 1. 本地首次授权（只需一次）
按照 [OAUTH_SETUP.md](./OAUTH_SETUP.md) 配置 Google Cloud OAuth 2.0，然后运行：

```bash
pip install -r requirements.txt
python3 scripts/auth_init.py --client-secret client_secret.json
```

脚本会打印 3 个环境变量：`YT_CLIENT_ID`、`YT_CLIENT_SECRET`、`YT_REFRESH_TOKEN`。

### 2. 本地测试跑一次
```bash
export YT_CLIENT_ID="你的client_id"
export YT_CLIENT_SECRET="你的client_secret"
export YT_REFRESH_TOKEN="你的refresh_token"

python3 scripts/fetch_youtube.py
python3 scripts/generate_report.py --mode weekly
```

### 3. 推到 GitHub 私有仓库实现云端自动跑
1. 在 GitHub 新建一个 **Private** 仓库，把本目录 push 上去（`client_secret.json` 和 `.env` 已在 `.gitignore` 中排除）。
2. 进入仓库 **Settings → Secrets and variables → Actions → New repository secret**，添加：
   - `YT_CLIENT_ID`
   - `YT_CLIENT_SECRET`
   - `YT_REFRESH_TOKEN`
   - （可选）`NOTIFY_WEBHOOK_URL`：飞书/Lark 群机器人 Webhook，跑完自动推送摘要。
3. 每天早上 09:00（北京时间）自动拉取快照并提交回仓库；每周一自动生成周报；也可以在 **Actions** 页面随时点 **Run workflow** 手动触发。

## 如何补齐「展示次数 (Impressions)」与「点击率 (CTR)」
YouTube 官方 Analytics API 不开放 Impressions 和 CTR。建议每周花 10 秒：
1. 打开 YouTube Studio → **数据分析** → 右上角 **高级模式**。
2. 时间范围选 **自发布以来**（或过去 28 天），点击右上角 **导出当前视图 → 逗号分隔值 (.csv)**。
3. 把导出的 `表格数据.csv` / `Table data.csv` 放进 `data/studio_exports/` 并 commit/push。
4. 下次 pipeline 运行时会自动按 `Video ID` 合并，解锁「包装力 (CTR) × 留存力 (AVD)」四象限诊断。
