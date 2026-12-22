#!/usr/bin/env python3
"""HSO v3.2 Multi-Axis Fleet Health, Decay, Global-vs-Local, Spawn Topology & 4-State (S1-S4) Engine.

Zero-dependency Python 3.9+ observatory that audits:
- All local repositories/workspaces across 5 Spaces (S_GLOBAL..S_RESEARCH_LAB) + explicit --workspace
- 6 multi-stage operational pipelines end-to-end (with real file-size/AST/JSON validation)
- Global (~/) vs Project-Local (R/) harness layers & O1 Local Shadow-Rot collisions
- Per-runtime (Claude / Codex / AGY) 7 Main CLI / Subagent Spawn Topologies x 7 HSO Corpus Axes (C1-C7)
  grounded in real observed Claude main + subagent transcripts & Codex SQLite sources
- 4 Epistemic States (S1 Declared -> S2 Applied -> S3 Exposed -> S4 Used) multi-axis heatmaps
"""

from __future__ import annotations

import argparse
import ast
import datetime as dt
import hashlib
import json
import math
import os
import plistlib
import re
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import time
import urllib.request
from collections import Counter
from pathlib import Path
from typing import Any, TypedDict

AXES: tuple[str, ...] = ("C1", "C2", "C3", "C4", "C5", "C6", "C7")
STATES: tuple[str, ...] = ("S1", "S2", "S3", "S4")
STATE_RANK: dict[str, int] = {"S1": 1, "S2": 2, "S3": 3, "S4": 4}

SPACES: list[dict[str, str]] = [
    {"id": "S_GLOBAL", "label_ko": "전역 홈 루트 (~/)", "label_en": "Global Home (~/)"},
    {"id": "S_SUITE", "label_ko": "하네스 시스템 엔진", "label_en": "Harness System Suite"},
    {"id": "S_ENTERPRISE", "label_ko": "회사 · 엔터프라이즈", "label_en": "Enterprise / Company"},
    {"id": "S_PRODUCT", "label_ko": "프로덕트 · 수익 서비스", "label_en": "Products & Apps"},
    {"id": "S_RESEARCH_LAB", "label_ko": "리서치 · 미디어 · 실험실", "label_en": "Research & Media Lab"},
]
SPACE_IDS: tuple[str, ...] = tuple(s["id"] for s in SPACES)

SUITE_REPOS = {
    "harness-ontology", "harness-map-public", "harness-map", "harnist", "harnel",
    "foundry-doctor", "cc-mods", "korean-guard", "codex-harness-research",
    "study_harness", "agent-doctor", "agent-foundry", "skill-forge", "goal-ledger",
}
ENTERPRISE_REPOS = {
    "llm-wiki", "erno-backend", "erno-backend-wt-mt", "erno-backend-wt-obs",
    "erno_mobile", "halo-flare", "halo-infra", "sereno_mobile", "daemyung",
    "dm-inhouse-edu", "law_agent", "team-plugins", "scrum-master",
}
PRODUCT_REPOS = {
    "readlate", "k-saju-1.1", "ksaju_mobile", "ksaju_mobile-1.1", "k-saju",
    "ios_ontologe", "pdfdesk", "DWG-to-DXF-Converter", "makeTicket", "sitequote",
    "refillbrief", "workout-app", "SerenoTwin", "HomeTwin", "OfficeAR",
    "BubbleBloom", "DoodleStrike", "Doodlewatch", "LoftStudio", "Quest15",
    "TripRoll", "hanyoung-web", "opencrab-pinch", "light-anchor",
}
PUBLIC_SUITE_ALLOWLIST = {
    "harness-ontology", "harness-map-public", "harnist", "harnel", "foundry-doctor",
}
SKIP_REPO_NAMES = {".archive", "tmp", "output", "forks", "_workspace", "node_modules", "__pycache__"}

STALE_PATH_RE = re.compile(r"(/Users/dominic/|Documents/github/new-idea/Projects/harnist(?!/|$|\s))")
STALE_ABSENCE_NOTE_RE = re.compile(r"(?i)(does\s+not\s+exist|not\s+exist\s+on|존재하지\s*않)")
DEPRECATED_MODEL_RE = re.compile(r"^\s*model\s*:\s*(claude-3[^\n]*|gpt-4[^\n]*|sonnet-3[^\n]*)\s*$", re.I | re.M)
SECRET_RE = re.compile(r"(sk-ant-[A-Za-z0-9_-]{16,}|sk-proj-[A-Za-z0-9_-]{16,}|AIza[0-9A-Za-z_-]{20,}|ghp_[A-Za-z0-9]{20,}|gho_[A-Za-z0-9]{20,})")
DECL_IO_RE = re.compile(r"(?i)(output|schema|json|형식|출력|입력|format|contract|반환|필드|보고|프로토콜|verdict|결과)")
DECL_BOUNDS_RE = re.compile(r"(?i)(금지|반드시|never|must not|limit|max|상한|원칙|rule|제약|guardrail|조건|고치지\s*않|하지\s*않|읽기\s*전용|read-only)")


def _has_active_stale_path(txt: str) -> bool:
    for ln in txt.splitlines():
        if STALE_PATH_RE.search(ln) and not STALE_ABSENCE_NOTE_RE.search(ln):
            return True
    return False

SPAWN_TOPOLOGIES: list[dict[str, Any]] = [
    {
        "id": "main_cli",
        "label_ko": "메인 CLI 대화형 세션",
        "label_en": "Main Interactive CLI",
        "vessel": "V3",
        "code": "P1",
        "summary_ko": "전역(~/)과 프로젝트 로컬(R/)의 C1-C7 전체를 승계. 전역 토큰세와 로컬 O1 섀도 부패를 그대로 노출.",
        "axes": {"C1": "carry", "C2": "carry", "C3": "carry", "C4": "carry", "C5": "carry", "C6": "carry", "C7": "carry"},
        "global_keep": {"C1": 1.0, "C2": 1.0, "C3": 1.0, "C4": 1.0, "C5": 1.0, "C6": 1.0, "C7": 1.0},
        "local_keep": {"C1": 1.0, "C2": 1.0, "C3": 1.0, "C4": 1.0, "C5": 1.0, "C6": 1.0, "C7": 1.0},
        "history_overhead": 0,
    },
    {
        "id": "fork_session",
        "label_ko": "포크 세션 (--fork / --continue)",
        "label_en": "Forked Session",
        "vessel": "V3",
        "code": "P1",
        "summary_ko": "부모 세션의 누적 대화 이력(C5)까지 승계해 분기 작업. 전역·로컬 부담과 대화 컨텍스트가 동시에 최대치.",
        "axes": {"C1": "carry", "C2": "carry", "C3": "carry", "C4": "carry", "C5": "carry", "C6": "carry", "C7": "carry"},
        "global_keep": {"C1": 1.0, "C2": 1.0, "C3": 1.0, "C4": 1.0, "C5": 1.0, "C6": 1.0, "C7": 1.0},
        "local_keep": {"C1": 1.0, "C2": 1.0, "C3": 1.0, "C4": 1.0, "C5": 1.0, "C6": 1.0, "C7": 1.0},
        "history_overhead": 12000,
    },
    {
        "id": "subagent_default",
        "label_ko": "기본 서브에이전트 (Task / thread_spawn)",
        "label_en": "Default Subagent Spawn",
        "vessel": "V5",
        "code": "P2/P3",
        "summary_ko": "대화 이력과 자동 기억(C5)은 절단(P4)하되 디스크 규칙(C2)을 재독(P2)하고 스킬·MCP·훅은 조건부 유지.",
        "axes": {"C1": "carry", "C2": "reload", "C3": "cond", "C4": "carry", "C5": "cut", "C6": "carry", "C7": "carry"},
        "global_keep": {"C1": 1.0, "C2": 0.85, "C3": 0.70, "C4": 1.0, "C5": 0.0, "C6": 1.0, "C7": 1.0},
        "local_keep": {"C1": 1.0, "C2": 1.0, "C3": 1.0, "C4": 1.0, "C5": 0.0, "C6": 1.0, "C7": 1.0},
        "history_overhead": 0,
    },
    {
        "id": "subagent_roled",
        "label_ko": "역할 슬리밍 서브에이전트 (harnist roles)",
        "label_en": "Role-Slimmed Subagent",
        "vessel": "V5",
        "code": "P3/P4",
        "summary_ko": "harnist-runtime.json roles 또는 Explore 규칙으로 불필요한 스킬·MCP·전역 CLAUDE.md를 차단해 토큰 오염 최소화.",
        "axes": {"C1": "carry", "C2": "cond", "C3": "cond", "C4": "cut", "C5": "cut", "C6": "carry", "C7": "carry"},
        "global_keep": {"C1": 1.0, "C2": 0.25, "C3": 0.15, "C4": 0.0, "C5": 0.0, "C6": 1.0, "C7": 1.0},
        "local_keep": {"C1": 1.0, "C2": 0.50, "C3": 0.25, "C4": 0.0, "C5": 0.0, "C6": 1.0, "C7": 1.0},
        "history_overhead": 0,
    },
    {
        "id": "teammate_worktree",
        "label_ko": "팀원 · 격리 워크트리 (--worktree / assemble)",
        "label_en": "Worktree Teammate Worker",
        "vessel": "V5",
        "code": "P2/P4",
        "summary_ko": "독립 Git 워크트리에서 프로젝트 디스크 규칙·스킬·MCP를 새로 읽음(P2). 로컬 O1 섀도 부패가 그대로 노출됨.",
        "axes": {"C1": "carry", "C2": "reload", "C3": "reload", "C4": "reload", "C5": "cut", "C6": "carry", "C7": "carry"},
        "global_keep": {"C1": 1.0, "C2": 0.60, "C3": 0.40, "C4": 0.25, "C5": 0.0, "C6": 1.0, "C7": 0.8},
        "local_keep": {"C1": 1.0, "C2": 1.0, "C3": 1.0, "C4": 1.0, "C5": 0.0, "C6": 1.0, "C7": 1.0},
        "history_overhead": 0,
    },
    {
        "id": "headless_exec",
        "label_ko": "비대화형 파이프 (claude -p / codex exec)",
        "label_en": "Headless Pipe Exec",
        "vessel": "V5",
        "code": "P2/P4",
        "summary_ko": "--setting-sources project / --ignore-user-config로 전역 사용자 스킬·MCP를 절단하고 로컬 규칙만 적재.",
        "axes": {"C1": "carry", "C2": "reload", "C3": "cond", "C4": "cond", "C5": "cut", "C6": "carry", "C7": "cond"},
        "global_keep": {"C1": 1.0, "C2": 0.20, "C3": 0.0, "C4": 0.0, "C5": 0.0, "C6": 1.0, "C7": 0.3},
        "local_keep": {"C1": 1.0, "C2": 1.0, "C3": 0.80, "C4": 0.50, "C5": 0.0, "C6": 1.0, "C7": 0.5},
        "history_overhead": 0,
    },
    {
        "id": "bare_amputated",
        "label_ko": "완전 절단 워커 (--bare / O7)",
        "label_en": "Bare Amputated Worker",
        "vessel": "V5",
        "code": "P4/O7",
        "summary_ko": "전역·로컬 C2-C5·C7을 전부 절단(O7)하고 기저 모델(C1)과 실행 샌드박스(C6)만 남긴 무오염 단명 워커.",
        "axes": {"C1": "carry", "C2": "cut", "C3": "cut", "C4": "cut", "C5": "cut", "C6": "carry", "C7": "cut"},
        "global_keep": {"C1": 1.0, "C2": 0.0, "C3": 0.0, "C4": 0.0, "C5": 0.0, "C6": 1.0, "C7": 0.0},
        "local_keep": {"C1": 1.0, "C2": 0.0, "C3": 0.0, "C4": 0.0, "C5": 0.0, "C6": 1.0, "C7": 0.0},
        "history_overhead": 0,
    },
]


class DecaySignal(TypedDict):
    axis: str
    severity: str
    code: str
    penalty: int
    target: str
    detail: str
    prescription: str


class RepoHealthRecord(TypedDict):
    id: str
    name: str
    path_display: str
    space_id: str
    is_git: bool
    is_worktree: bool
    last_commit_days_ago: int | None
    has_harness_yaml: bool
    harnist_status: str
    claude_sessions: int
    subagent_sessions: int
    codex_threads: int
    s4_sessions: int
    activity_tier: str
    health_score: float
    decay_score: float
    priority_urgency: float
    grade: str
    configured_axes_count: int
    axis_scores: dict[str, dict[str, Any]]
    local_layer: dict[str, Any]
    epistemic_counts: dict[str, Any]
    decay_signals: list[DecaySignal]


class PipelineStage(TypedDict):
    stage_id: str
    label_ko: str
    axis: str
    status: str
    detail: str
    path_display: str


class PipelineHealthRecord(TypedDict):
    id: str
    name_ko: str
    name_en: str
    space_id: str
    axes_touched: list[str]
    status: str
    health_score: float
    decay_score: float
    bottleneck_stage: str
    stages: list[PipelineStage]


class AxisSpaceCell(TypedDict):
    space_id: str
    axis_id: str
    health_score: float | None
    decay_score: float | None
    entity_count: int
    decayed_count: int
    top_issues: list[str]


class FleetHealthReport(TypedDict):
    generated_at: str
    scan_duration_ms: int
    spaces: list[dict[str, str]]
    summary: dict[str, Any]
    global_vs_local: dict[str, Any]
    axis_space_matrix: dict[str, Any]
    epistemic_heatmaps: dict[str, Any]
    spawn_matrix: dict[str, Any]
    pipelines: list[PipelineHealthRecord]
    repositories: list[RepoHealthRecord]


def _disp(p: Path | str, home: Path) -> str:
    s = str(p)
    h = str(home)
    if s == h:
        return "~"
    if s.startswith(h + "/"):
        return "~" + s[len(h):]
    return s


def _safe_json_strict(path: Path) -> tuple[Any, str | None]:
    if not path.is_file():
        return None, "missing"
    try:
        raw = path.read_text(encoding="utf-8", errors="ignore")
        if not raw.strip():
            return None, "empty"
        return json.loads(raw), None
    except Exception as exc:
        return None, f"parse_error: {type(exc).__name__}"


def _valid_py_file(path: Path) -> tuple[bool, str]:
    if not path.is_file():
        return False, "파일 없음"
    try:
        raw = path.read_text(encoding="utf-8", errors="ignore")
        if len(raw.strip()) < 20:
            return False, "0바이트 또는 내용 부족"
        ast.parse(raw)
        return True, "정상"
    except SyntaxError as exc:
        return False, f"파이썬 문법 오류 (L{exc.lineno})"
    except OSError:
        return False, "읽기 실패"


def _valid_json_dict(path: Path) -> tuple[bool, str]:
    data, err = _safe_json_strict(path)
    if err:
        return False, err
    if not isinstance(data, dict) or not data:
        return False, "비어 있거나 객체가 아님"
    return True, "정상"


def _valid_sh_file(path: Path) -> tuple[bool, str]:
    if not path.is_file():
        return False, "파일 없음"
    try:
        raw = path.read_text(encoding="utf-8", errors="ignore")
        if len(raw.strip()) < 10:
            return False, "0바이트 또는 내용 부족"
        first_line = raw.splitlines()[0] if raw.splitlines() else ""
        shell_bin = "bash" if "bash" in first_line else ("zsh" if "zsh" in first_line else "sh")
        r = subprocess.run([shell_bin, "-n", str(path)], capture_output=True, text=True, timeout=3)
        if r.returncode != 0:
            return False, "셸 문법 오류"
        return True, "정상"
    except OSError:
        return False, "읽기 실패"


def _sha12(path: Path) -> str:
    try:
        return hashlib.sha256(path.read_bytes()).hexdigest()[:12]
    except OSError:
        return ""


def _est_tokens_bytes(nbytes: int) -> int:
    return max(0, int(round(nbytes / 4.0)))


def _read_git_head_age_days(repo: Path, now_ts: float) -> tuple[bool, bool, int | None, bool]:
    """O(1) git last-commit age check without spawning git subprocesses."""
    dot_git = repo / ".git"
    if not dot_git.exists():
        return False, False, None, False
    is_worktree = dot_git.is_file()
    git_dir = dot_git
    broken_wt = False
    if is_worktree:
        try:
            first = dot_git.read_text(encoding="utf-8", errors="ignore").strip()
            if first.startswith("gitdir:"):
                gd = Path(first.split(":", 1)[1].strip())
                git_dir = gd if gd.is_absolute() else (repo / gd).resolve()
                if not git_dir.is_dir():
                    broken_wt = True
            else:
                broken_wt = True
        except OSError:
            broken_wt = True

    ts: float | None = None
    if not broken_wt:
        head_log = git_dir / "logs" / "HEAD"
        if head_log.is_file():
            try:
                sz = head_log.stat().st_size
                with head_log.open("rb") as fh:
                    if sz > 2048:
                        fh.seek(sz - 2048)
                    lines = [ln for ln in fh.read().decode("utf-8", errors="ignore").splitlines() if ln.strip()]
                if lines:
                    m = re.search(r"\b(\d{10})\s+[+-]\d{4}\t", lines[-1])
                    if m:
                        ts = float(m.group(1))
            except OSError:
                pass
        if ts is None:
            for cand in (git_dir / "HEAD", git_dir / "index"):
                if cand.is_file():
                    try:
                        ts = cand.stat().st_mtime
                        break
                    except OSError:
                        pass
    if ts is None:
        return True, is_worktree, None, broken_wt
    days = max(0, int((now_ts - ts) / 86400.0))
    return True, is_worktree, days, broken_wt


_CWD_RE = re.compile(rb'"cwd"\s*:\s*"([^"\\]+)"')
_ENTRY_RE = re.compile(rb'"entrypoint"\s*:\s*"([^"\\]+)"')
_IN_TOK_RE = re.compile(rb'"input_tokens"\s*:\s*(\d+)')
_CC_TOK_RE = re.compile(rb'"cache_creation_input_tokens"\s*:\s*(\d+)')
_CR_TOK_RE = re.compile(rb'"cache_read_input_tokens"\s*:\s*(\d+)')


def _extract_cwd_entry_usage(jsonl_path: Path) -> tuple[str | None, str | None, int | None]:
    try:
        with jsonl_path.open("rb") as fp:
            head = fp.read(8192)
            mc = _CWD_RE.search(head)
            me = _ENTRY_RE.search(head)
            cwd = str(Path(mc.group(1).decode("utf-8", errors="ignore")).expanduser()) if (mc and mc.group(1)) else None
            ent = me.group(1).decode("utf-8", errors="ignore") if (me and me.group(1)) else None
            usage_tok: int | None = None
            fp.seek(0)
            for idx, ln in enumerate(fp):
                if idx > 40:
                    break
                if b'"input_tokens"' in ln:
                    upos = ln.find(b'"usage"')
                    seg = ln[upos:upos + 500] if upos != -1 else ln
                    mi = _IN_TOK_RE.search(seg)
                    mcc = _CC_TOK_RE.search(seg)
                    mcr = _CR_TOK_RE.search(seg)
                    tot = (int(mi.group(1)) if mi else 0) + (int(mcc.group(1)) if mcc else 0) + (int(mcr.group(1)) if mcr else 0)
                    if tot > 0:
                        usage_tok = tot
                        break
        return cwd, ent, usage_tok
    except Exception:
        return None, None, None


def _collect_s4_session_index(home: Path) -> tuple[dict[str, int], dict[str, int], dict[str, int], dict[str, int]]:
    """Map repo path -> (claude_main, claude_subagents, codex_threads) + per-runtime observed spawn telemetry & usage medians."""
    claude_main: Counter[str] = Counter()
    claude_sub: Counter[str] = Counter()
    obs_spawns: Counter[str] = Counter()
    u_main: list[int] = []
    u_sub: list[int] = []
    u_exec: list[int] = []

    s4_cache_path = (
        Path(tempfile.gettempdir())
        / f"hso-s4-idx-cache-v1-{hashlib.sha256(str(home).encode()).hexdigest()[:12]}.json"
    )
    s4_cache: dict[str, Any] = {}
    try:
        if s4_cache_path.is_file():
            loaded = json.loads(s4_cache_path.read_text(encoding="utf-8"))
            if isinstance(loaded, dict):
                s4_cache = loaded
    except Exception:
        s4_cache = {}
    new_s4_cache: dict[str, Any] = {}
    s4_dirty = False

    def _cached_extract(f: Path) -> tuple[str | None, str | None, int | None]:
        nonlocal s4_dirty
        try:
            st = f.stat()
            sig = f"{f}|{st.st_mtime_ns}|{st.st_size}"
        except OSError:
            return _extract_cwd_entry_usage(f)
        hit = s4_cache.get(sig)
        if isinstance(hit, list) and len(hit) == 3:
            new_s4_cache[sig] = hit
            return hit[0], hit[1], hit[2]
        res = _extract_cwd_entry_usage(f)
        new_s4_cache[sig] = [res[0], res[1], res[2]]
        s4_dirty = True
        return res

    c_proj = home / ".claude" / "projects"
    if c_proj.is_dir():
        for pdir in c_proj.iterdir():
            if not pdir.is_dir():
                continue
            main_files = list(pdir.glob("*.jsonl"))
            sub_files = list(pdir.glob("*/subagents/*.jsonl"))
            if not main_files and not sub_files:
                continue
            fallback_cwd: str | None = None
            for mf in main_files:
                mcwd, ment, utok = _cached_extract(mf)
                if mcwd:
                    fallback_cwd = mcwd
                    claude_main[mcwd] += 1
                if ment == "sdk-cli":
                    obs_spawns["claude_exec"] += 1
                    if utok:
                        u_exec.append(utok)
                else:
                    obs_spawns["claude_main"] += 1
                    if utok:
                        u_main.append(utok)
            for sf in sub_files:
                scwd, _, utok = _cached_extract(sf)
                use_cwd = scwd or fallback_cwd
                if use_cwd:
                    claude_sub[use_cwd] += 1
                if utok:
                    u_sub.append(utok)
            obs_spawns["claude_subagent"] += len(sub_files)
    if s4_dirty and new_s4_cache:
        try:
            tmp_s4 = s4_cache_path.with_suffix(f".tmp.{os.getpid()}")
            tmp_s4.write_text(json.dumps(new_s4_cache, ensure_ascii=False), encoding="utf-8")
            os.replace(tmp_s4, s4_cache_path)
        except OSError:
            pass

    def _med(vals: list[int]) -> int:
        if not vals:
            return 0
        s = sorted(vals)
        return int(s[len(s) // 2])

    obs_spawns["med_claude_main"] = _med(u_main)
    obs_spawns["med_claude_subagent"] = _med(u_sub)
    obs_spawns["med_claude_exec"] = _med(u_exec)

    agy_brain = home / ".gemini" / "antigravity-cli" / "brain"
    if agy_brain.is_dir():
        b_dirs = [d for d in agy_brain.iterdir() if d.is_dir()]
        obs_spawns["agy_main"] = len(b_dirs)
        sub_hits = 0
        for bd in b_dirs[:80]:
            tr = bd / ".system_generated" / "logs" / "transcript.jsonl"
            if tr.is_file():
                try:
                    txt = tr.read_bytes()[:16384]
                    if b"invoke_subagent" in txt:
                        sub_hits += txt.count(b'"invoke_subagent"')
                except OSError:
                    pass
        obs_spawns["agy_subagent"] = sub_hits

    codex_by_cwd: Counter[str] = Counter()
    state_db = home / ".codex" / "state_5.sqlite"
    if state_db.is_file():
        try:
            con = sqlite3.connect(f"file:{state_db}?mode=ro", uri=True, timeout=1.0)
            for cwd, cnt in con.execute("SELECT cwd, count(*) FROM threads WHERE cwd IS NOT NULL GROUP BY cwd").fetchall():
                if cwd:
                    codex_by_cwd[str(cwd)] += int(cnt)
            for src, cnt in con.execute("SELECT source, count(*) FROM threads GROUP BY source").fetchall():
                s = str(src or "")
                if s.startswith("{") and "subagent" in s:
                    obs_spawns["codex_subagent"] += int(cnt)
                elif s == "exec":
                    obs_spawns["codex_exec"] += int(cnt)
                elif s in ("cli", "vscode"):
                    obs_spawns["codex_main"] += int(cnt)
            con.close()
        except Exception:
            pass

    return dict(claude_main), dict(claude_sub), dict(codex_by_cwd), dict(obs_spawns)


def _classify_space(repo: Path, home: Path, company_paths: set[str]) -> str:
    if repo == home:
        return "S_GLOBAL"
    name = repo.name
    rstr = str(repo)
    if name in SUITE_REPOS:
        return "S_SUITE"
    if name in ENTERPRISE_REPOS or rstr in company_paths:
        return "S_ENTERPRISE"
    if name in PRODUCT_REPOS:
        return "S_PRODUCT"
    return "S_RESEARCH_LAB"


def _discover_repositories(home: Path, workspace: Path) -> list[Path]:
    gh = home / "Documents" / "github"
    found: list[Path] = []
    seen: set[str] = set()

    def add(p: Path) -> None:
        if not p.is_dir():
            return
        rp = str(p.resolve())
        if rp == str(home.resolve()):
            return
        if rp not in seen:
            seen.add(rp)
            found.append(p)

    def looks_like_repo(p: Path) -> bool:
        return any((p / m).exists() for m in (".git", "harness.yaml", "CLAUDE.md", "AGENTS.md", "GEMINI.md", ".claude", ".agents", ".mcp.json", "README.md", "package.json", "pyproject.toml"))

    if gh.is_dir():
        for p in sorted(gh.iterdir()):
            if not p.is_dir() or p.name.startswith(".") or p.name in SKIP_REPO_NAMES:
                continue
            if (p / ".git").exists() or (p / "harness.yaml").exists() or (p / ".claude").is_dir():
                add(p)
        proj = gh / "new-idea" / "Projects"
        if proj.is_dir():
            add(proj)
            for sp in sorted(proj.iterdir()):
                if not sp.is_dir() or sp.name.startswith(".") or sp.name in SKIP_REPO_NAMES:
                    continue
                if looks_like_repo(sp):
                    add(sp)

    # Always honor explicit --workspace (both workspace itself and its direct child repos)
    if workspace.is_dir() and workspace.resolve() != home.resolve():
        if looks_like_repo(workspace):
            add(workspace)
        for sp in sorted(workspace.iterdir()):
            if not sp.is_dir() or sp.name.startswith(".") or sp.name in SKIP_REPO_NAMES:
                continue
            if looks_like_repo(sp):
                add(sp)

    return found


def _load_harnist_scan_map(home: Path, cached_scan: dict[str, Any] | None = None) -> dict[str, dict[str, Any]]:
    data = cached_scan
    if data is None:
        h_home_f = home / ".claude" / ".harnist" / "home"
        if h_home_f.is_file():
            h_repo = Path(h_home_f.read_text(encoding="utf-8").strip()).expanduser()
            h_py = h_repo / "harnist.py"
            if h_py.is_file():
                try:
                    r = subprocess.run([sys.executable, str(h_py), "scan", "--json"], capture_output=True, text=True, timeout=15)
                    if r.returncode == 0 and r.stdout.strip():
                        data = json.loads(r.stdout)
                except Exception:
                    data = None
    out: dict[str, dict[str, Any]] = {}
    if isinstance(data, dict):
        for pr in data.get("projects") or []:
            pid = pr.get("id") or pr.get("path")
            if pid:
                out[str(Path(str(pid)).expanduser().resolve())] = pr
    return out


def _inspect_launchctl_map() -> dict[str, tuple[str, str]]:
    out: dict[str, tuple[str, str]] = {}
    try:
        r = subprocess.run(["launchctl", "list"], capture_output=True, text=True, timeout=4)
        if r.returncode == 0:
            for ln in r.stdout.splitlines()[1:]:
                parts = ln.split("\t")
                if len(parts) >= 3:
                    out[parts[2].strip()] = (parts[0].strip(), parts[1].strip())
    except Exception:
        pass
    return out


def _probe_pipelines(
    home: Path,
    harnist_map: dict[str, dict[str, Any]],
    unmanaged_claude_count: int,
    shadow_rot_count: int,
    lctl: dict[str, tuple[str, str]],
) -> list[PipelineHealthRecord]:
    gh = home / "Documents" / "github"
    pipelines: list[PipelineHealthRecord] = []

    def finalize_pipe(pid: str, name_ko: str, name_en: str, space_id: str, stages: list[PipelineStage]) -> PipelineHealthRecord:
        for stg in stages:
            stg.setdefault("id", stg["stage_id"])  # type: ignore[typeddict-unknown-key]
        weights = {"healthy": 100.0, "quarantined": 80.0, "degraded": 55.0, "broken": 10.0}
        scores = [weights.get(s["status"], 50.0) for s in stages]
        health = round(sum(scores) / len(scores), 1) if scores else 100.0
        decay = round(100.0 - health, 1)
        broken = [s for s in stages if s["status"] == "broken"]
        degraded = [s for s in stages if s["status"] == "degraded"]
        st = "broken" if broken else ("degraded" if degraded else "healthy")
        bn = broken[0]["label_ko"] if broken else (degraded[0]["label_ko"] if degraded else "없음 (전 구간 정상)")
        axes = sorted({s["axis"] for s in stages})
        return {
            "id": pid,
            "name_ko": name_ko,
            "name_en": name_en,
            "space_id": space_id,
            "axes_touched": axes,
            "status": st,
            "health_score": health,
            "decay_score": decay,
            "bottleneck_stage": bn,
            "stages": stages,
        }

    # 1. P_WIKI_DREAM (content + AST + JSON validation — 0-byte files fail!)
    llw = gh / "new-idea" / "Projects" / "learn_llm_wiki"
    lw = gh / "llm-wiki"
    p1_stages: list[PipelineStage] = []
    rec_ok, rec_why = _valid_py_file(home / ".codex/hooks/wiki-trail/record.py")
    hub_ok, hub_why = _valid_py_file(home / ".gemini/config/hooks/agy_hub.py")
    cl_set_d, cl_set_err = _safe_json_strict(home / ".claude/settings.json")
    cl_hooks_str = json.dumps(cl_set_d.get("hooks") or {}) if isinstance(cl_set_d, dict) else ""
    cl_plugins = cl_set_d.get("enabledPlugins") if isinstance(cl_set_d, dict) and isinstance(cl_set_d.get("enabledPlugins"), dict) else {}
    cl_plugin_wiki = any(bool(v) and ("wiki-trail" in str(k) or "wiki-ledger" in str(k)) for k, v in cl_plugins.items())
    cl_trail_ok = bool(isinstance(cl_set_d, dict) and not cl_set_err and (cl_plugin_wiki or "wiki" in cl_hooks_str or "record.py" in cl_hooks_str or "ledger" in cl_hooks_str))
    trail_ok = rec_ok and hub_ok and cl_trail_ok
    p1_stages.append({"stage_id": "trail_hooks", "label_ko": "3런타임 트레일 훅", "axis": "C7", "status": "healthy" if trail_ok else "broken", "detail": "Claude·Codex·AGY wiki-trail 파이썬 훅 AST·등록 정상" if trail_ok else f"트레일 훅 이상 (claude:{'정상' if cl_trail_ok else '미등록/없음'}, record.py:{rec_why}, agy_hub.py:{hub_why})", "path_display": "~/.gemini/config/hooks/agy_hub.py"})
    cf_res = [_valid_json_dict(home / p) for p in (".claude/wiki-trail.json", ".claude/wiki-ledger.json", ".codex/wiki-trail.json")]
    conf_ok = all(ok for ok, _ in cf_res)
    p1_stages.append({"stage_id": "wiki_configs", "label_ko": "위키 라우팅 설정", "axis": "C2", "status": "healthy" if conf_ok else "broken", "detail": "개인/회사 위키 라우팅 JSON 3종 유효" if conf_ok else f"위키 설정 JSON 오류/빈 파일 ({', '.join(w for ok, w in cf_res if not ok)})", "path_display": "~/.claude/wiki-ledger.json"})
    dr_ok, dr_why = _valid_py_file(llw / "tools/dream.py")
    lg_ok, lg_why = _valid_py_file(llw / "tools/ledger.py")
    p_tools_ok = dr_ok and lg_ok
    p1_stages.append({"stage_id": "personal_wiki_engine", "label_ko": "개인 위키 dream·ledger 엔진", "axis": "C5", "status": "healthy" if p_tools_ok else "broken", "detail": "dream.py 및 ledger.py 구문·내용 검증 통과" if p_tools_ok else f"개인 위키 엔진 오류 (dream.py:{dr_why}, ledger.py:{lg_why})", "path_display": _disp(llw / "tools", home)})
    cw_ok, cw_why = _valid_py_file(lw / "tools/dream.py")
    c_wiki_ok = cw_ok and (lw / "harness.yaml").is_file() and (lw / "harness.yaml").stat().st_size > 5
    p1_stages.append({"stage_id": "company_wiki_engine", "label_ko": "회사 위키 (llm-wiki)", "axis": "C5", "status": "healthy" if c_wiki_ok else "degraded", "detail": "회사 위키 도구 및 매니페스트 정상" if c_wiki_ok else f"회사 위키 도구 이상 ({cw_why})", "path_display": _disp(lw, home)})
    d_plist = home / "Library/LaunchAgents/com.learn-llm-wiki.dream.plist"
    d_loaded = "com.learn-llm-wiki.dream" in lctl
    d_pid, d_exit = lctl.get("com.learn-llm-wiki.dream", ("-", "unloaded"))
    d_st = "healthy" if d_plist.is_file() and d_plist.stat().st_size > 20 and d_loaded and d_exit in ("0", "-") else ("broken" if not d_plist.is_file() else "degraded")
    p1_stages.append({"stage_id": "dream_daemon", "label_ko": "04:30 드림 데몬", "axis": "C7", "status": d_st, "detail": f"plist={'존재' if d_plist.is_file() else '없음'}, launchctl={'exit=' + d_exit if d_loaded else '미등록/미실행'}", "path_display": "~/Library/LaunchAgents/com.learn-llm-wiki.dream.plist"})
    pipelines.append(finalize_pipe("P_WIKI_DREAM", "LLM Wiki · 드림 지식 파이프라인", "LLM Wiki & Dream Knowledge Pipeline", "S_RESEARCH_LAB", p1_stages))

    # 2. P_HARNIST_DIET
    p2_stages: list[PipelineStage] = []
    reg_mods = [p for p in (home / ".harnist/registry").rglob("module.yaml") if p.stat().st_size > 5] if (home / ".harnist/registry").is_dir() else []
    p2_stages.append({"stage_id": "harnist_registry", "label_ko": "공유 레지스트리", "axis": "C3", "status": "healthy" if len(reg_mods) >= 9 else ("degraded" if reg_mods else "broken"), "detail": f"도메인 모듈 {len(reg_mods)}개 등록됨", "path_display": "~/.harnist/registry"})
    h_err = sum(1 for v in harnist_map.values() if v.get("status") in ("error", "conflict"))
    h_drift = sum(1 for v in harnist_map.values() if v.get("status") in ("drift", "new"))
    fleet_st = "broken" if h_err > 0 else ("degraded" if (h_drift > 0 or shadow_rot_count > 0) else "healthy")
    p2_stages.append({"stage_id": "harnist_fleet", "label_ko": "매니페스트 플릿 · O1 섀도", "axis": "C3", "status": fleet_st, "detail": f"관리 레포 {len(harnist_map)}개(오류 {h_err}, 드리프트 {h_drift}) · 미관리 .claude {unmanaged_claude_count}개 · O1 섀도 부패 {shadow_rot_count}건", "path_display": "~/Documents/github"})
    lens_files = list((home / ".claude/lens").glob("*.jsonl")) if (home / ".claude/lens").is_dir() else []
    p2_stages.append({"stage_id": "lens_telemetry", "label_ko": "Claude lens S3 텔레메트리", "axis": "C5", "status": "healthy" if lens_files else "degraded", "detail": f"lens 트레이스 {len(lens_files)}건 수집됨", "path_display": "~/.claude/lens"})
    diet_bak = home / ".agents/.backups/personal-harness-repair-20261221/hso-diet/backup_manifest.json"
    agy_sk_data, _ = _safe_json_strict(home / ".gemini/config/skills.json")
    agy_sk = agy_sk_data if isinstance(agy_sk_data, dict) else {}
    ex_cnt = sum(len(e.get("exclude") or []) for e in (agy_sk.get("entries") or []) if isinstance(e, dict))
    p2_stages.append({"stage_id": "stage3_diet", "label_ko": "Stage 3 크로스런타임 감량", "axis": "C6", "status": "healthy" if ex_cnt > 0 and diet_bak.is_file() else "degraded", "detail": f"비파괴 exclude {ex_cnt}건 적용 · 롤백 매니페스트={'보유' if diet_bak.is_file() else '없음'}", "path_display": "~/.gemini/config/skills.json"})
    guard_py = gh / "new-idea/Projects/harness-ontology/harness_guard.py"
    guard_ok, guard_why = _valid_py_file(guard_py)
    guard_st_f = home / ".agents/.state/hso-guard-state.json"
    p2_stages.append({"stage_id": "continuous_rot_guard", "label_ko": "상시 부패 경보 훅·배치", "axis": "C7", "status": "healthy" if guard_ok and guard_st_f.is_file() else "degraded", "detail": "0-토큰 SessionStart·04:30 드림 경보 활성" if (guard_ok and guard_st_f.is_file()) else f"경보기 미초기화 ({guard_why})", "path_display": _disp(guard_py, home)})
    pipelines.append(finalize_pipe("P_HARNIST_DIET", "Harnist 모듈 합성 · Stage 3 감량 파이프라인", "Harnist Synthesis & Stage 3 Diet Pipeline", "S_SUITE", p2_stages))

    # 3. P_MULTIMODEL_FOUNDRY
    p3_stages: list[PipelineStage] = []
    ocx_ok = False
    try:
        with urllib.request.urlopen("http://127.0.0.1:10100/health", timeout=0.4) as resp:
            ocx_ok = resp.status == 200
    except Exception:
        ocx_ok = False
    p3_stages.append({"stage_id": "opencodex_proxy", "label_ko": "OpenCodex 로컬 프록시", "axis": "C1", "status": "healthy" if ocx_ok else "degraded", "detail": "127.0.0.1:10100 HTTP 200 정상 응답" if ocx_ok else "프록시 미응답", "path_display": "~/Library/LaunchAgents/com.opencodex.proxy.plist"})
    asm_py_ok, asm_why = _valid_py_file(home / ".agents/skills/llm-assemble/scripts/assemble.py")
    asm_ok = asm_py_ok and all(shutil.which(c) for c in ("claude", "codex", "agy"))
    p3_stages.append({"stage_id": "llm_assemble", "label_ko": "llm-assemble 3-CLI 러너", "axis": "C6", "status": "healthy" if asm_ok else "broken", "detail": "claude·codex·agy 및 assemble.py 정상" if asm_ok else f"러너 이상 ({asm_why})", "path_display": "~/.agents/skills/llm-assemble/scripts/assemble.py"})
    fd_src = gh / "new-idea/Projects/foundry-doctor/agent_doctor/miner.py"
    fd_agy = home / ".gemini/config/plugins/foundry-doctor/agent_doctor/miner.py"
    fd_cl = home / ".claude/plugins/cache/foundry-doctor-marketplace/foundry-doctor/0.1.0/agent_doctor/miner.py"
    fd_synced = fd_src.is_file() and fd_src.stat().st_size > 20 and _sha12(fd_src) == _sha12(fd_agy) == _sha12(fd_cl)
    p3_stages.append({"stage_id": "foundry_doctor_sync", "label_ko": "foundry-doctor 3중 캐시 동기화", "axis": "C7", "status": "healthy" if fd_synced else "degraded", "detail": "원본·AGY·Claude 캐시 SHA-256 일치" if fd_synced else "플러그인 캐시 버전 불일치 또는 누락", "path_display": _disp(fd_src, home)})
    hg_py_ok, hg_why = _valid_py_file(home / ".agents/skills/hyper-goal/scripts/goal.py")
    hg_ok = hg_py_ok and (home / ".agents/skills/hyper-goal/.claude/agents/hyper-goal-builder.md").is_file()
    p3_stages.append({"stage_id": "hyper_goal_gate", "label_ko": "hyper-goal 장부·Stop 게이트", "axis": "C7", "status": "healthy" if hg_ok else "broken", "detail": "goal.py 및 builder·critic 에이전트 정상" if hg_ok else f"hyper-goal 구성 이상 ({hg_why})", "path_display": "~/.agents/skills/hyper-goal/scripts/goal.py"})
    pipelines.append(finalize_pipe("P_MULTIMODEL_FOUNDRY", "멀티모델 어셈블 · Foundry-Doctor 파이프라인", "Multi-Model Assembly & Foundry-Doctor Pipeline", "S_SUITE", p3_stages))

    # 4. P_GLOBAL_RULE_SYNC
    p4_stages: list[PipelineStage] = []
    sync_py = home / ".gemini/config/scripts/sync_from_claude.py"
    cl_md = home / ".claude/CLAUDE.md"
    gm_md = home / ".gemini/config/GEMINI.md"
    cx_md = home / ".codex/AGENTS.md"
    rules_in_sync = False
    if cl_md.is_file() and gm_md.is_file() and cx_md.is_file():
        m_cl = re.search(r"<!-- USER:START -->(.*?)<!-- USER:END -->", cl_md.read_text(encoding="utf-8", errors="ignore"), re.S)
        m_gm = re.search(r"<!-- USER:START -->(.*?)<!-- USER:END -->", gm_md.read_text(encoding="utf-8", errors="ignore"), re.S)
        m_cx = re.search(r"<!-- USER:START -->(.*?)<!-- USER:END -->", cx_md.read_text(encoding="utf-8", errors="ignore"), re.S)
        rules_in_sync = bool(m_cl and m_gm and m_cx and m_cl.group(1) == m_gm.group(1) == m_cx.group(1))
    p4_stages.append({"stage_id": "rule_sync", "label_ko": "3런타임 전역 규칙 동기화", "axis": "C2", "status": "healthy" if rules_in_sync else "degraded", "detail": "CLAUDE.md·GEMINI.md·AGENTS.md USER 블록 일치" if rules_in_sync else "전역 규칙 미동기화 또는 파일 누락", "path_display": _disp(sync_py, home)})
    kg_ok = (gh / "korean-guard").is_dir() and hub_ok
    p4_stages.append({"stage_id": "lang_tilde_guard", "label_ko": "한국어·물결표 가드", "axis": "C7", "status": "healthy" if kg_ok else "degraded", "detail": "korean-guard 및 agy_hub tilde-guard 활성" if kg_ok else "korean-guard 또는 agy_hub 미설치/오류", "path_display": "~/Documents/github/korean-guard"})
    mp_sh_ok, mp_why = _valid_sh_file(home / ".claude/mp/route.sh")
    mp_ok = mp_sh_ok and (home / ".claude/mp/skills.map").is_file() and (home / ".claude/mp/skills.map").stat().st_size > 10
    p4_stages.append({"stage_id": "mp_router", "label_ko": "숨김 스킬 mp 라우터", "axis": "C3", "status": "healthy" if mp_ok else "degraded", "detail": "route.sh 및 skills.map 정상" if mp_ok else f"mp 라우터 누락/비어 있음 ({mp_why})", "path_display": "~/.claude/mp/route.sh"})
    dc_ok, dc_why = _valid_py_file(home / ".agents/skills/divide-and-conquer/scripts/goal.py")
    p4_stages.append({"stage_id": "dc_hook", "label_ko": "divide-and-conquer 세션 훅", "axis": "C5", "status": "healthy" if dc_ok else "degraded", "detail": "SessionStart hook-context 스크립트 정상" if dc_ok else f"스크립트 누락/오류 ({dc_why})", "path_display": "~/.agents/skills/divide-and-conquer/scripts/goal.py"})
    pipelines.append(finalize_pipe("P_GLOBAL_RULE_SYNC", "3런타임 헌법 규칙 · 가드 허브 파이프라인", "3-Runtime Global Rule & Guard Hub Pipeline", "S_GLOBAL", p4_stages))

    # 5. P_PRODUCT_ASO_OPS
    p5_stages: list[PipelineStage] = []
    rl_plist = home / "Library/LaunchAgents/com.readlate.aso-ranks.plist"
    rl_script = gh / "readlate/tools/ops-fetch/fetch_aso_ranks.py"
    rl_py_ok, _ = _valid_py_file(rl_script)
    rl_loaded = "com.readlate.aso-ranks" in lctl
    rl_exit = lctl.get("com.readlate.aso-ranks", ("-", "unloaded"))[1]
    p5_stages.append({"stage_id": "readlate_aso", "label_ko": "readlate ASO 순위 수집", "axis": "C7", "status": "healthy" if rl_plist.is_file() and rl_py_ok and rl_loaded and rl_exit in ("0", "-") else "degraded", "detail": f"launchctl={'exit=' + rl_exit if rl_loaded else '미등록/미실행'} · script={'정상' if rl_py_ok else '없음/오류'}", "path_display": _disp(rl_script, home)})
    ks_plist = home / "Library/LaunchAgents/com.ksaju.aso-ranks.plist"
    ks_loaded = "com.ksaju.aso-ranks" in lctl
    ks_exit = lctl.get("com.ksaju.aso-ranks", ("-", "unloaded"))[1]
    p5_stages.append({"stage_id": "ksaju_aso", "label_ko": "k-saju ASO 순위 수집", "axis": "C7", "status": "healthy" if ks_plist.is_file() and ks_plist.stat().st_size > 20 and ks_loaded and ks_exit in ("0", "-") else "degraded", "detail": f"plist={'존재' if ks_plist.is_file() else '없음'}, launchctl={'exit=' + ks_exit if ks_loaded else '미등록/미실행'}", "path_display": "~/Library/LaunchAgents/com.ksaju.aso-ranks.plist"})
    rl_mcp_data, _ = _safe_json_strict(gh / "readlate/.mcp.json")
    rl_mcp = rl_mcp_data if isinstance(rl_mcp_data, dict) else {}
    srvs = rl_mcp.get("mcpServers") if isinstance(rl_mcp.get("mcpServers"), dict) else {}
    ios_srv = srvs.get("ios-ontology-practical") if isinstance(srvs.get("ios-ontology-practical"), dict) else {}
    ios_args = ios_srv.get("args") if isinstance(ios_srv.get("args"), list) else []
    ios_arg = str(ios_args[0]) if ios_args else ""
    ios_ok = bool(ios_arg and Path(ios_arg).is_file() and Path(ios_arg).stat().st_size > 10)
    p5_stages.append({"stage_id": "ios_ontology_mcp", "label_ko": "ios-ontology MCP · 스크린샷 팀", "axis": "C4", "status": "healthy" if ios_ok else "broken", "detail": "ios-ontology-practical MCP 경로 정상" if ios_ok else "MCP 스크립트 경로 끊김 또는 미설정", "path_display": _disp(gh / "readlate/.mcp.json", home)})
    pipelines.append(finalize_pipe("P_PRODUCT_ASO_OPS", "프로덕트 ASO · 앱스토어 운영 파이프라인", "Product ASO & App Store Ops Pipeline", "S_PRODUCT", p5_stages))

    # 6. P_HERMES_EXTERNAL_RELAY
    p6_stages: list[PipelineStage] = []
    h_pid, h_exit = lctl.get("ai.hermes.gateway", ("-", "0"))
    h_log = home / ".hermes/logs/gateway.error.log"
    h_warns = 0
    if h_log.is_file():
        try:
            tail = h_log.read_text(encoding="utf-8", errors="ignore")[-4000:]
            h_warns = len(re.findall(r"\b(WARNING|ERROR|CRITICAL)\b", tail))
        except OSError:
            pass
    h_plist = home / "Library/LaunchAgents/ai.hermes.gateway.plist"
    h_st = "broken" if (not h_plist.is_file() or h_exit not in ("0", "-")) else ("degraded" if h_warns >= 5 else "healthy")
    p6_stages.append({"stage_id": "hermes_gateway", "label_ko": "Hermes 게이트웨이 · Telegram", "axis": "C7", "status": h_st, "detail": f"pid={h_pid}, exit={h_exit}, 최근 로그 경고/오류 {h_warns}건", "path_display": "~/.hermes/logs/gateway.error.log"})
    askew_js = gh / "new-idea/Projects/shortcuts-relay/connector/dist/cli.js"
    halo_sh = gh / "new-idea/Projects/rag-chunk-bench/scripts/halo_mcp_local_bridge.sh"
    rel_ok = askew_js.is_file() and askew_js.stat().st_size > 10 and _valid_sh_file(halo_sh)[0]
    p6_stages.append({"stage_id": "mcp_relays", "label_ko": "askew · halo-company MCP 브리지", "axis": "C4", "status": "healthy" if rel_ok else "broken", "detail": "shortcuts-relay 및 halo 브리지 스크립트 정상" if rel_ok else "MCP 브리지 스크립트 누락/비어 있음", "path_display": _disp(askew_js, home)})
    disabled_plists = sorted((home / "Library/LaunchAgents").glob("*.plist.disabled")) if (home / "Library/LaunchAgents").is_dir() else []
    p6_stages.append({"stage_id": "disabled_quarantine", "label_ko": "비활성 격리 데몬 (.disabled)", "axis": "C6", "status": "quarantined" if disabled_plists else "healthy", "detail": f"격리된 비활성 데몬 {len(disabled_plists)}건 ({', '.join(p.name.replace('.plist.disabled','') for p in disabled_plists[:4])})", "path_display": "~/Library/LaunchAgents"})
    pipelines.append(finalize_pipe("P_HERMES_EXTERNAL_RELAY", "Hermes 게이트웨이 · 외부 릴레이 파이프라인", "Hermes Gateway & External Relay Pipeline", "S_ENTERPRISE", p6_stages))

    return pipelines


def _audit_single_repo(
    repo: Path,
    home: Path,
    now_ts: float,
    space_id: str,
    claude_sessions: int,
    subagent_sessions: int,
    codex_threads: int,
    harnist_entry: dict[str, Any] | None,
    canon_skills: dict[str, str],
    global_s4_skills: set[str],
    global_s4_mcps: set[str],
) -> tuple[RepoHealthRecord, list[dict[str, Any]]]:
    """Audit one repository across C1-C7 health/decay, Global-vs-Local layers, and S1-S4 local artifacts."""
    signals: list[DecaySignal] = []
    axis_penalties: dict[str, int] = {ax: 0 for ax in AXES}
    axis_configured: dict[str, bool] = {ax: False for ax in AXES}
    local_axis_tokens: dict[str, int] = {ax: 0 for ax in AXES}
    local_artifacts: list[dict[str, Any]] = []

    def add_sig(axis: str, severity: str, code: str, penalty: int, target: str, detail: str, prescription: str) -> None:
        axis_penalties[axis] = min(100, axis_penalties[axis] + penalty)
        signals.append({
            "axis": axis,
            "severity": severity,
            "code": code,
            "penalty": penalty,
            "target": target,
            "detail": detail,
            "prescription": prescription,
        })

    is_git, is_worktree, last_commit_days, broken_wt = _read_git_head_age_days(repo, now_ts)
    s4_sessions = claude_sessions + subagent_sessions + codex_threads
    if s4_sessions >= 20:
        activity_tier = "high"
    elif s4_sessions >= 3:
        activity_tier = "active"
    elif s4_sessions >= 1:
        activity_tier = "low"
    else:
        activity_tier = "dormant"

    # --- C1: Worktrees & Model Pins ---
    if is_worktree:
        axis_configured["C1"] = True
        local_artifacts.append({"axis": "C1", "space_id": space_id, "repo": repo.name, "kind": "git_worktree", "name": f"worktree:{repo.name}", "epistemic_state": "S1" if broken_wt else ("S4" if s4_sessions > 0 else "S2"), "inline_tokens": 0})
        if broken_wt:
            add_sig("C1", "critical", "broken_worktree", 50, ".git", "연결된 Git 워크트리 gitdir 대상이 깨져 있음", f"git worktree prune 또는 {repo.name} 폴더 정리")
        elif last_commit_days is not None and last_commit_days > 21:
            add_sig("C1", "moderate", "stale_worktree", 40, ".git", f"파생 Git 워크트리가 {last_commit_days}일째 방치됨", f"병합 완료 시 git worktree remove {repo.name}")

    # --- C2: Hierarchical Directives ---
    directive_names = ("CLAUDE.md", "CLAUDE.local.md", "AGENTS.md", "GEMINI.md")
    present_dirs: list[Path] = [repo / fn for fn in directive_names if (repo / fn).is_file()]
    has_claude_dir = any(p.name in ("CLAUDE.md", "CLAUDE.local.md") for p in present_dirs)
    has_agents_dir = any(p.name == "AGENTS.md" for p in present_dirs)

    if present_dirs:
        axis_configured["C2"] = True
        for dp in present_dirs:
            try:
                sz = dp.stat().st_size
                mtime_days = max(0, int((now_ts - dp.stat().st_mtime) / 86400.0))
                txt = dp.read_text(encoding="utf-8", errors="ignore")
            except OSError:
                continue
            tok = _est_tokens_bytes(sz)
            local_axis_tokens["C2"] += tok
            is_stale_path = _has_active_stale_path(txt)
            if sz == 0:
                add_sig("C2", "moderate", "empty_directive", 35, dp.name, f"지시 파일({dp.name})이 0바이트로 비어 있음", f"{dp.name}에 프로젝트 규칙 작성 또는 삭제")
            if is_stale_path:
                add_sig("C2", "critical", "stale_machine_path", 50, dp.name, "옛 머신 경로(/Users/dominic 또는 구 Projects/harnist) 잔존", f"{dp.name} 내 끊긴 절대 경로 갱신")
            if sz > 24_000:
                add_sig("C2", "moderate", "directive_over_24kb", 30, dp.name, f"지시 파일 크기 {sz:,}B (AGY 24KB 상한 초과로 잘림 위험)", f"{dp.name}을 하위 규칙 파일로 분할")
            if last_commit_days is not None and (mtime_days - last_commit_days) > 90:
                add_sig("C2", "minor", "directive_stale_lag", 25, dp.name, f"지시 파일({mtime_days}일 전)이 최근 코드 커밋({last_commit_days}일 전)보다 90일 이상 뒤처짐", f"{dp.name} 현재 구조 반영 갱신")
            dir_rt_used = (claude_sessions + subagent_sessions) > 0 if dp.name.startswith("CLAUDE") else (codex_threads > 0 if dp.name == "AGENTS.md" else s4_sessions > 0)
            ep_st = "S1" if sz == 0 else ("S4" if (dir_rt_used and not is_stale_path) else ("S2" if is_stale_path else "S3"))
            local_artifacts.append({"axis": "C2", "space_id": space_id, "repo": repo.name, "kind": "directive", "name": dp.name, "epistemic_state": ep_st, "inline_tokens": tok})

        if codex_threads >= 3 and not has_agents_dir and has_claude_dir:
            add_sig("C2", "minor", "codex_directive_asymmetry", 20, "AGENTS.md", f"Codex 스레드 {codex_threads}건이 실행되지만 AGENTS.md 미러 없음", "harness.yaml에 mirror: [AGENTS.md] 추가")
        if (claude_sessions + subagent_sessions) >= 3 and not has_claude_dir and has_agents_dir:
            add_sig("C2", "minor", "claude_directive_asymmetry", 20, "CLAUDE.md", f"Claude 세션 {claude_sessions + subagent_sessions}건이 실행되지만 CLAUDE.md 없음", "CLAUDE.md 생성 또는 harness.yaml 연결")
    else:
        if s4_sessions >= 3:
            axis_configured["C2"] = True
            add_sig("C2", "moderate", "missing_directives_active", 35, "CLAUDE.md", f"실사용 세션 {s4_sessions}건이 발생하지만 프로젝트 지시 파일(CLAUDE.md/AGENTS.md) 전무", "최소 프로젝트 CLAUDE.md 또는 AGENTS.md 작성")
        elif is_git:
            add_sig("C2", "minor", "missing_directives_dormant", 10, "CLAUDE.md", "프로젝트 로컬 지시 파일 미선언 (전역 규칙에만 의존)", "작업 재개 시 CLAUDE.md 초기화")

    # --- C3: Skills, Agents, Harnist & O1 Local Shadow Rot ---
    has_hy = (repo / "harness.yaml").is_file()
    harnist_status = (harnist_entry or {}).get("status", "unmanaged") if has_hy else "unmanaged"
    shadow_rot_collisions: list[dict[str, Any]] = []
    if has_hy:
        axis_configured["C3"] = True
        axis_configured["C6"] = True
        local_artifacts.append({"axis": "C6", "space_id": space_id, "repo": repo.name, "kind": "harness_manifest", "name": "harness.yaml", "epistemic_state": "S4" if s4_sessions > 0 else "S2", "inline_tokens": 0})
        if harnist_status in ("error", "conflict"):
            add_sig("C3", "critical", f"harnist_{harnist_status}", 65, "harness.yaml", f"harnist 매니페스트 상태={harnist_status}", f"harnist generate -m {repo.name}/harness.yaml 점검")
        elif harnist_status in ("drift", "new"):
            add_sig("C3", "moderate", f"harnist_{harnist_status}", 35, "harness.yaml", f"harnist 매니페스트 상태={harnist_status}", f"harnist generate -m {repo.name}/harness.yaml && harnist lock")

    c_dir = repo / ".claude"
    a_dir = repo / ".agents"
    local_skills_found: list[Path] = []
    local_agents_found: list[Path] = []
    for base_d in (c_dir, a_dir):
        if (base_d / "skills").is_dir():
            local_skills_found.extend(sorted((base_d / "skills").glob("*/SKILL.md")))
        if (base_d / "agents").is_dir():
            local_agents_found.extend(sorted((base_d / "agents").glob("*.md")))

    if (local_skills_found or local_agents_found) and not has_hy:
        axis_configured["C3"] = True
        add_sig("C3", "moderate", "unmanaged_local_claude", 25, ".claude/", f"harness.yaml 없이 로컬 스킬 {len(local_skills_found)}개·에이전트 {len(local_agents_found)}개를 수동 복제 관리 중", f"cd {repo.name} && harnist init 으로 선언형 전환")

    shadow_penalty_acc = 0
    for smd in local_skills_found:
        axis_configured["C3"] = True
        sname = smd.parent.name
        l_sha = _sha12(smd)
        g_sha = canon_skills.get(sname)
        mtok = min(400, max(24, _est_tokens_bytes(min(1600, smd.stat().st_size if smd.exists() else 120))))
        local_axis_tokens["C3"] += mtok
        used_s4 = (s4_sessions > 0) and (sname in global_s4_skills)
        is_upstream_pkg = (repo.name == "persona-lightsim" and sname.startswith("persona-"))
        if g_sha and l_sha and l_sha != g_sha and not is_upstream_pkg:
            shadow_rot_collisions.append({"skill_name": sname, "local_sha": l_sha, "global_sha": g_sha, "managed_by_harnist": has_hy})
            if not has_hy and shadow_penalty_acc < 75:
                pen = min(25, 75 - shadow_penalty_acc)
                shadow_penalty_acc += pen
                add_sig("C3", "critical", "o1_shadow_rot", pen, f".claude/skills/{sname}/SKILL.md", f"낡은 로컬 사본({l_sha})이 전역 정본({g_sha})을 O1 덮어쓰기로 오염시킴", f"로컬 복제본 삭제 후 ~/.agents/skills/{sname} 단일 정본 사용 또는 harnist 관리 전환")
        ep_st = "S4" if used_s4 else "S3"
        local_artifacts.append({"axis": "C3", "space_id": space_id, "repo": repo.name, "kind": "local_skill", "name": sname, "epistemic_state": ep_st, "inline_tokens": mtok})

    for agf in local_agents_found:
        axis_configured["C3"] = True
        try:
            atxt = agf.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        local_axis_tokens["C3"] += 32
        if DEPRECATED_MODEL_RE.search(atxt):
            axis_configured["C1"] = True
            add_sig("C1", "moderate", "deprecated_agent_model", 35, f"agents/{agf.name}", "구형 모델 고정(claude-3/gpt-4) 감지", f"{agf.name} frontmatter model을 inherit 또는 최신 모델로 갱신")
            local_artifacts.append({"axis": "C1", "space_id": space_id, "repo": repo.name, "kind": "agent_model_pin", "name": agf.stem, "epistemic_state": "S2", "inline_tokens": 0})
        if len(atxt.splitlines()) < 12 or not DECL_IO_RE.search(atxt) or not DECL_BOUNDS_RE.search(atxt):
            add_sig("C3", "minor", "weak_local_subagent", 20, f"agents/{agf.name}", "로컬 서브에이전트 지침의 입출력 계약 또는 금지·상한 규칙 부족", f"foundry-doctor cure 로 {agf.name} 보강")
        claude_only_s4 = claude_sessions + subagent_sessions
        local_artifacts.append({"axis": "C3", "space_id": space_id, "repo": repo.name, "kind": "local_agent", "name": agf.stem, "epistemic_state": "S3" if claude_only_s4 > 0 else "S2", "inline_tokens": 32})

    # --- C4: Local MCP Servers (.mcp.json) ---
    mcp_p = repo / ".mcp.json"
    if mcp_p.is_file():
        axis_configured["C4"] = True
        mdata, merr = _safe_json_strict(mcp_p)
        if merr or not isinstance(mdata, dict) or (mdata.get("mcpServers") is not None and not isinstance(mdata.get("mcpServers"), dict)):
            add_sig("C4", "critical", "invalid_mcp_json", 70, ".mcp.json", f".mcp.json 형식 오류 ({merr or 'mcpServers가 객체가 아님'})", ".mcp.json 스키마 복구")
            local_artifacts.append({"axis": "C4", "space_id": space_id, "repo": repo.name, "kind": "local_mcp", "name": ".mcp.json(broken)", "epistemic_state": "S1", "inline_tokens": 0})
        else:
            raw_m = mcp_p.read_text(encoding="utf-8", errors="ignore")
            if SECRET_RE.search(raw_m):
                add_sig("C4", "critical", "mcp_secret_leak", 80, ".mcp.json", ".mcp.json 내 시크릿 패턴 감지", "환경변수 참조로 분리")
            for srv, cfg in (mdata.get("mcpServers") or {}).items():
                if not isinstance(cfg, dict):
                    continue
                local_axis_tokens["C4"] += 40
                cmd = str(cfg.get("command") or "")
                args = cfg.get("args") if isinstance(cfg.get("args"), list) else []
                broken_mcp = False
                if cmd and ((cmd.startswith("/") and not Path(cmd).exists()) or (not cmd.startswith("/") and shutil.which(cmd) is None)):
                    broken_mcp = True
                    add_sig("C4", "critical", "broken_mcp_binary", 70, f".mcp.json:{srv}", f"MCP 실행 바이너리 없음: {cmd}", f".mcp.json의 {srv} command 경로 수정")
                for a in args:
                    if isinstance(a, str):
                        if a.startswith("/") and not Path(a).exists():
                            broken_mcp = True
                            add_sig("C4", "critical", "broken_mcp_arg_path", 70, f".mcp.json:{srv}", f"MCP 스크립트 경로 없음: {_disp(a, home)}", f".mcp.json의 {srv} args 경로 수정")
                        elif not a.startswith("-") and (a.startswith("./") or a.endswith((".py", ".js", ".ts", ".mjs", ".sh"))) and not (repo / a).exists():
                            broken_mcp = True
                            add_sig("C4", "critical", "broken_mcp_arg_path", 70, f".mcp.json:{srv}", f"MCP 상대 스크립트 경로 없음: {a}", f".mcp.json의 {srv} 상대 경로 확인")
                ep_st = "S1" if broken_mcp else ("S4" if (s4_sessions > 0 and srv in global_s4_mcps) else "S2")
                local_artifacts.append({"axis": "C4", "space_id": space_id, "repo": repo.name, "kind": "local_mcp", "name": srv, "epistemic_state": ep_st, "inline_tokens": 0 if broken_mcp else 40})

    # --- C5: State, Ledgers & Debug Clutter ---
    hg_dir = repo / ".hyper-goal"
    if hg_dir.is_dir():
        axis_configured["C5"] = True
        for gf in hg_dir.glob("*/goal.json"):
            gdata, gerr = _safe_json_strict(gf)
            age_d = max(0, int((now_ts - gf.stat().st_mtime) / 86400.0))
            if gerr or not isinstance(gdata, dict):
                add_sig("C5", "moderate", "invalid_hyper_goal_json", 35, str(gf.relative_to(repo)), f"손상된 hyper-goal 장부 JSON ({gerr or '객체가 아님'})", "손상된 .hyper-goal 장부 정리")
            elif gdata.get("status") not in ("done", "finished") and age_d > 7:
                add_sig("C5", "moderate", "abandoned_hyper_goal", 30, str(gf.relative_to(repo)), f"미완료 hyper-goal 장부가 {age_d}일째 방치됨", "goal.py resume 또는 goal.py pause 정리")
            local_artifacts.append({"axis": "C5", "space_id": space_id, "repo": repo.name, "kind": "hyper_goal_ledger", "name": gf.parent.name, "epistemic_state": "S4" if isinstance(gdata, dict) else "S1", "inline_tokens": 0})
    for dbg in ("firebase-debug.log", "npm-debug.log", "yarn-error.log"):
        if (repo / dbg).is_file():
            axis_configured["C5"] = True
            add_sig("C5", "minor", "debug_log_clutter", 20, dbg, f"루트에 디버그 찌꺼기 파일({dbg}) 잔존", f"rm {repo.name}/{dbg} 및 .gitignore 추가")
    q_jsonl = repo / "wiki" / "inbox" / "_trail" / "questions.jsonl"
    if q_jsonl.is_file():
        axis_configured["C5"] = True
        with q_jsonl.open("r", encoding="utf-8", errors="ignore") as qf:
            q_lines = sum(1 for _ in qf)
        if q_lines > 500:
            add_sig("C5", "moderate", "unprocessed_trail_backlog", 25, "wiki/inbox/_trail/questions.jsonl", f"미소화 위키 트레일 대기열 {q_lines}줄 누적", "tools/dream.py 실행으로 위키 소화")
        local_artifacts.append({"axis": "C5", "space_id": space_id, "repo": repo.name, "kind": "wiki_trail", "name": "questions.jsonl", "epistemic_state": "S4", "inline_tokens": 0})

    # --- C6: Execution Boundary, Role Slimming & Symlink Hygiene ---
    rt_json = repo / ".claude" / "harnist-runtime.json"
    role_names: list[str] = []
    has_role_slimming = False
    if rt_json.is_file():
        axis_configured["C6"] = True
        rtd, rterr = _safe_json_strict(rt_json)
        if rterr or not isinstance(rtd, dict):
            add_sig("C6", "moderate", "invalid_runtime_json", 40, ".claude/harnist-runtime.json", f"harnist-runtime.json 파싱 실패 ({rterr})", "harnist generate 재실행")
        else:
            role_names = sorted((rtd.get("roles") or {}).keys()) if isinstance(rtd.get("roles"), dict) else []
            has_role_slimming = len(role_names) > 0
            local_artifacts.append({"axis": "C6", "space_id": space_id, "repo": repo.name, "kind": "role_slimming", "name": "harnist-runtime.json", "epistemic_state": "S4" if (claude_sessions + subagent_sessions) > 0 else "S2", "inline_tokens": 0})
    elif has_hy:
        hytxt = (repo / "harness.yaml").read_text(encoding="utf-8", errors="ignore")
        if re.search(r"^(?:roles|profiles)\s*:", hytxt, re.M):
            has_role_slimming = True

    for sf in (repo / ".claude/settings.json", repo / ".claude/settings.local.json"):
        if sf.is_file():
            axis_configured["C6"] = True
            stxt = sf.read_text(encoding="utf-8", errors="ignore")
            sdata, serr = _safe_json_strict(sf)
            if serr or not isinstance(sdata, dict):
                add_sig("C6", "critical", "invalid_settings_json", 50, str(sf.relative_to(repo)), f"깨진 Claude 설정 JSON ({serr})", f"{sf.relative_to(repo)} JSON 문법 복구")
                local_artifacts.append({"axis": "C6", "space_id": space_id, "repo": repo.name, "kind": "repo_settings", "name": sf.name, "epistemic_state": "S1", "inline_tokens": 0})
                continue
            if "bypassPermissions" in stxt or "danger-full-access" in stxt:
                add_sig("C6", "moderate", "overpermissive_sandbox", 45, str(sf.relative_to(repo)), "위험 권한 모드(bypassPermissions/danger-full-access) 설정됨", "최소 권한(auto 또는 acceptEdits)으로 축소")
            if isinstance(sdata.get("hooks"), dict):
                axis_configured["C7"] = True
                has_broken_hook = False
                for ev, groups in sdata["hooks"].items():
                    if not isinstance(groups, list):
                        has_broken_hook = True
                        add_sig("C7", "moderate", "malformed_repo_hook", 25, f"{sf.name}:{ev}", "레포 훅 그룹이 배열(list)이 아닌 비정상 형식", f"{sf.name} hooks 스키마 수정")
                        continue
                    for grp in groups:
                        h_list = grp.get("hooks") if isinstance(grp, dict) else None
                        if h_list is not None and not isinstance(h_list, list):
                            has_broken_hook = True
                            add_sig("C7", "moderate", "malformed_repo_hook", 25, f"{sf.name}:{ev}", "레포 훅 목록이 배열(list)이 아닌 비정상 형식", f"{sf.name} hooks 스키마 수정")
                            continue
                        for hk in h_list or []:
                            if not isinstance(hk, dict):
                                has_broken_hook = True
                                add_sig("C7", "moderate", "malformed_repo_hook", 25, f"{sf.name}:{ev}", "레포 훅 항목이 객체(dict)가 아닌 비정상 형식", f"{sf.name} hooks 스키마 수정")
                                continue
                            cmd = str(hk.get("command") or "").replace("$CLAUDE_PROJECT_DIR", str(repo)).replace("${CLAUDE_PROJECT_DIR}", str(repo))
                            for tok in cmd.split():
                                ctok = tok.strip("\"'")
                                if ctok.startswith("/") and not Path(ctok).exists():
                                    has_broken_hook = True
                                    add_sig("C7", "critical", "broken_repo_hook", 60, f"{sf.name}:{ev}", f"레포 훅 실행 대상 없음: {_disp(ctok, home)}", "훅 경로 수정 또는 비활성화")
                                elif not ctok.startswith("-") and (ctok.startswith("./") or ctok.endswith((".sh", ".py", ".js", ".mjs"))) and not (repo / ctok).exists():
                                    has_broken_hook = True
                                    add_sig("C7", "critical", "broken_repo_hook", 60, f"{sf.name}:{ev}", f"레포 훅 상대 경로 대상 없음: {ctok}", "훅 상대 경로 수정 또는 비활성화")
                hk_ep = "S1" if has_broken_hook else ("S3" if (claude_sessions + subagent_sessions) > 0 else "S2")
                local_artifacts.append({"axis": "C7", "space_id": space_id, "repo": repo.name, "kind": "repo_hook", "name": sf.name, "epistemic_state": hk_ep, "inline_tokens": 0})

    if is_git and (repo / ".env").is_file():
        axis_configured["C6"] = True
        gi_txt = (repo / ".gitignore").read_text(encoding="utf-8", errors="ignore") if (repo / ".gitignore").is_file() else ""
        if ".env" not in gi_txt:
            add_sig("C6", "critical", "unignored_dotenv", 50, ".env", ".env 파일이 존재하나 .gitignore에 미등록", ".gitignore에 .env 추가")

    for sub in (".claude", ".agents", ".codex"):
        sd = repo / sub
        if sd.is_dir():
            for child in sd.rglob("*"):
                if child.is_symlink() and not child.exists():
                    axis_configured["C6"] = True
                    add_sig("C6", "moderate", "broken_local_symlink", 40, str(child.relative_to(repo)), "깨진 심볼릭 링크 잔존", f"깨진 심볼릭 링크 제거: {child.name}")
                    break

    # --- C7: Test Gate Presence & Local C7 Artifact ---
    test_dirs = [td for td in ("tests", "test", "__tests__") if (repo / td).is_dir()]
    if test_dirs:
        axis_configured["C7"] = True
        local_artifacts.append({"axis": "C7", "space_id": space_id, "repo": repo.name, "kind": "test_gate", "name": f"{test_dirs[0]}/", "epistemic_state": "S4" if s4_sessions > 0 else "S2", "inline_tokens": 0})
    elif space_id == "S_SUITE" or has_hy:
        axis_configured["C7"] = True
        add_sig("C7", "minor", "missing_test_gate", 20, "tests/", "하네스/관리 저장소에 자동 테스트 디렉터리 부재", "최소 계약 테스트(tests/) 추가")

    # Compute per-axis health/decay (None when unconfigured & no signals — NEVER inflate empty axes to 100%!)
    axis_scores: dict[str, dict[str, Any]] = {}
    applicable_healths: list[int] = []
    for ax in AXES:
        sig_cnt = sum(1 for s in signals if s["axis"] == ax)
        if not axis_configured[ax] and sig_cnt == 0:
            axis_scores[ax] = {"health": None, "decay": None, "configured": False, "signals": 0}
        else:
            h = max(0, 100 - axis_penalties[ax])
            d = 100 - h
            applicable_healths.append(h)
            axis_scores[ax] = {"health": h, "decay": d, "configured": axis_configured[ax], "signals": sig_cnt}

    configured_axes_count = sum(1 for ax in AXES if axis_configured[ax])
    if applicable_healths:
        mean_h = sum(applicable_healths) / len(applicable_healths)
        min_h = min(applicable_healths)
        health_score = round(0.65 * mean_h + 0.35 * min_h, 1)
        decay_score = round(100.0 - health_score, 1)
    else:
        health_score = 100.0
        decay_score = 0.0

    priority_urgency = round(decay_score * (1.0 + min(2.0, math.log10(1 + s4_sessions))), 1)
    if configured_axes_count == 0 and not signals:
        grade = "unconfigured"
    elif health_score >= 85.0:
        grade = "healthy"
    elif health_score >= 65.0:
        grade = "aging"
    elif health_score >= 45.0:
        grade = "decayed"
    else:
        grade = "critical_rot"

    # Per-repo 4-state counts (cumulative S1 >= S2 >= S3 >= S4)
    ep_counts: dict[str, Any] = {}
    for st in STATES:
        rmin = STATE_RANK[st]
        ep_counts[st] = sum(1 for a in local_artifacts if STATE_RANK.get(a["epistemic_state"], 1) >= rmin)
    s1_n = ep_counts["S1"]
    ep_counts["s4_conversion_pct"] = round((ep_counts["S4"] / s1_n) * 100.0, 1) if s1_n > 0 else 0.0

    local_inline_total = sum(local_axis_tokens.values())
    has_local_harness = bool(present_dirs or has_hy or c_dir.is_dir() or mcp_p.is_file() or a_dir.is_dir() or (repo / ".codex").is_dir())

    rec: RepoHealthRecord = {
        "id": _disp(repo, home),
        "name": repo.name,
        "path_display": _disp(repo, home),
        "space_id": space_id,
        "is_git": is_git,
        "is_worktree": is_worktree,
        "last_commit_days_ago": last_commit_days,
        "has_harness_yaml": has_hy,
        "harnist_status": harnist_status,
        "claude_sessions": claude_sessions,
        "subagent_sessions": subagent_sessions,
        "codex_threads": codex_threads,
        "s4_sessions": s4_sessions,
        "activity_tier": activity_tier,
        "health_score": health_score,
        "decay_score": decay_score,
        "priority_urgency": priority_urgency,
        "grade": grade,
        "configured_axes_count": configured_axes_count,
        "axis_scores": axis_scores,
        "local_layer": {
            "has_local_harness": has_local_harness,
            "local_inline_tokens": local_inline_total,
            "local_axis_tokens": local_axis_tokens,
            "local_axes_present": [ax for ax in AXES if axis_configured[ax]],
            "has_role_slimming": has_role_slimming,
            "role_names": role_names,
            "shadow_rot_count": len(shadow_rot_collisions),
            "shadow_rot_collisions": shadow_rot_collisions,
            "unmanaged_claude": bool((local_skills_found or local_agents_found) and not has_hy),
        },
        "epistemic_counts": ep_counts,
        "decay_signals": signals,
    }
    return rec, local_artifacts


def _build_global_virtual_record(
    home: Path,
    global_artifacts: list[dict[str, Any]],
    personal_integrity: dict[str, Any] | None,
) -> RepoHealthRecord:
    """Synthesize the S_GLOBAL (~/) virtual root health record from global artifacts & integrity."""
    pi = personal_integrity or {"failures": 0, "warnings": 0, "issues": []}
    axis_penalties: dict[str, int] = {ax: 0 for ax in AXES}
    signals: list[DecaySignal] = []

    circuit_to_axis = {
        "hooks_and_hub": "C7",
        "plugins_and_marketplaces": "C3",
        "wiki_circuit": "C5",
        "mcp_binaries": "C4",
        "harnist_fleet": "C3",
        "launchd_daemons": "C7",
    }
    for iss in pi.get("issues") or []:
        ax = circuit_to_axis.get(str(iss.get("circuit") or ""), "C7")
        sev = "critical" if iss.get("severity") == "FAIL" else "moderate"
        pen = 40 if sev == "critical" else 18
        axis_penalties[ax] = min(100, axis_penalties[ax] + pen)
        signals.append({
            "axis": ax,
            "severity": sev,
            "code": f"global_{iss.get('circuit', 'integrity')}",
            "penalty": pen,
            "target": str(iss.get("item") or "global"),
            "detail": str(iss.get("detail") or ""),
            "prescription": f"{iss.get('path_display', '~/')} 점검 및 복구",
        })

    # Apply the SAME C1/C2/C3/C6 decay standards to Global (~/) as project-local repos
    for gdir in (home / ".claude/CLAUDE.md", home / ".gemini/config/GEMINI.md", home / ".codex/AGENTS.md"):
        if gdir.is_file():
            try:
                gsz = gdir.stat().st_size
                gtxt = gdir.read_text(encoding="utf-8", errors="ignore")
            except OSError:
                continue
            if gsz == 0:
                axis_penalties["C2"] = min(100, axis_penalties["C2"] + 35)
                signals.append({"axis": "C2", "severity": "moderate", "code": "global_empty_directive", "penalty": 35, "target": _disp(gdir, home), "detail": "전역 지시 파일이 0바이트로 비어 있음", "prescription": f"{_disp(gdir, home)} 내용 점검"})
            if _has_active_stale_path(gtxt):
                axis_penalties["C2"] = min(100, axis_penalties["C2"] + 50)
                signals.append({"axis": "C2", "severity": "critical", "code": "global_stale_machine_path", "penalty": 50, "target": _disp(gdir, home), "detail": "전역 지시 파일에 옛 머신 경로(/Users/dominic) 잔존", "prescription": f"{_disp(gdir, home)} 경로 갱신"})
            if gsz > 24_000:
                axis_penalties["C2"] = min(100, axis_penalties["C2"] + 30)
                signals.append({"axis": "C2", "severity": "moderate", "code": "global_directive_over_24kb", "penalty": 30, "target": _disp(gdir, home), "detail": f"전역 지시 파일 크기 {gsz:,}B (24KB 상한 초과)", "prescription": f"{_disp(gdir, home)} 분할 슬리밍"})

    g_cset = home / ".claude/settings.json"
    if g_cset.is_file():
        try:
            g_stxt = g_cset.read_text(encoding="utf-8", errors="ignore")
            if "bypassPermissions" in g_stxt or "danger-full-access" in g_stxt:
                axis_penalties["C6"] = min(100, axis_penalties["C6"] + 45)
                signals.append({"axis": "C6", "severity": "moderate", "code": "global_overpermissive_sandbox", "penalty": 45, "target": "~/.claude/settings.json", "detail": "전역 설정에 위험 권한 모드(bypassPermissions/danger-full-access) 활성", "prescription": "최소 권한 모드로 축소"})
        except OSError:
            pass

    g_ag_dir = home / ".claude/agents"
    if g_ag_dir.is_dir():
        weak_g_pen = 0
        for gaf in sorted(g_ag_dir.glob("*.md")):
            try:
                gatxt = gaf.read_text(encoding="utf-8", errors="ignore")
            except OSError:
                continue
            if "<!-- generated-by: opencodex -->" in gatxt:
                continue
            if DEPRECATED_MODEL_RE.search(gatxt):
                axis_penalties["C1"] = min(100, axis_penalties["C1"] + 35)
                signals.append({"axis": "C1", "severity": "moderate", "code": "global_deprecated_agent_model", "penalty": 35, "target": f"~/.claude/agents/{gaf.name}", "detail": "전역 에이전트에 구형 모델(claude-3/gpt-4) 고정", "prescription": f"{gaf.name} 모델 갱신"})
            if (len(gatxt.splitlines()) < 12 or not DECL_IO_RE.search(gatxt) or not DECL_BOUNDS_RE.search(gatxt)) and weak_g_pen < 60:
                pen = min(15, 60 - weak_g_pen)
                weak_g_pen += pen
                axis_penalties["C3"] = min(100, axis_penalties["C3"] + pen)
                signals.append({"axis": "C3", "severity": "minor", "code": "global_weak_subagent", "penalty": pen, "target": f"~/.claude/agents/{gaf.name}", "detail": "전역 에이전트 지침의 입출력 계약 또는 상한 규칙 부족", "prescription": f"foundry-doctor cure 로 {gaf.name} 보강"})

    g_axis_tok: dict[str, int] = {ax: sum(int(a.get("inline_tokens") or 0) for a in global_artifacts if a.get("axis") == ax) for ax in AXES}
    axis_scores = {
        ax: {
            "health": max(0, 100 - axis_penalties[ax]),
            "decay": min(100, axis_penalties[ax]),
            "configured": any(a.get("axis") == ax for a in global_artifacts),
            "signals": sum(1 for s in signals if s["axis"] == ax),
        }
        for ax in AXES
    }
    hvals = [axis_scores[ax]["health"] for ax in AXES]
    health = round(0.65 * (sum(hvals) / len(hvals)) + 0.35 * min(hvals), 1)
    decay = round(100.0 - health, 1)

    ep_counts: dict[str, Any] = {}
    for st in STATES:
        rmin = STATE_RANK[st]
        ep_counts[st] = sum(1 for a in global_artifacts if STATE_RANK.get(a.get("epistemic_state", "S1"), 1) >= rmin)
    s1_n = ep_counts["S1"]
    ep_counts["s4_conversion_pct"] = round((ep_counts["S4"] / s1_n) * 100.0, 1) if s1_n > 0 else 0.0

    rt_j, _ = _safe_json_strict(home / ".claude/harnist-runtime.json")
    g_roles = sorted((rt_j.get("roles") or {}).keys()) if isinstance(rt_j, dict) and isinstance(rt_j.get("roles"), dict) else []

    return {
        "id": "~",
        "name": "~ (Global Home Harness)",
        "path_display": "~",
        "space_id": "S_GLOBAL",
        "is_git": False,
        "is_worktree": False,
        "last_commit_days_ago": 0,
        "has_harness_yaml": (home / ".harnist/manifests/global/harness.yaml").is_file(),
        "harnist_status": "clean",
        "claude_sessions": 0,
        "subagent_sessions": 0,
        "codex_threads": 0,
        "s4_sessions": 0,
        "activity_tier": "high",
        "health_score": health,
        "decay_score": decay,
        "priority_urgency": decay,
        "grade": "healthy" if health >= 85 else ("aging" if health >= 65 else "decayed"),
        "configured_axes_count": 7,
        "axis_scores": axis_scores,
        "local_layer": {
            "has_local_harness": True,
            "local_inline_tokens": sum(g_axis_tok.values()),
            "local_axis_tokens": g_axis_tok,
            "local_axes_present": list(AXES),
            "has_role_slimming": len(g_roles) > 0,
            "role_names": g_roles,
            "shadow_rot_count": 0,
            "shadow_rot_collisions": [],
            "unmanaged_claude": False,
        },
        "epistemic_counts": ep_counts,
        "decay_signals": signals,
    }


def _build_axis_space_matrix(repos: list[RepoHealthRecord], pipelines: list[PipelineHealthRecord]) -> dict[str, Any]:
    cells: list[AxisSpaceCell] = []
    by_space: list[dict[str, Any]] = []
    by_axis: list[dict[str, Any]] = []

    for sp in SPACES:
        sid = sp["id"]
        sp_repos = [r for r in repos if r["space_id"] == sid]
        sp_pipes = [p for p in pipelines if p["space_id"] == sid]
        sp_axis_healths: dict[str, float] = {}

        for ax in AXES:
            vals: list[float] = []
            decayed = 0
            issues_counter: Counter[str] = Counter()
            for r in sp_repos:
                ax_h = r["axis_scores"][ax]["health"]
                if ax_h is not None:
                    vals.append(float(ax_h))
                    if (r["axis_scores"][ax]["decay"] or 0) > 0:
                        decayed += 1
                for sig in r["decay_signals"]:
                    if sig["axis"] == ax:
                        issues_counter[f"{sig['code']} ({r['name']})"] += 1
            for pl in sp_pipes:
                for stg in pl["stages"]:
                    if stg["axis"] == ax:
                        sh = 100.0 if stg["status"] == "healthy" else (80.0 if stg["status"] == "quarantined" else (55.0 if stg["status"] == "degraded" else 10.0))
                        vals.append(sh)
                        if sh < 100.0:
                            decayed += 1
                            issues_counter[f"{pl['id']}:{stg['stage_id']}"] += 1
            if vals:
                mean_h: float | None = round(sum(vals) / len(vals), 1)
                mean_d: float | None = round(100.0 - mean_h, 1)
                sp_axis_healths[ax] = mean_h
            else:
                mean_h = None
                mean_d = None
            cells.append({
                "space_id": sid,
                "axis_id": ax,
                "health_score": mean_h,
                "decay_score": mean_d,
                "entity_count": len(vals),
                "decayed_count": decayed,
                "top_issues": [k for k, _ in issues_counter.most_common(3)],
            })

        sp_h = round(sum(sp_axis_healths.values()) / len(sp_axis_healths), 1) if sp_axis_healths else 100.0
        worst_ax = min(sp_axis_healths, key=lambda a: sp_axis_healths[a]) if sp_axis_healths else "-"
        by_space.append({
            "space_id": sid,
            "label_ko": sp["label_ko"],
            "label_en": sp["label_en"],
            "repo_count": len(sp_repos),
            "pipeline_count": len(sp_pipes),
            "health_score": sp_h,
            "decay_score": round(100.0 - sp_h, 1),
            "rotten_repos": sum(1 for r in sp_repos if r["grade"] in ("decayed", "critical_rot")),
            "aging_repos": sum(1 for r in sp_repos if r["grade"] == "aging"),
            "worst_axis": worst_ax,
        })

    for ax in AXES:
        ax_cells = [c for c in cells if c["axis_id"] == ax and c["health_score"] is not None]
        mean_h = round(sum(float(c["health_score"]) for c in ax_cells) / len(ax_cells), 1) if ax_cells else 100.0
        worst_sp = min(ax_cells, key=lambda c: float(c["health_score"]))["space_id"] if ax_cells else "S_GLOBAL"
        by_axis.append({
            "axis_id": ax,
            "health_score": mean_h,
            "decay_score": round(100.0 - mean_h, 1),
            "decayed_entities": sum(c["decayed_count"] for c in ax_cells),
            "worst_space": worst_sp,
        })

    return {"cells": cells, "by_space": by_space, "by_axis": by_axis}


def _build_epistemic_heatmaps(
    global_artifacts: list[dict[str, Any]],
    local_artifacts: list[dict[str, Any]],
) -> dict[str, Any]:
    """Build 4-State (S1..S4) x C1-C7 (all/global/local) & 4-State x 5-Space heatmaps."""
    g_norm = [
        {"axis": a.get("axis", "C3"), "space_id": "S_GLOBAL", "epistemic_state": a.get("epistemic_state", "S1"), "inline_tokens": int(a.get("inline_tokens") or 0)}
        for a in global_artifacts
    ]
    all_norm = g_norm + local_artifacts

    def build_state_axis(items: list[dict[str, Any]]) -> list[dict[str, Any]]:
        out: list[dict[str, Any]] = []
        for ax in AXES:
            ax_items = [x for x in items if x["axis"] == ax]
            s1_cnt = sum(1 for x in ax_items if STATE_RANK.get(x["epistemic_state"], 1) >= 1)
            s4_cnt = sum(1 for x in ax_items if STATE_RANK.get(x["epistemic_state"], 1) >= 4)
            zombie_gap = max(0, s1_cnt - s4_cnt)
            for st in STATES:
                rmin = STATE_RANK[st]
                matched = [x for x in ax_items if STATE_RANK.get(x["epistemic_state"], 1) >= rmin]
                cnt = len(matched)
                out.append({
                    "state_id": st,
                    "axis_id": ax,
                    "count": cnt,
                    "inline_tokens": sum(int(x["inline_tokens"]) for x in matched),
                    "pct_of_s1": round((cnt / s1_cnt) * 100.0, 1) if s1_cnt > 0 else 0.0,
                    "zombie_gap": zombie_gap,
                })
        return out

    state_by_space: list[dict[str, Any]] = []
    for sp in SPACES:
        sid = sp["id"]
        sp_items = [x for x in all_norm if x["space_id"] == sid]
        s1_cnt = sum(1 for x in sp_items if STATE_RANK.get(x["epistemic_state"], 1) >= 1)
        s4_cnt = sum(1 for x in sp_items if STATE_RANK.get(x["epistemic_state"], 1) >= 4)
        for st in STATES:
            rmin = STATE_RANK[st]
            matched = [x for x in sp_items if STATE_RANK.get(x["epistemic_state"], 1) >= rmin]
            cnt = len(matched)
            state_by_space.append({
                "space_id": sid,
                "state_id": st,
                "count": cnt,
                "inline_tokens": sum(int(x["inline_tokens"]) for x in matched),
                "pct_of_s1": round((cnt / s1_cnt) * 100.0, 1) if s1_cnt > 0 else 0.0,
                "s4_conversion_pct": round((s4_cnt / s1_cnt) * 100.0, 1) if s1_cnt > 0 else 0.0,
            })

    return {
        "state_by_axis": {
            "all": build_state_axis(all_norm),
            "global": build_state_axis(g_norm),
            "local": build_state_axis(local_artifacts),
        },
        "state_by_space": state_by_space,
    }


def _compute_runtime_axis_tokens(global_artifacts: list[dict[str, Any]]) -> dict[str, dict[str, int]]:
    """Separate single-session global inline tokens per runtime (claude / codex / agy) without cross-vendor C1 summation."""
    out: dict[str, dict[str, int]] = {}
    for rt in ("claude", "codex", "agy"):
        toks: dict[str, int] = {ax: 0 for ax in AXES}
        for a in global_artifacts:
            art_rt = str(a.get("runtime") or "")
            ax = str(a.get("axis") or "")
            if ax not in toks:
                continue
            if ax == "C1":
                if art_rt == rt:
                    toks[ax] += int(a.get("inline_tokens") or 0)
            elif art_rt == rt or (art_rt == "shared" and ax in ("C2", "C3")):
                toks[ax] += int(a.get("inline_tokens") or 0)
        out[rt] = toks
    return out


def _build_spawn_matrix(
    global_artifacts: list[dict[str, Any]],
    repos: list[RepoHealthRecord],
    obs_spawns: dict[str, int],
) -> dict[str, Any]:
    """Compute realistic per-runtime (claude/codex/agy) 7 Spawn Topologies x 7 Axes matrix with observed counts & health."""
    by_rt_toks = _compute_runtime_axis_tokens(global_artifacts)
    local_repos = [r for r in repos if r["space_id"] != "S_GLOBAL" and r["local_layer"]["has_local_harness"]]
    avg_local_axis_tok = {
        ax: int(round(sum(r["local_layer"]["local_axis_tokens"][ax] for r in local_repos) / max(1, len(local_repos))))
        for ax in AXES
    }
    repos_with_roles = sum(1 for r in local_repos if r["local_layer"]["has_role_slimming"])
    repos_with_shadow = sum(1 for r in local_repos if r["local_layer"]["shadow_rot_count"] > 0)
    role_cov_ratio = (repos_with_roles / max(1, len(local_repos)))
    shadow_ratio = (repos_with_shadow / max(1, len(local_repos)))

    wt_sessions = sum(r["claude_sessions"] + r["subagent_sessions"] for r in repos if r["is_worktree"])
    roled_sessions = sum(r["subagent_sessions"] for r in repos if r["space_id"] != "S_GLOBAL" and r["local_layer"]["has_role_slimming"])
    mode_obs_by_rt: dict[str, dict[str, int]] = {
        "claude": {
            "main_cli": obs_spawns.get("claude_main", 0),
            "fork_session": 0,
            "subagent_default": obs_spawns.get("claude_subagent", 0),
            "subagent_roled": roled_sessions,
            "teammate_worktree": wt_sessions,
            "headless_exec": obs_spawns.get("claude_exec", 0),
            "bare_amputated": 0,
        },
        "codex": {
            "main_cli": obs_spawns.get("codex_main", 0),
            "fork_session": 0,
            "subagent_default": obs_spawns.get("codex_subagent", 0),
            "subagent_roled": 0,
            "teammate_worktree": 0,
            "headless_exec": obs_spawns.get("codex_exec", 0),
            "bare_amputated": 0,
        },
        "agy": {
            "main_cli": obs_spawns.get("agy_main", 0),
            "fork_session": 0,
            "subagent_default": obs_spawns.get("agy_subagent", 0),
            "subagent_roled": 0,
            "teammate_worktree": 0,
            "headless_exec": 0,
            "bare_amputated": 0,
        },
    }

    emp_medians_claude = {
        "main_cli": obs_spawns.get("med_claude_main", 0),
        "subagent_default": obs_spawns.get("med_claude_subagent", 0),
        "headless_exec": obs_spawns.get("med_claude_exec", 0),
    }

    def build_for_runtime(rt: str) -> list[dict[str, Any]]:
        g_toks = by_rt_toks[rt]
        rt_obs = mode_obs_by_rt[rt]
        static_baseline = max(1, sum(g_toks.values()) + sum(avg_local_axis_tok.values()))
        emp_main = emp_medians_claude.get("main_cli", 0) if rt == "claude" else 0
        main_baseline = emp_main if emp_main > 0 else static_baseline
        modes_out: list[dict[str, Any]] = []
        for topo in SPAWN_TOPOLOGIES:
            g_tok = sum(int(round(g_toks[ax] * topo["global_keep"][ax])) for ax in AXES)
            l_tok = sum(int(round(avg_local_axis_tok[ax] * topo["local_keep"][ax])) for ax in AXES)
            est_eff = g_tok + l_tok + int(topo["history_overhead"])
            emp_med = emp_medians_claude.get(topo["id"], 0) if rt == "claude" else 0
            if emp_med > 0:
                eff = emp_med
                token_basis = "empirical_median"
            else:
                eff = est_eff
                token_basis = "model_estimate"
            saved_pct = round((1.0 - (eff / main_baseline)) * 100.0, 1)
            axes_cells = [
                {
                    "axis_id": ax,
                    "propagation": topo["axes"][ax],
                    "global_tokens": int(round(g_toks[ax] * topo["global_keep"][ax])),
                    "local_tokens": int(round(avg_local_axis_tok[ax] * topo["local_keep"][ax])),
                }
                for ax in AXES
            ]
            rot_exposure = "blocked" if topo["axes"]["C3"] == "cut" else ("slimmed" if topo["id"] == "subagent_roled" else "exposed")
            pen = 0.0
            if rot_exposure == "exposed" and repos_with_shadow > 0:
                pen += min(30.0, round(shadow_ratio * 120.0, 1))
            if topo["id"] == "subagent_roled" and role_cov_ratio < 0.5:
                pen += round((1.0 - role_cov_ratio) * 35.0, 1)
            if eff > 50_000:
                pen += 15.0
            m_health = round(max(0.0, 100.0 - pen), 1)
            modes_out.append({
                "id": topo["id"],
                "label_ko": topo["label_ko"],
                "label_en": topo["label_en"],
                "vessel": topo["vessel"],
                "code": topo["code"],
                "summary_ko": topo["summary_ko"],
                "runtime": rt,
                "observed_spawns": int(rt_obs.get(topo["id"], 0)),
                "token_basis": token_basis,
                "empirical_first_turn_tokens": emp_med if emp_med > 0 else None,
                "health_score": m_health,
                "decay_score": round(100.0 - m_health, 1),
                "global_tokens": g_tok,
                "local_tokens": l_tok,
                "history_overhead": int(topo["history_overhead"]),
                "effective_inline_tokens": eff,
                "saved_pct_vs_main": saved_pct,
                "rot_exposure": rot_exposure,
                "axes": axes_cells,
            })
        return modes_out

    by_runtime = {
        rt: {
            "global_axis_tokens": by_rt_toks[rt],
            "modes": build_for_runtime(rt),
        }
        for rt in ("claude", "codex", "agy")
    }
    return {
        "default_runtime": "claude",
        "global_axis_tokens": by_rt_toks["claude"],
        "global_axis_tokens_by_runtime": by_rt_toks,
        "avg_local_axis_tokens": avg_local_axis_tok,
        "repos_with_role_slimming": repos_with_roles,
        "repos_with_local_harness": len(local_repos),
        "repos_with_shadow_rot": repos_with_shadow,
        "observed_spawns_summary": obs_spawns,
        "modes": by_runtime["claude"]["modes"],
        "by_runtime": by_runtime,
    }


def build_fleet_health_report(
    home: Path,
    workspace: Path,
    *,
    global_artifacts: list[dict[str, Any]] | None = None,
    personal_integrity: dict[str, Any] | None = None,
    harnist_scan_cache: dict[str, Any] | None = None,
    s4_skill_calls: dict[str, int] | None = None,
    s4_mcp_calls: dict[str, int] | None = None,
    precollected_s4_index: tuple[dict[str, int], dict[str, int], dict[str, int], dict[str, int]] | None = None,
    precollected_lctl: dict[str, tuple[str, str]] | None = None,
) -> FleetHealthReport:
    """Run full multi-axis health & decay audit across all repos, pipelines, spaces, scopes, and spawn modes."""
    from concurrent.futures import ThreadPoolExecutor

    t0 = time.monotonic()
    now_ts = time.time()
    home = home.expanduser().resolve()
    workspace = workspace.expanduser().resolve()

    # Single source of truth: when called standalone, reuse harness_xray's exact global collectors
    g_arts = global_artifacts
    pi_data = personal_integrity
    h_cache = harnist_scan_cache
    sk_calls = s4_skill_calls
    mcp_calls = s4_mcp_calls
    s4_idx = precollected_s4_index
    lctl = precollected_lctl
    if g_arts is None or pi_data is None:
        import harness_xray

        h_tmp: dict[str, Any] = {}
        with ThreadPoolExecutor(max_workers=4) as pool:
            f_emp = pool.submit(harness_xray.probe_empirical_s3_s4, home, 150)
            f_pi = pool.submit(harness_xray.probe_personal_integrity, home, workspace, h_tmp) if pi_data is None else None
            f_s4 = pool.submit(_collect_s4_session_index, home) if s4_idx is None else None
            f_lc = pool.submit(_inspect_launchctl_map) if lctl is None else None
            emp = f_emp.result()
            if f_pi is not None:
                pi_data = f_pi.result()
                if h_cache is None and h_tmp:
                    h_cache = h_tmp
            if f_s4 is not None:
                s4_idx = f_s4.result()
            if f_lc is not None:
                lctl = f_lc.result()
        if g_arts is None:
            g_arts, _, _, _ = harness_xray.collect_artifacts(workspace, home, emp)
        if sk_calls is None:
            sk_calls = {k: int(v.get("calls_total") or 0) for k, v in (emp.get("_skill_index") or {}).items()}
        if mcp_calls is None:
            mcp_calls = {k: int(v.get("calls_total") or 0) for k, v in (emp.get("_mcp_index") or {}).items()}

    # Keep pure global artifacts so global_layer & spawn_matrix are invariant to --workspace
    g_arts = [a for a in (g_arts or []) if a.get("scope") != "workspace"]

    # Load ONLY explicit company_paths (never exclude_cwd which contains personal learn_llm_wiki!)
    company_paths: set[str] = set()
    cx_wt, _ = _safe_json_strict(home / ".codex/wiki-trail.json")
    if isinstance(cx_wt, dict):
        for p in cx_wt.get("company_paths") or []:
            company_paths.add(str(Path(str(p)).expanduser().resolve()))

    # Canonical global skills SHA-256 map (~/.agents/skills/*/SKILL.md)
    canon_skills: dict[str, str] = {}
    ag_sk = home / ".agents" / "skills"
    if ag_sk.is_dir():
        for smd in ag_sk.glob("*/SKILL.md"):
            canon_skills[smd.parent.name] = _sha12(smd)

    harnist_map = _load_harnist_scan_map(home, cached_scan=h_cache)
    claude_main_idx, claude_sub_idx, codex_cwd_idx, obs_spawns = (
        s4_idx if s4_idx is not None else _collect_s4_session_index(home)
    )
    global_s4_skills = {k for k, v in (sk_calls or {}).items() if int(v) > 0}
    global_s4_mcps = {k for k, v in (mcp_calls or {}).items() if int(v) > 0}

    repo_paths = _discover_repositories(home, workspace)
    records: list[RepoHealthRecord] = []
    all_local_artifacts: list[dict[str, Any]] = []

    global_rec = _build_global_virtual_record(home, g_arts, pi_data)
    records.append(global_rec)

    # Attribute subfolder sessions to their deepest matching repository root
    sorted_repo_strs = sorted((str(rp) for rp in repo_paths), key=len, reverse=True)

    def _roll_up_by_repo(cwd_map: dict[str, int]) -> Counter[str]:
        rolled: Counter[str] = Counter()
        for cwd_s, cnt in cwd_map.items():
            norm = cwd_s.rstrip("/")
            for rs in sorted_repo_strs:
                if norm == rs or norm.startswith(rs + "/"):
                    rolled[rs] += cnt
                    break
        return rolled

    cl_main_rolled = _roll_up_by_repo(claude_main_idx)
    cl_sub_rolled = _roll_up_by_repo(claude_sub_idx)
    cx_rolled = _roll_up_by_repo(codex_cwd_idx)

    def _audit_one(rp: Path) -> tuple[RepoHealthRecord, list[dict[str, Any]]]:
        sp_id = _classify_space(rp, home, company_paths)
        rstr = str(rp)
        cl_cnt = cl_main_rolled.get(rstr, 0)
        sub_cnt = cl_sub_rolled.get(rstr, 0)
        cx_cnt = cx_rolled.get(rstr, 0)
        h_ent = harnist_map.get(str(rp.resolve()))
        return _audit_single_repo(
            rp, home, now_ts, sp_id, cl_cnt, sub_cnt, cx_cnt, h_ent, canon_skills, global_s4_skills, global_s4_mcps
        )

    if len(repo_paths) > 4:
        with ThreadPoolExecutor(max_workers=8) as rpool:
            audited = list(rpool.map(_audit_one, repo_paths))
    else:
        audited = [_audit_one(rp) for rp in repo_paths]
    for rec, l_arts in audited:
        records.append(rec)
        all_local_artifacts.extend(l_arts)

    records.sort(key=lambda r: (-r["priority_urgency"], -r["decay_score"], r["name"].lower()))

    unmanaged_cnt = sum(1 for r in records if r["local_layer"]["unmanaged_claude"])
    shadow_rot_total = sum(int(r["local_layer"]["shadow_rot_count"]) for r in records)
    if lctl is None:
        lctl = _inspect_launchctl_map()
    pipelines = _probe_pipelines(home, harnist_map, unmanaged_cnt, shadow_rot_total, lctl)

    axis_space_matrix = _build_axis_space_matrix(records, pipelines)
    epistemic_heatmaps = _build_epistemic_heatmaps(g_arts, all_local_artifacts)
    spawn_matrix = _build_spawn_matrix(g_arts, records, obs_spawns)

    project_repos = [r for r in records if r["space_id"] != "S_GLOBAL"]
    scored_repos = [r for r in project_repos if r["grade"] != "unconfigured"]
    if scored_repos:
        mean_h = round(sum(r["health_score"] for r in scored_repos) / len(scored_repos), 1)
        mean_d = round(100.0 - mean_h, 1)
    else:
        mean_h = 100.0
        mean_d = 0.0

    rotten_cnt = sum(1 for r in project_repos if r["grade"] in ("decayed", "critical_rot"))
    priority_active_rot = sum(1 for r in project_repos if r["s4_sessions"] >= 3 and r["decay_score"] >= 15.0)
    worst_space = max(axis_space_matrix["by_space"], key=lambda x: x["decay_score"])["space_id"]
    worst_axis = max(axis_space_matrix["by_axis"], key=lambda x: x["decay_score"])["axis_id"]

    global_axis_tokens = {
        ax: sum(int(a.get("inline_tokens") or 0) for a in g_arts if a.get("axis") == ax)
        for ax in AXES
    }
    global_vs_local = {
        "global_layer": {
            "inline_tokens": sum(global_axis_tokens.values()),
            "axis_tokens": global_axis_tokens,
            "axis_tokens_by_runtime": spawn_matrix["global_axis_tokens_by_runtime"],
            "health_score": global_rec["health_score"],
            "decay_score": global_rec["decay_score"],
            "epistemic_counts": global_rec["epistemic_counts"],
            "role_names": global_rec["local_layer"]["role_names"],
        },
        "local_summary": {
            "total_project_repos": len(project_repos),
            "repos_with_local_harness": sum(1 for r in project_repos if r["local_layer"]["has_local_harness"]),
            "repos_with_harnist_yaml": sum(1 for r in project_repos if r["has_harness_yaml"]),
            "repos_with_role_slimming": sum(1 for r in project_repos if r["local_layer"]["has_role_slimming"]),
            "unmanaged_claude_repos": unmanaged_cnt,
            "shadow_rot_collisions_total": shadow_rot_total,
            "total_local_inline_tokens": sum(r["local_layer"]["local_inline_tokens"] for r in project_repos),
            "avg_local_inline_tokens": int(round(sum(r["local_layer"]["local_inline_tokens"] for r in project_repos) / max(1, len(project_repos)))),
        },
    }

    dur_ms = int(round((time.monotonic() - t0) * 1000.0))
    return {
        "generated_at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        "scan_duration_ms": dur_ms,
        "spaces": SPACES,
        "summary": {
            "repos_total": len(project_repos),
            "entities_including_global": len(records),
            "mean_health_score": mean_h,
            "mean_decay_score": mean_d,
            "healthy_repos": sum(1 for r in project_repos if r["grade"] == "healthy"),
            "aging_repos": sum(1 for r in project_repos if r["grade"] == "aging"),
            "decayed_repos": sum(1 for r in project_repos if r["grade"] == "decayed"),
            "critical_rot_repos": sum(1 for r in project_repos if r["grade"] == "critical_rot"),
            "unconfigured_repos": sum(1 for r in project_repos if r["grade"] == "unconfigured"),
            "rotten_repos_total": rotten_cnt,
            "priority_active_rot_repos": priority_active_rot,
            "unmanaged_claude_repos": unmanaged_cnt,
            "shadow_rot_collisions_total": shadow_rot_total,
            "pipelines_total": len(pipelines),
            "pipelines_healthy": sum(1 for p in pipelines if p["status"] == "healthy"),
            "pipelines_degraded": sum(1 for p in pipelines if p["status"] == "degraded"),
            "pipelines_broken": sum(1 for p in pipelines if p["status"] == "broken"),
            "worst_space": worst_space,
            "worst_axis": worst_axis,
        },
        "global_vs_local": global_vs_local,
        "axis_space_matrix": axis_space_matrix,
        "epistemic_heatmaps": epistemic_heatmaps,
        "spawn_matrix": spawn_matrix,
        "pipelines": pipelines,
        "repositories": records,
    }


def anonymize_fleet_health(fleet: dict[str, Any]) -> dict[str, Any]:
    """Scrub private repo names, private daemon/MCP names, /Users/ paths, and local details for --nda-safe."""
    alias_map: dict[str, str] = {}
    space_counters: Counter[str] = Counter()
    space_slug = {
        "S_GLOBAL": "global",
        "S_SUITE": "suite",
        "S_ENTERPRISE": "enterprise",
        "S_PRODUCT": "product",
        "S_RESEARCH_LAB": "lab",
    }
    extra_private_tokens = {
        "ksaju": "app-02",
        "k-saju": "app-02",
        "readlate": "app-01",
        "halo-company": "mcp-corp-01",
        "shortcuts-relay": "mcp-relay-01",
        "rag-chunk-bench": "corp-bridge",
        "askew": "mcp-relay-01",
        "flighty-kr": "daemon-02",
        "opencrab": "daemon-03",
        "scrum-master": "daemon-01",
        "ios-ontology-practical": "mcp-app-01",
        "ios-ontology": "mcp-app-01",
    }

    def anon_repo_name(name: str, space_id: str) -> str:
        if space_id == "S_GLOBAL" or name in PUBLIC_SUITE_ALLOWLIST or name.startswith("~"):
            return name
        if name not in alias_map:
            space_counters[space_id] += 1
            alias_map[name] = f"repo-{space_slug.get(space_id, 'local')}-{space_counters[space_id]:02d}"
        return alias_map[name]

    def scrub_text(text: str) -> str:
        out = re.sub(r"/Users/[^/\s\"']+", "~", str(text or ""))
        out = re.sub(r"~/Documents/github/[^/\s\"']+/Projects/[^/\s\"']+", "~/workspace/repo", out)
        out = re.sub(r"~/Documents/github/[^/\s\"']+", "~/repos/repo", out)
        for real_n, ali in alias_map.items():
            if len(real_n) >= 4:
                out = out.replace(real_n, ali)
        for tok, rep in extra_private_tokens.items():
            out = re.sub(re.escape(tok), rep, out, flags=re.I)
        return out

    for r in fleet.get("repositories") or []:
        anon_repo_name(r["name"], r["space_id"])

    for r in fleet.get("repositories") or []:
        an = anon_repo_name(r["name"], r["space_id"])
        r["name"] = an
        r["id"] = "~" if r["space_id"] == "S_GLOBAL" else f"~/repos/{an}"
        r["path_display"] = r["id"]
        for sig in r.get("decay_signals") or []:
            sig["target"] = scrub_text(sig["target"])
            sig["detail"] = scrub_text(sig["detail"])
            sig["prescription"] = scrub_text(sig["prescription"])
        ll = r.get("local_layer") or {}
        for idx, col in enumerate(ll.get("shadow_rot_collisions") or [], 1):
            col["skill_name"] = f"skill-local-{idx:02d}"

    for c in (fleet.get("axis_space_matrix") or {}).get("cells") or []:
        c["top_issues"] = [scrub_text(x) for x in (c.get("top_issues") or [])]

    for pl in fleet.get("pipelines") or []:
        pl["bottleneck_stage"] = scrub_text(pl.get("bottleneck_stage") or "")
        for stg in pl.get("stages") or []:
            stg["stage_id"] = scrub_text(stg.get("stage_id") or "")
            if "id" in stg:
                stg["id"] = stg["stage_id"]
            stg["label_ko"] = scrub_text(stg.get("label_ko") or "")
            stg["detail"] = scrub_text(stg.get("detail") or "")
            stg["path_display"] = scrub_text(stg.get("path_display") or "")

    return fleet


def _verify_invariants(report: FleetHealthReport) -> None:
    assert len(report["pipelines"]) == 6, f"Expected 6 pipelines, got {len(report['pipelines'])}"
    assert len(report["axis_space_matrix"]["cells"]) == 35, "Expected 5x7=35 space x axis cells"
    assert len(report["spawn_matrix"]["modes"]) == 7, "Expected 7 spawn topologies"
    assert set(report["spawn_matrix"]["by_runtime"].keys()) == {"claude", "codex", "agy"}
    for mode in report["spawn_matrix"]["modes"]:
        assert len(mode["axes"]) == 7, f"Spawn mode {mode['id']} must cover all 7 axes"
        assert "observed_spawns" in mode and "health_score" in mode
    eh = report["epistemic_heatmaps"]
    for scope_k in ("all", "global", "local"):
        cells = eh["state_by_axis"][scope_k]
        assert len(cells) == 28, f"Expected 28 4-state x axis cells for {scope_k}"
        for ax in AXES:
            by_st = {c["state_id"]: c["count"] for c in cells if c["axis_id"] == ax}
            assert by_st["S1"] >= by_st["S2"] >= by_st["S3"] >= by_st["S4"], f"Monotonicity violated on {scope_k}:{ax}: {by_st}"
    assert len(eh["state_by_space"]) == 20, "Expected 5x4=20 space x state cells"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="HSO v3.2 Multi-Axis Fleet Health & Decay Observatory")
    parser.add_argument("--workspace", default=os.getcwd())
    parser.add_argument("--json-out", help="Write fleet health report JSON to path")
    parser.add_argument("--nda-safe", action="store_true")
    parser.add_argument("--verify-cli", action="store_true", help="Assert all structural invariants and print summary")
    args = parser.parse_args(argv)

    rep = build_fleet_health_report(Path.home(), Path(args.workspace))
    if args.nda_safe:
        rep = anonymize_fleet_health(rep)
    if args.verify_cli:
        _verify_invariants(rep)

    if args.json_out:
        out_p = Path(args.json_out)
        out_p.parent.mkdir(parents=True, exist_ok=True)
        out_p.write_text(json.dumps(rep, ensure_ascii=False, indent=2), encoding="utf-8")

    s = rep["summary"]
    gl = rep["global_vs_local"]
    print(
        f"HSO v3.2 Fleet Observatory ({rep['scan_duration_ms']}ms) | "
        f"repos={s['repos_total']} (health={s['mean_health_score']}%, decay={s['mean_decay_score']}%, "
        f"priority_active_rot={s['priority_active_rot_repos']}, unmanaged_claude={s['unmanaged_claude_repos']}, O1_shadow_rot={s['shadow_rot_collisions_total']}) | "
        f"pipelines={s['pipelines_healthy']}/{s['pipelines_total']} healthy | "
        f"global={gl['global_layer']['inline_tokens']:,} tok vs local_avg={gl['local_summary']['avg_local_inline_tokens']:,} tok | "
        f"worst_space={s['worst_space']}, worst_axis={s['worst_axis']}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
