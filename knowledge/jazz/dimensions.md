# Jazz 正交参数空间表 (Parameter Space for Random Optimization)

> **工程定位**：这是整套框架的**“数据字典”**。  
> 所有探索维度被拆成 7 条相互正交的参数轴（`D1`–`D7`）。  
> - **短期用途**：做控制变量实验时，明确标注每次改的是哪条轴；  
> - **后期用途**：为 Stage 1 长视频做 **受控随机优化（Constrained Random Optimization）** 时，只需从你验证过的白名单子集里按规则抽样组合，即可批量生成“全局一致、曲曲不重样”的高质量 Prompt。

---

## D1：流派基底轴（Sub-genre）
详见 `taxonomy.md` 的 `G01`–`G19`。  
- **Stage 1 默认高兼容池**：`G01, G02, G03, G04, G05, G09, G12, G15, G16`
- **Stage 1 谨慎调剂池**：`G06, G08, G10, G13, G14, G17`
- **Stage 2 高能量/创意池**：`G07, G11, G18, G19`

---

## D2：编制规模轴（Ensemble Size）

| ID | 编制 | 听感密度 | Suno 标签 |
| :--- | :--- | :--- | :--- |
| **E01** | **Solo（独奏）** | 极简、最私人、极适合做长视频入场/收尾或中段“清耳” | `solo felt piano` / `solo jazz guitar` |
| **E02** | **Duo（二重奏）** | 像两个人深夜聊天，呼吸感最强（例：钢琴+贝斯、吉他+萨克斯） | `intimate jazz duo, piano and upright bass` |
| **E03** | **Trio（三重奏）** | 经典黄金三角（钢琴/吉他 + 贝斯 + 鼓刷），最稳、最不易糊 | `classic jazz piano trio`, `guitar trio` |
| **E04** | **Quartet（四重奏）** | 三重奏 + 1 个主奏管乐（小号/萨克斯/颤音琴），旋律线最丰富 | `jazz quartet, piano trio plus muted trumpet` |
| **E05** | **Quintet / Small Combo（五重奏）** | 两个旋律乐器对话（如小号 + 低音单簧管对位），层次最丰满 | `intimate jazz quintet, horn counterline` |
| **E06** | **Big Band / Ensemble（大乐队）** | 宏大热闹（Stage 2 专用） | `big band jazz ensemble` |

---

## D3：速度与配速轴（Tempo / BPM Tier）

| ID | 速度档位 | BPM 区间 | 身体感受 | Suno 标签 |
| :--- | :--- | :--- | :--- | :--- |
| **T1** | **极慢冥想** | `55 – 68 BPM` | 静止、深呼吸、深夜助眠/雨夜 | `very slow 62 BPM, unhurried, rubato feel` |
| **T2** | **慢板慵懒** | `70 – 85 BPM` | 端着咖啡/酒杯慢慢摇晃 | `slow 76 BPM, relaxed ballad pace` |
| **T3** | **中慢漫步** | `86 – 102 BPM` | 傍晚散步、有松弛律动但不赶（你的基准曲 `92 BPM` 在此） | `laid-back 92 BPM, easy walking tempo` |
| **T4** | **中速轻快** | `105 – 128 BPM` | 午后精神不错、脚尖自然轻点 | `medium 115 BPM, breezy swinging pace` |
| **T5** | **高速燃向** | `130+ BPM` | 派对、街头快走、兴奋炫技（Stage 2） | `up-tempo 145 BPM, brisk energetic swing` |

---

## D4：律动骨架轴（Groove & Rhythm Pattern）

| ID | 律动类型 | 白话特征 | Suno 标签 |
| :--- | :--- | :--- | :--- |
| **R01** | **自由无拍（Rubato / Drumless）** | 几乎没有固定鼓点，随情绪呼吸起伏 | `drumless, free-flowing rubato, sparse pulse` |
| **R02** | **鼓刷慢摇摆（Brushed Slow Swing）** | 沙沙的温柔摇曳感，最经典百搭 | `laid-back swing, brushed ride cymbal, soft brushed snare` |
| **R03** | **轻切分拉丁（Soft Bossa Groove）** | 温柔的南美轻摇曳、鼓边轻敲 | `gentle bossa nova groove, soft cross-stick, swaying rhythm` |
| **R04** | **爵士华尔兹（Jazz Waltz 3/4）** | “咚-嚓-嚓”三拍子，优雅旋转感，极佳的反同质化利器 | `jazz waltz, 3/4 time signature, graceful swaying triple meter` |
| **R05** | **复古直拍（Lo-fi / Chill Straight Beat）** | 柔和现代节拍、律动更齐整，适合专注工作 | `mellow boom-bap lofi groove, dusty chill beat, head-nod rhythm` |
| **R06** | **中速走路摇摆（Medium Walking Swing）** | 经典贝斯稳步推进 + 叮叮镲摇摆 | `classic medium swing, steady walking upright bass, crisp ride` |
| **R07** | **蓝调慢拖拍（Bluesy Shuffle）** | 略带微醺拖沓感与烟火气 | `slow bluesy shuffle, earthy backbeat` |
| **R08** | **现代切分律动（Modern Syncopated）** | 偏 Nu-Jazz / 都市现代感 | `modern syncopated downtempo groove, tight pocket` |

---

## D5：情绪与和声色彩轴（Mood & Harmonic Color）

| ID | 色彩定位 | 听感心理温度 | Suno 标签 |
| :--- | :--- | :--- | :--- |
| **M01** | **温暖治愈（Warm & Cozy）** | 暖黄灯光、壁炉、安全感 | `warm, cozy, comforting, tender major-seventh harmonies` |
| **M02** | **深夜微醺（Smoky & Intimate）** | 昏暗酒馆、松弛暧昧、低语感 | `smoky lounge, intimate, velvety, rainy-night hush` |
| **M03** | **淡淡忧郁（Wistful & Nostalgic）** | 怀旧老照片、微酸但不悲痛 | `wistful, nostalgic, bittersweet melancholy, reflective` |
| **M04** | **清冷空灵（Cool & Ethereal）** | 极简克制、理智、留白透气 | `cool, serene, contemplative, airy spacious chords` |
| **M05** | **暗黑神秘（Noir & Brooding）** | 雨夜独行、悬疑电影感、低沉 | `noir, mysterious, moody shadows, dark minor harmonies` |
| **M06** | **午后明朗（Breezy & Sunlit）** | 窗边阳光、清爽愉悦、无压力 | `breezy, sunlit afternoon, lighthearted, effortless charm` |
| **M07** | **复古俏皮（Playful & Witty）** | 轻盈灵动、带一点小幽默 | `playful, charming, witty phrasing, jaunty` |

---

## D6：录音空间与声学质感轴（Space & Production — 全局一致性核心锚点）

| ID | 声学空间质感 | 听起来像在哪录的 | Suno 标签 |
| :--- | :--- | :--- | :--- |
| **P01** | **温暖模拟磁带小酒馆** | 近距离、木头暖声、轻微磁带饱和（非常接近 `Smoky Hush`） | `natural room mics, tape saturation, mono drum overhead, warm vintage club acoustics` |
| **P02** | **复古黑胶颗粒感** | 带极轻的唱片温润底噪、略微收窄高频 | `warm vinyl texture, subtle analog crackle, soft rolled-off highs, vintage 1960s recording` |
| **P03** | **现代高保真亲密录音室** | 极其干净透亮，能听到拨弦和呼吸的每一丝细节 | `crisp audiophile studio recording, close-mic intimacy, organic acoustic resonance` |
| **P04** | **北欧空旷大厅（ECM 质感）** | 声音像在宽敞木质音乐厅里轻轻散开，混响优雅悠长 | `spacious concert hall reverb, crystal clear acoustic mix, deep atmospheric decay` |
| **P05** | **微醺 Lo-fi 磁带机** | 音色微微发暖发旧、略带漂移感、极柔和不刺耳 | `warm cassette tape lofi, gentle tape wobble, mellow low-pass warmth` |
| **P06** | **雨夜环境融合感** | 音乐自然带有一丝雨夜安静包裹感（注意：后期也可用音频脚本统一加真实雨声） | `rainy-night ambiance, hushed intimate atmosphere, cozy indoor acoustics` |

---

## D7：结构与动态修饰轴（Structure & Dynamics）

| ID | 修饰项 | 作用 | Suno 标签 |
| :--- | :--- | :--- | :--- |
| **C01** | **自由前奏** | 开头不直接进死板鼓点，像乐手慢慢试音入场 | `rubato intro`, `gentle solo piano intro` |
| **C02** | **克制动态天花板** | 防止 Suno 中后段突然发飙变吵 | `restrained dynamics, gentle touch, soft consistent volume` |
| **C03** | **对位副旋律** | 提升编曲丰富度与高级感 | `subtle woodwind counterline`, `delicate piano fills` |
| **C04** | **乐器轮流独奏** | 避免 3 分钟从头到尾一段旋律死循环 | `conversational solos, trading mellow phrases` |
| **C05** | **温柔渐弱收尾** | 方便长视频自然衔接，减少生硬截断 | `gentle unresolved outro, soft fade out` |

---

## 后期 Random Optimization 的核心约束规则（防垃圾组合）

未来做受控随机组合时，遵守这 5 条互斥/约束规则，就能保证随机抽出来的 Prompt 依然保持高水准：
1. **空间锁定（Glue Rule）**：同一张 60 分钟歌单里，`D6`（录音空间质感）固定选 1 个主基调（如 `P01`），不要把 `P02 复古黑胶` 和 `P04 空旷音乐厅` 混排。
2. **能量互斥**：`T1/T2 慢板` 不与 `G07 Big Band / G11 Bebop / G19 Fusion` 混搭；`E01 独奏` 不与 `R06 走路摇摆鼓` 混搭。
3. **主角防重样**：相邻两首曲子的主奏乐器族（铜管 / 木管 / 键盘 / 弹拨）尽量切换。
4. **节奏防单调**：每 3~4 首常规摇摆（`R02`）之间，刻意插入 1 首不同律动（如 `R03 轻Bossa`、`R04 华尔兹3/4拍` 或 `R01 无鼓`），听感瞬间“活”起来。
5. **步长平滑**：相邻两首歌的 BPM 差值控制在 `<= 15 BPM` 以内，情绪轴不从 `M05 暗黑` 直接跳到 `M06 阳光明朗`。
