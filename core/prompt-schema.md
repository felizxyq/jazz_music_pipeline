# 通用 6 槽位 Prompt Schema（面向复用与随机优化）

> **设计目的**：把非结构化的音乐描述转化为**标准化的 6 槽位参数结构**。  
> 这样做有两个工程收益：
> 1. **可读可调**：做控制变量实验时，明确知道每次改的是哪个槽位；
> 2. **可编程随机优化（Random Optimization）**：后期可以直接定义每个槽位的合法候选集，按约束条件自动组合出“全局一致但曲曲不同”的批量 Prompt。

---

## 1. 标准 6 槽位结构定义

```text
[S1: Genre & Sub-genre]   核心流派与子门派（锚定基因）
[S2: Mood & Scene]        情绪色彩与画面氛围（锚定情感）
[S3: Tempo & Groove]      速度区间与节奏律动（锚定骨架）
[S4: Instrumentation]     编制规模 + 1个主角乐器 + 配角节奏组（锚定音色）
[S5: Vocal / Arrangement] 人声形态（或纯器乐）与演奏动态（锚定呼吸感）
[S6: Space & Production]  录音年代、混音空间与听感质感（锚定“物理房间”）
-------------------------------------------------------------------
[NEG: Exclude Styles]     负向黑名单（防跑偏、防塑料感、防吵闹）
```

---

## 2. 面向 Stage 1 长视频的“70 / 30 锁变架构”

为了做出 **40~60 分钟既流畅一致又不单调同质化** 的长视频，我们将 6 个槽位划分为两层：

### A. 全局不变层（Global Invariants — 占权重 ~70%，全集锁定）
一旦通过 Track B + 几轮校准确定，整个长视频的 12~16 首歌都**保持一致**：
- **`S6: Space & Production`（核心粘合剂）**：统一房间感与录音质感（例如全集都是温暖黑胶小酒馆感，就像同一晚录完的专辑）。
- **`S5: Vocal / Arrangement` 的能量边界**：统一纯器乐、克制温柔的动态上限。
- **`NEG: Exclude Styles`**：全集共享一份负向黑名单，锁死下限。
- **`S3: Tempo` 的带宽约束**：例如全集限制在 `65–95 BPM`，不出现突兀加速。

### B. 受控变量层（Controlled Variance — 占权重 ~30%，按曲轮换）
这是后期做 **随机优化 / 歌单编排** 的核心操作空间：
- **`S4: Lead Instrument`（主奏乐器）**：每首歌轮换不同主角，且相邻两首不重复。
- **`S1: Sub-genre Flavor`（子流派微调）**：在兼容的近亲流派间小幅游走（例如 `Cool Jazz` ↔ `Jazz Ballad` ↔ `Soft Bossa Nova` ↔ `Ambient Jazz`）。
- **`S2: Mood Shade`（情绪明暗度）**：在同一大基调下微调冷暖（如 `warm & cozy` ↔ `wistful & nostalgic` ↔ `calm & nocturnal`）。
- **`S3: Groove Variant`（律动形态）**：鼓刷摇摆 ↔ 柔和直拍 ↔ 轻拉丁切分 ↔ 极简无鼓。

---

## 3. 输出渲染格式（Schema → Suno 文本）

Suno 支持两种等价渲染格式，实测均可稳定工作，可在首轮实验对比哪种更契合你的口味：

### 格式 A：紧凑标签流（Tag-Stack，适合精准控制变量）
> `[S1], [S2], [S3], [S4], [S5], [S6]`

示例：
```text
Cool jazz ballad, intimate late-night melancholic warmth, slow 72 BPM soft brushed drums groove, jazz quartet led by warm muted trumpet with mellow piano chords and walking upright bass, instrumental with restrained gentle dynamics, warm analog tape recording in a cozy dimly-lit club
```
Exclude Styles：
```text
vocals, singing, loud brass, aggressive drums, electronic synth, harsh treble, fast tempo, pop
```

### 格式 B：短句场景流（Concise Prose，Suno v4.5+ 对自然衔接和混音细节响应极佳）
> 用 2~3 句紧凑英文把 6 个槽位自然串联起来，保留“乐器主次关系”和“物理听感词”。

---

## 4. 后期 Random Optimization 的参数化构想（预留接口）

等 Track A + Track B 跑完、圈定出你的白名单集合后，每首歌的 Prompt 生成可以抽象为：
- `Fixed_Core` = 锁定的 `S6` + `NEG` + 能量上限
- `Sample(S1_whitelist, S2_whitelist, S3_whitelist, S4_lead_pool)`
- **防同质化约束规则（Constraints）**：
  1. `Track[i].S4_lead != Track[i-1].S4_lead`（相邻曲目主角不重样）
  2. `|Track[i].BPM - Track[i-1].BPM| <= 15`（相邻曲目速度过渡平滑）
  3. 整张歌单中同一主奏乐器占比 `<= 30%`
  4. 遵循宏观章节曲线（Act 1 轻柔入场 → Act 2 微升温 → Act 3 换质地 → Act 4 温柔收尾）
