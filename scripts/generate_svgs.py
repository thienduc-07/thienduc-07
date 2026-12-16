#!/usr/bin/env python3
"""
Contribution-Square Animated SVG Generator for GitHub Profile README.

Generates 6 paired Dark & Light animated SVGs (width=850) using pure inline CSS
@keyframes (zero JavaScript, zero external fonts, zero external image/CDN links):
  1. hero     (26x26 pixel avatar + 5x7 bitmap pixel-font name + tagline & cursor)
  2. about    (git log --graph --oneline animated commit history)
  3. stack    ($ ls ~/stack grid with pure inline SVG icons)
  4. stats    (stacked contribution-square bar chart + 10x10 language waffle chart)
  5. streak   (52x7 contribution heatmap with sweep shimmer + streak metric cards)
  6. projects ($ gh repo list --pinned 2x2 grid + git push origin main footer)

Fetches live data via GitHub GraphQL API when GH_TOKEN is set; gracefully falls
back to deterministic realistic sample data and a crafted 26x26 pixel avatar
when run offline or without avatar.jpg.
"""

from __future__ import annotations

import datetime as dt
import hashlib
import math
import os
import random
import sys
import textwrap
from pathlib import Path
from typing import Any
from xml.sax.saxutils import escape

import requests
from PIL import Image, ImageOps

# ==============================================================================
# 1. USER PROFILE CONFIGURATION (Edit anything here to customize your profile!)
# ==============================================================================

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
            "tag": "feat(dev):",
            "msg": "Building AI agents, web apps & Python automation",
            "ref": "HEAD -> main",
        },
        {
            "hash": "e4b20d8",
            "tag": "feat(3d):",
            "msg": "Researching 3D web pipelines (glTF / BINZ / OSGJS)",
            "ref": "feat/3d",
        },
        {
            "hash": "9c18f5a",
            "tag": "feat(game):",
            "msg": "Prototyping interactive projects in C#, JS & TS",
            "ref": "",
        },
        {
            "hash": "6d04e2b",
            "tag": "style(ui):",
            "msg": "Crafting crisp Tokyo Night interfaces & clean layouts",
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
            "msg": "Always learning new tools & open-source workflows",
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
    "fallback_projects": [
        {
            "name": "SketchFang",
            "description": "Educational research pipeline for studying Sketchfab 3D asset paths (BINZ / OSGJS / glTF).",
            "tag": "Python",
            "stars": 0,
            "url": "https://github.com/thienduc-07/SketchFang",
        },
        {
            "name": "AGENTVIP",
            "description": "Autonomous AI agent workspace combining a Python core engine with TypeScript tooling & web UI.",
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
            "description": "Full-stack lost-and-found web application powered by Python, HTML5, and JavaScript.",
            "tag": "Python · Web",
            "stars": 0,
            "url": "https://github.com/thienduc-07/Timdothatlac",
        },
    ],
}

# ==============================================================================
# 2. COLOR PALETTES (Active: Electric Blue / Tokyo Night)
# ==============================================================================

ACTIVE_THEME = "electric_blue"

THEMES: dict[str, dict[str, dict[str, Any]]] = {
    "electric_blue": {
        "dark": {
            "card_bg": "#0d1117",
            "header_bg": "#11161f",
            "inner_bg": "#131924",
            "border": "#212b3d",
            "divider": "#1d2636",
            "text_primary": "#e6edf3",
            "text_secondary": "#9fb1c8",
            "text_muted": "#6e7f96",
            "levels": ["#161b22", "#0c2d6b", "#1f6feb", "#58a6ff", "#79c0ff"],
            "accent": "#58a6ff",
            "accent_bright": "#79c0ff",
            "accent_soft": "#0c2d6b",
            "waffle": ["#58a6ff", "#a5d6ff", "#1f6feb", "#38bdf8", "#0c2d6b"],
            "badge_bg": "#13223b",
            "badge_text": "#79c0ff",
            "hash_color": "#79c0ff",
            "tag_color": "#58a6ff",
        },
        "light": {
            "card_bg": "#ffffff",
            "header_bg": "#f8fbff",
            "inner_bg": "#f4f8ff",
            "border": "#d0e0f5",
            "divider": "#e2ecf9",
            "text_primary": "#0f172a",
            "text_secondary": "#334155",
            "text_muted": "#64748b",
            "levels": ["#eff6ff", "#bfdbfe", "#60a5fa", "#2563eb", "#1e3a8a"],
            "accent": "#2563eb",
            "accent_bright": "#1e3a8a",
            "accent_soft": "#dbeafe",
            "waffle": ["#2563eb", "#1e3a8a", "#60a5fa", "#0284c7", "#bfdbfe"],
            "badge_bg": "#e0edff",
            "badge_text": "#1e3a8a",
            "hash_color": "#1e3a8a",
            "tag_color": "#2563eb",
        },
    },
    # Optional alternative themes if you ever want to switch ACTIVE_THEME:
    "pastel_pink": {
        "dark": {
            "card_bg": "#0d1117",
            "header_bg": "#161b22",
            "inner_bg": "#161b22",
            "border": "#312430",
            "divider": "#261d26",
            "text_primary": "#f5ecf0",
            "text_secondary": "#c7b2bf",
            "text_muted": "#8e7987",
            "levels": ["#2b2129", "#6e4158", "#b86b8a", "#e89eb8", "#f8c8d8"],
            "accent": "#e89eb8",
            "accent_bright": "#dccef5",
            "accent_soft": "#4a2b3c",
            "waffle": ["#f8c8d8", "#dccef5", "#b86b8a", "#e89eb8", "#6e4158"],
            "badge_bg": "#2b2129",
            "badge_text": "#f8c8d8",
            "hash_color": "#dccef5",
            "tag_color": "#f8c8d8",
        },
        "light": {
            "card_bg": "#ffffff",
            "header_bg": "#fdf7fa",
            "inner_bg": "#fcf4f8",
            "border": "#f0d4e0",
            "divider": "#f5e1ea",
            "text_primary": "#2b1922",
            "text_secondary": "#5c3d4d",
            "text_muted": "#8c697b",
            "levels": ["#fff0f5", "#f8c8d8", "#ebc1d0", "#c97a99", "#8c3b5e"],
            "accent": "#c97a99",
            "accent_bright": "#8c3b5e",
            "accent_soft": "#fce4ee",
            "waffle": ["#8c3b5e", "#c97a99", "#e89eb8", "#9f87d4", "#f8c8d8"],
            "badge_bg": "#fff0f5",
            "badge_text": "#8c3b5e",
            "hash_color": "#8c3b5e",
            "tag_color": "#c97a99",
        },
    },
}

SVG_WIDTH = 850
MONO_FONT = "'SFMono-Regular', Consolas, 'Liberation Mono', Menlo, monospace"

# ==============================================================================
# 3. 5x7 BITMAP PIXEL FONT (A-Z, 0-9, punctuation)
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
# 4. CRAFTED 26x26 FALLBACK PIXEL AVATAR (Cyber-Dev Hoodie & Glowing Visor)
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
# 5. GITHUB DATA FETCHING (GraphQL API + Graceful Offline Fallback)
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
    pinnedItems(first: 4, types: REPOSITORY) {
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

    # Current streak: if today has 0 commits so far, check from yesterday.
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
        return [("Python", 60), ("TypeScript", 20), ("JavaScript", 10), ("HTML", 6), ("C#", 4)]

    filtered.sort(key=lambda item: item[1], reverse=True)
    if len(filtered) > 5:
        top4 = filtered[:4]
        other_sum = sum(w for _, w in filtered[4:])
        filtered = top4 + [("Other", other_sum)]

    total = sum(w for _, w in filtered)
    exact = [(name, (w / total) * 100.0) for name, w in filtered]
    floors = [(name, int(math.floor(val)), val - math.floor(val)) for name, val in exact]

    # Ensure every displayed language gets at least 1 square if total allows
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
    # Align grid so week 51 (the 52nd column) ends on the current week containing today
    days_since_sunday = (today.weekday() + 1) % 7
    current_week_sunday = today - dt.timedelta(days=days_since_sunday)
    grid_start = current_week_sunday - dt.timedelta(weeks=51)

    weeks: list[list[dict[str, Any]]] = []
    flat_days: list[dict[str, Any]] = []
    total_contribs = 0

    for w in range(52):
        week_days: list[dict[str, Any]] = []
        # Create organic coding waves + recent momentum burst
        wave = 0.55 + 0.35 * math.sin(w * 0.32 + 0.8) + (0.25 if w >= 44 else 0.0)
        for d in range(7):
            cur = grid_start + dt.timedelta(days=w * 7 + d)
            if cur > today:
                entry = {"date": cur.isoformat(), "count": 0, "level": 0}
                week_days.append(entry)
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

            if count == 0:
                level = 0
            elif count <= 2:
                level = 1
            elif count <= 5:
                level = 2
            elif count <= 9:
                level = 3
            else:
                level = 4

            total_contribs += count
            entry = {"date": cur.isoformat(), "count": count, "level": level}
            week_days.append(entry)
            flat_days.append(entry)
        weeks.append(week_days)

    current_streak, longest_streak = compute_streaks(flat_days)
    languages = normalize_waffle_100(
        [
            ("Python", 61.5),
            ("TypeScript", 21.5),
            ("JavaScript", 7.5),
            ("HTML", 5.5),
            ("C#", 4.0),
        ]
    )

    return {
        "source": "preview",
        "stats": {
            "Commits": total_contribs,
            "PRs": 24,
            "Issues": 16,
            "Stars": 14,
            "Repos": 11,
        },
        "languages": languages,
        "weeks": weeks,
        "total_contributions": total_contribs,
        "current_streak": current_streak,
        "longest_streak": longest_streak,
        "active_days": sum(1 for d in flat_days if d["count"] > 0),
        "date_start": flat_days[0]["date"] if flat_days else "",
        "date_end": flat_days[-1]["date"] if flat_days else "",
        "projects": list(PROFILE["fallback_projects"]),
    }


def fetch_github_data(username: str, token: str | None) -> dict[str, Any]:
    """Fetch live GitHub stats via GraphQL API; fall back gracefully on missing token or error."""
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
                "User-Agent": "contribution-square-profile-generator",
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
    repo_nodes = [r for r in (repos_data.get("nodes") or []) if r]
    repo_by_name = {r["name"].lower(): r for r in repo_nodes}

    total_stars = sum((r.get("stargazers") or {}).get("totalCount", 0) for r in repo_nodes)
    total_repos = repos_data.get("totalCount", len(repo_nodes))

    # Aggregate language bytes across owned non-fork repositories
    lang_bytes: dict[str, int] = {}
    for repo in repo_nodes:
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
    raw_weeks = cal.get("weeks") or []
    # Keep the latest 52 weeks cleanly
    raw_weeks = raw_weeks[-52:]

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

    # Featured Projects: pinnedItems first, supplemented by fallback projects
    projects: list[dict[str, Any]] = []
    seen_names: set[str] = set()
    pinned_nodes = (user.get("pinnedItems") or {}).get("nodes") or []
    for node in pinned_nodes:
        if not node or not node.get("name"):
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
        if len(projects) >= 4:
            break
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
        "projects": projects[:4],
    }


# ==============================================================================
# 6. AVATAR MATRIX LOADER (Pillow 26x26 quantization + synthetic fallback)
# ==============================================================================


def load_avatar_matrix(repo_root: Path, mode: str) -> tuple[list[list[int]], bool]:
    """
    Returns (26x26 matrix of levels 0..4, used_real_image).
    Reads avatar.jpg/jpeg/png if present; otherwise uses FALLBACK_AVATAR_GRID.
    """
    avatar_path: Path | None = None
    for candidate in PROFILE["avatar_candidates"]:
        p = repo_root / candidate
        if p.is_file():
            avatar_path = p
            break

    if avatar_path is None:
        matrix = [[int(ch) for ch in row] for row in FALLBACK_AVATAR_GRID]
        assert len(matrix) == 26 and all(len(r) == 26 for r in matrix)
        return matrix, False

    img = ImageOps.exif_transpose(Image.open(avatar_path)).convert("L")
    w, h = img.size
    side = min(w, h)
    left = (w - side) // 2
    top = (h - side) // 2
    img = img.crop((left, top, left + side, top + side))
    img = img.resize((26, 26), Image.Resampling.LANCZOS)
    img = ImageOps.autocontrast(img, cutoff=2)

    pixels = list(img.getdata())
    matrix = []
    for r in range(26):
        row_levels = []
        for c in range(26):
            val = pixels[r * 26 + c]
            level = min(4, int((val / 256.0) * 5))
            # On light background, invert luminance so dark features render as deep ink
            if mode == "light":
                level = 4 - level
            row_levels.append(level)
        matrix.append(row_levels)
    return matrix, True


# ==============================================================================
# 7. SHARED SVG HELPERS & PURE INLINE STACK ICONS
# ==============================================================================


def truncate_text(text: str, max_chars: int) -> str:
    text = " ".join(text.split())
    if len(text) <= max_chars:
        return text
    return text[: max(1, max_chars - 1)].rstrip() + "…"


def wrap_two_lines(text: str, width: int = 44) -> list[str]:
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


def render_terminal_header(
    theme: dict[str, Any],
    command: str,
    right_text: str = "",
    right_extra: str = "",
    height: int = 38,
) -> str:
    lv = theme["levels"]
    parts = [
        f'<path d="M14 0.5 H{SVG_WIDTH - 14} Q{SVG_WIDTH - 0.5} 0.5 {SVG_WIDTH - 0.5} 14 V{height} H0.5 V14 Q0.5 0.5 14 0.5 Z" fill="{theme["header_bg"]}"/>',
        f'<line x1="0.5" y1="{height}" x2="{SVG_WIDTH - 0.5}" y2="{height}" stroke="{theme["divider"]}" stroke-width="1"/>',
        f'<rect x="20" y="15" width="8" height="8" rx="2" fill="{lv[2]}" class="dot-pulse-1"/>',
        f'<rect x="33" y="15" width="8" height="8" rx="2" fill="{lv[3]}" class="dot-pulse-2"/>',
        f'<rect x="46" y="15" width="8" height="8" rx="2" fill="{lv[4]}" class="dot-pulse-3"/>',
        f'<text x="68" y="23.5" class="mono cmd-prompt">$</text>',
        f'<text x="81" y="23.5" class="mono cmd-text">{escape(command)}</text>',
    ]
    if right_text:
        parts.append(
            f'<text x="{SVG_WIDTH - 22}" y="23.5" text-anchor="end" class="mono header-meta">{escape(right_text)}</text>'
        )
    if right_extra:
        parts.append(right_extra)
    return "\n  ".join(parts)


def get_stack_icon_svg(name: str, theme: dict[str, Any]) -> str:
    """Return pure inline SVG vector primitives inside a 24x24 viewbox (zero external links)."""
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
    if key == "sql":
        return (
            f'<ellipse cx="12" cy="6.2" rx="7" ry="2.6" fill="none" stroke="{c_main}" stroke-width="1.8"/>'
            f'<path d="M5 6.2V17.8C5 19.2 8.1 20.4 12 20.4C15.9 20.4 19 19.2 19 17.8V6.2" fill="none" stroke="{c_mid}" stroke-width="1.8"/>'
            f'<path d="M5 12C5 13.4 8.1 14.6 12 14.6C15.9 14.6 19 13.4 19 12" fill="none" stroke="{c_soft}" stroke-width="1.6"/>'
        )
    if key == "latex":
        return (
            f'<path d="M5 6.5V16.5H10.5" fill="none" stroke="{c_main}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="M12.5 8.5H19M15.7 8.5V17.2" fill="none" stroke="{c_mid}" stroke-width="1.9" stroke-linecap="round"/>'
            f'<rect x="11.2" y="13.5" width="3" height="3" rx="0.8" fill="{c_soft}"/>'
        )
    if key == "docker":
        return (
            f'<rect x="6" y="10" width="2.6" height="2.4" rx="0.5" fill="{c_mid}"/>'
            f'<rect x="9.4" y="10" width="2.6" height="2.4" rx="0.5" fill="{c_main}"/>'
            f'<rect x="12.8" y="10" width="2.6" height="2.4" rx="0.5" fill="{c_mid}"/>'
            f'<rect x="9.4" y="6.8" width="2.6" height="2.4" rx="0.5" fill="{c_soft}"/>'
            f'<rect x="12.8" y="6.8" width="2.6" height="2.4" rx="0.5" fill="{c_main}"/>'
            f'<path d="M4.2 13.6H19.5C19.3 16.8 16.5 18.8 12.2 18.8C7.6 18.8 4.4 16.8 4.2 13.6Z" fill="none" stroke="{c_main}" stroke-width="1.8" stroke-linejoin="round"/>'
        )
    # Generic contribution-square terminal fallback icon
    return (
        f'<rect x="3.5" y="4.5" width="17" height="15" rx="3" fill="none" stroke="{c_mid}" stroke-width="1.8"/>'
        f'<path d="M7.5 10L10.2 12.2L7.5 14.4M12 14.6H16.2" fill="none" stroke="{c_main}" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"/>'
    )


# ==============================================================================
# 8. BLOCK 1: HERO SVG (850 x 260)
# ==============================================================================


def build_hero_svg(theme: dict[str, Any], mode: str, avatar_matrix: list[list[int]], used_real_avatar: bool) -> str:
    height = 260
    lv = theme["levels"]

    # --- Left: 26x26 Pixel Avatar Grid ---
    # Cell 6x6, gap 2px => pitch 8px => 26*8 - 2 = 206px; centered at (28, 27)
    avatar_ox, avatar_oy = 28, 27
    cell, pitch = 6, 8
    avatar_rects: list[str] = []
    for r in range(26):
        for c in range(26):
            lvl = avatar_matrix[r][c]
            x = avatar_ox + c * pitch
            y = avatar_oy + r * pitch
            # Deterministic smooth diagonal wave + tiny organic jitter
            h_byte = hashlib.md5(f"{r}:{c}".encode()).digest()[0]
            jitter = (h_byte / 255.0) * 0.22
            delay = round((r + c) * 0.02 + jitter, 2)
            # Highlight visor / peak cells with gentle breathing shimmer
            extra_cls = " av-glow" if (lvl == 4 and not used_real_avatar) else ""
            if extra_cls:
                avatar_rects.append(
                    f'<rect x="{x}" y="{y}" width="{cell}" height="{cell}" rx="1.8" '
                    f'fill="{lv[lvl]}" class="av-cell{extra_cls}" '
                    f'style="animation-delay:{delay}s, {round(delay + 1.1, 2)}s"/>'
                )
            else:
                avatar_rects.append(
                    f'<rect x="{x}" y="{y}" width="{cell}" height="{cell}" rx="1.8" '
                    f'fill="{lv[lvl]}" class="av-cell" style="animation-delay:{delay}s"/>'
                )

    # --- Right: 5x7 Pixel Font Display Name ---
    display_name = PROFILE["display_name"].upper()
    glyphs: list[list[str]] = []
    total_cols = 0
    for idx, ch in enumerate(display_name):
        g = PIXEL_FONT.get(ch, PIXEL_FONT[" "])
        glyphs.append(g)
        total_cols += len(g[0])
        if idx < len(display_name) - 1:
            total_cols += 1  # 1-column letter spacing

    max_banner_w = 548
    # Choose largest crisp cell pitch that fits cleanly in max_banner_w
    pf_pitch = min(10, max(5, int((max_banner_w + 2) / max(1, total_cols))))
    pf_cell = max(4, pf_pitch - 2)
    pf_ox = 270
    pf_height = 7 * pf_pitch - 2
    pf_oy = 64 + max(0, (70 - pf_height) // 2)

    # Vertical color mapping across 7 rows for depth
    row_colors = [lv[4], lv[4], lv[3], lv[3], lv[3], lv[2], lv[2]]
    dir_classes = ["px-t", "px-b", "px-l", "px-r"]

    pixel_name_rects: list[str] = []
    cursor_col = 0
    for g in glyphs:
        g_width = len(g[0])
        for row_idx, row_str in enumerate(g):
            for col_idx, bit in enumerate(row_str):
                if bit == "1":
                    abs_col = cursor_col + col_idx
                    x = pf_ox + abs_col * pf_pitch
                    y = pf_oy + row_idx * pf_pitch
                    d_cls = dir_classes[(abs_col * 3 + row_idx * 5) % 4]
                    delay = round(0.18 + abs_col * 0.018 + row_idx * 0.028, 2)
                    pixel_name_rects.append(
                        f'<rect x="{x}" y="{y}" width="{pf_cell}" height="{pf_cell}" rx="2" '
                        f'fill="{row_colors[row_idx]}" class="px-sq {d_cls}" '
                        f'style="animation-delay:{delay}s"/>'
                    )
        cursor_col += g_width + 1

    name_bottom_y = pf_oy + 7 * pf_pitch

    # Decorative subtle contribution pixels in top-right corner
    corner_deco = [
        (788, 20, 1), (799, 20, 2), (810, 20, 3), (821, 20, 4),
        (810, 31, 1), (821, 31, 2),
        (821, 42, 1),
    ]
    deco_rects = "\n    ".join(
        f'<rect x="{dx}" y="{dy}" width="8" height="8" rx="2" fill="{lv[dl]}" opacity="0.72" '
        f'class="deco-sq" style="animation-delay:{round(0.2 + i * 0.08, 2)}s"/>'
        for i, (dx, dy, dl) in enumerate(corner_deco)
    )

    username = PROFILE["username"]
    tagline = truncate_text(PROFILE["tagline"], 58)
    location = truncate_text(PROFILE["location"], 34)
    status = PROFILE.get("status", "building")

    # Estimate cursor X accurately for monospace 12px (leave a crisp 1-space gap)
    loc_line_text = f"{location}  ·  $ {status}"
    cursor_x = min(818, int(290 + len(loc_line_text) * 6.95 + 8))

    meta_y = max(164, name_bottom_y + 26)
    tagline_y = meta_y + 29
    loc_y = tagline_y + 32

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{SVG_WIDTH}" height="{height}" viewBox="0 0 {SVG_WIDTH} {height}" fill="none" role="img" aria-label="{escape(display_name)} GitHub Profile Hero">
  <title>{escape(display_name)} — GitHub Profile</title>
  <style><![CDATA[
    .mono {{ font-family: {MONO_FONT}; }}
    .prompt-tag {{ font-size: 12px; fill: {theme["text_muted"]}; }}
    .prompt-sym {{ font-size: 12px; font-weight: 700; fill: {theme["accent"]}; }}
    .handle {{ font-size: 13px; font-weight: 700; fill: {theme["badge_text"]}; }}
    .fullname {{ font-size: 12.5px; fill: {theme["text_secondary"]}; }}
    .tagline {{ font-size: 13.5px; fill: {theme["text_primary"]}; }}
    .loc-text {{ font-size: 12px; fill: {theme["text_secondary"]}; }}
    .status-sym {{ font-size: 12px; font-weight: 700; fill: {theme["accent"]}; }}

    .av-cell {{
      opacity: 0;
      animation: avDrop 0.45s cubic-bezier(0.22, 1, 0.36, 1) forwards;
    }}
    .av-glow {{
      opacity: 0;
      animation: avDrop 0.45s cubic-bezier(0.22, 1, 0.36, 1) forwards,
                 softPulse 3.2s ease-in-out infinite;
    }}
    .px-sq {{ opacity: 0; }}
    .px-t {{ animation: snapT 0.52s cubic-bezier(0.16, 1, 0.3, 1) forwards; }}
    .px-b {{ animation: snapB 0.52s cubic-bezier(0.16, 1, 0.3, 1) forwards; }}
    .px-l {{ animation: snapL 0.52s cubic-bezier(0.16, 1, 0.3, 1) forwards; }}
    .px-r {{ animation: snapR 0.52s cubic-bezier(0.16, 1, 0.3, 1) forwards; }}

    .fade-up {{
      opacity: 0;
      animation: fadeUp 0.55s ease-out forwards;
    }}
    .deco-sq {{
      opacity: 0;
      animation: decoIn 0.5s ease-out forwards;
    }}
    .cursor-blink {{
      animation: blink 1.05s steps(2, start) infinite;
    }}

    @keyframes avDrop {{
      0% {{ opacity: 0; transform: translateY(-7px); }}
      100% {{ opacity: 1; transform: translateY(0); }}
    }}
    @keyframes softPulse {{
      0%, 100% {{ opacity: 1; }}
      50% {{ opacity: 0.58; }}
    }}
    @keyframes snapT {{
      0% {{ opacity: 0; transform: translateY(-14px); }}
      100% {{ opacity: 1; transform: translateY(0); }}
    }}
    @keyframes snapB {{
      0% {{ opacity: 0; transform: translateY(14px); }}
      100% {{ opacity: 1; transform: translateY(0); }}
    }}
    @keyframes snapL {{
      0% {{ opacity: 0; transform: translateX(-14px); }}
      100% {{ opacity: 1; transform: translateX(0); }}
    }}
    @keyframes snapR {{
      0% {{ opacity: 0; transform: translateX(14px); }}
      100% {{ opacity: 1; transform: translateX(0); }}
    }}
    @keyframes fadeUp {{
      0% {{ opacity: 0; transform: translateY(8px); }}
      100% {{ opacity: 1; transform: translateY(0); }}
    }}
    @keyframes decoIn {{
      0% {{ opacity: 0; }}
      100% {{ opacity: 0.72; }}
    }}
    @keyframes blink {{
      0%, 49% {{ opacity: 1; }}
      50%, 100% {{ opacity: 0; }}
    }}
  ]]></style>

  <!-- Outer Card -->
  <rect x="0.5" y="0.5" width="{SVG_WIDTH - 1}" height="{height - 1}" rx="14" fill="{theme["card_bg"]}" stroke="{theme["border"]}" stroke-width="1"/>

  <!-- Avatar Container -->
  <rect x="20" y="19" width="222" height="222" rx="10" fill="{theme["inner_bg"]}" stroke="{theme["border"]}" stroke-width="1"/>
  <g id="pixel-avatar">
    {"".join(avatar_rects)}
  </g>

  <!-- Corner Decorative Contribution Squares -->
  <g id="corner-deco">
    {deco_rects}
  </g>

  <!-- Terminal Prompt Header -->
  <g class="fade-up" style="animation-delay:0.1s">
    <rect x="270" y="34" width="7" height="7" rx="1.8" fill="{lv[3]}"/>
    <text x="284" y="41.5" class="mono prompt-sym">$</text>
    <text x="296" y="41.5" class="mono prompt-tag">whoami --pixel-grid=26x26</text>
  </g>

  <!-- 5x7 Pixel Font Name -->
  <g id="pixel-name">
    {"".join(pixel_name_rects)}
  </g>

  <!-- Handle Pill + Full Name -->
  <g class="fade-up" style="animation-delay:0.95s">
    <rect x="270" y="{meta_y - 14}" width="{len(username) * 8 + 26}" height="22" rx="6" fill="{theme["badge_bg"]}" stroke="{theme["border"]}" stroke-width="1"/>
    <text x="282" y="{meta_y + 1}" class="mono handle">@{escape(username)}</text>
    <text x="{270 + len(username) * 8 + 40}" y="{meta_y + 1}" class="mono fullname">·  {escape(PROFILE["full_name"])}</text>
  </g>

  <!-- Tagline -->
  <g class="fade-up" style="animation-delay:1.1s">
    <text x="270" y="{tagline_y}" class="mono tagline">{escape(tagline)}</text>
  </g>

  <!-- Location + Blinking Terminal Cursor -->
  <g class="fade-up" style="animation-delay:1.25s">
    <!-- Pure inline location pin icon -->
    <g transform="translate(270, {loc_y - 12})">
      <path d="M6.5 1.2C3.9 1.2 1.8 3.3 1.8 5.9C1.8 9.4 6.5 14.3 6.5 14.3C6.5 14.3 11.2 9.4 11.2 5.9C11.2 3.3 9.1 1.2 6.5 1.2Z" fill="none" stroke="{theme["accent"]}" stroke-width="1.5"/>
      <circle cx="6.5" cy="5.8" r="1.7" fill="{lv[4]}"/>
    </g>
    <text x="290" y="{loc_y}" class="mono loc-text">{escape(location)}  ·  <tspan class="status-sym">$</tspan> {escape(status)}</text>
    <rect x="{cursor_x}" y="{loc_y - 10.5}" width="8" height="13" rx="2" fill="{lv[4]}" class="cursor-blink"/>
  </g>
</svg>
"""
    return svg


# ==============================================================================
# 9. BLOCK 2: ABOUT SVG (850 x 258 — git log --graph --oneline)
# ==============================================================================


def build_about_svg(theme: dict[str, Any]) -> str:
    commits = PROFILE["about_commits"][:6]
    row_h = 31
    start_y = 66
    height = start_y + len(commits) * row_h + 14
    lv = theme["levels"]

    node_colors = [lv[4], lv[3], lv[4], lv[2], lv[3], lv[2]]

    rail_top = start_y
    rail_bot = start_y + (len(commits) - 1) * row_h
    rail_len = rail_bot - rail_top + 10

    # Subtle side branch from commit 1 -> commit 2 -> merges into commit 3
    side_branch = ""
    if len(commits) >= 4:
        y0 = start_y
        y1 = start_y + row_h
        y2 = start_y + 2 * row_h
        y3 = start_y + 3 * row_h
        side_branch = (
            f'<path d="M36 {y0} C48 {y0 + 6}, 54 {y1 - 8}, 54 {y1} '
            f'L54 {y2} C54 {y2 + 12}, 48 {y3 - 8}, 36 {y3}" '
            f'fill="none" stroke="{lv[2]}" stroke-width="1.8" stroke-dasharray="160" '
            f'class="branch-draw" style="animation-delay:0.25s" opacity="0.7"/>'
        )

    rows_svg: list[str] = []
    for i, c in enumerate(commits):
        cy = start_y + i * row_h
        cx = 54 if i in (1, 2) else 36
        delay = round(0.14 + i * 0.13, 2)
        node_c = node_colors[i % len(node_colors)]
        tag = c["tag"]
        ref = c.get("ref", "")

        # Compute clean X positions for hash, tag+msg, and reserve space for ref pill
        hash_x = 76
        tag_x = 142
        pill_w = (len(ref) * 6.8 + 16) if ref else 0
        avail_px = (SVG_WIDTH - 34 - pill_w) - tag_x
        max_total_chars = max(30, int(avail_px / 7.5))
        max_msg_chars = max(18, max_total_chars - len(tag) - 1)
        msg = truncate_text(c["msg"], max_msg_chars)

        ref_svg = ""
        if ref:
            pill_x = SVG_WIDTH - 24 - pill_w
            ref_svg = (
                f'<rect x="{pill_x:.1f}" y="{cy - 11.5}" width="{pill_w:.1f}" height="19" rx="5" '
                f'fill="{theme["badge_bg"]}" stroke="{theme["border"]}" stroke-width="1"/>'
                f'<text x="{pill_x + pill_w / 2:.1f}" y="{cy + 1.5}" text-anchor="middle" class="mono ref-badge">{escape(ref)}</text>'
            )

        rows_svg.append(
            f"""  <g class="commit-row" style="animation-delay:{delay}s">
    <circle cx="{cx}" cy="{cy}" r="8.5" fill="{node_c}" opacity="0.16"/>
    <circle cx="{cx}" cy="{cy}" r="4.5" fill="{node_c}" stroke="{theme["card_bg"]}" stroke-width="1.5"/>
    <text x="{hash_x}" y="{cy + 4}" class="mono c-hash">{escape(c["hash"])}</text>
    <text x="{tag_x}" y="{cy + 4}" class="mono c-msg"><tspan class="c-tag">{escape(tag)}</tspan> {escape(msg)}</text>
    {ref_svg}
  </g>"""
        )

    header = render_terminal_header(theme, f"git log --graph --oneline -n {len(commits)}", "branch: main")

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{SVG_WIDTH}" height="{height}" viewBox="0 0 {SVG_WIDTH} {height}" fill="none" role="img" aria-label="About — git log graph">
  <title>About — git log --graph</title>
  <style><![CDATA[
    .mono {{ font-family: {MONO_FONT}; }}
    .cmd-prompt {{ font-size: 12.5px; font-weight: 700; fill: {theme["accent"]}; }}
    .cmd-text {{ font-size: 12.5px; fill: {theme["text_primary"]}; }}
    .header-meta {{ font-size: 11px; fill: {theme["text_muted"]}; }}
    .c-hash {{ font-size: 12px; font-weight: 700; fill: {theme["hash_color"]}; }}
    .c-tag {{ font-size: 12px; font-weight: 700; fill: {theme["tag_color"]}; }}
    .c-msg {{ font-size: 12.5px; fill: {theme["text_primary"]}; }}
    .ref-badge {{ font-size: 10.5px; font-weight: 600; fill: {theme["badge_text"]}; }}

    .commit-row {{
      opacity: 0;
      animation: slideIn 0.48s cubic-bezier(0.22, 1, 0.36, 1) forwards;
    }}
    .rail-draw {{
      stroke-dashoffset: {rail_len};
      animation: drawLine 0.85s ease-out forwards;
    }}
    .branch-draw {{
      stroke-dashoffset: 160;
      animation: drawBranch 0.75s ease-out forwards;
    }}
    @keyframes slideIn {{
      0% {{ opacity: 0; transform: translateX(-16px); }}
      100% {{ opacity: 1; transform: translateX(0); }}
    }}
    @keyframes drawLine {{
      to {{ stroke-dashoffset: 0; }}
    }}
    @keyframes drawBranch {{
      to {{ stroke-dashoffset: 0; }}
    }}
  ]]></style>

  <rect x="0.5" y="0.5" width="{SVG_WIDTH - 1}" height="{height - 1}" rx="14" fill="{theme["card_bg"]}" stroke="{theme["border"]}" stroke-width="1"/>
  {header}

  <!-- Git Graph Rails -->
  <line x1="36" y1="{rail_top}" x2="36" y2="{rail_bot}" stroke="{lv[3]}" stroke-width="2" stroke-dasharray="{rail_len}" class="rail-draw" style="animation-delay:0.05s"/>
  {side_branch}

  <!-- Commit Rows -->
{chr(10).join(rows_svg)}
</svg>
"""


# ==============================================================================
# 10. BLOCK 3: STACK SVG (850 x 222 — $ ls ~/stack)
# ==============================================================================


def build_stack_svg(theme: dict[str, Any]) -> str:
    items = PROFILE["stack"]
    cols = 4
    rows = math.ceil(len(items) / cols)
    pad_x = 24
    gap_x = 14
    gap_y = 14
    tile_w = (SVG_WIDTH - 2 * pad_x - (cols - 1) * gap_x) / cols  # 190.0
    tile_h = 68
    start_y = 54
    height = start_y + rows * tile_h + (rows - 1) * gap_y + 20
    lv = theme["levels"]

    tiles_svg: list[str] = []
    for idx, item in enumerate(items):
        r = idx // cols
        c = idx % cols
        tx = pad_x + c * (tile_w + gap_x)
        ty = start_y + r * (tile_h + gap_y)
        delay = round(0.1 + c * 0.08 + r * 0.14, 2)
        icon_svg = get_stack_icon_svg(item["name"], theme)

        # Mini 4-square mastery bar in bottom-right of each tile
        lvl_score = max(1, min(4, int(item.get("level", 3))))
        sq_parts = []
        for s in range(4):
            sq_x = tx + tile_w - 38 + s * 7.5
            sq_y = ty + tile_h - 14
            sq_fill = lv[s + 1] if s < lvl_score else lv[0]
            sq_parts.append(f'<rect x="{sq_x:.1f}" y="{sq_y:.1f}" width="5.5" height="5.5" rx="1.4" fill="{sq_fill}"/>')

        name_txt = truncate_text(item["name"], 13)
        sub_txt = truncate_text(item.get("sub", ""), 16)

        tiles_svg.append(
            f"""  <g class="stack-tile" style="animation-delay:{delay}s">
    <rect x="{tx:.1f}" y="{ty:.1f}" width="{tile_w:.1f}" height="{tile_h}" rx="10" fill="{theme["inner_bg"]}" stroke="{theme["border"]}" stroke-width="1"/>
    <rect x="{tx + 12:.1f}" y="{ty + 14:.1f}" width="40" height="40" rx="8" fill="{lv[0]}" stroke="{theme["divider"]}" stroke-width="1"/>
    <g transform="translate({tx + 20:.1f}, {ty + 22:.1f})">{icon_svg}</g>
    <text x="{tx + 62:.1f}" y="{ty + 30:.1f}" class="mono tool-name">{escape(name_txt)}</text>
    <text x="{tx + 62:.1f}" y="{ty + 46:.1f}" class="mono tool-sub">{escape(sub_txt)}</text>
    {"".join(sq_parts)}
  </g>"""
        )

    header = render_terminal_header(theme, "ls ~/stack", f"{len(items)} tools · pure inline SVG")

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{SVG_WIDTH}" height="{height}" viewBox="0 0 {SVG_WIDTH} {height}" fill="none" role="img" aria-label="Tech Stack">
  <title>Stack — ls ~/stack</title>
  <style><![CDATA[
    .mono {{ font-family: {MONO_FONT}; }}
    .cmd-prompt {{ font-size: 12.5px; font-weight: 700; fill: {theme["accent"]}; }}
    .cmd-text {{ font-size: 12.5px; fill: {theme["text_primary"]}; }}
    .header-meta {{ font-size: 11px; fill: {theme["text_muted"]}; }}
    .tool-name {{ font-size: 13px; font-weight: 700; fill: {theme["text_primary"]}; }}
    .tool-sub {{ font-size: 10px; fill: {theme["text_muted"]}; }}

    .stack-tile {{
      opacity: 0;
      animation: waveUp 0.5s cubic-bezier(0.22, 1, 0.36, 1) forwards;
    }}
    @keyframes waveUp {{
      0% {{ opacity: 0; transform: translateY(10px); }}
      100% {{ opacity: 1; transform: translateY(0); }}
    }}
  ]]></style>

  <rect x="0.5" y="0.5" width="{SVG_WIDTH - 1}" height="{height - 1}" rx="14" fill="{theme["card_bg"]}" stroke="{theme["border"]}" stroke-width="1"/>
  {header}

{chr(10).join(tiles_svg)}
</svg>
"""


# ==============================================================================
# 11. BLOCK 4: STATS SVG (850 x 276 — Stacked Square Bars + 10x10 Waffle Chart)
# ==============================================================================


def metric_to_blocks(label: str, val: int) -> int:
    """Map real GitHub metric counts onto 0..10 visual stacked blocks cleanly."""
    if val <= 0:
        return 0
    benchmarks = {
        "Commits": 500,
        "PRs": 40,
        "Issues": 30,
        "Stars": 50,
        "Repos": 20,
    }
    cap = benchmarks.get(label, 50)
    # Smooth log scaling so both modest and massive numbers look balanced
    ratio = math.log1p(val) / math.log1p(cap)
    return max(1, min(10, int(round(ratio * 10))))


def build_stats_svg(theme: dict[str, Any], data: dict[str, Any]) -> str:
    height = 276
    lv = theme["levels"]
    waffle_colors = theme["waffle"]

    # --- Left Column: Stacked Contribution-Square Bar Chart ---
    metrics = [
        ("Commits", data["stats"]["Commits"]),
        ("PRs", data["stats"]["PRs"]),
        ("Issues", data["stats"]["Issues"]),
        ("Stars", data["stats"]["Stars"]),
        ("Repos", data["stats"]["Repos"]),
    ]
    col_centers = [68, 150, 232, 314, 396]
    bar_bottom_y = 194
    row_pitch = 10.8
    sq_w, sq_h, sq_gap = 10, 8, 3  # 2 squares per row => 23px wide bar

    bars_svg: list[str] = []
    for c_idx, (label, val) in enumerate(metrics):
        cx = col_centers[c_idx]
        filled = metric_to_blocks(label, val)
        x_left = cx - (sq_w + sq_gap / 2)
        x_right = cx + (sq_gap / 2)

        # Value label above bar
        bars_svg.append(
            f'  <text x="{cx}" y="82" text-anchor="middle" class="mono stat-val">{escape(format_number(val))}</text>'
        )
        # 10 rows from bottom (0) to top (9)
        for row in range(10):
            ry = bar_bottom_y - row * row_pitch
            if row < filled:
                # Progressive color gradient from level 1 at bottom to level 4 at top
                lvl_idx = 1 + min(3, int((row / 9.0) * 3.5))
                delay = round(0.15 + c_idx * 0.1 + row * 0.055, 2)
                bars_svg.append(
                    f'  <rect x="{x_left:.1f}" y="{ry:.1f}" width="{sq_w}" height="{sq_h}" rx="2" fill="{lv[0]}"/>'
                    f'<rect x="{x_right:.1f}" y="{ry:.1f}" width="{sq_w}" height="{sq_h}" rx="2" fill="{lv[0]}"/>'
                    f'<rect x="{x_left:.1f}" y="{ry:.1f}" width="{sq_w}" height="{sq_h}" rx="2" fill="{lv[lvl_idx]}" class="bar-sq" style="animation-delay:{delay}s"/>'
                    f'<rect x="{x_right:.1f}" y="{ry:.1f}" width="{sq_w}" height="{sq_h}" rx="2" fill="{lv[lvl_idx]}" class="bar-sq" style="animation-delay:{round(delay + 0.03, 2)}s"/>'
                )
            else:
                bars_svg.append(
                    f'  <rect x="{x_left:.1f}" y="{ry:.1f}" width="{sq_w}" height="{sq_h}" rx="2" fill="{lv[0]}"/>'
                    f'<rect x="{x_right:.1f}" y="{ry:.1f}" width="{sq_w}" height="{sq_h}" rx="2" fill="{lv[0]}"/>'
                )

        bars_svg.append(
            f'  <text x="{cx}" y="224" text-anchor="middle" class="mono stat-lbl">{escape(label)}</text>'
        )

    # --- Right Column: 10x10 Waffle Chart + Legend Below ---
    languages: list[tuple[str, int]] = data["languages"]
    cell_color_list: list[str] = []
    for idx, (_, pct) in enumerate(languages):
        color = waffle_colors[idx % len(waffle_colors)]
        cell_color_list.extend([color] * pct)
    cell_color_list = (cell_color_list + [lv[0]] * 100)[:100]

    # Waffle grid: 10x10, cell 10px, gap 2.5px => 122.5 x 122.5, centered in [472..826]
    w_cell = 10
    w_pitch = 12.5
    w_ox = 588
    w_oy = 74

    waffle_rects: list[str] = []
    for i in range(100):
        r = i // 10
        c = i % 10
        wx = w_ox + c * w_pitch
        wy = w_oy + r * w_pitch
        delay = round(0.18 + (r + c) * 0.04, 2)
        waffle_rects.append(
            f'<rect x="{wx:.1f}" y="{wy:.1f}" width="{w_cell}" height="{w_cell}" rx="2" '
            f'fill="{cell_color_list[i]}" class="waffle-sq" style="animation-delay:{delay}s"/>'
        )

    # Legend below Waffle Chart (2 rows, up to 3 items per row)
    legend_svg: list[str] = []
    col_xs = [480, 598, 716]
    for idx, (lang_name, pct) in enumerate(languages[:5]):
        row = idx // 3
        col = idx % 3
        lx = col_xs[col]
        ly = 219 + row * 22
        color = waffle_colors[idx % len(waffle_colors)]
        short_lang = truncate_text(lang_name, 10)
        legend_svg.append(
            f'  <g class="legend-item" style="animation-delay:{round(0.65 + idx * 0.08, 2)}s">'
            f'<rect x="{lx}" y="{ly - 8.5}" width="9" height="9" rx="2" fill="{color}"/>'
            f'<text x="{lx + 14}" y="{ly}" class="mono leg-name">{escape(short_lang)} '
            f'<tspan class="leg-pct">{pct}%</tspan></text></g>'
        )

    src_label = "live graphql" if data["source"] == "live" else "preview mode"
    header = render_terminal_header(theme, "gh stats --overview --langs", f"@{PROFILE['username']} · {src_label}")

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{SVG_WIDTH}" height="{height}" viewBox="0 0 {SVG_WIDTH} {height}" fill="none" role="img" aria-label="GitHub Stats and Top Languages">
  <title>Stats &amp; Top Languages</title>
  <style><![CDATA[
    .mono {{ font-family: {MONO_FONT}; }}
    .cmd-prompt {{ font-size: 12.5px; font-weight: 700; fill: {theme["accent"]}; }}
    .cmd-text {{ font-size: 12.5px; fill: {theme["text_primary"]}; }}
    .header-meta {{ font-size: 11px; fill: {theme["text_muted"]}; }}
    .sec-title {{ font-size: 10.5px; font-weight: 700; letter-spacing: 1.2px; fill: {theme["text_muted"]}; }}
    .sec-sub {{ font-size: 10px; fill: {theme["text_muted"]}; }}
    .stat-val {{ font-size: 13px; font-weight: 700; fill: {theme["accent_bright"]}; }}
    .stat-lbl {{ font-size: 11px; fill: {theme["text_secondary"]}; }}
    .leg-name {{ font-size: 10.5px; fill: {theme["text_secondary"]}; }}
    .leg-pct {{ font-weight: 700; fill: {theme["text_primary"]}; }}

    .bar-sq {{
      opacity: 0;
      animation: popLight 0.35s ease-out forwards;
    }}
    .waffle-sq {{
      opacity: 0;
      animation: wafflePop 0.38s ease-out forwards;
    }}
    .legend-item {{
      opacity: 0;
      animation: fadeIn 0.45s ease-out forwards;
    }}
    @keyframes popLight {{
      0% {{ opacity: 0; transform: translateY(4px); }}
      100% {{ opacity: 1; transform: translateY(0); }}
    }}
    @keyframes wafflePop {{
      0% {{ opacity: 0; transform: translateY(3px); }}
      100% {{ opacity: 1; transform: translateY(0); }}
    }}
    @keyframes fadeIn {{
      from {{ opacity: 0; }}
      to {{ opacity: 1; }}
    }}
  ]]></style>

  <rect x="0.5" y="0.5" width="{SVG_WIDTH - 1}" height="{height - 1}" rx="14" fill="{theme["card_bg"]}" stroke="{theme["border"]}" stroke-width="1"/>
  {header}

  <!-- Left Section Header -->
  <rect x="26" y="52" width="7" height="7" rx="1.8" fill="{lv[3]}"/>
  <text x="39" y="59.5" class="mono sec-title">ACTIVITY METRICS</text>

  <!-- Stacked Contribution-Square Bars -->
{chr(10).join(bars_svg)}
  <text x="232" y="250" text-anchor="middle" class="mono sec-sub">10-tier contribution blocks · exact counts shown above</text>

  <!-- Center Vertical Divider -->
  <line x1="456" y1="52" x2="456" y2="256" stroke="{theme["divider"]}" stroke-width="1"/>

  <!-- Right Section Header -->
  <rect x="478" y="52" width="7" height="7" rx="1.8" fill="{lv[4]}"/>
  <text x="491" y="59.5" class="mono sec-title">TOP LANGUAGES</text>
  <text x="826" y="59.5" text-anchor="end" class="mono sec-sub">10×10 waffle (100 sq)</text>

  <!-- Waffle Frame & Grid -->
  <rect x="{w_ox - 7}" y="{w_oy - 7}" width="136.5" height="136.5" rx="8" fill="{theme["inner_bg"]}" stroke="{theme["border"]}" stroke-width="1"/>
  <g id="waffle-chart">
    {"".join(waffle_rects)}
  </g>

  <!-- Language Legend Below Waffle -->
{chr(10).join(legend_svg)}
</svg>
"""


# ==============================================================================
# 12. BLOCK 5: STREAK SVG (850 x 214 — 52x7 Heatmap + 3 Streak Metrics)
# ==============================================================================


def build_streak_svg(theme: dict[str, Any], data: dict[str, Any]) -> str:
    height = 214
    lv = theme["levels"]
    weeks: list[list[dict[str, Any]]] = data["weeks"][-52:]
    while len(weeks) < 52:
        weeks.insert(0, [{"date": "", "count": 0, "level": 0} for _ in range(7)])

    # Heatmap geometry: 52 cols x 7 rows, square cell 8.4px, pitch 10.8px
    hm_ox = 48.0
    hm_oy = 78.0
    cell = 8.4
    pitch = 10.8

    # Header right-side Less [][][][][] More legend aligned to x = 828
    legend_x = 744
    legend_squares = "".join(
        f'<rect x="{legend_x + i * 11}" y="15.5" width="8.5" height="8.5" rx="2" fill="{lv[i]}"'
        + (f' stroke="{theme["border"]}" stroke-width="0.7"' if i == 0 else "")
        + "/>"
        for i in range(5)
    )
    header_legend = (
        f'<text x="{legend_x - 6}" y="23.5" text-anchor="end" class="mono header-meta">Less</text>'
        f'{legend_squares}'
        f'<text x="{SVG_WIDTH - 22}" y="23.5" text-anchor="end" class="mono header-meta">More</text>'
    )
    header = render_terminal_header(theme, 'git log --stat --since="1 year ago"', right_extra=header_legend)

    # Month labels along top of heatmap
    month_names = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    month_labels: list[str] = []
    last_month = None
    last_col_drawn = -4
    for w_idx, week in enumerate(weeks):
        first_date = next((d["date"] for d in week if d.get("date")), "")
        if first_date and len(first_date) >= 7:
            m_num = int(first_date[5:7])
            if m_num != last_month:
                # Skip a tiny 1-2 week partial month at col 0 so the full next month (e.g. Jan) displays cleanly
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
                    month_labels.append(
                        f'  <text x="{mx:.1f}" y="68" class="mono hm-lbl">{month_names[m_num - 1]}</text>'
                    )
                    last_col_drawn = w_idx
                last_month = m_num

    # Heatmap cells with horizontal sweep wave on active cells
    cells_svg: list[str] = []
    for w_idx, week in enumerate(weeks):
        for d_idx in range(7):
            day = week[d_idx] if d_idx < len(week) else {"level": 0, "count": 0}
            lvl = max(0, min(4, int(day.get("level", 0))))
            cx = hm_ox + w_idx * pitch
            cy = hm_oy + d_idx * pitch
            if lvl > 0:
                wave_delay = round(w_idx * 0.075 + d_idx * 0.03, 2)
                cells_svg.append(
                    f'<rect x="{cx:.1f}" y="{cy:.1f}" width="{cell}" height="{cell}" rx="2" '
                    f'fill="{lv[lvl]}" class="hm-active" style="animation-delay:{wave_delay}s"/>'
                )
            else:
                cells_svg.append(
                    f'<rect x="{cx:.1f}" y="{cy:.1f}" width="{cell}" height="{cell}" rx="2" fill="{lv[0]}"/>'
                )

    # Weekday labels (Mon=row 1, Wed=row 3, Fri=row 5)
    weekday_svg = (
        f'  <text x="20" y="{hm_oy + 1 * pitch + 7:.1f}" class="mono hm-lbl">Mon</text>\n'
        f'  <text x="20" y="{hm_oy + 3 * pitch + 7:.1f}" class="mono hm-lbl">Wed</text>\n'
        f'  <text x="20" y="{hm_oy + 5 * pitch + 7:.1f}" class="mono hm-lbl">Fri</text>'
    )

    date_span = f"{data.get('date_start', '')} → {data.get('date_end', '')}" if data.get("date_start") else "Last 52 weeks"
    active_days = data.get("active_days", 0)

    # Right column: 3 streak metric cards
    metric_cards = [
        ("TOTAL CONTRIBUTIONS", format_number(data["total_contributions"]), "total", lv[4], 0.2),
        ("CURRENT STREAK", str(data["current_streak"]), "days", lv[3], 0.35),
        ("LONGEST STREAK", str(data["longest_streak"]), "days", lv[2], 0.5),
    ]
    cards_svg: list[str] = []
    for idx, (title, val, unit, dot_col, delay) in enumerate(metric_cards):
        cy = 54 + idx * 49
        cards_svg.append(
            f"""  <g class="metric-card" style="animation-delay:{delay}s">
    <rect x="642" y="{cy}" width="186" height="42" rx="8" fill="{theme["inner_bg"]}" stroke="{theme["border"]}" stroke-width="1"/>
    <rect x="652" y="{cy + 10}" width="6" height="6" rx="1.5" fill="{dot_col}"/>
    <text x="664" y="{cy + 16}" class="mono m-label">{escape(title)}</text>
    <text x="652" y="{cy + 34}" class="mono m-val">{escape(val)} <tspan class="m-unit">{escape(unit)}</tspan></text>
  </g>"""
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{SVG_WIDTH}" height="{height}" viewBox="0 0 {SVG_WIDTH} {height}" fill="none" role="img" aria-label="Contribution Heatmap and Streak">
  <title>Contribution Heatmap &amp; Streak</title>
  <style><![CDATA[
    .mono {{ font-family: {MONO_FONT}; }}
    .cmd-prompt {{ font-size: 12.5px; font-weight: 700; fill: {theme["accent"]}; }}
    .cmd-text {{ font-size: 12.5px; fill: {theme["text_primary"]}; }}
    .header-meta {{ font-size: 10.5px; fill: {theme["text_muted"]}; }}
    .hm-lbl {{ font-size: 9.5px; fill: {theme["text_muted"]}; }}
    .hm-foot {{ font-size: 10px; fill: {theme["text_muted"]}; }}
    .m-label {{ font-size: 9px; font-weight: 700; letter-spacing: 0.8px; fill: {theme["text_muted"]}; }}
    .m-val {{ font-size: 15px; font-weight: 700; fill: {theme["accent_bright"]}; }}
    .m-unit {{ font-size: 10px; font-weight: 400; fill: {theme["text_secondary"]}; }}

    .hm-active {{
      animation: heatSweep 4.8s ease-in-out infinite;
    }}
    .metric-card {{
      opacity: 0;
      animation: cardIn 0.48s ease-out forwards;
    }}
    @keyframes heatSweep {{
      0%, 72%, 100% {{ opacity: 1; }}
      36% {{ opacity: 0.45; }}
    }}
    @keyframes cardIn {{
      0% {{ opacity: 0; transform: translateX(10px); }}
      100% {{ opacity: 1; transform: translateX(0); }}
    }}
  ]]></style>

  <rect x="0.5" y="0.5" width="{SVG_WIDTH - 1}" height="{height - 1}" rx="14" fill="{theme["card_bg"]}" stroke="{theme["border"]}" stroke-width="1"/>
  {header}

  <!-- Month & Weekday Labels -->
{chr(10).join(month_labels)}
{weekday_svg}

  <!-- 52x7 Contribution Matrix -->
  <g id="heatmap-grid">
    {"".join(cells_svg)}
  </g>

  <!-- Heatmap Footer Info -->
  <text x="48" y="184" class="mono hm-foot">{escape(date_span)}</text>
  <text x="607" y="184" text-anchor="end" class="mono hm-foot">{active_days} active days</text>

  <!-- Vertical Divider -->
  <line x1="626" y1="52" x2="626" y2="196" stroke="{theme["divider"]}" stroke-width="1"/>

  <!-- 3 Streak Metric Cards -->
{chr(10).join(cards_svg)}
</svg>
"""


# ==============================================================================
# 13. BLOCK 6: PROJECTS SVG (850 x 308 — $ gh repo list --pinned 2x2 Grid)
# ==============================================================================


def build_projects_svg(theme: dict[str, Any], data: dict[str, Any]) -> str:
    height = 308
    lv = theme["levels"]
    projects = data["projects"][:4]
    while len(projects) < 4:
        projects.append(PROFILE["fallback_projects"][len(projects)])

    pad_x = 24
    gap_x = 16
    gap_y = 14
    card_w = (SVG_WIDTH - 2 * pad_x - gap_x) / 2  # 393.0
    card_h = 94
    start_y = 54
    strip_colors = [lv[4], lv[3], lv[2], lv[4]]

    cards_svg: list[str] = []
    for idx, proj in enumerate(projects):
        r = idx // 2
        c = idx % 2
        cx = pad_x + c * (card_w + gap_x)
        cy = start_y + r * (card_h + gap_y)
        delay = round(0.12 + idx * 0.12, 2)
        strip_col = strip_colors[idx % len(strip_colors)]

        name = truncate_text(proj["name"], 24)
        desc_lines = wrap_two_lines(proj.get("description") or "Open-source project on GitHub.", width=50)
        tag = truncate_text(proj.get("tag") or "Code", 18)
        stars_str = format_number(int(proj.get("stars", 0)))
        star_text_x = cx + card_w - 14
        star_icon_x = star_text_x - len(stars_str) * 7.2 - 16

        desc_svg = f'<text x="{cx + 26:.1f}" y="{cy + 47:.1f}" class="mono p-desc">{escape(desc_lines[0])}</text>'
        if len(desc_lines) > 1:
            desc_svg += f'\n    <text x="{cx + 26:.1f}" y="{cy + 62:.1f}" class="mono p-desc">{escape(desc_lines[1])}</text>'

        # Mini contribution activity indicator in bottom-right of project card
        mini_sq = "".join(
            f'<rect x="{cx + card_w - 46 + s * 8:.1f}" y="{cy + card_h - 19:.1f}" width="6" height="6" rx="1.5" fill="{lv[(s + idx) % 4 + 1]}"/>'
            for s in range(4)
        )

        # Tag pill width
        tag_w = len(tag) * 6.5 + 24

        cards_svg.append(
            f"""  <g class="proj-card" style="animation-delay:{delay}s">
    <rect x="{cx:.1f}" y="{cy:.1f}" width="{card_w:.1f}" height="{card_h}" rx="10" fill="{theme["inner_bg"]}" stroke="{theme["border"]}" stroke-width="1"/>
    <rect x="{cx + 12:.1f}" y="{cy + 14:.1f}" width="4" height="{card_h - 28}" rx="2" fill="{strip_col}"/>
    <!-- Pure inline repo book icon -->
    <g transform="translate({cx + 25:.1f}, {cy + 14:.1f})">
      <path d="M2 2.2C2 1.5 2.5 1 3.2 1H11.5V12.5H3.2C2.5 12.5 2 12 2 11.3V2.2Z" fill="none" stroke="{theme["accent"]}" stroke-width="1.35"/>
      <line x1="4.5" y1="4.2" x2="9.2" y2="4.2" stroke="{lv[4]}" stroke-width="1.2" stroke-linecap="round"/>
      <line x1="4.5" y1="7.0" x2="8.2" y2="7.0" stroke="{lv[3]}" stroke-width="1.2" stroke-linecap="round"/>
    </g>
    <text x="{cx + 43:.1f}" y="{cy + 25.5:.1f}" class="mono p-name">{escape(name)}</text>
    <!-- Pure inline star icon + count -->
    <g transform="translate({star_icon_x:.1f}, {cy + 14.5:.1f})">
      <polygon points="6,0.8 7.6,4.2 11.3,4.7 8.6,7.3 9.3,11 6,9.2 2.7,11 3.4,7.3 0.7,4.7 4.4,4.2" fill="{lv[4]}"/>
    </g>
    <text x="{star_text_x:.1f}" y="{cy + 24.5:.1f}" text-anchor="end" class="mono p-stars">{escape(stars_str)}</text>
    {desc_svg}
    <!-- Tech Tag Pill -->
    <rect x="{cx + 26:.1f}" y="{cy + card_h - 24:.1f}" width="{tag_w:.1f}" height="17" rx="4.5" fill="{theme["badge_bg"]}" stroke="{theme["border"]}" stroke-width="0.8"/>
    <rect x="{cx + 32:.1f}" y="{cy + card_h - 18.5:.1f}" width="6" height="6" rx="1.5" fill="{strip_col}"/>
    <text x="{cx + 43:.1f}" y="{cy + card_h - 12.2:.1f}" class="mono p-tag">{escape(tag)}</text>
    {mini_sq}
  </g>"""
        )

    # Bottom terminal footer bar (git push origin main)
    today_utc = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d UTC")
    push_squares = "".join(
        f'<rect x="{224 + i * 11}" y="284" width="7.5" height="7.5" rx="1.8" fill="{lv[i]}" class="push-sq" style="animation-delay:{round(i * 0.16, 2)}s"/>'
        for i in range(5)
    )

    header = render_terminal_header(theme, "gh repo list --pinned --limit 4", "4 featured")

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{SVG_WIDTH}" height="{height}" viewBox="0 0 {SVG_WIDTH} {height}" fill="none" role="img" aria-label="Featured Projects">
  <title>Featured Projects — gh repo list --pinned</title>
  <style><![CDATA[
    .mono {{ font-family: {MONO_FONT}; }}
    .cmd-prompt {{ font-size: 12.5px; font-weight: 700; fill: {theme["accent"]}; }}
    .cmd-text {{ font-size: 12.5px; fill: {theme["text_primary"]}; }}
    .header-meta {{ font-size: 11px; fill: {theme["text_muted"]}; }}
    .p-name {{ font-size: 13.5px; font-weight: 700; fill: {theme["accent_bright"]}; }}
    .p-stars {{ font-size: 11.5px; font-weight: 600; fill: {theme["text_secondary"]}; }}
    .p-desc {{ font-size: 11px; fill: {theme["text_secondary"]}; }}
    .p-tag {{ font-size: 10px; font-weight: 600; fill: {theme["badge_text"]}; }}
    .foot-cmd {{ font-size: 11.5px; fill: {theme["text_primary"]}; }}
    .foot-meta {{ font-size: 10.5px; fill: {theme["text_muted"]}; }}

    .proj-card {{
      opacity: 0;
      animation: cardRise 0.5s cubic-bezier(0.22, 1, 0.36, 1) forwards;
    }}
    .push-sq {{
      animation: pushWave 1.6s ease-in-out infinite;
    }}
    .foot-cursor {{
      animation: blink 1.05s steps(2, start) infinite;
    }}
    @keyframes cardRise {{
      0% {{ opacity: 0; transform: translateY(10px); }}
      100% {{ opacity: 1; transform: translateY(0); }}
    }}
    @keyframes pushWave {{
      0%, 100% {{ opacity: 0.35; }}
      50% {{ opacity: 1; }}
    }}
    @keyframes blink {{
      0%, 49% {{ opacity: 1; }}
      50%, 100% {{ opacity: 0; }}
    }}
  ]]></style>

  <rect x="0.5" y="0.5" width="{SVG_WIDTH - 1}" height="{height - 1}" rx="14" fill="{theme["card_bg"]}" stroke="{theme["border"]}" stroke-width="1"/>
  {header}

  <!-- 2x2 Featured Projects Grid -->
{chr(10).join(cards_svg)}

  <!-- Bottom Terminal Footer -->
  <path d="M0.5 268 H{SVG_WIDTH - 0.5} V{height - 14} Q{SVG_WIDTH - 0.5} {height - 0.5} {SVG_WIDTH - 14} {height - 0.5} H14 Q0.5 {height - 0.5} 0.5 {height - 14} Z" fill="{theme["header_bg"]}"/>
  <line x1="0.5" y1="268" x2="{SVG_WIDTH - 0.5}" y2="268" stroke="{theme["divider"]}" stroke-width="1"/>
  <text x="24" y="291.5" class="mono cmd-prompt">$</text>
  <text x="37" y="291.5" class="mono foot-cmd">git push origin main</text>
  {push_squares}
  <text x="288" y="291.5" class="mono foot-meta">up-to-date</text>
  <text x="{SVG_WIDTH - 38}" y="291.5" text-anchor="end" class="mono foot-meta">synced {escape(today_utc)}</text>
  <rect x="{SVG_WIDTH - 30}" y="282.5" width="7" height="11" rx="1.8" fill="{lv[4]}" class="foot-cursor"/>
</svg>
"""


# ==============================================================================
# 14. MAIN ENTRYPOINT
# ==============================================================================


def main() -> int:
    repo_root = Path(__file__).resolve().parent.parent
    assets_dir = repo_root / "assets"
    assets_dir.mkdir(parents=True, exist_ok=True)

    palette_set = THEMES[ACTIVE_THEME]
    username = PROFILE["username"]
    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")

    print(f"[info] Generating Contribution-Square SVGs for @{username} (theme: {ACTIVE_THEME})...")
    data = fetch_github_data(username, token)

    generated: list[Path] = []
    for mode in ("dark", "light"):
        theme = palette_set[mode]
        avatar_matrix, used_real = load_avatar_matrix(repo_root, mode)
        if mode == "dark":
            src_msg = "avatar image" if used_real else "crafted 26x26 fallback pattern"
            print(f"[info] Hero avatar source: {src_msg}")

        svgs = {
            "hero": build_hero_svg(theme, mode, avatar_matrix, used_real),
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

    print(f"[ok] Generated {len(generated)} SVG files in {assets_dir}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
