# AI Music Exploration & Production Framework (可复用音乐探索框架)

> **设计定位**：一套 **核心框架与音乐流派解耦（Domain-Agnostic Core + Pluggable Genre Packs）** 的 AI 音乐探索、素材沉淀与批量生产体系。  
> 当前挂载的首个领域包为 **Jazz（爵士）**，未来新增 City Pop、电子、电影配乐等，只需在 `knowledge/` 下新增流派包，其余底座与流程零成本复用。

---

## 1. 整体架构与目录说明

```text
music/
├── GUIDE.md                          # 本文件：总指南与协作 SOP
├── core/                             # 【通用底座 · 跨流派复用】
│   ├── suno-engine-spec.md           # Suno AI 提示词机制、Metatags 与工程技巧
│   ├── prompt-schema.md              # 6 槽位结构化 Prompt 规范（支持后期随机优化）
│   └── templates/
│       ├── case-card.md              # 案例拆解卡标准模板
│       └── experiment-batch.md       # 单轮对比实验记录模板
├── knowledge/                        # 【领域知识包 · 按流派扩展 (Track A)】
│   └── jazz/
│       ├── taxonomy.md               # Jazz 全景门派/子流派图谱（按听感与场景分类）
│       ├── instruments.md            # Jazz 乐器、音色与演奏技法白话词典
│       └── dimensions.md             # 正交参数空间表（用于后期随机抽样与优化）
├── cases/                            # 【案例与素材集 (Track B)】
│   ├── inbox.md                      # 极简听歌收集箱（随手丢歌名/大白话感受）
│   ├── positive/                     # AI 拆解后的标准正例卡片
│   ├── negative.md                   # 避坑反例库 & Exclude Styles 黑名单
│   └── snippets.md                   # 经实验验证好用的原子 Prompt 积木块
└── lab/                              # 【实验与覆盖度追踪】
    └── coverage-checklist.md         # 探索空间覆盖清单（已测 / 未测 / 剩余操作空间）
```

> **预留模块（后续单独 Session 设计）**：
> - `eval/`：系统化评估与自动过滤漏斗（脚本声学初筛 + AI 预听 + 人工快筛协议）。
> - `recipes/`：经验证的成熟配方库与长视频歌单蓝图（60 分钟宏观曲线 + 音频无缝拼接管线）。

---

## 2. 两阶段目标路线

| 阶段 | 核心目标 | 关注重点 | 框架调用方式 |
| :--- | :--- | :--- | :--- |
| **Stage 1（近期）** | 制作 **40~60 分钟** 高流畅度 Jazz 长视频 | **一致性（Consistency） + 反同质化（Anti-Homogeneity）** | 锁定 70% 全局不变层 + 用 `dimensions.md` 做 30% 受控变量轮换 |
| **Stage 2（进阶）** | 单曲深度共创与高创造力实验 | **单曲惊艳度、结构编排、人声/跨界融合** | 解锁完整搜索空间，结合 Metatags 精控段落与跨流派混搭 |

---

## 3. 标准协作流水线（SOP）

### Track A：自上而下（系统化地图）
1. 浏览 [taxonomy.md](knowledge/jazz/taxonomy.md) 和 [instruments.md](knowledge/jazz/instruments.md)，发现自己没听过的流派和乐器。
2. 所有维度都被结构化映射到 [dimensions.md](knowledge/jazz/dimensions.md) 的正交参数空间，既方便手工选型，也为后期 **Random Optimization（受控随机组合）** 提供数据字典。

### Track B：自下而上（素材收集 → 拆解翻译）
1. 你在听歌时，只需要把喜欢的歌名、链接、音频文件（放进根目录或 `cases/`）加上**一两句大白话感受**随手记在 [inbox.md](cases/inbox.md)。
2. 交给我后，我根据 `knowledge/jazz/` 把你的直觉翻译成标准 [case-card.md](core/templates/case-card.md) 存入 `cases/positive/`，并同步点亮 [coverage-checklist.md](lab/coverage-checklist.md) 里的“已收集参考”状态。

### 闭环实验：设计 Prompt → Suno 生成 → 更新覆盖清单
1. 结合你的 Track B 案例偏好 + Track A 的知识图谱与 [suno-engine-spec.md](core/suno-engine-spec.md)，我们按 [prompt-schema.md](core/prompt-schema.md) 设计第一轮 Suno 对比实验（存入 `lab/`）。
2. 每完成一轮实验，立即更新：
   - [coverage-checklist.md](lab/coverage-checklist.md)：标记哪些风格/乐器/质感已经测过、哪些还是空白操作空间；
   - [snippets.md](cases/snippets.md)：沉淀验证好用的原子积木；
   - [negative.md](cases/negative.md)：记录踩雷声音，补充全局 `Exclude Styles`。
