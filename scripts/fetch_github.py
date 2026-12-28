"""Fetch real live GitHub stats, commits, repos, and contribution calendar.

Pure Python stdlib. Reads authentication from GH_TOKEN environment variable
(set via GitHub Actions secrets.GH_PROFILE_TOKEN || github.token).
Never logs, writes, or embeds any token.

Writes clean validated JSON to data/github_live.json.
"""

from __future__ import annotations

import json
import os
import sys
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
OUT_PATH = DATA_DIR / "github_live.json"

LOGIN = os.environ.get("GH_LOGIN", "Akshat29-creator")
IST = timezone(timedelta(hours=5, minutes=30))

GRAPHQL_QUERY = """
query($login: String!) {
  user(login: $login) {
    login
    name
    followers { totalCount }
    following { totalCount }
    createdAt
    repositories(first: 100, privacy: PUBLIC, isFork: false, orderBy: {field: PUSHED_AT, direction: DESC}) {
      totalCount
      nodes {
        name
        description
        url
        homepageUrl
        stargazerCount
        forkCount
        pushedAt
        primaryLanguage { name color }
        licenseInfo { spdxId }
        defaultBranchRef {
          target {
            ... on Commit {
              history(first: 5) {
                nodes {
                  oid
                  messageHeadline
                  committedDate
                  url
                }
              }
            }
          }
        }
      }
    }
    contributionsCollection {
      totalCommitContributions
      totalPullRequestContributions
      totalIssueContributions
      totalRepositoryContributions
      restrictedContributionsCount
      contributionCalendar {
        totalContributions
        weeks {
          contributionDays {
            date
            contributionCount
          }
        }
      }
    }
  }
}
"""

FLAGSHIP_SLUGS = {
    "noteforge": "NoteForge_Pro",
    "researchpilot": "Research-Pilot",
    "degreeplanner": "Degree_Planner_Backend",
    "deepsea": "Minor_Project",
}


def _clean_text(s: str | None, max_len: int = 80) -> str:
    if not s:
        return ""
    cleaned = " ".join(str(s).replace("\r", " ").replace("\n", " ").split())
    if len(cleaned) > max_len:
        return cleaned[: max_len - 1].rstrip() + "…"
    return cleaned


def _compute_longest_and_current_streak(days: list[dict[str, Any]]) -> tuple[int, int]:
    longest = 0
    run = 0
    for d in days:
        if d.get("contributionCount", 0) > 0:
            run += 1
            if run > longest:
                longest = run
        else:
            run = 0
    # Current streak walks backwards from latest day (allowing today=0 if yesterday>0)
    cur = 0
    idx = len(days) - 1
    if idx >= 0 and days[idx].get("contributionCount", 0) == 0:
        idx -= 1
    while idx >= 0 and days[idx].get("contributionCount", 0) > 0:
        cur += 1
        idx -= 1
    return longest, cur


def fetch_graphql(token: str | None) -> dict[str, Any]:
    if not token:
        raise RuntimeError("GH_TOKEN environment variable is required for GitHub GraphQL API.")
    payload = json.dumps({"query": GRAPHQL_QUERY, "variables": {"login": LOGIN}}).encode("utf-8")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=payload,
        headers={
            "Authorization": f"bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": "Akshat29-creator-profile-engine",
            "Accept": "application/vnd.github+json",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=25) as resp:
        raw = json.loads(resp.read().decode("utf-8"))
    if "errors" in raw and not raw.get("data"):
        raise RuntimeError(f"GraphQL error: {raw['errors'][0].get('message', 'unknown')}")
    return raw["data"]["user"]


def normalize_snapshot(user: dict[str, Any]) -> dict[str, Any]:
    now_utc = datetime.now(timezone.utc)
    now_ist = now_utc.astimezone(IST)
    repos = user["repositories"]["nodes"]
    cc = user["contributionsCollection"]
    cal = cc["contributionCalendar"]
    weeks = cal["weeks"]
    days = [d for w in weeks for d in w["contributionDays"]]

    total_stars = sum(int(r.get("stargazerCount", 0)) for r in repos)
    total_forks = sum(int(r.get("forkCount", 0)) for r in repos)
    active_days = sum(1 for d in days if d.get("contributionCount", 0) > 0)
    max_day = max((int(d.get("contributionCount", 0)) for d in days), default=0)
    longest_streak, current_streak = _compute_longest_and_current_streak(days)

    # Active primary-language repo counts since 2025 (avoids 2023 vendored PHP / .venv byte skew)
    active_counts: dict[str, int] = {}
    lang_colors: dict[str, str] = {}
    all_counts: dict[str, int] = {}
    for r in repos:
        pl = r.get("primaryLanguage")
        if pl and pl.get("name"):
            lname = pl["name"]
            all_counts[lname] = all_counts.get(lname, 0) + 1
            if pl.get("color"):
                lang_colors[lname] = pl["color"]
            if (r.get("pushedAt") or "") >= "2025-01-01":
                active_counts[lname] = active_counts.get(lname, 0) + 1

    active_langs = [
        {"name": name, "repos": count, "color": lang_colors.get(name, "#00e5ff")}
        for name, count in sorted(active_counts.items(), key=lambda kv: (-kv[1], kv[0]))
    ]

    # Collect latest real commits across public non-fork repos
    commits: list[dict[str, str]] = []
    for r in repos:
        branch = r.get("defaultBranchRef") or {}
        target = branch.get("target") or {}
        hist = (target.get("history") or {}).get("nodes") or []
        for c in hist:
            commits.append(
                {
                    "repo": r["name"],
                    "oid": (c.get("oid") or "")[:7],
                    "message": _clean_text(c.get("messageHeadline"), 52),
                    "date": (c.get("committedDate") or "")[:10],
                    "timestamp": c.get("committedDate") or "",
                }
            )
    commits.sort(key=lambda x: x["timestamp"], reverse=True)
    latest_commits = [
        {"repo": c["repo"], "oid": c["oid"], "message": c["message"], "date": c["date"]}
        for c in commits[:6]
    ]

    # Top recently updated public non-fork repos
    recent_repos = [
        {
            "name": r["name"],
            "url": r["url"],
            "description": _clean_text(r.get("description"), 56),
            "language": (r.get("primaryLanguage") or {}).get("name") or "",
            "color": (r.get("primaryLanguage") or {}).get("color") or "#6e8db8",
            "stars": int(r.get("stargazerCount", 0)),
            "pushed_at": (r.get("pushedAt") or "")[:10],
            "homepage": (r.get("homepageUrl") or "").strip(),
        }
        for r in repos[:6]
    ]

    # Live flagship metadata
    repo_by_name = {r["name"]: r for r in repos}
    flagship: dict[str, dict[str, Any]] = {}
    for slug, rname in FLAGSHIP_SLUGS.items():
        r = repo_by_name.get(rname)
        if not r:
            continue
        lic = (r.get("licenseInfo") or {}).get("spdxId") or ""
        if lic == "NOASSERTION":
            lic = ""
        flagship[slug] = {
            "name": r["name"],
            "url": r["url"],
            "description": _clean_text(r.get("description"), 120),
            "language": (r.get("primaryLanguage") or {}).get("name") or "",
            "stars": int(r.get("stargazerCount", 0)),
            "forks": int(r.get("forkCount", 0)),
            "pushed_at": (r.get("pushedAt") or "")[:10],
            "pushed_ym": (r.get("pushedAt") or "")[:7],
            "license": lic,
            "homepage": (r.get("homepageUrl") or "").strip(),
        }

    # Last 26 weeks contribution matrix for 3D isometric voxel skyline
    recent_weeks = [
        [int(d.get("contributionCount", 0)) for d in w["contributionDays"]]
        for w in weeks[-26:]
    ]

    return {
        "updated_utc": now_utc.strftime("%Y-%m-%d %H:%M UTC"),
        "updated_ist": now_ist.strftime("%Y-%m-%d %H:%M IST"),
        "login": user["login"],
        "stats": {
            "public_repos": int(user["repositories"]["totalCount"]),
            "stars": total_stars,
            "forks": total_forks,
            "followers": int(user["followers"]["totalCount"]),
            "following": int(user["following"]["totalCount"]),
            "contributions_365d": int(cal["totalContributions"]),
            "commits_365d": int(cc["totalCommitContributions"]),
            "prs_365d": int(cc["totalPullRequestContributions"]),
            "issues_365d": int(cc["totalIssueContributions"]),
            "restricted_365d": int(cc["restrictedContributionsCount"]),
            "active_days_365d": active_days,
            "max_day": max_day,
            "longest_streak": longest_streak,
            "current_streak": current_streak,
        },
        "active_languages": active_langs,
        "all_primary_language_counts": all_counts,
        "recent_weeks": recent_weeks,
        "latest_commits": latest_commits,
        "recent_repos": recent_repos,
        "flagship": flagship,
    }


def main() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    try:
        user = fetch_graphql(token)
        snap = normalize_snapshot(user)
    except (urllib.error.URLError, RuntimeError, KeyError, json.JSONDecodeError) as exc:
        if OUT_PATH.exists():
            print(f"WARN: Live fetch failed ({exc}); keeping existing {OUT_PATH.name}", file=sys.stderr)
            return
        print(f"ERROR: Live fetch failed and no fallback snapshot exists: {exc}", file=sys.stderr)
        sys.exit(1)

    OUT_PATH.write_text(json.dumps(snap, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    st = snap["stats"]
    print(
        f"Updated {OUT_PATH.name}: repos={st['public_repos']} stars={st['stars']} "
        f"followers={st['followers']} contribs={st['contributions_365d']} "
        f"streak={st['longest_streak']}d at {snap['updated_utc']}"
    )


if __name__ == "__main__":
    main()
