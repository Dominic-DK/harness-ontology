<p align="center">
  <img src="assets/banner.svg" alt="Harness Standard Ontology (HSO v3.2) — 당신은 모델이 아니라 보이지 않는 하네스와 대화하고 있습니다" width="100%" />
</p>

<p align="center">
  <a href="README.md">English</a> · <strong>한국어</strong> · <a href="README.ja.md">日本語</a> · <a href="README.zh-CN.md">简体中文</a>
</p>

<p align="center">
  <a href="https://dominic-dk.github.io/harness-ontology/"><strong>라이브 인터랙티브 아틀라스 열기 (GitHub Pages)</strong></a> ·
  <a href="ONTOLOGY.md">HSO 공식 명세</a> ·
  <a href="SUITE_ALIGNMENT.md">5대 프로젝트 로제타 스톤</a> ·
  <a href="schema/hso-v2.schema.json">JSON Schema</a>
</p>

# Harness Standard Ontology (HSO v3.2)

**모델이 갑자기 멍청해진 게 아닙니다. 당신은 모델이 아니라 보이지 않는 '하네스(Harness)'와 대화하고 있습니다.**

Claude, ChatGPT/Codex, Cursor, Antigravity를 매일 쓰는 실무자라면 누구나 똑같은 벽에 부딪힙니다. **똑같은 모델**인데 터미널 CLI에서는 시니어 아키텍트처럼 완벽하게 규칙을 지키고, 데스크톱 앱에서는 딴소리를 하며, 서브에이전트로 띄우는 순간 갑자기 멍청해집니다.

그런데 시중의 수많은 에이전트 오케스트레이션 오픈소스는 이 근본 원인을 외면한 채, 에이전트가 마크다운과 코드를 더 많이 쏟아내게 만드는 시끄러운 래퍼 루프만 한 겹 더 얹고 있습니다. 정작 **지금 이 턴에 모델 컨텍스트 창에 실제로 무엇이 몇 토큰 들어갔는지, 앱과 터미널 중 어떤 바이너리와 가상머신이 실행됐는지, 내가 깔아 둔 규칙·스킬·MCP 중 절반 이상이 예산에 잘리거나 썩고 있지는 않은지**는 아무도 측정하지 못했습니다.

**`harness-ontology` (HSO v3.2)**는 추상적 유행어에 머물던 *"하네스"*를 측정 가능하고 제어 가능한 공학적 물리학으로 끌어내린 프로젝트입니다. **외부 패키지 설치 제로, LLM API 호출 제로, 약 2.5초의 로컬 스캔**으로 **Claude · Codex · Antigravity** 3대 런타임, macOS 데스크톱 앱 번들, 전체 로컬 저장소 플릿과 6대 운영 파이프라인을 동시에 해부하고, 선언(`S1`)부터 실사용(`S4`)까지 증명한 뒤, 교차 런타임 감량 패치·`V5` 역할 컴파일러·0-토큰 상시 부패 경보(`harness_guard.py`)까지 닫힌 제어 루프로 연결합니다.

---

## 실제 맥북 1대를 2.3초 엑스레이 찍자마자 드러난 4가지 불편한 진실

아래 숫자는 가짜 시뮬레이션이 아니라 실제 로컬 원장(Claude `lens` 1,550건, Claude 프로젝트 세션 218건, Codex `state_5.sqlite` 2,441개 스레드 및 256개 스폰 엣지, Antigravity 트랜스크립트 716건, macOS `.app` 번들 실물)에서 직접 실측한 값입니다.

| 사람들이 모델 탓으로 돌리는 현상 | HSO v3.0이 밝혀낸 물리적 원인 | 실제 맥북 1대 실측 결과 | HSO v3.0의 해결 방식 |
| --- | --- | --- | --- |
| *"서브에이전트로 띄우기만 하면 왜 엉뚱한 스킬을 고르지?"* | **보이지 않는 첫 턴 세금**이 200k 서브에이전트의 8,000자 스킬 목록 예산을 초과해 설명을 조용히 잘라 버립니다. | 첫 턴 중앙값 **48,947토큰** (`p90: 53,959`) · `skill_listing` **16,581자** · `instructions` **10,492자** · `mcp_instructions_delta` **7,836자** | `lens` 첫 턴 해부로 원인을 시각화하고 `V5` `--bare` / 역할 컴파일러로 인라인 토큰 80% 이상 절단 |
| *"같은 계정인데 왜 앱이랑 터미널 결과가 다르지?"* | **몰래 갈라진 바이너리와 숨은 VM.** 앱 번들이 터미널 CLI와 버전이 다른 별도 CLI·가상머신을 자체 내장합니다. | `Claude.app` 내부 3중 그릇(채팅 · `claude-code-vm` Cowork · 내장 Code 탭 `2.1.353`) vs 호스트 `2.1.348` 드리프트; `ChatGPT.app`(`com.openai.codex`) 내장 알파 `codex-cli 0.171.0-alpha.13.2` vs 호스트 `0.172.0` 드리프트 | `plistlib` + 번들 해부로 앱-CLI 바이너리 드리프트와 `V1`/`V2`/`V3` 격리 경계를 즉시 적발 |
| *"스킬 80개, MCP 12개 깔아 뒀는데 왜 효과가 없지?"* | **디스크 선언(`S1`) != 실사용(`S4`).** 절반 이상이 예산 강등, 경로 불일치, 죽은 스텁으로 에러 한 줄 없이 잠자고 있습니다. | **132개 선언 -> 82개 노출 -> 58개 실사용 (43.9%)** · 과거 삭제 경로를 가리키던 **깨진 `harnist-stub` 8건** 적발 | `S1 -> S2 -> S3 -> S4` 실측 퍼널과 SHA-256 스킬 드리프트·깨진 스텁 자동 탐지 |
| *"안 쓰는 스킬 정리했다가 다른 툴 워크플로우가 깨졌어!"* | **단일 런타임 청소의 아군 오폭.** Claude 로그만 보고 0회 스킬을 지우면 Codex·Antigravity에서 매일 쓰는 공유 스킬이 날아갑니다. | Claude 호출 0회지만 Codex·Antigravity에서 실사용 중인 **핵심 스킬 21개 구출** · 기존 감사기가 놓치던 Codex 256 / AGY 186 스폰 복구 | **Stage 3 교차 런타임 제어판(`harness_control.py` + `harnist hso` + `foundry-doctor --hso`)**으로 3런타임 합집합 보호 및 SHA-256 롤백 패치 제공 |

---

## 30초 만에 내 머신 엑스레이 찍기

### 방법 A — 내 코딩 에이전트(Claude Code · Codex · Antigravity)에 그대로 복붙하기

```text
https://github.com/Dominic-DK/harness-ontology 의 README를 읽고 로컬에 클론한 뒤,
내 홈 설정 파일은 건드리지 말고 현재 워크스페이스 기준으로 harness_xray.py와
harness_control.py plan-diet를 실행해 로컬 아틀라스 HTML을 열어 줘.
끝나면 내 머신의 하네스 상태와 가장 큰 병목을 쉬운 문장 5개로 요약해 줘.
```

### 방법 B — 터미널에서 직접 실행 (Python 3.9+ 표준 라이브러리 전용, `pip install` 불필요)

```bash
git clone https://github.com/Dominic-DK/harness-ontology.git
cd harness-ontology

# 1. 공개 공유용 NDA-safe 스캔 (사내/개인 스킬·로컬 MCP·로컬 경로 자동 익명화)
python3 harness_xray.py \
  --workspace /path/to/your/workspace \
  --nda-safe \
  --json-out docs/live-scan.json \
  --inject-html docs/index.html

# 2. 본인 로컬 전용 비익명화 스캔 (_workspace/ 는 gitignore 처리됨)
mkdir -p _workspace && cp docs/index.html _workspace/local-atlas.html
python3 harness_xray.py \
  --workspace /path/to/your/workspace \
  --json-out _workspace/local-scan.json \
  --inject-html _workspace/local-atlas.html
open _workspace/local-atlas.html

# 3. Stage 3 교차 런타임 제어판 (기본값은 dry-run — --apply 없이는 절대 홈 설정을 수정하지 않음)
python3 harness_control.py plan-diet --from-hso _workspace/local-scan.json
python3 harness_control.py compile-roles --from-hso _workspace/local-scan.json

# 4. HSO v3.2 다축 플릿 관측소(5공간 × 7축 × 4태 × 7스폰) 및 0-토큰 상시 부패 경보기
python3 harness_fleet.py --verify-cli
python3 harness_guard.py refresh
python3 harness_guard.py hook-context   # 정상이면 0바이트 출력, 부패 감지 시에만 경보 출력

# 5. 오프라인 계약 테스트 16건 실행 (임시 홈 격리 적용 + SHA-256 롤백 + 경보기 검증 포함)
python3 -m unittest discover -s tests -v
```

---

## HSO v3.2 다축 플릿 관측소 & 0-토큰 상시 부패 경보

`harness_fleet.py`와 아틀라스 7번 탭은 단일 워크스페이스 진단을 넘어 로컬 저장소 전체(실측 88개 저장소 + 전역 홈)와 6대 운영 파이프라인을 **5개 공간 × 7대 축(`C1`-`C7`) × 전역/로컬 계층 × 3런타임 7종 스폰 토폴로지 × 4태(`S1`-`S4`)** 텐서로 실측합니다.

- **전역 vs 로컬 & `O1` 섀도 부패 감시**: 로컬 `.claude/skills/`의 낡은 복제본이 전역 정본(`~/.agents/skills/`)을 덮어쓰는 `O1` 섀도 부패를 SHA-256으로 검출하고, 미구성 축은 `N/A 미구성`으로 분리해 평균 건강도 부풀림을 차단합니다.
- **실측 기반 7종 스폰 토폴로지**: Claude 메인(`50,237` 토큰), 기본 서브에이전트(`33,937` 토큰, `-32.4%`), 비대화형 파이프(`26,036` 토큰, `-48.2%`)는 디스크 트랜스크립트 첫 턴 `usage` 중앙값으로 산출하고 나머지는 모델 추정으로 구분 표기합니다.
- **6대 물리 무결성 회로 & 0-토큰 상시 경보**: `harness_xray.py`의 6대 회로 점검(91/91 통과)과 `harness_guard.py`의 `SessionStart` 캐시 훅(정상 시 0바이트 출력, 15ms 미만) 및 새벽 04:30 위키 드림 배치 연동을 통해 새 `O1` 섀도 부패나 깨진 훅·MCP가 생기는 즉시 경보를 띄웁니다.

---

## 감이 아니라 공학으로: 장애 사례로 이해하는 HSO v3.0 좌표계

현장에서 *"분명히 규칙을 적어 뒀는데 왜 모델이 무시했지?"*라는 미스터리는 모두 아래 5개 직교 좌표 중 하나로 결정론적 설명이 가능합니다.

- **5대 실행 그릇 (`V1`-`V5`)**: 소비자 GUI 앱(`V1`), 에이전틱 IDE·하이브리드 호스트(`V2`), 퍼스트파티 주권형 CLI(`V3`), 멀티플렉서·감독 기판(`V4`), 파생 단명 서브에이전트(`V5`).
- **7대 고정 코퍼스·제어 축 (`C1`-`C7`)**: 벤더 기저 코어(`C1`), 계층형 지시 규칙(`C2`), 점진 노출 스킬(`C3`), 도구·MCP 감각 표면(`C4`), 기억·상태 원장(`C5`), 실행 경계·샌드박스(`C6`), 생명주기 훅·다중 모델 루프(`C7`).
- **4단계 실재성 상태 (`S1`-`S4`)**: `S1 Declared`(디스크 존재) -> `S2 Applied`(`--cwd`·신뢰 규칙 통과) -> `S3 Exposed`(토큰 예산 통과 후 프롬프트 진입) -> `S4 Used`(실제 세션 로그 호출 검증).
- **4대 스폰 전달 규칙 (`P1`-`P4`)**: `Carry`(`P1`), `Reload`(`P2`), `Cond`(`P3`), `Cut`(`P4`) — `harness-map` `SPAWN_RULES`와 1:1 정렬.
- **7대 결합·변이 연산자 (`O1`-`O7`)**: 규칙이 사라지거나 충돌하는 7가지 메커니즘 — 덮어쓰기(`O1`), 계층 이어붙이기(`O2`), 거부 우선 권한 합치기(`O3`), 훅 전부 실행(`O4`), 예산 초과 포인터 강등(`O5`), 첫 턴 프리픽스 캐시 박제(`O6`, 대화 도중 파일을 고쳐도 압축 전까지 반영 안 됨), 환경 세척·스폰 절단(`O7`, `--bare`/`--restricted`/`roles:`).

---

## Stage 3 닫힌 제어 루프: Dominic Harness Suite 5대 프로젝트 통합

이 스위트는 에이전트 인프라(**시스템 엔진**: 컨텍스트 조립·감량·격리·감리)와 실제 비즈니스·제품 구현(**아이템 엔진**)의 관심사를 깔끔하게 분리하고, 5개 저장소가 공용 HSO v3.0 JSON 데이터 평면을 주고받도록 연결합니다.

```mermaid
flowchart LR
  S0["Stage 0: harness-ontology (HSO v3.0)\nApp-vs-CLI 실물 해부 + S1-S4 채굴 + 제어판"] --> S1["Stage 1: harness-map\nCWD·스폰 전달 지도"]
  S0 --> S2["Stage 2: harnist (harnist hso)\n교차 런타임 보호 + 모듈 감량"]
  S0 --> S4["Stage 4: foundry-doctor (--hso)\n멀티모델 주조 + 5축 감리"]
  S2 --> S3["Stage 3: harnel\n사내 7계층 배치 아키텍처"]
  S4 -.->|"S4 성숙도·수리 피드백"| S0
```

| 단계 | 저장소 | 닫힌 파이프라인 역할 | 코드 레벨 HSO 연동 |
| --- | --- | --- | --- |
| **Stage 0** | **[harness-ontology](https://github.com/Dominic-DK/harness-ontology)** *(현재 저장소)* | 공통 표준 어휘, App-vs-CLI 해부, `S1`-`S4` 실측 스캐너, 6대 무결성 회로, 다축 플릿 관측소, 0-토큰 상시 경보기, 8대 뷰 아틀라스 | `harness_xray.py` · `harness_control.py` · `harness_fleet.py` · `harness_guard.py` |
| **Stage 1** | **[harness-map](https://github.com/Dominic-DK/harness-map)** | 시작 폴더(`--cwd`)·스폰 전달 지도(`P1`-`P4`), 멀티런타임 드리프트, 6분야 성숙도 자가진단 | `SPAWN_RULES` · `SCORECARD` |
| **Stage 2** | **[harnist](https://github.com/Dominic-DK/harnist)** | 실사용 기반 스킬 감량, `base`/`domain`/`project` 모듈, `harnist-stub`, 4벤더 자식 프로필 컴파일러 | `harnist hso --scan` · `demote --hso` 보호 가드 |
| **Stage 3** | **[harnel](https://github.com/Dominic-DK/harnel)** | 사내 멀티머신 7계층 배치 구조 (사용자 접점, 게이트웨이, 관측, 감독 프로세스, 격리 호스트, 지식 위키) | `L1`-`L7` -> `V1`-`V5`, `C5`-`C7` |
| **Stage 4** | **[foundry-doctor](https://github.com/Dominic-DK/foundry-doctor)** | 멀티모델 팀 주조(`--owned-path` + 교차 패밀리 비평) 및 결정론 5축(설계 80 + 성숙도 20) 감리·수리 | `foundry-doctor audit --hso` + Codex/AGY 스폰 채굴 |

## 라이선스

MIT License — 자세한 내용은 `LICENSE` 참고.
