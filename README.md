# Harness Standard Ontology (HSO v1.0) & Local Harness X-Ray Atlas

보이지 않고 잡히지 않던 **"AI 에이전트 하네스(Harness)"** 개념을 **5대 실행 그릇 위상(`V1`-`V5`) × 7대 고정 코퍼스·제어 축(`C1`-`C7`) × 6대 결합·절단 연산자(`O1`-`O6`) × 8단계 턴 생명주기(`T0`-`T7`)**의 직교 온톨로지로 표준화하고, 로컬 머신에 설치된 Claude Code CLI, Antigravity CLI(`agy`), OpenAI Codex CLI, 데스크톱 앱, 파생 서브에이전트의 실제 코퍼스 주입 경로를 Zero-Secret으로 실측해 오프라인 인터랙티브 아틀라스로 시각화하는 프로젝트입니다.

## 구성 요소

- `ONTOLOGY.md`: HSO v1.0 공식 표준 백서 및 Claude Code CLI(`2.1.348`) · AGY CLI(`1.6.1`) · Codex CLI(`0.172.0`) 1차 실물 딥다이브 해부
- `schema/hso-v1.schema.json` & `schema/hso-v1.context.jsonld`: 기계 가독형 JSON Schema 및 JSON-LD 컨텍스트
- `harness_xray.py`: 외부 의존성 없는 Python 3.9+ 로컬 실측 스캐너 (시크릿·토큰·대화 원문 미열람 Zero-Secret 불변식 강제)
- `docs/index.html`: 외부 CDN 없이 로컬에서 즉시 열어 탐색할 수 있는 오프라인 인터랙티브 하네스 엑스레이 아틀라스 (4대 뷰: 코퍼스 중력장 SVG 지도, 8대 그릇 전환기, 3대 CLI 딥다이브 대조기, 실측 코퍼스 원장 & 스폰 절단 시뮬레이터)
- `tests/test_harness_xray.py`: 온톨로지 완전성, Zero-Secret 보안 불변식, 동명 스킬 섀도잉 탐지, 스폰 절단 시뮬레이션, HTML/JS 무결성 단위 테스트

## 빠른 실행

```bash
# 현재 워크스페이스 기준 로컬 하네스 실측 스캔 + 오프라인 HTML 아틀라스 갱신
python3 harness_xray.py \
  --workspace /Users/dk/Documents/github/new-idea/Projects \
  --json-out docs/live-scan.json \
  --inject-html docs/index.html

# 결정론적 계약·보안·무결성 테스트 실행
python3 -m unittest discover -s tests -v
```
