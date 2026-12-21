<p align="center">
  <img src="assets/banner.svg" alt="Harness Standard Ontology (HSO v2.0) — Dominic Harness Suite 통합 허브" width="100%" />
</p>

<p align="center">
  <a href="README.md">English</a> · <strong>한국어</strong> · <a href="README.ja.md">日本語</a> · <a href="README.zh-CN.md">简体中文</a>
</p>

<p align="center">
  <a href="https://dominic-dk.github.io/harness-ontology/">라이브 인터랙티브 아틀라스 (GitHub Pages)</a> ·
  <a href="ONTOLOGY.md">HSO v2.0 공식 명세</a> ·
  <a href="SUITE_ALIGNMENT.md">스위트 통합 &amp; 로제타 스톤</a> ·
  <a href="schema/hso-v2.schema.json">JSON Schema</a>
</p>

# Harness Standard Ontology (HSO v2.0)

**Harness Standard Ontology (HSO v2.0)**는 보이지 않고 모호하게 쓰이던 **"AI 에이전트 하네스(Harness)"** 개념을 추상화의 영역에서 끌어내려, 결정론적 직교 온톨로지와 로컬 실측 엑스레이(X-Ray) 스캐너로 표준화한 프로젝트입니다.

같은 모델이라도 소비자 데스크톱 앱(ChatGPT / Claude Desktop), 에이전틱 IDE(Antigravity / Cursor), 퍼스트파티 주권형 CLI(`claude`, `agy`, `codex`), 멀티플렉서·감독 기판(`herdr`, `tmux`, Harnel L5), 파생 단명 서브에이전트 중 어떤 그릇 안에서 실행되느냐에 따라 영향을 미치는 코퍼스와 제어 경계가 완전히 달라집니다. HSO v2.0은 이 모든 요소를 하나의 좌표계로 고정합니다.

- **5대 실행 그릇 (`V1`-`V5`)**: 소비자 GUI 앱, 에이전틱 IDE·하이브리드 호스트, 퍼스트파티 주권형 CLI, 멀티플렉서·감독 기판, 파생·격리 단명 서브에이전트.
- **7대 고정 코퍼스·제어 축 (`C1`-`C7`)**: 헌법·벤더 기저 코퍼스, 계층형 지시 코퍼스, 점진 노출 능력 코퍼스, 도구·외부 감각 표면, 기억·상태·아티팩트 원장, 실행 경계·권한 외피, 생명주기 훅·멀티모델 루프 제어.
- **4단계 실재성 상태 (`S1`-`S4`)**: `Declared`(선언됨) -> `Applied`(적용됨) -> `Exposed`(노출됨) -> `Used`(사용됨).
- **4대 스폰 전달 규칙 (`P1`-`P4`)**: `Carry`(승계), `Reload`(재독), `Cond`(조건부), `Cut`(절단) — `harness-map` `SPAWN_RULES`와 1:1 정렬.
- **7대 결합·변이 연산자 (`O1`-`O7`)**: 덮어쓰기, 계층 이어붙이기, 거부 우선 합치기, 훅 전부 실행, 예산 강등·지연 로딩, 프리픽스 박제, 환경 세척·스폰 절단.

## Dominic Harness Suite — 5단계 통합 수직 파이프라인

HSO v2.0은 5개의 하네스 프로젝트를 하나의 닫힌 메타 엔지니어링 파이프라인으로 묶는 **Stage 0 표준 어휘·엑스레이 허브**입니다.

| 단계 | 저장소 | 파이프라인 역할 | 담당 HSO 좌표 |
| --- | --- | --- | --- |
| **Stage 0** | **[harness-ontology](https://github.com/Dominic-DK/harness-ontology)** *(현재 저장소)* | 공통 표준 어휘, JSON Schema/JSON-LD, 로컬 엑스레이 스캐너, 오프라인 인터랙티브 아틀라스 | `V1`-`V5`, `C1`-`C7`, `S1`-`S3`, `O1`-`O7` |
| **Stage 1** | **[harness-map](https://github.com/Dominic-DK/harness-map)** | 시작 폴더(`--cwd`)·스폰 전달 지도, 멀티런타임 드리프트 진단, 6분야 성숙도 자가진단 | `V3`, `V5`, `S1`-`S3`, `P1`-`P4`, `O1`-`O4` |
| **Stage 2** | **[harnist](https://github.com/Dominic-DK/harnist)** | 실사용 로그 기반 스킬 감량(`Unused`/`Narrow`/`Common`), `base`/`domain`/`project` 모듈, `harnist-stub`·`roles:` 슬리밍 | `V3`, `V5`, `C2`-`C4`, `S3`-`S4`, `O5`, `O7` |
| **Stage 3** | **[harnel](https://github.com/Dominic-DK/harnel)** | 사내 멀티머신 7계층 아키텍처 (사용자 접점, 게이트웨이, 관측, 감독 프로세스, 격리 호스트, 지식 위키) | `V1`-`V5`, `C5`-`C7`, `S4` |
| **Stage 4** | **[foundry-doctor](https://github.com/Dominic-DK/foundry-doctor)** | 멀티모델 에이전트 팀 주조(`--owned-path` + 교차 패밀리 비평) 및 결정론 5축(설계 80 + 성숙도 20) 감리·수리 | `V3`-`V5`, `C6`-`C7`, `S1`-`S4`, `O7` |

## 구성 요소

- `ONTOLOGY.md`: HSO v2.0 공식 명세서 및 3대 퍼스트파티 CLI(`claude`, `agy`, `codex`) 실물 딥다이브.
- `SUITE_ALIGNMENT.md`: 5단계 통합 수직 파이프라인과 프로젝트별 코드 심볼 1:1 로제타 스톤.
- `schema/hso-v2.schema.json` & `schema/hso-v2.context.jsonld`: 기계 가독형 JSON Schema 및 JSON-LD 컨텍스트.
- `harness_xray.py`: 외부 의존성 없는 Python 3.9+ Stage 2 동적 실측 스캐너 (`hso-v2.1`). macOS 앱 번들 대 호스트 CLI 바이너리 드리프트 해부(`Claude.app` 3분할·`ChatGPT.app` 내장 `codex-cli`·`Antigravity.app`), 3대 런타임 `S1`-`S4` 실측 채굴(`lens` JSONL, Codex `state_5.sqlite` 및 `thread_spawn_edges`, Antigravity 트랜스크립트), 크로스런타임 Harnist 감량 판정, Zero-Secret 불변식, 공개 발행용 `--nda-safe` 익명화를 지원합니다.
- `docs/index.html`: 외부 CDN 없이 로컬 및 GitHub Pages에서 즉시 동작하는 4개 국어(`KO · EN · JA · ZH`) 6대 뷰 인터랙티브 아틀라스.
- `tests/test_harness_xray.py`: 온톨로지 완전성, 드리프트 0건 불변식, NDA 익명화, Zero-Secret, 인라인 JS 문법(`node --check`) 자동 검증 단위 테스트.

## 빠른 실행

```bash
# 공개 발행용 NDA-safe 스캔 (사내/개인 스킬·로컬 MCP·로컬 경로 자동 익명화)
python3 harness_xray.py \
  --workspace /path/to/your/workspace \
  --nda-safe \
  --json-out docs/live-scan.json \
  --inject-html docs/index.html

# 본인 로컬 전용 비익명화 스캔 (_workspace/ 는 gitignore 처리됨)
cp docs/index.html _workspace/local-atlas.html
python3 harness_xray.py \
  --workspace /path/to/your/workspace \
  --json-out _workspace/local-scan.json \
  --inject-html _workspace/local-atlas.html

# 계약 단위 테스트 실행
python3 -m unittest discover -s tests -v
```

## 라이선스

MIT License — 자세한 내용은 `LICENSE` 참고.
