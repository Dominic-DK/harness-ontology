<p align="center">
  <img src="assets/banner.svg" alt="Harness Standard Ontology (HSO v3.2) — 你对话的从来不是裸模型，而是看不见的 Harness" width="100%" />
</p>

<p align="center">
  <a href="README.md">English</a> · <a href="README.ko.md">한국어</a> · <a href="README.ja.md">日本語</a> · <strong>简体中文</strong>
</p>

<p align="center">
  <a href="https://dominic-dk.github.io/harness-ontology/"><strong>打开在线交互式图谱 (GitHub Pages)</strong></a> ·
  <a href="ONTOLOGY.md">HSO 规范</a> ·
  <a href="SUITE_ALIGNMENT.md">5 仓库罗塞塔石碑</a> ·
  <a href="schema/hso-v2.schema.json">JSON Schema</a>
</p>

# Harness Standard Ontology (HSO v3.2)

**不是模型突然变笨了。你对话的从来不是裸模型，而是套在模型外面看不见的“Harness（执行束缚层）”。**

几乎所有重度使用 Claude、ChatGPT/Codex、Cursor 或 Antigravity 的工程师都撞过同一堵墙：**同一个模型**，在终端 CLI 里像资深架构师一样严格守规矩，切到桌面 App 就无视项目规范，一派生为子智能体更是突然降智。

然而市面上大多数“多智能体编排框架”只是在外面再套一层让模型疯狂吐字的包装壳，却从不回答最根本的工程问题：**这一轮究竟有哪些语料占了多少 Token、桌面 App 与终端到底在跑哪个二进制和虚拟机、你配置的上百个规则/技能/MCP 里有多少正在静默截断或腐烂？** **`harness-ontology` (HSO v3.0)** 零外部依赖、零 LLM API 调用，2.3 秒透视真机，跨 Claude、Codex 与 Antigravity 实现从实测到非破坏控制的一体化闭环。

---

## 一台真实 Mac 2.3 秒 X-Ray 揭露的 4 个隐蔽真相

| 开发者常怪罪于模型的现象 | HSO v3.0 定位的物理根因 | 真实单机实测证据 | HSO v3.0 的工程解法 |
| --- | --- | --- | --- |
| *“为什么子智能体总选错技能？”* | **首轮隐形税**冲破 200k 子智能体 8,000 字符技能列表预算，描述被静默截断。 | 首轮中位数 **48,947 Token** (`p90: 53,959`) · `skill_listing` **16,581 字符** · `instructions` **10,492 字符** | 实测 `lens` 首轮解剖并用 `V5` 角色编译器削减 80%+ 内联 Token |
| *“同一个账号，为什么 App 和 CLI 表现不同？”* | **暗中分裂的内嵌二进制与虚拟机。** 桌面端自带独立版本 CLI/VM，与终端宿主漂移。 | `Claude.app` 含三重容器 (Chat / `claude-code-vm` / 内嵌 Code `2.1.353`) 与宿主 `2.1.348` 漂移；`ChatGPT.app` (`com.openai.codex`) 暗藏 alpha 版 `codex-cli 0.171.0-alpha.13.2` 与宿主 `0.172.0` 漂移 | `plistlib` + 应用包解剖即时检出二进制漂移与 `V1`/`V2`/`V3` 边界 |
| *“配了 80 个技能和 12 个 MCP，为什么没效果？”* | **磁盘声明 (`S1`) != 实际使用 (`S4`)。** 过半配置因预算降级或坏存根零报错沉睡。 | **声明 132 -> 暴露 82 -> 实测调用 58 (43.9%)** · 检出 **8 个失效 `harnist-stub`** | 构建 `S1 -> S2 -> S3 -> S4` 转化漏斗与 SHA-256 漂移/坏存根巡检 |
| *“清理未用技能后，另一个工具的工作流崩了！”* | **单运行时清理误伤。** 仅凭 Claude 日志为 0 就归档，会误杀 Codex/Antigravity 高频共享技能。 | 从单运行时误删中**救回 21 个高频 Codex/AGY 技能** · 补全 Codex 256 / AGY 186 子派生统计 | **Stage 3 跨运行时控制面 (`harness_control.py` + `harnist hso` + `foundry-doctor --hso`)** 提供三端并集保护与 SHA-256 无损回滚 |

---

## 30 秒透视你的本机环境

```bash
git clone https://github.com/Dominic-DK/harness-ontology.git
cd harness-ontology

# 面向公开发布的 NDA-safe 扫描（仅需 Python 3.9+ 标准库）
python3 harness_xray.py --workspace /path/to/your/workspace --nda-safe --json-out docs/live-scan.json --inject-html docs/index.html

# Stage 3 跨运行时控制面（默认 dry-run，绝不改动本机配置）
python3 harness_control.py plan-diet --from-hso docs/live-scan.json
python3 harness_control.py compile-roles --from-hso docs/live-scan.json

# HSO v3.2 多轴仓库舰队观测台 (5空间 × 7轴 × 4态 × 7派生) 与 0-Token 常驻腐化守卫
python3 harness_fleet.py --verify-cli
python3 harness_guard.py refresh
python3 harness_guard.py hook-context   # 健康时输出 0 字节，仅在检出腐化时告警

# 运行全部 16 项离线契约测试
python3 -m unittest discover -s tests -v
```

---

## HSO v3.2 多轴舰队观测台与 0-Token 常驻守卫

`harness_fleet.py` 与图谱第 7 标签页将本机全部仓库（实测 88 个仓库 + 全局主目录）与 6 条运行流水线投影到 **5 空间 × 7 轴 (`C1`-`C7`) × 全局/本地层 × 3 运行时 7 种派生拓扑 × 4 态 (`S1`-`S4`)** 矩阵中。系统以磁盘真实首轮用量中位数度量 Claude 主会话 (`50,237` tok)、默认子智能体 (`33,937` tok, `-32.4%`) 与无头管道 (`26,036` tok, `-48.2%`)，检出 `O1` 本地影子腐化，并通过 `harness_guard.py` 接入 `SessionStart` 钩子与夜间批处理实现健康时零开销的持续告警。

---

## Dominic Harness Suite — Stage 3 闭环架构

| 阶段 | 仓库 | 闭环职责 | 代码级 HSO 集成 |
| --- | --- | --- | --- |
| **Stage 0** | **[harness-ontology](https://github.com/Dominic-DK/harness-ontology)** *(本仓库)* | 标准坐标系 (`V1`-`V5` · `C1`-`C7` · `S1`-`S4` · `P1`-`P4` · `O1`-`O7`)、App-vs-CLI 剖析、6回路完整性、多轴舰队观测台、0-Token 守卫与 8 视图离线图谱 | `harness_xray.py` · `harness_control.py` · `harness_fleet.py` · `harness_guard.py` |
| **Stage 1** | **[harness-map](https://github.com/Dominic-DK/harness-map)** | 目录 (`--cwd`) 与派生传播图谱、跨运行时漂移、6 维度成熟度评分 | `SPAWN_RULES` · `SCORECARD` |
| **Stage 2** | **[harnist](https://github.com/Dominic-DK/harnist)** | 基于实测日志的模块瘦身、`harnist-stub` 与 4 厂商子配置编译器 | `harnist hso --scan` · `demote --hso` 保护 |
| **Stage 3** | **[harnel](https://github.com/Dominic-DK/harnel)** | 企业多机 7 层智能体部署拓扑 | `L1`-`L7` -> `V1`-`V5`, `C5`-`C7` |
| **Stage 4** | **[foundry-doctor](https://github.com/Dominic-DK/foundry-doctor)** | 多模型团队铸造 (`--owned-path` + 跨家族评审) 与 5 轴 (设计 80 + 成熟度 20) 审计修复 | `foundry-doctor audit --hso` + Codex/AGY 派生挖掘 |

## 许可证

MIT License — 详见 `LICENSE`。
