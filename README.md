# Harness Standard Ontology (HSO v2.0) — Dominic Harness Suite Unified Hub

보이지 않고 잡히지 않던 **"AI 에이전트 하네스(Harness)"** 개념을 **5대 실행 그릇(`V1`-`V5`) × 7대 고정 코퍼스·제어 축(`C1`-`C7`) × 4단계 실재성 상태(`S1`-`S4`) × 4대 스폰 전달 규칙(`P1`-`P4`) × 7대 결합·변이 연산자(`O1`-`O7`)**의 직교 온톨로지로 표준화하고, 기존 하네스 제품군(`harness-map`, `codex-harness-research`, `harnist`, `harnel`, `foundry-doctor`)의 모든 용어와 스키마를 하나의 통합 계층과 오프라인 인터랙티브 아틀라스로 정렬한 프로젝트입니다.

## 구성 요소

- `SUITE_ALIGNMENT.md`: 5대 프로젝트(`harness-ontology` -> `harness-map` -> `harnist` -> `harnel` -> `foundry-doctor`) 통합 수직 파이프라인 및 1:1 코드 심볼 로제타 스톤
- `ONTOLOGY.md`: HSO v2.0 공식 표준 명세서 및 Claude Code CLI(`2.1.348`) · AGY CLI(`1.6.1`) · Codex CLI(`0.172.0`) 1차 실물 딥다이브 해부
- `schema/hso-v2.schema.json` & `schema/hso-v2.context.jsonld`: 기계 가독형 JSON Schema 및 JSON-LD 컨텍스트
- `harness_xray.py`: 외부 의존성 없는 Python 3.9+ 로컬 실측 스캐너 (Zero-Secret, 6개 스위트 저장소 실시간 프로브, SHA-256 기반 멀티런타임 스킬 드리프트 3분류 `linked_shared`/`duplicated_identical`/`drifted_copies`)
- `docs/index.html`: 외부 CDN 없이 로컬에서 즉시 열어 탐색할 수 있는 5대 뷰 오프라인 인터랙티브 아틀라스
- `tests/test_harness_xray.py`: HSO v2.0 온톨로지 완전성, 스위트 프로브, SHA-256 드리프트 분류, Zero-Secret 불변식, HTML/JS 문법 검증 단위 테스트

## 빠른 실행

```bash
python3 harness_xray.py \
  --workspace /Users/dk/Documents/github/new-idea/Projects \
  --json-out docs/live-scan.json \
  --inject-html docs/index.html

python3 -m unittest discover -s tests -v
```
