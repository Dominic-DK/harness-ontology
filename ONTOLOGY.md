# Harness Standard Ontology (HSO v3.2) — 공식 표준 명세서

- **표준 버전**: `hso-v3.2` (Stage 3 교차 런타임 제어판 · 6대 물리 무결성 회로 · 5공간 × 7축 × 4태 × 7스폰 다축 플릿 관측소 · 0-토큰 상시 부패 경보)
- **작성일**: 2026-12-21
- **기계 가독 스키마**: `schema/hso-v2.schema.json`, `schema/hso-v2.context.jsonld` (`hso-v2.0` / `hso-v2.1` / `hso-v3.0` / `hso-v3.2` 호환)
- **스위트 통합 매핑**: `SUITE_ALIGNMENT.md` (`harness-ontology` · `harness-map` · `harnist` · `harnel` · `foundry-doctor`)
- **실측·제어·관측 엔진**: `harness_xray.py`, `harness_control.py`, `harness_fleet.py`, `harness_guard.py` (Python 3.9+ 표준 라이브러리 전용, Zero-Secret)

---

## 1. 선언문: 왜 '하네스(Harness)'를 온톨로지로 고정해야 하는가

현재 AI 엔지니어링 현장에서 **"하네스(Harness)"**라는 단어는 가장 많이 쓰이면서도 가장 모호한 단어다. 같은 회의실에서도 누군가는 ChatGPT 앱이나 Claude 데스크톱을 하네스라 부르고, 누군가는 `claude`나 `agy`, `codex` CLI를, 누군가는 `CLAUDE.md`와 스킬 묶음을, 또 누군가는 `herdr` 같은 터미널 멀티플렉서나 `llm-assemble`로 스폰한 격리 서브에이전트를 하네스라 부른다.

이 혼란의 원인은 단순하다. **모델 가중치 바깥에서 모델의 매 턴 확률 분포와 물리적 행동 반경을 지배하는 두 개의 직교 차원 — "어디에 기생해 실행되는가(실행 그릇 위상)"와 "무엇이 어떻게 흘러들어와 개입하는가(고정 코퍼스·제어 축)" — 이 하나의 은유로 뒤섞여 있기 때문이다.**

**Harness Standard Ontology (HSO v1.0)**는 이 보이지 않던 중력장을 추상화의 안개에서 지상으로 끌어내리기 위해, 세상의 모든 AI 실행 환경을 다음 **3차원 직교 좌표계 + 8단계 턴 생명주기**로 고정한다.

> **HSO v2.0 정식 정의**: 하네스(Harness)란 특정 실행 그릇(`Vessel ∈ V1..V5`) 위에서, 7대 고정 코퍼스·제어 축(`Axis ∈ C1..C7`)을 7대 결합·변이 연산자(`Operator ∈ O1..O7`)와 4대 스폰 전달 규칙(`Propagation ∈ P1..P4`)으로 합성하여, 4단계 실재성 상태(`S1 Declared -> S2 Applied -> S3 Exposed -> S4 Used`)와 8단계 턴 생명주기(`Phase ∈ T0..T7`) 동안 언어 모델의 입력 컨텍스트와 실행 경계를 결정론적으로 조율하는 시스템 전체다. 상세 스위트 5대 프로젝트 로제타 스톤 매핑은 `SUITE_ALIGNMENT.md`에 수록되어 있다.

---

## 2. HSO v1.0 3차원 직교 공리계

### 2.1 제1차원 — 실행 그릇 위상 (`Execution Vessel Topology`, `V1`-`V5`)

똑같은 모델(예: Claude Opus, Gemini, GPT)이라도 어떤 그릇 안에서 실행되느냐에 따라 사용자가 볼 수 있는 코퍼스와 통제할 수 있는 경계가 완전히 달라진다.

| ID | 영문 표준명 | 한국어 표준명 | 핵심 경계와 특징 | 대표 실물 사례 |
|---|---|---|---|---|
| **V1** | Consumer GUI App | 소비자 GUI 앱 그릇 | 벤더가 비공개 시스템 프롬프트와 암묵 메모리를 잠가 두고, 승인된 폴더와 커넥터(MCP)만 제한적으로 여는 닫힌 대화형 그릇 | ChatGPT App, Claude Desktop / Cowork, Web Chat |
| **V2** | Agentic IDE & Hybrid Host | 에이전틱 IDE·하이브리드 호스트 | 에디터·LSP·브라우저·아티팩트 브레인이 결합되고 Plan/Execute 이원 모델 교대와 백그라운드 리액티브 웨이크업이 내장된 반개방형 그릇 | Antigravity App, Cursor, IDE ACP Host |
| **V3** | First-Party Sovereign CLI | 퍼스트파티 주권형 CLI | 로컬 FS·Git·계층형 규칙·라이프사이클 훅·플러그인을 사용자가 직접 통제하고 플래그(`--bare`, `--restricted`, `--sandbox`)로 레이어를 탈착할 수 있는 1급 호스트 | `claude` (`2.1.348`), `agy` (`1.6.1`), `codex` (`0.172.0`) |
| **V4** | Multiplexer & Daemon Substrate | 멀티플렉서·데몬 기판 | 모델 추론은 직접 수행하지 않으나 PTY·비재사용 패인 ID(`wN:pM`)·유닉스 소켓 리스·원격 E2EE 릴레이로 에이전트 프로세스 수명과 입출력을 지배하는 하부 기판 | `herdr`, `tmux`, `doriterm`, `codex app-server`, `agy --server`, `gajae-way` |
| **V5** | Ephemeral Spawned Subagent | 파생·격리 단명 서브에이전트 | 부모 에이전트나 오케스트레이터가 명시적 태스크 패킷·제한된 도구·소유 경로(`--owned-path`)·워크스페이스 격리만 부여해 띄운 단명 워커 | `claude -p --bare`, `codex exec`, `agy invoke_subagent`, `llm-assemble` 워커 |

### 2.2 제2차원 — 7대 고정 코퍼스·제어 축 (`Invariant Corpus & Control Axes`, `C1`-`C7`)

어떤 그릇(`V1`-`V5`)을 쓰든 모델의 판단과 행동에 영향을 미치는 내외부 요소는 아래 7개의 불변 축으로 빠짐없이 분해된다.

| ID | 영문 표준명 | 한국어 표준명 | 계층 성격 | 실제 주입·개입 대상 | 주요 연산자 |
|---|---|---|---|---|---|
| **C1** | Constitutional & Vendor Core | 헌법·벤더 기저 코퍼스 | `text_corpus` | 벤더 기본 시스템 프롬프트, 안전핀, 도구 문법, 추론 강도(`effort`), 프리픽스 스냅샷 정책 | `O4`, `O5` |
| **C2** | Hierarchical Directive Corpus | 계층형 지시 코퍼스 | `text_corpus` | 관리 정책 -> 전역(`~/.claude/CLAUDE.md`, `~/.gemini/config/GEMINI.md`, `~/.codex/AGENTS.md`) -> 레포 루트 -> 하위 디렉터리 상향 규칙 | `O1`, `O2`, `O3`, `O5` |
| **C3** | Progressive Capability Corpus | 점진 노출 능력·절차 코퍼스 | `text_corpus` | 이름·1줄 설명만 상주하다 트리거 시 본문이 펼쳐지는 `SKILL.md`, 슬래시 커맨드, 워크플로우, 플러그인 번들 | `O1`, `O3`, `O5` |
| **C4** | Tool & External Perception Surface | 도구·외부 감각 스키마 코퍼스 | `schema_corpus` | 내장 도구, Eager/Lazy MCP 스키마(`mcp_config.json`, `.mcp.json`, `config.toml`), 브라우저·LSP·컴퓨터 유즈 표면 | `O1`, `O3`, `O5` |
| **C5** | State, Memory & Artifact Ledger | 기억·상태·아티팩트 원장 | `state_corpus` | 대화 트랜스크립트(`transcript.jsonl`), 컴팩션 요약(`<CONTEXT_SUMMARY>`), 아티팩트 브레인, 로컬 SQLite 메모리 DB | `O2`, `O4`, `O5` |
| **C6** | Execution Boundary & Permission Envelope | 실행 경계·권한 외피 | `control_envelope` | OS 샌드박스, 승인 모드(`plan`/`manual`/`acceptEdits`/`auto`/`bypassPermissions`), 신뢰 폴더, 워크트리 격리, 배타적 소유 경로 | `O1`, `O5`, `O6` |
| **C7** | Lifecycle Interceptors & Multi-Model Loop | 생명주기 가로채기·루프 제어 | `control_envelope` | 라이프사이클 훅(`SessionStart`..`Stop`), Plan/Execute 모델 핸드오프, 교차 패밀리 비평가, 완료 영수증·린트 래칫 게이트 | `O5`, `O6` |

### 2.3 제3차원 — 코퍼스 결합·변이 연산자 (`Influence Operators`, `O1`-`O6`)

실제 현장에서 "분명히 규칙을 적어놨는데 왜 모델이 무시했지?" 또는 "왜 어제랑 다르게 행동하지?"라는 미스터리는 대부분 아래 6가지 연산자 중 하나가 암묵적으로 작동했기 때문에 발생한다.

1. **`O1. Override & Shadow` (우선순위 덮어쓰기·섀도잉)**: 상위 범위(워크스페이스, CLI 인라인 플래그, 관리 정책)가 동명의 전역 스킬·설정을 덮어쓰고 가린다. 본 머신 실측에서도 `llm-assemble`, `astra-team`, `image-gen`, `maestro`, `ontologize` 등 **15개 스킬이 복수 경로에 중복 배치되어 섀도잉**되고 있었다.
2. **`O2. Cascade & Dedupe` (계층 누적·실경로 중복 제거)**: 현재 작업 디렉터리(CWD)에서 Git 루트와 홈으로 올라가며 지시 코퍼스를 누적하되, 심볼릭 링크를 해소한 동일 실경로 파일은 한 번만 주입한다.
3. **`O3. Demote & Lazy-Load` (예산 강등·점진 지연 로딩)**: AGY의 경우 상시 규칙 파일당 24,000바이트 상한과 전체 상시 규칙 전용 20,000토큰 예산(`defaultRulesBudget`)을 넘으면 인라인 텍스트를 **파일 경로 포인터로 강등(demote)**해 온디맨드 읽기로 전환한다. 본 머신 실측에서 `C3` 스킬 87개의 전체 본문은 241,541토큰이지만 점진 노출 덕분에 초기 상주 메타는 5,720토큰으로 **97.6%의 컨텍스트 절감**이 일어났다.
4. **`O4. Snapshot & Freeze` (프리픽스 박제·캐시 고정)**: Claude Code의 `--system-prompt-snapshot on`(기본값)처럼 첫 턴에 렌더링된 시스템 프롬프트를 통째로 박제해, 대화 도중 규칙 파일을 고쳐도 컴팩션 전까지는 캐시 적중을 위해 옛 프리픽스를 그대로 보낸다.
5. **`O5. Amputate & Scrub` (코퍼스 절단·환경 세척)**: `claude -p --bare`, `--restricted`, `--safe-mode`, `codex exec`, 또는 `invoke_subagent` 스폰 시 부모의 훅·자동 메모리·전역 규칙·위험 환경변수를 의도적으로 절단한다. 본 머신 실측에서 일반 대화형 CLI(32,389 인라인 토큰)를 `claude -p --bare`로 스폰하면 **131개 아티팩트(25,918 인라인 토큰)가 즉시 절단**된다.
6. **`O6. Intercept & Gate` (실행 가로채기·결정론 게이트)**: `PreInvocation`, `PreToolUse`, `Stop` 훅이나 완료 감사 영수증, 린트 래칫이 모델의 도구 호출과 완료 선언을 런타임 밖에서 가로채 거부하거나 피드백을 재주입한다.

### 2.4 코퍼스 중력장 및 8단계 턴 생명주기 다이어그램

```mermaid
flowchart LR
  subgraph Corpus["7대 고정 코퍼스·제어 축"]
    C1["C1. 헌법·벤더 코어"]
    C2["C2. 계층형 지시 규칙"]
    C3["C3. 점진 노출 스킬·플러그인"]
    C4["C4. 도구·MCP 감각 표면"]
    C5["C5. 기억·상태·아티팩트 원장"]
    C6["C6. 실행 경계·권한 외피"]
    C7["C7. 생명주기 훅·다중 모델 루프"]
  end

  subgraph Ops["6대 결합 연산자"]
    O12["O1 Override / O2 Cascade"]
    O34["O3 Demote-Lazy / O4 Snapshot"]
    O56["O5 Amputate / O6 Intercept-Gate"]
  end

  subgraph Loop["턴 생명주기 (T0 - T7)"]
    T0["T0 부트·탐색"] --> T1["T1 세션·인증"]
    T1 --> T2["T2 프롬프트 조립·박제"]
    T2 --> T3["T3 모델 호출 (PreInvocation)"]
    T3 --> T4["T4 도구 검문 (PreToolUse)"]
    T4 --> T5["T5 실행·서브에이전트 스폰"]
    T5 --> T6["T6 후처리·압축 (PostToolUse)"]
    T6 --> T7["T7 완료 감사 (Stop Gate)"]
    T6 -.->|"다음 턴"| T3
  end

  C1 --> O34 --> T2
  C2 --> O12 --> T2
  C3 --> O34 --> T2
  C4 --> O34 --> T4
  C5 --> O12 --> T2
  C6 --> O56 --> T4
  C7 --> O56 --> T3
  C7 --> O56 --> T7
```

---

## 3. 퍼스트파티 3대 CLI 실물 딥다이브 해부 (`claude` · `agy` · `codex`)

추측이 아니라 본 머신에 실제 설치된 3대 퍼스트파티 CLI(`claude 2.1.348`, `agy 1.6.1`, `codex-cli 0.172.0`)의 바이너리 플래그, 내장 공식 문서, 로컬 설정 스키마를 직접 실측해 대조했다.

| 비교 축 | Claude Code CLI (`2.1.348`, 72 플래그) | Antigravity CLI (`agy 1.6.1`, 28 플래그) | OpenAI Codex CLI (`0.172.0`, 25 플래그 + 167 피처) |
|---|---|---|---|
| **C1 프리픽스·캐시 제어** | `--system-prompt-snapshot on/off`, `--exclude-dynamic-system-prompt-sections`, `--effort` | Plan/Execute 이원 모델 교대 프로토콜, `--effort`, 내장 규칙 예산 면제 | `config.toml` `-c` 점표기 오버라이드, `model_reasoning_effort`, 62개 stable / 105개 실험 피처 플래그 |
| **C2 규칙 탐색 및 예산** | `--setting-sources user,project,local`, `~/.claude/CLAUDE.md` -> 워크스페이스 `CLAUDE.md` | 5단계 우선순위(Workspace > Workspace JSON > `~/.gemini/config` > Builtin > Global JSON), **파일당 24,000B 상한 + 상시 규칙 20,000토큰 초과 시 포인터 강등(`O3`)** | `~/.codex/AGENTS.md` -> 레포 `AGENTS.md`, `--strict-config` |
| **C3 점진 능력·플러그인** | `enabledPlugins`, `skillOverrides`, `--plugin-dir`, `--plugin-url`, `claude plugin details` 토큰 예측, `claude plugin eval` | `skills.json`/`plugins.json` (`inherits`, `include_only`, `exclude`), Progressive Disclosure(이름·요약만 상주) | `[marketplaces.*]`, `[plugins.*]` 번들, `codex plugin` |
| **C4 도구·MCP 표면** | `.mcp.json`, `claude mcp add-from-claude-desktop`, `--strict-mcp-config`, `--allowedTools`/`--disallowedTools` | `mcp_config.json`, **Eager vs Lazy 스키마 파일 분리(`call_mcp_tool`)**, `--ide-mcp-port` | `[mcp_servers.*]` (`config.toml`), `browser_use_full_cdp_access`, `computer_use`, `code_mode_host` |
| **C5 상태·기억 원장** | `~/.claude/history.jsonl`, `projects/`, `sessions/`, `--autocompact`, `--fork-session`, `--no-session-persistence` | `brain/<conv-id>/`, `conversation_summaries.db`, `transcript.jsonl`, `agy conversations compact` | `.codex-global-state.sqlite`, `logs_2.sqlite`(68MB), `memories_1.sqlite`, `goals_1.sqlite`, `async_compaction` |
| **C6 절단·격리 플래그** | **`--bare`**(훅·LSP·자동메모리·CLAUDE.md 전부 절단), **`--safe-mode`**(관리 정책만 유지), **`--restricted`**(셸·웹 제거), `--worktree` | `--sandbox`, `--no-server`, `agy acp --process-per-session`, `--disable-slash-commands` | `codex sandbox`, `-c sandbox_permissions=...`, `codex exec`, `--disable <FEATURE>` |
| **C7 훅 이벤트 (개수)** | **10종**: `SessionStart`, `UserPromptSubmit`, `PreToolUse`, `PermissionRequest`, `PostToolUse`, `Notification`, `SubagentStop`, `Stop`, `StopFailure`, `SessionEnd` | **6종**: `SessionStart`, **`PreInvocation`**, `PreToolUse`(`CORTEX_STEP_TYPE` 정규식 매처), `PostToolUse`, **`PostInvocation`**, `Stop` | **4종**: `SessionStart`, `UserPromptSubmit`, `PostToolUse`, `Stop` |

---

## 4. 8대 실행 그릇 매트릭스 및 기존 아키텍처(`Harnel` · `foundry-doctor`)와의 정합

### 4.1 8대 실행 그릇별 코퍼스 통제권 지문

| 실행 그릇 | 위상 | C1 벤더코어 | C2 지시규칙 | C3 스킬·플러그인 | C4 도구·MCP | C5 기억·상태 | C6 권한외피 | C7 훅·루프 |
|---|---|---|---|---|---|---|---|---|
| ChatGPT App / Web | `V1` | Locked | Semi-Open | Locked | Semi-Open | Locked | Locked | Locked |
| Claude Desktop / Cowork | `V1` | Locked | Semi-Open | Progressive | Sovereign | Semi-Open | Semi-Open | Locked |
| Antigravity App (IDE) | `V2` | Locked | Sovereign | Progressive | Progressive | Sovereign | Sovereign | Sovereign |
| Claude Code CLI (`2.1`) | `V3` | Semi-Open | Sovereign | Progressive | Sovereign | Sovereign | Sovereign | Sovereign |
| Antigravity CLI (`1.6`) | `V3` | Semi-Open | Sovereign | Progressive | Progressive | Sovereign | Sovereign | Sovereign |
| OpenAI Codex CLI (`0.172`) | `V3` | Semi-Open | Sovereign | Progressive | Sovereign | Sovereign | Sovereign | Semi-Open |
| `herdr` / `tmux` Substrate | `V4` | Amputated | Amputated | Amputated | Substrate | Substrate | Substrate | Substrate |
| Spawned Subagent (`--bare`) | `V5` | Semi-Open | Amputated | Amputated | Semi-Open | Amputated | Sovereign | Amputated |

### 4.2 기존 `Harnel` 7계층 및 `foundry-doctor` 5축과의 통합 지도

```mermaid
flowchart TB
  subgraph Harnel["Harnel (사내 배치 7계층 — 거시 인프라)"]
    H1["1. 사용자 접점 (V1/V2/V3)"]
    H2["2. 중앙 게이트웨이 / 3. 모델 게이트웨이"]
    H3["4. 관측 / 5. 감독 프로세스 (V4 기판)"]
    H4["6. 에이전트 호스트 (V5 격리 실행)"]
    H5["7. 지식 위키 (C2/C5 정본)"]
  end

  subgraph HSO["HSO v1.0 (하네스 표준 온톨로지 — 미시 코퍼스·제어)"]
    S1["V1-V5 실행 그릇 좌표계"]
    S2["C1-C7 고정 코퍼스·제어 축"]
    S3["O1-O6 결합·절단 연산자"]
  end

  subgraph FD["foundry-doctor (제작·5축 진단 — 품질 게이트)"]
    F1["agent-foundry: 역할 분해 · 배타적 소유 경로(C6) · 교차 크리틱(C7)"]
    F2["agent-doctor: 5축 채점 · 실사용 성숙도(C5) · 수리 처방"]
  end

  H1 -.-> S1
  H3 -.-> S1
  H4 -.-> S3
  H5 -.-> S2
  S2 --> F1
  S3 --> F2
```

이 3층 정렬이 완성됨으로써 **"시스템 엔진(Harnel 배치 + HSO v2.1 코퍼스 표준 + foundry-doctor 게이트)"**과 **"아이템 엔진(실제 도메인 제품·리서치·비즈니스 가설)"**의 경계가 완전히 투명해진다.

---

## 5. Stage 2 동적 실측 계층 (`hso-v2.1`: App-vs-CLI 물리 해부 및 `S1`-`S4` 원장 실증)

1단계 정적 선언 목록(`S1 Declared`)과 추정치에서 벗어나, `hso-v2.1` 스캐너(`harness_xray.py`)는 다음 두 가지 결정론적 실측 레이어를 외부 의존성과 모델 호출 없이 로컬에서 직접 수집한다.

1. **macOS 앱 번들 대 호스트 CLI 물리 해부 (`app_vs_cli`)**: `plistlib`로 `Claude.app`, `ChatGPT.app`, `Antigravity.app` 번들과 내부 리소스를 직접 판독해, Claude 앱의 3대 하위 그릇(`Chat` · `Cowork claude-code-vm` · `Desktop Code Tab`)과 ChatGPT 앱(`com.openai.codex`) 내부 번들 `codex-cli`·`cua_node`·`codex-browser-app`를 호스트 CLI 버전과 대조해 실제 **바이너리 드리프트(`binary_drift`)**를 판정한다.
2. **3대 런타임 `S3`/`S4` 실측 원장 채굴 (`empirical_s3_s4` & `epistemic_funnel`)**: Claude `lens` JSONL 트레이스(첫 턴 토큰 중앙값/p90, 캐시 적중률, TTFT, 섹션별 `attachment` 문자 수) 및 프로젝트 세션 `tool_use` 호출, Codex `state_5.sqlite` 읽기 전용 스레드·샌드박스 정책·`thread_spawn_edges` 및 롤아웃 `model_context_window`(2% 스킬 예산), Antigravity `transcript.jsonl`의 Plan/Execute 스텝과 `SKILL.md`·`call_mcp_tool`·`invoke_subagent` 호출을 통합해 `S1 Declared -> S2 Applied -> S3 Exposed -> S4 Used` 전환 퍼널과 크로스런타임 Harnist 감량 판정(`common` / `narrow` / `unused_observed`)을 산출한다. 모든 아티팩트에는 `evidence_tier`(`empirical_observed` / `static_derived` / `heuristic_fallback`)를 정직하게 표기한다.

---

## 6. Stage 3 교차 런타임 제어판 및 6대 물리 무결성 회로 (`hso-v3.0` · `hso-v3.1`)

단일 런타임 로그만으로 감량을 수행하면 다른 런타임에서 매일 쓰는 공유 스킬을 오판 삭제하는 아군 오폭이 발생한다. Stage 3 제어판(`harness_control.py`)은 Claude·Codex·Antigravity 3대 런타임의 `S4` 합집합을 보호(`cross_runtime_protected`)한 뒤 비파괴 감량 패치(`skillOverrides`, `skills.json exclude`)와 SHA-256 롤백 매니페스트, `V5` 역할별 서브에이전트 인자(`compile-roles`)를 생성한다.

`hso-v3.1`에서 추가된 6대 물리 무결성 회로(`probe_personal_integrity`)는 (1) 훅·허브 실행 타겟(`hooks_and_hub`), (2) 플러그인·마켓플레이스 정합성(`plugins_and_marketplaces`), (3) 개인·회사 LLM Wiki 회로(`wiki_circuit`), (4) MCP 바이너리·스크립트 경로(`mcp_binaries`), (5) `harnist` 공유 레지스트리·레포 플릿(`harnist_fleet`), (6) `launchd` 스케줄·상시 데몬(`launchd_daemons`)의 물리적 실존과 실행 가능성을 매 스캔마다 결정론적으로 검증한다.

---

## 7. HSO v3.2 다축 플릿 관측 텐서 및 0-토큰 상시 부패 경보 (`harness_fleet.py` · `harness_guard.py`)

단일 워크스페이스 시야를 넘어 전체 로컬 저장소 플릿과 멀티스테이지 운영 파이프라인의 건강·부패를 한눈에 추적하기 위해 `hso-v3.2`는 다음 5개 직교 관측 축을 도입한다.

1. **5개 공간(`Space`) × 7대 축(`C1`-`C7`) 35셀 매트릭스**: 전역 홈(`S_GLOBAL`), 하네스 시스템 엔진(`S_SUITE`), 회사·엔터프라이즈(`S_ENTERPRISE`), 프로덕트·수익 서비스(`S_PRODUCT`), 리서치·미디어·실험실(`S_RESEARCH_LAB`)의 각 저장소와 6대 운영 파이프라인을 점검한다. 저장소 건강도는 구성된 축의 점수만으로 `0.65 * 평균 + 0.35 * 최저` 공식을 적용하며, 미구성 축은 `null`(`N/A 미구성`)로 분리해 빈 축이 평균 건강도를 부풀리지 않도록 차단한다. 전역 홈에도 로컬과 동일한 지시·권한·에이전트 부패 잣대를 적용한다.
2. **전역(`~/`) 대 프로젝트 로컬(`R/`) 계층 분리 및 `O1` 로컬 섀도 부패 검출**: 모든 저장소에 대해 전역 상속 부담과 프로젝트 로컬 자체 선언·부패를 분리 측정하고, 로컬 `.claude/skills/`에 방치된 낡은 사본이 전역 정본(`~/.agents/skills/`)을 `O1` 덮어쓰기로 오염시키는 섀도 부패를 SHA-256 해시 대조로 적발한다.
3. **3대 런타임 × 7종 스폰 토폴로지(`main_cli`, `fork_session`, `subagent_default`, `subagent_roled`, `teammate_worktree`, `headless_exec`, `bare_amputated`)**: Claude·Codex·AGY 각 런타임별로 단일 세션 기준 생존 토큰·절단율·부패 승계·모드 건강도를 산출한다. Claude 메인(`50,237` 토큰), 기본 서브에이전트(`33,937` 토큰, `-32.4%`), 비대화형 파이프(`26,036` 토큰, `-48.2%`)는 디스크 JSONL 첫 턴 `usage` 실측 중앙값(`empirical_median`)으로 산출하고 나머지는 모델 추정(`model_estimate`)으로 구분 표기한다.
4. **4태(`S1`-`S4`) 다축 히트맵**: 전체·전역·로컬 스코프 전환을 지원하는 `4태 × C1-C7` 히트맵, `4태 × 5공간` 전환율, 저장소별 드릴다운을 제공하며 `S1 >= S2 >= S3 >= S4` 단조 불변식을 강제한다. 깨진 훅이나 비활성 훅, 교차 런타임 미실행 자산은 `S4`로 과대 계상하지 않는다.
5. **0-토큰 상시 부패 경보(`harness_guard.py`)**: Claude Code·Antigravity `SessionStart` 훅에서는 O(1) 캐시(`~/.agents/.state/hso-guard-state.json`)만 15ms 이내에 읽어 정상 상태일 때 0바이트(0토큰)를 출력하고, 실제 회귀(물리 무결성 `FAIL`, `O1` 섀도 부패, 파이프라인 중단, 우선 수리 활성 저장소)가 생겼을 때만 `[HSO v3.2 상시 부패 경보]`를 띄운다. 새벽 04:30 위키 드림 배치(`dream.py`) 1단계와 TTL 초과 백그라운드 갱신이 캐시를 자동 최신화한다.
