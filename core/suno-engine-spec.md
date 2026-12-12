# Suno AI 引擎手册与 Prompt 工程规范 (Engine Spec)

> **定位**：与具体音乐流派无关的引擎适配层。总结 Suno AI 更容易理解、响应更稳定的提示词写法、结构控制技巧与防同质化策略。

---

## 1. Suno 的四大核心输入面板

在 Suno Custom Mode 中，影响生成结果的四个关键控制面如下：

| 控制面 | 作用机制 | 工程使用原则 |
| :--- | :--- | :--- |
| **Style of Music（风格框）** | 决定全局流派、乐器、情绪、速度、录音质感、人声形态 | **主战场**。遵循固定 6 槽位结构（见 `prompt-schema.md`），用清晰具体的英文短语，避免堆砌互相矛盾的形容词。 |
| **Exclude Styles（排除框）** | 负向约束，告诉模型“不要出现什么” | **防翻车利器**。长视频制作时，把讨厌的音色/风格放这里，比在正向框里写 `"no drums"` 有效得多。 |
| **Lyrics / Metatags（歌词与结构框）** | 控制歌曲结构、段落推进、独奏切换、乐器进出 | 即使做**纯音乐**，也建议用结构标签控制动态（如 `[Intro]`, `[Sax Solo]`, `[Outro]`），否则容易整首平铺直叙或突然截断。 |
| **Instrumental 开关** | 强制无歌词纯器乐 | 做 Stage 1 长视频纯音乐时**务必开启**，同时在 `Exclude Styles` 里补上 `vocals, singing, spoken word` 双重保险（部分版本仍可能偶发哼唱）。 |

---

## 2. Suno 更容易接受的 Prompt 写法原则

### 原则 A：高权重前置（Front-Loading）
Suno 对 Style 框中**靠前的词赋予更高权重**。
- ✅ 推荐顺序：**核心子流派 → 情绪/氛围 → 节奏/速度 → 主奏乐器 → 伴奏编制 → 录音/空间质感**。
- ❌ 避免把最关键的乐器或流派藏在一段 400 字散文的最后一句。

### 原则 B：短语化描述 > 抽象文学形容词（Concrete Sonic Cues）
Suno 是基于声学标签训练的，**“听得见的物理描述”**远比抽象形容词管用：
- ❌ 抽象无效：`sophisticated, emotional masterpiece, reminds me of autumn memories`
- ✅ 具体有效：`warm muted trumpet, brushed snare drums, upright walking bass, slow 75 BPM, cozy late-night jazz club acoustics, subtle vinyl warmth`

### 原则 C：用自然短语串联，而非堆砌冲突标签
- Suno v4/v4.5+ 既能读懂逗号分隔的标签串，也能读懂简洁紧凑的自然语言风格描述（约 2~4 句，或 6~12 个精准短语）。
- **切忌标签打架**：比如同时写 `fast bebop` 和 `slow sleepy ballad`，或同时写 `minimal solo piano` 和 `lush big band brass`，会导致模型精神分裂或音质发糊。

### 原则 D：绝对不要在正向框写否定词（Avoid Negatives in Positive Prompt）
- ❌ 正向框写 `no vocals, without drums, not loud` —— 模型经常忽略 `no/without` 反而把 `vocals/drums` 生成出来。
- ✅ 正确做法：把不需要的元素移入 **Exclude Styles**，正向框只写想要的东西（例如想要无鼓，正向写 `intimate piano and upright bass duo, drumless`，同时 Exclude 框写 `drums, percussion`）。

### 原则 E：主奏乐器要限定数量（Focus the Lead）
- 一首歌里同时列出 5~6 个主奏乐器（如 `trumpet, saxophone, guitar, flute, violin, piano`），Suno 要么全部糊成一团，要么随机忽略其中一半。
- ✅ 最佳实践：**1 个明确主角（Lead） + 2~3 个清晰配角（Backing / Rhythm Section）**。

---

## 3. 纯音乐结构控制常用 Metatags（放在 Lyrics 框中）

> 注意：如果开了 `Instrumental` 开关，部分 Suno 界面会隐藏歌词框；若想精细控制结构，可关闭开关并在歌词框只写 `[Instrumental]` + 结构标签（搭配 Exclude `vocals`）。常规批量生产直接开 `Instrumental` 开关即可。

| 类别 | 常用标签示例 | 实际效果 |
| :--- | :--- | :--- |
| **段落骨架** | `[Intro]`, `[Main Theme]`, `[Bridge]`, `[Outro]`, `[Fade Out]` | 让曲子有起承转合，尤其是 `[Gentle Fade Out]` 能有效减少结尾戛然而止。 |
| **独奏切换** | `[Warm Piano Intro]`, `[Muted Trumpet Solo]`, `[Upright Bass Interlude]`, `[Saxophone Lead]` | 打破 AI 循环重复感，制造真实乐队“轮流独奏”的呼吸感。 |
| **能量与动态** | `[Soft and Sparse]`, `[Subtle Groove Enters]`, `[Intimate Pullback]`, `[Warm Resolution]` | 引导曲目内部有轻微起伏，不死板。 |

---

## 4. 打破 AI 同质化的 4 个工程杠杆（为后期 Random Optimization 做准备）

如果反复用相似的词生成 15 首 Jazz，Suno 很容易陷入**“同一个和弦走向 + 同一个电钢音色 + 同一个鼓循环”**的同质化陷阱。要系统性打破它，必须主动扰动以下 4 个正交维度：

1. **换主奏乐器族（Instrument Family Switch）**：不要连续两首都用吹管乐（小号/萨克斯），要在 `吹管 ↔ 键盘 ↔ 弹拨（吉他/颤音琴）↔ 贝斯领奏` 之间轮换。
2. **换节奏骨架（Groove & Drum Switch）**：`Brushed Swing（鼓刷摇摆）` ↔ `Bossa Nova（轻切分拉丁）` ↔ `Straight Lo-fi Groove（直拍律动）` ↔ `Drumless Rubato（无鼓自由拍）`。
3. **换编制规模（Ensemble Size Switch）**：`Solo（独奏）` ↔ `Duo（二重奏）` ↔ `Trio（经典钢琴三重奏）` ↔ `Quartet（四重奏带管乐）`。
4. **换和声色彩与空间感（Mood & Room Switch）**：`Warm & Cozy（暖色微醺）` ↔ `Cool & Melancholic（冷色微忧郁）` ↔ `Breezy & Sunlit（轻快明亮）` ↔ `Noir & Rainy（暗调电影感）`。

---

## 5. 常见翻车症状与排查对照

| 常见翻车现象 | 常见原因 | 修复动作 |
| :--- | :--- | :--- |
| 突然冒出鬼畜哼唱/人声 | 没开 Instrumental 或流派词隐含了人声（如 `vocal jazz`, `soul`） | 开启 Instrumental + Exclude 加入 `vocals, singing, humming, choir` |
| 听起来像廉价电梯音乐/塑料感重 | 写了 `smooth jazz` 或 `relaxing background music` 等泛词 | 改用真实原声乐器与录音质感词：`acoustic upright bass, wooden resonance, natural room reverb, organic live recording` |
| 中后段突然变吵、飙高音 | 没约束动态，或触发了 Big Band / Bebop 能量词 | 正向加 `restrained, gentle dynamics, soft touch`，Exclude 加 `loud brass, aggressive drums, energetic, high-pitched` |
| 几首歌听起来像同一首歌的变体 | Style Prompt 相似度 > 85%，或触发了“慢爵士套路吸引子” | 见下方第 6 节“实测反塌缩与情绪叙事法则” |

---

## 6. 实测工程铁律（由 `EXP-001` 真实实验提炼）

### 铁律 1：警惕“慢爵士鸡尾酒塌缩陷阱（Slow Jazz Attractor）”
- **实测现象**：当 Prompt 同时堆砌 `slow ballad + warm piano + brushed drums + lounge/cozy` 时，无论你细微改动什么乐器（华尔兹、颤音琴、小号），Suno 都很容易塌缩成同一首“俗套酒店背景爵士”，毫无区分度。
- **破局方法**：
  1. **用现代混音与明确律动拉出区分度**：像 `EXP-001-G/F` 里的 `modern pocket drums, deep bouncy upright bass, crisp contemporary studio mix, neo-soul warmth`，能立刻把 Suno 拉出老派模板；
  2. **大幅削减安全泛词**：删除 `lounge, cozy, relaxing, smooth, warm classic ballad`，改用更具张力和独特声学特征的词（`raw unpolished indie jazz`, `aching modal tension`, `nordic chamber jazz`, `sparse minimalist`）；
  3. **Exclude 明确封杀俗套**：在 `Exclude Styles` 中直接加入 `cocktail jazz, hotel lounge, elevator music, smooth jazz, predictable chord loop`。

### 铁律 2：如何用 Suno 做出“缓慢进入 + 抓人情绪”的叙事弧线？
开着 `Instrumental` 开关只填 Style 框，Suno 倾向于从第 1 秒就铺满全部乐器并匀速循环，缺乏停下来想听的情绪钩子。
- **核心解法：用 Custom Lyrics 框写“纯结构剧本（Metatags Only）”**
  1. **关闭** `Instrumental` 开关（让 Lyrics 框生效）；
  2. 在 `Exclude Styles` 强力锁死人声：`vocals, singing, voice, humming, choir, spoken word, lyrics`；
  3. 在 Lyrics 框中**不写任何歌词**，只写带情绪与乐器进出指令的方括号剧本，例如：
     ```text
     [Instrumental]
     [Intro - Bare Solo Piano, Very Quiet and Slow, Unhurried Silence]
     [Verse - Lone Deep Double Bass Enters Slowly, Minimalist]
     [Theme - Raw Expressive Saxophone Enters Like a Quiet Confession]
     [Build - Loose Organic Drums Enter, Rising Emotional Tension]
     [Climax - Heartfelt Swell, Aching Melody, Full Quartet Breathing Together]
     [Breakdown - Drums Drop Out, Fragile Piano and Lingering Bass]
     [Outro - Unresolved Bittersweet Chord, Quiet Fade]
     ```
  4. **效果**：强迫 Suno 真正经历“极简留白开场 → 主角乐器抓耳进入 → 情绪涌起高潮 → 抽离回味”，彻底告别扁平循环！

### 铁律 3：“特洛伊木马法”打破第 1~2 个音的流派条件反射（De-Jazzifying the Opening）
- **实测现象（`EXP-002`）**：只要 Style 框中出现 `jazz` + `piano`，Suno 在 `t = 0s` 会条件反射式地弹出雷同的“标准爵士钢琴和弦”，前两个音就暴露出浓重的 AI 模板味。
- **破局方法**：
  1. **整段 Style 框删掉 `jazz` 关键词**：改用 `Korean indie film score`、`modern classical minimalism`、`nocturnal neo-soul instrumental`、`indie chamber music` 作为开场声学语境，靠**乐器组合**（`upright bass + breathy tenor saxophone + fender rhodes`）隐式带出高级爵士质感；
  2. **把 `jazz chords, swing cliché` 加入 Exclude Styles**，禁止前两秒弹套路和弦；
  3. **强制切换“第 1 秒唯一发声源”**：在 Lyrics 剧本 `[Intro]` 中限定非钢琴和弦起手（如纯低音提琴独奏、极简单音留白、赤裸木吉他拨弦、独奏大提琴长音）。
  4. **进阶外挂（后续可用）**：利用 Suno 的 `Audio Upload` 上传 5~8 秒自定义极简前奏种子，可 100% 物理绕过模型的 `t = 0s` 统计学惯性。
