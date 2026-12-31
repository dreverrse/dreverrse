#!/usr/bin/env python3
"""Generate sleek retro-cyber profile dashboard SVGs:
- assets/about.svg     (Profile bio, pixel-framed live avatar, language bar, pixel KPI stats)
- assets/projects.svg  (2x2 featured projects grid with unique procedural pixel-art icons)
- assets/activity.svg  (52-week glowing cyber-emerald contribution matrix + streak telemetry)
"""

from __future__ import annotations

import hashlib
import html
from datetime import datetime
from typing import Any

from pixel_font import render_pixel_text


def esc(text: str) -> str:
    return html.escape(str(text), quote=True)


def truncate(text: str, max_len: int) -> str:
    t = " ".join(str(text).split())
    if len(t) <= max_len:
        return t
    return t[: max_len - 1].rstrip() + "…"


def wrap_two_lines(text: str, width: int = 44) -> tuple[str, str]:
    words = " ".join(str(text).split()).split()
    line1, line2 = "", ""
    for w in words:
        if not line1:
            line1 = w
        elif len(line1) + 1 + len(w) <= width:
            line1 += " " + w
        else:
            if not line2:
                line2 = w
            elif len(line2) + 1 + len(w) <= width - 1:
                line2 += " " + w
            else:
                if not line2.endswith("…"):
                    line2 = line2[: width - 1].rstrip() + "…"
                break
    return line1, line2


def fmt_num(n: int) -> str:
    if n >= 1_000_000:
        return f"{n / 1_000_000:.1f}M"
    if n >= 10_000:
        return f"{n / 1_000:.0f}K"
    if n >= 1_000:
        return f"{n / 1_000:.1f}K"
    return str(n)


def generate_pixel_identicon(seed: str, x: float, y: float, color: str, cell: float = 6.0) -> str:
    """Create a crisp 7x7 symmetric retro pixel-art badge icon unique to each repo."""
    digest = hashlib.sha256(seed.encode("utf-8")).digest()
    rects: list[str] = []
    # Background card for icon
    pad = 8
    size = cell * 7 + pad * 2
    rects.append(
        f'<rect x="{x}" y="{y}" width="{size}" height="{size}" rx="9" '
        f'fill="{color}" fill-opacity="0.12" stroke="{color}" stroke-opacity="0.45" stroke-width="1.3"/>'
    )
    bit_idx = 0
    for row in range(7):
        for col in range(4):
            byte = digest[bit_idx // 8]
            on = (byte >> (bit_idx % 8)) & 1
            bit_idx += 1
            # Ensure center column has nice silhouette density
            if row in (0, 6) and col == 0:
                on = 0
            if row == 3 and col == 3:
                on = 1
            if on:
                op = "0.95" if (row + col) % 2 == 0 else "0.72"
                px1 = x + pad + col * cell
                py = y + pad + row * cell
                rects.append(f'<rect x="{px1:.1f}" y="{py:.1f}" width="{cell - 0.8:.1f}" height="{cell - 0.8:.1f}" rx="1" fill="{color}" opacity="{op}"/>')
                mirror_col = 6 - col
                if mirror_col != col:
                    px2 = x + pad + mirror_col * cell
                    rects.append(f'<rect x="{px2:.1f}" y="{py:.1f}" width="{cell - 0.8:.1f}" height="{cell - 0.8:.1f}" rx="1" fill="{color}" opacity="{op}"/>')
    return f"<g>{''.join(rects)}</g>"


def render_about_svg(data: dict[str, Any]) -> str:
    cfg = data["config"]
    gh = data["github"]
    weather = data["weather"]

    display_name = (cfg.get("display_name_override") or gh.get("name") or gh.get("login") or "Developer").strip()
    login = gh.get("login") or "dev"
    bio = (cfg.get("bio_override") or gh.get("bio") or "Crafting fast, clean software.").strip()
    city_str = f"{cfg.get('city', 'Semarang')}, ID"
    weather_pill = f"{weather['city'].upper()} · {weather['temp_c']:.1f}°C · {weather['local_time']} {weather['tz_label']}"

    langs = gh.get("languages") or []
    # Language stacked bar (x=28, y=132, w=692, h=8)
    bar_w = 684.0
    bar_segs: list[str] = []
    legend_items: list[str] = []
    if langs:
        total_pct = sum(float(l.get("pct", 0)) for l in langs[:6]) or 100.0
        cx = 28.0
        for i, l in enumerate(langs[:6]):
            w = max(8.0, (float(l.get("pct", 0)) / total_pct) * bar_w)
            if i == len(langs[:6]) - 1:
                w = max(4.0, (28.0 + bar_w) - cx)
            col = l.get("color") or "#58A6FF"
            bar_segs.append(f'<rect x="{cx:.1f}" y="136" width="{w:.1f}" height="7" fill="{col}"/>')
            cx += w

        lx = 28.0
        for l in langs[:5]:
            col = l.get("color") or "#58A6FF"
            txt = f"{l['name']} {l['pct']:.0f}%"
            legend_items.append(
                f'<circle cx="{lx + 4:.1f}" cy="158" r="3.5" fill="{col}"/>'
                f'<text x="{lx + 12:.1f}" y="161.5" font-family="ui-monospace,SFMono-Regular,Menlo,Consolas,monospace" '
                f'font-size="10.5" fill="#94A3B8">{esc(txt)}</text>'
            )
            lx += 26 + len(txt) * 6.5

    # Avatar (embedded base64 data URI or crisp pixel fallback)
    avatar_uri = gh.get("avatar_data_uri")
    if avatar_uri:
        avatar_block = (
            f'<clipPath id="avClip"><rect x="756" y="54" width="110" height="110" rx="12"/></clipPath>'
            f'<rect x="752" y="50" width="118" height="118" rx="15" fill="#0B1220" stroke="url(#accentLine)" stroke-width="2"/>'
            f'<image href="{avatar_uri}" x="756" y="54" width="110" height="110" clip-path="url(#avClip)" preserveAspectRatio="xMidYMid slice"/>'
        )
    else:
        avatar_block = (
            '<rect x="752" y="50" width="118" height="118" rx="15" fill="#131C31" stroke="url(#accentLine)" stroke-width="2"/>'
            + render_pixel_text(login[:4], 811, 98, pixel_size=3.2, fill="#38BDF8", center=True)
        )

    # 4 KPI Stat cards (y=188..264)
    stats = [
        (fmt_num(gh.get("total_contributions", 0)), "YEARLY CONTRIBUTIONS", "#34D399"),
        (fmt_num(gh.get("public_repos", 0)), "PUBLIC REPOS", "#38BDF8"),
        (fmt_num(gh.get("total_stars", 0)), "TOTAL STARS", "#FBBF24"),
        (f"{gh.get('best_streak', 0)}D", f"BEST STREAK · NOW {gh.get('current_streak', 0)}D", "#A78BFA"),
    ]
    stat_cards: list[str] = []
    card_w = 204
    gap = 14
    for idx, (val, label, col) in enumerate(stats):
        sx = 24 + idx * (card_w + gap)
        px_val = render_pixel_text(val, sx + 16, 202, pixel_size=3.0, fill=col)
        stat_cards.append(
            f'<g>'
            f'<rect x="{sx}" y="186" width="{card_w}" height="74" rx="10" fill="#0B111E" stroke="#22304C" stroke-width="1.2"/>'
            f'<rect x="{sx}" y="186" width="3.5" height="74" rx="1.5" fill="{col}" opacity="0.85"/>'
            f'{px_val}'
            f'<text x="{sx + 16}" y="244" font-family="ui-monospace,SFMono-Regular,Menlo,Consolas,monospace" '
            f'font-size="9.5" font-weight="700" letter-spacing="0.8" fill="#64748B">{esc(label)}</text>'
            f'</g>'
        )

    meta_line = f"{city_str}  ·  @{login}  ·  {gh.get('followers', 0)} followers  ·  {gh.get('following', 0)} following"

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 282" width="900" height="282" role="img" aria-label="About and live GitHub stats">
  <defs>
    <linearGradient id="bgCard" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#0D1321"/>
      <stop offset="100%" stop-color="#111A2E"/>
    </linearGradient>
    <linearGradient id="accentLine" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#38BDF8"/>
      <stop offset="50%" stop-color="#34D399"/>
      <stop offset="100%" stop-color="#A78BFA"/>
    </linearGradient>
    <clipPath id="langBarClip"><rect x="28" y="136" width="684" height="7" rx="3.5"/></clipPath>
  </defs>

  <rect x="1" y="1" width="898" height="280" rx="14" fill="url(#bgCard)" stroke="#24314D" stroke-width="1.5"/>
  <!-- Top Cyber Accent Line -->
  <rect x="24" y="1" width="180" height="2.5" rx="1.2" fill="url(#accentLine)"/>

  <!-- Section Header -->
  <text x="28" y="34" font-family="ui-monospace,SFMono-Regular,Menlo,Consolas,monospace" font-size="12" font-weight="700" letter-spacing="1.8" fill="#34D399">&gt; ABOUT_ME</text>

  <!-- Live Location & Weather Badge -->
  <rect x="646" y="16" width="228" height="22" rx="6" fill="#0A101D" stroke="#24314D" stroke-width="1"/>
  <circle cx="659" cy="27" r="3.2" fill="#38BDF8"/>
  <text x="669" y="30.8" font-family="ui-monospace,SFMono-Regular,Menlo,Consolas,monospace" font-size="9.5" font-weight="700" fill="#CBD5E1">{esc(truncate(weather_pill, 30))}</text>

  <!-- Profile Info -->
  <text x="28" y="68" font-family="-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif" font-size="25" font-weight="800" fill="#F8FAFC">{esc(truncate(display_name, 28))}</text>
  <text x="28" y="94" font-family="ui-monospace,SFMono-Regular,Menlo,Consolas,monospace" font-size="12.5" fill="#CBD5E1">{esc(truncate(bio, 74))}</text>
  <text x="28" y="117" font-family="ui-monospace,SFMono-Regular,Menlo,Consolas,monospace" font-size="11" fill="#64748B">{esc(meta_line)}</text>

  <!-- Top Languages DNA Bar -->
  <rect x="28" y="136" width="684" height="7" rx="3.5" fill="#1B253B"/>
  <g clip-path="url(#langBarClip)">{"".join(bar_segs)}</g>
  <g>{"".join(legend_items)}</g>

  <!-- Framed Live Avatar -->
  {avatar_block}
  <circle cx="860" cy="158" r="7" fill="#0D1321"/>
  <circle cx="860" cy="158" r="4.5" fill="{data.get('status_color', '#34D399')}"/>

  <!-- 4 Pixel-Art KPI Stat Cards -->
  {"".join(stat_cards)}
</svg>
"""


def render_projects_svg(data: dict[str, Any]) -> str:
    gh = data["github"]
    projects = gh.get("projects") or []
    if not projects:
        projects = [
            {
                "name": "github-profile-readme",
                "description": "Real-time animated Semarang pixel-art developer room & retro GitHub dashboard.",
                "stars": 1,
                "forks": 0,
                "language": "Python",
                "language_color": "#3572A5",
                "ago": "now",
            }
        ]

    cards: list[str] = []
    cols = 2
    card_w = 418
    card_h = 104
    gap_x = 16
    gap_y = 14
    start_x = 24
    start_y = 50

    for idx, p in enumerate(projects[:4]):
        c = idx % cols
        r = idx // cols
        x = start_x + c * (card_w + gap_x)
        y = start_y + r * (card_h + gap_y)
        lcol = p.get("language_color") or "#38BDF8"
        icon = generate_pixel_identicon(p["name"], x + 14, y + 23, lcol, cell=6.0)
        d1, d2 = wrap_two_lines(p.get("description") or "Active project repository", width=41)
        ago_lbl = f"updated {p['ago']} ago" if p.get("ago") else "active"

        cards.append(
            f'<g>'
            f'<rect x="{x}" y="{y}" width="{card_w}" height="{card_h}" rx="11" fill="#0B111E" stroke="#22304C" stroke-width="1.2"/>'
            f'{icon}'
            f'<text x="{x + 86}" y="{y + 30}" font-family="ui-monospace,SFMono-Regular,Menlo,Consolas,monospace" '
            f'font-size="14" font-weight="700" fill="#F8FAFC">{esc(truncate(p["name"], 24))}</text>'
            f'<text x="{x + card_w - 14}" y="{y + 29}" text-anchor="end" font-family="ui-monospace,SFMono-Regular,Menlo,Consolas,monospace" '
            f'font-size="9.2" fill="#64748B">{esc(ago_lbl)}</text>'
            f'<text x="{x + 86}" y="{y + 51}" font-family="-apple-system,BlinkMacSystemFont,\'Segoe UI\',sans-serif" '
            f'font-size="11.5" fill="#94A3B8">{esc(d1)}</text>'
            f'<text x="{x + 86}" y="{y + 67}" font-family="-apple-system,BlinkMacSystemFont,\'Segoe UI\',sans-serif" '
            f'font-size="11.5" fill="#94A3B8">{esc(d2)}</text>'
            # Bottom metadata row
            f'<circle cx="{x + 90}" cy="{y + 87}" r="4" fill="{lcol}"/>'
            f'<text x="{x + 99}" y="{y + 90.5}" font-family="ui-monospace,SFMono-Regular,Menlo,Consolas,monospace" '
            f'font-size="10.5" font-weight="700" fill="#CBD5E1">{esc(p.get("language") or "Code")}</text>'
            f'<text x="{x + card_w - 14}" y="{y + 90.5}" text-anchor="end" font-family="ui-monospace,SFMono-Regular,Menlo,Consolas,monospace" '
            f'font-size="10.5" fill="#94A3B8"><tspan fill="#FBBF24">★</tspan> {p.get("stars", 0)}   <tspan fill="#38BDF8">⑂</tspan> {p.get("forks", 0)}</text>'
            f'</g>'
        )

    rows = (len(projects[:4]) + 1) // 2
    total_h = 56 + rows * card_h + max(0, rows - 1) * gap_y + 18

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 {total_h}" width="900" height="{total_h}" role="img" aria-label="Featured GitHub Projects">
  <defs>
    <linearGradient id="projBg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#0D1321"/>
      <stop offset="100%" stop-color="#111A2E"/>
    </linearGradient>
    <linearGradient id="projAccent" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#A78BFA"/>
      <stop offset="100%" stop-color="#38BDF8"/>
    </linearGradient>
  </defs>

  <rect x="1" y="1" width="898" height="{total_h - 2}" rx="14" fill="url(#projBg)" stroke="#24314D" stroke-width="1.5"/>
  <rect x="24" y="1" width="190" height="2.5" rx="1.2" fill="url(#projAccent)"/>

  <text x="28" y="34" font-family="ui-monospace,SFMono-Regular,Menlo,Consolas,monospace" font-size="12" font-weight="700" letter-spacing="1.8" fill="#38BDF8">&gt; FEATURED_PROJECTS</text>
  <text x="874" y="33" text-anchor="end" font-family="ui-monospace,SFMono-Regular,Menlo,Consolas,monospace" font-size="9.5" fill="#64748B">AUTO-SYNCED FROM @{esc(gh.get('login', 'dev'))}</text>

  {"".join(cards)}
</svg>
"""


def render_activity_svg(data: dict[str, Any]) -> str:
    gh = data["github"]
    days = gh.get("contribution_days") or []

    # 52 weeks x 7 days matrix (last 364 days)
    level_colors = ["#161F33", "#0E4429", "#006D32", "#26A641", "#39D353"]
    cell = 9.5
    gap = 2.6
    step = cell + gap
    grid_x = 28.0
    grid_y = 66.0

    # Pad/slice to last 52*7 = 364 days
    recent = days[-364:] if days else []
    if len(recent) < 364:
        pad = [{"date": "", "level": 0, "count": 0}] * (364 - len(recent))
        recent = pad + recent

    rects: list[str] = []
    month_labels: list[str] = []
    last_month = ""
    for w in range(52):
        for d in range(7):
            item = recent[w * 7 + d]
            lvl = max(0, min(4, int(item.get("level", 0))))
            col = level_colors[lvl]
            rx = grid_x + w * step
            ry = grid_y + d * step
            glow = ' opacity="0.96"' if lvl >= 3 else ""
            rects.append(f'<rect x="{rx:.1f}" y="{ry:.1f}" width="{cell:.1f}" height="{cell:.1f}" rx="2" fill="{col}"{glow}/>')

            if d == 0 and item.get("date"):
                try:
                    m_lbl = datetime.strptime(item["date"], "%Y-%m-%d").strftime("%b")
                    if m_lbl != last_month and w > 0:
                        month_labels.append(
                            f'<text x="{rx:.1f}" y="{grid_y - 8:.1f}" font-family="ui-monospace,SFMono-Regular,Menlo,Consolas,monospace" '
                            f'font-size="9" fill="#64748B">{m_lbl}</text>'
                        )
                        last_month = m_lbl
                except Exception:
                    pass

    # Legend squares
    leg_x = 534.0
    legend = [
        f'<text x="{leg_x - 32:.1f}" y="175" font-family="ui-monospace,monospace" font-size="9" fill="#64748B">LESS</text>'
    ]
    for i, c in enumerate(level_colors):
        legend.append(f'<rect x="{leg_x + i * 13:.1f}" y="166.5" width="9.5" height="9.5" rx="2" fill="{c}"/>')
    legend.append(f'<text x="{leg_x + 70:.1f}" y="175" font-family="ui-monospace,monospace" font-size="9" fill="#64748B">MORE</text>')

    cur_streak = gh.get("current_streak", 0)
    best_streak = gh.get("best_streak", 0)
    total_year = gh.get("total_contributions", 0)

    px_cur = render_pixel_text(f"{cur_streak}D", 696, 76, pixel_size=2.7, fill="#34D399")
    px_best = render_pixel_text(f"{best_streak}D", 794, 76, pixel_size=2.7, fill="#A78BFA")

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 198" width="900" height="198" role="img" aria-label="GitHub Contribution Matrix">
  <defs>
    <linearGradient id="actBg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#0D1321"/>
      <stop offset="100%" stop-color="#111A2E"/>
    </linearGradient>
    <linearGradient id="actAccent" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#34D399"/>
      <stop offset="100%" stop-color="#22D3EE"/>
    </linearGradient>
  </defs>

  <rect x="1" y="1" width="898" height="196" rx="14" fill="url(#actBg)" stroke="#24314D" stroke-width="1.5"/>
  <rect x="24" y="1" width="210" height="2.5" rx="1.2" fill="url(#actAccent)"/>

  <text x="28" y="34" font-family="ui-monospace,SFMono-Regular,Menlo,Consolas,monospace" font-size="12" font-weight="700" letter-spacing="1.8" fill="#34D399">&gt; CONTRIBUTION_MATRIX</text>
  <text x="654" y="33" text-anchor="end" font-family="ui-monospace,SFMono-Regular,Menlo,Consolas,monospace" font-size="10" font-weight="700" fill="#94A3B8">{total_year:,} CONTRIBUTIONS / YEAR</text>

  <!-- 52-Week Heatmap Grid -->
  {"".join(month_labels)}
  {"".join(rects)}
  {"".join(legend)}

  <!-- Right Telemetry Sidebar -->
  <rect x="676" y="48" width="200" height="130" rx="10" fill="#0B111E" stroke="#22304C" stroke-width="1.2"/>
  <text x="696" y="66" font-family="ui-monospace,monospace" font-size="8.5" font-weight="700" fill="#64748B">CURRENT</text>
  {px_cur}
  <text x="794" y="66" font-family="ui-monospace,monospace" font-size="8.5" font-weight="700" fill="#64748B">BEST</text>
  {px_best}

  <line x1="692" y1="116" x2="860" y2="116" stroke="#1E293B" stroke-width="1"/>
  <circle cx="700" cy="136" r="4" fill="{data.get('status_color', '#34D399')}"/>
  <text x="712" y="139.5" font-family="ui-monospace,SFMono-Regular,Menlo,Consolas,monospace" font-size="10.5" font-weight="700" fill="#E2E8F0">{esc(data.get('coding_status', 'ACTIVE'))}</text>
  <text x="696" y="160" font-family="ui-monospace,SFMono-Regular,Menlo,Consolas,monospace" font-size="8.8" fill="#64748B">SYNC: {esc(data['generated_at'])}</text>
</svg>
"""
