#!/usr/bin/env python3
"""HSO v3.2 Continuous Rot Guard & Zero-Token-Tax SessionStart Hook.

- `refresh`: Runs HSO v3.2 fleet health + 6-circuit integrity audit and writes a compact
  JSON cache to `~/.agents/.state/hso-guard-state.json` (plus optional `--wiki-inbox`).
- `hook-context`: O(1) <15ms fast path for Claude Code & Antigravity SessionStart hooks.
  Emits ZERO bytes (0 token tax) when healthy; emits a concise `[HSO v3.2 상시 부패 경보]`
  only when real regressions occur (broken integrity circuit, O1 shadow rot, broken pipeline,
  or priority active rot). Spawns a detached background refresh when cache exceeds TTL.

Kill switch: `touch ~/.agents/.state/HSO_GUARD_OFF`
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))


def default_state_path(home: Path) -> Path:
    return home / ".agents" / ".state" / "hso-guard-state.json"


def kill_switch_active(home: Path) -> bool:
    return (home / ".agents" / ".state" / "HSO_GUARD_OFF").exists()


def build_guard_state(home: Path, workspace: Path) -> dict[str, Any]:
    import harness_fleet
    import harness_xray

    home = home.expanduser().resolve()
    workspace = workspace.expanduser().resolve()
    h_cache: dict[str, Any] = {}
    pi = harness_xray.probe_personal_integrity(home, workspace, _harnist_cache_out=h_cache)
    fh = harness_fleet.build_fleet_health_report(
        home,
        workspace,
        personal_integrity=pi,
        harnist_scan_cache=h_cache or None,
    )
    summary = fh["summary"]
    alerts: list[str] = []

    if int(pi.get("failures") or 0) > 0:
        bad = [
            f"{iss.get('circuit')}:{iss.get('item')}"
            for iss in (pi.get("issues") or [])
            if iss.get("severity") == "FAIL"
        ][:3]
        alerts.append(
            f"물리 무결성 회로 FAIL {pi['failures']}건 ({', '.join(bad)}) — "
            "harness_xray.py 로 상세 원인 확인"
        )

    if int(summary.get("shadow_rot_collisions_total") or 0) > 0:
        rotten_o1 = [
            r["name"]
            for r in fh["repositories"]
            if (r.get("local_layer") or {}).get("shadow_rot_count", 0) > 0
        ][:3]
        alerts.append(
            f"O1 로컬 섀도 부패 {summary['shadow_rot_collisions_total']}건 "
            f"({', '.join(rotten_o1)}) — 중복 로컬 스킬 정리 또는 harnist 편입 필요"
        )

    if (home / ".harnist" / "registry").is_dir():
        broken_p = [
            f"{p['id']}({p['bottleneck_stage']})"
            for p in fh["pipelines"]
            if p.get("status") == "broken"
        ][:3]
        if broken_p:
            alerts.append(f"운영 파이프라인 중단 {len(broken_p)}건: {', '.join(broken_p)}")

    if int(summary.get("priority_active_rot_repos") or 0) > 0:
        act_rot = [
            f"{r['name']}({r['health_score']}%)"
            for r in fh["repositories"]
            if r["space_id"] != "S_GLOBAL" and r["s4_sessions"] >= 3 and r["decay_score"] >= 15.0
        ][:3]
        alerts.append(
            f"우선 수리 활성 저장소 {summary['priority_active_rot_repos']}곳 "
            f"({', '.join(act_rot)})"
        )

    return {
        "schema_version": "hso-guard-v3.2",
        "checked_at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        "checked_epoch": int(time.time()),
        "mean_health_score": summary["mean_health_score"],
        "mean_decay_score": summary["mean_decay_score"],
        "repos_total": summary["repos_total"],
        "priority_active_rot_repos": summary["priority_active_rot_repos"],
        "shadow_rot_collisions_total": summary["shadow_rot_collisions_total"],
        "integrity_status": pi.get("overall_status", "unknown"),
        "integrity_failures": int(pi.get("failures") or 0),
        "pipelines_healthy": summary["pipelines_healthy"],
        "pipelines_total": summary["pipelines_total"],
        "pipelines_broken": summary["pipelines_broken"],
        "alerts": alerts,
    }


def write_state_atomic(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    tmp.replace(path)


def format_hook_alert(state: dict[str, Any]) -> str:
    alerts = state.get("alerts") or []
    if not alerts:
        return ""
    lines = [
        f"[HSO v3.2 상시 부패 경보] 플릿 평균 건강 {state.get('mean_health_score', '?')}% · "
        f"우선수리 {state.get('priority_active_rot_repos', 0)}곳 · "
        f"O1 섀도 {state.get('shadow_rot_collisions_total', 0)}건 · "
        f"무결성 FAIL {state.get('integrity_failures', 0)}건"
    ]
    for al in alerts[:4]:
        lines.append(f"- {al}")
    return "\n".join(lines)


def cmd_refresh(args: argparse.Namespace) -> int:
    home = Path(args.home).expanduser().resolve() if args.home else Path.home().resolve()
    if kill_switch_active(home):
        return 0
    workspace = Path(args.workspace).expanduser().resolve() if args.workspace else SCRIPT_DIR
    state_path = Path(args.state_file).expanduser() if args.state_file else default_state_path(home)
    state = build_guard_state(home, workspace)
    write_state_atomic(state_path, state)
    if args.wiki_inbox:
        write_state_atomic(Path(args.wiki_inbox).expanduser(), state)
    if not args.quiet:
        print(
            f"HSO Guard refreshed | health={state['mean_health_score']}% | "
            f"priority_rot={state['priority_active_rot_repos']} | "
            f"o1_shadow={state['shadow_rot_collisions_total']} | "
            f"integrity_fail={state['integrity_failures']} | alerts={len(state['alerts'])}"
        )
    if args.strict and state["alerts"]:
        return 2
    return 0


def cmd_hook_context(args: argparse.Namespace) -> int:
    home = Path(args.home).expanduser().resolve() if args.home else Path.home().resolve()
    if kill_switch_active(home):
        return 0
    state_path = Path(args.state_file).expanduser() if args.state_file else default_state_path(home)
    ttl_sec = max(60, int(float(args.ttl_hours) * 3600))
    now = time.time()

    state: dict[str, Any] | None = None
    needs_refresh = True
    if state_path.is_file():
        try:
            state = json.loads(state_path.read_text(encoding="utf-8"))
            checked_ep = float(state.get("checked_epoch") or state_path.stat().st_mtime)
            needs_refresh = (now - checked_ep) > ttl_sec
        except Exception:
            state = None
            needs_refresh = True

    if needs_refresh and not args.no_spawn:
        try:
            cmd = [
                sys.executable,
                str(Path(__file__).resolve()),
                "refresh",
                "--state-file",
                str(state_path),
                "--quiet",
            ]
            if args.home:
                cmd.extend(["--home", str(home)])
            subprocess.Popen(
                cmd,
                stdin=subprocess.DEVNULL,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                start_new_session=True,
            )
        except Exception:
            pass

    if isinstance(state, dict):
        msg = format_hook_alert(state)
        if msg:
            print(msg)
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="HSO v3.2 Continuous Rot Guard")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_ref = sub.add_parser("refresh", help="Run fleet + integrity scan and update guard state cache")
    p_ref.add_argument("--home", help="Override home directory (for testing)")
    p_ref.add_argument("--workspace", help="Workspace directory")
    p_ref.add_argument("--state-file", help="Path to guard state JSON")
    p_ref.add_argument("--wiki-inbox", help="Optional mirror path in wiki/inbox/")
    p_ref.add_argument("--quiet", action="store_true", help="Suppress stdout summary")
    p_ref.add_argument("--strict", action="store_true", help="Exit 2 when alerts are non-empty")
    p_ref.set_defaults(func=cmd_refresh)

    p_hk = sub.add_parser("hook-context", help="Fast O(1) SessionStart hook — silent when healthy")
    p_hk.add_argument("--home", help="Override home directory (for testing)")
    p_hk.add_argument("--state-file", help="Path to guard state JSON")
    p_hk.add_argument("--ttl-hours", type=float, default=12.0, help="Background refresh TTL in hours")
    p_hk.add_argument("--no-spawn", action="store_true", help="Do not spawn background refresh")
    p_hk.set_defaults(func=cmd_hook_context)

    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
