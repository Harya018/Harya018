#!/usr/bin/env python3
"""
Renders an animated "contribution activity" graph (last 31 days) from the
GitHub GraphQL API into generated/activity-graph.svg.

Runs inside .github/workflows/profile-graphs.yml with the built-in
GITHUB_TOKEN. Locally:  GITHUB_TOKEN=<token> python scripts/activity_graph.py
"""
from __future__ import annotations

import datetime as dt
import json
import os
import sys
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from generate_assets import C, card, esc  # noqa: E402  (shared palette + card frame)

USERNAME = os.environ.get("USERNAME", "Harya018")
DAYS = 31
OUT = Path(__file__).resolve().parent.parent / "generated" / "activity-graph.svg"

QUERY = """
query($login: String!) {
  user(login: $login) {
    contributionsCollection {
      contributionCalendar {
        weeks { contributionDays { date contributionCount } }
      }
    }
  }
}
"""


def fetch(token: str) -> list[tuple[dt.date, int]]:
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": USERNAME}}).encode(),
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=30) as r:
        payload = json.load(r)
    if "errors" in payload:
        raise SystemExit(f"GraphQL error: {payload['errors']}")
    weeks = payload["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
    days = [
        (dt.date.fromisoformat(d["date"]), d["contributionCount"])
        for w in weeks for d in w["contributionDays"]
    ]
    days.sort()
    return days[-DAYS:]


def render(days: list[tuple[dt.date, int]]) -> str:
    w, h = 900, 320
    left, right, top, bottom = 56, 876, 96, 262
    counts = [c for _, c in days]
    peak = max(counts) or 1
    ymax = max(4, peak + (-peak % 4))  # round up to a multiple of 4 for clean gridlines
    n = len(days)

    def X(i: int) -> float:
        return left + (right - left) * i / (n - 1)

    def Y(v: float) -> float:
        return bottom - (bottom - top) * v / ymax

    pts = [(X(i), Y(c)) for i, c in enumerate(counts)]

    # smooth path (Catmull-Rom -> cubic Bezier), clamped so it never dips below the axis
    d = f"M{pts[0][0]:.1f},{pts[0][1]:.1f}"
    for i in range(n - 1):
        p0 = pts[i - 1] if i else pts[i]
        p1, p2 = pts[i], pts[i + 1]
        p3 = pts[i + 2] if i + 2 < n else p2
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, min(bottom, p1[1] + (p2[1] - p0[1]) / 6))
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, min(bottom, p2[1] - (p3[1] - p1[1]) / 6))
        d += f" C{c1[0]:.1f},{c1[1]:.1f} {c2[0]:.1f},{c2[1]:.1f} {p2[0]:.1f},{p2[1]:.1f}"
    area = d + f" L{right},{bottom} L{left},{bottom} Z"

    total = sum(counts)
    active = sum(1 for c in counts if c)
    best_i = max(range(n), key=lambda i: counts[i])

    style = """
      .ln{stroke-dasharray:2600;stroke-dashoffset:2600;animation:draw 2.6s cubic-bezier(.6,0,.2,1) .3s forwards}
      @keyframes draw{to{stroke-dashoffset:0}}
      .ar{opacity:0;animation:fade 1.2s ease 1.6s forwards}
      @keyframes fade{to{opacity:1}}
      .pt{opacity:0;animation:pop .35s ease forwards}
      @keyframes pop{from{opacity:0}to{opacity:1}}
      .scan{animation:scan 6s ease-in-out 3s infinite}
      @keyframes scan{0%{transform:translateX(0);opacity:0}10%{opacity:.8}90%{opacity:.8}100%{transform:translateX(820px);opacity:0}}
    """
    defs = (
        f'<linearGradient id="af" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{C["cyan"]}" stop-opacity=".35"/>'
        f'<stop offset="1" stop-color="{C["blue"]}" stop-opacity="0"/></linearGradient>'
        f'<linearGradient id="lf" x1="0" x2="1"><stop offset="0" stop-color="{C["blue"]}"/><stop offset="1" stop-color="{C["cyan"]}"/></linearGradient>'
        f'<linearGradient id="sc" x1="0" x2="1"><stop offset="0" stop-color="{C["cyan"]}" stop-opacity="0"/>'
        f'<stop offset="1" stop-color="{C["cyan"]}" stop-opacity=".25"/></linearGradient>'
    )
    p: list[str] = []
    p.append(
        f'<text x="28" y="42" class="mono" font-size="11.5" letter-spacing="2" fill="{C["cyan"]}">CONTRIBUTION ACTIVITY</text>'
        f'<text x="28" y="68" class="sans" font-size="15" fill="{C["muted"]}">Last {n} days · '
        f'{days[0][0]:%d %b} → {days[-1][0]:%d %b %Y}</text>'
    )
    stats = [("total", total), ("active days", active), ("best day", peak)]
    x = 876
    for label, val in reversed(stats):
        p.append(
            f'<text x="{x}" y="46" text-anchor="end" class="sans" font-size="22" font-weight="700" fill="{C["ice"]}">{val}</text>'
            f'<text x="{x}" y="66" text-anchor="end" class="mono" font-size="10" letter-spacing="1" fill="{C["dim"]}">{esc(label.upper())}</text>'
        )
        x -= 110
    for k in range(5):
        v = ymax * k / 4
        y = Y(v)
        p.append(
            f'<line x1="{left}" y1="{y:.1f}" x2="{right}" y2="{y:.1f}" stroke="{C["line"]}" stroke-dasharray="{"0" if k == 0 else "3 5"}"/>'
            f'<text x="{left - 12}" y="{y + 4:.1f}" text-anchor="end" class="mono" font-size="10" fill="{C["dim"]}">{v:g}</text>'
        )
    for i, (day, _) in enumerate(days):
        if i % 5 == 0 or i == n - 1:
            p.append(f'<text x="{X(i):.1f}" y="{bottom + 22}" text-anchor="middle" class="mono" font-size="10" fill="{C["dim"]}">{day:%d %b}</text>')
    p.append(f'<rect class="scan" x="{left - 60}" y="{top - 6}" width="60" height="{bottom - top + 6}" fill="url(#sc)" opacity="0"/>')
    p.append(f'<path class="ar" d="{area}" fill="url(#af)"/>')
    p.append(f'<path class="ln" d="{d}" fill="none" stroke="url(#lf)" stroke-width="2.6" stroke-linecap="round" filter="url(#glow)"/>')
    for i, (x_, y_) in enumerate(pts):
        if counts[i] == 0:
            continue
        delay = 0.3 + 2.6 * i / (n - 1)
        hot = i == best_i and peak > 0
        p.append(
            f'<circle class="pt" style="animation-delay:{delay:.2f}s" cx="{x_:.1f}" cy="{y_:.1f}" r="{4.5 if hot else 3}" '
            f'fill="{C["amber"] if hot else C["navy"]}" stroke="{C["amber"] if hot else C["cyan"]}" stroke-width="1.6">'
            f'<title>{days[i][0]:%d %b %Y}: {counts[i]} contributions</title></circle>'
        )
    return card(w, h, "".join(p), f"Contribution activity for {USERNAME}, last {n} days: {total} contributions",
                defs=defs, style=style)


def main() -> None:
    token = os.environ.get("GITHUB_TOKEN")
    if not token:
        raise SystemExit("Set GITHUB_TOKEN to run this script.")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(render(fetch(token)), encoding="utf-8")
    print(f"wrote {OUT.relative_to(OUT.parent.parent)}")


if __name__ == "__main__":
    main()
