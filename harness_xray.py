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
import plistlib
import re
import shutil
import sqlite3
import statistics
import subprocess
import sys
import tempfile
import time
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, TypedDict

SCHEMA_VERSION = "hso-v3.2"
AGY_RULE_FILE_CAP_BYTES = 24_000
AGY_RULES_BUDGET_TOKENS = 20_000


class IntegrityIssue(TypedDict):
    circuit: str
    severity: str
    item: str
    detail: str
    path_display: str


class CircuitSummary(TypedDict):
    id: str
    label_ko: str
    status: str
    checked: int
    passed: int
    warnings: int
    failures: int


class PersonalIntegrityReport(TypedDict):
    overall_status: str
    total_checks: int
    passed: int
    warnings: int
    failures: int
    circuits: list[CircuitSummary]
    issues: list[IntegrityIssue]


class XRaySummary(TypedDict, total=False):
    total_artifacts: int
    total_inline_tokens: int
    total_potential_tokens: int
    integrity_status: str
    integrity_passed: int
    integrity_warnings: int
    integrity_failures: int
    nda_safe: bool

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
    cli_sigs: dict[str, str] = {}
    for cli in ("claude", "agy", "codex"):
        bin_path = shutil.which(cli)
        if bin_path:
            try:
                rp = Path(bin_path).resolve()
                st = rp.stat()
                cli_sigs[cli] = f"{rp}|{st.st_mtime_ns}|{st.st_size}"
            except OSError:
                cli_sigs[cli] = bin_path
        else:
            cli_sigs[cli] = "missing"
    rt_cache_path = Path(tempfile.gettempdir()) / "hso-cli-runtimes-cache-v1.json"
    cached_clis: dict[str, Any] = {}
    try:
        if rt_cache_path.is_file():
            raw_c = json.loads(rt_cache_path.read_text(encoding="utf-8"))
            if isinstance(raw_c, dict) and raw_c.get("sigs") == cli_sigs and isinstance(raw_c.get("clis"), dict):
                cached_clis = raw_c["clis"]
    except Exception:
        cached_clis = {}

    if cached_clis:
        runtimes.update(cached_clis)
    else:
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
        try:
            tmp_rt = rt_cache_path.with_suffix(f".tmp.{os.getpid()}")
            tmp_rt.write_text(json.dumps({"sigs": cli_sigs, "clis": {k: runtimes[k] for k in ("claude", "agy", "codex")}}, ensure_ascii=False), encoding="utf-8")
            os.replace(tmp_rt, rt_cache_path)
        except OSError:
            pass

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


def _safe_median(values: list[float | int]) -> float:
    return round(float(statistics.median(values)), 1) if values else 0.0


def _safe_percentile(values: list[float | int], pct: float) -> float:
    if not values:
        return 0.0
    s = sorted(values)
    idx = min(len(s) - 1, max(0, int(round((pct / 100.0) * (len(s) - 1)))))
    return round(float(s[idx]), 1)


def _read_plist_version(app_path: Path) -> tuple[bool, str, str]:
    plist_p = app_path / "Contents" / "Info.plist"
    if not plist_p.is_file():
        return False, "", ""
    try:
        data = plistlib.loads(plist_p.read_bytes())
        return (
            True,
            str(data.get("CFBundleIdentifier") or ""),
            str(data.get("CFBundleShortVersionString") or data.get("CFBundleVersion") or ""),
        )
    except Exception:
        return True, "", "unreadable"


def _extract_semver(text: str) -> str:
    m = re.search(r"(\d+\.\d+\.\d+(?:[-+][A-Za-z0-9.]+)?)", text or "")
    return m.group(1) if m else ""


def _latest_subdir_version(parent: Path) -> str:
    if not parent.is_dir():
        return ""
    vers = [p.name for p in parent.iterdir() if p.is_dir() and re.match(r"^\d+\.\d+", p.name)]
    if not vers:
        return ""
    vers.sort(key=lambda v: [int(x) if x.isdigit() else x for x in re.split(r"([0-9]+)", v)])
    return vers[-1]


def probe_app_vs_cli_dissection(home: Path, runtimes: dict[str, Any]) -> dict[str, Any]:
    """Dissect macOS Desktop App bundles vs Host CLIs without exposing secrets or account IDs."""
    apps_support = home / "Library" / "Application Support"

    # 1. Anthropic: Claude.app (3 physical sub-vessels) vs host claude CLI
    cl_installed, cl_bid, cl_app_ver = _read_plist_version(Path("/Applications/Claude.app"))
    cl_sup = apps_support / "Claude"
    cl_cfg, _ = safe_read_json(cl_sup / "claude_desktop_config.json")
    cl_cfg = cl_cfg if isinstance(cl_cfg, dict) else {}
    cl_prefs = cl_cfg.get("preferences") if isinstance(cl_cfg.get("preferences"), dict) else {}
    cl_desktop_mcp_cnt = len(cl_cfg.get("mcpServers") or {}) if isinstance(cl_cfg.get("mcpServers"), dict) else 0
    cl_artifacts_installed = (cl_sup / "artifact-apps-installed.json").is_file()
    cl_vm_ver = _latest_subdir_version(cl_sup / "claude-code-vm")
    cl_code_ver = _latest_subdir_version(cl_sup / "claude-code")
    cl_trusted_cnt = len(cl_prefs.get("localAgentModeTrustedFolders") or []) if isinstance(cl_prefs.get("localAgentModeTrustedFolders"), list) else 0
    cl_remote_grants = len(cl_prefs.get("remoteSessionFolderGrants") or {}) if isinstance(cl_prefs.get("remoteSessionFolderGrants"), (dict, list)) else 0
    cl_wt_data, _ = safe_read_json(cl_sup / "git-worktrees.json")
    cl_wt_cnt = len(cl_wt_data) if isinstance(cl_wt_data, (dict, list)) else 0
    cl_host_ver = _extract_semver(runtimes.get("claude", {}).get("version", ""))
    cl_drift = "single_surface"
    if cl_code_ver and cl_host_ver:
        cl_drift = "drifted" if cl_code_ver != cl_host_ver else "synced"

    # 2. OpenAI: ChatGPT.app (com.openai.codex + bundled codex-cli + cua_node) vs host codex CLI
    oa_installed, oa_bid, oa_app_ver = _read_plist_version(Path("/Applications/ChatGPT.app"))
    oa_res = Path("/Applications/ChatGPT.app/Contents/Resources")
    oa_pkg, _ = safe_read_json(oa_res / "codex-cli" / "codex-package.json")
    oa_pkg = oa_pkg if isinstance(oa_pkg, dict) else {}
    oa_bundled_ver = str(oa_pkg.get("version") or "")
    oa_has_cua = (oa_res / "cua_node").exists()
    oa_sup = apps_support / "Codex"
    oa_has_browser_app = (oa_sup / "codex-browser-app").exists()
    oa_has_cua_receipt = (oa_sup / "computer-use-helper.receipt").exists()
    oa_has_exec_plugins = (oa_sup / "executor-plugins").exists()
    oa_host_ver = _extract_semver(runtimes.get("codex", {}).get("version", ""))
    oa_drift = "single_surface"
    if oa_bundled_ver and oa_host_ver:
        oa_drift = "drifted" if oa_bundled_ver != oa_host_ver else "synced"

    # 3. Google: Antigravity.app vs host agy CLI
    gg_installed, gg_bid, gg_app_ver = _read_plist_version(Path("/Applications/Antigravity.app"))
    gg_host_ver = _extract_semver(runtimes.get("agy", {}).get("version", ""))
    gg_brain_dir = home / ".gemini" / "antigravity-cli" / "brain"
    gg_brain_cnt = sum(1 for p in gg_brain_dir.iterdir() if p.is_dir()) if gg_brain_dir.is_dir() else 0
    gg_drift = "shared_config_dual_surface" if (gg_installed and gg_host_ver) else "single_surface"

    vendors = [
        {
            "vendor": "anthropic",
            "app_name": "Claude.app",
            "app_installed": cl_installed,
            "bundle_id": cl_bid or "com.anthropic.claudefordesktop",
            "app_version": cl_app_ver or "not_installed",
            "bundled_cli_version": cl_code_ver or "-",
            "bundled_vm_version": cl_vm_ver or "-",
            "host_cli_name": "claude",
            "host_cli_version": cl_host_ver or "not_installed",
            "binary_drift": cl_drift,
            "sub_vessels": [
                {
                    "id": "claude-desktop-chat",
                    "label": "Claude Desktop Chat",
                    "vessel": "V1",
                    "isolation": "cloud_webview + single-scope claude_desktop_config.json",
                    "observed": {
                        "desktop_mcp_servers": cl_desktop_mcp_cnt,
                        "artifact_apps_registry": cl_artifacts_installed,
                        "local_claude_md": False,
                        "lifecycle_hooks": False,
                    },
                },
                {
                    "id": "claude-cowork-vm",
                    "label": "Claude Cowork (Local VM)",
                    "vessel": "V1",
                    "isolation": f"claude-code-vm ({cl_vm_ver or 'none'}) + explicit trusted folder grants",
                    "observed": {
                        "vm_engine_version": cl_vm_ver or "-",
                        "trusted_folders_count": cl_trusted_cnt,
                        "remote_folder_grants_count": cl_remote_grants,
                        "browser_tools_enabled": bool(cl_prefs.get("coworkBrowserToolsEnabled")),
                        "scheduled_tasks_enabled": bool(cl_prefs.get("coworkScheduledTasksEnabled")),
                    },
                },
                {
                    "id": "claude-desktop-code-tab",
                    "label": "Claude Desktop Code Tab",
                    "vessel": "V2",
                    "isolation": f"embedded claude-code ({cl_code_ver or 'none'}) + managed git-worktrees",
                    "observed": {
                        "embedded_cli_version": cl_code_ver or "-",
                        "managed_worktrees_count": cl_wt_cnt,
                        "ccd_scheduled_tasks": bool(cl_prefs.get("ccdScheduledTasksEnabled")),
                    },
                },
            ],
        },
        {
            "vendor": "openai",
            "app_name": "ChatGPT.app",
            "app_installed": oa_installed,
            "bundle_id": oa_bid or "com.openai.codex",
            "app_version": oa_app_ver or "not_installed",
            "bundled_cli_version": oa_bundled_ver or "-",
            "bundled_vm_version": "-",
            "host_cli_name": "codex",
            "host_cli_version": oa_host_ver or "not_installed",
            "binary_drift": oa_drift,
            "sub_vessels": [
                {
                    "id": "chatgpt-desktop-codex",
                    "label": "ChatGPT / Codex Desktop App",
                    "vessel": "V2",
                    "isolation": f"bundle={oa_bid or 'com.openai.codex'} + bundled codex-cli ({oa_bundled_ver or 'none'}) + app-server",
                    "observed": {
                        "bundled_codex_version": oa_bundled_ver or "-",
                        "bundled_target": str(oa_pkg.get("target") or "-"),
                        "cua_node_bundled": oa_has_cua,
                        "codex_browser_app": oa_has_browser_app,
                        "computer_use_helper": oa_has_cua_receipt,
                        "executor_plugins": oa_has_exec_plugins,
                    },
                },
            ],
        },
        {
            "vendor": "google",
            "app_name": "Antigravity.app",
            "app_installed": gg_installed,
            "bundle_id": gg_bid or "com.google.antigravity",
            "app_version": gg_app_ver or "not_installed",
            "bundled_cli_version": "-",
            "bundled_vm_version": "-",
            "host_cli_name": "agy",
            "host_cli_version": gg_host_ver or "not_installed",
            "binary_drift": gg_drift,
            "sub_vessels": [
                {
                    "id": "antigravity-ide-app",
                    "label": "Antigravity IDE App",
                    "vessel": "V2",
                    "isolation": "IDE GUI + shared ~/.gemini/config + brain artifact ledger",
                    "observed": {
                        "app_version": gg_app_ver or "-",
                        "shared_brain_conversations": gg_brain_cnt,
                        "shared_rules_and_hooks": True,
                    },
                },
            ],
        },
    ]

    dimension_matrix = [
        {
            "axis": "C1 · 프롬프트·절단 통제",
            "desktop_app": "벤더 기본 시스템 프롬프트·계정 메모리 잠금. --bare / --safe-mode 절단 불가.",
            "sovereign_cli": "claude --system-prompt, --system-prompt-snapshot, --bare, --safe-mode / codex -c 오버라이드.",
            "local_proof": f"claude host={cl_host_ver or '-'} ({runtimes.get('claude', {}).get('flag_count', 0)} flags) vs Claude.app embedded={cl_code_ver or '-'}",
        },
        {
            "axis": "C2 · CWD 지시 파일 조립",
            "desktop_app": "일반 채팅은 로컬 규칙 미탐색; Cowork/워크스페이스는 승인 폴더 단위로 고정.",
            "sovereign_cli": "시작 CWD 기준 상향·하향 조립 (Codex 32KiB AGENTS.md, Claude --setting-sources, AGY 20k 예산 강등).",
            "local_proof": f"Claude Cowork trusted_folders={cl_trusted_cnt}, remote_grants={cl_remote_grants}",
        },
        {
            "axis": "C3/C4 · MCP·감각 표면",
            "desktop_app": "단일 사용자 claude_desktop_config.json MCP + 앱 전용 Computer Use(cua_node)·브라우저·아티팩트 UI.",
            "sovereign_cli": "레포별 .mcp.json 커밋 공유 + --strict-mcp-config / --allowedTools 세션별 도구 잠금.",
            "local_proof": f"Claude Desktop MCP={cl_desktop_mcp_cnt}, ChatGPT cua_node={oa_has_cua}, browser_app={oa_has_browser_app}",
        },
        {
            "axis": "C6 · 실행 격리·샌드박스",
            "desktop_app": "Cowork 격리 VM(claude-code-vm) 또는 관리 워크트리(git-worktrees.json) + 시각적 diff 승인.",
            "sovereign_cli": "호스트 셸 환경 승계 + macOS Seatbelt(codex sandbox) / prefix_rule / claude --restricted.",
            "local_proof": f"claude-code-vm={cl_vm_ver or '-'}, managed_worktrees={cl_wt_cnt}, codex bundled={oa_bundled_ver or '-'} vs host={oa_host_ver or '-'}",
        },
        {
            "axis": "C7 · 훅·헤드리스 파이프",
            "desktop_app": "일반 채팅·Cowork에 사용자 라이프사이클 훅·stream-json 무인 파이프 미노출.",
            "sovereign_cli": "Claude 10종 / AGY 6종 / Codex 4종 훅 + claude -p stream-json/--json-schema, codex exec.",
            "local_proof": f"Host CLIs installed={sum(1 for k in ('claude','agy','codex') if runtimes.get(k,{}).get('installed'))}/3",
        },
    ]

    return {
        "vendors": vendors,
        "binary_drift_count": sum(1 for v in vendors if v["binary_drift"] == "drifted"),
        "dimension_matrix": dimension_matrix,
    }


def _classify_codex_sandbox(raw_policy: str) -> tuple[str, list[str]]:
    """Normalize Codex sandbox_policy JSON without retaining any raw /Users/... paths."""
    if not raw_policy:
        return "unknown", []
    try:
        obj = json.loads(raw_policy)
    except Exception:
        return "unparsed", []
    ptype = str(obj.get("type") or "unknown")
    if ptype == "disabled":
        return "disabled", []
    fs = obj.get("file_system") if isinstance(obj.get("file_system"), dict) else {}
    entries = fs.get("entries") if isinstance(fs.get("entries"), list) else []
    write_paths: list[str] = []
    protected_dots: set[str] = set()
    for ent in entries:
        if not isinstance(ent, dict):
            continue
        acc = str(ent.get("access") or "")
        pobj = ent.get("path") if isinstance(ent.get("path"), dict) else {}
        if pobj.get("type") == "path":
            pval = str(pobj.get("path") or "")
            if acc == "write":
                write_paths.append(pval)
            elif acc == "read":
                for dot in (".git", ".agents", ".codex", ".aws"):
                    if pval.endswith(f"/{dot}") or pval.endswith(dot):
                        protected_dots.add(dot)
    if not write_paths:
        return "managed_readonly", sorted(protected_dots)
    if any(re.match(r"^/Users/[^/]+/?$", wp) for wp in write_paths):
        return "managed_home_write", sorted(protected_dots)
    return "managed_workspace_write", sorted(protected_dots)


def probe_empirical_s3_s4(home: Path, max_trace_files: int = 300) -> dict[str, Any]:
    """Mine real S3 (Exposed) and S4 (Used) evidence from Claude lens/projects, Codex SQLite/sessions, and AGY transcripts."""
    skill_calls: dict[str, Counter[str]] = defaultdict(Counter)
    skill_contexts: dict[str, set[str]] = defaultdict(set)
    mcp_calls: dict[str, Counter[str]] = defaultdict(Counter)
    mcp_contexts: dict[str, set[str]] = defaultdict(set)

    # Per-file (path, mtime_ns, size) incremental cache stored in OS tempdir (never pollutes synthetic test homes)
    cache_path = Path(tempfile.gettempdir()) / f"hso-trace-cache-v1-{hashlib.sha256(str(home).encode()).hexdigest()[:12]}.json"
    trace_cache: dict[str, Any] = {}
    try:
        if cache_path.is_file():
            loaded = json.loads(cache_path.read_text(encoding="utf-8"))
            if isinstance(loaded, dict):
                trace_cache = loaded
    except Exception:
        trace_cache = {}
    new_cache: dict[str, Any] = {}
    cache_dirty = False

    def _file_sig(p: Path) -> str | None:
        try:
            st = p.stat()
            return f"{p}|{st.st_mtime_ns}|{st.st_size}"
        except OSError:
            return None

    # --- 1. Claude Code: ~/.claude/lens/*.jsonl (S3) + ~/.claude/projects/*/*.jsonl (S4) ---
    lens_dir = home / ".claude" / "lens"
    lens_all = sorted(lens_dir.glob("*.jsonl"), key=lambda p: p.stat().st_mtime, reverse=True) if lens_dir.is_dir() else []
    lens_sampled = lens_all[:max_trace_files]
    lens_first_turn_tokens: list[int] = []
    lens_cache_hit_pcts: list[float] = []
    lens_ttft_ms: list[float] = []
    lens_attach_chars: dict[str, list[int]] = defaultdict(list)
    lens_interactive = 0
    lens_headless = 0
    lens_models: Counter[str] = Counter()
    lens_total_cost = 0.0

    for lf in lens_sampled:
        fsig = _file_sig(lf)
        cached = trace_cache.get(fsig) if fsig else None
        if isinstance(cached, dict) and cached.get("k") == "lens":
            new_cache[fsig] = cached  # type: ignore[index]
            lens_interactive += int(cached.get("inter") or 0)
            lens_headless += int(cached.get("head") or 0)
            for mk, mv in (cached.get("models") or {}).items():
                lens_models[mk] += int(mv)
            if cached.get("tok") is not None:
                lens_first_turn_tokens.append(int(cached["tok"]))
            if cached.get("ch") is not None:
                lens_cache_hit_pcts.append(float(cached["ch"]))
            if cached.get("ttft") is not None:
                lens_ttft_ms.append(float(cached["ttft"]))
            for ak, av in (cached.get("att") or {}).items():
                lens_attach_chars[ak].extend(av)
            lens_total_cost += float(cached.get("cost") or 0.0)
            continue

        got_first_step = False
        f_inter = f_head = 0
        f_models: Counter[str] = Counter()
        f_tok: int | None = None
        f_ch: float | None = None
        f_ttft: float | None = None
        f_att: dict[str, list[int]] = defaultdict(list)
        f_cost = 0.0
        try:
            with lf.open("r", encoding="utf-8", errors="ignore") as fp:
                for ln in fp:
                    if '"kind":"session"' in ln or '"kind": "session"' in ln:
                        try:
                            o = json.loads(ln)
                            if o.get("interactive"):
                                f_inter += 1
                            else:
                                f_head += 1
                            if o.get("model"):
                                f_models[str(o["model"])] += 1
                        except Exception:
                            pass
                    elif '"kind":"attachment"' in ln or '"kind": "attachment"' in ln:
                        try:
                            o = json.loads(ln)
                            atype = str(o.get("type") or "other")
                            ch = int(o.get("chars") or 0)
                            if ch > 0:
                                f_att[atype].append(ch)
                        except Exception:
                            pass
                    elif not got_first_step and ('"kind":"step"' in ln or '"kind": "step"' in ln):
                        try:
                            o = json.loads(ln)
                            if int(o.get("index") or 0) == 0:
                                got_first_step = True
                                inp = int(o.get("input") or 0)
                                cr = int(o.get("cacheRead") or 0)
                                cw = int(o.get("cacheWrite") or 0)
                                tot = inp + cr + cw
                                if tot > 0:
                                    f_tok = tot
                                    f_ch = round((cr / tot) * 100.0, 1)
                                ttft = float(o.get("ttft") or 0)
                                if ttft > 0:
                                    f_ttft = ttft
                        except Exception:
                            pass
                    elif '"kind":"cost"' in ln or '"kind": "cost"' in ln:
                        try:
                            o = json.loads(ln)
                            f_cost += float(o.get("usd") or 0.0)
                        except Exception:
                            pass
        except Exception:
            continue
        lens_interactive += f_inter
        lens_headless += f_head
        for mk, mv in f_models.items():
            lens_models[mk] += mv
        if f_tok is not None:
            lens_first_turn_tokens.append(f_tok)
        if f_ch is not None:
            lens_cache_hit_pcts.append(f_ch)
        if f_ttft is not None:
            lens_ttft_ms.append(f_ttft)
        for ak, av in f_att.items():
            lens_attach_chars[ak].extend(av)
        lens_total_cost += f_cost
        if fsig:
            new_cache[fsig] = {
                "k": "lens",
                "inter": f_inter,
                "head": f_head,
                "models": dict(f_models),
                "tok": f_tok,
                "ch": f_ch,
                "ttft": f_ttft,
                "att": dict(f_att),
                "cost": f_cost,
            }
            cache_dirty = True

    c_proj_dir = home / ".claude" / "projects"
    c_proj_files = sorted(c_proj_dir.glob("*/*.jsonl"), key=lambda p: p.stat().st_mtime, reverse=True) if c_proj_dir.is_dir() else []
    c_proj_sampled = c_proj_files[:max_trace_files]
    c_shape_hashes: set[str] = set()
    c_tool_counts: Counter[str] = Counter()
    for pf in c_proj_sampled:
        proj_slug = f"claude:{pf.parent.name}"
        fsig = _file_sig(pf)
        cached = trace_cache.get(fsig) if fsig else None
        if isinstance(cached, dict) and cached.get("k") == "cproj":
            new_cache[fsig] = cached  # type: ignore[index]
            c_shape_hashes.update(cached.get("shapes") or [])
            for tn, cnt in (cached.get("tools") or {}).items():
                c_tool_counts[tn] += int(cnt)
            for sn, cnt in (cached.get("skills") or {}).items():
                skill_calls[sn]["claude"] += int(cnt)
                skill_contexts[sn].add(proj_slug)
            for srv, cnt in (cached.get("mcps") or {}).items():
                mcp_calls[srv]["claude"] += int(cnt)
                mcp_contexts[srv].add(proj_slug)
            continue

        f_shapes: set[str] = set()
        f_tools: Counter[str] = Counter()
        f_skills: Counter[str] = Counter()
        f_mcps: Counter[str] = Counter()
        try:
            with pf.open("rb") as fp:
                for bln in fp:
                    head = bln[:400]
                    if b'"api-request-shape"' in head:
                        try:
                            o = json.loads(bln)
                            if o.get("shapeHash"):
                                f_shapes.add(str(o["shapeHash"]))
                        except Exception:
                            pass
                    elif (b'"role":"assistant"' in head or b'"role": "assistant"' in head) and b'"tool_use"' in bln:
                        try:
                            o = json.loads(bln)
                            msg = o.get("message")
                            if not isinstance(msg, dict):
                                continue
                            content = msg.get("content")
                            if not isinstance(content, list):
                                continue
                            for blk in content:
                                if not isinstance(blk, dict) or blk.get("type") != "tool_use":
                                    continue
                                tname = str(blk.get("name") or "")
                                if not tname:
                                    continue
                                f_tools[tname] += 1
                                if tname == "Skill":
                                    inp = blk.get("input") or {}
                                    sn = str(inp.get("skill") or inp.get("name") or "").strip().lstrip("/")
                                    if sn:
                                        f_skills[sn] += 1
                                elif tname.startswith("mcp__"):
                                    parts = tname.split("__")
                                    srv = parts[1] if len(parts) >= 2 else tname
                                    f_mcps[srv] += 1
                        except Exception:
                            pass
        except Exception:
            continue
        c_shape_hashes.update(f_shapes)
        for tn, cnt in f_tools.items():
            c_tool_counts[tn] += cnt
        for sn, cnt in f_skills.items():
            skill_calls[sn]["claude"] += cnt
            skill_contexts[sn].add(proj_slug)
        for srv, cnt in f_mcps.items():
            mcp_calls[srv]["claude"] += cnt
            mcp_contexts[srv].add(proj_slug)
        if fsig:
            new_cache[fsig] = {
                "k": "cproj",
                "shapes": sorted(f_shapes),
                "tools": dict(f_tools),
                "skills": dict(f_skills),
                "mcps": dict(f_mcps),
            }
            cache_dirty = True

    lens_attach_medians = {k: int(_safe_median(v)) for k, v in sorted(lens_attach_chars.items())}
    claude_emp = {
        "lens_files_total": len(lens_all),
        "lens_files_sampled": len(lens_sampled),
        "project_sessions_total": len(c_proj_files),
        "project_sessions_sampled": len(c_proj_sampled),
        "interactive_sessions": lens_interactive,
        "headless_or_subagent_sessions": lens_headless,
        "first_turn_tokens_median": int(_safe_median(lens_first_turn_tokens)),
        "first_turn_tokens_p90": int(_safe_percentile(lens_first_turn_tokens, 90)),
        "cache_hit_pct_median": _safe_median(lens_cache_hit_pcts),
        "ttft_ms_median": int(_safe_median(lens_ttft_ms)),
        "sampled_cost_usd": round(lens_total_cost, 2),
        "attachment_chars_median": lens_attach_medians,
        "distinct_api_shapes": len(c_shape_hashes),
        "top_tools": [{"name": k, "calls": v} for k, v in c_tool_counts.most_common(10) if not k.startswith("mcp__")],
        "top_models": [{"model": k, "sessions": v} for k, v in lens_models.most_common(5)],
    }

    # --- 2. OpenAI Codex: state_5.sqlite + goals_1.sqlite + sessions/**/*.jsonl ---
    codex_dir = home / ".codex"
    cx_threads_total = 0
    cx_by_source: Counter[str] = Counter()
    cx_surface_sandbox: Counter[tuple[str, str, str]] = Counter()
    cx_protected_dots: Counter[str] = Counter()
    cx_spawn_edges_total = 0
    cx_spawn_edges_status: Counter[str] = Counter()
    state_db = codex_dir / "state_5.sqlite"
    if state_db.is_file():
        try:
            con = sqlite3.connect(f"file:{state_db}?mode=ro", uri=True, timeout=1.0)
            cx_threads_total = int(con.execute("SELECT count(*) FROM threads").fetchone()[0])
            for src, sb_raw, app_mode, cnt in con.execute(
                "SELECT source, sandbox_policy, approval_mode, count(*) FROM threads GROUP BY 1,2,3"
            ).fetchall():
                s_key = str(src or "unknown")
                if s_key.startswith("{"):
                    s_key = "subagent_spawn" if "subagent" in s_key else "structured_source"
                sb_cat, dots = _classify_codex_sandbox(str(sb_raw or ""))
                a_key = str(app_mode or "unknown")
                n = int(cnt)
                cx_by_source[s_key] += n
                cx_surface_sandbox[(s_key, sb_cat, a_key)] += n
                for d in dots:
                    cx_protected_dots[d] += n
            for st, cnt in con.execute("SELECT status, count(*) FROM thread_spawn_edges GROUP BY 1").fetchall():
                cx_spawn_edges_total += int(cnt)
                cx_spawn_edges_status[str(st or "unknown")] += int(cnt)
            con.close()
        except Exception:
            pass

    cx_goals_count = 0
    cx_goals_tokens = 0
    goals_db = codex_dir / "goals_1.sqlite"
    if goals_db.is_file():
        try:
            con = sqlite3.connect(f"file:{goals_db}?mode=ro", uri=True, timeout=1.0)
            row = con.execute("SELECT count(*), coalesce(sum(tokens_used), 0) FROM thread_goals").fetchone()
            if row:
                cx_goals_count = int(row[0] or 0)
                cx_goals_tokens = int(row[1] or 0)
            con.close()
        except Exception:
            pass

    cx_sess_dir = codex_dir / "sessions"
    cx_sess_all = sorted(cx_sess_dir.rglob("*.jsonl"), key=lambda p: p.stat().st_mtime, reverse=True) if cx_sess_dir.is_dir() else []
    cx_sess_sampled = cx_sess_all[:max_trace_files]
    cx_originators: Counter[str] = Counter()
    cx_cli_versions: Counter[str] = Counter()
    cx_ctx_windows: list[int] = []
    cx_exposed_tools_counts: list[int] = []
    skill_path_re = re.compile(r"/skills/([A-Za-z0-9_.-]+)/SKILL\.md")

    for sf in cx_sess_sampled:
        s_ctx = f"codex:{sf.stem}"
        fsig = _file_sig(sf)
        cached = trace_cache.get(fsig) if fsig else None
        if isinstance(cached, dict) and cached.get("k") == "cxsess":
            new_cache[fsig] = cached  # type: ignore[index]
            for k, v in (cached.get("orig") or {}).items():
                cx_originators[k] += int(v)
            for k, v in (cached.get("ver") or {}).items():
                cx_cli_versions[k] += int(v)
            cx_ctx_windows.extend(cached.get("cw") or [])
            cx_exposed_tools_counts.extend(cached.get("tools_cnt") or [])
            for m, cnt in (cached.get("skills") or {}).items():
                skill_calls[m]["codex"] += int(cnt)
                skill_contexts[m].add(s_ctx)
            continue

        f_orig: Counter[str] = Counter()
        f_ver: Counter[str] = Counter()
        f_cw: list[int] = []
        f_tools_cnt: list[int] = []
        f_skills: Counter[str] = Counter()
        try:
            with sf.open("r", encoding="utf-8", errors="ignore") as fp:
                for ln in fp:
                    head = ln[:450]
                    if '"session_meta"' in head:
                        try:
                            p = json.loads(ln).get("payload") or {}
                            if p.get("originator"):
                                f_orig[str(p["originator"])] += 1
                            if p.get("cli_version"):
                                f_ver[str(p["cli_version"])] += 1
                        except Exception:
                            pass
                    elif '"model_context_window"' in head:
                        try:
                            p = json.loads(ln).get("payload") or {}
                            cw = int(p.get("model_context_window") or 0)
                            if cw > 0:
                                f_cw.append(cw)
                        except Exception:
                            pass
                    elif '"response_item"' in head and '"tools":' in ln[:4096]:
                        try:
                            p = json.loads(ln).get("payload") or {}
                            if isinstance(p.get("tools"), list):
                                f_tools_cnt.append(len(p["tools"]))
                        except Exception:
                            pass
                    if "SKILL.md" in ln:
                        for m in skill_path_re.findall(ln):
                            f_skills[m] += 1
        except Exception:
            continue
        for k, v in f_orig.items():
            cx_originators[k] += v
        for k, v in f_ver.items():
            cx_cli_versions[k] += v
        cx_ctx_windows.extend(f_cw)
        cx_exposed_tools_counts.extend(f_tools_cnt)
        for m, cnt in f_skills.items():
            skill_calls[m]["codex"] += cnt
            skill_contexts[m].add(s_ctx)
        if fsig:
            new_cache[fsig] = {
                "k": "cxsess",
                "orig": dict(f_orig),
                "ver": dict(f_ver),
                "cw": f_cw,
                "tools_cnt": f_tools_cnt,
                "skills": dict(f_skills),
            }
            cache_dirty = True

    cx_ctx_med = int(_safe_median(cx_ctx_windows))
    codex_emp = {
        "sqlite_threads_total": cx_threads_total,
        "threads_by_source": [{"source": k, "threads": v} for k, v in cx_by_source.most_common(8)],
        "surface_sandbox_matrix": [
            {"source": s, "sandbox": sb, "approval": ap, "threads": cnt}
            for (s, sb, ap), cnt in cx_surface_sandbox.most_common(12)
        ],
        "protected_dot_dirs": dict(cx_protected_dots.most_common(6)),
        "spawn_edges_total": cx_spawn_edges_total,
        "spawn_edges_by_status": dict(cx_spawn_edges_status),
        "goals_count": cx_goals_count,
        "goals_tokens_used": cx_goals_tokens,
        "session_rollouts_total": len(cx_sess_all),
        "session_rollouts_sampled": len(cx_sess_sampled),
        "originators": [{"originator": k, "sessions": v} for k, v in cx_originators.most_common(6)],
        "cli_versions_seen": [{"version": k, "sessions": v} for k, v in cx_cli_versions.most_common(5)],
        "context_window_median": cx_ctx_med,
        "skill_budget_2pct_tokens": int(round(cx_ctx_med * 0.02)) if cx_ctx_med else 0,
        "exposed_tools_median": int(_safe_median(cx_exposed_tools_counts)),
    }

    # --- 3. Google Antigravity: brain/*/.system_generated/logs/transcript.jsonl ---
    agy_brain = home / ".gemini" / "antigravity-cli" / "brain"
    agy_all = sorted(agy_brain.glob("*/.system_generated/logs/transcript.jsonl"), key=lambda p: p.stat().st_mtime, reverse=True) if agy_brain.is_dir() else []
    agy_sampled = agy_all[:max_trace_files]
    agy_planner_steps = 0
    agy_other_steps = 0
    agy_subagent_spawns = 0
    agy_workflow_runs = 0
    agy_swarm_calls = 0
    mcp_srv_re = re.compile(r'"ServerName"\s*:\s*"([^"]+)"')

    for af in agy_sampled:
        b_ctx = f"agy:{af.parent.parent.parent.name}"
        fsig = _file_sig(af)
        cached = trace_cache.get(fsig) if fsig else None
        if isinstance(cached, dict) and cached.get("k") == "agy":
            new_cache[fsig] = cached  # type: ignore[index]
            agy_planner_steps += int(cached.get("planner") or 0)
            agy_other_steps += int(cached.get("other") or 0)
            agy_subagent_spawns += int(cached.get("spawns") or 0)
            agy_workflow_runs += int(cached.get("workflows") or 0)
            agy_swarm_calls += int(cached.get("swarms") or 0)
            for m, cnt in (cached.get("skills") or {}).items():
                skill_calls[m]["agy"] += int(cnt)
                skill_contexts[m].add(b_ctx)
            for srv, cnt in (cached.get("mcps") or {}).items():
                mcp_calls[srv]["agy"] += int(cnt)
                mcp_contexts[srv].add(b_ctx)
            continue

        p_s = o_s = sp_s = wf_s = sw_s = 0
        f_skills = Counter()
        f_mcps = Counter()
        try:
            with af.open("r", encoding="utf-8", errors="ignore") as fp:
                for ln in fp:
                    if '"PLANNER_RESPONSE"' in ln:
                        p_s += 1
                    elif '"USER_INPUT"' not in ln:
                        o_s += 1
                    if "SKILL.md" in ln:
                        for m in skill_path_re.findall(ln):
                            f_skills[m] += 1
                    if "call_mcp_tool" in ln:
                        for srv in mcp_srv_re.findall(ln):
                            f_mcps[srv] += 1
                    if "invoke_subagent" in ln:
                        sp_s += ln.count("invoke_subagent")
                    if "run_workflow" in ln:
                        wf_s += ln.count("run_workflow")
                    if '"swarm"' in ln:
                        sw_s += 1
        except Exception:
            continue
        agy_planner_steps += p_s
        agy_other_steps += o_s
        agy_subagent_spawns += sp_s
        agy_workflow_runs += wf_s
        agy_swarm_calls += sw_s
        for m, cnt in f_skills.items():
            skill_calls[m]["agy"] += cnt
            skill_contexts[m].add(b_ctx)
        for srv, cnt in f_mcps.items():
            mcp_calls[srv]["agy"] += cnt
            mcp_contexts[srv].add(b_ctx)
        if fsig:
            new_cache[fsig] = {
                "k": "agy",
                "planner": p_s,
                "other": o_s,
                "spawns": sp_s,
                "workflows": wf_s,
                "swarms": sw_s,
                "skills": dict(f_skills),
                "mcps": dict(f_mcps),
            }
            cache_dirty = True

    if cache_dirty and new_cache:
        try:
            tmp_c = cache_path.with_suffix(f".tmp.{os.getpid()}")
            tmp_c.write_text(json.dumps(new_cache, ensure_ascii=False), encoding="utf-8")
            os.replace(tmp_c, cache_path)
        except OSError:
            pass

    agy_emp = {
        "transcripts_total": len(agy_all),
        "transcripts_sampled": len(agy_sampled),
        "planner_steps": agy_planner_steps,
        "non_planner_steps": agy_other_steps,
        "subagent_spawns_observed": agy_subagent_spawns,
        "workflow_runs_observed": agy_workflow_runs,
        "swarm_steps_observed": agy_swarm_calls,
    }

    skill_index: dict[str, dict[str, Any]] = {}
    for sn, ctrs in sorted(skill_calls.items()):
        skill_index[sn] = {
            "calls_total": sum(ctrs.values()),
            "by_runtime": dict(ctrs),
            "runtimes_used": sorted(ctrs.keys()),
            "projects_or_brains": len(skill_contexts[sn]),
        }

    mcp_index: dict[str, dict[str, Any]] = {}
    for mn, ctrs in sorted(mcp_calls.items()):
        mcp_index[mn] = {
            "calls_total": sum(ctrs.values()),
            "by_runtime": dict(ctrs),
            "runtimes_used": sorted(ctrs.keys()),
            "projects_or_brains": len(mcp_contexts[mn]),
        }

    top_skills = [
        {"name": k, **v}
        for k, v in sorted(skill_index.items(), key=lambda kv: kv[1]["calls_total"], reverse=True)[:25]
    ]
    top_mcps = [
        {"name": k, **v}
        for k, v in sorted(mcp_index.items(), key=lambda kv: kv[1]["calls_total"], reverse=True)[:15]
    ]

    return {
        "max_trace_files_per_runtime": max_trace_files,
        "claude": claude_emp,
        "codex": codex_emp,
        "agy": agy_emp,
        "top_skills": top_skills,
        "top_mcps": top_mcps,
        "_skill_index": skill_index,
        "_mcp_index": mcp_index,
    }


def collect_artifacts(
    workspace: Path,
    home: Path,
    empirical: dict[str, Any],
) -> tuple[list[dict[str, Any]], list[dict[str, Any]], dict[str, list[dict[str, Any]]], list[str]]:
    artifacts: list[dict[str, Any]] = []
    diagnostics: list[str] = []
    idx = 0
    skill_idx: dict[str, dict[str, Any]] = empirical.get("_skill_index") or {}
    mcp_idx: dict[str, dict[str, Any]] = empirical.get("_mcp_index") or {}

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
        evidence_tier: str = "static_derived",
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
            "evidence_tier": evidence_tier,
        }
        if extra:
            item["meta"] = extra
        artifacts.append(item)

    # C1: Vendor Core — empirical from lens / codex sessions when observed, tagged honestly if fallback
    cl_emp = empirical.get("claude") or {}
    agy_emp = empirical.get("agy") or {}
    cx_emp = empirical.get("codex") or {}
    rt_live = {
        "claude": (
            int(cl_emp.get("lens_files_total") or 0) > 0
            or int(cl_emp.get("first_turn_tokens_median") or 0) > 0
            or (home / ".claude" / "history.jsonl").is_file()
        ),
        "agy": (
            int(agy_emp.get("transcripts_total") or 0) > 0
            or (home / ".gemini" / "antigravity-cli" / "history.jsonl").is_file()
        ),
        "codex": (
            int(cx_emp.get("sqlite_threads_total") or 0) > 0
            or (home / ".codex" / "logs_2.sqlite").is_file()
        ),
    }
    rt_live["shared"] = any(rt_live.values())
    rt_live["harnist"] = rt_live["claude"]

    cl_lens_med = int(cl_emp.get("first_turn_tokens_median") or 0)
    cl_attach_med = cl_emp.get("attachment_chars_median") or {}
    first_turn_attach_keys = (
        "instructions", "skill_listing", "mcp_instructions_delta", "agent_listing_delta",
        "environment", "session_context", "hook_additional_context", "deferred_tools_delta", "model", "date",
    )
    cl_attach_tok = est_tokens_from_bytes(sum(int(cl_attach_med.get(k, 0)) for k in first_turn_attach_keys))
    if cl_lens_med > 0:
        cl_base_tok = max(1200, cl_lens_med - cl_attach_tok)
        add_art(
            "C1", "claude", "vendor", "vendor_core",
            f"Claude Code Base Prefix (lens median across {cl_emp.get('lens_files_sampled', 0)} traces)",
            None, int(cl_base_tok * 3.4), "always_on", inline_tokens=cl_base_tok,
            epistemic_state="S4" if rt_live["claude"] else "S3", evidence_tier="empirical_observed",
            extra={"lens_first_turn_median": cl_lens_med, "cache_hit_pct": cl_emp.get("cache_hit_pct_median")},
        )
    else:
        add_art("C1", "claude", "vendor", "vendor_core", "Claude Code Base Prompt + Snapshot Policy", None, 22_000, "always_on", epistemic_state="S4" if rt_live["claude"] else "S3", evidence_tier="heuristic_fallback")

    add_art(
        "C1", "agy", "vendor", "vendor_core",
        f"Antigravity Core + Plan/Execute ({agy_emp.get('transcripts_total', 0)} brains)",
        None, 26_000, "always_on", epistemic_state="S4" if rt_live["agy"] else "S3",
        evidence_tier="heuristic_fallback",
        extra={"transcripts_total": agy_emp.get("transcripts_total", 0)},
    )
    cx_tools_med = int(cx_emp.get("exposed_tools_median") or 0)
    add_art(
        "C1", "codex", "vendor", "vendor_core",
        f"Codex CLI Core ({cx_emp.get('sqlite_threads_total', 0)} threads, {cx_tools_med} tools/turn)",
        None, 18_000, "always_on", epistemic_state="S4" if rt_live["codex"] else "S3",
        evidence_tier="empirical_observed" if cx_emp.get("sqlite_threads_total", 0) > 0 else "heuristic_fallback",
        extra={"context_window_median": cx_emp.get("context_window_median", 0), "exposed_tools_median": cx_tools_med},
    )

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
        add_art("C2", rt, scope, "directive_rule", p.name if scope != "plugin" else f"{p.parent.parent.name}/{p.name}", p, sz, "always_on", epistemic_state="S4" if rt_live.get(rt) else "S3", extra={"exceeds_24kb_cap": sz > AGY_RULE_FILE_CAP_BYTES})

    # Pre-load user diet config (Claude skillOverrides + AGY skills.json exclude)
    _cl_cfg, _ = safe_read_json(home / ".claude" / "settings.json")
    _cl_overrides = (_cl_cfg.get("skillOverrides") or {}) if isinstance(_cl_cfg, dict) and isinstance(_cl_cfg.get("skillOverrides"), dict) else {}
    _agy_cfg, _ = safe_read_json(home / ".gemini" / "config" / "skills.json")
    _agy_excludes: set[str] = set()
    if isinstance(_agy_cfg, dict) and isinstance(_agy_cfg.get("entries"), list):
        for _ent in _agy_cfg["entries"]:
            if isinstance(_ent, dict) and isinstance(_ent.get("exclude"), list):
                _agy_excludes.update(str(x) for x in _ent["exclude"])

    # C3: Progressive Skills & SHA-256 Drift Classification (harness-map v2.0 vocabulary)
    skill_roots: list[tuple[int, str, str, Path]] = [
        (1, "workspace", "shared", workspace / ".agents" / "skills"),
        (2, "user_shared", "shared", home / ".agents" / "skills"),
        (3, "user_codex", "codex", home / ".codex" / "skills"),
        (4, "user_claude", "claude", home / ".claude" / "skills"),
        (5, "user_gemini", "agy", home / ".gemini" / "skills"),
        (6, "plugin_gemini", "agy", home / ".gemini" / "config" / "plugins"),
        (7, "builtin_codex", "codex", home / ".codex" / "skills" / ".system"),
        (8, "builtin_agy", "agy", home / ".gemini" / "antigravity-cli" / "builtin" / "skills"),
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
            uinfo = skill_idx.get(sname) or {"calls_total": 0, "runtimes_used": [], "projects_or_brains": 0}
            calls_tot = int(uinfo["calls_total"])
            p_cnt = int(uinfo["projects_or_brains"])
            is_cfg_slimmed = (
                scope not in ("builtin_agy", "builtin_codex")
                and _cl_overrides.get(sname) == "name-only"
                and sname in _agy_excludes
            )
            if is_cfg_slimmed:
                meta_tok = min(meta_tok, 12)
            if is_stub or (is_cfg_slimmed and calls_tot == 0):
                verdict = "stubbed"
                ep_st = "S1" if is_stub else "S2"
            elif calls_tot > 0:
                verdict = "common" if (p_cnt >= 3 or calls_tot >= 5) else "narrow"
                ep_st = "S4"
            else:
                verdict = "unused_observed"
                ep_st = "S3" if meta_tok > 0 else "S2"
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
                epistemic_state=ep_st,
                evidence_tier="empirical_observed" if calls_tot > 0 else "static_derived",
                extra={
                    "priority_rank": prio,
                    "sha256": digest,
                    "is_stub": is_stub,
                    "stub_valid": stub_valid,
                    "s4_usage": {
                        "calls_total": calls_tot,
                        "by_runtime": dict(uinfo.get("by_runtime") or {}),
                        "runtimes_used": uinfo["runtimes_used"],
                        "projects_or_brains": p_cnt,
                        "diet_verdict": verdict,
                    },
                },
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

    # C3b: Global declarative subagents (~/.claude/agents) & slash commands (~/.claude/commands)
    claude_agents_dir = home / ".claude" / "agents"
    if claude_agents_dir.is_dir():
        for af in sorted(claude_agents_dir.glob("*.md")):
            try:
                atxt = af.read_text(encoding="utf-8", errors="ignore")
                asz = af.stat().st_size
            except OSError:
                continue
            is_ocx = "<!-- generated-by: opencodex -->" in atxt
            akind = "opencodex_proxy_shim" if is_ocx else "declarative_subagent"
            add_art("C3", "claude", "user_claude", akind, af.stem, af, asz, "progressive", inline_tokens=max(12, len(atxt[:300].encode("utf-8")) // 4), epistemic_state="S2")

    claude_cmds_dir = home / ".claude" / "commands"
    if claude_cmds_dir.is_dir():
        for cf in sorted(claude_cmds_dir.glob("*.md")):
            try:
                csz = cf.stat().st_size
            except OSError:
                continue
            add_art("C3", "claude", "user_claude", "slash_command", f"/{cf.stem}", cf, csz, "progressive", inline_tokens=18, epistemic_state="S2")

    # C4: MCP & Tools
    for rt, scope, mp, key in (
        ("claude", "global", home / ".claude.json", "mcpServers"),
        ("agy", "global", home / ".gemini" / "config" / "mcp_config.json", "mcpServers"),
        ("shared", "workspace", workspace / ".mcp.json", "mcpServers"),
        ("claude_desktop", "desktop", home / "Library" / "Application Support" / "Claude" / "claude_desktop_config.json", "mcpServers"),
    ):
        data, merr = safe_read_json(mp)
        if merr and merr != "missing":
            diagnostics.append(f"{safe_display_path(mp, home)}: {merr}")
        if isinstance(data, dict) and isinstance(data.get(key), dict):
            for srv_name in sorted(data[key].keys()):
                mu = mcp_idx.get(srv_name) or {"calls_total": 0, "runtimes_used": [], "projects_or_brains": 0}
                mc = int(mu["calls_total"])
                mp_cnt = int(mu["projects_or_brains"])
                m_verdict = "common" if (mp_cnt >= 3 or mc >= 5) else ("narrow" if mc > 0 else "unused_observed")
                add_art(
                    "C4", rt, scope, "mcp_server", srv_name, mp, 1800, "lazy_schema",
                    inline_tokens=40,
                    epistemic_state="S4" if mc > 0 else "S2",
                    evidence_tier="empirical_observed" if mc > 0 else "static_derived",
                    extra={"s4_usage": {"calls_total": mc, "runtimes_used": mu["runtimes_used"], "projects_or_brains": mp_cnt, "diet_verdict": m_verdict}},
                )

    codex_toml = home / ".codex" / "config.toml"
    if codex_toml.is_file():
        try:
            txt = codex_toml.read_text(encoding="utf-8", errors="ignore")
            for srv in sorted(set(re.findall(r"^\[mcp_servers\.([A-Za-z0-9_.-]+)\]", txt, re.MULTILINE))):
                if ".env" in srv or ".tools" in srv:
                    continue
                mu = mcp_idx.get(srv) or {"calls_total": 0, "runtimes_used": [], "projects_or_brains": 0}
                mc = int(mu["calls_total"])
                mp_cnt = int(mu["projects_or_brains"])
                m_verdict = "common" if (mp_cnt >= 3 or mc >= 5) else ("narrow" if mc > 0 else "unused_observed")
                add_art(
                    "C4", "codex", "global", "mcp_server", srv, codex_toml, 1800, "lazy_schema",
                    inline_tokens=40,
                    epistemic_state="S4" if mc > 0 else "S2",
                    evidence_tier="empirical_observed" if mc > 0 else "static_derived",
                    extra={"s4_usage": {"calls_total": mc, "runtimes_used": mu["runtimes_used"], "projects_or_brains": mp_cnt, "diet_verdict": m_verdict}},
                )
        except Exception as exc:
            diagnostics.append(f"~/.codex/config.toml: unreadable_or_malformed: {exc}")

    agy_mcp_dir = home / ".gemini" / "antigravity-cli" / "mcp"
    if agy_mcp_dir.is_dir():
        for srv_dir in sorted(agy_mcp_dir.iterdir()):
            if srv_dir.is_dir():
                schemas = list(srv_dir.glob("*.json"))
                total_b = sum(s.stat().st_size for s in schemas if s.is_file())
                mu = mcp_idx.get(srv_dir.name) or {"calls_total": 0, "runtimes_used": [], "projects_or_brains": 0}
                mc = int(mu["calls_total"])
                mp_cnt = int(mu["projects_or_brains"])
                m_verdict = "common" if (mp_cnt >= 3 or mc >= 5) else ("narrow" if mc > 0 else "unused_observed")
                add_art(
                    "C4", "agy", "lazy_mcp", "mcp_lazy_bundle", f"{srv_dir.name} ({len(schemas)} tools)", srv_dir, total_b, "lazy_schema",
                    inline_tokens=max(20, len(schemas) * 8),
                    epistemic_state="S4" if mc > 0 else "S3",
                    evidence_tier="empirical_observed" if mc > 0 else "static_derived",
                    extra={"s4_usage": {"calls_total": mc, "runtimes_used": mu["runtimes_used"], "projects_or_brains": mp_cnt, "diet_verdict": m_verdict}},
                )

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
            add_art("C6", "claude", "global", "permission_envelope", f"Claude Permissions (mode={def_mode}, allow={allow_cnt})", home / ".claude" / "settings.json", allow_cnt * 48 + 120, "runtime_gate", inline_tokens=0, epistemic_state="S4" if rt_live.get("claude") else "S2")
    harness_yaml = workspace / "harness.yaml"
    if harness_yaml.is_file():
        add_art("C6", "harnist", "workspace", "harness_manifest", "harness.yaml", harness_yaml, harness_yaml.stat().st_size, "runtime_gate", inline_tokens=0, epistemic_state="S1")
    harnist_rt = home / ".claude" / "harnist-runtime.json"
    if harnist_rt.is_file():
        add_art("C6", "harnist", "global", "role_slimming_manifest", "harnist-runtime.json", harnist_rt, harnist_rt.stat().st_size, "runtime_gate", inline_tokens=0, epistemic_state="S4" if rt_live.get("claude") else "S2")

    # C7: Hooks (only enabled hooks with existing command targets earn S4 when runtime is live)
    if isinstance(claude_settings, dict) and isinstance(claude_settings.get("hooks"), dict):
        for ev, handlers in sorted(claude_settings["hooks"].items()):
            cnt = len(handlers) if isinstance(handlers, list) else 1
            missing_target = False
            for grp in (handlers if isinstance(handlers, list) else []):
                for hk in (grp.get("hooks") if isinstance(grp, dict) else []) or []:
                    cmd = str((hk or {}).get("command") or "") if isinstance(hk, dict) else ""
                    for cp in _extract_cmd_paths(cmd):
                        if not Path(cp).exists():
                            missing_target = True
            h_state = "S2" if missing_target else ("S4" if rt_live.get("claude") else "S2")
            add_art("C7", "claude", "global", "lifecycle_hook", f"claude:{ev} ({cnt})", home / ".claude" / "settings.json", cnt * 180, "event_hook", inline_tokens=0, epistemic_state=h_state)

    agy_hooks, herr = safe_read_json(home / ".gemini" / "config" / "hooks.json")
    if herr and herr != "missing":
        diagnostics.append(f"~/.gemini/config/hooks.json: {herr}")
    if isinstance(agy_hooks, dict):
        for hname, cfg in sorted(agy_hooks.items()):
            evs = [k for k in (cfg.keys() if isinstance(cfg, dict) else []) if k != "enabled"]
            enabled = not (isinstance(cfg, dict) and cfg.get("enabled") is False)
            missing_target = False
            if isinstance(cfg, dict):
                raw_cfg = json.dumps(cfg)
                for m_cmd in re.finditer(r'"command"\s*:\s*"([^"]+)"', raw_cfg):
                    for cp in _extract_cmd_paths(m_cmd.group(1)):
                        if not Path(cp).exists():
                            missing_target = True
            h_state = "S1" if not enabled else ("S2" if missing_target else ("S4" if rt_live.get("agy") else "S2"))
            add_art("C7", "agy", "global", "lifecycle_hook", f"agy:{hname} ({','.join(evs) or 'empty'})", home / ".gemini" / "config" / "hooks.json", 240, "event_hook", inline_tokens=0, epistemic_state=h_state)

    codex_hooks, cerr = safe_read_json(home / ".codex" / "hooks.json")
    if cerr and cerr != "missing":
        diagnostics.append(f"~/.codex/hooks.json: {cerr}")
    if isinstance(codex_hooks, dict) and isinstance(codex_hooks.get("hooks"), dict):
        for ev, handlers in sorted(codex_hooks["hooks"].items()):
            cnt = len(handlers) if isinstance(handlers, list) else 1
            missing_target = False
            raw_h = json.dumps(handlers)
            for m_cmd in re.finditer(r'"command"\s*:\s*"([^"]+)"', raw_h):
                for cp in _extract_cmd_paths(m_cmd.group(1)):
                    if not Path(cp).exists():
                        missing_target = True
            h_state = "S2" if missing_target else ("S4" if rt_live.get("codex") else "S2")
            add_art("C7", "codex", "global", "lifecycle_hook", f"codex:{ev} ({cnt})", home / ".codex" / "hooks.json", cnt * 160, "event_hook", inline_tokens=0, epistemic_state=h_state)

    return artifacts, shadow_conflicts, skill_drift, diagnostics


def _extract_cmd_paths(cmd: str) -> list[str]:
    """Extract absolute executable/script paths from a shell hook command string."""
    import shlex
    out: list[str] = []
    try:
        tokens = shlex.split(cmd)
    except ValueError:
        tokens = cmd.split()
    for tok in tokens:
        clean = tok.strip("\"'")
        if clean.startswith("/") and not clean.startswith("//"):
            out.append(clean)
    return out


def probe_personal_integrity(home: Path, workspace: Path, _harnist_cache_out: dict[str, Any] | None = None) -> PersonalIntegrityReport:
    """Audit 6 physical personal-harness circuits so broken paths/registries/daemons never stay silent."""
    issues: list[IntegrityIssue] = []
    circuits: list[CircuitSummary] = []

    def disp(p: Path | str) -> str:
        s = str(p)
        h = str(home)
        return "~" + s[len(h):] if s.startswith(h + "/") else s

    def record_circuit(cid: str, label_ko: str, checked: int, c_warns: int, c_fails: int) -> None:
        st = "broken" if c_fails > 0 else ("degraded" if c_warns > 0 else "healthy")
        circuits.append({
            "id": cid,
            "label_ko": label_ko,
            "status": st,
            "checked": checked,
            "passed": max(0, checked - c_warns - c_fails),
            "warnings": c_warns,
            "failures": c_fails,
        })

    # 1. hooks_and_hub
    hk_chk = hk_w = hk_f = 0
    seen_hk: set[str] = set()
    c_set, c_set_err = safe_read_json(home / ".claude" / "settings.json")
    if c_set_err and c_set_err != "missing":
        hk_chk += 1
        hk_f += 1
        issues.append({"circuit": "hooks_and_hub", "severity": "FAIL", "item": "claude:settings.json", "detail": f"Malformed ~/.claude/settings.json ({c_set_err})", "path_display": "~/.claude/settings.json"})
    if isinstance(c_set, dict) and isinstance(c_set.get("hooks"), dict):
        for ev, groups in c_set["hooks"].items():
            for grp in (groups if isinstance(groups, list) else []):
                for hk in (grp.get("hooks") if isinstance(grp, dict) else []) or []:
                    cmd = str((hk or {}).get("command") or "")
                    for cp in _extract_cmd_paths(cmd):
                        if cp in seen_hk:
                            continue
                        seen_hk.add(cp)
                        hk_chk += 1
                        if not Path(cp).exists():
                            hk_f += 1
                            issues.append({"circuit": "hooks_and_hub", "severity": "FAIL", "item": f"claude:{ev}", "detail": "Hook command target missing on disk", "path_display": disp(cp)})

    for rt_name, hfile in (("codex", home / ".codex" / "hooks.json"), ("agy", home / ".gemini" / "config" / "hooks.json")):
        hdata, herr = safe_read_json(hfile)
        if herr and herr != "missing":
            hk_chk += 1
            hk_f += 1
            issues.append({"circuit": "hooks_and_hub", "severity": "FAIL", "item": f"{rt_name}:hooks.json", "detail": f"Malformed hooks config ({herr})", "path_display": disp(hfile)})
        if isinstance(hdata, dict):
            raw_str = json.dumps(hdata)
            for m in re.finditer(r'"command"\s*:\s*"([^"]+)"', raw_str):
                for cp in _extract_cmd_paths(m.group(1)):
                    if cp in seen_hk:
                        continue
                    seen_hk.add(cp)
                    hk_chk += 1
                    if not Path(cp).exists():
                        hk_f += 1
                        issues.append({"circuit": "hooks_and_hub", "severity": "FAIL", "item": f"{rt_name}:hook", "detail": "Hook target missing on disk", "path_display": disp(cp)})

    agy_hub = home / ".gemini" / "config" / "hooks" / "agy_hub.py"
    if agy_hub.is_file():
        hk_chk += 1
        htxt = agy_hub.read_text(encoding="utf-8", errors="ignore")
        cands = re.findall(r'HOME\s*/\s*"([^"]+reader\.py)"', htxt)
        if cands and not any((home / c).is_file() for c in cands):
            hk_f += 1
            issues.append({"circuit": "hooks_and_hub", "severity": "FAIL", "item": "agy_hub:wiki-reader", "detail": "All READER_PY_CANDIDATES missing", "path_display": disp(agy_hub)})
    record_circuit("hooks_and_hub", "훅·허브 실행 타겟", hk_chk, hk_w, hk_f)

    # 2. plugins_and_marketplaces
    pl_chk = pl_w = pl_f = 0
    if isinstance(c_set, dict) and isinstance(c_set.get("extraKnownMarketplaces"), dict):
        for mk, cfg in c_set["extraKnownMarketplaces"].items():
            src = (cfg or {}).get("source") if isinstance(cfg, dict) else None
            if isinstance(src, dict) and src.get("source") == "directory" and src.get("path"):
                pl_chk += 1
                mp = Path(str(src["path"])).expanduser()
                if not mp.is_dir():
                    pl_f += 1
                    issues.append({"circuit": "plugins_and_marketplaces", "severity": "FAIL", "item": f"marketplace:{mk}", "detail": "Directory marketplace path missing", "path_display": disp(mp)})

    km_data, _ = safe_read_json(home / ".claude" / "plugins" / "known_marketplaces.json")
    if isinstance(km_data, dict):
        for mk, cfg in km_data.items():
            loc = (cfg or {}).get("installLocation") if isinstance(cfg, dict) else None
            if loc:
                pl_chk += 1
                if not Path(str(loc)).exists():
                    pl_f += 1
                    issues.append({"circuit": "plugins_and_marketplaces", "severity": "FAIL", "item": f"known_marketplace:{mk}", "detail": "installLocation missing", "path_display": disp(loc)})

    ip_data, _ = safe_read_json(home / ".claude" / "plugins" / "installed_plugins.json")
    if isinstance(ip_data, dict) and isinstance(ip_data.get("plugins"), dict):
        for pid, entries in ip_data["plugins"].items():
            for ent in (entries if isinstance(entries, list) else []):
                if not isinstance(ent, dict):
                    continue
                ip = ent.get("installPath")
                pp = ent.get("projectPath")
                if ip:
                    pl_chk += 1
                    if not Path(str(ip)).exists():
                        pl_f += 1
                        issues.append({"circuit": "plugins_and_marketplaces", "severity": "FAIL", "item": f"plugin:{pid}", "detail": "Plugin installPath missing", "path_display": disp(ip)})
                if pp:
                    pl_chk += 1
                    if not Path(str(pp)).exists():
                        pl_f += 1
                        issues.append({"circuit": "plugins_and_marketplaces", "severity": "FAIL", "item": f"plugin:{pid}", "detail": "Plugin projectPath missing", "path_display": disp(pp)})

    cj_data, _ = safe_read_json(home / ".claude.json")
    if isinstance(cj_data, dict) and isinstance(cj_data.get("projects"), dict):
        pl_chk += 1
        dead_p = [k for k in cj_data["projects"].keys() if not Path(k).exists()]
        if dead_p:
            pl_w += 1
            issues.append({"circuit": "plugins_and_marketplaces", "severity": "WARN", "item": "claude.json:projects", "detail": f"{len(dead_p)} stale non-existent project entries", "path_display": "~/.claude.json"})
    record_circuit("plugins_and_marketplaces", "플러그인·마켓플레이스 정합성", pl_chk, pl_w, pl_f)

    # 3. wiki_circuit
    wk_chk = wk_w = wk_f = 0
    for wf in (
        home / ".claude" / "wiki-trail.json",
        home / ".claude" / "wiki-ledger.json",
        home / ".codex" / "wiki-trail.json",
    ):
        wdata, _ = safe_read_json(wf)
        if not isinstance(wdata, dict) or wdata.get("enabled") is False:
            continue
        for key in ("wiki", "company_wiki"):
            wval = wdata.get(key)
            if not wval:
                continue
            wp = Path(str(wval)).expanduser()
            wk_chk += 1
            if not wp.is_dir():
                wk_f += 1
                issues.append({"circuit": "wiki_circuit", "severity": "FAIL", "item": f"{wf.name}:{key}", "detail": "Wiki directory missing", "path_display": disp(wp)})
            elif wf.name == "wiki-ledger.json" and key == "wiki":
                wk_chk += 1
                if not (wp / "tools" / "ledger.py").is_file():
                    wk_f += 1
                    issues.append({"circuit": "wiki_circuit", "severity": "FAIL", "item": "wiki-ledger:tools/ledger.py", "detail": "tools/ledger.py missing while wiki-ledger is enabled", "path_display": disp(wp / "tools" / "ledger.py")})

    dream_plist = home / "Library" / "LaunchAgents" / "com.learn-llm-wiki.dream.plist"
    if dream_plist.is_file():
        try:
            dp = plistlib.loads(dream_plist.read_bytes())
            wd = dp.get("WorkingDirectory")
            if wd:
                wk_chk += 1
                dpy = Path(str(wd)) / "tools" / "dream.py"
                if not dpy.is_file():
                    wk_f += 1
                    issues.append({"circuit": "wiki_circuit", "severity": "FAIL", "item": "com.learn-llm-wiki.dream", "detail": "tools/dream.py missing for scheduled dream daemon", "path_display": disp(dpy)})
        except Exception:
            pass
    record_circuit("wiki_circuit", "개인·회사 LLM Wiki 회로", wk_chk, wk_w, wk_f)

    # 4. mcp_binaries
    mcp_chk = mcp_w = mcp_f = 0
    mcp_sources: list[tuple[str, dict[str, Any]]] = []
    if isinstance(cj_data, dict) and isinstance(cj_data.get("mcpServers"), dict):
        mcp_sources.append(("~/.claude.json", cj_data["mcpServers"]))
    gmcp, _ = safe_read_json(home / ".gemini" / "config" / "mcp_config.json")
    if isinstance(gmcp, dict) and isinstance(gmcp.get("mcpServers"), dict):
        mcp_sources.append(("~/.gemini/config/mcp_config.json", gmcp["mcpServers"]))
    gh_root = home / "Documents" / "github"
    if gh_root.is_dir():
        mcp_files = list(gh_root.glob("*/.mcp.json")) + list((gh_root / "new-idea" / "Projects").glob("*/.mcp.json"))
        if (gh_root / "new-idea" / "Projects" / ".mcp.json").is_file():
            mcp_files.append(gh_root / "new-idea" / "Projects" / ".mcp.json")
        for mf in sorted(set(mcp_files)):
            mdata, _ = safe_read_json(mf)
            if isinstance(mdata, dict) and isinstance(mdata.get("mcpServers"), dict):
                mcp_sources.append((disp(mf), mdata["mcpServers"]))
    for src_label, servers in mcp_sources:
        for sname, cfg in servers.items():
            if not isinstance(cfg, dict):
                continue
            cmd = str(cfg.get("command") or "")
            args = cfg.get("args") if isinstance(cfg.get("args"), list) else []
            if cmd:
                mcp_chk += 1
                ok = Path(cmd).exists() if cmd.startswith("/") else (shutil.which(cmd) is not None)
                if not ok:
                    mcp_f += 1
                    issues.append({"circuit": "mcp_binaries", "severity": "FAIL", "item": f"mcp:{sname}", "detail": f"MCP command binary missing ({src_label})", "path_display": disp(cmd)})
            for a in args:
                if isinstance(a, str) and a.startswith("/"):
                    mcp_chk += 1
                    if not Path(a).exists():
                        mcp_f += 1
                        issues.append({"circuit": "mcp_binaries", "severity": "FAIL", "item": f"mcp:{sname}", "detail": f"MCP script arg path missing ({src_label})", "path_display": disp(a)})
    record_circuit("mcp_binaries", "MCP 바이너리·스크립트 경로", mcp_chk, mcp_w, mcp_f)

    # 5. harnist_fleet
    hf_chk = hf_w = hf_f = 0
    h_home_file = home / ".claude" / ".harnist" / "home"
    h_repo: Path | None = None
    if h_home_file.is_file():
        hf_chk += 1
        h_repo = Path(h_home_file.read_text(encoding="utf-8").strip()).expanduser()
        if not (h_repo / "harnist.py").is_file():
            hf_f += 1
            issues.append({"circuit": "harnist_fleet", "severity": "FAIL", "item": "harnist:home", "detail": "harnist.py missing at ~/.claude/.harnist/home", "path_display": disp(h_repo)})
            h_repo = None
    h_led, _ = safe_read_json(home / ".claude" / ".harnist" / "ledger.json")
    if isinstance(h_led, dict) and h_led.get("manifest"):
        hf_chk += 1
        mp = Path(str(h_led["manifest"])).expanduser()
        if not mp.is_file():
            hf_f += 1
            issues.append({"circuit": "harnist_fleet", "severity": "FAIL", "item": "harnist:global-ledger", "detail": "Global ledger manifest missing", "path_display": disp(mp)})
    reg_dir = home / ".harnist" / "registry"
    if reg_dir.is_dir():
        hf_chk += 1
        mod_cnt = len(list(reg_dir.rglob("module.yaml")))
        if mod_cnt == 0:
            hf_f += 1
            issues.append({"circuit": "harnist_fleet", "severity": "FAIL", "item": "harnist:registry", "detail": "Shared registry has 0 module.yaml definitions", "path_display": "~/.harnist/registry"})
    if h_repo is not None:
        sd: dict[str, Any] | None = None
        use_h_cache = home.resolve() == Path.home().resolve()
        h_cache_path = (
            Path(tempfile.gettempdir())
            / f"hso-harnist-scan-cache-v1-{hashlib.sha256(str(home).encode()).hexdigest()[:12]}.json"
        )

        def _harnist_base_sig() -> str:
            parts: list[str] = []
            for p in [h_repo / "harnist.py", home / ".claude" / ".harnist" / "ledger.json"]:
                try:
                    st = p.stat()
                    parts.append(f"{p}:{st.st_mtime_ns}:{st.st_size}")
                except OSError:
                    parts.append(f"{p}:missing")
            if reg_dir.is_dir():
                for mp in sorted(reg_dir.rglob("module.yaml")):
                    try:
                        st = mp.stat()
                        parts.append(f"{mp}:{st.st_mtime_ns}:{st.st_size}")
                    except OSError:
                        pass
            return hashlib.sha256("|".join(parts).encode()).hexdigest()

        def _harnist_projects_sig(projs_list: list[dict[str, Any]]) -> str:
            parts: list[str] = []
            for pr in projs_list:
                pid = pr.get("id") or pr.get("path")
                if not pid:
                    continue
                base_p = Path(str(pid)).expanduser()
                for rel in ("harness.yaml", ".claude/.harnist/ledger.json"):
                    fp = base_p / rel
                    try:
                        st = fp.stat()
                        parts.append(f"{fp}:{st.st_mtime_ns}:{st.st_size}")
                    except OSError:
                        parts.append(f"{fp}:missing")
            return hashlib.sha256("|".join(parts).encode()).hexdigest()

        base_sig = _harnist_base_sig() if use_h_cache else ""
        if use_h_cache and h_cache_path.is_file():
            try:
                hc = json.loads(h_cache_path.read_text(encoding="utf-8"))
                if (
                    isinstance(hc, dict)
                    and time.time() - float(hc.get("saved_at") or 0) < 120.0
                    and hc.get("base_sig") == base_sig
                    and isinstance(hc.get("data"), dict)
                ):
                    cand_projs = hc["data"].get("projects") or []
                    if _harnist_projects_sig(cand_projs) == hc.get("proj_sig"):
                        sd = hc["data"]
            except Exception:
                sd = None
        if sd is None:
            try:
                r = subprocess.run([sys.executable, str(h_repo / "harnist.py"), "scan", "--json"], capture_output=True, text=True, timeout=25)
                if r.returncode == 0 and r.stdout.strip():
                    sd = json.loads(r.stdout)
                    if use_h_cache and isinstance(sd, dict):
                        try:
                            tmp_h = h_cache_path.with_suffix(f".tmp.{os.getpid()}")
                            tmp_h.write_text(
                                json.dumps(
                                    {
                                        "saved_at": time.time(),
                                        "base_sig": base_sig,
                                        "proj_sig": _harnist_projects_sig(sd.get("projects") or []),
                                        "data": sd,
                                    },
                                    ensure_ascii=False,
                                ),
                                encoding="utf-8",
                            )
                            os.replace(tmp_h, h_cache_path)
                        except OSError:
                            pass
            except Exception:
                sd = None
        if isinstance(sd, dict):
            if _harnist_cache_out is not None:
                _harnist_cache_out.update(sd)
            projs = sd.get("projects") or []
            for pr in projs:
                hf_chk += 1
                if pr.get("status") == "error":
                    hf_f += 1
                    issues.append({"circuit": "harnist_fleet", "severity": "FAIL", "item": f"harnist:{pr.get('name', '?')}", "detail": str(pr.get("error") or "module resolution error")[:160], "path_display": disp(pr.get("path") or "")})
    record_circuit("harnist_fleet", "harnist 공유 레지스트리·레포 플릿", hf_chk, hf_w, hf_f)

    # 6. launchd_daemons
    ld_chk = ld_w = ld_f = 0
    la_dir = home / "Library" / "LaunchAgents"
    vendor_prefixes = ("com.apple.", "com.google.", "at.studio.", "com.amazon.", "kr.co.iniline.", "com.microsoft.", "com.adobe.")
    lctl_status: dict[str, tuple[str, str]] = {}
    try:
        lr = subprocess.run(["launchctl", "list"], capture_output=True, text=True, timeout=4)
        if lr.returncode == 0:
            for ln in lr.stdout.splitlines()[1:]:
                parts = ln.split("\t")
                if len(parts) >= 3:
                    lctl_status[parts[2].strip()] = (parts[0].strip(), parts[1].strip())
    except Exception:
        pass
    if la_dir.is_dir():
        for pf in sorted(la_dir.glob("*.plist")):
            if pf.name.startswith(vendor_prefixes):
                continue
            try:
                pl = plistlib.loads(pf.read_bytes())
            except Exception:
                continue
            label = str(pl.get("Label") or pf.stem)
            ld_chk += 1
            wd = pl.get("WorkingDirectory")
            if wd and not Path(str(wd)).exists():
                ld_f += 1
                issues.append({"circuit": "launchd_daemons", "severity": "FAIL", "item": label, "detail": "WorkingDirectory missing", "path_display": disp(wd)})
                continue
            pid_s, exit_s = lctl_status.get(label, ("-", "0"))
            if exit_s not in ("0", "-"):
                # Inspect log tail for actionable diagnostic
                tail_hint = f"last launchctl exit={exit_s}"
                log_p = pl.get("StandardErrorPath") or pl.get("StandardOutPath")
                if log_p and Path(str(log_p)).is_file():
                    try:
                        lines = [x.strip() for x in Path(str(log_p)).read_text(encoding="utf-8", errors="ignore").splitlines() if x.strip()]
                        if lines:
                            tail_hint = f"exit={exit_s}: " + " | ".join(lines[-2:])[:180]
                    except Exception:
                        pass
                # If dream.py was just restored, exit=2 from previous 04:30 AM run is only a WARN until next tick
                ld_w += 1
                issues.append({"circuit": "launchd_daemons", "severity": "WARN", "item": label, "detail": tail_hint, "path_display": disp(pf)})
    record_circuit("launchd_daemons", "launchd 스케줄·상시 데몬 건강도", ld_chk, ld_w, ld_f)

    total_checks = sum(c["checked"] for c in circuits)
    total_passed = sum(c["passed"] for c in circuits)
    total_warns = sum(c["warnings"] for c in circuits)
    total_fails = sum(c["failures"] for c in circuits)
    overall = "broken" if total_fails > 0 else ("degraded" if total_warns > 0 else "healthy")
    return {
        "overall_status": overall,
        "total_checks": total_checks,
        "passed": total_passed,
        "warnings": total_warns,
        "failures": total_fails,
        "circuits": circuits,
        "issues": issues,
    }


def _score_vessel_deterministically(axes: dict[str, str]) -> dict[str, int]:
    """Derive 5 radar scores deterministically from structural C1-C7 control states."""
    w = {"sovereign": 100, "progressive": 80, "substrate": 72, "amputated": 52, "semi_open": 48, "locked": 12}
    iso_w = {"amputated": 98, "substrate": 92, "sovereign": 86, "progressive": 82, "semi_open": 76, "locked": 84}
    vals = [w.get(axes[c], 12) for c in ("C1", "C2", "C3", "C4", "C5", "C6", "C7")]
    return {
        "openness": int(round(sum(vals[:5]) / 5.0)),
        "observability": int(round((w.get(axes["C5"], 12) + w.get(axes["C7"], 12) + w.get(axes["C4"], 12)) / 3.0)),
        "isolation": int(round((iso_w.get(axes["C6"], 70) + iso_w.get(axes["C2"], 70)) / 2.0)),
        "corpus_control": int(round((w.get(axes["C1"], 12) + w.get(axes["C2"], 12) + w.get(axes["C3"], 12)) / 3.0)),
        "automation": int(round((w.get(axes["C4"], 12) + w.get(axes["C6"], 12) + w.get(axes["C7"], 12)) / 3.0)),
    }


def build_vessel_profiles() -> list[dict[str, Any]]:
    raw = [
        ("chatgpt-web", "ChatGPT Web / Cloud Chat", "V1", "벤더가 시스템 프롬프트·메모리·샌드박스를 완전 통제하며 커스텀 지침과 클라우드 커넥터만 제한 개방하는 닫힌 그릇.", {"C1": "locked", "C2": "semi_open", "C3": "locked", "C4": "semi_open", "C5": "locked", "C6": "locked", "C7": "locked"}),
        ("claude-desktop-chat", "Claude Desktop Chat", "V1", "클라우드 웹뷰 채팅 기반에 단일 사용자 claude_desktop_config.json MCP만 연결되고 로컬 CLAUDE.md·훅이 없는 그릇.", {"C1": "locked", "C2": "locked", "C3": "semi_open", "C4": "semi_open", "C5": "locked", "C6": "locked", "C7": "locked"}),
        ("claude-cowork-vm", "Claude Cowork (Local VM)", "V1", "claude-code-vm 격리 가상머신에 명시적 승인 폴더만 마운트하고 브라우저 도구·예약 루틴을 돌리는 하이브리드 앱 그릇.", {"C1": "locked", "C2": "semi_open", "C3": "progressive", "C4": "semi_open", "C5": "semi_open", "C6": "semi_open", "C7": "locked"}),
        ("claude-desktop-code", "Claude Desktop Code Tab", "V2", "앱 내장 claude-code 바이너리와 관리 Git 워크트리(git-worktrees.json)로 구동되는 GUI 코딩 호스트.", {"C1": "locked", "C2": "sovereign", "C3": "progressive", "C4": "sovereign", "C5": "sovereign", "C6": "sovereign", "C7": "semi_open"}),
        ("chatgpt-codex-app", "ChatGPT / Codex Desktop App", "V2", "com.openai.codex 번들 내부에 별도 codex-cli·cua_node·브라우저 앱을 품고 app-server로 통신하는 데스크톱 워크스페이스.", {"C1": "locked", "C2": "sovereign", "C3": "progressive", "C4": "sovereign", "C5": "sovereign", "C6": "sovereign", "C7": "semi_open"}),
        ("antigravity-app", "Antigravity App (IDE)", "V2", "Plan/Execute 이원 모델 교대, 아티팩트 브레인, 20k 룰 예산 강등(O5), Lazy MCP, 네이티브 서브에이전트가 통합된 IDE 호스트.", {"C1": "locked", "C2": "sovereign", "C3": "progressive", "C4": "progressive", "C5": "sovereign", "C6": "sovereign", "C7": "sovereign"}),
        ("claude-cli", "Claude Code CLI (Host)", "V3", "10종 라이프사이클 훅(O4), 프리픽스 스냅샷(O6), --bare/--safe-mode/--restricted 절단(O7)을 제공하는 주권형 터미널 하네스.", {"C1": "semi_open", "C2": "sovereign", "C3": "progressive", "C4": "sovereign", "C5": "sovereign", "C6": "sovereign", "C7": "sovereign"}),
        ("agy-cli", "Antigravity CLI (agy Host)", "V3", "5단계 우선순위 탐색, 24KB/20k 토큰 강등(O5), ACP stdio 서버, --process-per-session 격리를 갖춘 멀티런타임 CLI 하네스.", {"C1": "semi_open", "C2": "sovereign", "C3": "progressive", "C4": "progressive", "C5": "sovereign", "C6": "sovereign", "C7": "sovereign"}),
        ("codex-cli", "OpenAI Codex CLI (Host)", "V3", "config.toml, 32KiB AGENTS.md, SQLite 상태·스폰 엣지 원장, Seatbelt 샌드박스·prefix_rule을 결합한 터미널 하네스.", {"C1": "semi_open", "C2": "sovereign", "C3": "progressive", "C4": "sovereign", "C5": "sovereign", "C6": "sovereign", "C7": "semi_open"}),
        ("herdr-substrate", "herdr / Harnel L5 Substrate", "V4", "모델을 직접 호출하지 않고 PTY·비재사용 패인 ID·소켓 리스·장비 감독으로 다수 CLI 에이전트를 관제하는 하부 기판.", {"C1": "amputated", "C2": "amputated", "C3": "amputated", "C4": "substrate", "C5": "substrate", "C6": "substrate", "C7": "substrate"}),
        ("spawned-subagent", "Spawned Subagent (P4 / --bare)", "V5", "부모의 훅·자동 메모리·전역 규칙을 절단(P4/O7)하고 명시적 태스크 패킷과 배타적 소유 경로만 남긴 초경량 격리 워커.", {"C1": "semi_open", "C2": "amputated", "C3": "amputated", "C4": "semi_open", "C5": "amputated", "C6": "sovereign", "C7": "amputated"}),
    ]
    return [
        {"id": vid, "name": name, "vessel": vessel, "summary_ko": desc, "axes": axes, "scores": _score_vessel_deterministically(axes)}
        for vid, name, vessel, desc, axes in raw
    ]


def build_epistemic_funnel(artifacts: list[dict[str, Any]]) -> dict[str, Any]:
    """Compute cumulative S1 -> S2 -> S3 -> S4 funnel and cross-runtime Harnist diet table."""
    rank = {"S1": 1, "S2": 2, "S3": 3, "S4": 4}
    stages: list[dict[str, Any]] = []
    total = len(artifacts) or 1
    for sid, label in (("S1", "Declared (디스크 선언)"), ("S2", "Applied (세션 조립)"), ("S3", "Exposed (컨텍스트 노출)"), ("S4", "Used (실전 호출 검증)")):
        rmin = rank[sid]
        matched = [a for a in artifacts if rank.get(a.get("epistemic_state", "S1"), 1) >= rmin]
        stages.append({
            "id": sid,
            "label": label,
            "count": len(matched),
            "pct_of_declared": round((len(matched) / total) * 100.0, 1),
            "inline_tokens": sum(a["inline_tokens"] for a in matched),
        })

    by_runtime: dict[str, dict[str, int]] = {}
    for rt in ("claude", "codex", "agy", "shared"):
        sub = [a for a in artifacts if a["runtime"] == rt]
        by_runtime[rt] = {
            sid: sum(1 for a in sub if rank.get(a.get("epistemic_state", "S1"), 1) >= rank[sid])
            for sid in ("S1", "S2", "S3", "S4")
        }

    # Deduplicated cross-runtime diet table (skills + MCPs, excluding vendor builtins)
    diet_seen: dict[tuple[str, str], dict[str, Any]] = {}
    for a in artifacts:
        if a["axis"] not in ("C3", "C4") or a["kind"] not in ("skill", "harnist_stub", "mcp_server", "mcp_lazy_bundle"):
            continue
        if a.get("scope") in ("builtin_agy", "builtin_codex"):
            continue
        base_name = a["name"].split(" ", 1)[0] if a["kind"] == "mcp_lazy_bundle" else a["name"]
        cat = "skill" if a["axis"] == "C3" else "mcp"
        u = (a.get("meta") or {}).get("s4_usage") or {"calls_total": 0, "runtimes_used": [], "projects_or_brains": 0, "diet_verdict": "unused_observed"}
        key = (cat, base_name)
        if key not in diet_seen:
            diet_seen[key] = {
                "category": cat,
                "name": base_name,
                "runtimes_declared": [a["runtime"]],
                "runtimes_used": list(u.get("runtimes_used") or []),
                "calls_total": int(u.get("calls_total") or 0),
                "projects_or_brains": int(u.get("projects_or_brains") or 0),
                "inline_tokens": int(a["inline_tokens"]),
                "has_harnist_stub": a["kind"] == "harnist_stub",
                "diet_verdict": str(u.get("diet_verdict") or "unused_observed"),
            }
        else:
            rec = diet_seen[key]
            if a["runtime"] not in rec["runtimes_declared"]:
                rec["runtimes_declared"].append(a["runtime"])
            rec["inline_tokens"] += int(a["inline_tokens"])
            if a["kind"] == "harnist_stub":
                rec["has_harnist_stub"] = True
            if rec["diet_verdict"] == "stubbed" and u.get("diet_verdict") != "stubbed":
                rec["diet_verdict"] = str(u.get("diet_verdict") or rec["diet_verdict"])

    diet_rows = sorted(
        diet_seen.values(),
        key=lambda r: ({"common": 0, "narrow": 1, "unused_observed": 2, "stubbed": 3}.get(r["diet_verdict"], 9), -r["calls_total"], r["name"]),
    )
    verdict_counts = Counter(r["diet_verdict"] for r in diet_rows)
    return {
        "stages": stages,
        "by_runtime": by_runtime,
        "diet_summary": {
            "common": verdict_counts["common"],
            "narrow": verdict_counts["narrow"],
            "unused_observed": verdict_counts["unused_observed"],
            "stubbed": verdict_counts["stubbed"],
            "unused_reclaimable_inline_tokens": sum(r["inline_tokens"] for r in diet_rows if r["diet_verdict"] == "unused_observed"),
        },
        "diet_table": diet_rows,
    }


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


def build_scan(workspace: Path, home: Path, max_trace_files: int = 150) -> dict[str, Any]:
    from concurrent.futures import ThreadPoolExecutor
    import harness_fleet

    t0 = time.monotonic()
    harnist_scan_cache: dict[str, Any] = {}
    with ThreadPoolExecutor(max_workers=4) as pool:
        f_rt = pool.submit(probe_runtimes, home)
        f_emp = pool.submit(probe_empirical_s3_s4, home, max_trace_files)
        f_pi = pool.submit(probe_personal_integrity, home, workspace, harnist_scan_cache)
        f_s4 = pool.submit(harness_fleet._collect_s4_session_index, home)
        runtimes = f_rt.result()
        empirical_raw = f_emp.result()
        personal_integrity = f_pi.result()
        s4_index = f_s4.result()
    suite_projects = probe_suite_repos(home)
    app_vs_cli = probe_app_vs_cli_dissection(home, runtimes)
    artifacts, shadow_conflicts, skill_drift, diagnostics = collect_artifacts(workspace, home, empirical_raw)
    epistemic_funnel = build_epistemic_funnel(artifacts)
    empirical_public = {k: v for k, v in empirical_raw.items() if not k.startswith("_")}

    s4_skill_calls = {r["name"]: int(r["calls_total"]) for r in empirical_public.get("top_skills") or []}
    for k, v in (empirical_raw.get("_skill_index") or {}).items():
        s4_skill_calls[k] = max(s4_skill_calls.get(k, 0), int(v.get("calls_total") or 0))
    s4_mcp_calls = {r["name"]: int(r["calls_total"]) for r in empirical_public.get("top_mcps") or []}
    for k, v in (empirical_raw.get("_mcp_index") or {}).items():
        s4_mcp_calls[k] = max(s4_mcp_calls.get(k, 0), int(v.get("calls_total") or 0))
    fleet_health = harness_fleet.build_fleet_health_report(
        home,
        workspace,
        global_artifacts=artifacts,
        personal_integrity=personal_integrity,
        harnist_scan_cache=harnist_scan_cache or None,
        s4_skill_calls=s4_skill_calls,
        s4_mcp_calls=s4_mcp_calls,
        precollected_s4_index=s4_index,
    )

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
    duration_ms = int(round((time.monotonic() - t0) * 1000.0))

    s4_stage = next((st for st in epistemic_funnel["stages"] if st["id"] == "S4"), {"count": 0})
    report = {
        "schema_version": SCHEMA_VERSION,
        "generated_at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        "workspace": safe_display_path(workspace, home),
        "ontology": ONTOLOGY_DEF,
        "suite_projects": suite_projects,
        "rosetta_stone": ROSETTA_STONE,
        "spawn_rules_matrix": SPAWN_RULES_MATRIX,
        "runtimes": runtimes,
        "app_vs_cli": app_vs_cli,
        "empirical_s3_s4": empirical_public,
        "epistemic_funnel": epistemic_funnel,
        "corpus_axes": axis_rollups,
        "artifacts": artifacts,
        "shadow_conflicts": shadow_conflicts,
        "skill_drift": skill_drift,
        "vessel_profiles": build_vessel_profiles(),
        "spawn_simulations": build_spawn_simulations(artifacts),
        "cli_comparison": build_cli_comparison(runtimes),
        "personal_integrity": personal_integrity,
        "fleet_health": fleet_health,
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
            "app_binary_drift_count": app_vs_cli["binary_drift_count"],
            "s4_used_artifacts_count": s4_stage["count"],
            "empirical_observed_artifacts_count": sum(1 for a in artifacts if a.get("evidence_tier") == "empirical_observed"),
            "diet_unused_count": epistemic_funnel["diet_summary"]["unused_observed"],
            "suite_repos_detected": sum(1 for s in suite_projects if s["exists"]),
            "cli_installed_count": sum(1 for k in ("claude", "agy", "codex") if runtimes[k]["installed"]),
            "integrity_status": personal_integrity["overall_status"],
            "integrity_passed": personal_integrity["passed"],
            "integrity_warnings": personal_integrity["warnings"],
            "integrity_failures": personal_integrity["failures"],
            "fleet_repos_total": fleet_health["summary"]["repos_total"],
            "fleet_mean_health": fleet_health["summary"]["mean_health_score"],
            "fleet_mean_decay": fleet_health["summary"]["mean_decay_score"],
            "fleet_rotten_repos_count": fleet_health["summary"]["rotten_repos_total"],
            "fleet_shadow_rot_count": fleet_health["summary"]["shadow_rot_collisions_total"],
            "fleet_pipelines_healthy": fleet_health["summary"]["pipelines_healthy"],
            "fleet_pipelines_total": fleet_health["summary"]["pipelines_total"],
            "scan_duration_ms": duration_ms,
            "zero_secret_verified": True,
            "nda_safe": False,
        },
    }

    import harness_control

    cp = harness_control.build_control_plane(report)
    report["control_plane"] = cp
    report["summary"]["cross_runtime_protected_count"] = len(cp["diet_plan"]["cross_runtime_protected"])
    report["summary"]["safe_global_slim_count"] = len(cp["diet_plan"]["safe_global_slim_candidates"])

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

    def anon_mcp(name: str) -> str:
        if name in {"pencil", "node_repl"}:
            return name
        if name not in mcp_alias:
            mcp_alias[name] = f"mcp-local-{len(mcp_alias) + 1:02d}"
        return mcp_alias[name]

    for p in report.get("suite_projects", []):
        p["path_display"] = f"~/suite/{p['id']}"

    for art in report.get("artifacts", []):
        if art["kind"] in ("skill", "harnist_stub"):
            an = anon_skill(art["name"])
            art["name"] = an
            art["path_display"] = anon_path(art["path_display"], an)
        elif art["kind"] in ("mcp_server", "mcp_lazy_bundle"):
            base = art["name"].split(" ", 1)[0]
            art["name"] = art["name"].replace(base, anon_mcp(base), 1)
            art["path_display"] = anon_path(art["path_display"])
        elif art["kind"] == "plugin":
            if not any(k in art["name"] for k in ("harnist", "foundry-doctor", "openai-codex", "harness")):
                if art["name"] not in plugin_alias:
                    plugin_alias[art["name"]] = f"plugin-local-{len(plugin_alias) + 1:02d}"
                art["name"] = plugin_alias[art["name"]]
            art["path_display"] = anon_path(art["path_display"])
        else:
            art["path_display"] = anon_path(art["path_display"])

    emp = report.get("empirical_s3_s4") or {}
    for row in emp.get("top_skills", []):
        row["name"] = anon_skill(row["name"])
    for row in emp.get("top_mcps", []):
        row["name"] = anon_mcp(row["name"])
    for row in (report.get("epistemic_funnel") or {}).get("diet_table", []):
        if row.get("category") == "skill":
            row["name"] = anon_skill(row["name"])
        elif row.get("category") == "mcp":
            row["name"] = anon_mcp(row["name"])

    cp = report.get("control_plane") or {}
    dp = cp.get("diet_plan") or {}
    for item in dp.get("cross_runtime_protected", []):
        item["name"] = anon_skill(item["name"])
    for item in dp.get("safe_global_slim_candidates", []):
        item["name"] = anon_skill(item["name"])
    dp["already_slimmed_stubs"] = [anon_skill(x) for x in dp.get("already_slimmed_stubs", [])]
    patches = dp.get("patches") or {}
    if isinstance(patches.get("claude"), dict):
        patches["claude"]["skillOverrides_add"] = {anon_skill(k): v for k, v in (patches["claude"].get("skillOverrides_add") or {}).items()}
    if isinstance(patches.get("agy"), dict):
        patches["agy"]["exclude_add"] = [anon_skill(x) for x in (patches["agy"].get("exclude_add") or [])]
        tpl = patches["agy"].get("workspace_include_only_template") or {}
        for ent in tpl.get("entries") or []:
            if isinstance(ent, dict) and isinstance(ent.get("include_only"), list):
                ent["include_only"] = [anon_skill(x) for x in ent["include_only"]]
    if isinstance(patches.get("codex"), dict):
        patches["codex"]["disable_implicit_invocation_skills"] = [anon_skill(x) for x in (patches["codex"].get("disable_implicit_invocation_skills") or [])]
    tb = cp.get("telemetry_bridge") or {}
    if isinstance(tb.get("skill_calls"), dict):
        tb["skill_calls"] = {anon_skill(k): v for k, v in tb["skill_calls"].items()}
    if isinstance(tb.get("mcp_calls"), dict):
        tb["mcp_calls"] = {anon_mcp(k): v for k, v in tb["mcp_calls"].items()}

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
    pi = report.get("personal_integrity") or {}
    for idx, iss in enumerate(pi.get("issues") or [], 1):
        iss["path_display"] = anon_path(re.sub(r"/Users/[^/]+", "~", str(iss.get("path_display") or "")))
        iss["item"] = re.sub(r"/Users/[^/]+", "~", str(iss.get("item") or f"item-{idx}"))
        iss["detail"] = re.sub(r"/Users/[^/]+", "~", str(iss.get("detail") or ""))
    if isinstance(report.get("fleet_health"), dict):
        import harness_fleet
        harness_fleet.anonymize_fleet_health(report["fleet_health"])
    if isinstance(report.get("snapshot_diff"), dict):
        import harness_diff
        report["snapshot_diff"] = harness_diff.anonymize_snapshot_diff(report["snapshot_diff"])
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
    parser = argparse.ArgumentParser(description="HSO v2.1 Dominic Harness Suite unified Stage 2 empirical X-Ray scanner")
    parser.add_argument("--workspace", default=os.getcwd(), help="Workspace directory to probe")
    parser.add_argument("--json-out", help="Write full scan JSON to this path")
    parser.add_argument("--inject-html", help="Inject live scan JSON into offline Atlas HTML")
    parser.add_argument("--nda-safe", action="store_true", help="Anonymize private local paths and skill/MCP names for public demos")
    parser.add_argument("--max-trace-files", type=int, default=150, help="Max recent trace files parsed per runtime")
    parser.add_argument("--diff-baseline", default=None, help="Optional baseline HSO scan JSON to compute Before/After snapshot_diff")
    parser.add_argument("--diff-before-label", default="before-calibrated", help="Label for the baseline snapshot")
    parser.add_argument("--diff-after-label", default="after-compiled", help="Label for the current snapshot")
    parser.add_argument("--spawn-ab", default=None, help="Optional llm-assemble compare-receipts JSON to embed in snapshot_diff")
    parser.add_argument("--save-snapshot-dir", default=None, help="Optional directory to archive timestamped raw scan snapshots")
    args = parser.parse_args(argv)

    workspace = Path(args.workspace).expanduser().resolve()
    home = Path.home().resolve()
    report = build_scan(workspace, home, max_trace_files=max(10, args.max_trace_files))
    if args.save_snapshot_dir:
        snap_dir = Path(args.save_snapshot_dir).expanduser()
        snap_dir.mkdir(parents=True, exist_ok=True)
        stamp = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        (snap_dir / f"scan-{stamp}.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")

    if args.diff_baseline:
        import harness_diff
        base_scan = json.loads(Path(args.diff_baseline).expanduser().read_text(encoding="utf-8"))
        spawn_ab = (
            json.loads(Path(args.spawn_ab).expanduser().read_text(encoding="utf-8"))
            if args.spawn_ab
            else None
        )
        report["snapshot_diff"] = harness_diff.compare_scans(
            base_scan,
            report,
            before_label=args.diff_before_label,
            after_label=args.diff_after_label,
            spawn_ab=spawn_ab,
        )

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
        f"HSO v3.1 X-Ray 완료 ({s['scan_duration_ms']}ms, nda={s['nda_safe']}) | suite={s['suite_repos_detected']}/6 | "
        f"artifacts={s['total_artifacts']} (S4_used={s['s4_used_artifacts_count']}, empirical={s['empirical_observed_artifacts_count']}) | "
        f"integrity={s.get('integrity_status','?')} (pass={s.get('integrity_passed',0)}, warn={s.get('integrity_warnings',0)}, fail={s.get('integrity_failures',0)}) | "
        f"app_binary_drift={s['app_binary_drift_count']} | inline={s['total_inline_tokens']:,} tok | "
        f"drift(linked={s['linked_shared_count']}, stub={s['stubbed_by_harnist_count']}, dup={s['duplicated_identical_count']}, drifted={s['drifted_copies_count']}, broken_stubs={s['broken_stubs_count']})"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
