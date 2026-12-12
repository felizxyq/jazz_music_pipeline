# 40-Minute Jazz Production Pipeline（Agent & 人工标准操作手册）

> **定位**：把「Suno 精调单曲 Taste」与「ByteArtist `Seed-Audio-1.5 (r2a)` 批量扩展 + FFmpeg 无缝拼接」打通成一套**零散乱、可复现、方便后续 Agent 直接接手批量执行**的标准流水线。

---

## 1. 仓库目录与 Git 管理规范（每次文件放哪？）

```text
jazz_music_pipeline/
├── PIPELINE.md                      # 本手册：批量生产 SOP（Agent 必读）
├── HANDOFF.md                       # 项目总览与历史背景
├── GUIDE.md                         # Taste 探索框架（Track A / Track B）
├── core/                            # 通用 Prompt 底座 & Suno 规律
├── knowledge/                       # 流派知识库（Jazz）
├── cases/                           # 口味画像（taste-profile.md）、正反例、黑名单（negative.md）
├── lab/                             # 控制变量小实验记录（EXP-001 ~ EXP-00N）
├── jazz/                            # 【长期母带库】你在 Suno 挑出来的最爱单曲（按风格建子目录）
│   ├── cosy-blue-jazz-memory/       # 例：잔잔한 서곡.m4a（首曲 & r2a 声学锚点）
│   └── silky_beats_night_jazz/      # 例：Cozy Night Drive.m4a, Hypnotic Motif.m4a
├── scripts/
│   ├── gen_r2a_album.py             # ⭐ 通用批量生曲脚本（读任意 release 的 tracks.json）
│   ├── stitch_mix.py                # ⭐ 本地无缝拼接脚本（去静音 + -14 LUFS + 4s Crossfade）
│   ├── render_jfr_video.py          # ⭐ 本地 1080p 视频合成脚本（jfr. 视觉规范 + 硬件编码）
│   └── jfr_renderer.swift           # ⭐ Swift CoreGraphics 实时单线音频波形 & 曲名淡入淡出渲染器
├── video-sample/
│   └── JFR-lower.mp4                # 视觉模板母版（小写 jfr. + Bergen 坐标 + 溶出节奏）
└── releases/                        # 【每次 40-60 分钟长音频交付一个独立目录】
    └── YYYY-MM-DD_<slug>/           # 例：2026-12-12_nocturnal-urban-jazz-v1/
        ├── README.md                # Git 追踪：专辑卡片、画布链接、章节表、复现命令
        ├── tracks.json              # Git 追踪：唯一真源（参考曲 + 14 首曲目 Prompt 矩阵）
        ├── order.txt                # Git 追踪：拼接顺序
        ├── manifest.json            # Git 追踪：ByteArtist node_id / task_id / 时长追溯
        ├── timestamps.txt           # Git 追踪：YouTube / B站章节时间戳
        ├── ref/                     # Git 忽略：自动切的 25s 参考音频片段
        ├── tracks/                  # Git 忽略：14 首本地分轨（01 - Title.m4a/mp3 ...）
        └── output/                  # Git 忽略：最终 40 分钟成片 (.m4a)
```

### Git 铁律（保持仓库清爽不膨胀）
- **入库（Tracked）**：所有 `.md`、`.py`、`.json`、`order.txt`、`timestamps.txt`（保证任意一期专辑可 100% 追溯和复现）。
- **不入库（Ignored）**：`releases/` 和 `mix/output/` 下所有大体积音频/视频（`.mp3` / `.m4a` / `.wav` / `.flac` / `.mp4`）。
- **母带库（`jazz/`）**：只放你在 Suno 精选出来的少量核心锚点曲目，不要把批量生成的过程文件塞进 `jazz/`。

---

## 2. 端到端 4 步生产流水线

### 前置依赖（新机器一次性检查）
- `ffmpeg` & `ffprobe`：`/opt/homebrew/bin/ffmpeg`（缺则 `brew install ffmpeg`）
- ByteArtist CLI：`~/.local/bin/ba`（若只装在版本目录，建软链：`ln -sf ~/.byteartist-cli/versions/ba/1.0.1/ba ~/.local/bin/ba`）
- 登录态确认：`ba me --output json`

### Step 1 · Suno 精调单曲 Taste（确定第 1 段锚点）
1. 你在 Suno 上按 [cases/taste-profile.md](cases/taste-profile.md) 与 `lab/` 实验单测试 Prompt。
2. 选出当前最好听的 1 首作为本期的**开场曲（Track 01）+ 声学风格锚点**，放进 `jazz/<风格目录>/`。

### Step 2 · 新建本期 Release 目录与 `tracks.json`
1. 新建目录：`releases/YYYY-MM-DD_<album-slug>/`
2. 复制上一期的 `tracks.json`（如 [releases/2026-12-12_nocturnal-urban-jazz-v1/tracks.json](releases/2026-12-12_nocturnal-urban-jazz-v1/tracks.json)）作为模板，按以下原则改写：
   - **Track 01**：`source: "local"`，指向你在 Step 1 选定的最爱单曲。
   - **Track 02 ~ 14**（凑满 40 分钟需约 **14 首 × 180s**，扣 4s crossfade ≈ `40:30`）：`source: "r2a"`。
   - **70/30 反同质化铁律**：每条 Prompt 用 `<@edge/{edge}>` 锁定参考曲的**混音质感/声学空间（70% 不变层）**，同时明确要求**全新旋律 + 轮换起手乐器/主奏乐器/BPM/情绪段位（30% 变量层）**，并在 `guardrails` 中锁死红线（无人声、无原声民谣木吉他、无酒店俗套钢琴起手）。

### Step 3 · 先跑 2~3 首验针，再放量批量生成
> **为什么先验针？** 换新参考曲时，先测 2~3 首确认 `Seed-Audio-1.5 (r2a)` 不会过拟合到照抄原曲旋律，再全量跑剩余 10+ 首。

```bash
# 3a. 先小跑 3 首不同方向的样片试听（自动切 25s 参考片段 + 上传 + 生曲）
python3 scripts/gen_r2a_album.py \
  --release-dir releases/YYYY-MM-DD_<album-slug> \
  --only 2,3,7

# 3b. 试听 OK 后，跑完剩余全部曲目（已存在的自动跳过，每批 5 首并行）
python3 scripts/gen_r2a_album.py \
  --release-dir releases/YYYY-MM-DD_<album-slug> \
  --batch-size 5

# 3c. 如果听完觉得某几首不好听（如第 4、8 首），定向重抽：
python3 scripts/gen_r2a_album.py \
  --release-dir releases/YYYY-MM-DD_<album-slug> \
  --regenerate 4,8
```

### Step 4 · 本地无缝拼接 + 导出章节时间戳

```bash
export PATH="/opt/homebrew/bin:$PATH"
python3 scripts/stitch_mix.py \
  --input-dir releases/YYYY-MM-DD_<album-slug>/tracks \
  --output-dir releases/YYYY-MM-DD_<album-slug>/output \
  --order-file releases/YYYY-MM-DD_<album-slug>/order.txt \
  --name <album-slug> \
  --crossfade 4.0 \
  --lufs -14.0

# 将生成的时间戳同步到 release 根目录方便 Git 追踪
cp releases/YYYY-MM-DD_<album-slug>/output/<album-slug>_timestamps.txt \
   releases/YYYY-MM-DD_<album-slug>/timestamps.txt
```

### Step 5 · 1080p 视频合成（`jfr.` 视觉与封面规范）

**频道视觉定位（Jazz For Real）**：真实旅行摄影照片 + 极简克制的杂志感排印 + 右侧单条细白实时音频曲线。

| 视觉元素 | 规范详情 |
|---|---|
| **画幅 & 帧率** | `1920×1080`（16:9）、`24 fps`、H.264（Apple Silicon `h264_videotoolbox` 5Mbps）+ 256k AAC 原音轨直拷 |
| **顶部品牌标** | 正中上方小写斜体带句点：**`jfr.`**（全程常驻） |
| **开场封面（`0.0s → 3.2s`）** | 左侧主标题 `VOL. 0X` + 主题名（如 `Jazz Night`） |
| **开场溶出（`3.2s → 5.2s`）** | 2.0s 平滑交叉淡化：左侧大标题溶出，左下角浮现**拍摄地点 + 经纬度坐标**（如 `Bergen / 60°23' N 5°19' E`） |
| **曲名 & 波形（右侧暗区）** | 位置 `x=1155, y=350`（`680×220` 区域居中）：<br>① 曲名：斜体衬线体（`Baskerville-Italic` 54px，奶油白 `#F6F2EB`，自动去掉括号内非拉丁副标题）<br>② 波形：单条细白平滑曲线（宽 `264px`、线宽 `1.8px`、Hann³ 包络两端自然收平，随真实音频 PCM 实时呼吸起伏） |
| **切歌动效** | 每首歌结束前 `1.4s → 0.2s` 平滑淡出，留 `0.4s` 纯净暗部呼吸，下首歌 `+0.2s → +1.4s` 平滑淡入 |

```bash
# 先出 15s 预览确认构图与淡入淡出：
python3 scripts/render_jfr_video.py \
  --release-dir releases/YYYY-MM-DD_<album-slug> \
  --sample video-sample/JFR-lower.mp4 \
  --preview 15

# 确认无误后出完整 40 分钟 1080p YouTube 成片（约 3.5 分钟）：
python3 scripts/render_jfr_video.py \
  --release-dir releases/YYYY-MM-DD_<album-slug> \
  --sample video-sample/JFR-lower.mp4
```

---

## 3. 实战避坑备忘（给后续 Agent）

1. **`Seed-Audio-1.5 (r2a)` 参考音频硬限制 `1.8s ~ 30.2s`**：绝不能直接传 3 分钟整曲，必须先裁成 **25 秒中段饱满片段**（`gen_r2a_album.py` 已自动处理，默认 `00:35 ~ 01:00`）。
2. **Suno 下载的 `.m4a` 可能是 Opus 封装**：直接上传 ByteArtist 容易兼容报错，`gen_r2a_album.py` 会统一用 `ffmpeg` 转成 44.1kHz 192k `.mp3` 再上传。
3. **画布复用**：默认复用画布 `649925039113684494`（[jazz_music_test](https://byteartist.bytedance.net/canvas/649925039113684494)），也可在 `tracks.json` 里指定新画布 ID。
4. **Python 兼容**：macOS 默认 `python3` 为 3.9，新增脚本务必在文件头加 `from __future__ import annotations`。
5. **命名规范**：`tracks/` 下文件统一为 `01 - Track Name.ext`，`stitch_mix.py` 会自动剥离编号前缀并在 `timestamps.txt` 中输出干净的章节名。
