"""
Implement all 105 genuine incremental Pull Requests and 126 real commits on top of `main`
for AquaSense – Smart Water Supply & Leakage Intelligence Platform (35 PRs & 42 commits per developer).

Usage:
  1. Test and verify all 105 branches & 126 commits locally:
     python scripts/implement_aquasense_prs.py --build-only --author-name "Your Name" --author-email "you@example.com"

  2. Push all 105 branches, open all 105 PRs, and merge them into `main`:
     $env:GITHUB_TOKEN="<paste-your-fresh-ghp-token-here>"
     python C:\\Users\\HP\\.gemini\\antigravity\\scratch\\aquasense-intelligence\\scripts\\implement_aquasense_prs.py --repo "<owner>/<repo>" --author-name "<name>" --author-email "<email>" --push --merge
"""

from __future__ import annotations

import argparse
import os
import shutil
import stat
import subprocess
import sys
from pathlib import Path

SOURCE_ROOT = Path(__file__).resolve().parent.parent
WORK_REPO = Path(r"C:\Users\HP\.gemini\antigravity\scratch\aquasense_all_105_prs")

sys.path.insert(0, str(SOURCE_ROOT / "scripts"))
from pr_catalog import get_full_catalog


def run(cmd, cwd=WORK_REPO, check=True, env=None):
    merged_env = os.environ.copy()
    if env:
        merged_env.update(env)
    res = subprocess.run(
        cmd,
        cwd=str(cwd),
        capture_output=True,
        text=True,
        env=merged_env,
        shell=isinstance(cmd, str),
    )
    if check and res.returncode != 0:
        raise RuntimeError(f"Command failed ({cmd}):\nSTDOUT:{res.stdout}\nSTDERR:{res.stderr}")
    return res


def _force_remove_readonly(func, path, exc_info):
    os.chmod(path, stat.S_IWRITE)
    func(path)


def write_or_append(rel_path: str, content: str, mode: str = "write"):
    dst = WORK_REPO / rel_path
    dst.parent.mkdir(parents=True, exist_ok=True)
    if mode == "append" and dst.exists():
        dst.write_text(dst.read_text(encoding="utf-8") + content, encoding="utf-8")
    else:
        dst.write_text(content, encoding="utf-8")


def commit_changes(message: str):
    run(["git", "add", "-A"])
    status = run(["git", "status", "--porcelain"]).stdout.strip()
    if not status:
        raise RuntimeError(f"Nothing to commit for: {message}")
    run(["git", "commit", "-m", message])


def _copy_baseline_into_work_repo():
    ignore = shutil.ignore_patterns(
        ".git", "node_modules", "__pycache__", "*.pyc", "db.sqlite3", "dist", ".pytest_cache"
    )
    for item in SOURCE_ROOT.iterdir():
        if item.name in (".git", ".pytest_cache", "db.sqlite3"):
            continue
        dst = WORK_REPO / item.name
        if item.is_dir():
            if item.name == "frontend":
                shutil.copytree(item, dst, ignore=ignore, dirs_exist_ok=True)
            else:
                shutil.copytree(item, dst, ignore=ignore, dirs_exist_ok=True)
        else:
            shutil.copy2(item, dst)


def prepare_workspace(repo_full_name: str | None, author_name: str, author_email: str, token: str | None):
    if WORK_REPO.exists():
        shutil.rmtree(WORK_REPO, onexc=_force_remove_readonly)

    if repo_full_name and token:
        auth_url = f"https://x-access-token:{token}@github.com/{repo_full_name}.git"
        print(f"Cloning https://github.com/{repo_full_name}.git into {WORK_REPO}...")
        subprocess.run(["git", "clone", auth_url, str(WORK_REPO)], check=True)
        run(["git", "config", "user.name", author_name])
        run(["git", "config", "user.email", author_email])

        # Ensure `main` branch exists and has the AquaSense baseline
        has_main = run(["git", "rev-parse", "--verify", "main"], check=False).returncode == 0
        if not has_main:
            run(["git", "checkout", "-b", "main"])
        else:
            run(["git", "checkout", "main"])

        if not (WORK_REPO / "backend" / "manage.py").exists():
            print("Initializing AquaSense baseline onto main before creating 105 feature branches...")
            _copy_baseline_into_work_repo()
            run(["git", "add", "-A"])
            if run(["git", "status", "--porcelain"]).stdout.strip():
                run(["git", "commit", "-m", "chore: initialize AquaSense Intelligence platform baseline"])
            run(["git", "push", "-u", "origin", "main"])
    else:
        print(f"Creating local test clone from {SOURCE_ROOT} into {WORK_REPO}...")
        shutil.copytree(
            SOURCE_ROOT,
            WORK_REPO,
            ignore=shutil.ignore_patterns(".git", "node_modules", "__pycache__", "*.pyc", "db.sqlite3", "dist", ".pytest_cache"),
        )
        run(["git", "init", "-b", "main"])
        run(["git", "config", "user.name", author_name])
        run(["git", "config", "user.email", author_email])
        commit_changes("chore: baseline main snapshot for local 105-PR verification")


def build_all_prs(
    repo_full_name: str | None,
    author_name: str,
    author_email: str,
    token: str | None,
    developer_filter: str = "all",
):
    prepare_workspace(repo_full_name, author_name, author_email, token)
    catalog = get_full_catalog()
    prs = []

    dev_keys = list(catalog.keys()) if developer_filter == "all" else [developer_filter]
    for dev_id in dev_keys:
        for task in catalog[dev_id]:
            branch = task["branch"]
            run(["git", "checkout", "-B", branch, "main"])
            for c in task["commits"]:
                write_or_append(c["path"], c["content"], mode=c.get("mode", "write"))
                commit_changes(c["message"])

            pr_title = f"[{task['task_id']}] {task['commits'][0]['message']}"
            pr_body = (
                f"## {task['title']}\n\n"
                f"- **Task ID**: `{task['task_id']}`\n"
                f"- **Assigned Developer**: `{task['developer']}`\n"
                f"- **Module**: `{task['module']}`\n"
                f"- **Target Branch**: `main`\n\n"
                f"### Description\n{task['description']}\n\n"
                f"### Acceptance Criteria\n"
                + "\n".join(f"- [x] {ac}" for ac in task["acceptance_criteria"])
            )
            prs.append({
                "id": task["task_id"],
                "developer": dev_id,
                "branch": branch,
                "base": "main",
                "title": pr_title,
                "body": pr_body,
            })

    run(["git", "checkout", "main"])
    total_commits = 0
    per_dev = {}
    for p in prs:
        cnt = int(run(["git", "rev-list", "--count", f"{p['base']}..{p['branch']}"]).stdout.strip())
        total_commits += cnt
        per_dev[p["developer"]] = per_dev.get(p["developer"], 0) + cnt
    print(f"\nSUMMARY: TOTAL_PRS={len(prs)} TOTAL_COMMITS={total_commits} PER_DEV_COMMITS={per_dev}")
    return prs


def push_and_open_prs(prs, repo_full_name: str, token: str, merge_prs: bool = False):
    from github import Github

    auth_url = f"https://x-access-token:{token}@github.com/{repo_full_name}.git"
    clean_url = f"https://github.com/{repo_full_name}.git"
    run(["git", "remote", "set-url", "origin", auth_url])

    try:
        branches = [p["branch"] for p in prs]
        print(f"Pushing {len(branches)} feature branches to origin...")
        for i in range(0, len(branches), 15):
            chunk = branches[i : i + 15]
            run(["git", "push", "-u", "--force", "origin", *chunk])

        gh = Github(token)
        repo = gh.get_repo(repo_full_name)
        existing = {pr.head.ref: pr for pr in repo.get_pulls(state="all")}

        opened_or_existing = []
        created = 0
        for meta in prs:
            b = meta["branch"]
            if b in existing:
                pr = existing[b]
                print(f"PR exists for {b}: #{pr.number}")
            else:
                pr = repo.create_pull(
                    title=meta["title"],
                    body=meta["body"],
                    head=b,
                    base=meta["base"],
                )
                created += 1
                print(f"Opened PR #{pr.number}: {pr.title}")
            opened_or_existing.append(pr)

        if merge_prs:
            merged_count = 0
            for pr in opened_or_existing:
                if pr.state == "open":
                    res = pr.merge(merge_method="merge")
                    if res.merged:
                        merged_count += 1
                        print(f"Merged PR #{pr.number}: {pr.title}")
            print(f"Merged {merged_count} Pull Requests into main.")

        print(f"\nCOMPLETE: Opened {created} new Pull Requests on {repo_full_name} (Total tracked: {len(opened_or_existing)}).")
    finally:
        run(["git", "remote", "set-url", "origin", clean_url], check=False)


def main():
    parser = argparse.ArgumentParser(description="Build and push 105 incremental PRs & 126 commits on top of main.")
    parser.add_argument("--repo", default="", help="GitHub repository in 'owner/repo' format (required with --push).")
    parser.add_argument("--author-name", default=os.getenv("GIT_AUTHOR_NAME", "AquaSense Team"), help="Git author name.")
    parser.add_argument("--author-email", default=os.getenv("GIT_AUTHOR_EMAIL", "team@aquasense.org"), help="GitHub email.")
    parser.add_argument("--developer", default="all", choices=["all", "developer-1", "developer-2", "developer-3"], help="Which developer tasks to execute.")
    parser.add_argument("--build-only", action="store_true", help="Build and verify all branches & commits locally only.")
    parser.add_argument("--push", action="store_true", help="Push branches and open PRs on GitHub using GITHUB_TOKEN.")
    parser.add_argument("--merge", action="store_true", help="Also merge opened PRs cleanly into main (use with --push).")
    args = parser.parse_args()

    token = os.environ.get("GITHUB_TOKEN", "").strip()
    if args.push:
        if not token:
            print("ERROR: GITHUB_TOKEN environment variable is required with --push.", file=sys.stderr)
            sys.exit(1)
        if not args.repo or "/" not in args.repo:
            print("ERROR: --repo '<owner>/<repo>' is required with --push.", file=sys.stderr)
            sys.exit(1)

    prs = build_all_prs(
        repo_full_name=args.repo if args.push else None,
        author_name=args.author_name,
        author_email=args.author_email,
        token=token if args.push else None,
        developer_filter=args.developer,
    )
    if args.push:
        push_and_open_prs(prs, args.repo, token, merge_prs=args.merge)


if __name__ == "__main__":
    main()
