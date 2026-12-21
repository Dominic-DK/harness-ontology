#!/usr/bin/env python3
"""Harness Standard Ontology (HSO v3.0) — Stage 3 Unified Cross-Runtime Control Plane.

Zero-dependency Python 3.9+ compiler & non-destructive controller that closes the loop across:
- harness-ontology (HSO v3.0 empirical S1-S4 telemetry)
- harnist (Claude skillOverrides / stubs + 4-vendor child profile compilation)
- Antigravity (~/.gemini/config/skills.json exclude / .agents/skills.json include_only)
- OpenAI Codex (~/.codex/config.toml skills.max_context_tokens + agents/openai.yaml policy)
- foundry-doctor (cross-runtime S4 spawn & activation telemetry bridge)
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import shutil
import sys
from pathlib import Path
from typing import Any


def _sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def compile_cross_runtime_diet(scan: dict[str, Any]) -> dict[str, Any]:
    """Build cross-runtime union-protected diet plan and runtime-native patches."""
    artifacts = scan.get("artifacts") or []
    funnel = scan.get("epistemic_funnel") or {}
    diet_table = funnel.get("diet_table") or []

    # Aggregate exact per-runtime call maps from C3 skill artifacts
    by_rt_calls: dict[str, dict[str, int]] = {}
    builtin_only_skills: set[str] = set()
    non_builtin_skills: set[str] = set()
    for a in artifacts:
        if a.get("axis") != "C3" or a.get("kind") not in ("skill", "harnist_stub"):
            continue
        nm = str(a.get("name") or "")
        if a.get("scope") == "builtin_agy":
            builtin_only_skills.add(nm)
        else:
            non_builtin_skills.add(nm)
        u = (a.get("meta") or {}).get("s4_usage") or {}
        br = u.get("by_runtime") or {}
        if nm not in by_rt_calls:
            by_rt_calls[nm] = {}
        for rt, cnt in br.items():
            by_rt_calls[nm][rt] = max(int(by_rt_calls[nm].get(rt, 0)), int(cnt))
    builtin_only_skills -= non_builtin_skills

    cross_runtime_protected: list[dict[str, Any]] = []
    safe_global_slim_candidates: list[dict[str, Any]] = []
    already_slimmed_stubs: list[str] = []
    active_common_or_narrow: list[str] = []

    for row in diet_table:
        if row.get("category") != "skill":
            continue
        nm = str(row.get("name") or "")
        if nm in builtin_only_skills:
            continue
        br = by_rt_calls.get(nm) or {}
        cl_calls = int(br.get("claude", 0))
        cx_calls = int(br.get("codex", 0))
        ag_calls = int(br.get("agy", 0))
        tot = int(row.get("calls_total") or 0)
        has_stub = bool(row.get("has_harnist_stub"))

        if has_stub:
            already_slimmed_stubs.append(nm)

        if cl_calls == 0 and (cx_calls > 0 or ag_calls > 0):
            cross_runtime_protected.append({
                "name": nm,
                "claude_calls": cl_calls,
                "codex_calls": cx_calls,
                "agy_calls": ag_calls,
                "calls_total": tot,
                "runtimes_used": list(row.get("runtimes_used") or []),
                "reason": "0 calls in Claude, but actively used in Codex/Antigravity — protected from single-runtime harnist demotion",
            })
            active_common_or_narrow.append(nm)
        elif tot > 0:
            active_common_or_narrow.append(nm)
        elif not has_stub:
            safe_global_slim_candidates.append({
                "name": nm,
                "inline_tokens": int(row.get("inline_tokens") or 0),
                "runtimes_declared": list(row.get("runtimes_declared") or []),
            })

    slim_names = [c["name"] for c in safe_global_slim_candidates]
    reclaim_tok = sum(c["inline_tokens"] for c in safe_global_slim_candidates)

    codex_emp = (scan.get("empirical_s3_s4") or {}).get("codex") or {}
    codex_budget_2pct = int(codex_emp.get("skill_budget_2pct_tokens") or 8000)
    codex_recommended_cap = min(10000, max(2000, min(codex_budget_2pct, 6000)))

    patches = {
        "claude": {
            "target_file": "~/.claude/settings.json",
            "strategy": "skillOverrides: name-only (keeps /skill invocable, hides unused descriptions from 200k 8,000-char subagent budget)",
            "skillOverrides_add": {nm: "name-only" for nm in slim_names},
            "estimated_inline_tokens_saved": reclaim_tok,
        },
        "agy": {
            "target_file": "~/.gemini/config/skills.json",
            "strategy": "entries[].exclude on ~/.agents/skills (native AGY customization filter; zero file deletion)",
            "exclude_add": slim_names,
            "workspace_include_only_template": {
                "entries": [{"path": "~/.agents/skills", "include_only": sorted(set(active_common_or_narrow))}]
            },
        },
        "codex": {
            "target_file": "~/.codex/config.toml",
            "strategy": "skills.max_context_tokens cap + per-skill agents/openai.yaml allow_implicit_invocation: false (keeps explicit $skill)",
            "config_toml_snippet": f"[skills]\nmax_context_tokens = {codex_recommended_cap}\n",
            "disable_implicit_invocation_skills": slim_names,
        },
    }

    return {
        "cross_runtime_protected": cross_runtime_protected,
        "safe_global_slim_candidates": safe_global_slim_candidates,
        "already_slimmed_stubs": sorted(set(already_slimmed_stubs)),
        "active_skills_count": len(set(active_common_or_narrow)),
        "reclaimable_inline_tokens": reclaim_tok,
        "patches": patches,
    }


def apply_diet_to_home(diet_plan: dict[str, Any], target_home: Path, backup_dir: Path) -> dict[str, Any]:
    """Non-destructively apply Claude skillOverrides and AGY skills.json exclude patches inside target_home with SHA-256 backup."""
    target_home = target_home.expanduser().resolve()
    backup_dir = backup_dir.expanduser().resolve()
    backup_dir.mkdir(parents=True, exist_ok=True)

    backups: list[dict[str, Any]] = []
    applied_changes: list[dict[str, Any]] = []

    def backup_file(fpath: Path, label: str) -> None:
        if fpath.is_file():
            raw = fpath.read_bytes()
            bpath = backup_dir / f"{label}.bak"
            bpath.write_bytes(raw)
            backups.append({
                "label": label,
                "original_path": str(fpath),
                "backup_path": str(bpath),
                "existed": True,
                "sha256": _sha256_bytes(raw),
            })
        else:
            backups.append({
                "label": label,
                "original_path": str(fpath),
                "backup_path": None,
                "existed": False,
                "sha256": None,
            })

    # 1. Claude ~/.claude/settings.json skillOverrides
    cl_add = (diet_plan.get("patches") or {}).get("claude", {}).get("skillOverrides_add") or {}
    cl_settings_p = target_home / ".claude" / "settings.json"
    backup_file(cl_settings_p, "claude_settings.json")
    cl_settings_p.parent.mkdir(parents=True, exist_ok=True)
    cl_data = json.loads(cl_settings_p.read_text(encoding="utf-8")) if cl_settings_p.is_file() else {}
    overrides = cl_data.get("skillOverrides") if isinstance(cl_data.get("skillOverrides"), dict) else {}
    added_cl = 0
    for sn, mode in cl_add.items():
        if sn not in overrides:
            overrides[sn] = mode
            added_cl += 1
    cl_data["skillOverrides"] = overrides
    cl_settings_p.write_text(json.dumps(cl_data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    applied_changes.append({"runtime": "claude", "file": str(cl_settings_p), "added_overrides": added_cl})

    # 2. AGY ~/.gemini/config/skills.json entries[].exclude
    agy_excl = (diet_plan.get("patches") or {}).get("agy", {}).get("exclude_add") or []
    agy_skills_p = target_home / ".gemini" / "config" / "skills.json"
    backup_file(agy_skills_p, "agy_skills.json")
    agy_skills_p.parent.mkdir(parents=True, exist_ok=True)
    agy_data = json.loads(agy_skills_p.read_text(encoding="utf-8")) if agy_skills_p.is_file() else {"entries": [{"path": "~/.agents/skills"}]}
    entries = agy_data.get("entries") if isinstance(agy_data.get("entries"), list) else [{"path": "~/.agents/skills"}]
    if not entries:
        entries = [{"path": "~/.agents/skills"}]
    target_ent = next((e for e in entries if isinstance(e, dict) and ".agents/skills" in str(e.get("path", ""))), entries[0])
    cur_ex = list(target_ent.get("exclude") or []) if isinstance(target_ent.get("exclude"), list) else []
    added_agy = 0
    for sn in agy_excl:
        if sn not in cur_ex:
            cur_ex.append(sn)
            added_agy += 1
    target_ent["exclude"] = cur_ex
    agy_data["entries"] = entries
    agy_skills_p.write_text(json.dumps(agy_data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    applied_changes.append({"runtime": "agy", "file": str(agy_skills_p), "added_excludes": added_agy})

    manifest_p = backup_dir / "backup_manifest.json"
    manifest = {
        "schema_version": "hso-backup-v3.0",
        "created_at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        "target_home": str(target_home),
        "backups": backups,
        "applied_changes": applied_changes,
    }
    manifest_p.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return {"status": "applied", "backup_manifest": str(manifest_p), "applied_changes": applied_changes}


def rollback_diet(backup_manifest: Path) -> dict[str, Any]:
    """Byte-for-byte SHA-256 verified rollback from a backup_manifest.json."""
    mpath = backup_manifest.expanduser().resolve()
    manifest = json.loads(mpath.read_text(encoding="utf-8"))
    restored: list[dict[str, Any]] = []
    for item in manifest.get("backups") or []:
        orig = Path(item["original_path"])
        if item.get("existed"):
            bpath = Path(item["backup_path"])
            raw = bpath.read_bytes()
            if _sha256_bytes(raw) != item.get("sha256"):
                raise RuntimeError(f"Backup integrity mismatch for {orig}")
            orig.parent.mkdir(parents=True, exist_ok=True)
            orig.write_bytes(raw)
            restored.append({"path": str(orig), "action": "restored", "sha256_verified": True})
        else:
            if orig.is_file():
                orig.unlink()
            restored.append({"path": str(orig), "action": "removed_created_file", "sha256_verified": True})
    return {"status": "rolled_back", "restored": restored}


def compile_hso_role_profiles(scan: dict[str, Any]) -> list[dict[str, Any]]:
    """Compile 4 canonical HSO V5 subagent roles across claude, codex, and agy with live token impact."""
    total_inline = int((scan.get("summary") or {}).get("total_inline_tokens") or 1)
    artifacts = scan.get("artifacts") or []
    c1_by_rt = {a["runtime"]: int(a["inline_tokens"]) for a in artifacts if a.get("axis") == "C1"}
    c2_ws = sum(int(a["inline_tokens"]) for a in artifacts if a.get("axis") == "C2" and a.get("scope") == "workspace")

    roles = [
        {
            "id": "review-readonly",
            "name": "Review / Audit Critic (Read-Only V5)",
            "vessel": "V5",
            "write": "none",
            "network": False,
            "inherit": "project",
            "persist": False,
            "targets": {
                "claude": {
                    "argv": [
                        "claude", "-p", "--setting-sources", "project", "--strict-mcp-config",
                        "--disable-slash-commands", "--tools", "Read,Glob,Grep",
                        "--permission-mode", "dontAsk", "--permission-prompts", "none",
                        "--no-session-persistence", "--output-format", "stream-json",
                    ],
                    "env": {"CLAUDE_CODE_DISABLE_AUTO_MEMORY": "1"},
                    "enforcement": {"write": "enforced", "network": "enforced", "inherit": "approx", "schema": "enforced", "persist": "enforced"},
                    "est_inline_tokens": c1_by_rt.get("claude", 6500) + c2_ws,
                },
                "codex": {
                    "argv": [
                        "codex", "exec", "-s", "read-only", "--ignore-user-config",
                        "-c", "skills.include_instructions=false", "-c", 'web_search="disabled"',
                        "--ephemeral", "--json", "-",
                    ],
                    "env": {},
                    "enforcement": {"write": "enforced", "network": "enforced", "inherit": "approx", "schema": "enforced", "persist": "enforced"},
                    "est_inline_tokens": c1_by_rt.get("codex", 5300) + c2_ws,
                },
                "agy": {
                    "argv": [
                        "agy", "--input-format", "stream-json", "--output-format", "stream-json",
                        "--disable-slash-commands", "--sandbox",
                        "--settings", '{"allowNonWorkspaceAccess":false,"enableTerminalSandbox":true,"permissions":{"allow":["read_file(*)"],"deny":["write_file(*)"]}}',
                        "--print=",
                    ],
                    "env": {"LLM_ASSEMBLE_WORKER": "1"},
                    "enforcement": {"write": "enforced", "network": "approx", "inherit": "approx", "schema": "enforced", "persist": "approx"},
                    "est_inline_tokens": c1_by_rt.get("agy", 7600) + c2_ws,
                },
            },
        },
        {
            "id": "builder-workspace",
            "name": "Isolated Builder (Workspace-Write Worktree V5)",
            "vessel": "V5",
            "write": "workspace",
            "network": False,
            "inherit": "project",
            "persist": False,
            "targets": {
                "claude": {
                    "argv": [
                        "claude", "-p", "--worktree", "--setting-sources", "project",
                        "--strict-mcp-config", "--disable-slash-commands",
                        "--tools", "Read,Glob,Grep,Edit,Write,Bash",
                        "--permission-mode", "acceptEdits", "--permission-prompts", "none",
                        "--no-session-persistence", "--output-format", "stream-json",
                    ],
                    "env": {"CLAUDE_CODE_DISABLE_AUTO_MEMORY": "1"},
                    "enforcement": {"write": "approx", "network": "approx", "inherit": "approx", "schema": "enforced", "persist": "enforced"},
                    "est_inline_tokens": c1_by_rt.get("claude", 6500) + c2_ws,
                },
                "codex": {
                    "argv": [
                        "codex", "exec", "-s", "workspace-write", "--ignore-user-config",
                        "-c", "skills.include_instructions=false", "-c", 'web_search="disabled"',
                        "--ephemeral", "--json", "-",
                    ],
                    "env": {},
                    "enforcement": {"write": "enforced", "network": "enforced", "inherit": "approx", "schema": "enforced", "persist": "enforced"},
                    "est_inline_tokens": c1_by_rt.get("codex", 5300) + c2_ws,
                },
                "agy": {
                    "argv": [
                        "agy", "--input-format", "stream-json", "--output-format", "stream-json",
                        "--disable-slash-commands", "--sandbox", "--mode", "accept-edits",
                        "--settings", '{"allowNonWorkspaceAccess":false,"enableTerminalSandbox":true}',
                        "--print=",
                    ],
                    "env": {"LLM_ASSEMBLE_WORKER": "1"},
                    "enforcement": {"write": "approx", "network": "approx", "inherit": "approx", "schema": "enforced", "persist": "approx"},
                    "est_inline_tokens": c1_by_rt.get("agy", 7600) + c2_ws,
                },
            },
        },
        {
            "id": "bare-minimal",
            "name": "Zero-Pollution Bare Worker (O7 Full Amputation V5)",
            "vessel": "V5",
            "write": "none",
            "network": False,
            "inherit": "none",
            "persist": False,
            "targets": {
                "claude": {
                    "argv": ["claude", "-p", "--bare", "--no-session-persistence", "--output-format", "json"],
                    "env": {"CLAUDE_CODE_SIMPLE": "1"},
                    "enforcement": {"write": "enforced", "network": "enforced", "inherit": "enforced", "schema": "enforced", "persist": "enforced"},
                    "est_inline_tokens": c1_by_rt.get("claude", 6500),
                },
                "codex": {
                    "argv": ["codex", "exec", "-s", "read-only", "--ignore-user-config", "-c", "skills.include_instructions=false", "--ephemeral", "-"],
                    "env": {},
                    "enforcement": {"write": "enforced", "network": "enforced", "inherit": "enforced", "schema": "enforced", "persist": "enforced"},
                    "est_inline_tokens": c1_by_rt.get("codex", 5300),
                },
                "agy": {
                    "argv": ["agy", "--disable-slash-commands", "--no-server", "--sandbox", "--print="],
                    "env": {"LLM_ASSEMBLE_WORKER": "1"},
                    "enforcement": {"write": "enforced", "network": "approx", "inherit": "approx", "schema": "enforced", "persist": "approx"},
                    "est_inline_tokens": c1_by_rt.get("agy", 7600),
                },
            },
        },
    ]

    for role in roles:
        for rt_data in role["targets"].values():
            est = int(rt_data["est_inline_tokens"])
            rt_data["saved_pct_vs_full"] = round(max(0.0, (1.0 - (est / total_inline)) * 100.0), 1)
    return roles


def export_doctor_telemetry(scan: dict[str, Any], diet_plan: dict[str, Any]) -> dict[str, Any]:
    """Emit compact cross-runtime S4 telemetry payload consumable by foundry-doctor and harnist."""
    funnel = scan.get("epistemic_funnel") or {}
    emp = scan.get("empirical_s3_s4") or {}
    s = scan.get("summary") or {}
    skill_calls: dict[str, int] = {}
    mcp_calls: dict[str, int] = {}
    for row in funnel.get("diet_table") or []:
        if row.get("category") == "skill" and int(row.get("calls_total") or 0) > 0:
            skill_calls[str(row["name"])] = int(row["calls_total"])
        elif row.get("category") == "mcp" and int(row.get("calls_total") or 0) > 0:
            mcp_calls[str(row["name"])] = int(row["calls_total"])
    return {
        "schema_version": "hso-telemetry-v3.0",
        "source_hso_version": scan.get("schema_version"),
        "generated_at": scan.get("generated_at"),
        "app_binary_drift_count": int(s.get("app_binary_drift_count") or 0),
        "s4_used_artifacts_count": int(s.get("s4_used_artifacts_count") or 0),
        "cross_runtime_protected_count": len(diet_plan.get("cross_runtime_protected") or []),
        "safe_global_slim_count": len(diet_plan.get("safe_global_slim_candidates") or []),
        "codex_spawn_edges_total": int((emp.get("codex") or {}).get("spawn_edges_total") or 0),
        "agy_subagent_spawns_observed": int((emp.get("agy") or {}).get("subagent_spawns_observed") or 0),
        "skill_calls": skill_calls,
        "mcp_calls": mcp_calls,
    }


def build_control_plane(scan: dict[str, Any]) -> dict[str, Any]:
    diet_plan = compile_cross_runtime_diet(scan)
    role_profiles = compile_hso_role_profiles(scan)
    telemetry_bridge = export_doctor_telemetry(scan, diet_plan)
    return {
        "diet_plan": diet_plan,
        "role_profiles": role_profiles,
        "telemetry_bridge": telemetry_bridge,
    }


def _load_scan(from_hso: str | None, workspace: str) -> dict[str, Any]:
    if from_hso:
        return json.loads(Path(from_hso).expanduser().read_text(encoding="utf-8"))
    import harness_xray

    return harness_xray.build_scan(Path(workspace).expanduser().resolve(), Path.home().resolve())


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="HSO v3.0 Stage 3 Cross-Runtime Control Plane")
    sub = parser.add_subparsers(dest="cmd", required=True)

    for cname in ("plan-diet", "compile-roles", "export-telemetry"):
        sp = sub.add_parser(cname)
        sp.add_argument("--from-hso", help="Path to existing HSO scan JSON")
        sp.add_argument("--workspace", default=os.getcwd())
        sp.add_argument("--out", help="Write JSON output to file")

    ap = sub.add_parser("apply-diet")
    ap.add_argument("--from-hso", help="Path to existing HSO scan JSON")
    ap.add_argument("--workspace", default=os.getcwd())
    ap.add_argument("--target-home", default=str(Path.home()), help="Target home directory (use temp dir for isolated testing)")
    ap.add_argument("--backup-dir", help="Backup directory for SHA-256 verified rollback manifest")
    ap.add_argument("--apply", action="store_true", help="Actually write patches (default is dry-run)")

    rb = sub.add_parser("rollback-diet")
    rb.add_argument("--manifest", required=True, help="Path to backup_manifest.json")

    args = parser.parse_args(argv)
    if args.cmd == "rollback-diet":
        res = rollback_diet(Path(args.manifest))
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0

    scan = _load_scan(args.from_hso, args.workspace)
    cp = scan.get("control_plane") or build_control_plane(scan)

    if args.cmd == "plan-diet":
        out = cp["diet_plan"]
    elif args.cmd == "compile-roles":
        out = cp["role_profiles"]
    elif args.cmd == "export-telemetry":
        out = cp["telemetry_bridge"]
    elif args.cmd == "apply-diet":
        if not args.apply:
            out = {
                "status": "dry_run",
                "target_home": str(Path(args.target_home).expanduser().resolve()),
                "protected_skills_skipped": len(cp["diet_plan"]["cross_runtime_protected"]),
                "slim_candidates": len(cp["diet_plan"]["safe_global_slim_candidates"]),
                "reclaimable_inline_tokens": cp["diet_plan"]["reclaimable_inline_tokens"],
                "patches": cp["diet_plan"]["patches"],
            }
        else:
            bdir = Path(args.backup_dir) if args.backup_dir else (Path(args.target_home).expanduser().resolve() / ".hso-backups" / dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ"))
            out = apply_diet_to_home(cp["diet_plan"], Path(args.target_home), bdir)
    else:
        return 2

    txt = json.dumps(out, ensure_ascii=False, indent=2)
    if getattr(args, "out", None):
        Path(args.out).write_text(txt + "\n", encoding="utf-8")
    else:
        print(txt)
    return 0


if __name__ == "__main__":
    sys.exit(main())
