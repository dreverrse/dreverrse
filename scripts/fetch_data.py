#!/usr/bin/env python3
"""Fetch real-time weather (Open-Meteo) and live GitHub activity/profile data.

Pure Python 3 standard library — zero external dependencies.
Supports authenticated GitHub GraphQL (best inside GitHub Actions with GITHUB_TOKEN)
with automatic fallback to GitHub REST API + public contributions calendar.
"""

from __future__ import annotations

import base64
import json
import os
import re
import urllib.error
import urllib.parse
import urllib.request
from datetime import date, datetime, timedelta, timezone
from typing import Any

try:
    from zoneinfo import ZoneInfo
except ImportError:  # pragma: no cover
    ZoneInfo = None  # type: ignore


USER_AGENT = "semarang-live-github-readme/1.0"

# GitHub official-ish language colors
LANGUAGE_COLORS: dict[str, str] = {
    "Kotlin": "#A97BFF",
    "Dart": "#00B4AB",
    "Rust": "#DEA584",
    "Python": "#3572A5",
    "JavaScript": "#F1E05A",
    "TypeScript": "#3178C6",
    "Go": "#00ADD8",
    "C": "#555555",
    "C++": "#F34B7D",
    "C#": "#178600",
    "Java": "#B07219",
    "HTML": "#E34C26",
    "CSS": "#663399",
    "Shell": "#89E051",
    "Vue": "#41B883",
    "Svelte": "#FF3E00",
    "Swift": "#F05138",
    "PHP": "#4F5D95",
    "Ruby": "#701516",
    "Lua": "#000080",
    "Zig": "#EC915C",
    "Nix": "#7E7EFF",
    "SCSS": "#C6538C",
    "Dockerfile": "#384D54",
    "Makefile": "#427819",
}

WMO_WEATHER_MAP: dict[int, tuple[str, str]] = {
    0: ("Clear Sky", "clear"),
    1: ("Mainly Clear", "clear"),
    2: ("Partly Cloudy", "partly_cloudy"),
    3: ("Overcast", "cloudy"),
    45: ("Foggy", "fog"),
    48: ("Rime Fog", "fog"),
    51: ("Light Drizzle", "drizzle"),
    53: ("Drizzle", "drizzle"),
    55: ("Dense Drizzle", "drizzle"),
    56: ("Freezing Drizzle", "drizzle"),
    57: ("Heavy Drizzle", "drizzle"),
    61: ("Light Rain", "rain"),
    63: ("Rain", "rain"),
    65: ("Heavy Rain", "rain"),
    66: ("Freezing Rain", "rain"),
    67: ("Heavy Rain", "rain"),
    71: ("Light Snow", "snow"),
    73: ("Snow", "snow"),
    75: ("Heavy Snow", "snow"),
    77: ("Snow Grains", "snow"),
    80: ("Rain Showers", "rain"),
    81: ("Mod. Showers", "rain"),
    82: ("Heavy Showers", "rain"),
    85: ("Snow Showers", "snow"),
    86: ("Heavy Snow", "snow"),
    95: ("Thunderstorm", "thunderstorm"),
    96: ("Storm + Hail", "thunderstorm"),
    99: ("Severe Storm", "thunderstorm"),
}


def http_get_bytes(url: str, headers: dict[str, str] | None = None, timeout: int = 12) -> bytes:
    req_headers = {"User-Agent": USER_AGENT}
    if headers:
        req_headers.update(headers)
    req = urllib.request.Request(url, headers=req_headers)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()


def http_get_json(url: str, headers: dict[str, str] | None = None, timeout: int = 12) -> Any:
    raw = http_get_bytes(url, headers=headers, timeout=timeout)
    return json.loads(raw.decode("utf-8"))


def http_post_json(url: str, payload: dict[str, Any], headers: dict[str, str] | None = None, timeout: int = 15) -> Any:
    req_headers = {"User-Agent": USER_AGENT, "Content-Type": "application/json"}
    if headers:
        req_headers.update(headers)
    body = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=body, headers=req_headers, method="POST")
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def get_local_now(tz_name: str) -> datetime:
    if ZoneInfo is not None:
        try:
            return datetime.now(ZoneInfo(tz_name))
        except Exception:
            pass
    return datetime.now(timezone(timedelta(hours=7)))


def determine_sky_phase(now_local: datetime, sunrise_hhmm: str | None, sunset_hhmm: str | None, is_day_flag: int | None) -> str:
    minutes = now_local.hour * 60 + now_local.minute

    def parse_hhmm(val: str | None, default_min: int) -> int:
        if not val:
            return default_min
        m = re.search(r"(\d{2}):(\d{2})", val)
        if not m:
            return default_min
        return int(m.group(1)) * 60 + int(m.group(2))

    sunrise = parse_hhmm(sunrise_hhmm, 5 * 60 + 35)
    sunset = parse_hhmm(sunset_hhmm, 17 * 60 + 45)

    if sunrise - 35 <= minutes < sunrise + 40:
        return "dawn"
    if sunrise + 40 <= minutes < sunrise + 180:
        return "morning"
    if sunrise + 180 <= minutes < sunset - 55:
        return "day"
    if sunset - 55 <= minutes < sunset + 15:
        return "sunset"
    if sunset + 15 <= minutes < sunset + 50:
        return "dusk"
    if is_day_flag == 1 and sunrise <= minutes <= sunset:
        return "day"
    return "night"


def fetch_weather(config: dict[str, Any]) -> dict[str, Any]:
    lat = config.get("latitude", -6.9667)
    lon = config.get("longitude", 110.4167)
    tz_name = config.get("timezone", "Asia/Jakarta")
    tz_label = config.get("tz_label", "WIB")
    city = config.get("city", "Semarang")

    now_local = get_local_now(tz_name)
    params = urllib.parse.urlencode(
        {
            "latitude": lat,
            "longitude": lon,
            "current": "temperature_2m,relative_humidity_2m,apparent_temperature,is_day,precipitation,rain,weather_code,cloud_cover,wind_speed_10m",
            "daily": "sunrise,sunset",
            "timezone": tz_name,
            "forecast_days": 1,
        }
    )
    url = f"https://api.open-meteo.com/v1/forecast?{params}"

    try:
        data = http_get_json(url, timeout=12)
        cur = data.get("current", {})
        daily = data.get("daily", {})
        code = int(cur.get("weather_code", 0))
        label, condition = WMO_WEATHER_MAP.get(code, ("Clear Sky", "clear"))
        sunrise = (daily.get("sunrise") or [None])[0]
        sunset = (daily.get("sunset") or [None])[0]
        is_day = int(cur.get("is_day", 1 if 6 <= now_local.hour < 18 else 0))
        sky_phase = determine_sky_phase(now_local, sunrise, sunset, is_day)
        return {
            "city": city,
            "temp_c": round(float(cur.get("temperature_2m", 28.0)), 1),
            "feels_like_c": round(float(cur.get("apparent_temperature", 30.0)), 1),
            "humidity": int(cur.get("relative_humidity_2m", 75)),
            "wind_kmh": round(float(cur.get("wind_speed_10m", 8.0)), 1),
            "cloud_cover": int(cur.get("cloud_cover", 25)),
            "weather_code": code,
            "label": label,
            "condition": condition,
            "is_day": bool(is_day),
            "sky_phase": sky_phase,
            "local_time": now_local.strftime("%H:%M"),
            "local_hour": now_local.hour,
            "local_minute": now_local.minute,
            "local_date": now_local.strftime("%d %b %Y"),
            "tz_label": tz_label,
            "sunrise": sunrise,
            "sunset": sunset,
            "ok": True,
        }
    except Exception as exc:
        print(f"[warn] Open-Meteo fetch failed, using fallback: {exc}")
        is_day = 6 <= now_local.hour < 18
        return {
            "city": city,
            "temp_c": 27.5,
            "feels_like_c": 30.0,
            "humidity": 80,
            "wind_kmh": 7.0,
            "cloud_cover": 40,
            "weather_code": 2,
            "label": "Partly Cloudy",
            "condition": "partly_cloudy",
            "is_day": is_day,
            "sky_phase": "day" if is_day else "night",
            "local_time": now_local.strftime("%H:%M"),
            "local_hour": now_local.hour,
            "local_minute": now_local.minute,
            "local_date": now_local.strftime("%d %b %Y"),
            "tz_label": tz_label,
            "sunrise": None,
            "sunset": None,
            "ok": False,
        }


def compute_streaks(days: list[dict[str, Any]]) -> tuple[int, int]:
    """Compute (current_streak, best_streak) from sorted list of {'date': 'YYYY-MM-DD', 'count': int}."""
    if not days:
        return 0, 0

    best = 0
    run = 0
    for d in days:
        if d.get("count", 0) > 0:
            run += 1
            if run > best:
                best = run
        else:
            run = 0

    # Current streak: count backwards from today (allowing today to be 0 if yesterday > 0)
    current = 0
    idx = len(days) - 1
    if idx >= 0 and days[idx].get("count", 0) == 0:
        idx -= 1
    while idx >= 0 and days[idx].get("count", 0) > 0:
        current += 1
        idx -= 1

    return current, best


def fetch_public_contributions(username: str) -> dict[str, Any]:
    """Fetch public GitHub contributions calendar HTML without requiring an auth token."""
    url = f"https://github.com/users/{urllib.parse.quote(username)}/contributions"
    try:
        html_text = http_get_bytes(url, timeout=12).decode("utf-8", errors="replace")
        # Extract total contributions header
        total_match = re.search(r"([\d,]+)\s+contributions?\s+in\s+the\s+last\s+year", html_text, re.I)
        total_year = int(total_match.group(1).replace(",", "")) if total_match else 0

        # Extract daily cells: data-date="YYYY-MM-DD" and data-level="0..4"
        cell_pattern = re.compile(
            r'data-date="(\d{4}-\d{2}-\d{2})"[^>]*data-level="(\d)"|data-level="(\d)"[^>]*data-date="(\d{4}-\d{2}-\d{2})"'
        )
        # Also parse tooltips for exact counts if present: "3 contributions on January 5th."
        day_map: dict[str, dict[str, Any]] = {}
        for m in cell_pattern.finditer(html_text):
            dt = m.group(1) or m.group(4)
            lvl = int(m.group(2) or m.group(3))
            day_map[dt] = {"date": dt, "level": lvl, "count": lvl}

        # Try matching exact counts via tool-tip tags linked by id
        id_to_date = dict(
            re.findall(r'id="(contribution-day-component-\d+-\d+)"[^>]*data-date="(\d{4}-\d{2}-\d{2})"', html_text)
        )
        if not id_to_date:
            id_to_date = {
                cid: dt
                for dt, cid in re.findall(
                    r'data-date="(\d{4}-\d{2}-\d{2})"[^>]*id="(contribution-day-component-\d+-\d+)"', html_text
                )
            }
        for cid, tip in re.findall(r'for="(contribution-day-component-\d+-\d+)"[^>]*>([^<]+)<', html_text):
            dt = id_to_date.get(cid)
            if dt and dt in day_map:
                cm = re.search(r"(\d+)\s+contribution", tip)
                if cm:
                    day_map[dt]["count"] = int(cm.group(1))
                elif "No contributions" in tip:
                    day_map[dt]["count"] = 0

        days = [day_map[k] for k in sorted(day_map.keys())]
        if not total_year and days:
            total_year = sum(d["count"] for d in days)
        cur_streak, best_streak = compute_streaks(days)
        return {
            "days": days,
            "total_year": total_year,
            "current_streak": cur_streak,
            "best_streak": best_streak,
        }
    except Exception as exc:
        print(f"[warn] Public contributions fetch failed: {exc}")
        return {"days": [], "total_year": 0, "current_streak": 0, "best_streak": 0}


def fetch_avatar_data_uri(avatar_url: str | None) -> str | None:
    if not avatar_url:
        return None
    sep = "&" if "?" in avatar_url else "?"
    sized_url = f"{avatar_url}{sep}s=120"
    try:
        raw = http_get_bytes(sized_url, timeout=10)
        mime = "image/png" if raw[:8] == b"\x89PNG\r\n\x1a\n" else "image/jpeg"
        b64 = base64.b64encode(raw).decode("ascii")
        return f"data:{mime};base64,{b64}"
    except Exception as exc:
        print(f"[warn] Avatar download failed: {exc}")
        return None


def relative_time(iso_str: str | None) -> str:
    if not iso_str:
        return ""
    try:
        dt = datetime.fromisoformat(iso_str.replace("Z", "+00:00"))
        delta = datetime.now(timezone.utc) - dt
        secs = max(0, int(delta.total_seconds()))
        if secs < 60:
            return f"{secs}s"
        if secs < 3600:
            return f"{secs // 60}m"
        if secs < 86400:
            return f"{secs // 3600}h"
        if secs < 86400 * 30:
            return f"{secs // 86400}d"
        return f"{secs // (86400 * 30)}mo"
    except Exception:
        return ""


def hours_since(iso_str: str | None) -> float:
    if not iso_str:
        return 9999.0
    try:
        dt = datetime.fromisoformat(iso_str.replace("Z", "+00:00"))
        delta = datetime.now(timezone.utc) - dt
        return max(0.0, delta.total_seconds() / 3600.0)
    except Exception:
        return 9999.0


GRAPHQL_QUERY = """
query($login: String!) {
  user(login: $login) {
    login
    name
    bio
    location
    avatarUrl(size: 120)
    websiteUrl
    twitterUsername
    followers { totalCount }
    following { totalCount }
    pullRequests { totalCount }
    issues { totalCount }
    contributionsCollection {
      totalCommitContributions
      restrictedContributionsCount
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
    pinnedItems(first: 4, types: REPOSITORY) {
      nodes {
        ... on Repository {
          name
          description
          stargazerCount
          forkCount
          pushedAt
          url
          primaryLanguage { name color }
        }
      }
    }
    repositories(first: 30, ownerAffiliations: OWNER, isFork: false, privacy: PUBLIC, orderBy: {field: PUSHED_AT, direction: DESC}) {
      totalCount
      nodes {
        name
        description
        stargazerCount
        forkCount
        pushedAt
        url
        primaryLanguage { name color }
        languages(first: 6, orderBy: {field: SIZE, direction: DESC}) {
          edges {
            size
            node { name color }
          }
        }
        defaultBranchRef {
          target {
            ... on Commit {
              history(first: 5) {
                nodes {
                  oid
                  messageHeadline
                  committedDate
                }
              }
            }
          }
        }
      }
    }
  }
}
"""

LEVEL_MAP = {
    "NONE": 0,
    "FIRST_QUARTILE": 1,
    "SECOND_QUARTILE": 2,
    "THIRD_QUARTILE": 3,
    "FOURTH_QUARTILE": 4,
}


def fetch_github_graphql(username: str, token: str, exclude_repos: set[str], featured_names: list[str]) -> dict[str, Any] | None:
    try:
        resp = http_post_json(
            "https://api.github.com/graphql",
            {"query": GRAPHQL_QUERY, "variables": {"login": username}},
            headers={"Authorization": f"bearer {token}"},
            timeout=15,
        )
        if resp.get("errors") or not resp.get("data", {}).get("user"):
            print(f"[warn] GraphQL error: {resp.get('errors')}")
            return None

        u = resp["data"]["user"]
        cc = u.get("contributionsCollection") or {}
        cal = cc.get("contributionCalendar") or {}

        days: list[dict[str, Any]] = []
        for w in cal.get("weeks", []):
            for d in w.get("contributionDays", []):
                days.append(
                    {
                        "date": d["date"],
                        "count": int(d.get("contributionCount", 0)),
                        "level": LEVEL_MAP.get(d.get("contributionLevel", "NONE"), 0),
                    }
                )
        cur_streak, best_streak = compute_streaks(days)

        repo_nodes = u.get("repositories", {}).get("nodes") or []
        total_stars = sum(int(r.get("stargazerCount", 0)) for r in repo_nodes if r)

        # Aggregate languages by bytes
        lang_bytes: dict[str, int] = {}
        lang_colors: dict[str, str] = {}
        commits: list[dict[str, Any]] = []

        for r in repo_nodes:
            if not r:
                continue
            rname = r["name"]
            for edge in (r.get("languages") or {}).get("edges") or []:
                lname = edge["node"]["name"]
                lcolor = edge["node"].get("color") or LANGUAGE_COLORS.get(lname, "#79C0FF")
                lang_bytes[lname] = lang_bytes.get(lname, 0) + int(edge.get("size", 0))
                lang_colors[lname] = lcolor

            if rname.lower() in exclude_repos:
                continue

            hist = (
                ((r.get("defaultBranchRef") or {}).get("target") or {}).get("history") or {}
            ).get("nodes") or []
            for c in hist:
                msg = (c.get("messageHeadline") or "").strip()
                if not msg or msg.lower().startswith("merge "):
                    continue
                commits.append(
                    {
                        "repo": rname,
                        "sha": (c.get("oid") or "")[:7],
                        "message": msg,
                        "date": c.get("committedDate") or "",
                        "ago": relative_time(c.get("committedDate")),
                    }
                )

        commits.sort(key=lambda x: x["date"], reverse=True)
        commits = commits[:12]

        total_bytes = sum(lang_bytes.values()) or 1
        languages = [
            {
                "name": name,
                "color": lang_colors.get(name, LANGUAGE_COLORS.get(name, "#79C0FF")),
                "pct": round(sz * 100.0 / total_bytes, 1),
                "bytes": sz,
            }
            for name, sz in sorted(lang_bytes.items(), key=lambda kv: kv[1], reverse=True)[:8]
        ]

        # Select featured projects (config override -> pinned -> most active/starred non-profile repos)
        projects = select_featured_projects(
            repo_nodes=repo_nodes,
            pinned_nodes=(u.get("pinnedItems") or {}).get("nodes") or [],
            exclude_repos=exclude_repos,
            featured_names=featured_names,
            is_graphql=True,
        )

        total_commits = int(cc.get("totalCommitContributions", 0)) + int(cc.get("restrictedContributionsCount", 0))
        if total_commits == 0:
            total_commits = int(cal.get("totalContributions", 0))

        return {
            "login": u["login"],
            "name": u.get("name") or u["login"],
            "bio": u.get("bio") or "",
            "location": u.get("location") or "",
            "avatar_url": u.get("avatarUrl"),
            "avatar_data_uri": fetch_avatar_data_uri(u.get("avatarUrl")),
            "followers": int((u.get("followers") or {}).get("totalCount", 0)),
            "following": int((u.get("following") or {}).get("totalCount", 0)),
            "public_repos": int((u.get("repositories") or {}).get("totalCount", len(repo_nodes))),
            "total_stars": total_stars,
            "total_prs": int((u.get("pullRequests") or {}).get("totalCount", 0)),
            "total_commits": total_commits,
            "total_contributions": int(cal.get("totalContributions", 0)),
            "current_streak": cur_streak,
            "best_streak": best_streak,
            "contribution_days": days,
            "languages": languages,
            "commits": commits,
            "projects": projects,
            "source": "graphql",
        }
    except Exception as exc:
        print(f"[warn] GraphQL fetch failed, falling back to REST: {exc}")
        return None


def select_featured_projects(
    repo_nodes: list[dict[str, Any]],
    pinned_nodes: list[dict[str, Any]],
    exclude_repos: set[str],
    featured_names: list[str],
    is_graphql: bool,
) -> list[dict[str, Any]]:
    def normalize(r: dict[str, Any]) -> dict[str, Any]:
        if is_graphql:
            pl = r.get("primaryLanguage") or {}
            lang_name = pl.get("name") or "Code"
            lang_color = pl.get("color") or LANGUAGE_COLORS.get(lang_name, "#58A6FF")
            return {
                "name": r["name"],
                "description": r.get("description") or "Active project repository",
                "stars": int(r.get("stargazerCount", 0)),
                "forks": int(r.get("forkCount", 0)),
                "language": lang_name,
                "language_color": lang_color,
                "pushed_at": r.get("pushedAt") or "",
                "ago": relative_time(r.get("pushedAt")),
            }
        lang_name = r.get("language") or "Code"
        return {
            "name": r["name"],
            "description": r.get("description") or "Active project repository",
            "stars": int(r.get("stargazers_count", 0)),
            "forks": int(r.get("forks_count", 0)),
            "language": lang_name,
            "language_color": LANGUAGE_COLORS.get(lang_name, "#58A6FF"),
            "pushed_at": r.get("pushed_at") or "",
            "ago": relative_time(r.get("pushed_at")),
        }

    chosen: list[dict[str, Any]] = []
    seen: set[str] = set()

    by_name = {r["name"].lower(): r for r in repo_nodes if r and r.get("name")}
    for fname in featured_names:
        r = by_name.get(fname.lower())
        if r and r["name"].lower() not in seen:
            chosen.append(normalize(r))
            seen.add(r["name"].lower())

    for p in pinned_nodes:
        if not p or not p.get("name"):
            continue
        key = p["name"].lower()
        if key not in seen and key not in exclude_repos and len(chosen) < 4:
            chosen.append(normalize(p))
            seen.add(key)

    # Prefer repos with descriptions and stars, then recently pushed
    def repo_score(r: dict[str, Any]) -> tuple[int, int, str]:
        stars = int(r.get("stargazerCount" if is_graphql else "stargazers_count", 0))
        has_desc = 1 if (r.get("description") or "").strip() else 0
        pushed = r.get("pushedAt" if is_graphql else "pushed_at") or ""
        return (1 if stars > 0 else 0, has_desc, pushed)

    for r in sorted([x for x in repo_nodes if x], key=repo_score, reverse=True):
        key = r["name"].lower()
        if key in seen or key in exclude_repos:
            continue
        chosen.append(normalize(r))
        seen.add(key)
        if len(chosen) >= 4:
            break

    return chosen[:4]


def fetch_github_rest(username: str, token: str | None, exclude_repos: set[str], featured_names: list[str]) -> dict[str, Any]:
    headers: dict[str, str] = {"Accept": "application/vnd.github+json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"

    user = http_get_json(f"https://api.github.com/users/{urllib.parse.quote(username)}", headers=headers)
    repos = http_get_json(
        f"https://api.github.com/users/{urllib.parse.quote(username)}/repos?sort=pushed&per_page=30&type=owner",
        headers=headers,
    )
    if not isinstance(repos, list):
        repos = []

    own_repos = [r for r in repos if not r.get("fork")]
    total_stars = sum(int(r.get("stargazers_count", 0)) for r in own_repos)

    # Count languages across owned repos (balanced by repo count + capped size so asset repos don't dominate)
    lang_weights: dict[str, int] = {}
    for r in own_repos:
        lang = r.get("language")
        if lang:
            capped = min(max(20, int(r.get("size", 20))), 2500)
            lang_weights[lang] = lang_weights.get(lang, 0) + 150 + int(capped ** 0.65)

    total_w = sum(lang_weights.values()) or 1
    languages = [
        {
            "name": name,
            "color": LANGUAGE_COLORS.get(name, "#79C0FF"),
            "pct": round(w * 100.0 / total_w, 1),
            "bytes": w,
        }
        for name, w in sorted(lang_weights.items(), key=lambda kv: kv[1], reverse=True)[:8]
    ]

    # Fetch recent commits from top 6 recently pushed non-profile repos
    commits: list[dict[str, Any]] = []
    candidate_repos = [r for r in own_repos if r.get("name", "").lower() not in exclude_repos][:6]
    for r in candidate_repos:
        rname = r["name"]
        try:
            clist = http_get_json(
                f"https://api.github.com/repos/{urllib.parse.quote(username)}/{urllib.parse.quote(rname)}/commits?per_page=4",
                headers=headers,
                timeout=10,
            )
            if isinstance(clist, list):
                for c in clist:
                    cobj = c.get("commit") or {}
                    msg = (cobj.get("message") or "").splitlines()[0].strip()
                    if not msg or msg.lower().startswith("merge "):
                        continue
                    cdate = ((cobj.get("author") or {}).get("date")) or ((cobj.get("committer") or {}).get("date")) or ""
                    commits.append(
                        {
                            "repo": rname,
                            "sha": (c.get("sha") or "")[:7],
                            "message": msg,
                            "date": cdate,
                            "ago": relative_time(cdate),
                        }
                    )
        except Exception:
            continue

    commits.sort(key=lambda x: x["date"], reverse=True)
    commits = commits[:12]

    contrib = fetch_public_contributions(username)
    projects = select_featured_projects(
        repo_nodes=own_repos,
        pinned_nodes=[],
        exclude_repos=exclude_repos,
        featured_names=featured_names,
        is_graphql=False,
    )

    return {
        "login": user.get("login") or username,
        "name": user.get("name") or username,
        "bio": user.get("bio") or "",
        "location": user.get("location") or "",
        "avatar_url": user.get("avatar_url"),
        "avatar_data_uri": fetch_avatar_data_uri(user.get("avatar_url")),
        "followers": int(user.get("followers", 0)),
        "following": int(user.get("following", 0)),
        "public_repos": int(user.get("public_repos", len(own_repos))),
        "total_stars": total_stars,
        "total_prs": 0,
        "total_commits": contrib["total_year"],
        "total_contributions": contrib["total_year"],
        "current_streak": contrib["current_streak"],
        "best_streak": contrib["best_streak"],
        "contribution_days": contrib["days"],
        "languages": languages,
        "commits": commits,
        "projects": projects,
        "source": "rest+public",
    }


def fetch_all_data(config: dict[str, Any]) -> dict[str, Any]:
    username = (
        os.environ.get("GITHUB_USERNAME")
        or os.environ.get("GITHUB_REPOSITORY_OWNER")
        or config.get("username")
        or "dreverrse"
    ).strip()
    token = (
        os.environ.get("PROFILE_TOKEN")
        or os.environ.get("GITHUB_TOKEN")
        or os.environ.get("GH_TOKEN")
        or ""
    ).strip()

    exclude_repos = {username.lower()} | {r.lower() for r in config.get("exclude_repos", [])}
    featured_names = list(config.get("featured_repos", []))

    weather = fetch_weather(config)

    gh: dict[str, Any] | None = None
    if token:
        gh = fetch_github_graphql(username, token, exclude_repos, featured_names)
    if gh is None:
        try:
            gh = fetch_github_rest(username, token or None, exclude_repos, featured_names)
        except Exception as exc:
            print(f"[warn] GitHub REST fetch failed, using minimal fallback: {exc}")
            gh = {
                "login": username,
                "name": config.get("display_name_override") or username,
                "bio": config.get("bio_override") or "Building cool stuff.",
                "location": config.get("city", "Semarang"),
                "avatar_url": None,
                "avatar_data_uri": None,
                "followers": 0,
                "following": 0,
                "public_repos": 0,
                "total_stars": 0,
                "total_prs": 0,
                "total_commits": 0,
                "total_contributions": 0,
                "current_streak": 0,
                "best_streak": 0,
                "contribution_days": [],
                "languages": [
                    {"name": "Kotlin", "color": "#A97BFF", "pct": 32.0, "bytes": 320},
                    {"name": "Dart", "color": "#00B4AB", "pct": 26.0, "bytes": 260},
                    {"name": "Rust", "color": "#DEA584", "pct": 20.0, "bytes": 200},
                    {"name": "TypeScript", "color": "#3178C6", "pct": 14.0, "bytes": 140},
                    {"name": "Python", "color": "#3572A5", "pct": 8.0, "bytes": 80},
                ],
                "commits": [
                    {"repo": "workspace", "sha": "init001", "message": "waiting for next live push...", "date": "", "ago": "now"}
                ],
                "projects": [],
                "source": "fallback",
            }

    # Determine coding activity status & cat mood
    latest_commit_hours = hours_since(gh["commits"][0]["date"]) if gh["commits"] else 9999.0
    if latest_commit_hours <= 6.0:
        coding_status = "CODING LIVE"
        status_color = "#3FB950"
    elif latest_commit_hours <= 36.0:
        coding_status = "ACTIVE TODAY"
        status_color = "#58A6FF"
    else:
        coding_status = "AFK / CHILL"
        status_color = "#D29922"

    # Cat is sleeping late at night (22:00-06:00) unless coding live in the last 3 hours,
    # or awake & blinking during daytime / active coding!
    local_hr = weather["local_hour"]
    is_late_night = local_hr >= 22 or local_hr < 6
    cat_sleeping = is_late_night and latest_commit_hours > 3.0

    return {
        "config": config,
        "weather": weather,
        "github": gh,
        "coding_status": coding_status,
        "status_color": status_color,
        "latest_commit_hours": round(latest_commit_hours, 1),
        "cat_sleeping": cat_sleeping,
        "generated_at": f"{weather['local_date']} · {weather['local_time']} {weather['tz_label']}",
    }


if __name__ == "__main__":
    with open(os.path.join(os.path.dirname(__file__), "..", "config.json"), "r", encoding="utf-8") as f:
        cfg = json.load(f)
    res = fetch_all_data(cfg)
    print(
        json.dumps(
            {
                "weather": res["weather"],
                "login": res["github"]["login"],
                "commits_count": len(res["github"]["commits"]),
                "sample_commits": res["github"]["commits"][:3],
                "languages": res["github"]["languages"][:5],
                "projects": [p["name"] for p in res["github"]["projects"]],
                "streaks": (res["github"]["current_streak"], res["github"]["best_streak"]),
                "total_contributions": res["github"]["total_contributions"],
                "cat_sleeping": res["cat_sleeping"],
                "coding_status": res["coding_status"],
            },
            indent=2,
        )
    )
