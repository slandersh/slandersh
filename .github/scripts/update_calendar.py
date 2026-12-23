#!/usr/bin/env python3
"""Generate a themed contribution calendar SVG for a GitHub profile.

Data source: GitHub GraphQL API (contribution calendar, last year).
The calendar is rendered as a GitHub-style grid (weeks x weekdays) with a
dark grey for empty days and bright cyan for days with contributions.
The owner is taken from the repository (GITHUB_REPOSITORY env var),
so the same script works unchanged on every profile repo.
"""
import json
import os
import urllib.request
from datetime import date, timedelta

OWNER = os.environ.get("GITHUB_REPOSITORY", "slanders991/slanders991").split("/")[0]
TOKEN = os.environ.get("GITHUB_TOKEN", "")
OUT = os.path.join(os.path.dirname(__file__), "..", "..", "assets", "calendar.svg")

QUERY = """
query($login: String!) {
  user(login: $login) {
    contributionsCollection {
      contributionCalendar {
        weeks {
          contributionDays { date contributionCount color }
        }
      }
    }
  }
}
"""


def fetch_calendar():
    data = json.dumps({"query": QUERY, "variables": {"login": OWNER}}).encode()
    req = urllib.request.Request(
        "https://api.github.com/graphql", data=data,
        headers={"Content-Type": "application/json",
                 "Authorization": f"Bearer {TOKEN}"},
    )
    with urllib.request.urlopen(req) as resp:
        payload = json.load(resp)
    weeks = payload["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
    days = []
    for week in weeks:
        for day in week["contributionDays"]:
            days.append(day)
    return days


def cell_color(count):
    if count <= 0:
        return "#161b22"
    if count < 3:
        return "#0e7490"
    if count < 6:
        return "#06b6d4"
    return "#22d3ee"


def render(days):
    today = date.today()
    start = today - timedelta(days=364)
    by_date = {d["date"]: d["contributionCount"] for d in days}
    cell, gap = 11, 3
    step = cell + gap
    cols = 53
    rows = 7
    width = cols * step + 90
    height = rows * step + 78
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img" aria-label="Kalender commit {OWNER}">',
        f'<rect width="{width}" height="{height}" rx="8" fill="#0d1117"/>',
        f'<text x="16" y="24" font-family="sans-serif" font-size="13" fill="#e6edf3">Kontribusi {OWNER} — 1 tahun terakhir</text>',
    ]
    month_labels = ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agu", "Sep", "Okt", "Nov", "Des"]
    cur = start
    seen_months = set()
    for col in range(cols):
        d = cur + timedelta(weeks=col)
        if d.month not in seen_months:
            seen_months.add(d.month)
            parts.append(
                f'<text x="{16 + col * step}" y="40" font-family="sans-serif" font-size="9" fill="#8b949e">{month_labels[d.month - 1]}</text>'
            )
    for col in range(cols):
        for row in range(rows):
            d = start + timedelta(weeks=col, days=row)
            if d > today:
                continue
            count = by_date.get(d.isoformat(), 0)
            x = 16 + col * step
            y = 48 + row * step
            parts.append(
                f'<rect x="{x}" y="{y}" width="{cell}" height="{cell}" rx="2" fill="{cell_color(count)}"><title>{d.isoformat()}: {count} kontribusi</title></rect>'
            )
    ly = height - 10
    parts.append(f'<text x="{width - 118}" y="{ly}" font-family="sans-serif" font-size="9" fill="#8b949e">Sedikit</text>')
    for i, c in enumerate(["#161b22", "#0e7490", "#06b6d4", "#22d3ee"]):
        parts.append(f'<rect x="{width - 82 + i * 14}" y="{ly - 9}" width="11" height="11" rx="2" fill="{c}"/>')
    parts.append(f'<text x="{width - 22}" y="{ly}" font-family="sans-serif" font-size="9" fill="#8b949e">Banyak</text>')
    parts.append("</svg>")
    return "\n".join(parts) + "\n"


def main():
    days = fetch_calendar()
    svg = render(days)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(svg)
    print(f"Wrote {OUT} ({len(svg)} bytes, {len(days)} days, owner={OWNER})")


if __name__ == "__main__":
    main()
