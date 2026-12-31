#!/usr/bin/env python3
"""Main generator script: fetches real-time Semarang weather + GitHub activity,
renders all animated SVGs, and updates README.md metadata cleanly.
"""

from __future__ import annotations

import json
import os
import re
import sys

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, ".."))
ASSETS_DIR = os.path.join(ROOT_DIR, "assets")

if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

from fetch_data import fetch_all_data  # noqa: E402
from render_cards import render_about_svg, render_activity_svg, render_projects_svg  # noqa: E402
from render_room import render_room_svg  # noqa: E402


def write_text(path: str, content: str) -> None:
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(content)


def update_readme_status(data: dict) -> None:
    readme_path = os.path.join(ROOT_DIR, "README.md")
    if not os.path.exists(readme_path):
        return
    with open(readme_path, "r", encoding="utf-8") as f:
        md = f.read()

    w = data["weather"]
    cat_state = "tidur (Zzz)" if data["cat_sleeping"] else "bangun & menemani coding"
    live_line = (
        f"<sub>"
        f"🪟 Jendela: <b>{w['city']}</b> ({w['temp_c']:.1f}°C · {w['label']} · {w['local_time']} {w['tz_label']}) · "
        f"📺 TV CRT: <b>{data['coding_status']}</b> · "
        f"🐱 Kucing: <b>{cat_state}</b> · "
        f"📚 Rak buku: <b>Top Languages</b>"
        f"</sub>"
    )
    updated = re.sub(
        r"<!-- LIVE_STATUS:START -->.*?<!-- LIVE_STATUS:END -->",
        f"<!-- LIVE_STATUS:START -->\n{live_line}\n<!-- LIVE_STATUS:END -->",
        md,
        flags=re.S,
    )
    if updated != md:
        write_text(readme_path, updated)


def main() -> None:
    cfg_path = os.path.join(ROOT_DIR, "config.json")
    with open(cfg_path, "r", encoding="utf-8") as f:
        config = json.load(f)

    data = fetch_all_data(config)

    write_text(os.path.join(ASSETS_DIR, "room.svg"), render_room_svg(data))
    write_text(os.path.join(ASSETS_DIR, "about.svg"), render_about_svg(data))
    write_text(os.path.join(ASSETS_DIR, "projects.svg"), render_projects_svg(data))
    write_text(os.path.join(ASSETS_DIR, "activity.svg"), render_activity_svg(data))
    update_readme_status(data)

    w = data["weather"]
    gh = data["github"]
    print(
        f"[ok] Generated SVGs for @{gh['login']} | "
        f"{w['city']} {w['temp_c']}C ({w['label']}, {w['sky_phase']}) | "
        f"{len(gh['commits'])} commits | cat_sleeping={data['cat_sleeping']} | source={gh['source']}"
    )


if __name__ == "__main__":
    main()
