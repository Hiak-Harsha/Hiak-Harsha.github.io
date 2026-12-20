"""Fetch live GitHub repositories, OSS PRs, telemetry, and LeetCode stats into data/portfolio.json."""
from __future__ import annotations

from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
import sys
import urllib.error
import urllib.request

GITHUB_USER = "Hiak-Harsha"
LEETCODE_USER = "HIAK_HARSHA"
ROOT = Path(__file__).resolve().parent.parent
OUT_PATH = ROOT / "data" / "portfolio.json"


def http_json(url: str, data: dict | None = None, headers: dict | None = None) -> dict | list:
    req_headers = {
        "User-Agent": f"{GITHUB_USER}-portfolio-sync",
        "Accept": "application/vnd.github+json",
    }
    token = os.environ.get("GITHUB_TOKEN")
    if token and "api.github.com" in url:
        req_headers["Authorization"] = f"Bearer {token}"
    if headers:
        req_headers.update(headers)
    payload = None
    if data is not None:
        payload = json.dumps(data).encode("utf-8")
        req_headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=payload, headers=req_headers)
    with urllib.request.urlopen(req, timeout=25) as resp:
        return json.loads(resp.read().decode("utf-8"))


def http_text(url: str) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": f"{GITHUB_USER}-portfolio-sync"})
    with urllib.request.urlopen(req, timeout=25) as resp:
        return resp.read().decode("utf-8")


def fetch_github_repos() -> list[dict]:
    repos: list[dict] = []
    page = 1
    while True:
        batch = http_json(
            f"https://api.github.com/users/{GITHUB_USER}/repos"
            f"?type=owner&sort=pushed&direction=desc&per_page=100&page={page}"
        )
        if not isinstance(batch, list) or not batch:
            break
        for r in batch:
            if r.get("fork") or r.get("private") or r.get("name") in (GITHUB_USER, f"{GITHUB_USER}.github.io"):
                continue
            repos.append(
                {
                    "name": r["name"],
                    "description": (r.get("description") or "").strip(),
                    "url": r["html_url"],
                    "homepage": (r.get("homepage") or "").strip(),
                    "language": r.get("language") or "",
                    "topics": r.get("topics") or [],
                    "stars": int(r.get("stargazers_count") or 0),
                    "forks": int(r.get("forks_count") or 0),
                    "pushed_at": r.get("pushed_at") or "",
                    "license": (r.get("license") or {}).get("spdx_id") or "",
                    "size": int(r.get("size") or 0),
                }
            )
        if len(batch) < 100:
            break
        page += 1
    return repos


def fetch_external_prs() -> list[dict]:
    res = http_json(
        f"https://api.github.com/search/issues"
        f"?q=author:{GITHUB_USER}+type:pr+-user:{GITHUB_USER}&sort=updated&order=desc&per_page=30"
    )
    prs: list[dict] = []
    for item in res.get("items", []):
        merged = bool((item.get("pull_request") or {}).get("merged_at"))
        is_open = item.get("state") == "open"
        if not merged and not is_open:
            continue
        repo_full = "/".join(item["repository_url"].split("/")[-2:])
        prs.append(
            {
                "repo": repo_full,
                "number": int(item["number"]),
                "title": item["title"],
                "url": item["html_url"],
                "status": "merged" if merged else "open",
                "updated_at": item.get("updated_at") or "",
            }
        )
    return prs


def fetch_contributions() -> int | None:
    try:
        html = http_text(f"https://github.com/users/{GITHUB_USER}/contributions")
        m = re.search(r"([\d,]+)\s+contributions\s+in\s+the\s+last\s+year", html)
        if m:
            return int(m.group(1).replace(",", ""))
    except Exception as exc:
        print(f"[warn] contributions fetch failed: {exc}", file=sys.stderr)
    return None


def fetch_leetcode(previous: dict | None) -> dict:
    query = """
    query getUserProfile($username: String!) {
      matchedUser(username: $username) {
        username
        submitStats: submitStatsGlobal {
          acSubmissionNum { difficulty count }
        }
        profile { ranking }
        userCalendar { streak totalActiveDays }
      }
    }
    """
    try:
        res = http_json(
            "https://leetcode.com/graphql",
            data={"query": query, "variables": {"username": LEETCODE_USER}},
            headers={"Referer": "https://leetcode.com"},
        )
        user = (res.get("data") or {}).get("matchedUser")
        if user:
            stats = user.get("submitStats", {}).get("acSubmissionNum", [])
            counts = {s["difficulty"]: int(s["count"]) for s in stats}
            return {
                "username": user["username"],
                "url": f"https://leetcode.com/u/{user['username']}/",
                "total": counts.get("All", 0),
                "easy": counts.get("Easy", 0),
                "medium": counts.get("Medium", 0),
                "hard": counts.get("Hard", 0),
                "ranking": (user.get("profile") or {}).get("ranking"),
                "streak": (user.get("userCalendar") or {}).get("streak", 0),
                "activeDays": (user.get("userCalendar") or {}).get("totalActiveDays", 0),
                "live": True,
            }
    except Exception as exc:
        print(f"[warn] LeetCode fetch failed, keeping previous snapshot: {exc}", file=sys.stderr)
    if previous:
        return previous
    return {
        "username": LEETCODE_USER,
        "url": f"https://leetcode.com/u/{LEETCODE_USER}/",
        "total": 0,
        "easy": 0,
        "medium": 0,
        "hard": 0,
        "ranking": None,
        "streak": 0,
        "activeDays": 0,
        "live": False,
    }


def compute_languages(repos: list[dict]) -> list[dict]:
    ignore = {"HTML", "CSS", "Makefile", "Batchfile", "Mako", "VBScript", "Dockerfile", "Shell"}
    counts: dict[str, int] = {}
    for r in repos:
        lang = r.get("language")
        if not lang or lang in ignore:
            continue
        counts[lang] = counts.get(lang, 0) + 1
    return [
        {"name": name, "repos": count}
        for name, count in sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))
    ]


def main() -> None:
    prev = {}
    if OUT_PATH.exists():
        try:
            prev = json.loads(OUT_PATH.read_text(encoding="utf-8"))
        except Exception:
            prev = {}

    repos = fetch_github_repos()
    prs = fetch_external_prs()
    contributions = fetch_contributions() or prev.get("profile", {}).get("contributions_1y") or 0
    leetcode = fetch_leetcode(prev.get("leetcode"))
    languages = compute_languages(repos)
    total_stars = sum(r["stars"] for r in repos)

    payload = {
        "updated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "profile": {
            "name": "Lalam Harsha Sri Vardhan",
            "handle": GITHUB_USER,
            "headline": "Building AI systems, quantitative engines, developer tools & full-stack software.",
            "bio": "Pre-final-year B.Tech Computer Science & Engineering student at GITAM University (CGPA 8.58/10, 2028) shipping agentic runtimes, research pipelines, and open-source fixes across scientific Python.",
            "location": "Visakhapatnam, India",
            "email": "harshasrivardhan.lalam@gmail.com",
            "github": f"https://github.com/{GITHUB_USER}",
            "linkedin": "https://www.linkedin.com/in/harsha-sri-vardhan-lalam-9705a52a0",
            "contributions_1y": contributions,
            "total_stars": total_stars,
        },
        "flagships": ["Quant-Alpha-Engine", "dynamic-dual-model"],
        "archive": ["ChainSentinal", "BharatSR"],
        "hackathons": [
            {
                "title": "Smart India Hackathon (SIH 2026)",
                "role": "Cleared GITAM Internal Selection",
                "description": "Engineered end-to-end ML, forensics, and satellite imaging prototypes for NTRO and national problem statements.",
                "meta": "GITAM University · Team Engineering",
                "url": "",
            },
            {
                "title": "ANITS Hackathon",
                "role": "Participant / Builder",
                "description": "Competitive rapid-prototyping hackathon sprint building under strict time constraints.",
                "meta": "ANITS · Visakhapatnam",
                "url": "",
            },
            {
                "title": "SIH Problem Statement 25022 (RAIL_OPT)",
                "role": "Live Prototype",
                "description": "Real-time railway traffic optimization & Operations Control Center built with OR-Tools and Three.js.",
                "meta": "Smart India Hackathon",
                "url": "https://rail-opt-rho.vercel.app",
            },
        ],
        "education": {
            "degree": "B.Tech in Computer Science & Engineering",
            "institution": "GITAM Deemed to be University, Visakhapatnam",
            "period": "Expected 2028",
            "grade": "CGPA 8.58 / 10 (No Backlogs)",
        },
        "leetcode": leetcode,
        "languages": languages,
        "external_prs": prs,
        "repos": repos,
    }

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(
        f"Synced {len(repos)} repos, {len(prs)} OSS PRs, "
        f"leetcode={leetcode['total']} ({leetcode['easy']}E/{leetcode['medium']}M/{leetcode['hard']}H), "
        f"contribs={contributions}"
    )


if __name__ == "__main__":
    main()
