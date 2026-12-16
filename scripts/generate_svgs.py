#!/usr/bin/env python3
"""
Cinematic Sci-Fi / Cyberpunk HUD — Contribution-Square Animated SVG Generator.

Generates 6 paired Dark ("Deep Space Cyberpunk HUD") & Light ("Frosted Architectural Ice")
animated SVGs (width=850) using 100% inline SVG + CSS @keyframes:
  - ZERO JavaScript
  - ZERO external fonts, images, or CDN links (100% GitHub Camo compatible)
  - Compact shared CSS class buckets to keep SVG files fast & lightweight

Blocks:
  1. hero     (26x26 particle-implosion avatar + 6s laser scanner + kinetic THIEN DUC
               with holographic sheen & periodic micro-glitch)
  2. about    (circuit-board git log --graph with flowing energy pulse & radar pings)
  3. stack    (dark glass / frosted ice tech armory with top edge glow & gentle float)
  4. stats    (reactor-charging stacked bars with spark tip + diagonal pop-in 10x10 waffle)
  5. streak   (aurora wave 52x7 heatmap + telemetry HUD with animated Current Streak arc)
  6. projects (asymmetric 3-card Bento Spotlight grid with top-edge laser beams & TX footer)
"""

from __future__ import annotations

import datetime as dt
import math
import os
import random
import sys
import textwrap
from pathlib import Path
from typing import Any
from xml.sax.saxutils import escape

import requests
from PIL import Image, ImageEnhance, ImageOps

# ==============================================================================
# 1. USER PROFILE & FILTER CONFIGURATION
# ==============================================================================

EXCLUDED_REPOS: set[str] = {"SketchFang", "thienduc-07"}
EXCLUDED_REPOS_LOWER: set[str] = {name.lower() for name in EXCLUDED_REPOS}

PROFILE: dict[str, Any] = {
    "username": os.environ.get("GH_USERNAME", "thienduc-07").strip() or "thienduc-07",
    "display_name": "THIEN DUC",
    "full_name": "Lê Thiên Đức",
    "tagline": "Building AI agents, Python tools & interactive web apps",
    "location": "Ho Chi Minh City, Vietnam",
    "status": "open to build",
    "avatar_candidates": ["avatar.jpg", "avatar.jpeg", "avatar.png"],
    "about_commits": [
        {
            "hash": "a7f3c91",
            "tag": "feat(ai):",
            "msg": "Building autonomous AI agents & Python automation",
            "ref": "HEAD -> main",
        },
        {
            "hash": "e4b20d8",
            "tag": "feat(web):",
            "msg": "Crafting full-stack Python & TypeScript applications",
            "ref": "feat/core",
        },
        {
            "hash": "9c18f5a",
            "tag": "feat(game):",
            "msg": "Prototyping interactive C# & browser experiences",
            "ref": "",
        },
        {
            "hash": "6d04e2b",
            "tag": "style(ui):",
            "msg": "Obsessed with crisp sci-fi HUDs & smooth CSS motion",
            "ref": "",
        },
        {
            "hash": "3b91a4c",
            "tag": "chore(loc):",
            "msg": "Based in Ho Chi Minh City · Shipping ideas every week",
            "ref": "",
        },
        {
            "hash": "1f52c7e",
            "tag": "docs(now):",
            "msg": "Always exploring new tools & open-source workflows",
            "ref": "v2.0",
        },
    ],
    "stack": [
        {"name": "Python", "sub": "AI & Automation", "level": 4},
        {"name": "TypeScript", "sub": "Typed Web Apps", "level": 4},
        {"name": "JavaScript", "sub": "Frontend & Tools", "level": 3},
        {"name": "C#", "sub": "Games & Motion", "level": 3},
        {"name": "HTML5", "sub": "Semantic Markup", "level": 4},
        {"name": "CSS3", "sub": "Motion & Layouts", "level": 3},
        {"name": "Git", "sub": "Version Control", "level": 4},
        {"name": "VS Code", "sub": "Daily Workbench", "level": 4},
    ],
    # 3 curated flagship projects for the Asymmetric Bento Grid (1 Featured + 2 Secondary)
    "fallback_projects": [
        {
            "name": "AGENTVIP",
            "description": "Autonomous AI agent workspace combining a high-throughput Python orchestration engine with TypeScript tooling and interactive control interfaces.",
            "tag": "Python · TS",
            "stars": 0,
            "url": "https://github.com/thienduc-07/AGENTVIP",
        },
        {
            "name": "Shadowboxing",
            "description": "Interactive C# game and fast-paced shadowboxing movement training prototype.",
            "tag": "C#",
            "stars": 1,
            "url": "https://github.com/thienduc-07/Shadowboxing",
        },
        {
            "name": "Timdothatlac",
            "description": "Full-stack lost-and-found web platform powered by Python, HTML5, and JavaScript.",
            "tag": "Python · Web",
            "stars": 0,
            "url": "https://github.com/thienduc-07/Timdothatlac",
        },
    ],
}

# ==============================================================================
# 2. HUD COLOR SYSTEMS (Dark: Deep Space Cyberpunk | Light: Frosted Ice)
# ==============================================================================

THEMES: dict[str, dict[str, Any]] = {
    "dark": {
        "is_dark": True,
        "bg_start": "#070b14",
        "bg_mid": "#0a1020",
        "bg_end": "#0d1322",
        "header_start": "#0d1425",
        "header_end": "#090f1d",
        "glass_top": "#121d33",
        "glass_bot": "#0c1424",
        "border": "#1e3050",
        "border_bright": "#3b6eb5",
        "divider": "#182640",
        "bracket": "#00e5ff",
        "bracket_alt": "#58a6ff",
        "dot_color": "#58a6ff",
        "dot_opacity": "0.11",
        "glow_primary": "#00e5ff",
        "glow_secondary": "#1f6feb",
        "glow_opacity_a": "0.16",
        "glow_opacity_b": "0.18",
        "text_primary": "#eaf2ff",
        "text_secondary": "#9ab1d1",
        "text_muted": "#667d9e",
        "levels": ["#131c2e", "#0c2d6b", "#1f6feb", "#58a6ff", "#00e5ff"],
        "spark": "#a5f3fc",
        "accent": "#58a6ff",
        "accent_bright": "#00e5ff",
        "laser": "#00e5ff",
        "laser_core": "#e0faff",
        "glitch_a": "#00e5ff",
        "glitch_b": "#818cf8",
        "waffle": ["#58a6ff", "#00e5ff", "#1f6feb", "#7aa2f7", "#0c2d6b"],
        "badge_bg": "#10203a",
        "badge_border": "#26497a",
        "badge_text": "#8be9ff",
        "hash_color": "#00e5ff",
        "tag_color": "#58a6ff",
        "online_dot": "#00e5ff",
        "top_edge_start": "#00e5ff",
        "top_edge_mid": "#58a6ff",
        "sheen_color": "#ffffff",
    },
    "light": {
        "is_dark": False,
        "bg_start": "#ffffff",
        "bg_mid": "#f7faff",
        "bg_end": "#eef4ff",
        "header_start": "#f4f8ff",
        "header_end": "#eaf1fc",
        "glass_top": "#ffffff",
        "glass_bot": "#f4f8ff",
        "border": "#c9dcf4",
        "border_bright": "#60a5fa",
        "divider": "#dae6f7",
        "bracket": "#2563eb",
        "bracket_alt": "#0284c7",
        "dot_color": "#2563eb",
        "dot_opacity": "0.09",
        "glow_primary": "#38bdf8",
        "glow_secondary": "#93c5fd",
        "glow_opacity_a": "0.18",
        "glow_opacity_b": "0.22",
        "text_primary": "#0b1930",
        "text_secondary": "#334b6e",
        "text_muted": "#607799",
        "levels": ["#e6f0ff", "#bfdbfe", "#60a5fa", "#2563eb", "#1e3a8a"],
        "spark": "#0284c7",
        "accent": "#2563eb",
        "accent_bright": "#1e3a8a",
        "laser": "#0284c7",
        "laser_core": "#38bdf8",
        "glitch_a": "#0284c7",
        "glitch_b": "#6366f1",
        "waffle": ["#2563eb", "#1e3a8a", "#0284c7", "#60a5fa", "#bfdbfe"],
        "badge_bg": "#e4efff",
        "badge_border": "#a7c8f5",
        "badge_text": "#1e3a8a",
        "hash_color": "#1e3a8a",
        "tag_color": "#2563eb",
        "online_dot": "#0284c7",
        "top_edge_start": "#0284c7",
        "top_edge_mid": "#3b82f6",
        "sheen_color": "#ffffff",
    },
}

SVG_WIDTH = 850
AVATAR_GRID = 40
MONO_FONT = "'SFMono-Regular', Consolas, 'Liberation Mono', Menlo, monospace"
SVG_LOCK_CSS = (
    "svg,text,g,rect,path{"
    "user-select:none;-webkit-user-select:none;-moz-user-select:none;"
    "-webkit-user-drag:none;pointer-events:none}"
)

# ==============================================================================
# 3. 5x7 BITMAP PIXEL FONT
# ==============================================================================

PIXEL_FONT: dict[str, list[str]] = {
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "B": ["11110", "10001", "10001", "11110", "10001", "10001", "11110"],
    "C": ["01110", "10001", "10000", "10000", "10000", "10001", "01110"],
    "D": ["11110", "10001", "10001", "10001", "10001", "10001", "11110"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "F": ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
    "G": ["01110", "10001", "10000", "10111", "10001", "10001", "01110"],
    "H": ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    "I": ["11111", "00100", "00100", "00100", "00100", "00100", "11111"],
    "J": ["00111", "00010", "00010", "00010", "10010", "10010", "01100"],
    "K": ["10001", "10010", "10100", "11000", "10100", "10010", "10001"],
    "L": ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    "M": ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    "N": ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "P": ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
    "Q": ["01110", "10001", "10001", "10001", "10101", "10010", "01101"],
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    "U": ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
    "V": ["10001", "10001", "10001", "10001", "10001", "01010", "00100"],
    "W": ["10001", "10001", "10001", "10101", "10101", "11011", "10001"],
    "X": ["10001", "10001", "01010", "00100", "01010", "10001", "10001"],
    "Y": ["10001", "10001", "01010", "00100", "00100", "00100", "00100"],
    "Z": ["11111", "00001", "00010", "00100", "01000", "10000", "11111"],
    "0": ["01110", "10001", "10011", "10101", "11001", "10001", "01110"],
    "1": ["00100", "01100", "00100", "00100", "00100", "00100", "01110"],
    "2": ["01110", "10001", "00001", "00110", "01000", "10000", "11111"],
    "3": ["11110", "00001", "00001", "01110", "00001", "00001", "11110"],
    "4": ["00010", "00110", "01010", "10010", "11111", "00010", "00010"],
    "5": ["11111", "10000", "11110", "00001", "00001", "10001", "01110"],
    "6": ["01110", "10000", "11110", "10001", "10001", "10001", "01110"],
    "7": ["11111", "00001", "00010", "00100", "01000", "01000", "01000"],
    "8": ["01110", "10001", "10001", "01110", "10001", "10001", "01110"],
    "9": ["01110", "10001", "10001", "01111", "00001", "00010", "01100"],
    "-": ["00000", "00000", "00000", "11111", "00000", "00000", "00000"],
    "_": ["00000", "00000", "00000", "00000", "00000", "00000", "11111"],
    ".": ["00000", "00000", "00000", "00000", "00000", "01100", "01100"],
    "/": ["00001", "00010", "00010", "00100", "01000", "01000", "10000"],
    " ": ["000", "000", "000", "000", "000", "000", "000"],
}

# ==============================================================================
# 4. CRAFTED 26x26 CYBER-DEV PIXEL AVATAR (Fallback when avatar.jpg absent)
# ==============================================================================

FALLBACK_AVATAR_GRID: list[str] = [
    "00000000000000000000000000",
    "01000000011111111000000010",
    "00100001122222222110000100",
    "00000012223333332221000020",
    "00000122333333333322100000",
    "00001223322222222332210000",
    "01001233221111112233210000",
    "00012232111111111123221010",
    "00012321122222222112321000",
    "00012321233333333212321000",
    "00012321234433443212321000",
    "00012321234433443212321000",
    "00012321233333333212321000",
    "00012321122222222112321000",
    "00001232111122111123210000",
    "01001223211111111232210000",
    "00000122322111122322100100",
    "00001122233222233222110000",
    "00012222223333332222221000",
    "00122232222344322223222100",
    "01222332222233222223322210",
    "01223322222233222222332210",
    "01223222222233222222232210",
    "01222222222233222222222210",
    "01222222222233222222222210",
    "00000000000000000000000000",
]

# ==============================================================================
# 5. GITHUB GRAPHQL DATA FETCHING (with EXCLUDED_REPOS Filter & Offline Fallback)
# ==============================================================================

GRAPHQL_QUERY = """
query($login: String!) {
  user(login: $login) {
    name
    login
    repositories(first: 100, ownerAffiliations: OWNER, isFork: false, orderBy: {field: STARGAZERS, direction: DESC}) {
      totalCount
      nodes {
        name
        description
        url
        stargazers { totalCount }
        primaryLanguage { name }
        languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
          edges {
            size
            node { name }
          }
        }
      }
    }
    pinnedItems(first: 6, types: REPOSITORY) {
      nodes {
        ... on Repository {
          name
          description
          url
          stargazers { totalCount }
          primaryLanguage { name }
        }
      }
    }
    contributionsCollection {
      totalCommitContributions
      restrictedContributionsCount
      totalPullRequestContributions
      totalIssueContributions
      contributionCalendar {
        totalContributions
        weeks {
          contributionDays {
            date
            contributionCount
            contributionLevel
          }
        }
      }
    }
  }
}
"""

CONTRIBUTION_LEVEL_MAP = {
    "NONE": 0,
    "FIRST_QUARTILE": 1,
    "SECOND_QUARTILE": 2,
    "THIRD_QUARTILE": 3,
    "FOURTH_QUARTILE": 4,
}


def is_excluded_repo(name: str | None) -> bool:
    return not name or name.strip().lower() in EXCLUDED_REPOS_LOWER


def compute_streaks(days: list[dict[str, Any]]) -> tuple[int, int]:
    """Return (current_streak, longest_streak) from chronological contribution days."""
    if not days:
        return 0, 0
    longest = 0
    running = 0
    for day in days:
        if day["count"] > 0:
            running += 1
            longest = max(longest, running)
        else:
            running = 0
    idx = len(days) - 1
    if idx >= 0 and days[idx]["count"] == 0:
        idx -= 1
    current = 0
    while idx >= 0 and days[idx]["count"] > 0:
        current += 1
        idx -= 1
    return current, longest


def normalize_waffle_100(lang_weights: list[tuple[str, float]]) -> list[tuple[str, int]]:
    """Allocate exactly 100 waffle squares across top languages via Largest Remainder."""
    filtered = [(name, float(w)) for name, w in lang_weights if w > 0]
    if not filtered:
        return [("Python", 60), ("TypeScript", 22), ("JavaScript", 8), ("HTML", 6), ("C#", 4)]
    filtered.sort(key=lambda item: item[1], reverse=True)
    if len(filtered) > 5:
        top4 = filtered[:4]
        other_sum = sum(w for _, w in filtered[4:])
        filtered = top4 + [("Other", other_sum)]

    total = sum(w for _, w in filtered)
    exact = [(name, (w / total) * 100.0) for name, w in filtered]
    floors = [(name, int(math.floor(val)), val - math.floor(val)) for name, val in exact]
    counts = [max(1, fl) for _, fl, _ in floors]
    diff = 100 - sum(counts)
    if diff > 0:
        order = sorted(range(len(floors)), key=lambda i: floors[i][2], reverse=True)
        for i in order[:diff]:
            counts[i] += 1
    elif diff < 0:
        order = sorted(range(len(floors)), key=lambda i: counts[i], reverse=True)
        rem = -diff
        idx = 0
        while rem > 0:
            target = order[idx % len(order)]
            if counts[target] > 1:
                counts[target] -= 1
                rem -= 1
            idx += 1
    return [(floors[i][0], counts[i]) for i in range(len(floors))]


def generate_fallback_data() -> dict[str, Any]:
    """Deterministic realistic sample data tailored to thienduc-07 when offline / no token."""
    rng = random.Random(20260707)
    today = dt.date.today()
    days_since_sunday = (today.weekday() + 1) % 7
    current_week_sunday = today - dt.timedelta(days=days_since_sunday)
    grid_start = current_week_sunday - dt.timedelta(weeks=51)

    weeks: list[list[dict[str, Any]]] = []
    flat_days: list[dict[str, Any]] = []
    total_contribs = 0

    for w in range(52):
        week_days: list[dict[str, Any]] = []
        wave = 0.55 + 0.35 * math.sin(w * 0.32 + 0.8) + (0.25 if w >= 44 else 0.0)
        for d in range(7):
            cur = grid_start + dt.timedelta(days=w * 7 + d)
            if cur > today:
                week_days.append({"date": cur.isoformat(), "count": 0, "level": 0})
                continue

            is_recent_streak = (today - cur).days < 12
            weekend_factor = 0.72 if d in (0, 6) else 1.0
            prob = min(0.92, wave * weekend_factor)

            if is_recent_streak:
                count = rng.randint(2, 11)
            elif rng.random() < prob:
                intensity = rng.random()
                if intensity > 0.86:
                    count = rng.randint(9, 16)
                elif intensity > 0.62:
                    count = rng.randint(5, 8)
                elif intensity > 0.32:
                    count = rng.randint(2, 4)
                else:
                    count = 1
            else:
                count = 0

            level = 0 if count == 0 else (1 if count <= 2 else (2 if count <= 5 else (3 if count <= 9 else 4)))
            total_contribs += count
            entry = {"date": cur.isoformat(), "count": count, "level": level}
            week_days.append(entry)
            flat_days.append(entry)
        weeks.append(week_days)

    current_streak, longest_streak = compute_streaks(flat_days)
    languages = normalize_waffle_100(
        [("Python", 60.5), ("TypeScript", 22.5), ("JavaScript", 7.5), ("HTML", 5.5), ("C#", 4.0)]
    )
    safe_projects = [p for p in PROFILE["fallback_projects"] if not is_excluded_repo(p["name"])][:3]

    return {
        "source": "preview",
        "stats": {
            "Commits": total_contribs,
            "PRs": 24,
            "Issues": 16,
            "Stars": 14,
            "Repos": 10,
        },
        "languages": languages,
        "weeks": weeks,
        "total_contributions": total_contribs,
        "current_streak": current_streak,
        "longest_streak": longest_streak,
        "active_days": sum(1 for d in flat_days if d["count"] > 0),
        "date_start": flat_days[0]["date"] if flat_days else "",
        "date_end": flat_days[-1]["date"] if flat_days else "",
        "projects": safe_projects,
    }


def fetch_github_data(username: str, token: str | None) -> dict[str, Any]:
    """Fetch live GitHub stats via GraphQL API while filtering EXCLUDED_REPOS."""
    if not token:
        print("[info] GH_TOKEN not set — using crafted preview data for local rendering.")
        return generate_fallback_data()

    try:
        resp = requests.post(
            "https://api.github.com/graphql",
            json={"query": GRAPHQL_QUERY, "variables": {"login": username}},
            headers={
                "Authorization": f"bearer {token}",
                "Accept": "application/vnd.github+json",
                "User-Agent": "contribution-square-hud-generator",
            },
            timeout=20,
        )
        resp.raise_for_status()
        payload = resp.json()
        if payload.get("errors"):
            raise RuntimeError(str(payload["errors"]))
        user = payload.get("data", {}).get("user")
        if not user:
            raise RuntimeError(f"User '{username}' not found via GraphQL API.")
    except Exception as exc:
        print(f"[warn] GitHub GraphQL request failed ({exc}) — falling back to preview data.")
        return generate_fallback_data()

    repos_data = user.get("repositories", {})
    all_repo_nodes = [r for r in (repos_data.get("nodes") or []) if r and not is_excluded_repo(r.get("name"))]
    repo_by_name = {r["name"].lower(): r for r in all_repo_nodes}

    total_stars = sum((r.get("stargazers") or {}).get("totalCount", 0) for r in all_repo_nodes)
    total_repos = len(all_repo_nodes)

    # Aggregate language bytes across owned non-fork, non-excluded repositories
    lang_bytes: dict[str, int] = {}
    for repo in all_repo_nodes:
        edges = ((repo.get("languages") or {}).get("edges")) or []
        for edge in edges:
            size = edge.get("size", 0)
            lang_name = (edge.get("node") or {}).get("name")
            if lang_name and size > 0:
                lang_bytes[lang_name] = lang_bytes.get(lang_name, 0) + size

    languages = normalize_waffle_100(list(lang_bytes.items()))

    # Contributions & streaks
    cc = user.get("contributionsCollection") or {}
    commits = (cc.get("totalCommitContributions") or 0) + (cc.get("restrictedContributionsCount") or 0)
    prs = cc.get("totalPullRequestContributions") or 0
    issues = cc.get("totalIssueContributions") or 0

    cal = cc.get("contributionCalendar") or {}
    raw_weeks = (cal.get("weeks") or [])[-52:]

    weeks: list[list[dict[str, Any]]] = []
    flat_days: list[dict[str, Any]] = []
    for w in raw_weeks:
        week_days: list[dict[str, Any]] = []
        for day in w.get("contributionDays") or []:
            entry = {
                "date": day.get("date", ""),
                "count": int(day.get("contributionCount", 0)),
                "level": CONTRIBUTION_LEVEL_MAP.get(day.get("contributionLevel", "NONE"), 0),
            }
            week_days.append(entry)
            flat_days.append(entry)
        while len(week_days) < 7:
            week_days.append({"date": "", "count": 0, "level": 0})
        weeks.append(week_days[:7])

    total_contribs = int(cal.get("totalContributions", sum(d["count"] for d in flat_days)))
    current_streak, longest_streak = compute_streaks(flat_days)

    # Featured Bento Projects (3 slots): Pinned items (excluding EXCLUDED_REPOS) -> fallback
    projects: list[dict[str, Any]] = []
    seen_names: set[str] = set()
    pinned_nodes = (user.get("pinnedItems") or {}).get("nodes") or []
    for node in pinned_nodes:
        if len(projects) >= 3:
            break
        if not node or is_excluded_repo(node.get("name")):
            continue
        name = node["name"]
        seen_names.add(name.lower())
        projects.append(
            {
                "name": name,
                "description": node.get("description") or "Open-source project crafted on GitHub.",
                "tag": (node.get("primaryLanguage") or {}).get("name") or "Code",
                "stars": (node.get("stargazers") or {}).get("totalCount", 0),
                "url": node.get("url") or f"https://github.com/{username}/{name}",
            }
        )

    for fb in PROFILE["fallback_projects"]:
        if len(projects) >= 3:
            break
        if is_excluded_repo(fb["name"]):
            continue
        key = fb["name"].lower()
        if key in seen_names:
            continue
        seen_names.add(key)
        live = repo_by_name.get(key)
        projects.append(
            {
                "name": live["name"] if live else fb["name"],
                "description": (live.get("description") if live and live.get("description") else fb["description"]),
                "tag": fb["tag"],
                "stars": ((live.get("stargazers") or {}).get("totalCount", fb["stars"]) if live else fb["stars"]),
                "url": (live.get("url") if live else fb["url"]),
            }
        )

    return {
        "source": "live",
        "stats": {
            "Commits": commits,
            "PRs": prs,
            "Issues": issues,
            "Stars": total_stars,
            "Repos": total_repos,
        },
        "languages": languages,
        "weeks": weeks,
        "total_contributions": total_contribs,
        "current_streak": current_streak,
        "longest_streak": longest_streak,
        "active_days": sum(1 for d in flat_days if d["count"] > 0),
        "date_start": flat_days[0]["date"] if flat_days else "",
        "date_end": flat_days[-1]["date"] if flat_days else "",
        "projects": projects[:3],
    }


# ==============================================================================
# 6. 40x40 TRUE-COLOR PIXEL MOSAIC AVATAR LOADER (with Vignette & Window Mask)
# ==============================================================================


def _build_fallback_mosaic(theme: dict[str, Any]) -> tuple[list[list[int]], list[str], bool]:
    """Scale the 26x26 fallback cyber-dev grid cleanly to 40x40 using the 5 HUD levels."""
    palette = list(theme["levels"])
    grid: list[list[int]] = []
    for r in range(AVATAR_GRID):
        sr = min(25, int(r * 26 / AVATAR_GRID))
        row = []
        for c in range(AVATAR_GRID):
            sc = min(25, int(c * 26 / AVATAR_GRID))
            row.append(int(FALLBACK_AVATAR_GRID[sr][sc]))
        grid.append(row)
    return grid, palette, False


def load_avatar_mosaic(repo_root: Path, mode: str, theme: dict[str, Any]) -> tuple[list[list[int]], list[str], bool]:
    """
    Build a 40x40 True-Color Pixel Mosaic from avatar.jpg:
      - 90% subject-focused crop keeping crown, winking face, headphones & laptop centered
      - Sharpness + gentle autocontrast so eyes, beak, crown & headphones stay crisp
      - Radial vignette + directional upper-left window suppression blending edges into HUD bg
      - Adaptive 72-color quantization (MEDIANCUT) so SVG stays compact & visually lossless
    """
    avatar_path: Path | None = None
    for candidate in PROFILE["avatar_candidates"]:
        p = repo_root / candidate
        if p.is_file():
            avatar_path = p
            break

    if avatar_path is None:
        return _build_fallback_mosaic(theme)

    try:
        img = ImageOps.exif_transpose(Image.open(avatar_path)).convert("RGB")
    except Exception as exc:
        print(f"[warn] Could not decode {avatar_path.name} ({exc}) — using 40x40 fallback pattern.")
        return _build_fallback_mosaic(theme)

    w, h = img.size
    # Zoom crop to ~90% centered on the duck + crown + headphones + laptop
    side = int(min(w, h) * 0.90)
    left = int((w - side) * 0.30)
    top = int((h - side) * 0.48)
    img = img.crop((left, top, left + side, top + side))

    # Enhance local clarity & contrast prior to downsampling
    img = ImageOps.autocontrast(img, cutoff=1)
    img = ImageEnhance.Contrast(img).enhance(1.14)
    img = ImageEnhance.Sharpness(img).enhance(1.9)

    small = img.resize((AVATAR_GRID, AVATAR_GRID), Image.Resampling.LANCZOS)
    small = ImageEnhance.Color(small).enhance(0.92 if mode == "dark" else 0.96)
    small = ImageEnhance.Sharpness(small).enhance(1.28)

    # Theme-harmonized backdrop color for smooth vignette & window edge blending
    bg = (13, 21, 38) if mode == "dark" else (228, 238, 252)
    blended = Image.new("RGB", (AVATAR_GRID, AVATAR_GRID))
    px = small.load()
    bpx = blended.load()

    for r in range(AVATAR_GRID):
        ny = (r + 0.5) / AVATAR_GRID
        for c in range(AVATAR_GRID):
            nx = (c + 0.5) / AVATAR_GRID
            rv, gv, bv = px[c, r]

            # Elliptical radial vignette centered on duck face/crown/headphones
            dx = (nx - 0.53) / 0.53
            dy = (ny - 0.49) / 0.53
            rad = math.hypot(dx, dy)
            vig = 1.0 if rad <= 0.76 else max(0.14, 1.0 - ((rad - 0.76) / 0.56) ** 1.55)

            # Directional upper-left window suppression (leaves left headphone & laptop untouched)
            wdx = (nx - 0.04) / 0.27
            wdy = (ny - 0.19) / 0.38
            wdist = math.hypot(wdx, wdy)
            if wdist < 1.0:
                vig *= 0.12 + 0.88 * (wdist ** 2.2)

            # Subtle suppression for far right-edge warm lamp
            if nx > 0.91 and ny > 0.48:
                vig *= max(0.28, 1.0 - (nx - 0.91) * 5.2)

            nr = max(0, min(255, int(round(rv * vig + bg[0] * (1.0 - vig)))))
            ng = max(0, min(255, int(round(gv * vig + bg[1] * (1.0 - vig)))))
            nb = max(0, min(255, int(round(bv * vig + bg[2] * (1.0 - vig)))))
            bpx[c, r] = (nr, ng, nb)

    # Adaptive 72-color palette keeps true-color fidelity while shrinking SVG CSS cleanly
    q_img = blended.quantize(colors=72, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    raw_pal = q_img.getpalette() or []
    indices = list(q_img.getdata())
    used_indices = sorted(set(indices))
    remap = {old_i: new_i for new_i, old_i in enumerate(used_indices)}
    palette_hex = [
        f"#{raw_pal[i * 3]:02x}{raw_pal[i * 3 + 1]:02x}{raw_pal[i * 3 + 2]:02x}"
        for i in used_indices
    ]
    matrix = [
        [remap[indices[r * AVATAR_GRID + c]] for c in range(AVATAR_GRID)]
        for r in range(AVATAR_GRID)
    ]
    return matrix, palette_hex, True


# ==============================================================================
# 7. SHARED HUD CHROME, DEFS, FILTERS & PURE INLINE STACK ICONS
# ==============================================================================


def truncate_text(text: str, max_chars: int) -> str:
    text = " ".join(text.split())
    if len(text) <= max_chars:
        return text
    return text[: max(1, max_chars - 1)].rstrip() + "…"


def wrap_two_lines(text: str, width: int = 50) -> list[str]:
    clean = " ".join(text.split())
    lines = textwrap.wrap(clean, width=width, break_long_words=True)
    if not lines:
        return [""]
    if len(lines) <= 2:
        return lines
    second = lines[1]
    if len(second) >= width - 1:
        second = second[: width - 2].rstrip() + "…"
    else:
        second = second.rstrip(" ,.;:-") + "…"
    return [lines[0], second]


def format_number(n: int) -> str:
    if n >= 10000:
        return f"{n / 1000:.1f}k"
    return f"{n:,}"


def hud_common_defs(theme: dict[str, Any], height: int, extra_defs: str = "") -> str:
    """Shared <defs>: deep gradients, blueprint dot grid, neon bloom / ice shadow, clip path."""
    if theme["is_dark"]:
        bloom = """    <filter id="neonGlow" x="-40%" y="-40%" width="180%" height="180%">
      <feGaussianBlur stdDeviation="2.8" result="b"/>
      <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
    <filter id="softGlow" x="-30%" y="-30%" width="160%" height="160%">
      <feGaussianBlur stdDeviation="1.4" result="b"/>
      <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>"""
        panel_filter = ""
    else:
        bloom = """    <filter id="neonGlow" x="-25%" y="-25%" width="150%" height="150%">
      <feGaussianBlur stdDeviation="1.4" result="b"/>
      <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
    <filter id="softGlow" x="-20%" y="-20%" width="140%" height="140%">
      <feGaussianBlur stdDeviation="0.8" result="b"/>
      <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>"""
        panel_filter = """    <filter id="iceShadow" x="-8%" y="-10%" width="116%" height="128%">
      <feGaussianBlur in="SourceAlpha" stdDeviation="2.5" result="blur"/>
      <feOffset dy="2" result="off"/>
      <feFlood flood-color="#1e3a8a" flood-opacity="0.07" result="col"/>
      <feComposite in="col" in2="off" operator="in" result="sh"/>
      <feMerge><feMergeNode in="sh"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>"""

    return f"""  <defs>
    <linearGradient id="bgGrad" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{theme["bg_start"]}"/>
      <stop offset="52%" stop-color="{theme["bg_mid"]}"/>
      <stop offset="100%" stop-color="{theme["bg_end"]}"/>
    </linearGradient>
    <linearGradient id="hdrGrad" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{theme["header_start"]}"/>
      <stop offset="100%" stop-color="{theme["header_end"]}"/>
    </linearGradient>
    <linearGradient id="glassGrad" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{theme["glass_top"]}" stop-opacity="0.94"/>
      <stop offset="100%" stop-color="{theme["glass_bot"]}" stop-opacity="0.90"/>
    </linearGradient>
    <linearGradient id="topEdge" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{theme["top_edge_start"]}" stop-opacity="0"/>
      <stop offset="22%" stop-color="{theme["top_edge_start"]}" stop-opacity="0.85"/>
      <stop offset="55%" stop-color="{theme["top_edge_mid"]}" stop-opacity="0.55"/>
      <stop offset="100%" stop-color="{theme["top_edge_mid"]}" stop-opacity="0"/>
    </linearGradient>
    <radialGradient id="auraA" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="{theme["glow_primary"]}" stop-opacity="{theme["glow_opacity_a"]}"/>
      <stop offset="100%" stop-color="{theme["glow_primary"]}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="auraB" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="{theme["glow_secondary"]}" stop-opacity="{theme["glow_opacity_b"]}"/>
      <stop offset="100%" stop-color="{theme["glow_secondary"]}" stop-opacity="0"/>
    </radialGradient>
    <pattern id="dotGrid" width="16" height="16" patternUnits="userSpaceOnUse">
      <circle cx="2" cy="2" r="0.85" fill="{theme["dot_color"]}" opacity="{theme["dot_opacity"]}"/>
    </pattern>
    <clipPath id="cardClip">
      <rect x="0.5" y="0.5" width="{SVG_WIDTH - 1}" height="{height - 1}" rx="14"/>
    </clipPath>
{bloom}
{panel_filter}
{extra_defs}
  </defs>"""


def hud_card_shell(
    theme: dict[str, Any],
    height: int,
    aura_blobs: str = "",
) -> str:
    """Render layered HUD background: gradient + dot matrix + aura glows + frame + corner brackets."""
    b_col = theme["bracket"]
    b_alt = theme["bracket_alt"]
    glow_attr = ' filter="url(#softGlow)"' if theme["is_dark"] else ""
    w = SVG_WIDTH
    h = height
    # 4 technical L-shaped corner brackets + micro telemetry ruler ticks along bottom
    ticks = "".join(
        f'<line x1="{380 + i * 10}" y1="{h - 4}" x2="{380 + i * 10}" y2="{h - 1}" stroke="{theme["border"]}" stroke-width="1"/>'
        for i in range(10)
    )
    return f"""  <g clip-path="url(#cardClip)">
    <rect x="0" y="0" width="{w}" height="{h}" fill="url(#bgGrad)"/>
    <rect x="0" y="0" width="{w}" height="{h}" fill="url(#dotGrid)"/>
    {aura_blobs}
  </g>
  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="14" fill="none" stroke="{theme["border"]}" stroke-width="1"/>
  <!-- Top Specular Edge -->
  <line x1="28" y1="1" x2="{w - 28}" y2="1" stroke="url(#topEdge)" stroke-width="1.2"/>
  <!-- HUD Corner Brackets -->
  <g stroke-width="1.8" stroke-linecap="round" fill="none"{glow_attr}>
    <path d="M1 20 V11 Q1 1 11 1 H22" stroke="{b_col}"/>
    <path d="M{w - 22} 1 H{w - 11} Q{w - 1} 1 {w - 1} 11 V20" stroke="{b_alt}"/>
    <path d="M1 {h - 20} V{h - 11} Q1 {h - 1} 11 {h - 1} H22" stroke="{b_alt}"/>
    <path d="M{w - 22} {h - 1} H{w - 11} Q{w - 1} {h - 1} {w - 1} {h - 11} V{h - 20}" stroke="{b_col}"/>
  </g>
  {ticks}"""


def hud_header_bar(
    theme: dict[str, Any],
    command: str,
    height: int = 38,
) -> str:
    """Minimalist HUD header bar (left status squares + command only, zero right status badges)."""
    lv = theme["levels"]
    glow = ' filter="url(#softGlow)"' if theme["is_dark"] else ""
    header_cy = (1 + height) / 2.0  # Exact vertical center of header bar (19.5)
    sq_sz = 7.5
    sq_y = header_cy - sq_sz / 2.0
    parts = [
        f'<path d="M14 1 H{SVG_WIDTH - 14} Q{SVG_WIDTH - 1} 1 {SVG_WIDTH - 1} 14 V{height} H1 V14 Q1 1 14 1 Z" fill="url(#hdrGrad)"/>',
        f'<line x1="1" y1="{height}" x2="{SVG_WIDTH - 1}" y2="{height}" stroke="{theme["divider"]}" stroke-width="1"/>',
        f'<rect x="20" y="{sq_y:.2f}" width="{sq_sz}" height="{sq_sz}" rx="1.8" fill="{lv[2]}"/>',
        f'<rect x="32" y="{sq_y:.2f}" width="{sq_sz}" height="{sq_sz}" rx="1.8" fill="{lv[3]}"/>',
        f'<rect x="44" y="{sq_y:.2f}" width="{sq_sz}" height="{sq_sz}" rx="1.8" fill="{lv[4]}"{glow}/>',
        f'<text x="64" y="{header_cy:.1f}" dominant-baseline="central" class="m cp">$</text>',
        f'<text x="77" y="{header_cy:.1f}" dominant-baseline="central" class="m ct">{escape(command)}</text>',
    ]
    return "\n  ".join(parts)


def get_stack_icon_svg(name: str, theme: dict[str, Any]) -> str:
    """Pure inline SVG vector icons inside a 24x24 coordinate space (zero external URLs)."""
    c_main = theme["levels"][4]
    c_mid = theme["levels"][3]
    c_soft = theme["levels"][2]
    key = name.strip().lower()

    if key == "python":
        return (
            f'<path d="M11.8 3C8.5 3 8.7 4.4 8.7 4.4V6.6H12.1V7.3H7.2C7.2 7.3 4.8 7.0 4.8 10.4C4.8 13.8 6.9 13.6 6.9 13.6H8.2V11.8C8.2 11.8 8.1 9.7 10.3 9.7H13.8C13.8 9.7 15.7 9.7 15.7 7.8V4.9C15.7 4.9 16.0 3 11.8 3ZM10.1 4.2A0.75 0.75 0 1 1 10.1 5.7A0.75 0.75 0 1 1 10.1 4.2Z" fill="{c_main}"/>'
            f'<path d="M12.2 21C15.5 21 15.3 19.6 15.3 19.6V17.4H11.9V16.7H16.8C16.8 16.7 19.2 17.0 19.2 13.6C19.2 10.2 17.1 10.4 17.1 10.4H15.8V12.2C15.8 12.2 15.9 14.3 13.7 14.3H10.2C10.2 14.3 8.3 14.3 8.3 16.2V19.1C8.3 19.1 8.0 21 12.2 21ZM13.9 19.8A0.75 0.75 0 1 1 13.9 18.3A0.75 0.75 0 1 1 13.9 19.8Z" fill="{c_soft}"/>'
        )
    if key in ("typescript", "ts"):
        return (
            f'<rect x="3" y="3" width="18" height="18" rx="3.5" fill="none" stroke="{c_mid}" stroke-width="1.8"/>'
            f'<path d="M6.5 10.2H12.3M9.4 10.2V17.2" stroke="{c_main}" stroke-width="2" stroke-linecap="round"/>'
            f'<path d="M17.5 11.4C17.1 10.6 16.3 10.2 15.3 10.2C14.1 10.2 13.4 10.8 13.4 11.7C13.4 12.6 14.1 13.0 15.4 13.4C16.8 13.8 17.6 14.3 17.6 15.5C17.6 16.6 16.6 17.3 15.2 17.3C14.0 17.3 13.1 16.8 12.7 15.9" fill="none" stroke="{c_main}" stroke-width="1.9" stroke-linecap="round"/>'
        )
    if key in ("javascript", "js"):
        return (
            f'<rect x="3" y="3" width="18" height="18" rx="3.5" fill="none" stroke="{c_mid}" stroke-width="1.8"/>'
            f'<path d="M10.5 10.2V15.3C10.5 16.6 9.8 17.3 8.6 17.3C7.7 17.3 7.1 16.9 6.8 16.2" fill="none" stroke="{c_main}" stroke-width="2" stroke-linecap="round"/>'
            f'<path d="M17.4 11.4C17.0 10.6 16.2 10.2 15.2 10.2C14.0 10.2 13.3 10.8 13.3 11.7C13.3 12.6 14.0 13.0 15.3 13.4C16.7 13.8 17.5 14.3 17.5 15.5C17.5 16.6 16.5 17.3 15.1 17.3C13.9 17.3 13.0 16.8 12.6 15.9" fill="none" stroke="{c_main}" stroke-width="1.9" stroke-linecap="round"/>'
        )
    if key in ("c#", "csharp"):
        return (
            f'<polygon points="12,2.5 20.2,7.2 20.2,16.8 12,21.5 3.8,16.8 3.8,7.2" fill="none" stroke="{c_soft}" stroke-width="1.7" stroke-linejoin="round"/>'
            f'<path d="M11.6 9.1C10.9 8.5 10.0 8.2 9.1 8.2C7.1 8.2 5.8 9.8 5.8 12C5.8 14.2 7.1 15.8 9.1 15.8C10.1 15.8 11.0 15.4 11.6 14.7" fill="none" stroke="{c_main}" stroke-width="1.9" stroke-linecap="round"/>'
            f'<path d="M14.5 9.6L13.7 14.4M17.1 9.6L16.3 14.4M13.1 11.1H17.8M12.8 13.0H17.5" stroke="{c_mid}" stroke-width="1.5" stroke-linecap="round"/>'
        )
    if key in ("html", "html5"):
        return (
            f'<path d="M4.5 3.5H19.5L18.1 18.2L12 20.3L5.9 18.2L4.5 3.5Z" fill="none" stroke="{c_mid}" stroke-width="1.8" stroke-linejoin="round"/>'
            f'<path d="M15.8 7.5H8.5L8.9 11.2H15.2L14.7 15.4L12 16.3L9.3 15.4L9.1 13.6" fill="none" stroke="{c_main}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>'
        )
    if key in ("css", "css3"):
        return (
            f'<path d="M4.5 3.5H19.5L18.1 18.2L12 20.3L5.9 18.2L4.5 3.5Z" fill="none" stroke="{c_soft}" stroke-width="1.8" stroke-linejoin="round"/>'
            f'<path d="M8.2 7.6H15.8L15.3 11.4H9.4M15.3 11.4L14.8 15.5L12 16.4L9.2 15.5L9.0 13.7" fill="none" stroke="{c_main}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>'
        )
    if key == "git":
        return (
            f'<line x1="8" y1="6.5" x2="8" y2="17.5" stroke="{c_mid}" stroke-width="2" stroke-linecap="round"/>'
            f'<path d="M8 14.5C8 11.5 16 12.2 16 8.8" fill="none" stroke="{c_soft}" stroke-width="2" stroke-linecap="round"/>'
            f'<circle cx="8" cy="6" r="2.2" fill="{c_main}"/>'
            f'<circle cx="8" cy="18" r="2.2" fill="{c_main}"/>'
            f'<circle cx="16" cy="7.5" r="2.2" fill="{c_mid}"/>'
        )
    if key in ("vs code", "vscode"):
        return (
            f'<path d="M16.8 3.6L20.2 5.3V18.7L16.8 20.4L8.5 12L16.8 3.6Z" fill="none" stroke="{c_main}" stroke-width="1.8" stroke-linejoin="round"/>'
            f'<path d="M4.2 8.2L16.8 18.5M4.2 15.8L16.8 5.5M4.2 8.2V15.8" stroke="{c_mid}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>'
        )
    return (
        f'<rect x="3.5" y="4.5" width="17" height="15" rx="3" fill="none" stroke="{c_mid}" stroke-width="1.8"/>'
        f'<path d="M7.5 10L10.2 12.2L7.5 14.4M12 14.6H16.2" fill="none" stroke="{c_main}" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"/>'
    )


# ==============================================================================
# 8. BLOCK 1: HERO SVG (850 x 276)
#    Particle Implosion Avatar + 6s Laser Scan + Kinetic Slam + Sheen + Glitch
# ==============================================================================


def build_hero_svg(
    theme: dict[str, Any],
    avatar_matrix: list[list[int]],
    avatar_palette: list[str],
    used_real_avatar: bool,
) -> str:
    height = 276
    lv = theme["levels"]
    glow_neon = ' filter="url(#neonGlow)"' if theme["is_dark"] else ""
    glow_soft = ' filter="url(#softGlow)"' if theme["is_dark"] else ""
    panel_sh = ' filter="url(#iceShadow)"' if not theme["is_dark"] else ""

    # --- 12 Radial Scatter Keyframes for Particle Implosion (cleanly inside card) ---
    scatter_vectors = [
        (-20, -16), (0, -22), (20, -16),
        (24, -5), (20, 16), (9, 22),
        (-9, 22), (-20, 16), (-24, -5),
        (-16, -20), (16, -20), (0, 24),
    ]
    scatter_css = []
    for idx, (dx, dy) in enumerate(scatter_vectors):
        scatter_css.append(
            f".p{idx}{{animation-name:imp{idx}}}"
            f"@keyframes imp{idx}{{0%{{opacity:0;transform:translate({dx}px,{dy}px) scale(0.15)}}"
            f"75%{{opacity:1;transform:translate(0,0) scale(1.06)}}"
            f"100%{{opacity:1;transform:translate(0,0) scale(1)}}}}"
        )

    # Compact delay buckets (d0..d21) + true-color palette classes (k0..kN)
    delay_css = "".join(f".d{i}{{animation-delay:{i * 0.042:.2f}s}}" for i in range(22))
    palette_css = "".join(f".k{i}{{fill:{col}}}" for i, col in enumerate(avatar_palette))

    # --- Left: 40x40 True-Color Pixel Mosaic Avatar (4x4 cell + 1px gap => 199x199 centered in 222x222) ---
    av_ox, av_oy = 34, 39
    cell, pitch = 4, 5
    center_rc = (AVATAR_GRID - 1) / 2.0
    av_rects: list[str] = []

    for r in range(AVATAR_GRID):
        y = av_oy + r * pitch
        dr = r - center_rc
        for c in range(AVATAR_GRID):
            pal_idx = avatar_matrix[r][c]
            x = av_ox + c * pitch
            dc = c - center_rc
            dist = math.hypot(dr, dc)
            angle = math.atan2(dr, dc)
            sector = int(((angle + math.pi) / (2 * math.pi)) * 12) % 12
            d_bucket = min(17, int(round(dist * 0.62)))
            av_rects.append(
                f'<rect x="{x}" y="{y}" width="{cell}" height="{cell}" rx="1" class="a p{sector} d{d_bucket} k{pal_idx}"/>'
            )

    # --- Right: 5x7 Pixel Font THIEN DUC ---
    display_name = PROFILE["display_name"].upper()
    glyphs: list[list[str]] = []
    total_cols = 0
    for idx, ch in enumerate(display_name):
        g = PIXEL_FONT.get(ch, PIXEL_FONT[" "])
        glyphs.append(g)
        total_cols += len(g[0])
        if idx < len(display_name) - 1:
            total_cols += 1

    max_banner_w = 548
    pf_pitch = min(10, max(5, int((max_banner_w + 2) / max(1, total_cols))))
    pf_cell = max(4, pf_pitch - 2)
    pf_ox = 272
    pf_h = 7 * pf_pitch - 2
    # Vertically center the entire right block (pixel name + pill + tagline + location) inside height=276
    pf_oy = 53 + max(0, (68 - pf_h) // 2)
    row_colors = [lv[4], lv[4], lv[3], lv[3], lv[3], lv[2], lv[2]]

    name_rects: list[str] = []
    clip_rects: list[str] = []
    cursor_col = 0

    for g in glyphs:
        gw = len(g[0])
        for row_idx, row_str in enumerate(g):
            for col_idx, bit in enumerate(row_str):
                if bit == "1":
                    abs_col = cursor_col + col_idx
                    x = pf_ox + abs_col * pf_pitch
                    y = pf_oy + row_idx * pf_pitch
                    d_b = min(21, 5 + int((abs_col * 0.28) + (row_idx * 0.45)))
                    name_rects.append(
                        f'<rect x="{x}" y="{y}" width="{pf_cell}" height="{pf_cell}" rx="2" fill="{row_colors[row_idx]}" class="ks d{d_b}"/>'
                    )
                    clip_rects.append(f'<rect x="{x}" y="{y}" width="{pf_cell}" height="{pf_cell}" rx="2"/>')
        cursor_col += gw + 1

    name_w = total_cols * pf_pitch
    name_bot = pf_oy + pf_h
    meta_cy = max(153.0, name_bot + 32.0)
    tagline_y = meta_cy + 34.0
    loc_cy = tagline_y + 29.0

    username = PROFILE["username"]
    tagline = truncate_text(PROFILE["tagline"], 58)
    location = truncate_text(PROFILE["location"], 34)
    status = PROFILE.get("status", "open to build")
    loc_line = f"{location}  ·  $ {status}"
    cursor_x = min(818, int(292 + len(loc_line) * 6.95 + 8))

    extra_defs = f"""    <clipPath id="avClip">
      <rect x="26" y="31" width="214" height="214" rx="8"/>
    </clipPath>
    <clipPath id="nameClip">
      {"".join(clip_rects)}
    </clipPath>
    <linearGradient id="scanTail" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{theme["laser"]}" stop-opacity="0"/>
      <stop offset="85%" stop-color="{theme["laser"]}" stop-opacity="0.34"/>
      <stop offset="100%" stop-color="{theme["laser_core"]}" stop-opacity="0.95"/>
    </linearGradient>
    <linearGradient id="sheenGrad" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{theme["sheen_color"]}" stop-opacity="0"/>
      <stop offset="45%" stop-color="{theme["sheen_color"]}" stop-opacity="0.68"/>
      <stop offset="55%" stop-color="{theme["laser_core"]}" stop-opacity="0.82"/>
      <stop offset="100%" stop-color="{theme["sheen_color"]}" stop-opacity="0"/>
    </linearGradient>"""

    aura_blobs = (
        '<ellipse cx="135" cy="138" rx="155" ry="135" fill="url(#auraA)"/>'
        '<ellipse cx="555" cy="138" rx="260" ry="110" fill="url(#auraB)"/>'
    )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{SVG_WIDTH}" height="{height}" viewBox="0 0 {SVG_WIDTH} {height}" fill="none" role="img" aria-label="{escape(display_name)} Cyberpunk HUD Hero">
  <title>{escape(display_name)} — Sci-Fi HUD Profile</title>
{hud_common_defs(theme, height, extra_defs)}
  <style><![CDATA[
    {SVG_LOCK_CSS}
    .m{{font-family:{MONO_FONT}}}
    .ps{{font-size:12px;font-weight:700;fill:{theme["accent_bright"]}}}
    .pt{{font-size:11.5px;fill:{theme["text_muted"]}}}
    .hd{{font-size:12.5px;font-weight:700;fill:{theme["badge_text"]}}}
    .fn{{font-size:12.5px;fill:{theme["text_secondary"]}}}
    .tg{{font-size:13.5px;fill:{theme["text_primary"]}}}
    .lc{{font-size:12px;fill:{theme["text_secondary"]}}}

    .a{{opacity:0;transform-box:fill-box;transform-origin:center;animation-duration:0.62s;animation-timing-function:cubic-bezier(0.22,1,0.36,1);animation-fill-mode:both}}
    .ks{{opacity:0;transform-box:fill-box;transform-origin:center;animation:slam 0.56s cubic-bezier(0.22,1,0.36,1) both}}
    .scan-beam{{animation:laserScan 6s cubic-bezier(0.4,0,0.2,1) 1.3s infinite;opacity:0}}
    .sheen-bar{{transform-box:fill-box;transform-origin:center;animation:sheenSweep 4.6s ease-in-out 1.4s infinite both}}
    .fu{{opacity:0;animation:fadeUp 0.55s cubic-bezier(0.22,1,0.36,1) both}}

    {"".join(scatter_css)}
    {delay_css}
    {palette_css}

    @keyframes slam{{
      0%{{opacity:0;transform:translateY(-28px) scale(1.22)}}
      72%{{opacity:1;transform:translateY(2px) scale(0.96)}}
      100%{{opacity:1;transform:translateY(0) scale(1)}}
    }}
    @keyframes laserScan{{
      0%{{opacity:0;transform:translateY(-36px)}}
      5%{{opacity:1}}
      30%{{opacity:1;transform:translateY(222px)}}
      35%{{opacity:0;transform:translateY(236px)}}
      100%{{opacity:0;transform:translateY(236px)}}
    }}
    @keyframes sheenSweep{{
      0%{{transform:translateX(-140px) skewX(-24deg)}}
      38%{{transform:translateX({name_w + 180}px) skewX(-24deg)}}
      100%{{transform:translateX({name_w + 180}px) skewX(-24deg)}}
    }}
    @keyframes fadeUp{{0%{{opacity:0;transform:translateY(10px)}}100%{{opacity:1;transform:translateY(0)}}}}
  ]]></style>

{hud_card_shell(theme, height, aura_blobs)}

  <!-- Left: 40x40 True-Color Pixel Mosaic Avatar HUD Scanner Viewport -->
  <g{panel_sh}>
    <rect x="22" y="27" width="222" height="222" rx="10" fill="url(#glassGrad)" stroke="{theme["border"]}" stroke-width="1"/>
    <line x1="36" y1="27.5" x2="230" y2="27.5" stroke="url(#topEdge)" stroke-width="1"/>
  </g>
  <!-- Inner Reticle Corner Ticks -->
  <g stroke="{theme["accent"]}" stroke-width="1.2" opacity="0.65" fill="none">
    <path d="M27 38 V32 H33"/>
    <path d="M239 38 V32 H233"/>
    <path d="M27 238 V244 H33"/>
    <path d="M239 238 V244 H233"/>
  </g>
  <g id="avatar-particles">
    {"".join(av_rects)}
  </g>
  <!-- Looping Neon Laser Scanner Beam -->
  <g clip-path="url(#avClip)">
    <g class="scan-beam">
      <rect x="24" y="0" width="218" height="32" fill="url(#scanTail)"/>
      <line x1="24" y1="32" x2="242" y2="32" stroke="{theme["laser_core"]}" stroke-width="2"{glow_neon}/>
    </g>
  </g>

  <!-- 5x7 Kinetic Slam Pixel Font Name (vertically balanced with avatar) -->
  <g id="pixel-name"{glow_soft}>
    {"".join(name_rects)}
  </g>
  <!-- Continuous Holographic Sheen Clipped Strictly to Letter Pixels -->
  <g clip-path="url(#nameClip)">
    <rect x="{pf_ox}" y="{pf_oy - 10}" width="92" height="{pf_h + 24}" fill="url(#sheenGrad)" class="sheen-bar"/>
  </g>

  <!-- Handle Glass Pill + Full Name -->
  <g class="fu" style="animation-delay:0.88s">
    <rect x="272" y="{meta_cy - 12:.1f}" width="{len(username) * 8 + 26}" height="24" rx="6" fill="{theme["badge_bg"]}" stroke="{theme["badge_border"]}" stroke-width="1"/>
    <text x="284" y="{meta_cy:.1f}" dominant-baseline="central" class="m hd">@{escape(username)}</text>
    <text x="{272 + len(username) * 8 + 40}" y="{meta_cy:.1f}" dominant-baseline="central" class="m fn">·  {escape(PROFILE["full_name"])}</text>
  </g>

  <!-- Tagline -->
  <g class="fu" style="animation-delay:1.02s">
    <text x="272" y="{tagline_y:.1f}" dominant-baseline="central" class="m tg">{escape(tagline)}</text>
  </g>

  <!-- Location + Steady Neon Terminal Cursor -->
  <g class="fu" style="animation-delay:1.15s">
    <g transform="translate(272, {loc_cy - 7.5:.1f})">
      <path d="M6.5 1.2C3.9 1.2 1.8 3.3 1.8 5.9C1.8 9.4 6.5 14.3 6.5 14.3C6.5 14.3 11.2 9.4 11.2 5.9C11.2 3.3 9.1 1.2 6.5 1.2Z" fill="none" stroke="{theme["accent"]}" stroke-width="1.5"/>
      <circle cx="6.5" cy="5.8" r="1.7" fill="{theme["accent_bright"]}"{glow_soft}/>
    </g>
    <text x="292" y="{loc_cy:.1f}" dominant-baseline="central" class="m lc">{escape(location)}  ·  <tspan class="ps">$</tspan> {escape(status)}</text>
    <rect x="{cursor_x}" y="{loc_cy - 6.5:.1f}" width="8" height="13" rx="2" fill="{theme["accent_bright"]}" opacity="1"{glow_soft}/>
  </g>
</svg>
"""


# ==============================================================================
# 9. BLOCK 2: ABOUT SVG (850 x 272 — Circuit Conduit git log --graph)
# ==============================================================================


def build_about_svg(theme: dict[str, Any]) -> str:
    commits = PROFILE["about_commits"][:6]
    row_h = 32
    start_y = 68
    height = start_y + len(commits) * row_h + 14
    lv = theme["levels"]
    glow_neon = ' filter="url(#neonGlow)"' if theme["is_dark"] else ""
    glow_soft = ' filter="url(#softGlow)"' if theme["is_dark"] else ""

    node_colors = [lv[4], lv[3], lv[4], lv[3], lv[2], lv[4]]
    rail_top = start_y
    rail_bot = start_y + (len(commits) - 1) * row_h

    # Side branch path (commits 0 -> 1 -> 2 -> 3)
    side_path_d = ""
    if len(commits) >= 4:
        y0, y1, y2, y3 = start_y, start_y + row_h, start_y + 2 * row_h, start_y + 3 * row_h
        side_path_d = f"M38 {y0} C50 {y0 + 6}, 56 {y1 - 8}, 56 {y1} L56 {y2} C56 {y2 + 12}, 50 {y3 - 8}, 38 {y3}"

    rows_svg: list[str] = []
    for i, c in enumerate(commits):
        cy = start_y + i * row_h
        cx = 56 if i in (1, 2) else 38
        delay = round(0.10 + i * 0.11, 2)
        node_c = node_colors[i % len(node_colors)]
        tag = c["tag"]
        ref = c.get("ref", "")

        hash_x = 80
        tag_x = 146
        pill_w = (len(ref) * 6.8 + 18) if ref else 0
        avail_px = (SVG_WIDTH - 34 - pill_w) - tag_x
        max_msg_chars = max(18, int(avail_px / 7.5) - len(tag) - 1)
        msg = truncate_text(c["msg"], max_msg_chars)

        ref_svg = ""
        if ref:
            pill_x = SVG_WIDTH - 24 - pill_w
            ref_svg = (
                f'<rect x="{pill_x:.1f}" y="{cy - 10:.1f}" width="{pill_w:.1f}" height="20" rx="5" '
                f'fill="{theme["badge_bg"]}" stroke="{theme["badge_border"]}" stroke-width="1"/>'
                f'<text x="{pill_x + pill_w / 2:.1f}" y="{cy:.1f}" text-anchor="middle" dominant-baseline="central" class="m rb">{escape(ref)}</text>'
            )

        rows_svg.append(
            f"""  <g class="cr" style="animation-delay:{delay}s">
    <circle cx="{cx}" cy="{cy}" r="8.5" fill="{node_c}" opacity="0.18"/>
    <circle cx="{cx}" cy="{cy}" r="4.5" fill="{node_c}" stroke="{theme["bg_mid"]}" stroke-width="1.5"{glow_soft}/>
    <text x="{hash_x}" y="{cy:.1f}" dominant-baseline="central" class="m ch">{escape(c["hash"])}</text>
    <text x="{tag_x}" y="{cy:.1f}" dominant-baseline="central" class="m cm"><tspan class="cg">{escape(tag)}</tspan> {escape(msg)}</text>
    {ref_svg}
  </g>"""
        )

    aura = '<ellipse cx="140" cy="145" rx="180" ry="120" fill="url(#auraB)"/>'
    header = hud_header_bar(theme, "git log --graph")

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{SVG_WIDTH}" height="{height}" viewBox="0 0 {SVG_WIDTH} {height}" fill="none" role="img" aria-label="About — Circuit git log graph">
  <title>About — Circuit git log --graph</title>
{hud_common_defs(theme, height)}
  <style><![CDATA[
    {SVG_LOCK_CSS}
    .m{{font-family:{MONO_FONT}}}
    .cp{{font-size:12.5px;font-weight:700;fill:{theme["accent_bright"]}}}
    .ct{{font-size:12.5px;fill:{theme["text_primary"]}}}
    .hm{{font-size:10.5px;font-weight:700;letter-spacing:0.8px;fill:{theme["text_muted"]}}}
    .ch{{font-size:12px;font-weight:700;fill:{theme["hash_color"]}}}
    .cg{{font-size:12px;font-weight:700;fill:{theme["tag_color"]}}}
    .cm{{font-size:12.5px;fill:{theme["text_primary"]}}}
    .rb{{font-size:10.5px;font-weight:700;fill:{theme["badge_text"]}}}

    .cr{{opacity:0;animation:slideR 0.48s cubic-bezier(0.22,1,0.36,1) both}}
    .pulse-main{{stroke-dasharray:32 210;animation:flowMain 2.6s linear infinite}}
    .pulse-side{{stroke-dasharray:24 190;animation:flowSide 2.6s linear 0.65s infinite}}

    @keyframes slideR{{0%{{opacity:0;transform:translateX(-22px)}}100%{{opacity:1;transform:translateX(0)}}}}
    @keyframes flowMain{{0%{{stroke-dashoffset:32}}100%{{stroke-dashoffset:-210}}}}
    @keyframes flowSide{{0%{{stroke-dashoffset:24}}100%{{stroke-dashoffset:-190}}}}
  ]]></style>

{hud_card_shell(theme, height, aura)}
  {header}

  <!-- Base Circuit Rails -->
  <line x1="38" y1="{rail_top}" x2="38" y2="{rail_bot}" stroke="{lv[1]}" stroke-width="2.5" stroke-linecap="round"/>
  {f'<path d="{side_path_d}" fill="none" stroke="{lv[1]}" stroke-width="2" opacity="0.85"/>' if side_path_d else ''}

  <!-- Flowing Neon Energy Pulses -->
  <line x1="38" y1="{rail_top}" x2="38" y2="{rail_bot}" stroke="{theme["laser"]}" stroke-width="2.5" stroke-linecap="round" class="pulse-main"{glow_neon}/>
  {f'<path d="{side_path_d}" fill="none" stroke="{theme["accent"]}" stroke-width="2" stroke-linecap="round" class="pulse-side"{glow_soft}/>' if side_path_d else ''}

  <!-- Commit Rows -->
{chr(10).join(rows_svg)}
</svg>
"""


# ==============================================================================
# 10. BLOCK 3: STACK SVG (850 x 232 — Cyberpunk Glass Tech Armory)
# ==============================================================================


def build_stack_svg(theme: dict[str, Any]) -> str:
    items = PROFILE["stack"]
    cols = 4
    rows = math.ceil(len(items) / cols)
    pad_x = 24
    gap_x = 14
    gap_y = 14
    tile_w = (SVG_WIDTH - 2 * pad_x - (cols - 1) * gap_x) / cols  # 190.0
    tile_h = 70
    start_y = 54
    height = start_y + rows * tile_h + (rows - 1) * gap_y + 22
    lv = theme["levels"]
    glow_soft = ' filter="url(#softGlow)"' if theme["is_dark"] else ""
    panel_sh = ' filter="url(#iceShadow)"' if not theme["is_dark"] else ""

    tiles_svg: list[str] = []
    for idx, item in enumerate(items):
        r = idx // cols
        c = idx % cols
        tx = pad_x + c * (tile_w + gap_x)
        ty = start_y + r * (tile_h + gap_y)
        delay = round(0.08 + c * 0.08 + r * 0.14, 2)
        float_cls = f"fl{(idx % 4)}"
        icon_svg = get_stack_icon_svg(item["name"], theme)

        lvl_score = max(1, min(4, int(item.get("level", 3))))
        sq_parts = []
        for s in range(4):
            sq_x = tx + tile_w - 38 + s * 7.5
            sq_y = ty + tile_h - 14
            sq_fill = lv[s + 1] if s < lvl_score else lv[0]
            sq_parts.append(f'<rect x="{sq_x:.1f}" y="{sq_y:.1f}" width="5.5" height="5.5" rx="1.4" fill="{sq_fill}"/>')

        name_txt = truncate_text(item["name"], 13)
        sub_txt = truncate_text(item.get("sub", ""), 16)

        # Separate entrance wrapper (.te) from infinite ambient float (.flX) so transforms never conflict!
        tiles_svg.append(
            f"""  <g class="te" style="animation-delay:{delay}s">
    <g class="{float_cls}"{panel_sh}>
      <rect x="{tx:.1f}" y="{ty:.1f}" width="{tile_w:.1f}" height="{tile_h}" rx="10" fill="url(#glassGrad)" stroke="{theme["border"]}" stroke-width="1"/>
      <line x1="{tx + 12:.1f}" y1="{ty + 0.8:.1f}" x2="{tx + tile_w - 12:.1f}" y2="{ty + 0.8:.1f}" stroke="url(#topEdge)" stroke-width="1.2"/>
      <rect x="{tx + 12:.1f}" y="{ty + 15:.1f}" width="40" height="40" rx="8" fill="{lv[0]}" stroke="{theme["border"]}" stroke-width="0.9"/>
      <g transform="translate({tx + 20:.1f}, {ty + 23:.1f})"{glow_soft}>{icon_svg}</g>
      <text x="{tx + 62:.1f}" y="{ty + 31:.1f}" class="m tn">{escape(name_txt)}</text>
      <text x="{tx + 62:.1f}" y="{ty + 47:.1f}" class="m ts">{escape(sub_txt)}</text>
      {"".join(sq_parts)}
    </g>
  </g>"""
        )

    aura = '<ellipse cx="425" cy="128" rx="340" ry="95" fill="url(#auraB)"/>'
    header = hud_header_bar(theme, "ls ~/stack")

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{SVG_WIDTH}" height="{height}" viewBox="0 0 {SVG_WIDTH} {height}" fill="none" role="img" aria-label="Tech Stack Armory">
  <title>Stack — Cyberpunk Tech Armory</title>
{hud_common_defs(theme, height)}
  <style><![CDATA[
    {SVG_LOCK_CSS}
    .m{{font-family:{MONO_FONT}}}
    .cp{{font-size:12.5px;font-weight:700;fill:{theme["accent_bright"]}}}
    .ct{{font-size:12.5px;fill:{theme["text_primary"]}}}
    .hm{{font-size:10.5px;font-weight:700;letter-spacing:0.8px;fill:{theme["text_muted"]}}}
    .tn{{font-size:13px;font-weight:700;fill:{theme["text_primary"]}}}
    .ts{{font-size:10px;fill:{theme["text_muted"]}}}

    .te{{opacity:0;transform-box:fill-box;transform-origin:center;animation:armoryIn 0.56s cubic-bezier(0.22,1,0.36,1) both}}
    .fl0{{animation:hoverFloat 4.4s ease-in-out 0.9s infinite}}
    .fl1{{animation:hoverFloat 4.4s ease-in-out 1.8s infinite}}
    .fl2{{animation:hoverFloat 4.4s ease-in-out 2.7s infinite}}
    .fl3{{animation:hoverFloat 4.4s ease-in-out 3.6s infinite}}

    @keyframes armoryIn{{
      0%{{opacity:0;transform:translateY(18px) scale(0.92)}}
      100%{{opacity:1;transform:translateY(0) scale(1)}}
    }}
    @keyframes hoverFloat{{
      0%,100%{{transform:translateY(0)}}
      50%{{transform:translateY(-2.6px)}}
    }}
  ]]></style>

{hud_card_shell(theme, height, aura)}
  {header}

{chr(10).join(tiles_svg)}
</svg>
"""


# ==============================================================================
# 11. BLOCK 4: STATS SVG (850 x 284 — Reactor Bars + Pop-in 10x10 Matrix Waffle)
# ==============================================================================


def metric_to_blocks(label: str, val: int) -> int:
    if val <= 0:
        return 0
    benchmarks = {"Commits": 500, "PRs": 40, "Issues": 30, "Stars": 50, "Repos": 20}
    ratio = math.log1p(val) / math.log1p(benchmarks.get(label, 50))
    return max(1, min(10, int(round(ratio * 10))))


def build_stats_svg(theme: dict[str, Any], data: dict[str, Any]) -> str:
    height = 284
    lv = theme["levels"]
    waffle_colors = theme["waffle"]
    glow_neon = ' filter="url(#neonGlow)"' if theme["is_dark"] else ""
    glow_soft = ' filter="url(#softGlow)"' if theme["is_dark"] else ""
    panel_sh = ' filter="url(#iceShadow)"' if not theme["is_dark"] else ""

    # Compact delay buckets for waffle diagonal pop-in (w0..w18) and bar charge (b0..b18)
    w_delays = "".join(f".w{i}{{animation-delay:{0.12 + i * 0.045:.2f}s}}" for i in range(19))
    b_delays = "".join(f".b{i}{{animation-delay:{0.08 + i * 0.045:.2f}s}}" for i in range(20))

    # --- Left Column: Reactor-Charging Stacked Square Bars ---
    metrics = [
        ("Commits", data["stats"]["Commits"]),
        ("PRs", data["stats"]["PRs"]),
        ("Issues", data["stats"]["Issues"]),
        ("Stars", data["stats"]["Stars"]),
        ("Repos", data["stats"]["Repos"]),
    ]
    col_centers = [68, 150, 232, 314, 396]
    bar_bottom_y = 200
    row_pitch = 10.8
    sq_w, sq_h, sq_gap = 10, 8, 3

    bars_svg: list[str] = []
    for c_idx, (label, val) in enumerate(metrics):
        cx = col_centers[c_idx]
        filled = metric_to_blocks(label, val)
        x_l = cx - (sq_w + sq_gap / 2)
        x_r = cx + (sq_gap / 2)

        bars_svg.append(
            f'  <text x="{cx}" y="84" text-anchor="middle" class="m sv"{glow_soft}>{escape(format_number(val))}</text>'
        )
        for row in range(10):
            ry = bar_bottom_y - row * row_pitch
            # Base dim track
            bars_svg.append(
                f'  <rect x="{x_l:.1f}" y="{ry:.1f}" width="{sq_w}" height="{sq_h}" rx="2" fill="{lv[0]}"/>'
                f'<rect x="{x_r:.1f}" y="{ry:.1f}" width="{sq_w}" height="{sq_h}" rx="2" fill="{lv[0]}"/>'
            )
            if row < filled:
                is_tip = (row == filled - 1)
                lvl_idx = 1 + min(3, int((row / 9.0) * 3.5))
                fill_col = theme["spark"] if is_tip else lv[lvl_idx]
                b_idx = min(19, c_idx * 2 + row)
                if is_tip:
                    # Top spark block: crisp entrance + steady neon bloom (no flashing)
                    bars_svg.append(
                        f'  <g class="bs b{b_idx}"{glow_neon}>'
                        f'<rect x="{x_l:.1f}" y="{ry:.1f}" width="{sq_w}" height="{sq_h}" rx="2" fill="{fill_col}"/>'
                        f'<rect x="{x_r:.1f}" y="{ry:.1f}" width="{sq_w}" height="{sq_h}" rx="2" fill="{fill_col}"/>'
                        f'</g>'
                    )
                else:
                    bars_svg.append(
                        f'  <rect x="{x_l:.1f}" y="{ry:.1f}" width="{sq_w}" height="{sq_h}" rx="2" fill="{fill_col}" class="bs b{b_idx}"/>'
                        f'<rect x="{x_r:.1f}" y="{ry:.1f}" width="{sq_w}" height="{sq_h}" rx="2" fill="{fill_col}" class="bs b{b_idx}"/>'
                    )
        bars_svg.append(f'  <text x="{cx}" y="230" text-anchor="middle" class="m sl">{escape(label)}</text>')

    # --- Right Column: 10x10 Diagonal Pop-in Matrix Waffle Chart ---
    languages: list[tuple[str, int]] = data["languages"]
    cell_colors: list[str] = []
    for idx, (_, pct) in enumerate(languages):
        cell_colors.extend([waffle_colors[idx % len(waffle_colors)]] * pct)
    cell_colors = (cell_colors + [lv[0]] * 100)[:100]

    w_cell, w_pitch = 10, 12.5
    w_ox, w_oy = 588, 78
    waffle_rects: list[str] = []
    for i in range(100):
        r, c = divmod(i, 10)
        wx = w_ox + c * w_pitch
        wy = w_oy + r * w_pitch
        waffle_rects.append(
            f'<rect x="{wx:.1f}" y="{wy:.1f}" width="{w_cell}" height="{w_cell}" rx="2" fill="{cell_colors[i]}" class="ws w{r + c}"/>'
        )

    # Legend below waffle chart
    legend_svg: list[str] = []
    col_xs = [480, 598, 716]
    for idx, (lang_name, pct) in enumerate(languages[:5]):
        row, col = divmod(idx, 3)
        lx = col_xs[col]
        ly = 228 + row * 22
        color = waffle_colors[idx % len(waffle_colors)]
        short_lang = truncate_text(lang_name, 10)
        legend_svg.append(
            f'  <g class="lg" style="animation-delay:{0.65 + idx * 0.08:.2f}s">'
            f'<rect x="{lx}" y="{ly - 8.5}" width="9" height="9" rx="2" fill="{color}"/>'
            f'<text x="{lx + 14}" y="{ly}" class="m ln">{escape(short_lang)} '
            f'<tspan class="lp">{pct}%</tspan></text></g>'
        )

    aura = (
        '<ellipse cx="230" cy="155" rx="190" ry="110" fill="url(#auraB)"/>'
        '<ellipse cx="650" cy="145" rx="150" ry="110" fill="url(#auraA)"/>'
    )
    header = hud_header_bar(theme, "gh stats")

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{SVG_WIDTH}" height="{height}" viewBox="0 0 {SVG_WIDTH} {height}" fill="none" role="img" aria-label="GitHub Stats and Top Languages">
  <title>Stats — Reactor Telemetry &amp; 10x10 Matrix Waffle</title>
{hud_common_defs(theme, height)}
  <style><![CDATA[
    {SVG_LOCK_CSS}
    .m{{font-family:{MONO_FONT}}}
    .cp{{font-size:12.5px;font-weight:700;fill:{theme["accent_bright"]}}}
    .ct{{font-size:12.5px;fill:{theme["text_primary"]}}}
    .hm{{font-size:10.5px;font-weight:700;letter-spacing:0.8px;fill:{theme["text_muted"]}}}
    .st{{font-size:10.5px;font-weight:700;letter-spacing:1.2px;fill:{theme["text_muted"]}}}
    .ss{{font-size:10px;fill:{theme["text_muted"]}}}
    .sv{{font-size:13.5px;font-weight:700;fill:{theme["accent_bright"]}}}
    .sl{{font-size:11px;fill:{theme["text_secondary"]}}}
    .ln{{font-size:10.5px;fill:{theme["text_secondary"]}}}
    .lp{{font-weight:700;fill:{theme["text_primary"]}}}

    .bs{{opacity:0;transform-box:fill-box;transform-origin:center;animation:chargeUp 0.36s cubic-bezier(0.22,1,0.36,1) both}}
    .ws{{opacity:0;transform-box:fill-box;transform-origin:center;animation:wafflePop 0.44s cubic-bezier(0.22,1,0.36,1) both}}
    .lg{{opacity:0;animation:fadeIn 0.42s ease-out both}}

    {b_delays}
    {w_delays}

    @keyframes chargeUp{{
      0%{{opacity:0;transform:translateY(6px) scale(0.7)}}
      100%{{opacity:1;transform:translateY(0) scale(1)}}
    }}
    @keyframes wafflePop{{
      0%{{opacity:0;transform:scale(0.15)}}
      72%{{opacity:1;transform:scale(1.12)}}
      100%{{opacity:1;transform:scale(1)}}
    }}
    @keyframes fadeIn{{from{{opacity:0}}to{{opacity:1}}}}
  ]]></style>

{hud_card_shell(theme, height, aura)}
  {header}

  <!-- Left Section: Reactor Telemetry (shared sub_cy = 58.0) -->
  <rect x="26" y="54.5" width="7" height="7" rx="1.8" fill="{theme["accent"]}"{glow_soft}/>
  <text x="39" y="58.0" dominant-baseline="central" class="m st">REACTOR TELEMETRY</text>
{chr(10).join(bars_svg)}
  <text x="232" y="256" text-anchor="middle" class="m ss">10-tier charge bars · peak spark active</text>

  <!-- Vertical HUD Divider -->
  <line x1="456" y1="54" x2="456" y2="264" stroke="{theme["divider"]}" stroke-width="1"/>

  <!-- Right Section: 10x10 Matrix Waffle (shared sub_cy = 58.0) -->
  <rect x="478" y="54.5" width="7" height="7" rx="1.8" fill="{theme["accent_bright"]}"{glow_soft}/>
  <text x="491" y="58.0" dominant-baseline="central" class="m st">LANGUAGE MATRIX</text>
  <text x="826" y="58.0" text-anchor="end" dominant-baseline="central" class="m ss">10×10 waffle (100 sq)</text>

  <g{panel_sh}>
    <rect x="{w_ox - 8}" y="{w_oy - 8}" width="138.5" height="138.5" rx="9" fill="url(#glassGrad)" stroke="{theme["border"]}" stroke-width="1"/>
    <line x1="{w_ox + 2}" y1="{w_oy - 7.4}" x2="{w_ox + 120}" y2="{w_oy - 7.4}" stroke="url(#topEdge)" stroke-width="1"/>
  </g>
  <g id="waffle-grid">
    {"".join(waffle_rects)}
  </g>

  <!-- Language Legend Below Waffle -->
{chr(10).join(legend_svg)}
</svg>
"""


# ==============================================================================
# 12. BLOCK 5: STREAK SVG (850 x 228 — Aurora Wave Heatmap + Streak Arc HUD)
# ==============================================================================


def build_streak_svg(theme: dict[str, Any], data: dict[str, Any]) -> str:
    height = 228
    lv = theme["levels"]
    glow_neon = ' filter="url(#neonGlow)"' if theme["is_dark"] else ""
    glow_soft = ' filter="url(#softGlow)"' if theme["is_dark"] else ""
    panel_sh = ' filter="url(#iceShadow)"' if not theme["is_dark"] else ""

    weeks: list[list[dict[str, Any]]] = data["weeks"][-52:]
    while len(weeks) < 52:
        weeks.insert(0, [{"date": "", "count": 0, "level": 0} for _ in range(7)])

    hm_ox, hm_oy = 48.0, 82.0
    cell, pitch = 8.4, 10.8

    # Compact 16-phase aurora wave classes (replaces 200+ inline styles!)
    aurora_css = "".join(f".a{i}{{animation-delay:{i * 0.25:.2f}s}}" for i in range(16))

    # Clean minimalist header bar (zero right-side badges); place scale legend cleanly in heatmap footer
    header = hud_header_bar(theme, "gh streak")

    foot_cy = 195.0
    legend_x = 326
    legend_squares = "".join(
        f'<rect x="{legend_x + i * 10.5:.1f}" y="{foot_cy - 4.0:.1f}" width="8" height="8" rx="1.8" fill="{lv[i]}"'
        + (f' stroke="{theme["border"]}" stroke-width="0.7"' if i == 0 else "")
        + "/>"
        for i in range(5)
    )
    footer_legend = (
        f'<text x="{legend_x - 6}" y="{foot_cy:.1f}" text-anchor="end" dominant-baseline="central" class="m hf">Less</text>'
        f'{legend_squares}'
        f'<text x="{legend_x + 56}" y="{foot_cy:.1f}" dominant-baseline="central" class="m hf">More</text>'
    )

    # Month labels (skip tiny partial first month so all 12 labels sit cleanly)
    month_names = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    month_labels: list[str] = []
    last_month = None
    last_col_drawn = -4
    for w_idx, week in enumerate(weeks):
        first_date = next((d["date"] for d in week if d.get("date")), "")
        if first_date and len(first_date) >= 7:
            m_num = int(first_date[5:7])
            if m_num != last_month:
                if w_idx == 0:
                    next_dates = [
                        next((d["date"] for d in weeks[k] if d.get("date")), "")
                        for k in (1, 2)
                        if k < len(weeks)
                    ]
                    if any(nd and int(nd[5:7]) != m_num for nd in next_dates):
                        last_month = m_num
                        continue
                if w_idx - last_col_drawn >= 3:
                    mx = hm_ox + w_idx * pitch
                    month_labels.append(f'  <text x="{mx:.1f}" y="70" class="m hl">{month_names[m_num - 1]}</text>')
                    last_col_drawn = w_idx
                last_month = m_num

    # Heatmap cells: inactive | aurora active (lv 1..3) | glowing aurora peak (lv 4)
    cells_base: list[str] = []
    cells_peak: list[str] = []
    for w_idx, week in enumerate(weeks):
        phase = int((w_idx / 52.0) * 16) % 16
        for d_idx in range(7):
            day = week[d_idx] if d_idx < len(week) else {"level": 0}
            lvl = max(0, min(4, int(day.get("level", 0))))
            cx = hm_ox + w_idx * pitch
            cy = hm_oy + d_idx * pitch
            if lvl == 0:
                cells_base.append(f'<rect x="{cx:.1f}" y="{cy:.1f}" width="{cell}" height="{cell}" rx="2" fill="{lv[0]}"/>')
            elif lvl == 4:
                cells_peak.append(
                    f'<rect x="{cx:.1f}" y="{cy:.1f}" width="{cell}" height="{cell}" rx="2" fill="{lv[4]}" class="aw a{phase}"/>'
                )
            else:
                cells_base.append(
                    f'<rect x="{cx:.1f}" y="{cy:.1f}" width="{cell}" height="{cell}" rx="2" fill="{lv[lvl]}" class="aw a{phase}"/>'
                )

    weekday_svg = (
        f'  <text x="20" y="{hm_oy + 1 * pitch + 7:.1f}" class="m hl">Mon</text>\n'
        f'  <text x="20" y="{hm_oy + 3 * pitch + 7:.1f}" class="m hl">Wed</text>\n'
        f'  <text x="20" y="{hm_oy + 5 * pitch + 7:.1f}" class="m hl">Fri</text>'
    )
    date_span = f"{data.get('date_start', '')} → {data.get('date_end', '')}" if data.get("date_start") else "Last 52 weeks"
    active_days = data.get("active_days", 0)

    # --- Right Telemetry HUD: Animated Current Streak Arc Gauge + Dual Mini Cards ---
    cur_s = int(data["current_streak"])
    long_s = int(data["longest_streak"])
    tot_c = int(data["total_contributions"])

    # Arc progress ratio: current streak vs max(longest, 14), clamped to [0.12, 0.94] if active
    ring_r = 25.0
    ring_circ = round(2 * math.pi * ring_r, 2)  # 157.08
    progress = 0.0 if cur_s == 0 else min(0.95, max(0.18, cur_s / max(long_s, 14)))
    ring_target = round(ring_circ * (1.0 - progress), 2)

    aura = (
        '<ellipse cx="320" cy="128" rx="280" ry="85" fill="url(#auraB)"/>'
        '<ellipse cx="732" cy="100" rx="115" ry="95" fill="url(#auraA)"/>'
    )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{SVG_WIDTH}" height="{height}" viewBox="0 0 {SVG_WIDTH} {height}" fill="none" role="img" aria-label="Aurora Contribution Heatmap and Streak HUD">
  <title>Contribution Aurora &amp; Telemetry Streak HUD</title>
{hud_common_defs(theme, height)}
  <style><![CDATA[
    {SVG_LOCK_CSS}
    .m{{font-family:{MONO_FONT}}}
    .cp{{font-size:12.5px;font-weight:700;fill:{theme["accent_bright"]}}}
    .ct{{font-size:12.5px;fill:{theme["text_primary"]}}}
    .hm{{font-size:10.5px;fill:{theme["text_muted"]}}}
    .hl{{font-size:9.5px;fill:{theme["text_muted"]}}}
    .hf{{font-size:10px;fill:{theme["text_muted"]}}}
    .tl{{font-size:9px;font-weight:700;letter-spacing:0.9px;fill:{theme["text_muted"]}}}
    .tv{{font-size:16px;font-weight:700;fill:{theme["accent_bright"]}}}
    .tu{{font-size:9.5px;fill:{theme["text_secondary"]}}}
    .gv{{font-size:18px;font-weight:700;fill:{theme["accent_bright"]}}}

    .aw{{animation:auroraWave 5.4s ease-in-out infinite}}
    .tc{{opacity:0;animation:cardSlide 0.52s cubic-bezier(0.22,1,0.36,1) both}}
    .arc-fill{{stroke-dasharray:{ring_circ};stroke-dashoffset:{ring_circ};animation:arcCharge 1.25s cubic-bezier(0.22,1,0.36,1) 0.32s both}}

    {aurora_css}

    @keyframes auroraWave{{
      0%,64%,100%{{opacity:1}}
      32%{{opacity:0.65}}
    }}
    @keyframes cardSlide{{0%{{opacity:0;transform:translateX(14px)}}100%{{opacity:1;transform:translateX(0)}}}}
    @keyframes arcCharge{{from{{stroke-dashoffset:{ring_circ}}}to{{stroke-dashoffset:{ring_target}}}}}
  ]]></style>

{hud_card_shell(theme, height, aura)}
  {header}

  <!-- Month & Weekday Labels -->
{chr(10).join(month_labels)}
{weekday_svg}

  <!-- 52x7 Contribution Aurora Matrix -->
  <g id="heatmap-base">{"".join(cells_base)}</g>
  <g id="heatmap-peak"{glow_soft}>{"".join(cells_peak)}</g>

  <!-- Heatmap Footer (Date Range | Less..More Scale | Active Days) -->
  <text x="48" y="{foot_cy:.1f}" dominant-baseline="central" class="m hf">{escape(date_span)}</text>
  {footer_legend}
  <text x="607" y="{foot_cy:.1f}" text-anchor="end" dominant-baseline="central" class="m hf">{active_days} active days</text>

  <!-- Vertical HUD Divider -->
  <line x1="624" y1="54" x2="624" y2="208" stroke="{theme["divider"]}" stroke-width="1"/>

  <!-- Right Telemetry HUD: Current Streak Ring Card -->
  <g class="tc" style="animation-delay:0.15s"{panel_sh}>
    <rect x="638" y="54" width="190" height="86" rx="10" fill="url(#glassGrad)" stroke="{theme["border"]}" stroke-width="1"/>
    <line x1="650" y1="54.8" x2="816" y2="54.8" stroke="url(#topEdge)" stroke-width="1.2"/>
    <!-- Animated Progress Arc -->
    <g transform="translate(680, 97)">
      <circle cx="0" cy="0" r="{ring_r}" fill="none" stroke="{lv[0]}" stroke-width="5"/>
      <circle cx="0" cy="0" r="{ring_r}" fill="none" stroke="{theme["laser"]}" stroke-width="5" stroke-linecap="round" transform="rotate(-90)" class="arc-fill"{glow_neon}/>
      <text x="0" y="6" text-anchor="middle" class="m gv">{cur_s}</text>
    </g>
    <text x="720" y="79" dominant-baseline="central" class="m tl">CURRENT</text>
    <text x="720" y="99" class="m tl" style="fill:{theme["text_primary"]};font-size:11px">STREAK</text>
    <text x="720" y="116" class="m tu">{cur_s} days active</text>
  </g>

  <!-- Right Telemetry HUD: Dual Bottom Mini-Cards (Total & Longest) -->
  <g class="tc" style="animation-delay:0.32s"{panel_sh}>
    <rect x="638" y="148" width="91" height="58" rx="9" fill="url(#glassGrad)" stroke="{theme["border"]}" stroke-width="1"/>
    <line x1="646" y1="148.8" x2="721" y2="148.8" stroke="url(#topEdge)" stroke-width="1"/>
    <text x="649" y="165" class="m tl">TOTAL</text>
    <text x="649" y="186" class="m tv">{escape(format_number(tot_c))}</text>
    <text x="649" y="199" class="m tu">contribs</text>
  </g>
  <g class="tc" style="animation-delay:0.44s"{panel_sh}>
    <rect x="737" y="148" width="91" height="58" rx="9" fill="url(#glassGrad)" stroke="{theme["border"]}" stroke-width="1"/>
    <line x1="745" y1="148.8" x2="820" y2="148.8" stroke="url(#topEdge)" stroke-width="1"/>
    <text x="748" y="165" class="m tl">LONGEST</text>
    <text x="748" y="186" class="m tv">{long_s}d</text>
    <text x="748" y="199" class="m tu">record</text>
  </g>
</svg>
"""


# ==============================================================================
# 13. BLOCK 6: PROJECTS SVG (850 x 334 — Asymmetric 3-Card Bento Spotlight Grid)
# ==============================================================================


def build_projects_svg(theme: dict[str, Any], data: dict[str, Any]) -> str:
    height = 334
    lv = theme["levels"]
    glow_neon = ' filter="url(#neonGlow)"' if theme["is_dark"] else ""
    glow_soft = ' filter="url(#softGlow)"' if theme["is_dark"] else ""
    panel_sh = ' filter="url(#iceShadow)"' if not theme["is_dark"] else ""

    safe_fallbacks = [p for p in PROFILE["fallback_projects"] if not is_excluded_repo(p["name"])]
    projects = [p for p in data["projects"] if not is_excluded_repo(p.get("name"))][:3]
    for fb in safe_fallbacks:
        if len(projects) >= 3:
            break
        if fb["name"].lower() not in {p["name"].lower() for p in projects}:
            projects.append(fb)

    # --- Top Bento Card: Full-Width Featured Spotlight (802 x 106 at x=24, y=54) ---
    feat = projects[0]
    fx, fy, fw, fh = 24.0, 54.0, 802.0, 106.0
    f_name = truncate_text(feat["name"], 28)
    f_desc = wrap_two_lines(feat.get("description") or "Featured open-source project.", width=82)
    f_tag = truncate_text(feat.get("tag") or "Code", 20)
    f_stars = format_number(int(feat.get("stars", 0)))
    f_tag_w = len(f_tag) * 6.6 + 24

    f_desc_svg = f'<text x="{fx + 28:.1f}" y="{fy + 54:.1f}" class="m pd">{escape(f_desc[0])}</text>'
    if len(f_desc) > 1:
        f_desc_svg += f'\n    <text x="{fx + 28:.1f}" y="{fy + 69:.1f}" class="m pd">{escape(f_desc[1])}</text>'

    # Mini 6x3 Telemetry Matrix on the right side of the Featured Bento Card
    feat_matrix = []
    pattern_levels = [
        [1, 2, 3, 4, 3, 2],
        [2, 4, 3, 2, 4, 3],
        [1, 3, 4, 3, 2, 4],
    ]
    for mr in range(3):
        for mc in range(6):
            mx = fx + fw - 84 + mc * 11
            my = fy + 46 + mr * 11
            ml = pattern_levels[mr][mc]
            feat_matrix.append(f'<rect x="{mx:.1f}" y="{my:.1f}" width="7.5" height="7.5" rx="1.8" fill="{lv[ml]}"/>')

    f_star_tx = fx + fw - 18
    f_star_ix = f_star_tx - len(f_stars) * 7.2 - 16

    featured_card_svg = f"""  <g class="bc" style="animation-delay:0.10s"{panel_sh}>
    <rect x="{fx:.1f}" y="{fy:.1f}" width="{fw:.1f}" height="{fh:.1f}" rx="11" fill="url(#glassGrad)" stroke="{theme["border_bright"]}" stroke-width="1"/>
    <!-- Animated Top Laser Edge -->
    <line x1="{fx + 14:.1f}" y1="{fy + 0.8:.1f}" x2="{fx + fw - 14:.1f}" y2="{fy + 0.8:.1f}" stroke="{theme["laser"]}" stroke-width="1.8" stroke-linecap="round" class="laser-wide"{glow_neon}/>
    <rect x="{fx + 12:.1f}" y="{fy + 15:.1f}" width="4.5" height="{fh - 30:.1f}" rx="2.2" fill="{theme["accent_bright"]}"{glow_soft}/>
    <!-- Featured Pill + Repo Name (shared row center fy + 24) -->
    <rect x="{fx + 28:.1f}" y="{fy + 14:.1f}" width="112" height="20" rx="5" fill="{theme["badge_bg"]}" stroke="{theme["badge_border"]}" stroke-width="0.9"/>
    <text x="{fx + 84:.1f}" y="{fy + 24:.1f}" text-anchor="middle" dominant-baseline="central" class="m fb">★ FEATURED // 01</text>
    <text x="{fx + 150:.1f}" y="{fy + 24:.1f}" dominant-baseline="central" class="m fn-big">{escape(f_name)}</text>
    <!-- Star Counter -->
    <g transform="translate({f_star_ix:.1f}, {fy + 18:.1f})">
      <polygon points="6,0.8 7.6,4.2 11.3,4.7 8.6,7.3 9.3,11 6,9.2 2.7,11 3.4,7.3 0.7,4.7 4.4,4.2" fill="{theme["accent_bright"]}"{glow_soft}/>
    </g>
    <text x="{f_star_tx:.1f}" y="{fy + 24:.1f}" text-anchor="end" dominant-baseline="central" class="m ps-cnt">{escape(f_stars)}</text>
    {f_desc_svg}
    <!-- Glowing Tech Tag Pill (shared center fy + fh - 17) -->
    <rect x="{fx + 28:.1f}" y="{fy + fh - 26:.1f}" width="{f_tag_w:.1f}" height="18" rx="5" fill="{theme["badge_bg"]}" stroke="{theme["badge_border"]}" stroke-width="0.9"/>
    <rect x="{fx + 35:.1f}" y="{fy + fh - 20:.1f}" width="6" height="6" rx="1.5" fill="{theme["accent_bright"]}"{glow_soft}/>
    <text x="{fx + 46:.1f}" y="{fy + fh - 17:.1f}" dominant-baseline="central" class="m pt-lbl">{escape(f_tag)}</text>
    <text x="{fx + 28 + f_tag_w + 14:.1f}" y="{fy + fh - 17:.1f}" dominant-baseline="central" class="m fm-meta">github.com/{escape(PROFILE["username"])}/{escape(f_name)}</text>
    <!-- Mini HUD Matrix -->
    <g opacity="0.9">{"".join(feat_matrix)}</g>
  </g>"""

    # --- Bottom Bento Row: 2 Balanced Cards (393 x 102 at y=174) ---
    sub_cards: list[str] = []
    sub_w, sub_h, sub_y, sub_gap = 393.0, 102.0, 174.0, 16.0
    accent_cols = [lv[3], lv[4]]

    for idx, proj in enumerate(projects[1:3]):
        cx = 24.0 + idx * (sub_w + sub_gap)
        delay = round(0.24 + idx * 0.14, 2)
        laser_cls = "laser-sub-a" if idx == 0 else "laser-sub-b"
        col = accent_cols[idx % 2]

        name = truncate_text(proj["name"], 24)
        desc_lines = wrap_two_lines(proj.get("description") or "Open-source project on GitHub.", width=49)
        tag = truncate_text(proj.get("tag") or "Code", 18)
        stars_str = format_number(int(proj.get("stars", 0)))
        star_tx = cx + sub_w - 16
        star_ix = star_tx - len(stars_str) * 7.2 - 16
        tag_w = len(tag) * 6.5 + 24

        desc_svg = f'<text x="{cx + 26:.1f}" y="{sub_y + 50:.1f}" class="m pd">{escape(desc_lines[0])}</text>'
        if len(desc_lines) > 1:
            desc_svg += f'\n    <text x="{cx + 26:.1f}" y="{sub_y + 65:.1f}" class="m pd">{escape(desc_lines[1])}</text>'

        mini_sq = "".join(
            f'<rect x="{cx + sub_w - 48 + s * 8:.1f}" y="{sub_y + sub_h - 20:.1f}" width="6" height="6" rx="1.5" fill="{lv[(s + idx + 1) % 4 + 1]}"/>'
            for s in range(4)
        )

        sub_cards.append(
            f"""  <g class="bc" style="animation-delay:{delay}s"{panel_sh}>
    <rect x="{cx:.1f}" y="{sub_y:.1f}" width="{sub_w:.1f}" height="{sub_h:.1f}" rx="10" fill="url(#glassGrad)" stroke="{theme["border"]}" stroke-width="1"/>
    <line x1="{cx + 12:.1f}" y1="{sub_y + 0.8:.1f}" x2="{cx + sub_w - 12:.1f}" y2="{sub_y + 0.8:.1f}" stroke="{theme["laser"]}" stroke-width="1.6" stroke-linecap="round" class="{laser_cls}"{glow_soft}/>
    <rect x="{cx + 12:.1f}" y="{sub_y + 15:.1f}" width="4" height="{sub_h - 30:.1f}" rx="2" fill="{col}"{glow_soft}/>
    <!-- Inline Repo Icon + Name + Stars (shared row center sub_y + 23) -->
    <g transform="translate({cx + 25:.1f}, {sub_y + 16.2:.1f})">
      <path d="M2 2.2C2 1.5 2.5 1 3.2 1H11.5V12.5H3.2C2.5 12.5 2 12 2 11.3V2.2Z" fill="none" stroke="{theme["accent"]}" stroke-width="1.35"/>
      <line x1="4.5" y1="4.4" x2="9.2" y2="4.4" stroke="{lv[4]}" stroke-width="1.2" stroke-linecap="round"/>
      <line x1="4.5" y1="7.2" x2="8.2" y2="7.2" stroke="{lv[3]}" stroke-width="1.2" stroke-linecap="round"/>
    </g>
    <text x="{cx + 43:.1f}" y="{sub_y + 23:.1f}" dominant-baseline="central" class="m pn">{escape(name)}</text>
    <g transform="translate({star_ix:.1f}, {sub_y + 17:.1f})">
      <polygon points="6,0.8 7.6,4.2 11.3,4.7 8.6,7.3 9.3,11 6,9.2 2.7,11 3.4,7.3 0.7,4.7 4.4,4.2" fill="{theme["accent_bright"]}"{glow_soft}/>
    </g>
    <text x="{star_tx:.1f}" y="{sub_y + 23:.1f}" text-anchor="end" dominant-baseline="central" class="m ps-cnt">{escape(stars_str)}</text>
    {desc_svg}
    <rect x="{cx + 26:.1f}" y="{sub_y + sub_h - 25:.1f}" width="{tag_w:.1f}" height="18" rx="5" fill="{theme["badge_bg"]}" stroke="{theme["badge_border"]}" stroke-width="0.9"/>
    <rect x="{cx + 33:.1f}" y="{sub_y + sub_h - 19:.1f}" width="6" height="6" rx="1.5" fill="{col}"/>
    <text x="{cx + 44:.1f}" y="{sub_y + sub_h - 16:.1f}" dominant-baseline="central" class="m pt-lbl">{escape(tag)}</text>
    {mini_sq}
  </g>"""
        )

    # --- Signal Transmission Terminal Footer (shared footer_cy = 313.0) ---
    footer_cy = 313.0
    today_utc = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d UTC")
    tx_squares = "".join(
        f'<rect x="{220 + i * 11}" y="{footer_cy - 3.75:.2f}" width="7.5" height="7.5" rx="1.8" fill="{lv[min(4, (i % 4) + 1)]}" class="tx tx{i}"{glow_soft if i >= 4 else ""}/>'
        for i in range(7)
    )
    tx_css = "".join(f".tx{i}{{animation-delay:{i * 0.18:.2f}s}}" for i in range(7))

    aura = (
        '<ellipse cx="425" cy="105" rx="340" ry="78" fill="url(#auraA)"/>'
        '<ellipse cx="425" cy="230" rx="320" ry="85" fill="url(#auraB)"/>'
    )
    header = hud_header_bar(theme, "gh repo list --pinned")

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{SVG_WIDTH}" height="{height}" viewBox="0 0 {SVG_WIDTH} {height}" fill="none" role="img" aria-label="Featured Bento Projects">
  <title>Featured Projects — Asymmetric Bento Spotlight</title>
{hud_common_defs(theme, height)}
  <style><![CDATA[
    {SVG_LOCK_CSS}
    .m{{font-family:{MONO_FONT}}}
    .cp{{font-size:12.5px;font-weight:700;fill:{theme["accent_bright"]}}}
    .ct{{font-size:12.5px;fill:{theme["text_primary"]}}}
    .hm{{font-size:10.5px;font-weight:700;letter-spacing:0.8px;fill:{theme["text_muted"]}}}
    .fb{{font-size:9.5px;font-weight:700;letter-spacing:0.7px;fill:{theme["accent_bright"]}}}
    .fn-big{{font-size:15px;font-weight:700;fill:{theme["text_primary"]}}}
    .pn{{font-size:13.5px;font-weight:700;fill:{theme["accent_bright"]}}}
    .ps-cnt{{font-size:11.5px;font-weight:700;fill:{theme["text_secondary"]}}}
    .pd{{font-size:11px;fill:{theme["text_secondary"]}}}
    .pt-lbl{{font-size:10px;font-weight:700;fill:{theme["badge_text"]}}}
    .fm-meta{{font-size:10px;fill:{theme["text_muted"]}}}
    .fc{{font-size:11.5px;fill:{theme["text_primary"]}}}
    .fm{{font-size:10.5px;fill:{theme["text_muted"]}}}

    .bc{{opacity:0;animation:bentoRise 0.56s cubic-bezier(0.22,1,0.36,1) both}}
    .laser-wide{{stroke-dasharray:150 860;animation:laserW 4.2s linear infinite}}
    .laser-sub-a{{stroke-dasharray:95 450;animation:laserS 3.8s linear 0.6s infinite}}
    .laser-sub-b{{stroke-dasharray:95 450;animation:laserS 3.8s linear 1.9s infinite}}
    .tx{{animation:txSignal 2.6s ease-in-out infinite}}

    {tx_css}

    @keyframes bentoRise{{0%{{opacity:0;transform:translateY(14px)}}100%{{opacity:1;transform:translateY(0)}}}}
    @keyframes laserW{{0%{{stroke-dashoffset:150}}100%{{stroke-dashoffset:-860}}}}
    @keyframes laserS{{0%{{stroke-dashoffset:95}}100%{{stroke-dashoffset:-450}}}}
    @keyframes txSignal{{0%,100%{{opacity:0.52}}45%{{opacity:1}}}}
  ]]></style>

{hud_card_shell(theme, height, aura)}
  {header}

  <!-- Asymmetric 3-Card Bento Grid -->
{featured_card_svg}
{chr(10).join(sub_cards)}

  <!-- Signal-Transmission Terminal Footer (shared footer_cy = {footer_cy:.1f}) -->
  <path d="M1 292 H{SVG_WIDTH - 1} V{height - 14} Q{SVG_WIDTH - 1} {height - 1} {SVG_WIDTH - 14} {height - 1} H14 Q1 {height - 1} 1 {height - 14} Z" fill="url(#hdrGrad)"/>
  <line x1="1" y1="292" x2="{SVG_WIDTH - 1}" y2="292" stroke="{theme["divider"]}" stroke-width="1"/>
  <text x="24" y="{footer_cy:.1f}" dominant-baseline="central" class="m cp">$</text>
  <text x="37" y="{footer_cy:.1f}" dominant-baseline="central" class="m fc">git push origin main</text>
  {tx_squares}
  <text x="306" y="{footer_cy:.1f}" dominant-baseline="central" class="m fm">TX // SYNCED</text>
  <text x="{SVG_WIDTH - 38}" y="{footer_cy:.1f}" text-anchor="end" dominant-baseline="central" class="m fm">synced {escape(today_utc)}</text>
  <rect x="{SVG_WIDTH - 30}" y="{footer_cy - 5.75:.2f}" width="7" height="11.5" rx="1.8" fill="{theme["accent_bright"]}" opacity="1"{glow_soft}/>
</svg>
"""


# ==============================================================================
# 14. MAIN ENTRYPOINT
# ==============================================================================


def main() -> int:
    repo_root = Path(__file__).resolve().parent.parent
    assets_dir = repo_root / "assets"
    assets_dir.mkdir(parents=True, exist_ok=True)

    username = PROFILE["username"]
    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")

    print(f"[info] Generating Sci-Fi Cyberpunk HUD SVGs for @{username} (excluded: {sorted(EXCLUDED_REPOS)})...")
    data = fetch_github_data(username, token)

    generated: list[Path] = []
    for mode in ("dark", "light"):
        theme = THEMES[mode]
        avatar_matrix, avatar_palette, used_real = load_avatar_mosaic(repo_root, mode, theme)
        if mode == "dark":
            src_msg = f"40x40 true-color mosaic ({len(avatar_palette)} colors)" if used_real else "40x40 fallback pattern"
            print(f"[info] Hero avatar source: {src_msg}")

        svgs = {
            "hero": build_hero_svg(theme, avatar_matrix, avatar_palette, used_real),
            "about": build_about_svg(theme),
            "stack": build_stack_svg(theme),
            "stats": build_stats_svg(theme, data),
            "streak": build_streak_svg(theme, data),
            "projects": build_projects_svg(theme, data),
        }

        for name, content in svgs.items():
            out_path = assets_dir / f"{name}-{mode}.svg"
            out_path.write_text(content, encoding="utf-8")
            generated.append(out_path)

    print(f"[ok] Generated {len(generated)} HUD SVG files in {assets_dir}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
