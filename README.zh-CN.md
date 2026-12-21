<p align="center">
  <img src="assets/banner.svg" alt="Harness Standard Ontology (HSO v2.0) — Dominic Harness Suite 统一枢纽" width="100%" />
</p>

<p align="center">
  <a href="README.md">English</a> · <a href="README.ko.md">한국어</a> · <a href="README.ja.md">日本語</a> · <strong>简体中文</strong>
</p>

<p align="center">
  <a href="https://dominic-dk.github.io/harness-ontology/">在线交互式图谱 (GitHub Pages)</a> ·
  <a href="ONTOLOGY.md">HSO v2.0 正式规范</a> ·
  <a href="SUITE_ALIGNMENT.md">套件对齐与罗塞塔石碑</a> ·
  <a href="schema/hso-v2.schema.json">JSON Schema</a>
</p>

# Harness Standard Ontology (HSO v2.1)

**Harness Standard Ontology (HSO v2.1)** 将长期停留在抽象讨论中的 **“AI 智能体 Harness（执行框架/束缚层）”** 概念标准化为一套确定性的正交本体论与 Stage 2 动态实测 X-Ray 扫描器（支持 macOS 桌面应用包与宿主 CLI 二进制漂移剖析，以及基于 Claude `lens`、Codex `state_5.sqlite` 与 Antigravity 转录日志的 `S1`-`S4` 实测）。

即使是同一个模型，在桌面消费级应用（ChatGPT / Claude Desktop）、智能体 IDE（Antigravity / Cursor）、第一方主权 CLI（`claude`、`agy`、`codex`）、多路复用/监督基板（`herdr`、`tmux`、Harnel L5）或临时派生子智能体中运行时，影响推理的语料与控制边界也截然不同。HSO v2.0 将这些要素固定在同一套坐标系内：

- **5 大执行容器 (`V1`-`V5`)**：消费级 GUI 应用、智能体 IDE 混合宿主、第一方主权 CLI、多路复用与监督基板、临时隔离派生子智能体。
- **7 大固定语料与控制轴 (`C1`-`C7`)**：厂商基座语料、分层指令语料、渐进暴露能力语料、工具与外部感知表面、状态/记忆/产物账本、执行边界与权限包络、生命周期拦截器与多模型循环控制。
- **4 阶实存状态 (`S1`-`S4`)**：`Declared`（已声明） -> `Applied`（已装配） -> `Exposed`（已暴露） -> `Used`（已实测使用）。
- **4 大派生传播规则 (`P1`-`P4`)**：`Carry`、`Reload`、`Cond`、`Cut`（与 `harness-map` `SPAWN_RULES` 一一对应）。
- **7 大组合与变异算子 (`O1`-`O7`)**：覆盖、分层拼接、拒绝优先合并、钩子全量执行、预算降级与延迟加载、前缀快照冻结、环境清洗与派生截断。

## Dominic Harness Suite — 5 阶段统一垂直流水线

| 阶段 | 仓库 | 流水线职责 | 负责的 HSO 坐标 |
| --- | --- | --- | --- |
| **Stage 0** | **[harness-ontology](https://github.com/Dominic-DK/harness-ontology)** *(本仓库)* | 标准词汇表、JSON Schema/JSON-LD、本地 X-Ray 扫描器、离线交互式图谱 | `V1`-`V5`, `C1`-`C7`, `S1`-`S3`, `O1`-`O7` |
| **Stage 1** | **[harness-map](https://github.com/Dominic-DK/harness-map)** | 工作目录 (`--cwd`) 与派生传播图谱、跨运行时技能漂移诊断、6 维度成熟度评分 | `V3`, `V5`, `S1`-`S3`, `P1`-`P4`, `O1`-`O4` |
| **Stage 2** | **[harnist](https://github.com/Dominic-DK/harnist)** | 基于实测日志的技能瘦身、`base`/`domain`/`project` 模块装配、`harnist-stub` 与 `roles:` 裁剪 | `V3`, `V5`, `C2`-`C4`, `S3`-`S4`, `O5`, `O7` |
| **Stage 3** | **[harnel](https://github.com/Dominic-DK/harnel)** | 企业多机 7 层架构（入口、网关、观测、监督进程、隔离宿主、知识 Wiki） | `V1`-`V5`, `C5`-`C7`, `S4` |
| **Stage 4** | **[foundry-doctor](https://github.com/Dominic-DK/foundry-doctor)** | 多模型团队铸造（`--owned-path` + 跨家族对抗评审）与确定性 5 轴（设计 80 + 成熟度 20）审计修复 | `V3`-`V5`, `C6`-`C7`, `S1`-`S4`, `O7` |

## 快速开始

```bash
# 面向公开发布的 NDA-safe 扫描（自动匿名化私有技能、本地 MCP 与本地路径）
python3 harness_xray.py \
  --workspace /path/to/your/workspace \
  --nda-safe \
  --json-out docs/live-scan.json \
  --inject-html docs/index.html

# 运行契约单元测试
python3 -m unittest discover -s tests -v
```

## 许可证

MIT License — 详见 `LICENSE`。
