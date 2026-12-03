"""Generate scripts/pr_tasks.json, docs/team-contribution-plan.md, and docs/DEVELOPER_PRS_AND_COMMITS_TABLES.md."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from pr_catalog import get_full_catalog


def main():
    catalog = get_full_catalog()

    developers_json = []
    for dev_id, tasks in catalog.items():
        clean_tasks = []
        for t in tasks:
            clean_tasks.append({
                "task_id": t["task_id"],
                "title": t["title"],
                "developer": t["developer"],
                "branch": t["branch"],
                "target_branch": t["target_branch"],
                "module": t["module"],
                "description": t["description"],
                "dependencies": t["dependencies"],
                "acceptance_criteria": t["acceptance_criteria"],
                "tests_required": t["tests_required"],
                "status": "pending",
                "pr_url": None,
                "actual_commit_count": 0,
            })
        developers_json.append({
            "developer_id": dev_id,
            "assigned_pr_count": len(clean_tasks),
            "target_commits": 40,
            "tasks": clean_tasks,
        })

    manifest = {
        "project": "AquaSense",
        "total_developers": 3,
        "target_commits": 120,
        "target_pull_requests": 105,
        "permanent_branches": ["main"],
        "developers": developers_json,
    }

    pr_tasks_path = ROOT / "scripts" / "pr_tasks.json"
    pr_tasks_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    # Generate docs/team-contribution-plan.md
    plan_lines = [
        "# AquaSense – Three-Developer Team Contribution Plan\n",
        "## 1. Project Overview",
        "AquaSense – Smart Water Supply & Leakage Intelligence Platform is developed collaboratively in a single GitHub repository with **only one permanent branch (`main`)** and task-specific feature branches (`feature/developer-X/task-NNN-...`).\n",
        "## 2. Contribution Targets\n",
        "| Developer | Role & Ownership | Planned PRs | Target Commits | Planned Commits |",
        "|---|---|---:|---:|---:|",
        "| Developer 1 | Frontend, UI/UX, Public Website, Maps, Dashboards | 35 (PR-001 to PR-035) | 40+ | 42 |",
        "| Developer 2 | Backend, MySQL Schema, RBAC, REST APIs, Security, CI | 35 (PR-036 to PR-070) | 40+ | 42 |",
        "| Developer 3 | Data Engineering, ETL (Bronze/Silver/Gold), Airflow, ML | 35 (PR-071 to PR-105) | 40+ | 42 |",
        "| **TOTAL** | **Full AquaSense Platform** | **105** | **120+** | **126** |\n",
        "## 3. Git Branching & Review Checklist",
        "- Permanent branch: `main` (protected, PR-only merges, no direct feature pushes).",
        "- Every PR targets `main` using title format `[PR-NNN] <conventional-commit-title>`.",
        "- Review checklist: RBAC verified, no leaked credentials, migrations clean, automated tests passing.\n",
        "## 4. Complete 105-PR Task Breakdown\n",
    ]

    # Also build docs/DEVELOPER_PRS_AND_COMMITS_TABLES.md (separated tables per developer)
    table_lines = [
        "# AquaSense – All 105 Pull Requests & 126 Commits Separated by Developer\n",
        "This document catalogs every planned Pull Request and every individual commit across Developer 1, Developer 2, and Developer 3.\n",
    ]

    dev_titles = {
        "developer-1": "Developer 1 – Frontend & User Experience (PR-001 to PR-035 | 35 PRs | 42 Commits)",
        "developer-2": "Developer 2 – Backend, Database, RBAC & APIs (PR-036 to PR-070 | 35 PRs | 42 Commits)",
        "developer-3": "Developer 3 – Data Engineering, Analytics & ML (PR-071 to PR-105 | 35 PRs | 42 Commits)",
    }

    for dev_id, tasks in catalog.items():
        plan_lines.append(f"### {dev_titles[dev_id]}\n")
        plan_lines.append("| Task ID | PR Title | Feature Branch | Target | Module / Files | Dependencies | Acceptance Criteria | Commits |")
        plan_lines.append("|---|---|---|---|---|---|---|---:|")

        table_lines.append(f"## {dev_titles[dev_id]}\n")
        table_lines.append("### Pull Requests Table\n")
        table_lines.append("| Task ID | PR Title | Feature Branch | Target Branch | Primary File | Commit Count |")
        table_lines.append("|---|---|---|---|---|---:|")

        commit_rows = []
        for t in tasks:
            deps = ", ".join(t["dependencies"]) if t["dependencies"] else "None"
            ac = "; ".join(t["acceptance_criteria"])
            files_str = ", ".join(f"`{f}`" for f in t["files"])
            pr_title = f"[{t['task_id']}] {t['commits'][0]['message']}"
            plan_lines.append(
                f"| {t['task_id']} | {pr_title} | `{t['branch']}` | `main` | {files_str} | {deps} | {ac} | {len(t['commits'])} |"
            )
            table_lines.append(
                f"| {t['task_id']} | {pr_title} | `{t['branch']}` | `main` | {files_str} | {len(t['commits'])} |"
            )
            for c_idx, c in enumerate(t["commits"], start=1):
                commit_rows.append((t["task_id"], t["branch"], c_idx, c["message"], c["path"]))

        table_lines.append("\n### Commits Table\n")
        table_lines.append("| # | Task ID | Feature Branch | Commit Message | File Modified |")
        table_lines.append("|---:|---|---|---|---|")
        for idx, (tid, br, _cidx, msg, fpath) in enumerate(commit_rows, start=1):
            table_lines.append(f"| {idx} | {tid} | `{br}` | `{msg}` | `{fpath}` |")
        table_lines.append("")
        plan_lines.append("")

    (ROOT / "docs").mkdir(parents=True, exist_ok=True)
    (ROOT / "docs" / "team-contribution-plan.md").write_text("\n".join(plan_lines) + "\n", encoding="utf-8")
    (ROOT / "docs" / "DEVELOPER_PRS_AND_COMMITS_TABLES.md").write_text("\n".join(table_lines) + "\n", encoding="utf-8")
    print("Generated pr_tasks.json, docs/team-contribution-plan.md, and docs/DEVELOPER_PRS_AND_COMMITS_TABLES.md.")


if __name__ == "__main__":
    main()
