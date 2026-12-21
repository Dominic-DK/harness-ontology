<p align="center">
  <img src="assets/banner.svg" alt="Harness Standard Ontology (HSO v2.0) — Dominic Harness Suite Unified Hub" width="100%" />
</p>

<p align="center">
  <strong>English</strong> · <a href="README.ko.md">한국어</a> · <a href="README.ja.md">日本語</a> · <a href="README.zh-CN.md">简体中文</a>
</p>

<p align="center">
  <a href="https://dominic-dk.github.io/harness-ontology/">Live Interactive Atlas (GitHub Pages)</a> ·
  <a href="ONTOLOGY.md">HSO v2.0 Specification</a> ·
  <a href="SUITE_ALIGNMENT.md">Suite Alignment &amp; Rosetta Stone</a> ·
  <a href="schema/hso-v2.schema.json">JSON Schema</a>
</p>

# Harness Standard Ontology (HSO v2.0)

**Harness Standard Ontology (HSO v2.0)** brings the invisible, overloaded word **"AI agent harness"** down from hand-waving abstraction into a deterministic, orthogonal engineering ontology and live local X-Ray scanner.

Whether an agent runs inside a consumer desktop app (ChatGPT / Claude Desktop), an agentic IDE (Antigravity / Cursor), a first-party sovereign CLI (`claude`, `agy`, `codex`), a multiplexer/supervisor substrate (`herdr`, `tmux`, Harnel L5), or an ephemeral spawned subagent, HSO v2.0 locates every influencing corpus and control boundary on a single coordinate system:

- **5 Execution Vessels (`V1`-`V5`)**: Consumer GUI App, Agentic IDE / Hybrid Host, First-Party Sovereign CLI, Multiplexer & Supervisor Substrate, Ephemeral Spawned Subagent.
- **7 Fixed Corpus & Control Axes (`C1`-`C7`)**: Constitutional Vendor Core, Hierarchical Directive Corpus, Progressive Capability Corpus, Tool & External Perception Surface, State/Memory/Artifact Ledger, Execution Boundary & Permission Envelope, Lifecycle Interceptors & Multi-Model Loop.
- **4 Epistemic Reality States (`S1`-`S4`)**: `Declared` -> `Applied` -> `Exposed` -> `Used` (grounded in `codex-harness-research` and `harnist`).
- **4 Spawn Propagation Modes (`P1`-`P4`)**: `Carry`, `Reload`, `Cond`, `Cut` (aligned 1:1 with `harness-map` `SPAWN_RULES`).
- **7 Composition & Mutation Operators (`O1`-`O7`)**: `Override`, `Cascade & Concat`, `Merge (Deny-Wins)`, `Run-All`, `Demote & Lazy-Load`, `Snapshot & Freeze`, `Scrub & Amputate`.

## Dominic Harness Suite — 5-Stage Unified Pipeline

HSO v2.0 serves as the **Stage 0 vocabulary & X-Ray hub** unifying five companion repositories into one closed meta-engineering pipeline:

| Stage | Repository | Role in the Pipeline | HSO Coordinates Owned |
| --- | --- | --- | --- |
| **Stage 0** | **[harness-ontology](https://github.com/Dominic-DK/harness-ontology)** *(this repo)* | Standard vocabulary, JSON Schema/JSON-LD, local X-Ray scanner, offline interactive Atlas | `V1`-`V5`, `C1`-`C7`, `S1`-`S3`, `O1`-`O7` |
| **Stage 1** | **[harness-map](https://github.com/Dominic-DK/harness-map)** | Directory (`--cwd`) & spawn propagation map, cross-runtime drift diagnostics, 6-area scorecard | `V3`, `V5`, `S1`-`S3`, `P1`-`P4`, `O1`-`O4` |
| **Stage 2** | **[harnist](https://github.com/Dominic-DK/harnist)** | Usage-driven skill diet (`Unused`/`Narrow`/`Common`), `base`/`domain`/`project` modules, `harnist-stub` & `roles:` slimming | `V3`, `V5`, `C2`-`C4`, `S3`-`S4`, `O5`, `O7` |
| **Stage 3** | **[harnel](https://github.com/Dominic-DK/harnel)** | 7-layer enterprise multi-machine topology (entry, gateways, observability, supervisor, isolated host, wiki) | `V1`-`V5`, `C5`-`C7`, `S4` |
| **Stage 4** | **[foundry-doctor](https://github.com/Dominic-DK/foundry-doctor)** | Multi-model agent team forging (`--owned-path` + cross-family critique) & deterministic 5-axis (80 design + 20 maturity) audit/cure | `V3`-`V5`, `C6`-`C7`, `S1`-`S4`, `O7` |

## What Is Inside

- `ONTOLOGY.md`: Formal HSO v2.0 specification plus first-party CLI deep-dive (`claude` CLI, `agy` CLI, `codex` CLI).
- `SUITE_ALIGNMENT.md`: 5-stage vertical pipeline and 1:1 Rosetta Stone mapping across every suite repository.
- `schema/hso-v2.schema.json` & `schema/hso-v2.context.jsonld`: Machine-readable JSON Schema and JSON-LD context.
- `harness_xray.py`: Zero-dependency Python 3.9+ Stage 2 empirical scanner (`hso-v2.1`) with macOS App-bundle vs Host CLI binary-drift dissection (`Claude.app` Chat/Cowork-VM/Code Tab, `ChatGPT.app` `com.openai.codex` bundled `codex-cli` + `cua_node`, `Antigravity.app`), live `S1 -> S2 -> S3 -> S4` telemetry mining (`lens` JSONL, Codex `state_5.sqlite` & `thread_spawn_edges`, Antigravity transcripts), cross-runtime Harnist diet ledger, Zero-Secret invariant, and `--nda-safe` anonymization.
- `docs/index.html`: Self-contained offline 6-view interactive Atlas with 4-language UI (`KO · EN · JA · ZH`), zero external CDN dependencies, and GitHub Pages support.
- `tests/test_harness_xray.py`: Automated contract tests covering schema completeness, drift invariants, NDA anonymization, Zero-Secret checks, and inline JS syntax verification (`node --check`).

## Quick Start

```bash
# Public NDA-safe scan (anonymizes private skills, local MCPs, and local paths)
python3 harness_xray.py \
  --workspace /path/to/your/workspace \
  --nda-safe \
  --json-out docs/live-scan.json \
  --inject-html docs/index.html

# Full local unmasked scan (git-ignored under _workspace/)
cp docs/index.html _workspace/local-atlas.html
python3 harness_xray.py \
  --workspace /path/to/your/workspace \
  --json-out _workspace/local-scan.json \
  --inject-html _workspace/local-atlas.html

# Run contract tests
python3 -m unittest discover -s tests -v
```

## License

MIT License — see `LICENSE`.
