"""Fetch verified public GitHub user and repository statistics for SiddSynth.

Inclusion rules (documented for transparency):
- Uses GitHub REST API v3 unauthenticated endpoints (or GITHUB_TOKEN if set).
- Paginates through all public repositories owned by the user (`type=owner`, 100/page).
- Counts all owned public repositories returned by the API (including non-fork and fork status tracked explicitly).
- Sums `stargazers_count` and `forks_count` directly from repository records; never invents or estimates numbers.
- Records exact UTC snapshot date.
"""

from __future__ import annotations

import json
import os
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT_PATH = ROOT / "assets" / "processed" / "github_stats.json"


def github_get(url: str) -> tuple[object, dict[str, str]]:
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "SiddSynth-Profile-Builder",
    }
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=20) as resp:
        data = json.loads(resp.read().decode("utf-8"))
        resp_headers = {k.lower(): v for k, v in resp.headers.items()}
        return data, resp_headers


def fetch_all_repos(username: str) -> list[dict]:
    repos: list[dict] = []
    page = 1
    while True:
        url = f"https://api.github.com/users/{username}/repos?per_page=100&type=owner&page={page}"
        batch, _ = github_get(url)
        if not batch:
            break
        repos.extend(batch)
        if len(batch) < 100:
            break
        page += 1
    return repos


def collect_stats(username: str = "SiddSynth") -> dict:
    user, _ = github_get(f"https://api.github.com/users/{username}")
    repos = fetch_all_repos(username)

    total_stars = sum(int(r.get("stargazers_count", 0)) for r in repos)
    total_forks = sum(int(r.get("forks_count", 0)) for r in repos)

    # Sort by stars desc, forks desc, updated_at desc
    sorted_repos = sorted(
        repos,
        key=lambda r: (
            int(r.get("stargazers_count", 0)),
            int(r.get("forks_count", 0)),
            r.get("updated_at", ""),
        ),
        reverse=True,
    )

    repo_summaries = [
        {
            "name": r["name"],
            "stars": int(r.get("stargazers_count", 0)),
            "forks": int(r.get("forks_count", 0)),
            "language": r.get("language") or "Markdown",
            "fork": bool(r.get("fork", False)),
            "homepage": r.get("homepage") or "",
            "description": r.get("description") or "",
            "html_url": r["html_url"],
            "updated_at": r.get("updated_at", ""),
        }
        for r in sorted_repos
    ]

    now = datetime.now(timezone.utc)
    snapshot = {
        "username": user["login"],
        "name": user.get("name") or username,
        "public_repos": len(repos),
        "api_public_repos": int(user.get("public_repos", len(repos))),
        "total_stars": total_stars,
        "total_forks": total_forks,
        "followers": int(user.get("followers", 0)),
        "following": int(user.get("following", 0)),
        "snapshot_iso": now.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "snapshot_label": now.strftime("%b %d, %Y").upper(),
        "inclusion_rules": "All owned public repositories returned by /users/SiddSynth/repos?type=owner (paginated, 100/page).",
        "repos": repo_summaries,
    }
    return snapshot


def main() -> None:
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    stats = collect_stats("SiddSynth")
    OUT_PATH.write_text(json.dumps(stats, indent=2), encoding="utf-8")
    print(
        f"Saved {OUT_PATH.relative_to(ROOT)}: "
        f"repos={stats['public_repos']}, stars={stats['total_stars']}, "
        f"forks={stats['total_forks']}, followers={stats['followers']} ({stats['snapshot_label']})"
    )


if __name__ == "__main__":
    main()
