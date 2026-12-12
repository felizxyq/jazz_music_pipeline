# 避坑反例库 & Exclude Styles 黑名单 (Negative Pool)

> **作用**：记录听感上明确不喜欢、容易让 AI 跑偏或塌缩进“俗套模板（Cliché）”的元素，直接沉淀为 Suno 的 `Exclude Styles` 全局防线。

---

## 1. 升级版全局防线（`EXP-001` 后迭代 v2：强力封杀俗套酒店爵士 + 锁死纯器乐）

### 常规纯器乐防线（开启 Instrumental 开关时使用 · v3 都市红线版）
```text
vocals, singing, spoken word, choir, acoustic folk guitar, fingerpicked folk, rustic, pastoral, country, campfire, nature ambient, cocktail jazz, hotel lounge, elevator music, smooth jazz, cheesy sax, predictable chord loop, monotonous background music, aggressive drums, loud brass blasts, heavy distortion, harsh treble, edm, pop chorus, fast bebop
```

### 剧本结构模式专用防线（关闭 Instrumental 开关、在 Lyrics 框写 Metatags 时使用 · v3）
> 注意：同时锁死“人声 + 酒店俗套 + 田园木吉他土气感”！
```text
vocals, singing, voice, singer, lyrics, humming, choir, backing vocals, spoken word, rap, acoustic folk guitar, fingerpicked folk, rustic, pastoral, country, campfire, jazz chords, cocktail jazz, hotel lounge, elevator music, smooth jazz, cheesy sax, swing cliché, predictable loop, overly polished commercial jazz, edm, pop chorus, aggressive loud brass
```

---

## 2. 实战踩雷记录

| 日期 | 踩雷现象（白话描述） | 触发来源 / 实验编号 | 根因与应对 |
| :--- | :--- | :--- | :--- |
| 2026-12-12 | 4 首不同 Prompt 生成出来几乎一模一样，没有区分度，偏平庸俗套 | `EXP-001` (A/B/C/E) | 同时堆砌 `slow + warm + piano + brushed drums + lounge` 触发 Suno 慢爵士吸引子；改用现代清透混音 / 非俗套乐器组合 / Lyrics 框结构剧本打破 |
| 2026-12-12 | 前 1~2 个音立刻听出雷同的 AI 爵士味 | `EXP-002-A` | Style 框出现 `jazz` + 钢琴和弦触发模型 `t=0s` 条件反射；用“去 `jazz` 词 + 纯低音提琴起手 (`T2`)”彻底破局 |
| 2026-12-12 | 木吉他听起来有点“土”、偏田园大自然风 | `EXP-002-T3` | 原声指弹木吉他自带民谣田园感，违背都市精致感；封杀 `acoustic folk guitar, rustic, pastoral`，保留**空心爵士电吉他 (`hollow-body jazz guitar`)** |
