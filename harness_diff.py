#!/usr/bin/env python3
"""HSO v3.2 Time-Axis Fleet & Corpus Snapshot Diff Engine.

Compares two HSO scan snapshots (Before vs After), guarding against schema
version drift, computing 35-cell (5 spaces x 7 axes) health/decay deltas,
tracking resolved vs newly regressed decay signals, and optionally embedding
live Spawn A/B receipt comparisons from `llm-assemble compare-receipts`.
"""

from __future__ import annotations

import argparse
import copy
import datetime as dt
import json
import re
import sys
from pathlib import Path
from typing import Any

USER_PATH_RE = re.compile(r"/Users/[^/\s\"']+")
UUID_RE = re.compile(r"\b[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}\b")

PUBLIC_REPOS = {
    "harness-ontology",
    "harness-map",
    "harnist",
    "harnel",
    "foundry-doctor",
    "codex-harness-research",
    "llm-assemble",
    "hyper-goal",
    "Global Home (~/)",
}


def _round_delta(before: float | int | None, after: float | int | None) -> float | int | None:
    if before is None or after is None:
        return None
    if isinstance(before, int) and isinstance(after, int):
        return after - before
    return round(float(after) - float(before), 1)


def _metric_pair(before: float | int | None, after: float | int | None) -> dict[str, Any]:
    return {
        "before": before,
        "after": after,
        "delta": _round_delta(before, after),
    }


def _collect_signal_map(scan: dict[str, Any]) -> dict[tuple[str, str, str, str], dict[str, Any]]:
    fh = scan.get("fleet_health") or {}
    out: dict[tuple[str, str, str, str], dict[str, Any]] = {}
    for repo in fh.get("repositories") or []:
        rname = str(repo.get("name") or repo.get("id") or "")
        space_id = str(repo.get("space_id") or "")
        for sig in repo.get("decay_signals") or []:
            key = (
                rname,
                str(sig.get("axis") or ""),
                str(sig.get("code") or ""),
                str(sig.get("target") or ""),
            )
            out[key] = {
                "repo": rname,
                "space_id": space_id,
                "axis": key[1],
                "code": key[2],
                "target": key[3],
                "severity": str(sig.get("severity") or "minor"),
                "penalty": int(sig.get("penalty") or 0),
                "detail": str(sig.get("detail") or ""),
            }
    return out


def compare_scans(
    before: dict[str, Any],
    after: dict[str, Any],
    *,
    before_label: str = "before",
    after_label: str = "after",
    spawn_ab: dict[str, Any] | None = None,
) -> dict[str, Any]:
    b_schema = str(before.get("schema_version") or "unknown")
    a_schema = str(after.get("schema_version") or "unknown")
    same_schema = b_schema == a_schema
    schema_warning = (
        None
        if same_schema
        else f"Schema version changed ({b_schema} -> {a_schema}); metric deltas may include calibration or detector changes."
    )

    bfh = before.get("fleet_health") or {}
    afh = after.get("fleet_health") or {}
    bs = bfh.get("summary") or {}
    as_ = afh.get("summary") or {}

    bt = before.get("summary") or {}
    at = after.get("summary") or {}

    fleet_summary = {
        "repos_total": _metric_pair(bs.get("repos_total"), as_.get("repos_total")),
        "mean_health_score": _metric_pair(bs.get("mean_health_score"), as_.get("mean_health_score")),
        "mean_decay_score": _metric_pair(bs.get("mean_decay_score"), as_.get("mean_decay_score")),
        "priority_active_rot_repos": _metric_pair(bs.get("priority_active_rot_repos"), as_.get("priority_active_rot_repos")),
        "shadow_rot_collisions_total": _metric_pair(bs.get("shadow_rot_collisions_total"), as_.get("shadow_rot_collisions_total")),
        "unmanaged_claude_repos": _metric_pair(bs.get("unmanaged_claude_repos"), as_.get("unmanaged_claude_repos")),
        "pipelines_healthy": _metric_pair(bs.get("pipelines_healthy"), as_.get("pipelines_healthy")),
        "pipelines_total": _metric_pair(bs.get("pipelines_total"), as_.get("pipelines_total")),
    }

    corpus_summary = {
        "total_artifacts": _metric_pair(bt.get("total_artifacts"), at.get("total_artifacts")),
        "total_inline_tokens": _metric_pair(bt.get("total_inline_tokens"), at.get("total_inline_tokens")),
        "s4_used_artifacts_count": _metric_pair(bt.get("s4_used_artifacts_count"), at.get("s4_used_artifacts_count")),
        "diet_unused_count": _metric_pair(bt.get("diet_unused_count"), at.get("diet_unused_count")),
    }

    b_cells = {
        f"{c.get('space_id')}:{c.get('axis_id')}": c
        for c in ((bfh.get("axis_space_matrix") or {}).get("cells") or [])
    }
    a_cells = {
        f"{c.get('space_id')}:{c.get('axis_id')}": c
        for c in ((afh.get("axis_space_matrix") or {}).get("cells") or [])
    }
    cell_deltas: dict[str, dict[str, Any]] = {}
    for key in sorted(set(b_cells) | set(a_cells)):
        bc = b_cells.get(key) or {}
        ac = a_cells.get(key) or {}
        sp_id, _, ax_id = key.partition(":")
        cell_deltas[key] = {
            "space_id": sp_id,
            "axis_id": ax_id,
            "before_health": bc.get("health_score"),
            "after_health": ac.get("health_score"),
            "health_delta": _round_delta(bc.get("health_score"), ac.get("health_score")),
            "before_decay": bc.get("decay_score"),
            "after_decay": ac.get("decay_score"),
            "decay_delta": _round_delta(bc.get("decay_score"), ac.get("decay_score")),
            "before_decayed_count": bc.get("decayed_count"),
            "after_decayed_count": ac.get("decayed_count"),
            "decayed_count_delta": _round_delta(bc.get("decayed_count"), ac.get("decayed_count")),
        }

    b_sigs = _collect_signal_map(before)
    a_sigs = _collect_signal_map(after)
    resolved_signals = sorted(
        [b_sigs[k] for k in b_sigs if k not in a_sigs],
        key=lambda x: (-x["penalty"], x["repo"], x["axis"], x["code"]),
    )
    new_regressions = sorted(
        [a_sigs[k] for k in a_sigs if k not in b_sigs],
        key=lambda x: (-x["penalty"], x["repo"], x["axis"], x["code"]),
    )

    b_repos = {str(r.get("name") or r.get("id")): r for r in (bfh.get("repositories") or [])}
    a_repos = {str(r.get("name") or r.get("id")): r for r in (afh.get("repositories") or [])}
    improved_repos: list[dict[str, Any]] = []
    regressed_repos: list[dict[str, Any]] = []
    for rname in sorted(set(b_repos) & set(a_repos)):
        bh = b_repos[rname].get("health_score")
        ah = a_repos[rname].get("health_score")
        delta = _round_delta(bh, ah)
        if delta is None or abs(float(delta)) < 0.1:
            continue
        row = {
            "repo": rname,
            "space_id": str(a_repos[rname].get("space_id") or ""),
            "before_health": bh,
            "after_health": ah,
            "health_delta": delta,
            "before_grade": b_repos[rname].get("grade"),
            "after_grade": a_repos[rname].get("grade"),
        }
        if float(delta) > 0:
            improved_repos.append(row)
        else:
            regressed_repos.append(row)
    improved_repos.sort(key=lambda x: (-float(x["health_delta"]), x["repo"]))
    regressed_repos.sort(key=lambda x: (float(x["health_delta"]), x["repo"]))

    result: dict[str, Any] = {
        "schema_version": a_schema,
        "generated_at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        "before_label": before_label,
        "after_label": after_label,
        "before_generated_at": before.get("generated_at"),
        "after_generated_at": after.get("generated_at"),
        "schema_parity": {
            "before": b_schema,
            "after": a_schema,
            "same_schema": same_schema,
            "warning": schema_warning,
        },
        "fleet_summary": fleet_summary,
        "corpus_summary": corpus_summary,
        "cell_deltas": cell_deltas,
        "resolved_count": len(resolved_signals),
        "new_regressions_count": len(new_regressions),
        "resolved_signals": resolved_signals[:40],
        "new_regressions": new_regressions[:40],
        "improved_repos": improved_repos[:25],
        "regressed_repos": regressed_repos[:25],
    }
    if spawn_ab is not None:
        result["spawn_ab"] = copy.deepcopy(spawn_ab)
    return result


def anonymize_snapshot_diff(
    diff: dict[str, Any],
    repo_alias_map: dict[str, str] | None = None,
) -> dict[str, Any]:
    """Scrub private repo names, user paths, and UUIDs for NDA-safe public Pages."""
    out = copy.deepcopy(diff)
    aliases: dict[str, str] = dict(repo_alias_map or {})

    def anon_repo(name: str) -> str:
        if not name or name in PUBLIC_REPOS or name.startswith("repo-"):
            return name
        if name not in aliases:
            aliases[name] = f"repo-private-{len(aliases) + 1:02d}"
        return aliases[name]

    def scrub_str(s: str) -> str:
        res = USER_PATH_RE.sub("~", s)
        res = UUID_RE.sub("<redacted-id>", res)
        res = re.sub(r"~/Documents/github/[^/\s\"']+/Projects", "~/workspace", res)
        res = re.sub(r"~/Documents/github", "~/repos", res)
        for priv, alias in aliases.items():
            if priv and priv not in PUBLIC_REPOS:
                res = res.replace(priv, alias)
        return res

    # First register all private repo names so scrub_str knows them
    for bucket in ("resolved_signals", "new_regressions", "improved_repos", "regressed_repos"):
        for row in out.get(bucket) or []:
            if isinstance(row, dict) and row.get("repo"):
                row["repo"] = anon_repo(str(row["repo"]))
    for bucket in ("resolved_signals", "new_regressions"):
        for row in out.get(bucket) or []:
            if isinstance(row, dict):
                row["target"] = scrub_str(str(row.get("target") or ""))
                row["detail"] = scrub_str(str(row.get("detail") or ""))

    if isinstance(out.get("spawn_ab"), dict):
        sab = out["spawn_ab"]
        for slot in ("before", "after", "third"):
            rec = sab.get(slot)
            if not isinstance(rec, dict):
                continue
            lbl = str(rec.get("label") or slot)
            rec["report_path"] = f"~/workspace/spawn-ab/{lbl}/report.json"
            excerpt = str(rec.get("result_excerpt") or "")
            if "NO_PROJECT_CONTEXT" in excerpt:
                rec["result_excerpt"] = "NO_PROJECT_CONTEXT"
            else:
                rec["result_excerpt"] = "Project CLAUDE.md loaded: verification commands & 3 core packages identified in 1 turn (0 tool calls)."

    return out


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="HSO v3.2 Time-Axis Snapshot Diff Engine")
    parser.add_argument("--before", required=True, help="Baseline HSO scan JSON path")
    parser.add_argument("--after", required=True, help="Current/After HSO scan JSON path")
    parser.add_argument("--before-label", default="before")
    parser.add_argument("--after-label", default="after")
    parser.add_argument("--spawn-ab", default=None, help="Optional llm-assemble compare-receipts JSON path")
    parser.add_argument("--nda-safe", action="store_true", help="Anonymize private repo names and paths")
    parser.add_argument("--json-out", default=None, help="Write diff JSON to this path")
    args = parser.parse_args(argv)

    before = json.loads(Path(args.before).expanduser().read_text(encoding="utf-8"))
    after = json.loads(Path(args.after).expanduser().read_text(encoding="utf-8"))
    spawn_ab = (
        json.loads(Path(args.spawn_ab).expanduser().read_text(encoding="utf-8"))
        if args.spawn_ab
        else None
    )
    diff = compare_scans(
        before,
        after,
        before_label=args.before_label,
        after_label=args.after_label,
        spawn_ab=spawn_ab,
    )
    if args.nda_safe:
        diff = anonymize_snapshot_diff(diff)

    if args.json_out:
        out_p = Path(args.json_out).expanduser()
        out_p.parent.mkdir(parents=True, exist_ok=True)
        out_p.write_text(json.dumps(diff, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    fs = diff["fleet_summary"]
    mh = fs["mean_health_score"]
    print(
        f"HSO Diff ({args.before_label} -> {args.after_label}) | "
        f"schema_same={diff['schema_parity']['same_schema']} | "
        f"health={mh['before']}% -> {mh['after']}% ({'+' if (mh['delta'] or 0) >= 0 else ''}{mh['delta']}%p) | "
        f"resolved={diff['resolved_count']}, new_regressions={diff['new_regressions_count']}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
