# Dominic Harness Suite — 5대 프로젝트 통합 계층 및 공통 어휘 정렬서 (HSO v3.2)

- **기준 버전**: `hso-v3.2` (2026-12-21)
- **통합 대상 정본**:
  - Stage 0: `harness-ontology` (`HSO v3.2` 공통 어휘·좌표계·로컬 X-Ray·6대 무결성 회로·다축 플릿 관측소·0-토큰 상시 경보기)
  - Stage 1: `harness-map` (`v2.0`, `Dominic-DK/harness-map`) + `codex-harness-research`
  - Stage 2: `harnist` (`Dominic-DK/harnist`, `lens@harnist`, `runtime@harnist`)
  - Stage 3: `harnel` (`Dominic-DK/harnel`, 사내 7계층 배치 구조)
  - Stage 4: `foundry-doctor` (`Dominic-DK/foundry-doctor`, `agent-foundry` + `agent-doctor`)

---

## 1. 왜 다섯 프로젝트는 하나의 수직 제품군(Suite)인가

이 다섯 프로젝트는 퍼스트파티 코딩 에이전트(Claude Code, Antigravity `agy`, OpenAI Codex)를 덮어쓰는 거대 블랙박스 래퍼를 만들지 않고, **퍼스트파티 런타임 바깥에서 투명하게 계측·감량·배치·검진하는 단일 메타 엔지니어링 파이프라인**을 구성한다.

```mermaid
flowchart LR
  S0["Stage 0 · harness-ontology (HSO v3.2)\n공통 어휘 · X-Ray · 6회로 · 플릿 관측 · 0-토큰 경보"]
  S1["Stage 1 · harness-map + codex-research\n폴더·스폰별 조립도(S1-S3) · 드리프트 3분류"]
  S2["Stage 2 · harnist (+ lens · runtime)\n실사용(S4) 감량 · 모듈 조립 · roles 슬리밍"]
  S3["Stage 3 · harnel\n사내 7계층 배치 경계 (L1-L7)"]
  S4["Stage 4 · foundry-doctor\n배타적 소유 경로 주조 · 5축(80+20) 상시 감리"]

  S0 -->|"표준 좌표·스키마 공급"| S1
  S1 -->|"과밀·드리프트·스폰 병목 진단"| S2
  S2 -->|"슬리밍된 모듈·역할 패키지"| S3
  S3 -->|"멀티머신 실행·관측 경계"| S4
  S4 -.->|"성숙도(S4)·수리 처방 환류"| S0
```

---

## 2. HSO v2.0 통합 공리계 (기존 4개 도구의 핵심 개념 100% 승격)

1. **`S1`-`S4` 실재성·관측 4단계 (`Epistemic Lifecycle` — `codex-harness-research` 정본 승격)**:
   - **`S1 Declared` (선언됨)**: 디스크나 설정 파일(`CLAUDE.md`, `AGENTS.md`, `GEMINI.md`, `SKILL.md`, `mcp_config.json`)에 존재함. 파일 존재만으로 모델이 읽었다고 단정하지 않는다.
   - **`S2 Applied` (적용됨)**: 시작 폴더(`--cwd`), 우선순위(`O1`-`O3`), 스폰 전달 규칙(`P1`-`P4`)을 통과해 해당 세션 조립 계획에 포함됨.
   - **`S3 Exposed` (노출됨)**: 런타임 토큰 예산(AGY 상시 규칙 20,000토큰, Claude 200k 서브에이전트 약 8,000자 스킬 목록, Codex 컨텍스트 2% 스킬 예산)과 `name-only` 강등(`O5`)을 거쳐 모델 프롬프트에 실제로 실림.
   - **`S4 Used` (사용됨)**: `harnist` `lens` 또는 세션 트랜스크립트(`projects/*.jsonl`)에서 실제 호출·소비가 검증됨. `harnist`의 `Unused / Narrow / Common` 판정과 `foundry-doctor`의 실사용 성숙도 축(`maturity_usage`, 20점)이 모두 `S4`에 근거한다.

2. **`P1`-`P4` 스폰 전달 4태 (`Spawn Propagation` — `harness-map.py:SPAWN_RULES` 정본 승격)**:
   - **`P1 Carry` (`carry`)**: 부모 세션의 대화 기록·프롬프트·권한·훅을 그대로 승계(`main`, `fork`).
   - **`P2 Reload` (`reload`)**: 새 컨텍스트에서 시작하되 작업 디렉터리 기준 파일을 디스크에서 다시 읽음(`subagent`, `teammate`, `headless`).
   - **`P3 Conditional` (`cond`)**: 에이전트 역할(`Explore`/`Plan`), `omitClaudeMd: true`, 부모 권한 모드(`bypassPermissions`/`acceptEdits`/`auto`) 조건에 따라 선별 전달.
   - **`P4 Cut` (`cut`)**: 대화 기록·자동 기억·전역 훅·불필요 스킬을 의도적으로 절단(`--bare`, `harnist roles:`, `llm-assemble`).

3. **`O1`-`O7` 결합·변이 7연산자 (`harness-map` 5가지 겹침 방식 + CLI 제어 메커니즘 통합)**:
   - `O1 Override / Pick-One` (덮어쓰기·하나만 선택)
   - `O2 Cascade & Concat` (계층 이어 붙이기 + 실경로 중복 제거)
   - `O3 Merge Deny-Wins` (권한 합치기 — 거부 우선)
   - `O4 Run-All` (동일 이벤트 훅 스택 전부 실행)
   - `O5 Demote & Lazy-Load` (예산 초과 시 파일 포인터 강등, `skillOverrides: name-only`, `harnist` 비용 0 스텁, Lazy MCP)
   - `O6 Snapshot & Freeze` (첫 턴 시스템 프롬프트 박제, `--system-prompt-snapshot`)
   - `O7 Scrub & Amputate` (환경변수 세척 및 스폰 절단)

4. **멀티런타임 스킬 동기화·드리프트 3분류 (`harness-map` v2.0 정본 통합)**:
   - `linked_shared`: 심볼릭 링크로 단일 실경로 정본을 공유하는 안전한 중복.
   - `duplicated_identical`: 경로는 다르나 SHA-256 본문 해시가 동일한 물리 복제본(유지보수 부채).
   - `drifted_copies`: 이름은 같으나 SHA-256 해시가 서로 달라진 드리프트 사본(즉시 정리 대상).

---

## 3. 5대 프로젝트 로제타 스톤 (1:1 코드 심볼 · 어휘 매핑표)

| HSO v2.0 표준 좌표 | `harness-map` (+ `codex-research`) | `harnist` (+ `lens` · `runtime`) | `harnel` (7계층) | `foundry-doctor` (5축 80/20) |
|---|---|---|---|---|
| `V1`-`V3` (GUI / IDE / CLI) | 시작 폴더(`--cwd`) · `main` 세션 | 프로젝트·전역 스코프 | `L1` 사용자 접점 (`01-entry`) | 4런타임 폴리글랏 플러그인 호스트 |
| `V4` (멀티플렉서·감독 기판) | 실행 표면 · 데몬 | `runtime@harnist` 모드 | `L5` 감독 프로세스 (`05-supervisor`) | `LaunchAgents` 데몬 탐지·병합 |
| `V5` (파생 서브에이전트) | `subagent` / `teammate` / `headless` | `roles:` 역할별 슬리밍(`Explore` 등) | `L6` 에이전트 호스트 (`06-agent-host`) | 격리 워커 · 교차 패밀리 크리틱 |
| `C2` (계층형 지시 코퍼스) | `instruction` 분야 (`claude_md`, `rules`) | `base -> domain -> project` 모듈 | `L7` 지식 위키 (`07-knowledge`) | `harness_modularity` (설계 20점) |
| `C3` (점진 노출 능력) | `skills` / `plugins` · 드리프트 3분류 | 레지스트리 · 스텁 · `name-only` 감량 | 호스트 허용 워크플로우 | 재사용 스킬 스캐폴딩 (`How`) |
| `C4` (도구·MCP 표면) | `tools` 분야 (`mcp`, `tools_restricted`) | 모듈별 MCP 연결 · 전역 분리 | `L2`/`L3` 게이트웨이 도구 경계 | `contract_determinism` (설계 20점) |
| `C5` (기억·상태·원장) | `memory` 분야 (`auto_memory`, `history`) | `projects/*.jsonl` 실사용 집계 | `L7` 지식 위키 + `L4` 관측 로그 | `maturity_usage` (성숙도 20점) |
| `C6` (실행 경계·권한 외피) | `pre` 분야 (`perm_mode`, `deny_total`) | `hash` 장부 수동 수정 보호 | `L6` 컨테이너 격리·쓰기 전 중단 | `control_safety` (설계 20점) · `--owned-path` |
| `C7` (생명주기 훅·루프) | `post`/`delegation` (`PRE`/`POST`/`CONTEXT` 훅) | `SessionStart` 훅 · `lens` 트레이스 | `L4` 관측 + `L2` 승인 수집 | `observability_recovery` (설계 20점) · 교차 비평 |
| `S1 -> S2 -> S3 -> S4` | 정적 조립(`S1`-`S2`) + 프로브(`S3`) | 8천자 예산(`S3`) -> `Unused/Common`(`S4`) | `L2` 원장(`S2`) -> `L4` 관측(`S4`) | 설계 80점(`S1`-`S2`) + 성숙도 20점(`S4`) |
| `P1`-`P4` (전달 4태) | `SPAWN_RULES` (`carry`/`reload`/`cond`/`cut`) | `roles:` 서브에이전트 절단(`P4`) | `L5 -> L6` 작업 전달 경계 | 격리 워크트리 + 6필드 패킷 |
| `O1`-`O7` (결합 7연산자) | 5가지 겹침 규칙 (덮어쓰기·거부우선 등) | `deep_merge` · `name-only`(`O5`) · 스텁 | 계층별 책임·책임 밖 분리 | 불변식 사전 검문 · 서킷 브레이커 |

---

## 4. HSO v3.1-v3.2 스위트 상시 무결성 · 다축 플릿 텐서 · 0-토큰 경보 통합

HSO v3.2에서는 5대 프로젝트와 개인 지식 원장(`learn_llm_wiki`)이 단발성 분석을 넘어 다음 닫힌 운영 루프로 맞물린다.

1. **6대 물리 무결성 회로 (`harness_xray.py:probe_personal_integrity`)**: 훅·허브 실행 타겟, 플러그인·마켓플레이스, 개인·회사 위키 회로, MCP 바이너리·인자 경로, `harnist` 공유 레지스트리·레포 플릿, `launchd` 데몬을 매 스캔마다 결정론적으로 검증한다.
2. **5공간 × 7축 × 4태 × 7스폰 다축 플릿 관측소 (`harness_fleet.py`)**: 로컬 저장소 전체와 6대 운영 파이프라인을 5개 공간(`S_GLOBAL`, `S_SUITE`, `S_ENTERPRISE`, `S_PRODUCT`, `S_RESEARCH_LAB`)과 7대 축(`C1`-`C7`)으로 집계한다. 미구성 축은 `N/A`로 분리하고, 전역(`~/`)과 프로젝트 로컬(`R/`)의 `O1` 섀도 부패를 분리 검출하며, Claude 메인(`50,237` tok)·기본 서브에이전트(`33,937` tok, `-32.4%`)·비대화형 파이프(`26,036` tok, `-48.2%`)는 디스크 첫 턴 실측 중앙값으로 보고한다.
3. **선언형 플릿 잠금 & 스폰 마이너 정합 (`harnist` · `foundry-doctor`)**: `harnist`는 `CLAUDE.local.md` 블록과 프로젝트 모듈(`project/*`)을 포함해 전 관리 저장소를 `clean` 상태로 잠그고, `foundry-doctor`는 OpenCodex 프록시 쉼을 인프라로 분리하며 스케줄 데몬 상한 규칙을 인식해 오탐을 제거한다.
4. **0-토큰 상시 부패 경보 (`harness_guard.py`)**: Claude Code(`~/.claude/settings.json`)와 Antigravity(`agy_hub.py`)의 `SessionStart` 훅에서 O(1) 캐시(`~/.agents/.state/hso-guard-state.json`)만 15ms 이내에 읽어 정상이면 0바이트를 출력하고, 실제 회귀가 발생할 때만 경보를 주입한다. 새벽 04:30 `learn_llm_wiki/tools/dream.py` 1단계 새로 고침과 백그라운드 TTL 갱신이 캐시를 유지한다.
