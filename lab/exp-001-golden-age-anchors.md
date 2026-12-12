# EXP-001 · 第一轮实验：黄金时代口味锚定 + 首探空白区

> **重要 Suno 实操提示**：Suno 会屏蔽真实艺术家名字（如直接写 `Bill Evans` 或 `Duke Ellington` 会报错或被忽略）。下面所有 Prompt 都已把四位大师的**真实音乐基因**翻译成 Suno 能稳定响应的声学与编曲语言，可直接复制粘贴进 Suno Custom Mode（记得打开 **Instrumental** 开关）。

---

## 实验元信息
- **实验编号**: `EXP-001`
- **实验目的**:
  1. 用 **Variant A–D** 验证四位黄金时代大师的经典原声基因；
  2. 用 **Variant E** 探路相邻空白乐器（富鲁格号 + 颤音琴）；
  3. 用 **Variant F & G** 重点测试 **Kim Oki 式的当代年轻轻松 Chill 爵士**，以及 **“经典爵士优雅和声 × 当代年轻松弛混音”的 Mix 配方**，找到你最舒服的“复古 vs 现代”黄金比例！
- **全局统一设定**：
  - **Instrumental 开关**：开启（ON）
  - **全局 Exclude Styles（5 组通用，直接粘贴）**：
    ```text
    vocals, singing, humming, spoken word, electronic synth, pop drums, harsh treble, bright smooth jazz sax, loud brass blasts, heavy distortion, modern edm, fast bebop, cheesy elevator music
    ```

---

## 实验组设计（5 组对照 Prompt）

### Variant A · 印象派抒情华尔兹三重奏（对标 Bill Evans）
- **覆盖维度**: `G01 Cool Jazz` + `G02 Ballad` | `L10 原声钢琴` | `E03 Trio` | `T2 78 BPM` | `R04 3/4 华尔兹` | `M03 诗意怀旧` | `P01 小酒馆原声`
- **Style of Music（直接复制）**:
  ```text
  Lyrical cool jazz piano trio, jazz waltz in 3/4 time, 78 BPM, delicate acoustic grand piano with impressionist rich jazz voicings, conversational walking upright bass, ultra-soft brushed drums, wistful warm melancholy, spacious negative space, restrained intimate dynamics, natural room mics, 1960s warm analog live club recording
  ```
- **你试听时关注**：钢琴触键是不是够通透细腻？三拍子摇曳感是不是很高级、适合当 60 分钟里的“优雅换气段”？

---

### Variant B · 浪漫丰润深夜慢板钢琴（对标 Erroll Garner《Misty》）
- **覆盖维度**: `G02 Ballad` + `G03 Lounge` + `G06 Swing` | `L10 丰润浪漫钢琴` | `E03 Trio` | `T2 74 BPM` | `R02 慢摇摆` | `M01 温暖浪漫` | `P02 50s 温暖黑胶` | `C01 自由前奏`
- **Style of Music（直接复制）**:
  ```text
  Romantic 1950s jazz piano ballad, lush expressive acoustic piano chords, rubato romantic intro into laid-back behind-the-beat swing, slow 74 BPM, warm woody upright bass, gentle brushed snare, nostalgic supper club warmth, velvety lush harmonies, vintage warm vinyl texture, tape saturation, intimate acoustic mix
  ```
- **你试听时关注**：对比 Variant A，这种更饱满、更像老电影的浪漫钢琴感觉，你更偏爱 A 的清冷诗意还是 B 的浓郁温暖（或者两者搭配极佳）？

---

### Variant C · 烟嗓气声次中音萨克斯四重奏（对标 Ben Webster）
- **覆盖维度**: `G02 Ballad` + `G06 Classic Swing` | `L05 气声次中音萨克斯` | `E04 Quartet` | `T1 66 BPM` | `R02 慢摇摆` | `M02 深夜微醺` | `P01/P02 模拟磁带`
- **Style of Music（直接复制）**:
  ```text
  Intimate late-night jazz ballad quartet, smoky breathy tenor saxophone lead with warm sub-tone velvet phrasing, very slow 66 BPM, mellow comping piano voicings, deep woody upright bass, whisper-soft brushed ride cymbal, tender smoky lounge warmth, natural close-mic room acoustics, 1950s analog tape saturation
  ```
- **你试听时关注**：萨克斯出来的是不是温暖沙哑的“气声感”（而不是刺耳高亢的现代流行萨克斯）？

---

### Variant D · 丝绒暖铜管与木管精致小乐队（对标 Duke Ellington 抒情小乐队面）
- **覆盖维度**: `G06 Classic Swing` + `G02 Ballad` | `L01 弱音小号` + `L04 暖长号` + `L08 单簧管` | `E05 Small Combo` | `T3 88 BPM` | `R02/R06 经典慢摇摆` | `M02/M03 优雅复古` | `P02 50s 黑胶`
- **Style of Music（直接复制）**:
  ```text
  Vintage 1950s mainstream swing ballad, intimate small jazz combo, velvety warm horn harmonies blending muted trumpet, mellow trombone and warm woodwind clarinet, graceful acoustic piano fills, steady walking upright bass, soft brushed drums, laid-back 88 BPM, sophisticated dark-wood lounge elegance, restrained gentle dynamics, warm vintage vinyl recording
  ```
- **你试听时关注**：这种多件铜管/木管丝绒般叠在一起的复古厚重感，在长视频里听起来会不会太吵？还是刚好给整张歌单增加了极棒的“层次厚度”？

---

### Variant E · 空白区探路盲测：丝绒富鲁格号 + 梦幻颤音琴（相邻高潜力区）
- **覆盖维度**: `G01 Cool Jazz` | `L03 富鲁格号` + `L16 颤音琴`（两个 `⬜ 未探索` 新乐器） | `E04 Quartet` | `T2 80 BPM` | `R02 慢摇摆` | `M01/M04 温柔清透` | `P01 小酒馆模拟`
- **Style of Music（直接复制）**:
  ```text
  Warm cool jazz quartet, velvety flugelhorn melody trading gentle phrases with dreamy warm vibraphone, slow 80 BPM, soft mellow piano chords, deep walking upright bass, brushed snare drums, cozy nocturnal warmth with airy elegance, restrained dynamics, natural room mics, warm analog tape saturation
  ```
- **你试听时关注**：这两种你之前没提过的乐器（比小号更圆润的富鲁格号 + 像星光水波的颤音琴），插在上面 4 首之间听起来违不违和？能不能作为后续 60 分钟长视频的“新鲜感秘密武器”？

---

### Variant F · 当代年轻轻松 Chill 爵士（对标 Kim Oki 现代独立质感）
- **覆盖维度**: `G17 Contemporary Indie / Neo-Soul Jazz` | `L05/L06 温柔情感萨克斯` + `L12 罗兹电钢/钢琴` | `E04 Quartet` | `T2 82 BPM` | `R08 现代松弛 Chill 律动` | `M03/M04 年轻治愈微醺` | `P03 现代清透亲密录音室`
- **Style of Music（直接复制）**:
  ```text
  Contemporary indie jazz, modern chill neo-soul jazz quartet, expressive warm alto and tenor saxophone melody with heartfelt conversational phrasing, sparse mellow fender rhodes and soft acoustic piano chords, deep warm upright bass, laid-back relaxed chill drums, 82 BPM, youthful effortless cozy night mood, bittersweet yet comforting, crisp clean modern studio acoustics, intimate close-mic clarity
  ```
- **你试听时关注**：去掉老式 1950s 黑胶发闷感、换成更干净清透的现代混音 + 轻松 Chill 鼓点后，是不是刚好戳中你想要的“年轻轻松不老派”？

---

### Variant G · 黄金混血 Mix 实验（Bill Evans 细腻和声 × Kim Oki 年轻 Chill 质感）
- **覆盖维度**: `G01 Cool Jazz` + `G17 Contemporary Chill Jazz` | `L10/L11 原声/毛毡钢琴` + `L12 极轻电钢点缀` + `L05 气声萨克斯` | `E04` | `T3 86 BPM` | `R05/R08 轻巧现代松弛律动` | `M01/M03 温暖清透` | `P03 现代温暖亲密录音室`
- **Style of Music（直接复制）**:
  ```text
  Modern chill jazz quartet blending classic lyrical piano jazz with youthful neo-soul warmth, delicate expressive acoustic piano chords layered with subtle warm rhodes, gentle breathy saxophone accents, deep bouncy upright bass, soft relaxed modern pocket drums with light brushes, 86 BPM, effortless sunlit-to-dusk chill vibe, crisp warm contemporary studio mix, organic acoustic clarity without heavy vintage crackle
  ```
- **你试听时关注**：这是专门为了 **Stage 1 长视频“复古×现代无缝衔接”** 设计的桥梁配方——如果这版好听，以后我们就能在 60 分钟里自然地把经典大师的优雅和当代年轻的 Chill 感融为一炉！

---

## 试听反馈与结论（已完成）
- **Variant G（黄金混血 Mix）**: ⭐ **强烈喜欢（突出项）** — 有节奏感，现代清透，可以作为歌单亮点突出。
- **Variant F（Kim Oki 当代年轻 Chill）**: ⭐ **喜欢（Morning Cafe 担当）** — 清爽松弛，适合作为晨间咖啡馆段落。
- **Variant D（Duke Ellington 暖管乐小乐队）**: ✅ **可用** — 与现代组形成清晰音色区分度。
- **Variant A / B / C / E**: ❌ **严重同质化（无区分度）** — 输入 Suno 后全部塌缩成了几乎一样的常规慢爵士。

### 核心工程复盘（为什么 A/B/C/E 塌缩？）
1. **“安全慢爵士吸引子”效应**：当 Prompt 同时包含 `slow + warm + piano + brushed drums + vintage/lounge` 时，Suno 会忽略细微乐器差异，强行生成千篇一律的“酒店/咖啡馆套路爵士（Cliché）”。
2. **缺少结构张力控制**：纯开 `Instrumental` 开关无法控制乐器何时进入、情绪何时爆发，导致整首扁平循环，缺乏“缓慢进入 → 抓人情绪”的叙事感。
3. **下一步方向（→ EXP-002）**：
   - 彻底剔除触发 Cliché 的安全泛词（`lounge / cozy / warm vintage ballad`）；
   - 启用 **Lyrics 框纯结构 Metatags**（关掉 Instrumental 开关 + Exclude 锁死人声），强迫 Suno 做出“极简慢入 → 层层递进 → 情绪释放 → 留白收尾”的电影叙事感（对标 Kim Oki《Undecided Relationship》）。
