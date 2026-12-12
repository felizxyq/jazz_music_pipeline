# Experiment Batch 模板（单轮控制变量实验单）

> **使用方式**：每做一轮 Suno 对比实验，在 `lab/` 下新建 `exp-XXX-主题.md`，记录本次测试的维度与 Prompt，实验完成后勾选 `lab/coverage-checklist.md`。

---

## 实验元信息
- **实验编号**: `EXP-001`
- **实验日期**: `YYYY-MM-DD`
- **实验目的**: （例如：锁定基准氛围，横向盲测 4 种主奏乐器）
- **基准案例（Baseline）**: （例如：`CASE-001`）
- **本次变动槽位**: （如：`S4: Lead Instrument`）
- **全局锁定部分（保持不变）**:
  - `S6 质感`:
  - `NEG Exclude Styles`:

---

## 实验组设计（Suno Prompts）

### Variant A — [变量标签]
- **覆盖维度**: `S1=... | S4=...`
- **Style Prompt**:
  ```text
  （直接可复制进 Suno 的英文 Prompt）
  ```
- **Exclude Styles**:
  ```text
  （直接可复制进 Suno 的排除词）
  ```
- **生成文件 / 链接**:

### Variant B — [变量标签]
- **覆盖维度**:
- **Style Prompt**:
  ```text
  ```
- **Exclude Styles**:
  ```text
  ```
- **生成文件 / 链接**:

---

## 试听反馈与结论（评估体系预留插槽）
> *注：系统化评估指标将在后续评估专项 Session 中补充，当前只需记录最轻量的直觉结论。*

- **最喜欢的变体**:
- **明确淘汰的变体及原因**:
- **沉淀进 `cases/snippets.md` 的好词**:
- **沉淀进 `cases/negative.md` 的黑名单词**:
- **已同步更新 `lab/coverage-checklist.md`**: `[ ] 是`
