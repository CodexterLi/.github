#!/usr/bin/env python3
"""Sync the labels in labels.json to repositories through the gh CLI.

Creates missing labels and updates color/description of existing ones; other labels are left as they are.
"""

import argparse
import json
import subprocess
import sys
from pathlib import Path
from urllib.parse import quote

LABELS_FILE = Path(__file__).resolve().parent.parent / "labels.json"


def gh_api(*args: str) -> str:
    result = subprocess.run(["gh", "api", *args], capture_output=True, text=True)
    if result.returncode != 0:
        raise RuntimeError(result.stderr.strip() or f"gh api {' '.join(args)} failed")
    return result.stdout


def owned_repos() -> list[str]:
    out = gh_api(
        "--paginate",
        "user/repos?affiliation=owner&per_page=100",
        "--jq",
        ".[] | select(.archived | not) | .full_name",
    )
    return sorted(out.split())


def sync_repo(repo: str, wanted: list[dict], dry_run: bool) -> list[str]:
    out = gh_api("--paginate", f"repos/{repo}/labels?per_page=100", "--jq", ".[] | @json")
    by_name = {label["name"].lower(): label for label in (json.loads(line) for line in out.split("\n") if line)}
    actions = []
    for label in wanted:
        color = label["color"].lower()
        description = label.get("description") or ""
        current = by_name.get(label["name"].lower())
        if current is None:
            actions.append(f"create {label['name']}")
            if not dry_run:
                gh_api(
                    "-X", "POST", f"repos/{repo}/labels",
                    "-f", f"name={label['name']}",
                    "-f", f"color={color}",
                    "-f", f"description={description}",
                )
        elif (current["name"], current["color"].lower(), current.get("description") or "") != (
            label["name"], color, description,
        ):
            actions.append(f"update {label['name']}")
            if not dry_run:
                gh_api(
                    "-X", "PATCH", f"repos/{repo}/labels/{quote(current['name'], safe='')}",
                    "-f", f"new_name={label['name']}",
                    "-f", f"color={color}",
                    "-f", f"description={description}",
                )
    return actions


def main() -> int:
    parser = argparse.ArgumentParser(description="Sync labels.json to GitHub repositories.")
    parser.add_argument("repos", nargs="*", metavar="OWNER/REPO",
                        help="repositories to sync; default: every non-archived repository you own")
    parser.add_argument("--dry-run", action="store_true", help="print the changes without applying them")
    args = parser.parse_args()

    wanted = json.loads(LABELS_FILE.read_text(encoding="utf-8"))
    repos = args.repos or owned_repos()
    failed = 0
    for repo in repos:
        try:
            actions = sync_repo(repo, wanted, args.dry_run)
        except RuntimeError as err:
            failed += 1
            print(f"{repo}: FAILED {err}", file=sys.stderr)
            continue
        print(f"{repo}: {', '.join(actions) if actions else 'up to date'}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
