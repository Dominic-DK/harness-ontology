#!/usr/bin/env python3
"""Harness Standard Ontology (HSO v2.0) — Dominic Harness Suite unified X-Ray scanner.

Zero-dependency Python 3.9+ tool that unifies the vocabulary and live telemetry of:
- Stage 0: harness-ontology (HSO v2.0 standard coordinates & live corpus X-Ray)
- Stage 1: harness-map + codex-harness-research (cwd/spawn assembly & S1-S4 epistemic states)
- Stage 2: harnist + lens + runtime (S4 usage audit, module packaging & role slimming)
- Stage 3: harnel (7-layer enterprise deployment boundaries)
- Stage 4: foundry-doctor (multi-model team forging & 5-axis 80/20 auditing)
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

SCHEMA_VERSION = "hso-v2.0"
AGY_RULE_FILE_CAP_BYTES = 24_000
AGY_RULES_BUDGET_TOKENS = 20_000

SECRET_KEY_PATTERNS = re.compile(
    r"(sk-ant-[A-Za-z0-9_-]{16,}|sk-proj-[A-Za-z0-9_-]{16,}|AIza[0-9A-Za-z_-]{20,}|ghp_[A-Za-z0-9]{20,}|gho_[A-Za-z0-9]{20,})"
)

ONTOLOGY_DEF: dict[str, Any] = {
    "vessels": [
        {
            "id": "V1",
            "name_en": "Consumer GUI App",
            "name_ko": "소비자 GUI 앱 그릇",
            "summary_ko": "벤더가 비공개 시스템 프롬프트와 암묵 메모리를 잠가 두고, 승인된 폴더와 커넥터만 제한적으로 여는 닫힌 대화형 그릇.",
            "examples": ["ChatGPT App", "Claude Desktop / Cowork", "Web Chat"],
        },
        {
            "id": "V2",
            "name_en": "Agentic IDE & Hybrid Host",
            "name_ko": "에이전틱 IDE·하이브리드 호스트",
            "summary_ko": "에디터·브라우저·아티팩트 브레인이 결합되고 Plan/Execute 이원 모델 교대와 백그라운드 리액티브 웨이크업이 내장된 반개방형 그릇.",
            "examples": ["Antigravity App", "Cursor", "IDE ACP Host"],
        },
        {
            "id": "V3",
            "name_en": "First-Party Sovereign CLI",
            "name_ko": "퍼스트파티 주권형 CLI",
            "summary_ko": "로컬 파일시스템·Git·계층형 규칙·라이프사이클 훅·플러그인을 사용자가 직접 통제하고 플래그로 하네스 레이어를 탈착할 수 있는 1급 호스트.",
            "examples": ["claude CLI", "agy CLI", "codex CLI"],
        },
        {
            "id": "V4",
            "name_en": "Multiplexer & Supervisor Substrate",
            "name_ko": "멀티플렉서·감독 기판",
            "summary_ko": "모델 추론은 직접 수행하지 않으나 PTY·비재사용 패인 ID·소켓 리스·원격 릴레이·장비 감독(Harnel L5)으로 에이전트 수명과 입출력을 지배하는 기판.",
            "examples": ["herdr", "tmux", "doriterm", "codex app-server", "Harnel L5 Supervisor"],
        },
        {
            "id": "V5",
            "name_en": "Ephemeral Spawned Subagent",
            "name_ko": "파생·격리 단명 서브에이전트",
            "summary_ko": "부모 에이전트나 오케스트레이터가 태스크 패킷·제한된 도구·소유 경로·워크스페이스 격리만 부여해 띄운 단명 워커(Harnel L6).",
            "examples": ["claude -p --bare", "codex exec", "agy invoke_subagent", "llm-assemble worker"],
        },
    ],
    "corpus_axes": [
        {
            "id": "C1",
            "name_en": "Constitutional & Vendor Core",
            "name_ko": "헌법·벤더 기저 코퍼스",
            "layer_kind": "text_corpus",
            "summary_ko": "바이너리·서버가 최상단에 박아 넣는 기본 시스템 프롬프트, 안전핀, 모델·출력 스타일, 프리픽스 스냅샷 고정 정책.",
            "operators": ["O6", "O7"],
        },
        {
            "id": "C2",
            "name_en": "Hierarchical Directive Corpus",
            "name_ko": "계층형 지시 코퍼스",
            "layer_kind": "text_corpus",
            "summary_ko": "관리 정책 -> 전역(CLAUDE.md/GEMINI.md/AGENTS.md) -> 레포 루트 -> 하위 디렉터리 상향 탐색 규칙과 예산 강등(harness-map: instruction).",
            "operators": ["O1", "O2", "O5", "O7"],
        },
        {
            "id": "C3",
            "name_en": "Progressive Capability Corpus",
            "name_ko": "점진 노출 능력·절차 코퍼스",
            "layer_kind": "text_corpus",
            "summary_ko": "이름·1줄 설명만 상주하다 활성화 시 본문이 펼쳐지는 스킬·플러그인·모듈(harnist: base/domain/project, name-only 감량).",
            "operators": ["O1", "O5", "O7"],
        },
        {
            "id": "C4",
            "name_en": "Tool & External Perception Surface",
            "name_ko": "도구·외부 감각 스키마 코퍼스",
            "layer_kind": "schema_corpus",
            "summary_ko": "내장 도구, Eager/Lazy MCP 스키마, 브라우저·LSP·컴퓨터 유즈 감각 표면과 허용/차단 도구 필터(harness-map: tools).",
            "operators": ["O1", "O5", "O7"],
        },
        {
            "id": "C5",
            "name_en": "State, Memory & Artifact Ledger",
            "name_ko": "기억·상태·아티팩트 원장",
            "layer_kind": "state_corpus",
            "summary_ko": "트랜스크립트, 컨텍스트 압축 요약, 아티팩트 브레인, 로컬 SQLite 메모리·지식 위키(harness-map: memory, harnel: L7 knowledge).",
            "operators": ["O2", "O6", "O7"],
        },
        {
            "id": "C6",
            "name_en": "Execution Boundary & Permission Envelope",
            "name_ko": "실행 경계·권한 외피",
            "layer_kind": "control_envelope",
            "summary_ko": "OS 샌드박스, 승인 모드, 거부 우선 권한 규칙, 워크트리 격리, 배타적 소유 경로(harness-map: pre, foundry-doctor: control_safety).",
            "operators": ["O1", "O3", "O7"],
        },
        {
            "id": "C7",
            "name_en": "Lifecycle Interceptors & Multi-Model Loop",
            "name_ko": "생명주기 가로채기·루프 제어",
            "layer_kind": "control_envelope",
            "summary_ko": "PRE/POST/CONTEXT 훅 전부 실행, Plan/Execute 교대, 교차 패밀리 크리틱과 완료 감사 영수증(harness-map: post/delegation, foundry-doctor: contract & observability).",
            "operators": ["O4", "O7"],
        },
    ],
    "epistemic_states": [
        {
            "id": "S1",
            "name_en": "Declared",
            "name_ko": "선언됨 (디스크 존재)",
            "summary_ko": "규칙 파일, 스킬, 플러그인, MCP 설정이 로컬 디스크나 매니페스트에 선언되어 있는 정적 상태.",
            "owner_tools": ["harness-ontology", "harness-map"],
        },
        {
            "id": "S2",
            "name_en": "Applied",
            "name_ko": "적용됨 (세션 조립 통과)",
            "summary_ko": "현재 시작 폴더(--cwd), 스폰 방식(SPAWN_RULES), 우선순위(O1-O3)를 통과해 해당 세션 조립 계획에 편입된 상태.",
            "owner_tools": ["harness-map", "harnist"],
        },
        {
            "id": "S3",
            "name_en": "Exposed",
            "name_ko": "노출됨 (모델 컨텍스트 실제 진입)",
            "summary_ko": "토큰 예산(AGY 20k 룰 / Claude 200k 8천자 스킬 / Codex 2% 예산)과 name-only 강등(O5)을 거쳐 실제 모델 프롬프트에 실린 상태.",
            "owner_tools": ["harness-ontology", "harnist", "codex-harness-research"],
        },
        {
            "id": "S4",
            "name_en": "Used",
            "name_ko": "사용됨 (실전 호출·소비 검증)",
            "summary_ko": "세션 로그·lens 트레이스에서 실제 호출·소비가 확인된 상태. harnist의 Unused/Narrow/Common 판정과 foundry-doctor 성숙도 20점의 근거.",
            "owner_tools": ["harnist (lens)", "harnel (L4)", "foundry-doctor (maturity_usage)"],
        },
    ],
    "spawn_propagations": [
        {
            "id": "P1",
            "code": "carry",
            "name_en": "Carry",
            "name_ko": "부모 세션 승계",
            "summary_ko": "부모 세션의 메모리·프롬프트·권한·훅 컨텍스트를 그대로 이어받음 (main, fork).",
        },
        {
            "id": "P2",
            "code": "reload",
            "name_en": "Reload",
            "name_ko": "디스크 파일 재독",
            "summary_ko": "새 컨텍스트로 시작하되 작업 디렉터리 기준 CLAUDE.md/rules/MCP 설정을 파일에서 새로 읽음.",
        },
        {
            "id": "P3",
            "code": "cond",
            "name_en": "Conditional",
            "name_ko": "조건부 전달",
            "summary_ko": "역할(Explore/Plan), omitClaudeMd, 부모 권한 모드(bypassPermissions/acceptEdits/auto)에 따라 선별 전달.",
        },
        {
            "id": "P4",
            "code": "cut",
            "name_en": "Cut / Amputate",
            "name_ko": "전달 절단",
            "summary_ko": "대화 히스토리·자동 기억·전역 훅 등을 의도적으로 차단해 컨텍스트 오염을 방지 (--bare, subagent).",
        },
    ],
    "operators": [
        {
            "id": "O1",
            "name_en": "Override / Pick-One",
            "name_ko": "덮어쓰기·단일 선택",
            "summary_ko": "상위 범위(CLI 플래그·워크스페이스·관리 정책)가 동명 설정·스킬을 가리고 하나만 채택 (harness-map: 덮어쓰기/하나만 선택).",
        },
        {
            "id": "O2",
            "name_en": "Cascade & Concat (Dedupe)",
            "name_ko": "계층 이어붙이기·중복 제거",
            "summary_ko": "CWD에서 루트·홈으로 올라가며 지시 파일을 누적 결합하되 실경로 동일 파일은 1회만 주입 (harness-map: 이어 붙이기).",
        },
        {
            "id": "O3",
            "name_en": "Merge (Deny-Wins)",
            "name_ko": "권한 합치기 (거부 우선)",
            "summary_ko": "여러 범위의 allow/deny 권한 규칙을 합치되 거부(deny) 규칙이 항상 허용(allow)을 이김 (harness-map: 합치기 거부 우선).",
        },
        {
            "id": "O4",
            "name_en": "Run-All (Hook Stack)",
            "name_ko": "훅 스택 전부 실행",
            "summary_ko": "동일 생명주기 이벤트에 등록된 전역·플러그인·프로젝트 훅 핸들러를 순차적으로 전부 실행 (harness-map: 전부 실행).",
        },
        {
            "id": "O5",
            "name_en": "Demote & Lazy-Load",
            "name_ko": "예산 강등·점진 지연 로딩",
            "summary_ko": "예산 초과 규칙을 파일 포인터로 강등하고, 스킬은 name-only·스텁(harnist)·Progressive Disclosure로 본문을 지연 로드.",
        },
        {
            "id": "O6",
            "name_en": "Snapshot & Freeze",
            "name_ko": "프리픽스 박제·캐시 고정",
            "summary_ko": "첫 턴 렌더링된 시스템 프롬프트를 대화 중 박제해 프롬프트 캐시 적중률을 유지 (--system-prompt-snapshot).",
        },
        {
            "id": "O7",
            "name_en": "Scrub & Amputate",
            "name_ko": "환경 세척·스폰 절단",
            "summary_ko": "--bare, --restricted, harnist roles:, 서브에이전트 스폰 시 불필요한 부모 코퍼스와 위험 환경변수를 절단.",
        },
    ],
    "lifecycle_phases": [
        {"id": "T0", "name_en": "Boot & Discovery", "name_ko": "부트·코퍼스 탐색 (S1->S2)", "axes": ["C1", "C2", "C3", "C4", "C6"]},
        {"id": "T1", "name_en": "SessionStart & Auth", "name_ko": "세션 시작·권한 봉인", "axes": ["C6", "C7"]},
        {"id": "T2", "name_en": "Prompt Assembly & Budget Gate", "name_ko": "프롬프트 조립·예산 강등 (S2->S3)", "axes": ["C1", "C2", "C3", "C4", "C5"]},
        {"id": "T3", "name_en": "PreInvocation & Model Call", "name_ko": "모델 호출 직전 개입·추론", "axes": ["C1", "C7"]},
        {"id": "T4", "name_en": "PreToolUse & Permission Gate", "name_ko": "도구 실행 전 검문·거부우선(O3)", "axes": ["C4", "C6", "C7"]},
        {"id": "T5", "name_en": "Tool Exec & Subagent Spawn", "name_ko": "도구 실행·스폰 전달(P1-P4)", "axes": ["C4", "C6", "C7"]},
        {"id": "T6", "name_en": "PostToolUse & Usage Trace", "name_ko": "실행 후 훅·실사용 기록 (S3->S4)", "axes": ["C5", "C7"]},
        {"id": "T7", "name_en": "Stop Gate & SessionEnd", "name_ko": "완료 감사 게이트·세션 종료", "axes": ["C5", "C7"]},
    ],
}

SPAWN_RULES_MATRIX: dict[str, dict[str, str]] = {
    "main":     {"history": "carry", "claude_md": "carry",  "rules": "carry",  "auto_memory": "carry",  "output_style": "carry",  "skills": "carry",  "mcp": "carry",  "hooks": "carry", "perm_rules": "carry", "perm_mode": "carry", "model": "carry"},
    "fork":     {"history": "carry", "claude_md": "carry",  "rules": "carry",  "auto_memory": "carry",  "output_style": "carry",  "skills": "carry",  "mcp": "carry",  "hooks": "carry", "perm_rules": "carry", "perm_mode": "carry", "model": "carry"},
    "subagent": {"history": "cut",   "claude_md": "reload", "rules": "reload", "auto_memory": "cut",    "output_style": "cut",    "skills": "cond",   "mcp": "carry",  "hooks": "carry", "perm_rules": "carry", "perm_mode": "cond",  "model": "cond"},
    "teammate": {"history": "cut",   "claude_md": "reload", "rules": "reload", "auto_memory": "reload", "output_style": "cut",    "skills": "reload", "mcp": "reload", "hooks": "carry", "perm_rules": "carry", "perm_mode": "cond",  "model": "cond"},
    "headless": {"history": "cut",   "claude_md": "reload", "rules": "reload", "auto_memory": "reload", "output_style": "reload", "skills": "reload", "mcp": "reload", "hooks": "carry", "perm_rules": "carry", "perm_mode": "cond",  "model": "cond"},
}

ROSETTA_STONE: list[dict[str, str]] = [
    {"hso": "V1-V3 (GUI / IDE / CLI)", "harness_map": "시작 폴더(--cwd) · 메인 세션", "harnist": "프로젝트·전역 스코프", "harnel": "L1 사용자 접점 (01-entry)", "foundry_doctor": "플러그인 호스트 (4 런타임)"},
    {"hso": "V4 (멀티플렉서·감독 기판)", "harness_map": "실행 표면 / 데몬", "harnist": "runtime@harnist 모드", "harnel": "L5 감독 프로세스 (05-supervisor)", "foundry_doctor": "LaunchAgents 데몬 탐지"},
    {"hso": "V5 (파생 서브에이전트)", "harness_map": "subagent / teammate / headless", "harnist": "roles: 역할별 슬리밍 (Explore 등)", "harnel": "L6 에이전트 호스트 (06-agent-host)", "foundry_doctor": "격리 워커 · 교차 패밀리 크리틱"},
    {"hso": "C2 (계층형 지시 코퍼스)", "harness_map": "instruction 분야 (claude_md, rules)", "harnist": "base -> domain -> project 모듈", "harnel": "L7 지식 위키 (07-knowledge)", "foundry_doctor": "harness_modularity (설계 20)"},
    {"hso": "C3 (점진 노출 능력)", "harness_map": "skills / plugins · 드리프트 3분류", "harnist": "레지스트리 · 스텁 · name-only 감량", "harnel": "호스트 허용 워크플로우", "foundry_doctor": "재사용 스킬 스캐폴딩 (How)"},
    {"hso": "C4 (도구·MCP 감각 표면)", "harness_map": "tools 분야 (mcp, tools_restricted)", "harnist": "모듈별 MCP 연결·전역 분리", "harnel": "L2/L3 게이트웨이 도구 경계", "foundry_doctor": "contract_determinism (설계 20)"},
    {"hso": "C5 (기억·상태·원장)", "harness_map": "memory 분야 (auto_memory, history)", "harnist": "projects/*.jsonl 실사용 집계", "harnel": "L7 지식 위키 + L4 관측 로그", "foundry_doctor": "maturity_usage (성숙도 20)"},
    {"hso": "C6 (실행 경계·권한 외피)", "harness_map": "pre 분야 (perm_mode, deny_total)", "harnist": "hash 장부 수동 수정 보호", "harnel": "L6 컨테이너 격리·쓰기 전 중단", "foundry_doctor": "control_safety (설계 20) · --owned-path"},
    {"hso": "C7 (생명주기 훅·루프)", "harness_map": "post / delegation (PRE/POST/CONTEXT 훅)", "harnist": "SessionStart 훅 · lens 트레이스", "harnel": "L4 관측 + L2 승인 수집", "foundry_doctor": "observability_recovery (설계 20) · 교차 비평"},
    {"hso": "S1 -> S2 -> S3 -> S4", "harness_map": "정적 조립(S1-S2) + 프로브(S3)", "harnist": "8천자 예산(S3) -> Unused/Common(S4)", "harnel": "L2 원장(S2) -> L4 관측(S4)", "foundry_doctor": "설계 80점(S1-S2) + 성숙도 20점(S4)"},
    {"hso": "P1-P4 (Carry/Reload/Cond/Cut)", "harness_map": "SPAWN_RULES (carry/reload/cond/cut)", "harnist": "roles: 서브에이전트 절단 (P4)", "harnel": "L5->L6 작업 전달 경계", "foundry_doctor": "격리 워크트리 + 6필드 패킷"},
    {"hso": "O1-O7 (결합·변이 7연산자)", "harness_map": "5가지 겹침 규칙 (덮어쓰기·거부우선 등)", "harnist": "deep_merge · name-only(O5) · 스텁", "harnel": "계층별 책임·책임 밖 분리", "foundry_doctor": "불변식 사전 검문 · 서킷 브레이커"},
]


def est_tokens_from_bytes(nbytes: int) -> int:
    if nbytes <= 0:
        return 0
    return max(1, int(round(nbytes / 3.4)))


def safe_display_path(p: Path, home: Path) -> str:
    try:
        rel = p.resolve().relative_to(home.resolve())
        return f"~/{rel.as_posix()}"
    except Exception:
        return p.as_posix()


def run_cmd_text(argv: list[str], timeout: float = 5.0) -> tuple[bool, str]:
    try:
        res = subprocess.run(argv, capture_output=True, text=True, timeout=timeout)
        out = (res.stdout or res.stderr or "").strip()
        return res.returncode == 0, out
    except Exception as exc:
        return False, str(exc)


def safe_read_json(path: Path) -> tuple[Any, str | None]:
    if not path.is_file():
        return None, "missing"
    try:
        return json.loads(path.read_text(encoding="utf-8", errors="ignore")), None
    except Exception as exc:
        return None, f"unreadable_or_malformed: {exc}"


def file_sha256(path: Path) -> str:
    try:
        return hashlib.sha256(path.read_bytes()).hexdigest()[:16]
    except Exception:
        return "unreadable"


PUBLIC_SKILL_ALLOWLIST = {
    "agent-doctor",
    "agent-foundry",
    "agy-customizations",
    "antigravity-guide",
    "astra-team",
    "cast-collider",
    "conversations",
    "critic_loop_research",
    "divide-and-conquer",
    "foundry-doctor",
    "hyper-goal",
    "image-gen",
    "llm-assemble",
    "maestro",
    "middle-out",
    "ontologize",
    "ontologize-mind",
    "papercraft",
    "reference-bench",
    "reference-research",
    "revenue-fit",
    "run-workflow",
    "swarm",
    "swarm_monitor",
    "swarm_pane",
    "year-in-review",
}


def extract_skill_meta(skill_md: Path, home: Path) -> tuple[str, int, int, str, bool, bool | None]:
    """Return (name, bytes, inline_tokens, sha256, is_harnist_stub, stub_target_exists)."""
    try:
        raw = skill_md.read_bytes()
    except Exception:
        return skill_md.parent.name, 0, 0, "unreadable", False, None
    digest = hashlib.sha256(raw).hexdigest()[:16]
    text = raw.decode("utf-8", errors="ignore")
    name = skill_md.parent.name
    desc = ""
    is_stub = False
    stub_valid: bool | None = None
    if text.startswith("---"):
        parts = text.split("---", 2)
        if len(parts) >= 3:
            fm = parts[1]
            m_name = re.search(r"^name:\s*(.+)$", fm, re.MULTILINE)
            if m_name:
                name = m_name.group(1).strip().strip("\"'")
            m_desc = re.search(r"^description:\s*(.+)$", fm, re.MULTILINE)
            if m_desc:
                desc = m_desc.group(1).strip().strip("\"'")
            if re.search(r"^harnist-stub:", fm, re.MULTILINE):
                is_stub = True
    if is_stub:
        m_tgt = re.search(r"`(~/[^`]+SKILL\.md)`", text)
        if m_tgt:
            tgt_p = Path(m_tgt.group(1).replace("~", str(home), 1))
            stub_valid = tgt_p.is_file()
        else:
            stub_valid = False
        return name, len(raw), 0, digest, True, stub_valid
    if not desc:
        for ln in text.splitlines():
            s = ln.strip()
            if s and not s.startswith("#") and not s.startswith("---"):
                desc = s[:140]
                break
    meta_bytes = len(f"{name}: {desc}".encode("utf-8"))
    return name, len(raw), max(12, est_tokens_from_bytes(meta_bytes)), digest, False, None


def probe_suite_repos(home: Path) -> list[dict[str, Any]]:
    gh = home / "Documents" / "github"
    specs = [
        {
            "id": "harness-ontology",
            "stage": "Stage 0 · 표준 어휘·엑스레이",
            "name": "harness-ontology (HSO v2.0)",
            "path": gh / "new-idea" / "Projects" / "harness-ontology",
            "role_ko": "5대 실행 그릇(V1-V5), 7대 코퍼스 축(C1-C7), 4단계 실재성(S1-S4), 7연산자(O1-O7) 공통 표준과 실시간 엑스레이 스캐너.",
            "owns": ["V1-V5", "C1-C7", "S1-S3", "O1-O7"],
            "key_symbols": ["ONTOLOGY_DEF", "harness_xray.py", "hso-v2.schema.json"],
        },
        {
            "id": "harness-map",
            "stage": "Stage 1 · 관측·조립 지도",
            "name": "harness-map v2.0",
            "path": gh / "harness-map-public",
            "role_ko": "시작 폴더(--cwd)와 스폰 방식(SPAWN_RULES)별 코퍼스 전달 지도, 멀티런타임 스킬 드리프트, 6분야 성숙도 자가진단.",
            "owns": ["V3", "V5", "S1-S3", "P1-P4", "O1-O4"],
            "key_symbols": ["SPAWN_RULES", "SCORECARD", "harness-map.py"],
        },
        {
            "id": "codex-harness-research",
            "stage": "Stage 1b · 크로스런타임 실증",
            "name": "codex-harness-research",
            "path": gh / "codex-harness-research",
            "role_ko": "선언·적용·노출·사용(S1-S4) 4단계 구분을 정립하고 Codex의 AGENTS.md 32KiB·스킬 2% 예산 규칙을 1차 문서로 실증.",
            "owns": ["V3", "C2-C4", "S1-S4"],
            "key_symbols": ["01-reference-design.md", "07-context-and-hierarchy.md"],
        },
        {
            "id": "harnist",
            "stage": "Stage 2 · 감량·모듈 패키지 매니저",
            "name": "harnist (+ lens · runtime)",
            "path": gh / "harnist",
            "role_ko": "실사용 로그(S4) 기반 전역 스킬 다이어트(Unused/Narrow/Common), base-domain-project 모듈 조립, roles: 서브에이전트 슬리밍.",
            "owns": ["V3", "V5", "C2-C4", "S3-S4", "O5", "O7"],
            "key_symbols": ["harness.yaml", "harnist.py:resolve", "skillOverrides: name-only", "lens"],
        },
        {
            "id": "harnel",
            "stage": "Stage 3 · 사내 멀티머신 배치",
            "name": "harnel (7-Layer Architecture)",
            "path": gh / "new-idea" / "Projects" / "harnel",
            "role_ko": "사용자 PC·중앙 게이트웨이·모델 게이트웨이·관측·감독 프로세스(V4)·격리 호스트(V5)·지식 위키(C5) 7계층 책임 경계.",
            "owns": ["V1-V5", "C5-C7", "S4"],
            "key_symbols": ["layers/01-entry.md..07-knowledge.md"],
        },
        {
            "id": "foundry-doctor",
            "stage": "Stage 4 · 주조·5축 품질 감리",
            "name": "foundry-doctor (forge + audit + cure)",
            "path": gh / "new-idea" / "Projects" / "foundry-doctor",
            "role_ko": "배타적 소유 경로(C6)와 이종 모델 교차 비평(C7)으로 에이전트 팀을 주조하고 설계 80 + 성숙도 20 5축으로 상시 감리·수리.",
            "owns": ["V3-V5", "C6-C7", "S1-S4", "O7"],
            "key_symbols": ["agent_foundry", "agent_doctor (5 axes 80/20)", "foundry-doctor merge"],
        },
    ]
    out: list[dict[str, Any]] = []
    for sp in specs:
        p: Path = sp["path"]
        exists = p.is_dir()
        head_sha = "-"
        head_date = "-"
        branch = "-"
        if exists and (p / ".git").exists():
            ok, log_out = run_cmd_text(["git", "-C", str(p), "log", "-1", "--format=%h|%cs"])
            if ok and "|" in log_out:
                head_sha, head_date = log_out.split("|", 1)
            bok, bout = run_cmd_text(["git", "-C", str(p), "rev-parse", "--abbrev-ref", "HEAD"])
            if bok and bout:
                branch = bout
        out.append(
            {
                "id": sp["id"],
                "stage": sp["stage"],
                "name": sp["name"],
                "exists": exists,
                "path_display": safe_display_path(p, home),
                "git_branch": branch,
                "git_head": head_sha,
                "git_date": head_date,
                "role_ko": sp["role_ko"],
                "owns": sp["owns"],
                "key_symbols": sp["key_symbols"],
            }
        )
    return out


def probe_runtimes(home: Path) -> dict[str, Any]:
    runtimes: dict[str, Any] = {}
    for cli in ("claude", "agy", "codex"):
        bin_path = shutil.which(cli)
        ver_ok, ver_out = run_cmd_text([cli, "--version"]) if bin_path else (False, "")
        help_ok, help_out = run_cmd_text([cli, "--help"]) if bin_path else (False, "")
        flags = sorted(set(re.findall(r"--[a-z][a-z0-9_-]+", help_out))) if help_ok else []
        info: dict[str, Any] = {
            "installed": bin_path is not None,
            "version": ver_out.splitlines()[0] if ver_ok and ver_out else "not_installed",
            "flag_count": len(flags),
            "key_flags": [
                f
                for f in flags
                if f
                in {
                    "--bare",
                    "--safe-mode",
                    "--restricted",
                    "--system-prompt",
                    "--append-system-prompt",
                    "--system-prompt-snapshot",
                    "--exclude-dynamic-system-prompt-sections",
                    "--setting-sources",
                    "--permission-mode",
                    "--strict-mcp-config",
                    "--autocompact",
                    "--worktree",
                    "--effort",
                    "--mode",
                    "--sandbox",
                    "--no-server",
                    "--server",
                    "--hub",
                    "--remote-agent",
                    "--remote-control",
                    "--disable-slash-commands",
                    "--json-schema",
                    "--settings",
                    "--config",
                    "--enable",
                    "--disable",
                }
            ],
        }
        if cli == "codex" and bin_path:
            f_ok, f_out = run_cmd_text(["codex", "features", "list"])
            if f_ok:
                info["feature_flags_stable_on"] = sum(1 for ln in f_out.splitlines() if " stable " in ln and ln.strip().endswith("true"))
                info["feature_flags_experimental"] = sum(1 for ln in f_out.splitlines() if "experimental" in ln or "under development" in ln)
        runtimes[cli] = info

    apps_support = home / "Library" / "Application Support"
    runtimes["desktop_apps"] = {
        "claude_desktop": (apps_support / "Claude").is_dir(),
        "antigravity_app": (apps_support / "Antigravity").is_dir(),
        "chatgpt_app": (apps_support / "com.openai.chat").is_dir() or Path("/Applications/ChatGPT.app").exists(),
    }
    runtimes["substrates"] = {
        "tmux": shutil.which("tmux") is not None,
        "herdr": shutil.which("herdr") is not None,
        "launch_agents_dir": (home / "Library" / "LaunchAgents").is_dir(),
    }
    return runtimes


def collect_artifacts(workspace: Path, home: Path) -> tuple[list[dict[str, Any]], list[dict[str, Any]], dict[str, list[dict[str, Any]]], list[str]]:
    artifacts: list[dict[str, Any]] = []
    diagnostics: list[str] = []
    idx = 0

    def add_art(
        axis: str,
        runtime: str,
        scope: str,
        kind: str,
        name: str,
        path: Path | None,
        nbytes: int,
        loading_mode: str,
        inline_tokens: int | None = None,
        epistemic_state: str = "S2",
        extra: dict[str, Any] | None = None,
    ) -> None:
        nonlocal idx
        idx += 1
        est = est_tokens_from_bytes(nbytes)
        item: dict[str, Any] = {
            "id": f"art-{idx:04d}",
            "axis": axis,
            "runtime": runtime,
            "scope": scope,
            "kind": kind,
            "name": name,
            "path_display": safe_display_path(path, home) if path is not None else "(runtime-internal)",
            "bytes": int(nbytes),
            "est_tokens": est,
            "inline_tokens": est if inline_tokens is None else int(inline_tokens),
            "loading_mode": loading_mode,
            "epistemic_state": epistemic_state,
        }
        if extra:
            item["meta"] = extra
        artifacts.append(item)

    # C1: Vendor Core
    add_art("C1", "claude", "vendor", "vendor_core", "Claude Code Base Prompt + Snapshot Policy", None, 22_000, "always_on", epistemic_state="S3")
    add_art("C1", "agy", "vendor", "vendor_core", "Antigravity Core + Plan/Execute Protocol", None, 26_000, "always_on", epistemic_state="S3")
    add_art("C1", "codex", "vendor", "vendor_core", "Codex CLI Core + Feature Flag Matrix", None, 18_000, "always_on", epistemic_state="S3")

    # C2: Directives
    c2_candidates: list[tuple[str, str, Path]] = [
        ("claude", "global", home / ".claude" / "CLAUDE.md"),
        ("agy", "global", home / ".gemini" / "config" / "GEMINI.md"),
        ("codex", "global", home / ".codex" / "AGENTS.md"),
    ]
    seen_real: set[str] = set()
    cur = workspace.resolve()
    for _ in range(8):
        for fname, rt in (("CLAUDE.md", "claude"), ("GEMINI.md", "agy"), ("AGENTS.md", "shared")):
            cand = cur / fname
            if cand.is_file():
                c2_candidates.append((rt, "workspace", cand))
        if (cur / ".git").exists() or cur == cur.parent:
            break
        cur = cur.parent

    gplugins = home / ".gemini" / "config" / "plugins"
    if gplugins.is_dir():
        for rule_md in sorted(gplugins.glob("*/rules/*.md")):
            c2_candidates.append(("agy", "plugin", rule_md))

    for rt, scope, p in c2_candidates:
        if not p.is_file():
            continue
        rp = str(p.resolve())
        if rp in seen_real:
            continue
        seen_real.add(rp)
        sz = p.stat().st_size
        add_art("C2", rt, scope, "directive_rule", p.name if scope != "plugin" else f"{p.parent.parent.name}/{p.name}", p, sz, "always_on", epistemic_state="S3", extra={"exceeds_24kb_cap": sz > AGY_RULE_FILE_CAP_BYTES})

    # C3: Progressive Skills & SHA-256 Drift Classification (harness-map v2.0 vocabulary)
    skill_roots: list[tuple[int, str, str, Path]] = [
        (1, "workspace", "shared", workspace / ".agents" / "skills"),
        (2, "user_shared", "shared", home / ".agents" / "skills"),
        (3, "user_claude", "claude", home / ".claude" / "skills"),
        (4, "user_gemini", "agy", home / ".gemini" / "skills"),
        (5, "plugin_gemini", "agy", home / ".gemini" / "config" / "plugins"),
        (6, "builtin_agy", "agy", home / ".gemini" / "antigravity-cli" / "builtin" / "skills"),
    ]
    by_skill_name: dict[str, list[dict[str, Any]]] = {}
    broken_stubs: list[dict[str, Any]] = []
    for prio, scope, rt, root in skill_roots:
        if not root.is_dir():
            continue
        glob_pat = "*/skills/*/SKILL.md" if scope == "plugin_gemini" else "*/SKILL.md"
        for smd in sorted(root.glob(glob_pat)):
            sname, sz, meta_tok, digest, is_stub, stub_valid = extract_skill_meta(smd, home)
            raw_disp = smd.as_posix().replace(str(home), "~", 1) if smd.as_posix().startswith(str(home)) else smd.as_posix()
            real_disp = safe_display_path(smd, home)
            add_art(
                "C3",
                rt,
                scope,
                "harnist_stub" if is_stub else "skill",
                sname,
                smd,
                sz,
                "progressive",
                inline_tokens=meta_tok,
                epistemic_state="S1" if is_stub else "S2",
                extra={"priority_rank": prio, "sha256": digest, "is_stub": is_stub, "stub_valid": stub_valid},
            )
            entry = {
                "priority_rank": prio,
                "scope": scope,
                "runtime": rt,
                "raw_path": raw_disp,
                "path_display": real_disp,
                "bytes": sz,
                "sha256": digest,
                "is_stub": is_stub,
                "stub_valid": stub_valid,
            }
            by_skill_name.setdefault(sname, []).append(entry)
            if is_stub and stub_valid is False:
                broken_stubs.append({"skill_name": sname, "raw_path": raw_disp})

    shadow_conflicts: list[dict[str, Any]] = []
    skill_drift: dict[str, list[dict[str, Any]]] = {
        "linked_shared": [],
        "stubbed_by_harnist": [],
        "duplicated_identical": [],
        "drifted_copies": [],
        "vendor_builtin_variants": [],
        "broken_stubs": broken_stubs,
    }
    for sname, entries in sorted(by_skill_name.items()):
        if len(entries) <= 1:
            continue
        entries.sort(key=lambda e: e["priority_rank"])
        unique_real = {e["path_display"] for e in entries}
        unique_hashes = {e["sha256"] for e in entries}
        all_builtin = all(e["scope"] == "builtin_agy" for e in entries)
        non_stubs = [e for e in entries if not e["is_stub"]]
        has_stub = any(e["is_stub"] for e in entries)
        if all_builtin:
            drift_kind = "vendor_builtin_variants"
        elif has_stub and len({e["path_display"] for e in non_stubs}) <= 1:
            drift_kind = "stubbed_by_harnist"
        elif len(unique_real) == 1:
            drift_kind = "linked_shared"
        elif len(unique_hashes) == 1:
            drift_kind = "duplicated_identical"
        else:
            drift_kind = "drifted_copies"
        rec = {
            "skill_name": sname,
            "drift_kind": drift_kind,
            "winner": entries[0],
            "shadowed": entries[1:],
            "operator": "O5" if drift_kind == "stubbed_by_harnist" else "O1",
        }
        skill_drift[drift_kind].append(rec)
        if drift_kind in ("duplicated_identical", "drifted_copies"):
            shadow_conflicts.append(rec)

    claude_settings, err = safe_read_json(home / ".claude" / "settings.json")
    if err and err != "missing":
        diagnostics.append(f"~/.claude/settings.json: {err}")
    if isinstance(claude_settings, dict):
        enabled_plugins = claude_settings.get("enabledPlugins") or {}
        if isinstance(enabled_plugins, dict):
            for pname, enabled in sorted(enabled_plugins.items()):
                if enabled:
                    add_art("C3", "claude", "user_claude", "plugin", pname, home / ".claude" / "settings.json", 640, "progressive", inline_tokens=45, epistemic_state="S2")

    # C4: MCP & Tools
    for rt, scope, mp, key in (
        ("agy", "global", home / ".gemini" / "config" / "mcp_config.json", "mcpServers"),
        ("shared", "workspace", workspace / ".mcp.json", "mcpServers"),
        ("claude_desktop", "desktop", home / "Library" / "Application Support" / "Claude" / "claude_desktop_config.json", "mcpServers"),
    ):
        data, merr = safe_read_json(mp)
        if merr and merr != "missing":
            diagnostics.append(f"{safe_display_path(mp, home)}: {merr}")
        if isinstance(data, dict) and isinstance(data.get(key), dict):
            for srv_name in sorted(data[key].keys()):
                add_art("C4", rt, scope, "mcp_server", srv_name, mp, 1800, "lazy_schema", inline_tokens=40, epistemic_state="S2")

    codex_toml = home / ".codex" / "config.toml"
    if codex_toml.is_file():
        try:
            txt = codex_toml.read_text(encoding="utf-8", errors="ignore")
            for srv in sorted(set(re.findall(r"^\[mcp_servers\.([A-Za-z0-9_.-]+)\]", txt, re.MULTILINE))):
                if ".env" in srv or ".tools" in srv:
                    continue
                add_art("C4", "codex", "global", "mcp_server", srv, codex_toml, 1800, "lazy_schema", inline_tokens=40, epistemic_state="S2")
        except Exception as exc:
            diagnostics.append(f"~/.codex/config.toml: unreadable_or_malformed: {exc}")

    agy_mcp_dir = home / ".gemini" / "antigravity-cli" / "mcp"
    if agy_mcp_dir.is_dir():
        for srv_dir in sorted(agy_mcp_dir.iterdir()):
            if srv_dir.is_dir():
                schemas = list(srv_dir.glob("*.json"))
                total_b = sum(s.stat().st_size for s in schemas if s.is_file())
                add_art("C4", "agy", "lazy_mcp", "mcp_lazy_bundle", f"{srv_dir.name} ({len(schemas)} tools)", srv_dir, total_b, "lazy_schema", inline_tokens=max(20, len(schemas) * 8), epistemic_state="S3")

    # C5: State & Memory Ledgers (S4 evidence stores)
    for rt, scope, kind, lp in (
        ("claude", "global", "session_history", home / ".claude" / "history.jsonl"),
        ("codex", "global", "sqlite_logs", home / ".codex" / "logs_2.sqlite"),
        ("codex", "global", "sqlite_memories", home / ".codex" / "memories_1.sqlite"),
        ("codex", "global", "sqlite_goals", home / ".codex" / "goals_1.sqlite"),
        ("codex", "global", "sqlite_state", home / ".codex" / ".codex-global-state.sqlite"),
        ("agy", "global", "sqlite_summaries", home / ".gemini" / "antigravity-cli" / "conversation_summaries.db"),
        ("agy", "global", "history_jsonl", home / ".gemini" / "antigravity-cli" / "history.jsonl"),
    ):
        if lp.is_file():
            add_art("C5", rt, scope, kind, lp.name, lp, lp.stat().st_size, "external_ledger", inline_tokens=0, epistemic_state="S4")

    # C6: Execution Boundaries
    if isinstance(claude_settings, dict):
        perms = claude_settings.get("permissions") or {}
        if isinstance(perms, dict):
            allow_cnt = len(perms.get("allow") or []) if isinstance(perms.get("allow"), list) else 0
            def_mode = str(perms.get("defaultMode") or "default")
            add_art("C6", "claude", "global", "permission_envelope", f"Claude Permissions (mode={def_mode}, allow={allow_cnt})", home / ".claude" / "settings.json", allow_cnt * 48 + 120, "runtime_gate", inline_tokens=0, epistemic_state="S2")
    harness_yaml = workspace / "harness.yaml"
    if harness_yaml.is_file():
        add_art("C6", "harnist", "workspace", "harness_manifest", "harness.yaml", harness_yaml, harness_yaml.stat().st_size, "runtime_gate", inline_tokens=0, epistemic_state="S1")
    harnist_rt = home / ".claude" / "harnist-runtime.json"
    if harnist_rt.is_file():
        add_art("C6", "harnist", "global", "role_slimming_manifest", "harnist-runtime.json", harnist_rt, harnist_rt.stat().st_size, "runtime_gate", inline_tokens=0, epistemic_state="S2")

    # C7: Hooks
    if isinstance(claude_settings, dict) and isinstance(claude_settings.get("hooks"), dict):
        for ev, handlers in sorted(claude_settings["hooks"].items()):
            cnt = len(handlers) if isinstance(handlers, list) else 1
            add_art("C7", "claude", "global", "lifecycle_hook", f"claude:{ev} ({cnt})", home / ".claude" / "settings.json", cnt * 180, "event_hook", inline_tokens=0, epistemic_state="S2")

    agy_hooks, herr = safe_read_json(home / ".gemini" / "config" / "hooks.json")
    if herr and herr != "missing":
        diagnostics.append(f"~/.gemini/config/hooks.json: {herr}")
    if isinstance(agy_hooks, dict):
        for hname, cfg in sorted(agy_hooks.items()):
            evs = [k for k in (cfg.keys() if isinstance(cfg, dict) else []) if k != "enabled"]
            add_art("C7", "agy", "global", "lifecycle_hook", f"agy:{hname} ({','.join(evs) or 'empty'})", home / ".gemini" / "config" / "hooks.json", 240, "event_hook", inline_tokens=0, epistemic_state="S2")

    codex_hooks, cerr = safe_read_json(home / ".codex" / "hooks.json")
    if cerr and cerr != "missing":
        diagnostics.append(f"~/.codex/hooks.json: {cerr}")
    if isinstance(codex_hooks, dict) and isinstance(codex_hooks.get("hooks"), dict):
        for ev, handlers in sorted(codex_hooks["hooks"].items()):
            cnt = len(handlers) if isinstance(handlers, list) else 1
            add_art("C7", "codex", "global", "lifecycle_hook", f"codex:{ev} ({cnt})", home / ".codex" / "hooks.json", cnt * 160, "event_hook", inline_tokens=0, epistemic_state="S2")

    return artifacts, shadow_conflicts, skill_drift, diagnostics


def build_vessel_profiles() -> list[dict[str, Any]]:
    return [
        {"id": "chatgpt-app", "name": "ChatGPT App / Web", "vessel": "V1", "summary_ko": "벤더가 시스템 프롬프트·메모리·샌드박스를 완전 통제하며 사용자는 커스텀 지침과 커넥터만 제한적으로 만지는 닫힌 GUI 그릇.", "axes": {"C1": "locked", "C2": "semi_open", "C3": "locked", "C4": "semi_open", "C5": "locked", "C6": "locked", "C7": "locked"}, "scores": {"openness": 20, "observability": 15, "isolation": 85, "corpus_control": 20, "automation": 25}},
        {"id": "claude-desktop", "name": "Claude Desktop / Cowork", "vessel": "V1", "summary_ko": "GUI 앱이지만 claude_desktop_config.json을 통해 로컬 MCP와 신뢰 폴더(Cowork)를 부분 개방한 하이브리드 소비자 그릇.", "axes": {"C1": "locked", "C2": "semi_open", "C3": "progressive", "C4": "sovereign", "C5": "semi_open", "C6": "semi_open", "C7": "locked"}, "scores": {"openness": 45, "observability": 35, "isolation": 75, "corpus_control": 40, "automation": 45}},
        {"id": "antigravity-app", "name": "Antigravity App (IDE)", "vessel": "V2", "summary_ko": "Plan/Execute 이원 모델 교대, 아티팩트 브레인, 20k 룰 예산 강등(O5), Lazy MCP, 네이티브 서브에이전트가 통합된 워크스페이스 그릇.", "axes": {"C1": "locked", "C2": "sovereign", "C3": "progressive", "C4": "progressive", "C5": "sovereign", "C6": "sovereign", "C7": "sovereign"}, "scores": {"openness": 82, "observability": 88, "isolation": 82, "corpus_control": 88, "automation": 92}},
        {"id": "claude-cli", "name": "Claude Code CLI (2.1)", "vessel": "V3", "summary_ko": "10종 라이프사이클 훅(O4), 프리픽스 스냅샷(O6), --bare/--safe-mode/--restricted 절단(O7)을 제공하는 주권형 터미널 하네스.", "axes": {"C1": "semi_open", "C2": "sovereign", "C3": "progressive", "C4": "sovereign", "C5": "sovereign", "C6": "sovereign", "C7": "sovereign"}, "scores": {"openness": 94, "observability": 90, "isolation": 84, "corpus_control": 95, "automation": 92}},
        {"id": "agy-cli", "name": "Antigravity CLI (agy 1.6)", "vessel": "V3", "summary_ko": "5단계 우선순위 탐색, 24KB/20k 토큰 강등(O5), ACP stdio 서버, --process-per-session 격리를 갖춘 멀티런타임 CLI 하네스.", "axes": {"C1": "semi_open", "C2": "sovereign", "C3": "progressive", "C4": "progressive", "C5": "sovereign", "C6": "sovereign", "C7": "sovereign"}, "scores": {"openness": 92, "observability": 94, "isolation": 88, "corpus_control": 94, "automation": 94}},
        {"id": "codex-cli", "name": "OpenAI Codex CLI (0.172)", "vessel": "V3", "summary_ko": "config.toml, 167 피처 플래그, SQLite 상태·기억·목표 원장, app-server 데몬 및 샌드박스 실행을 결합한 터미널 하네스.", "axes": {"C1": "semi_open", "C2": "sovereign", "C3": "progressive", "C4": "sovereign", "C5": "sovereign", "C6": "sovereign", "C7": "semi_open"}, "scores": {"openness": 88, "observability": 85, "isolation": 90, "corpus_control": 86, "automation": 88}},
        {"id": "herdr-substrate", "name": "herdr / Harnel L5 Substrate", "vessel": "V4", "summary_ko": "모델을 직접 호출하지 않고 Ghostty VT·비재사용 패인 ID(wN:pM)·PTY·장비 감독으로 다수 CLI 에이전트를 관제하는 하부 기판.", "axes": {"C1": "amputated", "C2": "amputated", "C3": "amputated", "C4": "substrate", "C5": "substrate", "C6": "substrate", "C7": "substrate"}, "scores": {"openness": 90, "observability": 92, "isolation": 92, "corpus_control": 10, "automation": 95}},
        {"id": "spawned-subagent", "name": "Spawned Subagent (P4 / harnist roles)", "vessel": "V5", "summary_ko": "부모의 훅·자동 메모리·전역 규칙을 절단(P4/O7)하고 명시적 태스크 패킷과 배타적 소유 경로만 남긴 초경량 격리 워커.", "axes": {"C1": "semi_open", "C2": "amputated", "C3": "amputated", "C4": "semi_open", "C5": "amputated", "C6": "sovereign", "C7": "amputated"}, "scores": {"openness": 75, "observability": 86, "isolation": 98, "corpus_control": 98, "automation": 90}},
    ]


def build_cli_comparison(runtimes: dict[str, Any]) -> list[dict[str, Any]]:
    return [
        {
            "cli": "Claude Code CLI",
            "version": runtimes.get("claude", {}).get("version", "unknown"),
            "directive_files": "~/.claude/CLAUDE.md -> Repo CLAUDE.md -> Subdir CLAUDE.md",
            "budget_and_demotion": "--autocompact (auto / >=100k), 200k 서브에이전트 약 8,000자 스킬 예산(harnist name-only 감량), --system-prompt-snapshot (O6)",
            "hooks_events": ["SessionStart", "UserPromptSubmit", "PreToolUse", "PermissionRequest", "PostToolUse", "Notification", "SubagentStop", "Stop", "StopFailure", "SessionEnd"],
            "amputation_flags": ["--bare", "--safe-mode", "--restricted", "--disable-slash-commands", "--strict-mcp-config", "--setting-sources"],
            "spawn_and_topology": "--bg/--background, --worktree, --tmux, --agents <json>, --desktop, --cloud, --remote-control",
            "state_ledger": "~/.claude/history.jsonl, projects/, sessions/, file-history/",
        },
        {
            "cli": "Antigravity CLI (agy)",
            "version": runtimes.get("agy", {}).get("version", "unknown"),
            "directive_files": "CWD->Root (GEMINI.md/AGENTS.md/.agents) > Workspace JSON > ~/.gemini/config > Builtin > Global JSON",
            "budget_and_demotion": "파일당 24,000B 상한 + 상시 규칙 전용 20,000토큰 초과 시 경로 포인터 강등(O5); 스킬/Lazy MCP 점진 노출",
            "hooks_events": ["SessionStart", "PreInvocation", "PreToolUse", "PostToolUse", "PostInvocation", "Stop"],
            "amputation_flags": ["--disable-slash-commands", "--no-server", "--sandbox", "--settings <inline-json>", "acp --include-default-customizations=false"],
            "spawn_and_topology": "Plan/Execute 이원 모델, invoke_subagent(inherit/branch/share), /swarm, run_workflow, agy acp --process-per-session, --hub",
            "state_ledger": "~/.gemini/antigravity-cli/brain/<id>/, conversation_summaries.db, history.jsonl, knowledge/",
        },
        {
            "cli": "OpenAI Codex CLI",
            "version": runtimes.get("codex", {}).get("version", "unknown"),
            "directive_files": "디렉터리당 1파일 root->CWD 결합 (기본 32 KiB AGENTS.md) + ~/.codex/config.toml",
            "budget_and_demotion": "스킬 목록 기본 컨텍스트 2%(미상 시 8,000자, 명시 상한 10,000토큰), 동명 스킬 비오버라이드, async_compaction",
            "hooks_events": ["SessionStart", "UserPromptSubmit", "PostToolUse", "Stop"],
            "amputation_flags": ["codex exec", "--disable <FEATURE>", "--strict-config", "-c sandbox_permissions=...", "codex sandbox"],
            "spawn_and_topology": "codex exec / review / fork, app-server daemon, remote-control, cloud, exec-server",
            "state_ledger": "~/.codex/.codex-global-state.sqlite, logs_2.sqlite, memories_1.sqlite, goals_1.sqlite, history.jsonl",
        },
    ]


def build_spawn_simulations(artifacts: list[dict[str, Any]]) -> list[dict[str, Any]]:
    def eval_mode(mode_id: str, name: str, vessel: str, description_ko: str, keep_fn) -> dict[str, Any]:
        kept = [a for a in artifacts if keep_fn(a)]
        cut = [a for a in artifacts if not keep_fn(a)]
        return {
            "id": mode_id,
            "name": name,
            "vessel": vessel,
            "description_ko": description_ko,
            "kept_count": len(kept),
            "amputated_count": len(cut),
            "kept_inline_tokens": sum(a["inline_tokens"] for a in kept),
            "amputated_inline_tokens": sum(a["inline_tokens"] for a in cut),
            "amputated_potential_tokens": sum(a["est_tokens"] for a in cut),
            "kept_axes": sorted({a["axis"] for a in kept}),
            "amputated_sample": [f"{a['axis']}:{a['name']}" for a in cut[:12]],
        }

    return [
        eval_mode("interactive-full", "Interactive Sovereign CLI (Full)", "V3", "기본 대화형 세션(P1 Carry). 모든 전역·워크스페이스 규칙, 스킬 메타, 플러그인, 훅, MCP가 활성화됨.", lambda a: True),
        eval_mode("claude-bare", "claude -p --bare (Zero-Pollution Worker)", "V5", "훅·LSP·플러그인·자동 메모리·CLAUDE.md 자동 탐색을 전부 절단(P4/O7)하고 명시적 프롬프트만 남김.", lambda a: a["axis"] == "C1" and a["runtime"] == "claude"),
        eval_mode("claude-restricted", "claude --restricted (Locked Read/File Sandbox)", "V5", "명령 실행 도구·WebFetch·user/project/local 설정을 제거하고 관리 정책과 작업 폴더 경계만 유지.", lambda a: a["axis"] in ("C1", "C6") and a["runtime"] in ("claude", "shared", "harnist")),
        eval_mode("agy-research-subagent", "agy invoke_subagent (research read-only)", "V5", "네트워크 없는 읽기 전용 샌드박스 서브에이전트. 코어 지시와 읽기 도구만 상속하고 쓰기·훅·데스크톱 MCP 절단.", lambda a: a["axis"] in ("C1", "C2") and a["runtime"] in ("agy", "shared")),
        eval_mode("llm-assemble-worktree", "llm-assemble + harnist roles (Isolated Worktree)", "V5", "Git worktree + SHA-256 배타적 소유 경로 + 역할별 슬리밍. 불필요한 전역 플러그인·메모리 절단(P4).", lambda a: a["axis"] in ("C1", "C6") or (a["axis"] == "C2" and a["scope"] == "workspace")),
    ]


def build_scan(workspace: Path, home: Path) -> dict[str, Any]:
    runtimes = probe_runtimes(home)
    suite_projects = probe_suite_repos(home)
    artifacts, shadow_conflicts, skill_drift, diagnostics = collect_artifacts(workspace, home)

    axis_rollups: dict[str, Any] = {}
    for ax in ONTOLOGY_DEF["corpus_axes"]:
        aid = ax["id"]
        items = [a for a in artifacts if a["axis"] == aid]
        axis_rollups[aid] = {
            "count": len(items),
            "total_bytes": sum(a["bytes"] for a in items),
            "potential_tokens": sum(a["est_tokens"] for a in items),
            "inline_tokens": sum(a["inline_tokens"] for a in items),
        }

    c2_inline = axis_rollups["C2"]["inline_tokens"]
    c3_pot = axis_rollups["C3"]["potential_tokens"]
    c3_in = axis_rollups["C3"]["inline_tokens"]
    pd_savings_pct = round((1.0 - (c3_in / c3_pot)) * 100.0, 1) if c3_pot > 0 else 0.0

    report = {
        "schema_version": SCHEMA_VERSION,
        "generated_at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        "workspace": safe_display_path(workspace, home),
        "ontology": ONTOLOGY_DEF,
        "suite_projects": suite_projects,
        "rosetta_stone": ROSETTA_STONE,
        "spawn_rules_matrix": SPAWN_RULES_MATRIX,
        "runtimes": runtimes,
        "corpus_axes": axis_rollups,
        "artifacts": artifacts,
        "shadow_conflicts": shadow_conflicts,
        "skill_drift": skill_drift,
        "vessel_profiles": build_vessel_profiles(),
        "spawn_simulations": build_spawn_simulations(artifacts),
        "cli_comparison": build_cli_comparison(runtimes),
        "diagnostics": diagnostics,
        "summary": {
            "total_artifacts": len(artifacts),
            "total_inline_tokens": sum(a["inline_tokens"] for a in artifacts),
            "total_potential_tokens": sum(a["est_tokens"] for a in artifacts),
            "c2_rules_budget_pct": round((c2_inline / AGY_RULES_BUDGET_TOKENS) * 100.0, 1),
            "c3_progressive_savings_pct": pd_savings_pct,
            "shadow_conflict_count": len(shadow_conflicts),
            "linked_shared_count": len(skill_drift["linked_shared"]),
            "stubbed_by_harnist_count": len(skill_drift["stubbed_by_harnist"]),
            "duplicated_identical_count": len(skill_drift["duplicated_identical"]),
            "drifted_copies_count": len(skill_drift["drifted_copies"]),
            "broken_stubs_count": len(skill_drift["broken_stubs"]),
            "vendor_builtin_variants_count": len(skill_drift["vendor_builtin_variants"]),
            "suite_repos_detected": sum(1 for s in suite_projects if s["exists"]),
            "cli_installed_count": sum(1 for k in ("claude", "agy", "codex") if runtimes[k]["installed"]),
            "zero_secret_verified": True,
            "nda_safe": False,
        },
    }

    serialized = json.dumps(report, ensure_ascii=False)
    if SECRET_KEY_PATTERNS.search(serialized):
        raise RuntimeError("Zero-Secret invariant violated: secret-like token pattern detected in scan output")
    return report


def apply_nda_anonymization(report: dict[str, Any]) -> dict[str, Any]:
    """Anonymize private local paths, private skills, and local MCP/plugin names for public Pages."""
    report["workspace"] = "~/workspace"
    report["summary"]["nda_safe"] = True

    skill_alias: dict[str, str] = {}
    mcp_alias: dict[str, str] = {}
    plugin_alias: dict[str, str] = {}

    def anon_skill(name: str) -> str:
        if name in PUBLIC_SKILL_ALLOWLIST:
            return name
        if name not in skill_alias:
            skill_alias[name] = f"skill-private-{len(skill_alias) + 1:02d}"
        return skill_alias[name]

    def anon_path(p: str, alias_name: str | None = None) -> str:
        out = re.sub(r"~/Documents/github/[^/]+/Projects", "~/workspace", p)
        out = re.sub(r"~/Documents/github", "~/repos", out)
        if alias_name:
            out = re.sub(r"/skills/[^/]+/", f"/skills/{alias_name}/", out)
        return out

    for p in report.get("suite_projects", []):
        p["path_display"] = f"~/suite/{p['id']}"

    for art in report.get("artifacts", []):
        if art["kind"] in ("skill", "harnist_stub"):
            an = anon_skill(art["name"])
            art["name"] = an
            art["path_display"] = anon_path(art["path_display"], an)
        elif art["kind"] in ("mcp_server", "mcp_lazy_bundle"):
            base = art["name"].split(" ", 1)[0]
            if base not in {"pencil", "node_repl"}:
                if base not in mcp_alias:
                    mcp_alias[base] = f"mcp-local-{len(mcp_alias) + 1:02d}"
                art["name"] = art["name"].replace(base, mcp_alias[base], 1)
            art["path_display"] = anon_path(art["path_display"])
        elif art["kind"] == "plugin":
            if not any(k in art["name"] for k in ("harnist", "foundry-doctor", "openai-codex", "harness")):
                if art["name"] not in plugin_alias:
                    plugin_alias[art["name"]] = f"plugin-local-{len(plugin_alias) + 1:02d}"
                art["name"] = plugin_alias[art["name"]]
            art["path_display"] = anon_path(art["path_display"])
        else:
            art["path_display"] = anon_path(art["path_display"])

    for bucket in ("linked_shared", "stubbed_by_harnist", "duplicated_identical", "drifted_copies"):
        for rec in report.get("skill_drift", {}).get(bucket, []):
            an = anon_skill(rec["skill_name"])
            rec["skill_name"] = an
            for e in [rec["winner"]] + rec["shadowed"]:
                e["raw_path"] = anon_path(e.get("raw_path", ""), an)
                e["path_display"] = anon_path(e.get("path_display", ""), an)

    for sim in report.get("spawn_simulations", []):
        cleaned = []
        for s in sim.get("amputated_sample", []):
            if ":" in s:
                ax, nm = s.split(":", 1)
                if ax == "C3":
                    nm = anon_skill(nm) if "@" not in nm else nm
                cleaned.append(f"{ax}:{nm}")
            else:
                cleaned.append(s)
        sim["amputated_sample"] = cleaned
    return report


def inject_html(html_path: Path, report: dict[str, Any]) -> None:
    raw = html_path.read_text(encoding="utf-8")
    payload = json.dumps(report, ensure_ascii=False).replace("</", "<\\/")
    marker_re = re.compile(r"/\*__HSO_DATA_START__\*/.*?/\*__HSO_DATA_END__\*/", re.DOTALL)
    replacement = f"/*__HSO_DATA_START__*/{payload}/*__HSO_DATA_END__*/"
    if not marker_re.search(raw):
        raise RuntimeError(f"Injection markers not found in {html_path}")
    updated = marker_re.sub(lambda _: replacement, raw, count=1)
    html_path.write_text(updated, encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="HSO v2.0 Dominic Harness Suite unified X-Ray scanner")
    parser.add_argument("--workspace", default=os.getcwd(), help="Workspace directory to probe")
    parser.add_argument("--json-out", help="Write full scan JSON to this path")
    parser.add_argument("--inject-html", help="Inject live scan JSON into offline Atlas HTML")
    parser.add_argument("--nda-safe", action="store_true", help="Anonymize private local paths and skill/MCP names for public demos")
    args = parser.parse_args(argv)

    workspace = Path(args.workspace).expanduser().resolve()
    home = Path.home().resolve()
    report = build_scan(workspace, home)
    if args.nda_safe:
        report = apply_nda_anonymization(report)

    if args.json_out:
        out_p = Path(args.json_out)
        out_p.parent.mkdir(parents=True, exist_ok=True)
        out_p.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")

    if args.inject_html:
        inject_html(Path(args.inject_html), report)

    s = report["summary"]
    print(
        f"HSO v2.0 X-Ray 완료 (nda={s['nda_safe']}) | suite={s['suite_repos_detected']}/6 | artifacts={s['total_artifacts']} | "
        f"inline={s['total_inline_tokens']:,} tok | C3_savings={s['c3_progressive_savings_pct']}% | "
        f"drift(linked={s['linked_shared_count']}, stub={s['stubbed_by_harnist_count']}, dup={s['duplicated_identical_count']}, drifted={s['drifted_copies_count']}, broken_stubs={s['broken_stubs_count']})"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
