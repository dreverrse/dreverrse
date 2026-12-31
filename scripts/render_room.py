#!/usr/bin/env python3
"""Generate the animated Cozy Cyber-Lo-Fi Semarang Developer Room SVG.

Features:
- Panoramic Semarang real-time weather window (Tugu Muda & Lawang Sewu skyline,
  live sunrise/day/sunset/night sky, twinkling stars, drifting clouds, animated rain,
  thunderstorm lightning, fog).
- Glowing neon pixel sign ('HI THERE' or custom text).
- Retro CRT TV with rabbit-ear antennas, LIVE blinking LED, scanlines, and smoothly
  scrolling real-time GitHub commits.
- Desk lamp with warm light pool, RGB mechanical keyboard, steaming coffee mug, chair.
- Live Semarang WIB analog + digital wall clock with animated ticking second hand.
- Dynamic programming-language bookshelf colored by user's real GitHub languages.
- Interactive animated pixel-art cat (sleeping with floating Zzz at night when idle,
  awake with blinking eyes & wagging tail during day or live coding).
"""

from __future__ import annotations

import html
import math
from typing import Any

from pixel_font import render_pixel_text


CAT_PALETTES: dict[str, dict[str, str]] = {
    "ginger": {
        "main": "#E88A3E",
        "stripe": "#B85D1F",
        "belly": "#F7CCA4",
        "ear_in": "#F29EA6",
        "eye": "#2CE8A2",
        "nose": "#F2798F",
        "collar": "#38BDF8",
    },
    "tuxedo": {
        "main": "#2A2F3D",
        "stripe": "#1A1E29",
        "belly": "#EAEFF7",
        "ear_in": "#E899A6",
        "eye": "#FACC15",
        "nose": "#F29EA6",
        "collar": "#F43F5E",
    },
    "calico": {
        "main": "#F5EFE6",
        "stripe": "#E07A38",
        "belly": "#2E3440",
        "ear_in": "#F29EA6",
        "eye": "#34D399",
        "nose": "#F2798F",
        "collar": "#A78BFA",
    },
    "black": {
        "main": "#222634",
        "stripe": "#141722",
        "belly": "#2D3347",
        "ear_in": "#9F6B7E",
        "eye": "#FDE047",
        "nose": "#6B7280",
        "collar": "#22D3EE",
    },
}

SKY_PALETTES: dict[str, tuple[str, str, str, str]] = {
    # (top, mid, bottom, window_spill_color)
    "night": ("#06091A", "#0D1633", "#18284D", "#3B82F6"),
    "dawn": ("#1D1E42", "#7C3E66", "#F4A261", "#F59E0B"),
    "morning": ("#1E6091", "#4EA8DE", "#ADE8F4", "#38BDF8"),
    "day": ("#0EA5E9", "#38BDF8", "#BAE6FD", "#7DD3FC"),
    "sunset": ("#2B194D", "#B83B5E", "#F08A5D", "#FB7185"),
    "dusk": ("#0F172A", "#3B2667", "#8B4367", "#818CF8"),
}


def esc(text: str) -> str:
    return html.escape(str(text), quote=True)


def truncate(text: str, max_len: int) -> str:
    t = " ".join(str(text).split())
    if len(t) <= max_len:
        return t
    return t[: max_len - 1].rstrip() + "…"


def build_window_scene(weather: dict[str, Any]) -> str:
    phase = weather.get("sky_phase", "night")
    cond = weather.get("condition", "clear")
    is_dark = phase in ("night", "dusk")
    top, mid, bot, _ = SKY_PALETTES.get(phase, SKY_PALETTES["night"])

    # Dim sky slightly during overcast/rain/thunderstorm
    if cond in ("cloudy", "rain", "drizzle", "thunderstorm") and phase in ("day", "morning"):
        top, mid, bot = "#334155", "#475569", "#64748B"
    elif cond == "thunderstorm" and is_dark:
        top, mid, bot = "#040611", "#0B1024", "#171E38"

    parts: list[str] = []
    # Sky gradient rect inside window (x=46..238, y=52..192)
    parts.append('<rect x="46" y="52" width="192" height="140" fill="url(#skyGrad)"/>')

    # Celestial bodies (Stars + Moon OR Sun)
    if is_dark:
        # Pixel crescent moon (upper-right of window)
        moon_color = "#FEF3C7" if cond not in ("rain", "thunderstorm") else "#CBD5E1"
        moon_op = "0.95" if cond in ("clear", "partly_cloudy") else "0.45"
        parts.append(
            f'<g opacity="{moon_op}">'
            f'<circle cx="206" cy="80" r="18" fill="{moon_color}" opacity="0.14"/>'
            f'<rect x="200" y="70" width="10" height="4" fill="{moon_color}"/>'
            f'<rect x="196" y="74" width="8" height="4" fill="{moon_color}"/>'
            f'<rect x="196" y="78" width="6" height="6" fill="{moon_color}"/>'
            f'<rect x="198" y="84" width="8" height="4" fill="{moon_color}"/>'
            f'<rect x="202" y="86" width="10" height="3" fill="{moon_color}"/>'
            f'</g>'
        )
        # Twinkling pixel stars
        star_coords = [
            (62, 66, 2, "0s"), (86, 78, 2, "0.6s"), (114, 64, 3, "1.2s"),
            (142, 72, 2, "0.3s"), (168, 62, 2, "1.7s"), (72, 96, 2, "1.0s"),
            (126, 90, 2, "2.1s"), (158, 86, 3, "0.8s"), (182, 96, 2, "1.5s"),
            (98, 108, 2, "0.4s"), (224, 66, 2, "1.9s"), (54, 82, 2, "1.3s"),
        ]
        star_op = "0.95" if cond in ("clear", "partly_cloudy") else "0.35"
        parts.append(f'<g opacity="{star_op}">')
        for sx, sy, sz, delay in star_coords:
            parts.append(
                f'<rect class="star" style="animation-delay:{delay}" x="{sx}" y="{sy}" '
                f'width="{sz}" height="{sz}" fill="#E0F2FE"/>'
            )
        parts.append("</g>")
    else:
        # Sun position depends on time of day
        sun_x, sun_y = (196, 82) if phase in ("day", "morning") else (188, 134)
        sun_c = "#FDE047" if phase in ("day", "morning") else "#FB923C"
        sun_op = "0.95" if cond in ("clear", "partly_cloudy") else "0.35"
        parts.append(
            f'<g opacity="{sun_op}">'
            f'<circle cx="{sun_x}" cy="{sun_y}" r="22" fill="{sun_c}" opacity="0.22"/>'
            f'<rect x="{sun_x - 8}" y="{sun_y - 10}" width="16" height="20" fill="{sun_c}"/>'
            f'<rect x="{sun_x - 10}" y="{sun_y - 8}" width="20" height="16" fill="{sun_c}"/>'
            f'<rect x="{sun_x - 6}" y="{sun_y - 6}" width="12" height="12" fill="#FEF9C3"/>'
            f'</g>'
        )

    # Pixel Clouds (if partly_cloudy, cloudy, drizzle, rain, thunderstorm)
    if cond in ("partly_cloudy", "cloudy", "drizzle", "rain", "thunderstorm"):
        if cond in ("rain", "thunderstorm", "drizzle"):
            c_dark, c_light = ("#1E293B", "#334155") if is_dark else ("#64748B", "#94A3B8")
        elif cond == "cloudy":
            c_dark, c_light = ("#27344D", "#3B4B6B") if is_dark else ("#CBD5E1", "#E2E8F0")
        else:
            c_dark, c_light = ("#334155", "#475569") if is_dark else ("#E2E8F0", "#FFFFFF")

        parts.append(
            f'<g class="cloud-slow">'
            f'<rect x="56" y="72" width="44" height="12" fill="{c_dark}"/>'
            f'<rect x="64" y="64" width="28" height="10" fill="{c_light}"/>'
            f'<rect x="72" y="60" width="14" height="6" fill="{c_light}"/>'
            f'<rect x="148" y="84" width="54" height="12" fill="{c_dark}"/>'
            f'<rect x="158" y="76" width="32" height="10" fill="{c_light}"/>'
            f'</g>'
        )
        if cond in ("cloudy", "rain", "thunderstorm", "drizzle"):
            parts.append(
                f'<g class="cloud-fast">'
                f'<rect x="92" y="62" width="64" height="14" fill="{c_dark}"/>'
                f'<rect x="104" y="54" width="38" height="10" fill="{c_light}"/>'
                f'<rect x="184" y="60" width="52" height="14" fill="{c_dark}"/>'
                f'<rect x="44" y="86" width="48" height="12" fill="{c_dark}"/>'
                f'</g>'
            )

    # Distant hills (Ungaran mountain ridge silhouette behind Semarang!)
    hill_c = "#101B33" if is_dark else ("#3B526B" if cond in ("rain", "cloudy", "thunderstorm") else "#4A7C9B")
    parts.append(
        f'<path d="M46,172 L78,154 L112,162 L152,146 L192,160 L238,150 L238,192 L46,192 Z" '
        f'fill="{hill_c}" opacity="0.72"/>'
    )

    # Semarang City Skyline Silhouette: Tugu Muda (left) + Lawang Sewu arches (center-right) + buildings
    city_c = "#091022" if is_dark else "#1E293B"
    city_hi = "#15223D" if is_dark else "#334155"
    parts.append(
        f'<g fill="{city_c}">'
        # Left building
        f'<rect x="46" y="160" width="22" height="32"/>'
        f'<rect x="52" y="154" width="10" height="6"/>'
        # Tugu Muda Monument pixel silhouette (x=78..94)
        f'<rect x="74" y="182" width="24" height="10"/>'
        f'<rect x="78" y="176" width="16" height="6"/>'
        f'<rect x="82" y="152" width="8" height="24"/>'
        f'<rect x="84" y="142" width="4" height="10"/>'
        f'<rect x="85" y="138" width="2" height="4" fill="#FBBF24" opacity="0.9"/>'
        # Mid-rise buildings
        f'<rect x="104" y="166" width="20" height="26"/>'
        f'<rect x="122" y="156" width="16" height="36"/>'
        # Lawang Sewu iconic twin-tower arched facade (x=144..216)
        f'<rect x="146" y="164" width="66" height="28"/>'
        f'<rect x="144" y="152" width="14" height="40"/>'
        f'<rect x="147" y="146" width="8" height="6"/>'
        f'<rect x="150" y="142" width="2" height="4"/>'
        f'<rect x="200" y="152" width="14" height="40"/>'
        f'<rect x="203" y="146" width="8" height="6"/>'
        f'<rect x="206" y="142" width="2" height="4"/>'
        # Right building
        f'<rect x="218" y="162" width="20" height="30"/>'
        # Subtle roof ridge highlights
        f'<rect x="158" y="164" width="42" height="2" fill="{city_hi}"/>'
        f'</g>'
    )

    # Glowing city & Lawang Sewu arched windows at night/dusk/dawn/sunset
    if phase in ("night", "dusk", "dawn", "sunset"):
        lit = []
        # Lawang Sewu warm golden arches
        for wx in range(160, 198, 7):
            lit.append(f'<rect x="{wx}" y="170" width="4" height="7" fill="#FBBF24" opacity="0.82"/>')
            lit.append(f'<rect x="{wx}" y="180" width="4" height="7" fill="#F59E0B" opacity="0.65"/>')
        # Tower lights
        lit.append('<rect x="149" y="158" width="4" height="5" fill="#FDE68A" opacity="0.85"/>')
        lit.append('<rect x="205" y="158" width="4" height="5" fill="#FDE68A" opacity="0.85"/>')
        # Nearby apartment glowing pixels
        for (bx, by, col) in [
            (50, 166, "#38BDF8"), (58, 166, "#FDE68A"), (54, 174, "#FDE68A"),
            (108, 172, "#FDE68A"), (116, 178, "#38BDF8"), (126, 162, "#FDE68A"),
            (131, 170, "#FBBF24"), (222, 168, "#FDE68A"), (230, 174, "#38BDF8"),
        ]:
            lit.append(f'<rect x="{bx}" y="{by}" width="3" height="4" fill="{col}" opacity="0.78"/>')
        parts.append(f"<g>{''.join(lit)}</g>")

    # Weather effects: Fog
    if cond == "fog":
        parts.append(
            '<g class="cloud-slow" opacity="0.45">'
            '<rect x="38" y="136" width="210" height="12" fill="#CBD5E1"/>'
            '<rect x="46" y="154" width="190" height="14" fill="#E2E8F0"/>'
            '<rect x="36" y="172" width="210" height="16" fill="#CBD5E1"/>'
            '</g>'
        )

    # Weather effects: Rain / Drizzle / Thunderstorm
    if cond in ("drizzle", "rain", "thunderstorm"):
        drop_count = 16 if cond == "drizzle" else (28 if cond == "rain" else 36)
        drop_len = 8 if cond == "drizzle" else 13
        drop_color = "#7DD3FC" if is_dark else "#E0F2FE"
        drops_a = []
        drops_b = []
        for i in range(drop_count):
            rx = 48 + ((i * 29) % 192)
            ry = 48 + ((i * 37) % 140)
            line = f'<line x1="{rx}" y1="{ry}" x2="{rx - 4}" y2="{ry + drop_len}" stroke="{drop_color}" stroke-width="1.6" opacity="0.72"/>'
            if i % 2 == 0:
                drops_a.append(line)
                drops_a.append(f'<line x1="{rx}" y1="{ry - 144}" x2="{rx - 4}" y2="{ry - 144 + drop_len}" stroke="{drop_color}" stroke-width="1.6" opacity="0.72"/>')
            else:
                drops_b.append(line)
                drops_b.append(f'<line x1="{rx}" y1="{ry - 144}" x2="{rx - 4}" y2="{ry - 144 + drop_len}" stroke="{drop_color}" stroke-width="1.6" opacity="0.72"/>')
        parts.append(f'<g class="rain-a">{"".join(drops_a)}</g>')
        parts.append(f'<g class="rain-b">{"".join(drops_b)}</g>')

    # Thunderstorm lightning flash + pixel bolt
    if cond == "thunderstorm":
        parts.append(
            '<g class="lightning">'
            '<rect x="46" y="52" width="192" height="140" fill="#E0F2FE" opacity="0.4"/>'
            '<polygon points="132,68 122,102 132,102 120,136 142,96 131,96 140,68" fill="#FEF08A"/>'
            '</g>'
        )

    return "\n".join(parts)


def build_cat(sleeping: bool, style: str = "ginger") -> str:
    pal = CAT_PALETTES.get(style, CAT_PALETTES["ginger"])
    m = pal["main"]
    s = pal["stripe"]
    b = pal["belly"]
    e_in = pal["ear_in"]
    eye = pal["eye"]
    nose = pal["nose"]
    col = pal["collar"]

    # Woven pixel rug on wooden floor (x=664..840, y=336..364)
    rug = (
        '<g id="cat-rug">'
        '<rect x="668" y="340" width="164" height="24" rx="4" fill="#2A1F36"/>'
        '<rect x="674" y="344" width="152" height="16" rx="2" fill="#3D2B4F"/>'
        '<rect x="682" y="348" width="136" height="8" fill="#523A6B"/>'
        # Rug fringes
        '<rect x="662" y="343" width="6" height="3" fill="#6D5487"/>'
        '<rect x="662" y="350" width="6" height="3" fill="#6D5487"/>'
        '<rect x="662" y="357" width="6" height="3" fill="#6D5487"/>'
        '<rect x="832" y="343" width="6" height="3" fill="#6D5487"/>'
        '<rect x="832" y="350" width="6" height="3" fill="#6D5487"/>'
        '<rect x="832" y="357" width="6" height="3" fill="#6D5487"/>'
        '</g>'
    )

    # Cozy yarn ball & tiny food bowl next to rug
    props = (
        '<g id="cat-props">'
        # Tiny ceramic food bowl (x=834, y=322)
        '<rect x="834" y="328" width="24" height="10" rx="2" fill="#38BDF8"/>'
        '<rect x="836" y="326" width="20" height="4" fill="#0284C7"/>'
        '<rect x="838" y="324" width="16" height="3" fill="#A16207"/>'
        '<rect x="841" y="322" width="10" height="3" fill="#CA8A04"/>'
        # Mini pink yarn ball (x=646, y=344)
        '<rect x="644" y="344" width="12" height="12" rx="4" fill="#F472B6"/>'
        '<rect x="646" y="346" width="8" height="3" fill="#FBCFE8" opacity="0.6"/>'
        '<path d="M654,354 Q660,358 666,354" stroke="#F472B6" stroke-width="2" fill="none"/>'
        '</g>'
    )

    if sleeping:
        # Curled up sleeping pixel cat on rug with breathing animation + tail twitch + floating Zzz
        cat = f"""
        <g id="pixel-cat-sleeping">
          <!-- Shadow -->
          <ellipse cx="752" cy="348" rx="48" ry="8" fill="#0B0E18" opacity="0.45"/>
          <!-- Curled Tail -->
          <g class="cat-tail-sleep">
            <rect x="702" y="328" width="16" height="8" rx="2" fill="{m}"/>
            <rect x="694" y="322" width="12" height="8" rx="2" fill="{m}"/>
            <rect x="696" y="324" width="4" height="4" fill="{s}"/>
            <rect x="690" y="316" width="8" height="8" rx="2" fill="{b}"/>
          </g>
          <!-- Breathing body -->
          <g class="cat-breathe">
            <rect x="712" y="314" width="58" height="30" rx="6" fill="{m}"/>
            <rect x="718" y="310" width="44" height="8" rx="3" fill="{m}"/>
            <!-- Tabby stripes on back -->
            <rect x="724" y="312" width="6" height="12" fill="{s}"/>
            <rect x="736" y="310" width="6" height="14" fill="{s}"/>
            <rect x="748" y="312" width="6" height="12" fill="{s}"/>
            <!-- Cozy belly & tucked paws -->
            <rect x="720" y="334" width="44" height="10" rx="3" fill="{b}"/>
            <rect x="758" y="338" width="14" height="7" rx="2" fill="{b}"/>
            <!-- Collar -->
            <rect x="764" y="322" width="6" height="14" fill="{col}"/>
            <rect x="766" y="334" width="4" height="4" fill="#FACC15"/>
            <!-- Sleeping Head -->
            <rect x="766" y="306" width="32" height="28" rx="4" fill="{m}"/>
            <!-- Ears -->
            <polygon points="768,308 772,296 779,308" fill="{m}"/>
            <polygon points="771,307 773,300 777,307" fill="{e_in}"/>
            <polygon points="784,308 791,296 796,308" fill="{m}"/>
            <polygon points="786,307 790,300 793,307" fill="{e_in}"/>
            <!-- Forehead stripe -->
            <rect x="779" y="308" width="4" height="6" fill="{s}"/>
            <!-- Closed happy sleeping eyes -->
            <rect x="773" y="319" width="7" height="2" fill="#1E1B2E"/>
            <rect x="786" y="319" width="7" height="2" fill="#1E1B2E"/>
            <!-- Cute pink nose & cheek blush -->
            <rect x="781" y="323" width="4" height="3" fill="{nose}"/>
            <rect x="770" y="323" width="4" height="2" fill="#FDA4AF" opacity="0.55"/>
            <rect x="792" y="323" width="4" height="2" fill="#FDA4AF" opacity="0.55"/>
            <!-- Whiskers -->
            <rect x="796" y="322" width="7" height="1.5" fill="#CBD5E1" opacity="0.6"/>
            <rect x="796" y="326" width="6" height="1.5" fill="#CBD5E1" opacity="0.6"/>
          </g>
          <!-- Floating Pixel Z z z -->
          <g class="zzz-1">
            {render_pixel_text("Z", 804, 286, pixel_size=2.2, fill="#93C5FD")}
          </g>
          <g class="zzz-2">
            {render_pixel_text("Z", 818, 270, pixel_size=1.8, fill="#C4B5FD")}
          </g>
          <g class="zzz-3">
            {render_pixel_text("Z", 828, 256, pixel_size=1.4, fill="#E2E8F0")}
          </g>
        </g>
        """
    else:
        # Awake & loafing pixel cat watching the developer code, blinking eyes & swaying tail!
        cat = f"""
        <g id="pixel-cat-awake">
          <!-- Shadow -->
          <ellipse cx="752" cy="348" rx="42" ry="8" fill="#0B0E18" opacity="0.45"/>
          <!-- Swaying Upright Pixel Tail -->
          <g class="cat-tail-wag">
            <rect x="706" y="322" width="14" height="8" rx="2" fill="{m}"/>
            <rect x="698" y="302" width="10" height="24" rx="3" fill="{m}"/>
            <rect x="700" y="308" width="6" height="4" fill="{s}"/>
            <rect x="700" y="316" width="6" height="4" fill="{s}"/>
            <rect x="696" y="294" width="10" height="10" rx="3" fill="{b}"/>
          </g>
          <!-- Sitting Body -->
          <rect x="718" y="304" width="52" height="40" rx="6" fill="{m}"/>
          <rect x="724" y="308" width="6" height="12" fill="{s}"/>
          <rect x="734" y="306" width="6" height="14" fill="{s}"/>
          <!-- Fluffy Chest & Front Paws -->
          <rect x="748" y="312" width="20" height="32" rx="4" fill="{b}"/>
          <rect x="744" y="338" width="12" height="8" rx="2" fill="{b}"/>
          <rect x="760" y="338" width="12" height="8" rx="2" fill="{b}"/>
          <!-- Collar + Golden Bell -->
          <rect x="740" y="306" width="32" height="5" fill="{col}"/>
          <rect x="756" y="310" width="5" height="5" rx="1" fill="#FACC15"/>
          <!-- Alert Head -->
          <rect x="738" y="274" width="36" height="32" rx="5" fill="{m}"/>
          <!-- Pointy Ears -->
          <polygon points="740,276 744,262 752,276" fill="{m}"/>
          <polygon points="743,275 745,267 749,275" fill="{e_in}"/>
          <polygon points="760,276 768,262 772,276" fill="{m}"/>
          <polygon points="763,275 767,267 770,275" fill="{e_in}"/>
          <!-- Forehead stripes -->
          <rect x="753" y="276" width="4" height="7" fill="{s}"/>
          <rect x="747" y="277" width="3" height="5" fill="{s}"/>
          <rect x="760" y="277" width="3" height="5" fill="{s}"/>
          <!-- Blinking Bright Eyes -->
          <g class="cat-eyes">
            <rect x="745" y="287" width="6" height="7" rx="1" fill="{eye}"/>
            <rect x="747" y="289" width="3" height="4" fill="#0F172A"/>
            <rect x="746" y="288" width="2" height="2" fill="#FFFFFF"/>
            <rect x="761" y="287" width="6" height="7" rx="1" fill="{eye}"/>
            <rect x="763" y="289" width="3" height="4" fill="#0F172A"/>
            <rect x="762" y="288" width="2" height="2" fill="#FFFFFF"/>
          </g>
          <!-- Nose & Mouth -->
          <rect x="754" y="295" width="4" height="3" fill="{nose}"/>
          <rect x="752" y="299" width="3" height="1.5" fill="#1E1B2E"/>
          <rect x="757" y="299" width="3" height="1.5" fill="#1E1B2E"/>
          <!-- Whiskers -->
          <rect x="730" y="294" width="8" height="1.5" fill="#CBD5E1" opacity="0.65"/>
          <rect x="731" y="298" width="7" height="1.5" fill="#CBD5E1" opacity="0.65"/>
          <rect x="774" y="294" width="8" height="1.5" fill="#CBD5E1" opacity="0.65"/>
          <rect x="774" y="298" width="7" height="1.5" fill="#CBD5E1" opacity="0.65"/>
        </g>
        """

    return rug + props + cat


def build_bookshelf(languages: list[dict[str, Any]]) -> str:
    """Floating shelf with pixel books dynamically colored by top GitHub languages."""
    langs = languages[:7] if languages else [
        {"name": "Kotlin", "color": "#A97BFF", "pct": 30},
        {"name": "Dart", "color": "#00B4AB", "pct": 25},
        {"name": "Rust", "color": "#DEA584", "pct": 20},
        {"name": "TypeScript", "color": "#3178C6", "pct": 15},
        {"name": "Python", "color": "#3572A5", "pct": 10},
    ]

    books: list[str] = []
    cur_x = 678
    shelf_y = 178
    heights = [46, 40, 48, 38, 44, 36, 42]
    for i, lang in enumerate(langs):
        col = lang.get("color") or "#58A6FF"
        bw = 18 if i < 2 else (16 if i < 5 else 14)
        bh = heights[i % len(heights)]
        by = shelf_y - bh
        if cur_x + bw > 812:
            break
        # Book body + top highlight + spine label stripe
        books.append(
            f'<g>'
            f'<rect x="{cur_x}" y="{by}" width="{bw}" height="{bh}" rx="1.5" fill="{col}"/>'
            f'<rect x="{cur_x}" y="{by}" width="3" height="{bh}" fill="#FFFFFF" opacity="0.22"/>'
            f'<rect x="{cur_x + bw - 3}" y="{by}" width="3" height="{bh}" fill="#000000" opacity="0.24"/>'
            f'<rect x="{cur_x + 2}" y="{by + 7}" width="{bw - 4}" height="3" fill="#FFFFFF" opacity="0.55"/>'
            f'<rect x="{cur_x + 2}" y="{by + bh - 10}" width="{bw - 4}" height="3" fill="#FFFFFF" opacity="0.35"/>'
            f'</g>'
        )
        cur_x += bw + 3

    # Tiny tilted accent book or retro mini-plant bookend on right side of shelf
    fig_x = min(cur_x + 8, 822)
    figurine = (
        f'<g>'
        f'<rect x="{fig_x}" y="{shelf_y - 16}" width="18" height="16" rx="2" fill="#B45309"/>'
        f'<rect x="{fig_x - 2}" y="{shelf_y - 18}" width="22" height="4" rx="1" fill="#D97706"/>'
        f'<rect x="{fig_x + 6}" y="{shelf_y - 30}" width="6" height="12" fill="#22C55E"/>'
        f'<rect x="{fig_x + 2}" y="{shelf_y - 26}" width="4" height="6" fill="#4ADE80"/>'
        f'<rect x="{fig_x + 12}" y="{shelf_y - 28}" width="4" height="8" fill="#16A34A"/>'
        f'</g>'
    )

    # Compact language dot legend directly beneath the shelf
    legend_items: list[str] = []
    lx = 670
    for lang in langs[:3]:
        lname = truncate(lang["name"], 11)
        lcol = lang.get("color") or "#58A6FF"
        legend_items.append(
            f'<circle cx="{lx}" cy="199" r="3" fill="{lcol}"/>'
            f'<text x="{lx + 5.5}" y="202" font-family="ui-monospace,SFMono-Regular,Menlo,Consolas,monospace" '
            f'font-size="8.1" fill="#94A3B8">{esc(lname)}</text>'
        )
        lx += 13 + len(lname) * 5.0

    return f"""
    <g id="language-bookshelf">
      {"".join(books)}
      {figurine}
      <!-- Wooden Shelf Board -->
      <rect x="668" y="{shelf_y}" width="188" height="8" rx="2" fill="#6B442A"/>
      <rect x="668" y="{shelf_y}" width="188" height="2.5" fill="#8C5B3A"/>
      <!-- Shelf Brackets -->
      <rect x="684" y="{shelf_y + 8}" width="6" height="10" fill="#334155"/>
      <rect x="834" y="{shelf_y + 8}" width="6" height="10" fill="#334155"/>
      <!-- Top Language Dots -->
      {"".join(legend_items)}
    </g>
    """


def build_wall_clock(weather: dict[str, Any]) -> str:
    hr = int(weather.get("local_hour", 0)) % 12
    mn = int(weather.get("local_minute", 0)) % 60
    time_str = f"{weather.get('local_time', '00:00')} {weather.get('tz_label', 'WIB')}"

    # Angles in degrees (0 deg = 12 o'clock)
    hour_angle = (hr + mn / 60.0) * 30.0
    min_angle = mn * 6.0

    cx, cy = 812, 68
    hx = cx + 12 * math.sin(math.radians(hour_angle))
    hy = cy - 12 * math.cos(math.radians(hour_angle))
    mx = cx + 18 * math.sin(math.radians(min_angle))
    my = cy - 18 * math.cos(math.radians(min_angle))

    ticks = []
    for i in range(12):
        ang = math.radians(i * 30)
        r_in = 20 if i % 3 == 0 else 22
        r_out = 25
        x1 = cx + r_in * math.sin(ang)
        y1 = cy - r_in * math.cos(ang)
        x2 = cx + r_out * math.sin(ang)
        y2 = cy - r_out * math.cos(ang)
        sw = "2" if i % 3 == 0 else "1"
        ticks.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="#64748B" stroke-width="{sw}"/>')

    return f"""
    <g id="semarang-clock">
      <!-- Clock Body -->
      <circle cx="{cx}" cy="{cy}" r="31" fill="#0F172A" stroke="#334155" stroke-width="3"/>
      <circle cx="{cx}" cy="{cy}" r="27" fill="#1E293B"/>
      {"".join(ticks)}
      <!-- Hour & Minute Hands (Live Semarang WIB) -->
      <line x1="{cx}" y1="{cy}" x2="{hx:.1f}" y2="{hy:.1f}" stroke="#F8FAFC" stroke-width="2.8" stroke-linecap="round"/>
      <line x1="{cx}" y1="{cy}" x2="{mx:.1f}" y2="{my:.1f}" stroke="#38BDF8" stroke-width="2" stroke-linecap="round"/>
      <!-- Animated Second Hand -->
      <g class="clock-sec" style="transform-origin:{cx}px {cy}px">
        <line x1="{cx}" y1="{cy + 4}" x2="{cx}" y2="{cy - 20}" stroke="#F43F5E" stroke-width="1.2" stroke-linecap="round"/>
      </g>
      <circle cx="{cx}" cy="{cy}" r="2.6" fill="#F43F5E"/>
      <!-- Digital WIB Pill -->
      <rect x="{cx - 35}" y="{cy + 36}" width="70" height="16" rx="4" fill="#0F172A" stroke="#25324D" stroke-width="1"/>
      <text x="{cx}" y="{cy + 47}" text-anchor="middle" font-family="ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"
            font-size="8.5" font-weight="700" fill="#7DD3FC">{esc(time_str)}</text>
    </g>
    """


def build_crt_tv(data: dict[str, Any]) -> str:
    gh = data["github"]
    commits = gh.get("commits") or [
        {"repo": "workspace", "sha": "live001", "message": "waiting for next commit...", "ago": "now"}
    ]
    display_commits = commits[:8]
    # Duplicate list for seamless infinite CSS scroll
    loop_commits = display_commits + display_commits
    row_h = 16
    scroll_dist = len(display_commits) * row_h
    scroll_dur = max(14, len(display_commits) * 2.8)

    status_text = data.get("coding_status", "LIVE")
    status_color = data.get("status_color", "#3FB950")
    login = gh.get("login", "dev")

    commit_rows: list[str] = []
    for idx, c in enumerate(loop_commits):
        ry = 135 + idx * row_h
        repo_short = truncate(c.get("repo", "repo"), 10)
        msg_short = truncate(c.get("message", "commit"), 19)
        sha = esc((c.get("sha") or "0000000")[:6])
        ago = esc(c.get("ago") or "")
        commit_rows.append(
            f'<g transform="translate(0,{ry})">'
            f'<text x="326" y="0" font-family="ui-monospace,SFMono-Regular,Menlo,Consolas,monospace" font-size="8.1" fill="#A78BFA">{sha}</text>'
            f'<text x="360" y="0" font-family="ui-monospace,SFMono-Regular,Menlo,Consolas,monospace" font-size="8.1" font-weight="700" fill="#38BDF8">{esc(repo_short)}</text>'
            f'<text x="415" y="0" font-family="ui-monospace,SFMono-Regular,Menlo,Consolas,monospace" font-size="8.1" fill="#86EFAC">{esc(msg_short)}</text>'
            f'<text x="544" y="0" text-anchor="end" font-family="ui-monospace,SFMono-Regular,Menlo,Consolas,monospace" font-size="7.5" fill="#64748B">{ago}</text>'
            f'</g>'
        )

    tv_svg = f"""
    <g id="retro-crt-tv">
      <!-- Rabbit-Ear Antennas (clean gap below neon sign) -->
      <line x1="422" y1="88" x2="394" y2="71" stroke="#64748B" stroke-width="2.4" stroke-linecap="round"/>
      <line x1="472" y1="88" x2="500" y2="70" stroke="#64748B" stroke-width="2.4" stroke-linecap="round"/>
      <circle cx="394" cy="71" r="3.2" fill="#94A3B8"/>
      <circle cx="500" cy="70" r="3.2" fill="#38BDF8"/>
      <rect x="412" y="83" width="70" height="8" rx="3" fill="#1E2538"/>

      <!-- TV Outer Chassis (Retro CRT Box) -->
      <rect x="306" y="89" width="286" height="154" rx="12" fill="#232B42" stroke="#36415E" stroke-width="2"/>
      <rect x="310" y="93" width="278" height="146" rx="9" fill="#1B2235"/>
      <!-- Top highlight bevel -->
      <rect x="316" y="91" width="266" height="3" rx="1.5" fill="#475577" opacity="0.5"/>

      <!-- CRT Inner Bezel -->
      <rect x="318" y="101" width="234" height="130" rx="8" fill="#0B111C" stroke="#2D3856" stroke-width="2"/>
      <!-- Phosphor Screen Background -->
      <rect x="321" y="104" width="228" height="124" rx="6" fill="url(#crtGlow)"/>

      <!-- TV Header Bar -->
      <rect x="321" y="104" width="228" height="18" rx="4" fill="#0F1F2B"/>
      <circle class="led-blink" cx="331" cy="113" r="3" fill="{status_color}"/>
      <text x="339" y="116" font-family="ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"
            font-size="8.5" font-weight="700" fill="#E2E8F0">GIT-TV // LIVE</text>
      <rect x="480" y="107" width="64" height="12" rx="3" fill="#091318" stroke="{status_color}" stroke-width="0.9"/>
      <text x="512" y="115.5" text-anchor="middle" font-family="ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"
            font-size="7.2" font-weight="700" fill="{status_color}">{esc(status_text)}</text>

      <!-- Clipped Scrolling Commits Feed -->
      <g clip-path="url(#crtScreenClip)">
        <g class="commit-scroll" style="--scroll-dist:-{scroll_dist}px; animation-duration:{scroll_dur:.1f}s">
          {"".join(commit_rows)}
        </g>
        <!-- Subtle top & bottom fade inside CRT -->
        <rect x="321" y="122" width="228" height="8" fill="url(#crtFadeTop)"/>
        <rect x="321" y="205" width="228" height="10" fill="url(#crtFadeBot)"/>
      </g>

      <!-- TV Bottom Terminal Prompt Bar -->
      <rect x="321" y="213" width="228" height="15" rx="3" fill="#0A1620"/>
      <text x="327" y="223.5" font-family="ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"
            font-size="8.1" fill="#38BDF8">{esc(truncate(login, 12))}@smg<tspan fill="#64748B">:</tspan><tspan fill="#A78BFA">~</tspan><tspan fill="#94A3B8">$ git log --live </tspan></text>
      <rect class="cursor-blink" x="498" y="216" width="5.5" height="9" fill="#4ADE80"/>

      <!-- CRT Scanlines + Glass Glare Overlay -->
      <rect x="321" y="104" width="228" height="124" rx="6" fill="url(#scanlines)" opacity="0.28"/>
      <path d="M326,109 L362,109 L334,137 L326,137 Z" fill="#FFFFFF" opacity="0.06"/>

      <!-- Right-Side Retro TV Control Panel -->
      <rect x="558" y="103" width="26" height="126" rx="4" fill="#151B2B"/>
      <!-- Power / Live LED -->
      <circle class="led-blink" cx="571" cy="115" r="3.5" fill="#F43F5E"/>
      <text x="571" y="126" text-anchor="middle" font-family="ui-monospace,monospace" font-size="5.5" fill="#94A3B8">ON</text>
      <!-- Two Rotary Knobs -->
      <circle cx="571" cy="143" r="8.5" fill="#2A344E" stroke="#475569" stroke-width="1.5"/>
      <line x1="571" y1="143" x2="576" y2="138" stroke="#94A3B8" stroke-width="2" stroke-linecap="round"/>
      <circle cx="571" cy="167" r="8.5" fill="#2A344E" stroke="#475569" stroke-width="1.5"/>
      <line x1="571" y1="167" x2="566" y2="162" stroke="#38BDF8" stroke-width="2" stroke-linecap="round"/>
      <!-- Speaker Grille Slots -->
      <rect x="562" y="187" width="18" height="2.5" rx="1" fill="#0B0F1A"/>
      <rect x="562" y="193" width="18" height="2.5" rx="1" fill="#0B0F1A"/>
      <rect x="562" y="199" width="18" height="2.5" rx="1" fill="#0B0F1A"/>
      <rect x="562" y="205" width="18" height="2.5" rx="1" fill="#0B0F1A"/>
      <rect x="562" y="211" width="18" height="2.5" rx="1" fill="#0B0F1A"/>
      <rect x="562" y="217" width="18" height="2.5" rx="1" fill="#0B0F1A"/>

      <!-- TV Pedestal Feet -->
      <rect x="358" y="243" width="24" height="5" rx="2" fill="#151A28"/>
      <rect x="518" y="243" width="24" height="5" rx="2" fill="#151A28"/>
    </g>
    """
    return tv_svg


def render_room_svg(data: dict[str, Any]) -> str:
    cfg = data["config"]
    weather = data["weather"]
    gh = data["github"]

    sign_text = (cfg.get("sign_text") or "HI THERE").strip() or "HI THERE"
    cat_style = cfg.get("cat_style", "ginger")
    cat_sleeping = bool(data.get("cat_sleeping", False))

    phase = weather.get("sky_phase", "night")
    cond = weather.get("condition", "clear")
    top, mid, bot, spill_color = SKY_PALETTES.get(phase, SKY_PALETTES["night"])
    if cond in ("cloudy", "rain", "drizzle", "thunderstorm") and phase in ("day", "morning"):
        top, mid, bot = "#334155", "#475569", "#64748B"

    # Compute pixel sign scale so any text up to ~16 chars fits nicely inside x=324..574
    px_size = 3.1 if len(sign_text) <= 10 else (2.5 if len(sign_text) <= 14 else 2.0)
    sign_y = 27 if px_size >= 3.0 else 30
    sign_pixels = render_pixel_text(
        sign_text,
        x=449,
        y=sign_y,
        pixel_size=px_size,
        fill="url(#neonSignGrad)",
        center=True,
        filter_attr="url(#neonGlow)",
    )

    weather_hud = f"{weather['city'].upper()} · {weather['temp_c']:.1f}°C · {weather['label'].upper()}"
    cat_badge = "SLEEPING" if cat_sleeping else "VIBING"

    window_inner = build_window_scene(weather)
    tv_block = build_crt_tv(data)
    bookshelf_block = build_bookshelf(gh.get("languages") or [])
    clock_block = build_wall_clock(weather)
    cat_block = build_cat(sleeping=cat_sleeping, style=cat_style)

    # Mini wall poster (Arch / Retro Pixel Heart emblem left of clock, x=678..740, y=42..98)
    poster_block = """
    <g id="wall-poster">
      <rect x="678" y="40" width="66" height="60" rx="4" fill="#0F172A" stroke="#334155" stroke-width="2"/>
      <rect x="683" y="45" width="56" height="50" rx="2" fill="#162038"/>
      <!-- Stylized Pixel Mountain / Arch-inspired Triangle Emblem -->
      <polygon points="711,53 726,83 718,83 711,71 704,83 696,83" fill="#38BDF8"/>
      <polygon points="711,61 715,69 707,69" fill="#0F172A"/>
      <rect x="692" y="87" width="38" height="3" rx="1" fill="#334155"/>
      <rect x="692" y="87" width="24" height="3" rx="1" fill="#818CF8"/>
    </g>
    """

    # Floor Potted Monstera Plant (left under window)
    plant_block = """
    <g id="potted-plant">
      <ellipse cx="104" cy="346" rx="30" ry="6" fill="#0B0E18" opacity="0.45"/>
      <!-- Swaying Leaves -->
      <g class="plant-sway" style="transform-origin:104px 302px">
        <rect x="101" y="266" width="6" height="38" fill="#15803D"/>
        <rect x="82" y="274" width="22" height="10" rx="3" fill="#22C55E"/>
        <rect x="76" y="278" width="10" height="8" rx="2" fill="#16A34A"/>
        <rect x="104" y="268" width="24" height="10" rx="3" fill="#4ADE80"/>
        <rect x="122" y="274" width="10" height="8" rx="2" fill="#22C55E"/>
        <rect x="88" y="256" width="20" height="10" rx="3" fill="#4ADE80"/>
        <rect x="104" y="252" width="18" height="10" rx="3" fill="#22C55E"/>
        <rect x="84" y="290" width="18" height="8" rx="2" fill="#16A34A"/>
        <rect x="106" y="286" width="20" height="8" rx="2" fill="#15803D"/>
      </g>
      <!-- Terracotta Pixel Pot -->
      <rect x="84" y="302" width="40" height="8" rx="2" fill="#C2592B"/>
      <rect x="84" y="302" width="40" height="3" fill="#E07A47"/>
      <polygon points="88,310 120,310 116,344 92,344" fill="#9A3F1A"/>
      <rect x="90" y="310" width="6" height="34" fill="#B54E24" opacity="0.6"/>
    </g>
    """

    # Cozy Wooden Desk + Warm Architect Lamp + RGB Keyboard + Steaming Coffee Mug + Chair
    desk_block = """
    <g id="developer-desk">
      <!-- Ambient Desk Lamp Warm Cone -->
      <polygon points="292,188 262,256 340,256 308,188" fill="url(#lampCone)"/>
      <!-- Desk Shadow on Floor -->
      <rect x="260" y="346" width="376" height="12" rx="6" fill="#0A0D16" opacity="0.5"/>

      <!-- Desk Back Panel & Legs -->
      <rect x="274" y="266" width="14" height="86" fill="#4A2E1E"/>
      <rect x="610" y="266" width="14" height="86" fill="#4A2E1E"/>
      <rect x="288" y="274" width="322" height="10" fill="#3B2417"/>
      <!-- Subtle RGB Ambient Strip under desk top -->
      <rect x="288" y="271" width="322" height="3" fill="url(#rgbStrip)" opacity="0.85"/>
      <!-- Desk Drawer Pedestal (Right) -->
      <rect x="546" y="274" width="64" height="70" fill="#3B2417"/>
      <rect x="551" y="280" width="54" height="18" rx="1" fill="#4D301F"/>
      <rect x="571" y="287" width="14" height="3" rx="1" fill="#94A3B8"/>
      <rect x="551" y="302" width="54" height="18" rx="1" fill="#4D301F"/>
      <rect x="571" y="309" width="14" height="3" rx="1" fill="#94A3B8"/>
      <rect x="551" y="324" width="54" height="16" rx="1" fill="#4D301F"/>
      <rect x="571" y="330" width="14" height="3" rx="1" fill="#94A3B8"/>

      <!-- Desk Tabletop -->
      <rect x="256" y="254" width="386" height="16" rx="3" fill="#6E462C"/>
      <rect x="256" y="254" width="386" height="4" rx="2" fill="#8C5C3B"/>
      <rect x="256" y="266" width="386" height="4" fill="#4A2E1E"/>

      <!-- Retro Desk Lamp (Left of CRT TV) -->
      <rect x="266" y="248" width="28" height="6" rx="2" fill="#334155"/>
      <line x1="278" y1="248" x2="270" y2="212" stroke="#64748B" stroke-width="4" stroke-linecap="round"/>
      <line x1="270" y1="212" x2="294" y2="184" stroke="#64748B" stroke-width="4" stroke-linecap="round"/>
      <circle cx="270" cy="212" r="3.5" fill="#94A3B8"/>
      <polygon points="282,188 308,188 302,174 288,174" fill="#F59E0B"/>
      <rect x="285" y="188" width="20" height="4" fill="#FEF08A"/>

      <!-- Desk Mat + Mechanical Keyboard + Mouse -->
      <rect x="352" y="253" width="184" height="5" rx="1.5" fill="#1E293B"/>
      <rect x="372" y="249" width="108" height="7" rx="2" fill="#0F172A" stroke="#334155" stroke-width="1"/>
      <!-- Glowing Keycap Row -->
      <rect x="376" y="251" width="100" height="2.5" fill="url(#rgbStrip)" opacity="0.9"/>
      <!-- Mouse -->
      <rect x="494" y="250" width="20" height="6" rx="3" fill="#1E293B" stroke="#38BDF8" stroke-width="0.9"/>

      <!-- Steaming Coffee Mug (Right of TV) -->
      <g id="coffee-mug">
        <g class="steam-1">
          <rect x="604" y="212" width="3" height="7" rx="1" fill="#E2E8F0" opacity="0.65"/>
          <rect x="607" y="206" width="3" height="6" rx="1" fill="#E2E8F0" opacity="0.45"/>
        </g>
        <g class="steam-2">
          <rect x="613" y="214" width="3" height="7" rx="1" fill="#E2E8F0" opacity="0.65"/>
          <rect x="610" y="208" width="3" height="6" rx="1" fill="#E2E8F0" opacity="0.45"/>
        </g>
        <rect x="598" y="230" width="22" height="24" rx="3" fill="#F1F5F9"/>
        <rect x="600" y="230" width="18" height="4" fill="#78350F"/>
        <rect x="602" y="239" width="14" height="6" rx="1" fill="#38BDF8" opacity="0.85"/>
        <rect x="620" y="235" width="7" height="12" rx="3" fill="none" stroke="#CBD5E1" stroke-width="3"/>
      </g>

      <!-- Pixel Office Chair (tucked cleanly beneath desk) -->
      <g id="office-chair">
        <rect x="404" y="274" width="84" height="26" rx="5" fill="#1E293B" stroke="#334155" stroke-width="1.5"/>
        <rect x="412" y="279" width="68" height="14" rx="3" fill="#28354D"/>
        <rect x="400" y="300" width="92" height="10" rx="3" fill="#182032"/>
        <!-- Pneumatic Stem & Casters -->
        <rect x="442" y="310" width="8" height="30" fill="#475569"/>
        <rect x="412" y="338" width="68" height="6" rx="2" fill="#334155"/>
        <circle cx="416" cy="346" r="4" fill="#0F172A"/>
        <circle cx="446" cy="346" r="4" fill="#0F172A"/>
        <circle cx="476" cy="346" r="4" fill="#0F172A"/>
      </g>
    </g>
    """

    # Floor plank lines
    planks = []
    for py in (326, 344, 362, 380, 396):
        planks.append(f'<line x1="0" y1="{py}" x2="900" y2="{py}" stroke="#1C120E" stroke-width="1.5" opacity="0.65"/>')
    for px, py in [(120, 326), (340, 326), (590, 326), (780, 326), (220, 344), (490, 344), (710, 344), (160, 362), (430, 362), (650, 362), (280, 380), (540, 380), (810, 380)]:
        planks.append(f'<line x1="{px}" y1="{py}" x2="{px}" y2="{py + 18}" stroke="#1C120E" stroke-width="1.5" opacity="0.5"/>')

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 410" width="900" height="410" role="img" aria-label="Real-time Semarang pixel developer room">
  <defs>
    <clipPath id="frameClip"><rect x="0" y="0" width="900" height="410" rx="16"/></clipPath>
    <clipPath id="windowClip"><rect x="46" y="52" width="192" height="140" rx="2"/></clipPath>
    <clipPath id="crtScreenClip"><rect x="321" y="122" width="228" height="91"/></clipPath>

    <linearGradient id="wallGrad" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#111629"/>
      <stop offset="100%" stop-color="#1A223A"/>
    </linearGradient>
    <linearGradient id="floorGrad" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#34231A"/>
      <stop offset="100%" stop-color="#221611"/>
    </linearGradient>
    <linearGradient id="skyGrad" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{top}"/>
      <stop offset="55%" stop-color="{mid}"/>
      <stop offset="100%" stop-color="{bot}"/>
    </linearGradient>
    <linearGradient id="neonSignGrad" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#38BDF8"/>
      <stop offset="50%" stop-color="#6EE7B7"/>
      <stop offset="100%" stop-color="#A78BFA"/>
    </linearGradient>
    <linearGradient id="crtGlow" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#0A1B24"/>
      <stop offset="50%" stop-color="#07131A"/>
      <stop offset="100%" stop-color="#091A22"/>
    </linearGradient>
    <linearGradient id="crtFadeTop" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#08161E" stop-opacity="0.95"/>
      <stop offset="100%" stop-color="#08161E" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="crtFadeBot" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#08161E" stop-opacity="0"/>
      <stop offset="100%" stop-color="#08161E" stop-opacity="0.95"/>
    </linearGradient>
    <linearGradient id="lampCone" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#FDE047" stop-opacity="0.28"/>
      <stop offset="100%" stop-color="#F59E0B" stop-opacity="0.02"/>
    </linearGradient>
    <linearGradient id="rgbStrip" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#38BDF8"/>
      <stop offset="33%" stop-color="#A78BFA"/>
      <stop offset="66%" stop-color="#F472B6"/>
      <stop offset="100%" stop-color="#34D399"/>
    </linearGradient>
    <radialGradient id="winSpill" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="{spill_color}" stop-opacity="0.20"/>
      <stop offset="100%" stop-color="{spill_color}" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="tvAmbient" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#22D3EE" stop-opacity="0.16"/>
      <stop offset="100%" stop-color="#22D3EE" stop-opacity="0"/>
    </radialGradient>

    <pattern id="scanlines" width="4" height="4" patternUnits="userSpaceOnUse">
      <rect x="0" y="0" width="4" height="2" fill="#000000"/>
    </pattern>

    <filter id="neonGlow" x="-20%" y="-40%" width="140%" height="180%">
      <feGaussianBlur stdDeviation="2.5" result="blur"/>
      <feMerge>
        <feMergeNode in="blur"/>
        <feMergeNode in="SourceGraphic"/>
      </feMerge>
    </filter>
  </defs>

  <style>
    @keyframes commitScroll {{
      0% {{ transform: translateY(0px); }}
      100% {{ transform: translateY(var(--scroll-dist, -128px)); }}
    }}
    @keyframes twinkle {{
      0%, 100% {{ opacity: 0.25; }}
      50% {{ opacity: 1; }}
    }}
    @keyframes cloudDrift {{
      0% {{ transform: translateX(-18px); }}
      50% {{ transform: translateX(18px); }}
      100% {{ transform: translateX(-18px); }}
    }}
    @keyframes rainFall {{
      0% {{ transform: translate(0px, 0px); }}
      100% {{ transform: translate(-26px, 144px); }}
    }}
    @keyframes lightningFlash {{
      0%, 92%, 96%, 100% {{ opacity: 0; }}
      93%, 95% {{ opacity: 0.95; }}
      94% {{ opacity: 0.2; }}
    }}
    @keyframes ledBlink {{
      0%, 49% {{ opacity: 1; }}
      50%, 100% {{ opacity: 0.28; }}
    }}
    @keyframes cursorBlink {{
      0%, 49% {{ opacity: 1; }}
      50%, 100% {{ opacity: 0; }}
    }}
    @keyframes steamRise {{
      0% {{ transform: translateY(4px); opacity: 0; }}
      35% {{ opacity: 0.75; }}
      100% {{ transform: translateY(-16px); opacity: 0; }}
    }}
    @keyframes clockTick {{
      from {{ transform: rotate(0deg); }}
      to {{ transform: rotate(360deg); }}
    }}
    @keyframes catBreathe {{
      0%, 100% {{ transform: translateY(0px); }}
      50% {{ transform: translateY(-1.8px); }}
    }}
    @keyframes tailTwitch {{
      0%, 82%, 100% {{ transform: rotate(0deg); }}
      88% {{ transform: rotate(-6deg); }}
      94% {{ transform: rotate(3deg); }}
    }}
    @keyframes tailWag {{
      0%, 100% {{ transform: rotate(-7deg); }}
      50% {{ transform: rotate(7deg); }}
    }}
    @keyframes catBlink {{
      0%, 92%, 100% {{ transform: scaleY(1); }}
      96% {{ transform: scaleY(0.1); }}
    }}
    @keyframes floatZ {{
      0% {{ transform: translate(0px, 6px); opacity: 0; }}
      25% {{ opacity: 0.95; }}
      100% {{ transform: translate(10px, -22px); opacity: 0; }}
    }}
    @keyframes plantSway {{
      0%, 100% {{ transform: rotate(-1.5deg); }}
      50% {{ transform: rotate(1.5deg); }}
    }}
    @keyframes signPulse {{
      0%, 100% {{ opacity: 1; }}
      50% {{ opacity: 0.88; }}
    }}

    .commit-scroll {{ animation: commitScroll 20s linear infinite; }}
    .star {{ animation: twinkle 2.8s ease-in-out infinite; }}
    .cloud-slow {{ animation: cloudDrift 18s ease-in-out infinite; }}
    .cloud-fast {{ animation: cloudDrift 11s ease-in-out infinite; }}
    .rain-a {{ animation: rainFall 0.85s linear infinite; }}
    .rain-b {{ animation: rainFall 1.15s linear infinite; }}
    .lightning {{ animation: lightningFlash 6.5s linear infinite; }}
    .led-blink {{ animation: ledBlink 1.8s steps(2, end) infinite; }}
    .cursor-blink {{ animation: cursorBlink 1.05s steps(2, end) infinite; }}
    .steam-1 {{ animation: steamRise 2.6s ease-out infinite; }}
    .steam-2 {{ animation: steamRise 2.6s ease-out 1.2s infinite; }}
    .clock-sec {{ animation: clockTick 60s linear infinite; }}
    .cat-breathe {{ animation: catBreathe 3.4s ease-in-out infinite; }}
    .cat-tail-sleep {{ transform-origin: 716px 332px; animation: tailTwitch 5s ease-in-out infinite; }}
    .cat-tail-wag {{ transform-origin: 716px 326px; animation: tailWag 2.4s ease-in-out infinite; }}
    .cat-eyes {{ transform-origin: 756px 290px; animation: catBlink 4.2s ease-in-out infinite; }}
    .zzz-1 {{ animation: floatZ 3.2s ease-out 0s infinite; }}
    .zzz-2 {{ animation: floatZ 3.2s ease-out 1.0s infinite; }}
    .zzz-3 {{ animation: floatZ 3.2s ease-out 2.0s infinite; }}
    .plant-sway {{ animation: plantSway 5.5s ease-in-out infinite; }}
    .sign-pulse {{ animation: signPulse 4s ease-in-out infinite; }}
  </style>

  <g clip-path="url(#frameClip)">
    <!-- Room Wall -->
    <rect x="0" y="0" width="900" height="310" fill="url(#wallGrad)"/>
    <!-- Subtle Vertical Architectural Wall Panels -->
    <g stroke="#222C4A" stroke-width="1" opacity="0.35">
      <line x1="90" y1="0" x2="90" y2="300"/>
      <line x1="180" y1="0" x2="180" y2="300"/>
      <line x1="270" y1="0" x2="270" y2="300"/>
      <line x1="360" y1="0" x2="360" y2="300"/>
      <line x1="450" y1="0" x2="450" y2="300"/>
      <line x1="540" y1="0" x2="540" y2="300"/>
      <line x1="630" y1="0" x2="630" y2="300"/>
      <line x1="720" y1="0" x2="720" y2="300"/>
      <line x1="810" y1="0" x2="810" y2="300"/>
    </g>

    <!-- Ambient Atmospheric Glows -->
    <ellipse cx="142" cy="140" rx="170" ry="135" fill="url(#winSpill)"/>
    <ellipse cx="445" cy="180" rx="210" ry="135" fill="url(#tvAmbient)"/>

    <!-- Baseboard Trim -->
    <rect x="0" y="298" width="900" height="12" fill="#232C45"/>
    <rect x="0" y="298" width="900" height="2" fill="#364366"/>

    <!-- Wooden Floor -->
    <rect x="0" y="310" width="900" height="100" fill="url(#floorGrad)"/>
    {"".join(planks)}

    <!-- LEFT: SEMARANG REAL-TIME WEATHER WINDOW -->
    <g id="semarang-window">
      <!-- Outer Frame -->
      <rect x="36" y="42" width="212" height="160" rx="6" fill="#232C46" stroke="#39466B" stroke-width="2"/>
      <!-- Clipped Dynamic Weather + Skyline -->
      <g clip-path="url(#windowClip)">
        {window_inner}
      </g>
      <!-- Window Cross Mullions -->
      <rect x="139" y="52" width="6" height="140" fill="#232C46"/>
      <rect x="46" y="122" width="192" height="6" fill="#232C46"/>
      <!-- Glass Reflection Diagonal -->
      <polygon points="52,58 84,58 58,92 52,92" fill="#FFFFFF" opacity="0.08"/>
      <polygon points="150,58 172,58 154,84 150,84" fill="#FFFFFF" opacity="0.06"/>
      <!-- Window Sill -->
      <rect x="28" y="198" width="228" height="12" rx="3" fill="#354163"/>
      <rect x="28" y="198" width="228" height="3" rx="1.5" fill="#4C5B85"/>
      <!-- Real-Time Weather HUD Pill -->
      <rect x="36" y="216" width="212" height="20" rx="5" fill="#0D1323" stroke="#283553" stroke-width="1"/>
      <circle cx="46" cy="226" r="3" fill="{spill_color}"/>
      <text x="54" y="229.2" font-family="ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"
            font-size="8.2" font-weight="700" fill="#CBD5E1">{esc(truncate(weather_hud, 36))}</text>
    </g>

    <!-- Potted Monstera Plant -->
    {plant_block}

    <!-- CENTER TOP: GLOWING NEON PIXEL NAMEPLATE ('HI THERE') -->
    <g id="neon-sign" class="sign-pulse">
      <line x1="364" y1="0" x2="364" y2="14" stroke="#334155" stroke-width="2"/>
      <line x1="534" y1="0" x2="534" y2="14" stroke="#334155" stroke-width="2"/>
      <rect x="322" y="14" width="254" height="48" rx="8" fill="#0D1324" stroke="url(#neonSignGrad)" stroke-width="2.2"/>
      <rect x="327" y="19" width="244" height="38" rx="5" fill="#111A30"/>
      <!-- Corner Accent Pixels -->
      <rect x="332" y="24" width="4" height="4" fill="#38BDF8" opacity="0.8"/>
      <rect x="562" y="24" width="4" height="4" fill="#A78BFA" opacity="0.8"/>
      <rect x="332" y="48" width="4" height="4" fill="#6EE7B7" opacity="0.8"/>
      <rect x="562" y="48" width="4" height="4" fill="#38BDF8" opacity="0.8"/>
      {sign_pixels}
    </g>

    <!-- RIGHT WALL: POSTER, LIVE SEMARANG CLOCK & LANGUAGE BOOKSHELF -->
    {poster_block}
    {clock_block}
    {bookshelf_block}

    <!-- CENTER: DESK + LAMP + COFFEE + CHAIR + RETRO CRT COMMIT TV -->
    {desk_block}
    {tv_block}

    <!-- RIGHT FLOOR: ANIMATED PIXEL CAT ON RUG -->
    {cat_block}

    <!-- Subtle Bottom Status Strip -->
    <g opacity="0.82">
      <rect x="20" y="382" width="166" height="18" rx="4" fill="#0C111E" opacity="0.72"/>
      <circle cx="30" cy="391" r="2.8" fill="#34D399"/>
      <text x="38" y="394" font-family="ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"
            font-size="8" fill="#94A3B8">CAT: <tspan fill="#FDE68A" font-weight="700">{cat_badge}</tspan> · HUM {weather['humidity']}%</text>

      <rect x="688" y="382" width="192" height="18" rx="4" fill="#0C111E" opacity="0.72"/>
      <text x="784" y="394" text-anchor="middle" font-family="ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"
            font-size="8" fill="#94A3B8">LIVE SYNC · {esc(data['generated_at'])}</text>
    </g>
  </g>

  <!-- Outer Crisp Frame Border -->
  <rect x="1" y="1" width="898" height="408" rx="15" fill="none" stroke="#283553" stroke-width="2"/>
</svg>
"""
