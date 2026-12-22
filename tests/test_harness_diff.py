#!/usr/bin/env python3
"""Unit tests for HSO v3.2 Time-Axis Snapshot Diff Engine (harness_diff.py)."""

from __future__ import annotations

import unittest

import harness_diff


def _sample_scan(
    schema_version: str = "hso-v3.2",
    mean_health: float = 86.4,
    shadow_rot: int = 1,
    signals: list[dict] | None = None,
    cell_health: float = 80.0,
) -> dict:
    return {
        "schema_version": schema_version,
        "generated_at": "2026-12-22T00:00:00+00:00",
        "summary": {
            "total_artifacts": 180,
            "total_inline_tokens": 50000,
            "s4_used_artifacts_count": 85,
            "diet_unused_count": 8,
        },
        "fleet_health": {
            "summary": {
                "repos_total": 35,
                "mean_health_score": mean_health,
                "mean_decay_score": round(100.0 - mean_health, 1),
                "priority_active_rot_repos": 2 if shadow_rot else 0,
                "shadow_rot_collisions_total": shadow_rot,
                "unmanaged_claude_repos": 1 if shadow_rot else 0,
                "pipelines_healthy": 6,
                "pipelines_total": 6,
            },
            "axis_space_matrix": {
                "cells": [
                    {
                        "space_id": "S_PRODUCT",
                        "axis_id": "C3",
                        "health_score": cell_health,
                        "decay_score": round(100.0 - cell_health, 1),
                        "decayed_count": 2 if shadow_rot else 0,
                    }
                ]
            },
            "repositories": [
                {
                    "id": "~/workspace/brand-ops",
                    "name": "brand-ops",
                    "space_id": "S_COMPANY",
                    "health_score": mean_health,
                    "grade": "healthy" if mean_health >= 85 else "aging",
                    "decay_signals": signals or [],
                }
            ],
        },
    }


class TestHarnessDiff(unittest.TestCase):
    def test_compare_scans_resolved_and_new_regressions(self) -> None:
        before = _sample_scan(
            mean_health=86.4,
            shadow_rot=1,
            cell_health=80.0,
            signals=[
                {"axis": "C3", "code": "shadow_rot", "target": ".claude/skills/foo", "severity": "critical", "penalty": 30, "detail": "O1 collision"},
            ],
        )
        after = _sample_scan(
            mean_health=92.0,
            shadow_rot=0,
            cell_health=95.0,
            signals=[
                {"axis": "C7", "code": "missing_test_gate", "target": "tests/", "severity": "minor", "penalty": 10, "detail": "no tests"},
            ],
        )
        diff = harness_diff.compare_scans(before, after, before_label="pre", after_label="post")
        self.assertTrue(diff["schema_parity"]["same_schema"])
        self.assertIsNone(diff["schema_parity"]["warning"])
        self.assertEqual(diff["fleet_summary"]["mean_health_score"]["delta"], 5.6)
        self.assertEqual(diff["fleet_summary"]["shadow_rot_collisions_total"]["delta"], -1)
        self.assertEqual(diff["cell_deltas"]["S_PRODUCT:C3"]["health_delta"], 15.0)
        self.assertEqual(diff["resolved_count"], 1)
        self.assertEqual(diff["resolved_signals"][0]["code"], "shadow_rot")
        self.assertEqual(diff["new_regressions_count"], 1)
        self.assertEqual(diff["new_regressions"][0]["code"], "missing_test_gate")
        self.assertEqual(len(diff["improved_repos"]), 1)

    def test_schema_version_change_guard(self) -> None:
        before = _sample_scan(schema_version="hso-v3.0")
        after = _sample_scan(schema_version="hso-v3.2")
        diff = harness_diff.compare_scans(before, after)
        self.assertFalse(diff["schema_parity"]["same_schema"])
        self.assertIn("hso-v3.0 -> hso-v3.2", diff["schema_parity"]["warning"])

    def test_nda_anonymization_scrubs_private_names_and_paths(self) -> None:
        before = _sample_scan(
            signals=[{"axis": "C2", "code": "missing_claude_md", "target": "/Users/dk/Documents/github/new-idea/Projects/brand-ops", "severity": "moderate", "penalty": 15, "detail": "brand-ops missing CLAUDE.md"}],
        )
        after = _sample_scan(mean_health=92.0, shadow_rot=0, signals=[])
        spawn_ab = {
            "before": {"label": "legacy", "report_path": "/Users/dk/secret/legacy/report.json", "result_excerpt": "NO_PROJECT_CONTEXT"},
            "after": {"label": "scout-project", "report_path": "/Users/dk/secret/after/report.json", "result_excerpt": "brand-ops packages/ingest"},
        }
        diff = harness_diff.compare_scans(before, after, spawn_ab=spawn_ab)
        anon = harness_diff.anonymize_snapshot_diff(diff)
        blob = str(anon)
        self.assertNotIn("/Users/dk", blob)
        self.assertNotIn("brand-ops", blob)
        self.assertEqual(anon["spawn_ab"]["before"]["result_excerpt"], "NO_PROJECT_CONTEXT")


if __name__ == "__main__":
    unittest.main()
