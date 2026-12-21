<p align="center">
  <img src="assets/banner.svg" alt="Harness Standard Ontology (HSO v3.2) — You Are Not Talking to the Model. You Are Talking Through a Harness." width="100%" />
</p>

<p align="center">
  <strong>English</strong> · <a href="README.ko.md">한국어</a> · <a href="README.ja.md">日本語</a> · <a href="README.zh-CN.md">简体中文</a>
</p>

<p align="center">
  <a href="https://dominic-dk.github.io/harness-ontology/"><strong>Open Live Interactive Atlas (GitHub Pages)</strong></a> ·
  <a href="ONTOLOGY.md">HSO Specification</a> ·
  <a href="SUITE_ALIGNMENT.md">5-Project Rosetta Stone</a> ·
  <a href="schema/hso-v2.schema.json">JSON Schema</a>
</p>

# Harness Standard Ontology (HSO v3.2)

**You are not talking to the model. You are talking through an invisible Harness.**

Every power user of Claude, ChatGPT/Codex, Cursor, or Antigravity has hit the exact same maddening wall: the **same model** acts like a principal engineer in your terminal CLI, ignores your project rules in the Desktop App, and goes completely dumb the moment you spawn it as a subagent.

Meanwhile, most open-source "agent orchestration" repos just pile another noisy wrapper loop on top so agents spew more output faster — without ever answering the foundational engineering question: **what actually entered the model's context window, which binary and sandbox executed it, and which half of your rules, skills, and MCP servers is silently rotting or truncating?**

**`harness-ontology` (HSO v3.2)** pulls the overloaded buzzword *"Harness"* out of folklore into deterministic physics. With **zero external dependencies, zero LLM API calls, and a 2.5-second local scan**, it X-rays your real machine across **Claude, Codex, and Antigravity**, dissects Desktop App bundles vs Host CLIs, audits every local repository and operational pipeline across a 5-Space × 7-Axis × 4-State × 7-Spawn tensor, compiles reversible cross-runtime diet patches and `V5` subagent flags, and runs a zero-token-tax `SessionStart` rot guard (`harness_guard.py`).

---

## What a 2.3-Second X-Ray Uncovered on One Real Mac (Zero LLM Calls)

Every number below is measured directly from real local artifacts (1,550 Claude `lens` traces, 218 Claude project sessions, 2,441 Codex SQLite threads + 256 spawn edges, 716 Antigravity transcripts, and installed macOS `.app` bundles):

| Mystery Developers Blame on the Model | Physical Cause Uncovered by HSO v3.0 | Real Measurement on One Mac | How HSO v3.0 Fixes It |
| --- | --- | --- | --- |
| *"Why did my Haiku/Sonnet subagent pick the wrong skill?"* | **Invisible 1st-turn tax** exceeds the 8,000-char skill-listing budget on 200k subagents and silently truncates descriptions. | **48,947 tokens** median Turn-1 prompt (`p90: 53,959`) · **16,581-char** `skill_listing` · **10,492-char** `instructions` · **7,836-char** `mcp_instructions_delta` | Measures real `lens` Turn-1 anatomy and compiles `V5` `--bare` / role-slimmed invocations cutting 80%+ inline tokens. |
| *"Why does the Desktop App behave differently from my terminal?"* | **One account, secretly split binaries & hidden VMs.** Desktop apps bundle their own internal CLI/VM binaries that drift from your host CLI. | `Claude.app` splits into **3 sub-vessels** (Chat, `claude-code-vm` Cowork, embedded Code Tab `2.1.353`) drifting from host `claude 2.1.348`; `ChatGPT.app` (`com.openai.codex`) embeds alpha `codex-cli 0.171.0-alpha.13.2` drifting from host `codex 0.172.0`. | Native `plistlib` + bundle dissection detects binary drift and maps `V1`/`V2`/`V3` isolation boundaries explicitly. |
| *"I wrote 80 skills and 12 MCPs — why aren't they helping?"* | **Declared on disk (`S1`) != Used (`S4`).** Over half of configured items are budget-demoted, shadowed, dead stubs, or never invoked once. | **132 declared -> 82 exposed -> 58 actually used (43.9%)** · **8 broken `harnist-stub` pointers** silently rotting with zero errors. | Builds a live `S1 -> S2 -> S3 -> S4` conversion funnel and catches broken stubs and SHA-256 cross-runtime skill drift. |
| *"Why did my cleanup tool break my Codex/Antigravity workflow?"* | **Single-runtime friendly fire.** A Claude-only cleaner sees `0` Claude calls on shared `~/.agents/skills/` and archives skills you use daily in Codex/AGY. | **21 active Codex/Antigravity skills rescued** from false-positive Claude-only demotion; **256 Codex spawn edges** & **186 AGY spawns** recovered for maturity audits. | **Stage 3 Cross-Runtime Control Plane (`harness_control.py` + `harnist hso` + `foundry-doctor --hso`)** protects the 3-runtime union and applies SHA-256 rollback-safe patches. |

---

## X-Ray Your Own Machine in 30 Seconds

### Option A — Paste Into Your Coding Agent (Claude Code, Codex, or Antigravity)

```text
Read the README at https://github.com/Dominic-DK/harness-ontology, clone it locally,
run harness_xray.py and harness_control.py plan-diet against my current workspace
(read-only, without modifying my home configs), open the generated local Atlas HTML,
and summarize my harness health and biggest hidden bottlenecks in 5 crisp sentences.
```

### Option B — Run Manually (Python 3.9+ Standard Library Only, Zero `pip install`)

```bash
git clone https://github.com/Dominic-DK/harness-ontology.git
cd harness-ontology

# 1. Public NDA-safe X-Ray (anonymizes private skills, local MCPs, and local paths)
python3 harness_xray.py \
  --workspace /path/to/your/workspace \
  --nda-safe \
  --json-out docs/live-scan.json \
  --inject-html docs/index.html

# 2. Full unmasked local X-Ray (_workspace/ is git-ignored)
mkdir -p _workspace && cp docs/index.html _workspace/local-atlas.html
python3 harness_xray.py \
  --workspace /path/to/your/workspace \
  --json-out _workspace/local-scan.json \
  --inject-html _workspace/local-atlas.html
open _workspace/local-atlas.html

# 3. Stage 3 Cross-Runtime Control Plane (dry-run by default — never touches ~/ without --apply)
python3 harness_control.py plan-diet --from-hso _workspace/local-scan.json
python3 harness_control.py compile-roles --from-hso _workspace/local-scan.json

# 4. HSO v3.2 Multi-Axis Fleet Observatory & Zero-Token Continuous Rot Guard
python3 harness_fleet.py --verify-cli
python3 harness_guard.py refresh
python3 harness_guard.py hook-context   # emits 0 bytes when healthy; alerts only on real rot

# 5. Run all 16 offline contract tests (isolated apply/rollback, NDA-safe, fleet, and rot guard)
python3 -m unittest discover -s tests -v
```

---

## HSO v3.2 Multi-Axis Fleet Observatory & Zero-Token Rot Guard

Beyond single-workspace X-Rays, `harness_fleet.py` and Atlas Tab 7 audit every local repository (88 repos + global home on the reference machine) and 6 operational pipelines across **5 Spaces × 7 Axes (`C1`-`C7`) × Global vs Local Layers × 3-Runtime 7 Spawn Topologies × 4 Epistemic States (`S1`-`S4`)**.

- **Global vs Local & `O1` Shadow-Rot Detection**: Detects stale local `.claude/skills/` copies shadowing canonical `~/.agents/skills/` via SHA-256 comparison, separates unconfigured axes as `N/A` so empty axes never inflate health scores, and applies the same directive/permission/agent standards to global home as local repos.
- **Empirical Spawn Topology Matrix**: Measures real disk Turn-1 usage medians for Claude Main (`50,237` tok), Default Subagent (`33,937` tok, `-32.4%`), and Headless Pipe (`26,036` tok, `-48.2%`), explicitly tagging empirical medians vs model estimates across Claude, Codex, and Antigravity.
- **6-Circuit Physical Integrity & Zero-Token Guard**: `harness_xray.py` audits 6 physical circuits (hooks/hub, plugins, wiki, MCP binaries, `harnist` fleet, `launchd` daemons), while `harness_guard.py` hooks into `SessionStart` (0 bytes when healthy, under 15ms cached read) and nightly `dream.py` runs to surface regressions immediately.

---

## Turning Folklore into Physics: The HSO v3.0 Coordinate System

Whenever an engineer asks *"Why did the agent ignore my rule today?"*, the answer is never magic — it is a deterministic coordinate in HSO v3.0:

- **5 Execution Vessels (`V1`-`V5`)**: Consumer GUI App (`V1`), Agentic IDE / Hybrid Host (`V2`), First-Party Sovereign CLI (`V3`), Multiplexer / Supervisor Substrate (`V4`), Ephemeral Spawned Subagent (`V5`).
- **7 Fixed Corpus & Control Axes (`C1`-`C7`)**: Vendor Core (`C1`), Hierarchical Directives (`C2`), Progressive Skills (`C3`), Tools & MCP Surface (`C4`), State & Memory Ledgers (`C5`), Execution Boundary & Sandbox (`C6`), Lifecycle Hooks & Multi-Model Loop (`C7`).
- **4 Epistemic Reality States (`S1`-`S4`)**: `S1 Declared` (exists on disk) -> `S2 Applied` (passed `--cwd` & trust rules) -> `S3 Exposed` (survived token budget into prompt) -> `S4 Used` (verified invoked in real traces).
- **4 Spawn Propagation Modes (`P1`-`P4`)**: `Carry` (`P1`), `Reload` (`P2`), `Cond` (`P3`), `Cut` (`P4`) — aligned 1:1 with `harness-map` `SPAWN_RULES`.
- **7 Composition & Mutation Operators (`O1`-`O7`)**: Why rules vanish or clash — `O1 Override/Shadow`, `O2 Cascade-Concat`, `O3 Merge Deny-Wins`, `O4 Run-All Hooks`, `O5 Budget Demote & Lazy-Load`, `O6 Prefix Snapshot Freeze` (edits ignored mid-session until compaction!), and `O7 Scrub & Amputate` (`--bare`, `--restricted`, `roles:`).

---

## Stage 3 Closed-Loop Architecture: The Dominic Harness Suite

Rather than tangling agent infrastructure with product code, the **Dominic Harness Suite** separates the **System Engine** (how context, isolation, and verification work) from your **Item Engine** (the actual product or research you are building) across 5 connected repositories sharing the HSO v3.0 JSON data plane:

```mermaid
flowchart LR
  S0["Stage 0: harness-ontology (HSO v3.0)\nApp-vs-CLI X-Ray + S1-S4 Mining + Control Plane"] --> S1["Stage 1: harness-map\nCWD & Spawn Propagation Map"]
  S0 --> S2["Stage 2: harnist (harnist hso)\nCross-Runtime Guard + Module Diet"]
  S0 --> S4["Stage 4: foundry-doctor (--hso)\nMulti-Model Forge + 5-Axis Audit"]
  S2 --> S3["Stage 3: harnel\n7-Layer Enterprise Topology"]
  S4 -.->|"S4 Maturity & Cure Feedback"| S0
```

| Stage | Repository | Role in the Closed Loop | HSO Bridge |
| --- | --- | --- | --- |
| **Stage 0** | **[harness-ontology](https://github.com/Dominic-DK/harness-ontology)** *(this repo)* | Standard vocabulary, App-vs-CLI dissection, `S1`-`S4` live X-Ray, 6-circuit integrity, multi-axis fleet observatory, zero-token rot guard, 8-view offline Atlas | `harness_xray.py` · `harness_control.py` · `harness_fleet.py` · `harness_guard.py` |
| **Stage 1** | **[harness-map](https://github.com/Dominic-DK/harness-map)** | Directory (`--cwd`) & spawn propagation map (`P1`-`P4`), cross-runtime drift, 6-area scorecard | `SPAWN_RULES` · `SCORECARD` |
| **Stage 2** | **[harnist](https://github.com/Dominic-DK/harnist)** | Usage-driven skill diet, `base`/`domain`/`project` modules, `harnist-stub`, 4-vendor child profile compiler | `harnist hso --scan` · `demote --hso` guard |
| **Stage 3** | **[harnel](https://github.com/Dominic-DK/harnel)** | 7-layer enterprise multi-machine topology (entry, gateways, observability, supervisor, isolated host, knowledge wiki) | `L1`-`L7` -> `V1`-`V5`, `C5`-`C7` |
| **Stage 4** | **[foundry-doctor](https://github.com/Dominic-DK/foundry-doctor)** | Multi-model team forging (`--owned-path` + cross-family critic) & deterministic 5-axis (80 design + 20 maturity) audit/cure | `foundry-doctor audit --hso` + Codex/AGY spawn miner |

## License

MIT License — see `LICENSE`.
