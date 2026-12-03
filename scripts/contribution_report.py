"""Summarize actual Git commits and GitHub Pull Requests vs. planned AquaSense targets."""

from __future__ import annotations

import argparse
import json
import os
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TASKS_FILE = ROOT / "scripts" / "pr_tasks.json"


def git_commit_counts(repo_dir: Path) -> dict[str, int]:
    res = subprocess.run(
        ["git", "shortlog", "-sn", "--all"],
        cwd=str(repo_dir),
        capture_output=True,
        text=True,
    )
    if res.returncode != 0:
        return {}
    counts = {}
    for line in res.stdout.strip().splitlines():
        parts = line.strip().split("\t", 1)
        if len(parts) == 2:
            counts[parts[1]] = int(parts[0])
    return counts


def main():
    parser = argparse.ArgumentParser(description="Report actual Git and GitHub contribution progress.")
    parser.add_argument("--repo-dir", default=str(ROOT), help="Local git repository path.")
    parser.add_argument("--github-repo", default="", help="Optional 'owner/repo' to query live GitHub PRs.")
    args = parser.parse_args()

    manifest = json.loads(TASKS_FILE.read_text(encoding="utf-8"))
    planned_prs = sum(len(d["tasks"]) for d in manifest["developers"])
    print(f"Planned PRs: {planned_prs} | Target Commits: {manifest['target_commits']}")

    author_commits = git_commit_counts(Path(args.repo_dir))
    print(f"Actual Git commits by author: {author_commits or 'No git history in workspace yet'}")

    token = os.environ.get("GITHUB_TOKEN", "").strip()
    if args.github_repo and token:
        from github import Github

        repo = Github(token).get_repo(args.github_repo)
        pulls = list(repo.get_pulls(state="all"))
        merged = sum(1 for p in pulls if p.merged)
        opened = sum(1 for p in pulls if p.state == "open")
        print(f"GitHub PRs ({args.github_repo}): total={len(pulls)}, open={opened}, merged={merged}")


if __name__ == "__main__":
    main()
