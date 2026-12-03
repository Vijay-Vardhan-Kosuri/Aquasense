"""Validate scripts/pr_tasks.json against all AquaSense contribution rules."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

PR_TASKS_PATH = Path(__file__).resolve().parent / "pr_tasks.json"
BRANCH_RE = re.compile(r"^feature/developer-[123]/task-\d{3}-[a-z0-9-]+$")
REQUIRED_FIELDS = {
    "task_id",
    "title",
    "developer",
    "branch",
    "target_branch",
    "module",
    "description",
    "dependencies",
    "acceptance_criteria",
    "tests_required",
    "status",
    "pr_url",
    "actual_commit_count",
}


def validate() -> list[str]:
    errors = []
    data = json.loads(PR_TASKS_PATH.read_text(encoding="utf-8"))

    if data.get("permanent_branches") != ["main"]:
        errors.append("permanent_branches must be exactly ['main'].")

    devs = data.get("developers", [])
    if len(devs) != 3:
        errors.append(f"Expected 3 developers, found {len(devs)}.")

    seen_ids = set()
    seen_branches = set()
    seen_descriptions = set()
    all_tasks = []

    for dev in devs:
        dev_id = dev.get("developer_id")
        tasks = dev.get("tasks", [])
        if len(tasks) != 35:
            errors.append(f"{dev_id}: expected 35 tasks, found {len(tasks)}.")
        for t in tasks:
            missing = REQUIRED_FIELDS - set(t.keys())
            if missing:
                errors.append(f"{t.get('task_id')}: missing fields {sorted(missing)}")
            tid = t.get("task_id")
            if tid in seen_ids:
                errors.append(f"Duplicate task_id: {tid}")
            seen_ids.add(tid)

            br = t.get("branch", "")
            if br in seen_branches:
                errors.append(f"Duplicate branch: {br}")
            seen_branches.add(br)
            if not BRANCH_RE.match(br):
                errors.append(f"Invalid branch naming format: {br}")

            if t.get("target_branch") != "main":
                errors.append(f"{tid}: target_branch must be 'main', got {t.get('target_branch')}")

            desc = t.get("description", "").strip()
            if not desc or desc in seen_descriptions:
                errors.append(f"{tid}: empty or duplicate description")
            seen_descriptions.add(desc)

            if not t.get("acceptance_criteria"):
                errors.append(f"{tid}: acceptance_criteria cannot be empty")
            all_tasks.append(t)

    for t in all_tasks:
        for dep in t.get("dependencies", []):
            if dep not in seen_ids:
                errors.append(f"{t['task_id']}: unknown dependency '{dep}'")

    if len(all_tasks) != 105:
        errors.append(f"Expected 105 total tasks, found {len(all_tasks)}.")
    return errors


if __name__ == "__main__":
    errs = validate()
    if errs:
        for e in errs:
            print(f"ERROR: {e}", file=sys.stderr)
        sys.exit(1)
    print("VALIDATION PASSED: 105 unique tasks (35 per developer), valid branches, dependencies, and schema.")
