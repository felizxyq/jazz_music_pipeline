# Project Handoff Summary（项目交接总览 · 供接手 Agent 快速上手）

> **致接手的 Claude / Agent**：本仓库是一套面向 **Suno AI 音乐探索、口味校准与长视频批量生产** 的可复用架构（Core 底座与流派解耦，当前首个领域包为 `Jazz`）。请先通读本文档与 [cases/taste-profile.md](cases/taste-profile.md)，即可无缝接棒。

---

## 1. 用户背景与两阶段目标

- **用户画像**：具备架构工程思维的音乐探索者（不希望陷入枯燥乐理，偏好“结构化参数空间 + 控制变量实验 + 文档化沉淀”）。
- **Stage 1（近期核心交付）**：制作 **40–60 分钟高流畅度、高一致性但不单调同质化** 的都市 Jazz 长视频合集。
  - 核心工程解法：**70% 全局不变层（统一现代清透都市声学空间 + Exclude 防线）+ 30% 受控变量矩阵（乐器/起手式/情绪弧线轮换）+ 本地音频无缝拼接管线**。
- **Stage 2（远期进阶目标）**：等对音色与 Suno 控制力足够熟悉后，转向**单曲高创造力共创**（如 Jazz × R&B Mix、带人声合作等）。
- **明确延后的模块**：系统化评估与自动预筛漏斗（Eval Funnel）用户希望**单独开专项讨论再设计**，目前暂未展开实现。

---

## 2. 仓库架构与核心文件导航

```text
music/
├── PIPELINE.md                          # ⭐ 40分钟批量生产 SOP（Suno 锚点 → ByteArtist r2a → FFmpeg 拼接，Agent 必读）
├── HANDOFF.md                           # 本文件：完整进展总结与接手指南
├── GUIDE.md                             # 总架构说明与 Track A / Track B 协作 SOP
├── core/                                # 【跨流派通用底座】
│   ├── suno-engine-spec.md              # Suno 提示词机制 + 3 条实测反塌缩/破雷同铁律（必读！）
│   ├── prompt-schema.md                 # 6 槽位结构化 Prompt 规范与 70/30 锁变架构
│   └── templates/                       # 标准案例卡 & 实验单模板
├── knowledge/jazz/                      # 【Track A：系统化 Jazz 知识图谱与参数空间】
│   ├── taxonomy.md                      # 5 大群组 · 19 个门派全景图（含听感与适配度）
│   ├── instruments.md                   # 17 种核心乐器与高级技法白话词典
│   └── dimensions.md                    # D1–D7 正交参数空间表（服务后期 Random Optimization）
├── cases/                               # 【Track B：口味数据集与沉淀】
│   ├── taste-profile.md                 # ⭐ v1.1 核心口味画像（双峰最爱 + 两大红线）
│   ├── inbox.md                         # 听歌收集箱
│   ├── positive/                        # 5 位参考大师拆解卡（Bill Evans / Erroll Garner / Ben Webster / Duke Ellington / Kim Oki）
│   ├── snippets.md                      # 经实验验证好用的原子 Prompt 积木
│   └── negative.md                      # v3 都市红线版 Exclude Styles 黑名单
├── lab/                                 # 【控制变量实验与覆盖度雷达】
│   ├── coverage-checklist.md            # 探索空间覆盖度 Checklist（白名单 / 黑名单 / 空白操作空间）
│   ├── exp-001-golden-age-anchors.md    # 第一轮实验（已完成复盘）
│   ├── exp-002-emotional-anti-cliche.md # 第二轮实验 + 木马起手式 T1–T3（已完成关键验证）
│   └── exp-003-twin-peaks-expansion.md  # 第三轮双峰扩边实验（已写好 Prompt，待用户试听）
├── scripts/
│   └── stitch_mix.py                    # ⭐ 本地 FFmpeg 无缝拼接脚本（去静音 + -14 LUFS 响度对齐 + 4s Crossfade + 时间戳）
├── mix/
│   ├── input/                           # 待拼接音频放入目录
│   └── output/                          # 拼接合集与 timestamps 输出目录
├── jazz/                                # 用户已下载保存的 Suno 候选音频分类目录
│   ├── cosy-blue-jazz-memory/           # 含：잔잔한 서곡.m4a
│   └── silky_beats_night_jazz/          # 含：Cozy Night Drive.m4a, Hypnotic Motif.m4a
├── Smoky Hush.m4a                       # 初始基准音频样本
└── somky_hash_prompt.pdf                # 初始基准 Suno 推荐 Prompt
```

---

## 3. 已锁定的核心品味画像（Taste Profile v1.1）

> 详见 [cases/taste-profile.md](cases/taste-profile.md)

### 一句话审美坐标
> **“有城市质感、丝滑带律动、清透不老气的现代都市爵士（Silky Urban Jazz with Beats），兼顾独立电影级的情感抓手，偶有经典黄金时代的优雅底蕴。”**

### 🏆 S 级双峰最爱（当前最高分）
1. **`EXP-002-T2`（都市红酒丝滑律动 · Silky Jazz with Beats）**
   - 用户原话：*“有节奏，可以单独收录，以后可以和 R&B mix，有一种更城市感，单身喝着红酒在家的感觉，silky jazz with beats，最后结尾还有递进”*。
   - 核心基因：去 `jazz` 词木马写法 + **纯低音提琴独奏起手** + 现代 Rimshot Pocket 律动 + 罗兹电钢 + 温柔管乐 + 结构递进结尾。
2. **`EXP-002-D`（独立电影深夜微伤独白）**
   - 用户原话：*“还可以，有种难过的感觉，还可以”*。
   - 核心基因：**赤裸空心爵士电吉他（Hollow-body Electric）慢入** + 低音提琴 + **丝绒富鲁格号（Flugelhorn）**情绪涌入 + Lyrics 剧本控张力。

### ⭐ A 级已验证功能模块
- **`EXP-001-G`**：都市黄昏高光律动（现代 Pocket 鼓 + 弹性贝斯 + 钢琴/电钢叠层，*“有节奏感，可以突出”*）。
- **`EXP-001-F`**：Morning Cafe 晨间松弛（当代独立爵士 + 对话感萨克斯 + 现代清透混音，*“可以做 morning cafe 的部分”*）。
- **`EXP-001-D`**：复古暖管乐小乐队（弱音小号 + 长号 + 单簧管复古和声，可作为音色对比换气）。

### 🚫 两大绝对美学红线（必须锁死进 Exclude Styles）
1. **反酒店俗套慢爵士（Anti-Cliché）**：绝不堆叠 `lounge / cozy / smooth / slow classic ballad`。
2. **反田园大自然民谣风（Anti-Folk / Anti-Nature）**：明确淘汰**原声指弹木吉他**（`EXP-002-T3` 被判定“有点土、偏大自然风”）；但**保留具有都市电影感的空心爵士电吉他（`hollow-body jazz guitar`）**。

---

## 4. 实战提炼的 3 条 Suno AI 核心工程铁律

> 详见 [core/suno-engine-spec.md](core/suno-engine-spec.md) 第 6 节

1. **慢爵士塌缩陷阱（Slow Jazz Attractor）**：在 `EXP-001` 中，A/B/C/E 因同时堆砌 `slow + warm + piano + brushed drums + vintage/lounge`，在 Suno 中全部塌缩成几乎雷同的俗套慢爵士，毫无区分度。
2. **第 1~2 个音的条件反射破局（木马起手式）**：只要 Style 框开头出现 `jazz` + 钢琴和弦，Suno 在 `t = 0s` 就会弹出千篇一律的 AI 爵士钢琴和弦。**解法**：整段 Style 框删掉 `jazz` 词，改用 `Nocturnal neo-soul instrumental / indie cinema`，并强制非钢琴乐器独奏起手（如纯低音提琴 `T2`、空心电吉他 `D`），同时将 `jazz chords, swing cliché` 加入 Exclude。
3. **情绪递进与缓慢进入（Lyrics 纯结构剧本法）**：Custom Mode 下**关闭 `Instrumental` 开关**，Lyrics 框只写方括号结构剧本（如 `[Intro - Unaccompanied Solo Upright Bass Only]` → `[Drop]` → `[Progressive Outro]`），同时在 Exclude Styles 里强力锁死人声词（见 [cases/negative.md](cases/negative.md) v3）。实测能稳定做出缓慢进入与结尾递进。

---

## 5. 本地音频无缝拼接管线（已就绪待跑）

- 脚本路径：[scripts/stitch_mix.py](scripts/stitch_mix.py)（依赖本机已安装的 `ffmpeg 7.0` + `ffprobe` + `python3`）。
- 功能：自动温和裁掉头尾死静音 → 两遍扫描统一响度至 `-14 LUFS` → 4 秒等功率交叉淡入淡出（`acrossfade` `qsin`）→ 输出高码率 `.m4a` 至 `mix/output/` 并生成 `_timestamps.txt`。
- 示例命令：
  ```bash
  python3 /Users/rita/Documents/music/scripts/stitch_mix.py \
    --input-dir /Users/rita/Documents/music/mix/input \
    --name morning_test_v1 \
    --crossfade 4.0 \
    --repeat 1
  ```
- 注：用户已在 `jazz/cosy-blue-jazz-memory/` 和 `jazz/silky_beats_night_jazz/` 放了首批 `.m4a` 下载文件，可直接用于首次试拼或请用户把想拼的曲子放进 `mix/input/`。

---

## 6. 给下一位接手 Agent 的明确待办清单（Next Steps）

1. **近期动作 A · 跑通首次沉浸式试听拼接**：确认用户想拼接 `jazz/` 下的现有音频还是新下载到 `mix/input/` 的音频，用 `scripts/stitch_mix.py` 切出一版顺滑试听合集，让用户在真实生活场景（如早起/工作）中检验耐听度与衔接感。
2. **近期动作 B · 继续多轮音色与口味微调**：用户认为音色和 Taste 仍需再调几轮；[lab/exp-003-twin-peaks-expansion.md](lab/exp-003-twin-peaks-expansion.md)（围绕 `T2` & `EXP-002-D` 的 4 组扩边变体：Silky R&B-Jazz、`D×T2` 桥梁、都市电钢大提琴微伤、午夜颤音琴）已写好可直接测试，并持续更新 [lab/coverage-checklist.md](lab/coverage-checklist.md)。
3. **专项讨论 · 系统化评估流程（Eval Session）**：按用户要求留到专门环节设计低人工成本的三层过滤评估漏斗。
4. **Stage 1 交付 · 40–60 分钟长视频生产**：基于成熟白名单生成 14–16 首防同质化歌单变量矩阵 → 批量生成与筛选 → 跑无缝拼接与长视频合成管线。
