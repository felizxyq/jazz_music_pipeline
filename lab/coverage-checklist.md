# 探索空间覆盖度 Checklist (Exploration Coverage Matrix)

> **核心用途**：把所有 Jazz 门派、乐器、编制、律动、情绪与质感映射成一张**可视化进度地图**。  
> 每完成一次 Track B 听歌收录或 Suno 实验，更新对应状态，随时一眼看清：**“哪些已经试过了？哪些进了白名单？还有哪些未开发的空白操作空间？”**

### 状态图例
- `⬜ 未探索`：还没听过也没测过（潜在的新操作空间）
- `🌱 初始种子`：已有初始样本（`Smoky Hush`）涉及，待实验验证
- `🎧 已收集参考`：Track B 已收录喜欢的参考大师/曲目
- `🧪 已在 Suno 实验`：已在 Suno 跑过 Prompt 对比测试（`EXP-001` 已就绪待跑）
- `✅ 白名单（可用）`：实验验证好听，可进入后期 Random Optimization 候选池
- `❌ 黑名单（淘汰）`：不符合口味或 Suno 表现不佳，移出搜索空间

---

## 1. 门派 / 子流派覆盖度（D1 · 对应 `taxonomy.md`）

| ID | 门派 | Stage 1 适配度 | 当前状态 | 关联案例 / 实验 | 简评 |
| :--- | :--- | :---: | :---: | :--- | :--- |
| G01 | Cool Jazz（冷爵士） | ⭐⭐⭐ | ✅ 白名单（可用） | EXP-001-G (混血成功) / A,E 单独易塌缩 | 与现代 Chill 混搭效果极佳；单做慢板易塌缩 |
| G02 | Jazz Ballad（爵士慢板） | ⭐⭐⭐ | 🧪 已在 Suno 实验 | EXP-001-A,B,C(塌缩) / EXP-002 重构中 | **不能裸写慢板**，需靠结构剧本与反俗套和声激活情绪 |
| G03 | Intimate / Lounge Jazz（沙龙/小酒馆） | ⭐⭐⭐ | ❌ 需避开 lounge 泛词 | EXP-001-B | `lounge` 易诱发酒店大堂 Cliché，慎用 |
| G04 | Dark Jazz / Noir Jazz（暗黑/黑色电影） | ⭐⭐⭐ | ⬜ 未探索 | | 空白区：更暗沉神秘，可后续试探 |
| G05 | Ambient / Nordic / ECM Jazz（北欧氛围） | ⭐⭐⭐ | 🧪 待跑 EXP-002-B | EXP-002-B（反俗套电影感） | 用北欧室内乐质感彻底逃离美式俗套 |
| G06 | Classic Swing / Mainstream（经典摇摆） | ⭐⭐ | ✅ 白名单（可用） | EXP-001-D（可用对比组） | 小编制多管乐和声有清晰辨识度 |
| G07 | Big Band（大乐队摇摆） | ⭐ | 🎧 已收集参考 | CASE-004 (Duke Ellington) | 偏热闹，Stage 1 建议先用小编制版 |
| G08 | Hard Bop（硬波普） | ⭐⭐ | ⬜ 未探索 | | 空白区：更有蓝调烟火气 |
| G09 | Modal Jazz（调式爵士） | ⭐⭐⭐ | 🎧 已收集参考 | CASE-005 (Kim Oki) | 带现代调式留白感，也极适合接轨 Miles Davis |
| G10 | Soul Jazz / Organ Jazz（灵魂/管风琴） | ⭐⭐ | ⬜ 未探索 | | 空白区：温暖管风琴质感 |
| G11 | Bebop（波普） | ⭐ | ⬜ 未探索 | | Stage 2 候选 |
| G12 | Bossa Nova（巴萨诺瓦） | ⭐⭐ | ⚠️ 慎用（防木吉他土气） | 受 T3 反馈约束 | 若要尝试，绝不用民谣木吉他，需改电钢/都市感版本 |
| G13 | Latin / Afro-Cuban Jazz（拉丁爵士） | ⭐⭐ | ⬜ 未探索 | | |
| G14 | Gypsy Jazz（吉普赛爵士） | ⭐⭐ | ❌ 黑名单（淘汰） | 受 T3 反馈约束 | 偏街头木吉他/田园民俗风，不符都市感 |
| G15 | Chamber Jazz（室内乐爵士） | ⭐⭐⭐ | 🧪 待跑 EXP-002-B | EXP-002-B（大提琴+低音单簧管） | 高级电影感、零电梯音乐味 |
| G16 | Jazz Hop / Lo-fi Jazz（复古节拍） | ⭐⭐⭐ | ⬜ 未探索 | | 空白区：偏现代节拍，待测是否合你胃口 |
| G17 | Nu-Jazz / Contemporary Indie Jazz（当代独立/新爵士） | ⭐⭐⭐ | ✅ 白名单（王牌主力！） | EXP-001-F(Morning Cafe), G(⭐最爱) / EXP-002-A,C | **首轮最大赢家！节奏感与清透度极佳** |
| G18 | Smooth / Contemporary Jazz（柔和当代） | ⭐⭐ | ⬜ 未探索 | | 需防塑料感 |
| G19 | Jazz Fusion / Jazz-Funk（融合/放克） | ⭐ | ⬜ 未探索 | | Stage 2 候选 |

---

## 2. 主奏乐器覆盖度（D2-Lead · 对应 `instruments.md`）

| ID | 乐器 / 音色 | 家族 | 当前状态 | 关联案例 / 实验 | 简评 |
| :--- | :--- | :--- | :---: | :--- | :--- |
| L01 | 弱音小号（Muted Trumpet） | 铜管 | ✅ 白名单（可用） | EXP-001-D | 融入小乐队多管乐和声时区分度好 |
| L02 | 开放小号（Open Trumpet） | 铜管 | ⬜ 未探索 | | |
| L03 | 富鲁格号（Flugelhorn） | 铜管 | ✅ 白名单（可用） | EXP-002-D, T2 | 极度温柔丝绒，独立电影感与都市红酒感俱佳 |
| L04 | 长号（Trombone） | 铜管 | ✅ 白名单（可用） | EXP-001-D | 与小号/单簧管叠合效果稳 |
| L05 | 次中音萨克斯（Tenor Sax） | 木管 | ✅ 白名单（现代组有效） | EXP-001-F, G / EXP-002-A | 放现代混音里极好听；传统慢板里易俗套 |
| L06 | 中音萨克斯（Alto Sax） | 木管 | ✅ 白名单（可用） | EXP-001-F | Morning Cafe 段落出彩 |
| L07 | 高音/上低音萨克斯（Soprano/Bari Sax） | 木管 | ⬜ 未探索 | | |
| L08 | 单簧管 / 低音单簧管（Clarinet / Bass Clarinet） | 木管 | ✅ 白名单（可用） | EXP-001-D / EXP-002-B | 兼具复古与北欧电影质感 |
| L09 | 爵士长笛（Jazz Flute） | 木管 | ⬜ 未探索 | | 空白区：适合 Morning Cafe 换气 |
| L10 | 原声三角钢琴（Acoustic Piano） | 键盘 | ✅ 白名单（与 Rhodes 叠层极佳） | EXP-001-G, F | 单独传统慢板易塌缩，混搭现代节奏极出彩 |
| L11 | 毛毡钢琴（Felt Piano） | 键盘 | 🧪 待测 EXP-002-B | Smoky Hush / EXP-002-B | 极简裸开场利器 |
| L12 | 罗兹电钢琴（Fender Rhodes） | 键盘 | ✅ 白名单（王牌音色！） | EXP-001-F, G / EXP-002-C | 赋予年轻清透 Chill 灵魂 |
| L13 | 哈蒙德管风琴（Hammond B3） | 键盘 | ⬜ 未探索 | | |
| L14 | 空心爵士电吉他（Hollow-body Guitar） | 弹拨 | ✅ 白名单（可用） | EXP-002-D（独立电影独白） | 都市感、细腻微伤，完全不土（区别于木吉他） |
| L15 | 尼龙弦/原声木吉他（Acoustic/Folk Guitar） | 弹拨 | ❌ 黑名单（淘汰） | EXP-002-T3 | 偏大自然/田园民谣风，有点土，移出搜索空间 |
| L16 | 颤音琴（Vibraphone） | 敲击 | 🧪 暂挂起（E 组被塌缩） | EXP-001-E | 未来需配现代清晰律动重测 |
| L17 | 大提琴 / 弦乐点缀（Cello / Strings） | 弦乐 | 🧪 待测 EXP-002-B | EXP-002-B（情绪拉弦钩子） | 制造极强反俗套电影情绪 |

---

## 3. 编制、律动、情绪与空间质感覆盖度（D2–D6 · 对应 `dimensions.md`）

### 编制规模（Ensemble Size）
- [ ] `E01` Solo（独奏） — `🎧 已收集参考 (Erroll Garner / Bill Evans)`
- [ ] `E02` Duo（二重奏） — `⬜ 未探索`（强烈推荐后续做“钢琴+萨克斯”或“钢琴+贝斯”清耳段落）
- [ ] `E03` Trio（三重奏） — `🎧 已收集参考 (Bill Evans, Erroll Garner, Smoky Hush)`
- [ ] `E04` Quartet（四重奏） — `🎧 已收集参考 (Ben Webster)`
- [ ] `E05` Quintet / Small Combo（五重奏） — `🎧 已收集参考 (Duke Ellington 小编制, Smoky Hush)`
- [ ] `E06` Big Band（大乐队） — `🎧 已收集参考 (Duke Ellington)`

### 速度档位（Tempo Tier）
- [ ] `T1` 极慢冥想 (55–68 BPM) — `🎧 已收集参考 (Ben Webster 慢板)`
- [ ] `T2` 慢板慵懒 (70–85 BPM) — `🎧 已收集参考 (Bill Evans, Misty, Ellington 慢板)`
- [ ] `T3` 中慢漫步 (86–102 BPM) — `🎧 已收集参考 (Smoky Hush 92 BPM, 经典摇摆)`
- [ ] `T4` 中速轻快 (105–128 BPM) — `⬜ 未探索`
- [ ] `T5` 高速燃向 (130+ BPM) — `⬜ 未探索`

### 律动骨架（Groove）
- [ ] `R01` 自由无拍 / 无鼓（Rubato / Drumless） — `⬜ 未探索`（仅前奏出现过）
- [ ] `R02` 鼓刷慢摇摆（Brushed Slow Swing） — `🎧 已收集参考 (全部4位大师通用)`
- [ ] `R03` 轻切分拉丁（Soft Bossa） — `⬜ 未探索`
- [ ] `R04` 爵士华尔兹（Jazz Waltz 3/4） — `🎧 已收集参考 (Bill Evans 经典)`
- [ ] `R05` 复古直拍（Lo-fi / Chill Beat） — `🎧 已收集参考 (Kim Oki 轻 Chill 方向)`
- [ ] `R06` 中速走路摇摆（Medium Walking Swing） — `🎧 已收集参考 (Garner, Ellington)`
- [ ] `R07` 蓝调慢拖拍（Bluesy Shuffle） — `⬜ 未探索`
- [ ] `R08` 现代切分/Neo-Soul 松弛律动（Modern Chill / Neo-Soul Pocket） — `✅ 白名单（EXP-001-G/F 大胜！）`

### 情绪色彩（Mood）
- [ ] `M01` 温暖治愈（Warm & Cozy） — `🎧 已收集参考 (Bill Evans, Garner, Webster)`
- [ ] `M02` 深夜微醺（Smoky & Intimate） — `🎧 已收集参考 (Smoky Hush, Webster, Ellington)`
- [ ] `M03` 淡淡忧郁（Wistful & Nostalgic） — `🎧 已收集参考 (Bill Evans, Garner, Ellington)`
- [ ] `M04` 清冷空灵/轻松留白（Cool & Ethereal / Chill） — `🎧 已收集参考 (Kim Oki)`
- [ ] `M05` 暗黑神秘（Noir & Brooding） — `⬜ 未探索`
- [ ] `M06` 午后明朗（Breezy & Sunlit） — `⬜ 未探索`
- [ ] `M07` 复古俏皮（Playful & Witty） — `⬜ 未探索`

### 录音空间质感（Space & Production）
- [ ] `P01` 温暖模拟磁带小酒馆（Room Mics + Tape Saturation） — `🎧 已收集参考 (Bill Evans, Smoky Hush)`
- [ ] `P02` 复古黑胶颗粒感（Warm Vinyl 1950s–60s） — `🎧 已收集参考 (Garner, Webster, Ellington)`
- [ ] `P03` 现代高保真亲密录音室（Audiophile / Indie Close-mic） — `✅ 白名单（EXP-001-G/F 明确胜出，彻底防老气）`
- [ ] `P04` 北欧空旷大厅（ECM Hall Reverb） — `⬜ 未探索`
- [ ] `P05` 微醺 Lo-fi 磁带机（Cassette Wobble） — `⬜ 未探索`
- [ ] `P06` 雨夜环境融合感（Rainy-night Ambiance） — `🌱 初始种子 (Smoky Hush)`

---

## 4. 当前“操作空间雷达”（已收敛至“都市精致感”坐标！）
- **核心美学总纲**：**Urban / City / Chic（都市感、单身在家喝红酒、Morning Cafe、独立电影深夜）**
- **两大绝对红线**：❌ 酒店大堂俗套慢爵士（Cliché） ｜ ❌ 田园大自然民谣木吉他风（Folk/Rustic）
- **已验证的 5 大王牌模块**：
  1. `EXP-002-T2`：⭐ **Silky Jazz with Beats**（单身红酒城市感、纯低音起手、可接 R&B）
  2. `EXP-001-G`：⭐ **都市律动高光**（现代 Pocket 鼓 + 钢琴/电钢，有节奏感）
  3. `EXP-001-F`：⭐ **Morning Cafe**（当代独立松弛萨克斯）
  4. `EXP-002-D`：✅ **独立电影微伤独白**（空心电吉他慢入 + 富鲁格号）
  5. `EXP-001-D`：✅ **复古丝绒管乐**（暖铜管木管复古对比）
- **下一片最值得开拓的“都市感”空白空间（全部避开大自然风！）**：
  1. **R&B × Silky Jazz 律动深化（沿 T2 拓展）**：`G16 Jazz Hop / Silky R&B-Jazz Beats`（更丝滑的都市鼓点、现代电贝斯/立式贝斯律动）
  2. **都市霓虹雨夜暗调（Urban Noir）**：`G04 Dark Urban Jazz`（高楼落地窗暗夜微醺，绝非森林自然）
  3. **都市高级音色换气**：在 `T2/G` 的现代清晰律动底座上，重测 **`L16 颤音琴 (Vibraphone)`**（高级霓虹鸡尾酒质感）和 **`L09 爵士长笛 (Airy Flute)`**（高级 Morning Cafe 换气）
  4. **非钢琴起手式库扩充**：既然“纯低音提琴起手”(`T2`) 和“空心电吉他起手”(`D`) 都大获成功，后续还可以测 **孤立鼓边律动起手**、**极简电钢单音起手**！
