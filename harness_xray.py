#!/usr/bin/env python3
"""Harness Standard Ontology (HSO v1.0) local X-Ray scanner.

Zero-dependency Python 3.9+ tool that probes locally installed first-party CLIs
(Claude Code, Antigravity `agy`, OpenAI Codex), desktop apps, terminal substrates,
and active workspace/home corpus files to build a deterministic, zero-secret
HSO v1.0 fingerprint and inject live data into the offline interactive Atlas.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

SCHEMA_VERSION = "hso-v1.0"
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
            "name_en": "Multiplexer & Daemon Substrate",
            "name_ko": "멀티플렉서·데몬 기판",
            "summary_ko": "모델 추론은 수행하지 않으나 PTY·비재사용 패인 ID·소켓 리스·원격 릴레이·워크트리로 에이전트 프로세스의 수명과 입출력을 지배하는 하부 기판.",
            "examples": ["herdr", "tmux", "doriterm", "codex app-server", "agy --server"],
        },
        {
            "id": "V5",
            "name_en": "Ephemeral Spawned Subagent",
            "name_ko": "파생·격리 단명 서브에이전트",
            "summary_ko": "부모 에이전트나 오케스트레이터가 태스크 패킷·제한된 도구·소유 경로·워크스페이스 격리만 부여해 띄운 단명 워커.",
            "examples": ["claude -p --bare", "codex exec", "agy invoke_subagent", "llm-assemble worker"],
        },
    ],
    "corpus_axes": [
        {
            "id": "C1",
            "name_en": "Constitutional & Vendor Core",
            "name_ko": "헌법·벤더 기저 코퍼스",
            "layer_kind": "text_corpus",
            "summary_ko": "바이너리·서버가 최상단에 박아 넣는 기본 시스템 프롬프트, 안전핀, 도구 문법, 추론 강도, 프리픽스 스냅샷 고정 정책.",
            "operators": ["O4", "O5"],
        },
        {
            "id": "C2",
            "name_en": "Hierarchical Directive Corpus",
            "name_ko": "계층형 지시 코퍼스",
            "layer_kind": "text_corpus",
            "summary_ko": "관리 정책 -> 전역(CLAUDE.md/GEMINI.md/AGENTS.md) -> 레포 루트 -> 하위 디렉터리 상향 탐색으로 합쳐지는 상시 규칙과 예산 강등.",
            "operators": ["O1", "O2", "O3", "O5"],
        },
        {
            "id": "C3",
            "name_en": "Progressive Capability Corpus",
            "name_ko": "점진 노출 능력·절차 코퍼스",
            "layer_kind": "text_corpus",
            "summary_ko": "평소에는 이름과 1줄 설명만 노출하다 트리거 시 본문(SKILL.md)이 펼쳐지는 지연 로딩 스킬·커맨드·워크플로우·플러그인 번들.",
            "operators": ["O1", "O3", "O5"],
        },
        {
            "id": "C4",
            "name_en": "Tool & External Perception Surface",
            "name_ko": "도구·외부 감각 스키마 코퍼스",
            "layer_kind": "schema_corpus",
            "summary_ko": "내장 도구, Eager/Lazy MCP 스키마, 브라우저·LSP·컴퓨터 유즈 감각 표면과 허용/차단 도구 필터.",
            "operators": ["O1", "O3", "O5"],
        },
        {
            "id": "C5",
            "name_en": "State, Memory & Artifact Ledger",
            "name_ko": "기억·상태·아티팩트 원장",
            "layer_kind": "state_corpus",
            "summary_ko": "트랜스크립트, 컨텍스트 압축 요약, 아티팩트 브레인, 로컬 SQLite·JSONL 영속 메모리에서 회수·주입되는 상태 코퍼스.",
            "operators": ["O2", "O4", "O5"],
        },
        {
            "id": "C6",
            "name_en": "Execution Boundary & Permission Envelope",
            "name_ko": "실행 경계·권한 외피",
            "layer_kind": "control_envelope",
            "summary_ko": "OS 샌드박스, 승인 모드, 폴더 신뢰 게이트, 워크트리 격리, 배타적 소유 경로 등 물리적으로 행동을 제약하는 철창.",
            "operators": ["O1", "O5", "O6"],
        },
        {
            "id": "C7",
            "name_en": "Lifecycle Interceptors & Multi-Model Loop",
            "name_ko": "생명주기 가로채기·루프 제어",
            "layer_kind": "control_envelope",
            "summary_ko": "모델 호출·도구 실행 전후에 개입하는 훅, Plan/Execute 이원 모델 교대, 교차 패밀리 크리틱과 완료 감사 영수증.",
            "operators": ["O5", "O6"],
        },
    ],
    "operators": [
        {
            "id": "O1",
            "name_en": "Override & Shadow",
            "name_ko": "우선순위 덮어쓰기·섀도잉",
            "summary_ko": "상위 범위(워크스페이스·CLI 플래그·관리 정책)가 동명의 전역 스킬·설정을 가리고 대체하는 현상.",
        },
        {
            "id": "O2",
            "name_en": "Cascade & Dedupe",
            "name_ko": "계층 누적·실경로 중복 제거",
            "summary_ko": "현재 작업 디렉터리에서 레포 루트와 홈으로 올라가며 지시 코퍼스를 누적하되 동일 실경로 파일은 1회만 주입.",
        },
        {
            "id": "O3",
            "name_en": "Demote & Lazy-Load",
            "name_ko": "예산 강등·점진 지연 로딩",
            "summary_ko": "토큰 예산(예: AGY 20,000토큰) 초과 규칙을 파일 포인터로 강등하고 스킬·Lazy MCP 본문은 호출 순간에만 로드.",
        },
        {
            "id": "O4",
            "name_en": "Snapshot & Freeze",
            "name_ko": "프리픽스 박제·캐시 고정",
            "summary_ko": "첫 턴 렌더링된 시스템 프롬프트를 대화 중 그대로 박제해 중간 파일 편집을 무시하고 프롬프트 캐시 적중을 유지.",
        },
        {
            "id": "O5",
            "name_en": "Amputate & Scrub",
            "name_ko": "코퍼스 절단·환경 세척",
            "summary_ko": "--bare, --restricted 또는 서브에이전트 스폰 시 부모의 훅·메모리·규칙·환경변수를 의도적으로 절단.",
        },
        {
            "id": "O6",
            "name_en": "Intercept & Gate",
            "name_ko": "실행 가로채기·결정론 게이트",
            "summary_ko": "PreToolUse·PreInvocation·Stop 훅과 완료 영수증·린트 래칫이 모델의 도구 호출과 종료 선언을 거부하거나 재주입.",
        },
    ],
    "lifecycle_phases": [
        {"id": "T0", "name_en": "Boot & Discovery", "name_ko": "부트·코퍼스 탐색", "axes": ["C1", "C2", "C3", "C4", "C6"]},
        {"id": "T1", "name_en": "SessionStart & Auth", "name_ko": "세션 시작·권한 봉인", "axes": ["C6", "C7"]},
        {"id": "T2", "name_en": "Prompt Assembly & Snapshot", "name_ko": "프롬프트 조립·프리픽스 박제", "axes": ["C1", "C2", "C3", "C4", "C5"]},
        {"id": "T3", "name_en": "PreInvocation & Model Call", "name_ko": "모델 호출 직전 개입·추론", "axes": ["C1", "C7"]},
        {"id": "T4", "name_en": "PreToolUse & Permission Gate", "name_ko": "도구 실행 전 검문·승인", "axes": ["C4", "C6", "C7"]},
        {"id": "T5", "name_en": "Tool Execution & Subagent Spawn", "name_ko": "도구 실행·서브에이전트 스폰", "axes": ["C4", "C6", "C7"]},
        {"id": "T6", "name_en": "PostToolUse & Compaction", "name_ko": "실행 후 훅·기억 압축", "axes": ["C5", "C7"]},
        {"id": "T7", "name_en": "Stop Gate & SessionEnd", "name_ko": "완료 감사 게이트·세션 종료", "axes": ["C5", "C7"]},
    ],
}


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


def extract_skill_meta(skill_md: Path) -> tuple[str, int, int]:
    """Return (name, total_bytes, inline_meta_tokens) without leaking full body."""
    try:
        raw = skill_md.read_bytes()
    except Exception:
        return skill_md.parent.name, 0, 0
    text = raw.decode("utf-8", errors="ignore")
    name = skill_md.parent.name
    desc = ""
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
    if not desc:
        for ln in text.splitlines():
            s = ln.strip()
            if s and not s.startswith("#") and not s.startswith("---"):
                desc = s[:140]
                break
    meta_bytes = len(f"{name}: {desc}".encode("utf-8"))
    return name, len(raw), max(12, est_tokens_from_bytes(meta_bytes))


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
                stable = sum(1 for ln in f_out.splitlines() if " stable " in ln and ln.strip().endswith("true"))
                exp = sum(1 for ln in f_out.splitlines() if "experimental" in ln or "under development" in ln)
                info["feature_flags_stable_on"] = stable
                info["feature_flags_experimental"] = exp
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


def collect_artifacts(workspace: Path, home: Path) -> tuple[list[dict[str, Any]], list[dict[str, Any]], list[str]]:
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
        }
        if extra:
            item["meta"] = extra
        artifacts.append(item)

    # C1: Vendor Core anchors (measured structural baselines)
    add_art("C1", "claude", "vendor", "vendor_core", "Claude Code Base Prompt + Snapshot Policy", None, 22_000, "always_on", extra={"snapshot_default": "on", "bare_flag": "--bare"})
    add_art("C1", "agy", "vendor", "vendor_core", "Antigravity Core + Plan/Execute Protocol", None, 26_000, "always_on", extra={"rules_budget_tokens": AGY_RULES_BUDGET_TOKENS, "rule_file_cap_bytes": AGY_RULE_FILE_CAP_BYTES})
    add_art("C1", "codex", "vendor", "vendor_core", "Codex CLI Core + Feature Flag Matrix", None, 18_000, "always_on", extra={"config_file": "~/.codex/config.toml"})

    # C2: Hierarchical Directives (Global + Workspace walk-up)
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

    # Plugin rules under ~/.gemini/config/plugins/*/rules/*.md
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
        add_art(
            "C2",
            rt,
            scope,
            "directive_rule",
            p.name if scope != "plugin" else f"{p.parent.parent.name}/{p.name}",
            p,
            sz,
            "always_on",
            extra={"exceeds_24kb_cap": sz > AGY_RULE_FILE_CAP_BYTES},
        )

    # C3: Progressive Skills & Plugins + Shadow Conflict Detection
    skill_roots: list[tuple[int, str, str, Path]] = [
        (1, "workspace", "shared", workspace / ".agents" / "skills"),
        (2, "user_shared", "shared", home / ".agents" / "skills"),
        (3, "user_claude", "claude", home / ".claude" / "skills"),
        (4, "user_gemini", "agy", home / ".gemini" / "skills"),
        (5, "plugin_gemini", "agy", home / ".gemini" / "config" / "plugins"),
        (6, "builtin_agy", "agy", home / ".gemini" / "antigravity-cli" / "builtin" / "skills"),
    ]
    by_skill_name: dict[str, list[dict[str, Any]]] = {}
    for prio, scope, rt, root in skill_roots:
        if not root.is_dir():
            continue
        glob_pat = "*/skills/*/SKILL.md" if scope == "plugin_gemini" else "*/SKILL.md"
        for smd in sorted(root.glob(glob_pat)):
            sname, sz, meta_tok = extract_skill_meta(smd)
            add_art(
                "C3",
                rt,
                scope,
                "skill",
                sname,
                smd,
                sz,
                "progressive",
                inline_tokens=meta_tok,
                extra={"priority_rank": prio, "saved_tokens": max(0, est_tokens_from_bytes(sz) - meta_tok)},
            )
            by_skill_name.setdefault(sname, []).append(
                {
                    "priority_rank": prio,
                    "scope": scope,
                    "runtime": rt,
                    "path_display": safe_display_path(smd, home),
                    "bytes": sz,
                }
            )

    shadow_conflicts: list[dict[str, Any]] = []
    for sname, entries in sorted(by_skill_name.items()):
        unique_real = {e["path_display"] for e in entries}
        if len(unique_real) > 1:
            entries.sort(key=lambda e: e["priority_rank"])
            shadow_conflicts.append(
                {
                    "skill_name": sname,
                    "winner": entries[0],
                    "shadowed": entries[1:],
                    "operator": "O1",
                }
            )

    # Claude enabledPlugins & commands
    claude_settings, err = safe_read_json(home / ".claude" / "settings.json")
    if err and err != "missing":
        diagnostics.append(f"~/.claude/settings.json: {err}")
    if isinstance(claude_settings, dict):
        enabled_plugins = claude_settings.get("enabledPlugins") or {}
        if isinstance(enabled_plugins, dict):
            for pname, enabled in sorted(enabled_plugins.items()):
                if enabled:
                    add_art("C3", "claude", "user_claude", "plugin", pname, home / ".claude" / "settings.json", 640, "progressive", inline_tokens=45)

    # C4: Tool & MCP Surface (names & schema counts only — zero secrets)
    mcp_sources: list[tuple[str, str, Path, str]] = [
        ("agy", "global", home / ".gemini" / "config" / "mcp_config.json", "mcpServers"),
        ("shared", "workspace", workspace / ".mcp.json", "mcpServers"),
        ("claude_desktop", "desktop", home / "Library" / "Application Support" / "Claude" / "claude_desktop_config.json", "mcpServers"),
    ]
    for rt, scope, mp, key in mcp_sources:
        data, merr = safe_read_json(mp)
        if merr and merr != "missing":
            diagnostics.append(f"{safe_display_path(mp, home)}: {merr}")
        if isinstance(data, dict) and isinstance(data.get(key), dict):
            for srv_name in sorted(data[key].keys()):
                add_art("C4", rt, scope, "mcp_server", srv_name, mp, 1800, "lazy_schema", inline_tokens=40)

    # Codex config.toml [mcp_servers.<name>] section names only
    codex_toml = home / ".codex" / "config.toml"
    if codex_toml.is_file():
        try:
            txt = codex_toml.read_text(encoding="utf-8", errors="ignore")
            codex_mcps = sorted(set(re.findall(r"^\[mcp_servers\.([A-Za-z0-9_.-]+)\]", txt, re.MULTILINE)))
            for srv in codex_mcps:
                if ".env" in srv or ".tools" in srv:
                    continue
                add_art("C4", "codex", "global", "mcp_server", srv, codex_toml, 1800, "lazy_schema", inline_tokens=40)
        except Exception as exc:
            diagnostics.append(f"~/.codex/config.toml: unreadable_or_malformed: {exc}")

    # AGY lazy MCP schema files
    agy_mcp_dir = home / ".gemini" / "antigravity-cli" / "mcp"
    if agy_mcp_dir.is_dir():
        for srv_dir in sorted(agy_mcp_dir.iterdir()):
            if srv_dir.is_dir():
                schemas = list(srv_dir.glob("*.json"))
                total_b = sum(s.stat().st_size for s in schemas if s.is_file())
                add_art(
                    "C4",
                    "agy",
                    "lazy_mcp",
                    "mcp_lazy_bundle",
                    f"{srv_dir.name} ({len(schemas)} tools)",
                    srv_dir,
                    total_b,
                    "lazy_schema",
                    inline_tokens=max(20, len(schemas) * 8),
                )

    # C5: State, Memory & Artifact Ledgers (file sizes only, never content)
    c5_ledgers: list[tuple[str, str, str, Path]] = [
        ("claude", "global", "session_history", home / ".claude" / "history.jsonl"),
        ("codex", "global", "sqlite_logs", home / ".codex" / "logs_2.sqlite"),
        ("codex", "global", "sqlite_memories", home / ".codex" / "memories_1.sqlite"),
        ("codex", "global", "sqlite_goals", home / ".codex" / "goals_1.sqlite"),
        ("codex", "global", "sqlite_state", home / ".codex" / ".codex-global-state.sqlite"),
        ("agy", "global", "sqlite_summaries", home / ".gemini" / "antigravity-cli" / "conversation_summaries.db"),
        ("agy", "global", "history_jsonl", home / ".gemini" / "antigravity-cli" / "history.jsonl"),
    ]
    for rt, scope, kind, lp in c5_ledgers:
        if lp.is_file():
            sz = lp.stat().st_size
            add_art("C5", rt, scope, kind, lp.name, lp, sz, "external_ledger", inline_tokens=0)

    # C6: Execution Boundary & Permission Envelope
    if isinstance(claude_settings, dict):
        perms = claude_settings.get("permissions") or {}
        if isinstance(perms, dict):
            allow_cnt = len(perms.get("allow") or []) if isinstance(perms.get("allow"), list) else 0
            def_mode = str(perms.get("defaultMode") or "default")
            add_art(
                "C6",
                "claude",
                "global",
                "permission_envelope",
                f"Claude Permissions (mode={def_mode}, allow={allow_cnt})",
                home / ".claude" / "settings.json",
                allow_cnt * 48 + 120,
                "runtime_gate",
                inline_tokens=0,
            )
    harness_yaml = workspace / "harness.yaml"
    if harness_yaml.is_file():
        add_art("C6", "shared", "workspace", "harness_manifest", "harness.yaml", harness_yaml, harness_yaml.stat().st_size, "runtime_gate", inline_tokens=0)

    # C7: Lifecycle Interceptors (Hooks)
    if isinstance(claude_settings, dict) and isinstance(claude_settings.get("hooks"), dict):
        for ev, handlers in sorted(claude_settings["hooks"].items()):
            cnt = len(handlers) if isinstance(handlers, list) else 1
            add_art("C7", "claude", "global", "lifecycle_hook", f"claude:{ev} ({cnt})", home / ".claude" / "settings.json", cnt * 180, "event_hook", inline_tokens=0)

    agy_hooks, herr = safe_read_json(home / ".gemini" / "config" / "hooks.json")
    if herr and herr != "missing":
        diagnostics.append(f"~/.gemini/config/hooks.json: {herr}")
    if isinstance(agy_hooks, dict):
        for hname, cfg in sorted(agy_hooks.items()):
            evs = [k for k in (cfg.keys() if isinstance(cfg, dict) else []) if k != "enabled"]
            add_art("C7", "agy", "global", "lifecycle_hook", f"agy:{hname} ({','.join(evs) or 'empty'})", home / ".gemini" / "config" / "hooks.json", 240, "event_hook", inline_tokens=0)

    codex_hooks, cerr = safe_read_json(home / ".codex" / "hooks.json")
    if cerr and cerr != "missing":
        diagnostics.append(f"~/.codex/hooks.json: {cerr}")
    if isinstance(codex_hooks, dict) and isinstance(codex_hooks.get("hooks"), dict):
        for ev, handlers in sorted(codex_hooks["hooks"].items()):
            cnt = len(handlers) if isinstance(handlers, list) else 1
            add_art("C7", "codex", "global", "lifecycle_hook", f"codex:{ev} ({cnt})", home / ".codex" / "hooks.json", cnt * 160, "event_hook", inline_tokens=0)

    return artifacts, shadow_conflicts, diagnostics


def build_vessel_profiles() -> list[dict[str, Any]]:
    # Control levels: locked | semi_open | progressive | sovereign | substrate | amputated
    return [
        {
            "id": "chatgpt-app",
            "name": "ChatGPT App / Web",
            "vessel": "V1",
            "summary_ko": "벤더가 시스템 프롬프트·메모리·샌드박스를 완전 통제하며 사용자는 커스텀 지침과 커넥터만 제한적으로 만지는 닫힌 GUI 그릇.",
            "axes": {"C1": "locked", "C2": "semi_open", "C3": "locked", "C4": "semi_open", "C5": "locked", "C6": "locked", "C7": "locked"},
            "scores": {"openness": 20, "observability": 15, "isolation": 85, "corpus_control": 20, "automation": 25},
        },
        {
            "id": "claude-desktop",
            "name": "Claude Desktop / Cowork",
            "vessel": "V1",
            "summary_ko": "GUI 앱이지만 claude_desktop_config.json을 통해 로컬 MCP와 신뢰 폴더(Cowork)를 부분 개방한 하이브리드 소비자 그릇.",
            "axes": {"C1": "locked", "C2": "semi_open", "C3": "progressive", "C4": "sovereign", "C5": "semi_open", "C6": "semi_open", "C7": "locked"},
            "scores": {"openness": 45, "observability": 35, "isolation": 75, "corpus_control": 40, "automation": 45},
        },
        {
            "id": "antigravity-app",
            "name": "Antigravity App (IDE)",
            "vessel": "V2",
            "summary_ko": "Plan/Execute 이원 모델 교대, 아티팩트 브레인, 브라우저, 20k 룰 예산 강등, Lazy MCP, 네이티브 서브에이전트가 통합된 워크스페이스 그릇.",
            "axes": {"C1": "locked", "C2": "sovereign", "C3": "progressive", "C4": "progressive", "C5": "sovereign", "C6": "sovereign", "C7": "sovereign"},
            "scores": {"openness": 82, "observability": 88, "isolation": 82, "corpus_control": 88, "automation": 92},
        },
        {
            "id": "claude-cli",
            "name": "Claude Code CLI (2.1)",
            "vessel": "V3",
            "summary_ko": "10종 라이프사이클 훅, 프리픽스 스냅샷 고정, --bare/--safe-mode/--restricted 레이어 탈착을 제공하는 주권형 터미널 하네스.",
            "axes": {"C1": "semi_open", "C2": "sovereign", "C3": "progressive", "C4": "sovereign", "C5": "sovereign", "C6": "sovereign", "C7": "sovereign"},
            "scores": {"openness": 94, "observability": 90, "isolation": 84, "corpus_control": 95, "automation": 92},
        },
        {
            "id": "agy-cli",
            "name": "Antigravity CLI (agy 1.6)",
            "vessel": "V3",
            "summary_ko": "5단계 우선순위 탐색, 24KB/20k 토큰 강등 법칙, ACP stdio 서버, --process-per-session 격리를 갖춘 멀티런타임 CLI 하네스.",
            "axes": {"C1": "semi_open", "C2": "sovereign", "C3": "progressive", "C4": "progressive", "C5": "sovereign", "C6": "sovereign", "C7": "sovereign"},
            "scores": {"openness": 92, "observability": 94, "isolation": 88, "corpus_control": 94, "automation": 94},
        },
        {
            "id": "codex-cli",
            "name": "OpenAI Codex CLI (0.172)",
            "vessel": "V3",
            "summary_ko": "config.toml, 40+ 피처 플래그, SQLite 상태·기억·목표 원장, app-server 데몬 및 샌드박스 실행을 결합한 터미널 하네스.",
            "axes": {"C1": "semi_open", "C2": "sovereign", "C3": "progressive", "C4": "sovereign", "C5": "sovereign", "C6": "sovereign", "C7": "semi_open"},
            "scores": {"openness": 88, "observability": 85, "isolation": 90, "corpus_control": 86, "automation": 88},
        },
        {
            "id": "herdr-substrate",
            "name": "herdr / Mux Substrate",
            "vessel": "V4",
            "summary_ko": "모델을 직접 호출하지 않고 Ghostty VT·비재사용 패인 ID(wN:pM)·PTY·워크트리로 다수 CLI 에이전트를 관제하는 하부 기판.",
            "axes": {"C1": "amputated", "C2": "amputated", "C3": "amputated", "C4": "substrate", "C5": "substrate", "C6": "substrate", "C7": "substrate"},
            "scores": {"openness": 90, "observability": 92, "isolation": 92, "corpus_control": 10, "automation": 95},
        },
        {
            "id": "spawned-subagent",
            "name": "Spawned Subagent (--bare / Worktree)",
            "vessel": "V5",
            "summary_ko": "부모의 훅·자동 메모리·전역 규칙을 절단(O5)하고 명시적 태스크 패킷과 배타적 소유 경로만 남긴 초경량 격리 워커.",
            "axes": {"C1": "semi_open", "C2": "amputated", "C3": "amputated", "C4": "semi_open", "C5": "amputated", "C6": "sovereign", "C7": "amputated"},
            "scores": {"openness": 75, "observability": 86, "isolation": 98, "corpus_control": 98, "automation": 90},
        },
    ]


def build_cli_comparison(runtimes: dict[str, Any]) -> list[dict[str, Any]]:
    return [
        {
            "cli": "Claude Code CLI",
            "version": runtimes.get("claude", {}).get("version", "unknown"),
            "directive_files": "~/.claude/CLAUDE.md -> Repo CLAUDE.md -> Subdir CLAUDE.md",
            "budget_and_demotion": "--autocompact (auto / >=100k), --system-prompt-snapshot (on), --exclude-dynamic-system-prompt-sections",
            "hooks_events": ["SessionStart", "UserPromptSubmit", "PreToolUse", "PermissionRequest", "PostToolUse", "Notification", "SubagentStop", "Stop", "StopFailure", "SessionEnd"],
            "amputation_flags": ["--bare", "--safe-mode", "--restricted", "--disable-slash-commands", "--strict-mcp-config", "--setting-sources"],
            "spawn_and_topology": "--bg/--background, --worktree, --tmux, --agents <json>, --desktop, --cloud, --remote-control",
            "state_ledger": "~/.claude/history.jsonl, projects/, sessions/, file-history/",
        },
        {
            "cli": "Antigravity CLI (agy)",
            "version": runtimes.get("agy", {}).get("version", "unknown"),
            "directive_files": "CWD->Root (GEMINI.md/AGENTS.md/.agents) > Workspace JSON > ~/.gemini/config > Builtin > Global JSON",
            "budget_and_demotion": "파일당 24,000B 상한 + 상시 규칙 전용 20,000토큰 예산 초과 시 경로 포인터로 강등(O3); 스킬/Lazy MCP 점진 노출",
            "hooks_events": ["SessionStart", "PreInvocation", "PreToolUse", "PostToolUse", "PostInvocation", "Stop"],
            "amputation_flags": ["--disable-slash-commands", "--no-server", "--sandbox", "--settings <inline-json>", "acp --include-default-customizations=false"],
            "spawn_and_topology": "Plan/Execute 이원 모델, invoke_subagent(inherit/branch/share), /swarm, run_workflow, agy acp --process-per-session, --hub",
            "state_ledger": "~/.gemini/antigravity-cli/brain/<id>/, conversation_summaries.db, history.jsonl, knowledge/",
        },
        {
            "cli": "OpenAI Codex CLI",
            "version": runtimes.get("codex", {}).get("version", "unknown"),
            "directive_files": "~/.codex/AGENTS.md -> Repo AGENTS.md + ~/.codex/config.toml (-c dotted override)",
            "budget_and_demotion": "async_compaction, compaction_image_budget, code_mode_host_output_truncation",
            "hooks_events": ["SessionStart", "UserPromptSubmit", "PostToolUse", "Stop"],
            "amputation_flags": ["codex exec", "--disable <FEATURE>", "--strict-config", "-c sandbox_permissions=...", "codex sandbox"],
            "spawn_and_topology": "codex exec / review / fork, app-server daemon, remote-control, cloud, exec-server",
            "state_ledger": "~/.codex/.codex-global-state.sqlite, logs_2.sqlite, memories_1.sqlite, goals_1.sqlite, history.jsonl",
        },
    ]


def build_spawn_simulations(artifacts: list[dict[str, Any]]) -> list[dict[str, Any]]:
    def eval_mode(
        mode_id: str,
        name: str,
        vessel: str,
        description_ko: str,
        keep_fn,
    ) -> dict[str, Any]:
        kept = []
        cut = []
        for a in artifacts:
            if keep_fn(a):
                kept.append(a)
            else:
                cut.append(a)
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
        eval_mode(
            "interactive-full",
            "Interactive Sovereign CLI (Full)",
            "V3",
            "기본 대화형 세션. 모든 전역·워크스페이스 규칙, 스킬 메타, 플러그인, 훅, MCP가 활성화됨.",
            lambda a: True,
        ),
        eval_mode(
            "claude-bare",
            "claude -p --bare (Zero-Pollution Worker)",
            "V5",
            "훅·LSP·플러그인·자동 메모리·CLAUDE.md 자동 탐색을 전부 절단(O5)하고 명시적 프롬프트만 남김.",
            lambda a: a["axis"] == "C1" and a["runtime"] == "claude",
        ),
        eval_mode(
            "claude-restricted",
            "claude --restricted (Locked Read/File Sandbox)",
            "V5",
            "명령 실행 도구·WebFetch·user/project/local 설정을 제거하고 관리 정책과 작업 폴더 경계만 유지.",
            lambda a: a["axis"] in ("C1", "C6") and a["runtime"] in ("claude", "shared"),
        ),
        eval_mode(
            "agy-research-subagent",
            "agy invoke_subagent (research read-only)",
            "V5",
            "네트워크 없는 읽기 전용 샌드박스 서브에이전트. 코어 지시와 읽기 도구만 상속하고 쓰기·훅·데스크톱 MCP 절단.",
            lambda a: a["axis"] in ("C1", "C2") and a["runtime"] in ("agy", "shared"),
        ),
        eval_mode(
            "llm-assemble-worktree",
            "llm-assemble Isolated Worktree + Owned Paths",
            "V5",
            "Git worktree + SHA-256 배타적 소유 경로 + 명시적 6필드 태스크 패킷. 불필요한 전역 플러그인·메모리 절단.",
            lambda a: a["axis"] in ("C1", "C6") or (a["axis"] == "C2" and a["scope"] == "workspace"),
        ),
    ]


def build_scan(workspace: Path, home: Path) -> dict[str, Any]:
    runtimes = probe_runtimes(home)
    artifacts, shadow_conflicts, diagnostics = collect_artifacts(workspace, home)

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
        "runtimes": runtimes,
        "corpus_axes": axis_rollups,
        "artifacts": artifacts,
        "shadow_conflicts": shadow_conflicts,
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
            "cli_installed_count": sum(1 for k in ("claude", "agy", "codex") if runtimes[k]["installed"]),
            "zero_secret_verified": True,
        },
    }

    serialized = json.dumps(report, ensure_ascii=False)
    if SECRET_KEY_PATTERNS.search(serialized):
        raise RuntimeError("Zero-Secret invariant violated: secret-like token pattern detected in scan output")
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
    parser = argparse.ArgumentParser(description="HSO v1.0 Harness X-Ray local corpus scanner")
    parser.add_argument("--workspace", default=os.getcwd(), help="Workspace directory to probe")
    parser.add_argument("--json-out", help="Write full scan JSON to this path")
    parser.add_argument("--inject-html", help="Inject live scan JSON into offline Atlas HTML")
    args = parser.parse_args(argv)

    workspace = Path(args.workspace).expanduser().resolve()
    home = Path.home().resolve()
    report = build_scan(workspace, home)

    if args.json_out:
        out_p = Path(args.json_out)
        out_p.parent.mkdir(parents=True, exist_ok=True)
        out_p.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")

    if args.inject_html:
        inject_html(Path(args.inject_html), report)

    s = report["summary"]
    print(
        f"HSO v1.0 X-Ray 완료 | artifacts={s['total_artifacts']} | "
        f"inline_tokens={s['total_inline_tokens']:,} | potential_tokens={s['total_potential_tokens']:,} | "
        f"C2_budget={s['c2_rules_budget_pct']}% | C3_progressive_savings={s['c3_progressive_savings_pct']}% | "
        f"shadows={s['shadow_conflict_count']}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
