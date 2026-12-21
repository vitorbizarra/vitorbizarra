"""Generate the activity cards from the GitHub GraphQL API.

Usage: GH_TOKEN=... GH_USER=vitorbizarra python profile/gen_stats.py

The workflow's GITHUB_TOKEN is enough. Contribution counts include private
activity only if the profile shows it. Languages cover public, non-fork
repositories. Any API error aborts before a file is written, so the last good
version stays in place.
"""
import json
import os
import urllib.request
from datetime import date, datetime, timezone

from theme import DISPLAY, SHADOW, fmt, icon, motion, save, tag, text, tile

EASE = "cubic-bezier(0.2,0.8,0.2,1)"
LANGUAGE_LIMIT = 5
MONTHS = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]

PROFILE_QUERY = """query($login: String!) {
  user(login: $login) {
    createdAt
    publicRepositories: repositories(ownerAffiliations: OWNER, privacy: PUBLIC) { totalCount }
    privateRepositories: repositories(ownerAffiliations: OWNER, privacy: PRIVATE) { totalCount }
    contributionsCollection {
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionCount contributionLevel } }
      }
    }
  }
}"""

YEAR_QUERY = """query($login: String!, $from: DateTime!, $to: DateTime!) {
  user(login: $login) {
    contributionsCollection(from: $from, to: $to) { contributionCalendar { totalContributions } }
  }
}"""

LANGUAGES_QUERY = """query($login: String!, $cursor: String) {
  user(login: $login) {
    repositories(first: 100, after: $cursor, ownerAffiliations: OWNER, privacy: PUBLIC, isFork: false) {
      pageInfo { hasNextPage endCursor }
      nodes { languages(first: 20) { edges { size node { name } } } }
    }
  }
}"""

LEVELS = ["NONE", "FIRST_QUARTILE", "SECOND_QUARTILE", "THIRD_QUARTILE", "FOURTH_QUARTILE"]


def number(n):
    return f"{n:,}".replace(",", ".")


def query(token, document, **variables):
    request = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": document, "variables": variables}).encode(),
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        payload = json.load(response)
    if payload.get("errors"):
        raise RuntimeError(payload["errors"])
    return payload["data"]["user"]


def collect(token, login):
    profile = query(token, PROFILE_QUERY, login=login)
    calendar = profile["contributionsCollection"]["contributionCalendar"]
    since = int(profile["createdAt"][:4])

    total = 0
    for year in range(since, datetime.now(timezone.utc).year + 1):
        result = query(token, YEAR_QUERY, login=login,
                       **{"from": f"{year}-01-01T00:00:00Z", "to": f"{year}-12-31T23:59:59Z"})
        total += result["contributionsCollection"]["contributionCalendar"]["totalContributions"]

    # Average each language's share per repository, so one big codebase does not dominate.
    shares, counted, cursor = {}, 0, None
    while True:
        page = query(token, LANGUAGES_QUERY, login=login, cursor=cursor)["repositories"]
        for repository in page["nodes"]:
            edges = repository["languages"]["edges"]
            if not edges:
                continue
            counted += 1
            size = sum(edge["size"] for edge in edges)
            for edge in edges:
                name = edge["node"]["name"]
                shares[name] = shares.get(name, 0) + edge["size"] / size
        if not page["pageInfo"]["hasNextPage"]:
            break
        cursor = page["pageInfo"]["endCursor"]

    ranked = sorted(shares.items(), key=lambda item: -item[1])[:LANGUAGE_LIMIT]
    return {
        "since": since,
        "total": total,
        "last_year": calendar["totalContributions"],
        "public_repositories": profile["publicRepositories"]["totalCount"],
        # Zero unless the token can read private repositories (see PROFILE_TOKEN in the workflow).
        "private_repositories": profile["privateRepositories"]["totalCount"],
        "weeks": calendar["weeks"],
        "languages": [(name, share / max(counted, 1)) for name, share in ranked],
    }


def longest_streak(days):
    best = current = 0
    for day in days:
        current = current + 1 if day["contributionCount"] else 0
        best = max(best, current)
    return best


def heatmap(data):
    w = 828 - SHADOW
    pitch, cell = 14, 11
    weeks = data["weeks"][-53:]
    left = w - 24 - len(weeks) * pitch + (pitch - cell)
    top = 82
    h = top + 7 * pitch + 50

    def draw(t):
        parts = [
            motion(".c{animation:pop .5s " + EASE + " both;transform-box:fill-box;transform-origin:center}",
                   "@keyframes pop{from{opacity:0;transform:scale(.3)}}"),
            tile(0, 0, w, h, t),
            tag(24, 36, "contribuições", t, "calendar"),
            text(w - 24, 36, f'{number(data["last_year"])} nos últimos 12 meses', 12, t["ink"], weight=700, anchor="end"),
        ]
        for label, row in (("seg", 1), ("qua", 3), ("sex", 5)):
            parts.append(text(24, top + row * pitch + 9.5, label, 10, t["muted"], weight=700))
        last_month = None
        for col, week in enumerate(weeks):
            x = left + col * pitch
            first = date.fromisoformat(week["contributionDays"][0]["date"])
            if first.month != last_month and first.day <= 7 and col < len(weeks) - 1:
                parts.append(text(x, top - 12, MONTHS[first.month - 1], 10, t["muted"], weight=700))
                last_month = first.month
            for day in week["contributionDays"]:
                weekday = date.fromisoformat(day["date"]).isoweekday() % 7
                level = LEVELS.index(day["contributionLevel"])
                stroke = f' stroke="{t["line"]}" stroke-width="1.5"' if level == 4 else ""
                parts.append(f'<rect class="c" style="animation-delay:{col * 0.012:.3f}s" x="{x}" '
                             f'y="{top + weekday * pitch}" width="{cell}" height="{cell}" rx="2.5" '
                             f'fill="{t["levels"][level]}"{stroke}/>')
        ly = top + 7 * pitch + 26
        legend_x = w - 24 - 5 * pitch - 34
        parts.append(text(legend_x - 8, ly + 9, "menos", 10, t["muted"], weight=700, anchor="end"))
        for i, color in enumerate(t["levels"]):
            parts.append(f'<rect x="{legend_x + i * pitch}" y="{ly}" width="{cell}" height="{cell}" rx="2.5" fill="{color}"/>')
        parts.append(text(legend_x + 5 * pitch + 4, ly + 9, "mais", 10, t["muted"], weight=700))
        parts.append(text(24, ly + 9, f"Atualizado em {date.today().strftime('%d/%m/%Y')}", 10, t["muted"], weight=700))
        return "".join(parts)

    save("stats-heatmap", 828, h + SHADOW,
         f'Mapa de contribuições no GitHub: {number(data["last_year"])} nos últimos 12 meses', draw)


def totals(data):
    w, h = 412 - SHADOW, 236
    days = [day for week in data["weeks"] for day in week["contributionDays"]]
    best = longest_streak(days)
    rows = [
        ("Contribuições, 12 meses", number(data["last_year"])),
        (f'Contribuições desde {data["since"]}', number(data["total"])),
        ("Dias ativos, 12 meses", number(sum(1 for day in days if day["contributionCount"]))),
        ("Maior sequência", f"{best} dias"),
        ("Repositórios públicos", number(data["public_repositories"])),
    ]

    def draw(t):
        parts = [tile(0, 0, w, h, t), tag(24, 36, "totais", t, "signal")]
        for i, (label, value) in enumerate(rows):
            y = 76 + i * 34
            if i:
                parts.append(f'<line x1="24" y1="{y - 22}" x2="{w - 24}" y2="{y - 22}" stroke="{t["line"]}" '
                             f'stroke-width="1.5" stroke-dasharray="2 5" stroke-linecap="round" opacity=".5"/>')
            parts.append(text(24, y, label, 13, t["muted"]))
            parts.append(text(w - 24, y, value, 15, t["ink"], weight=700, family=DISPLAY, anchor="end"))
        return "".join(parts)

    save("stats-totals", 412, h + SHADOW, "Totais. " + ". ".join(f"{a}: {b}" for a, b in rows), draw)


def languages(data):
    w, h = 412 - SHADOW, 236
    top_share = data["languages"][0][1] if data["languages"] else 1
    bar_x, bar_w = 132, w - 132 - 70

    def draw(t):
        parts = [
            motion(".bar{animation:grow 1.2s " + EASE + " both;transform-box:fill-box;transform-origin:0 50%}",
                   "@keyframes grow{from{transform:scaleX(0)}}"),
            tile(0, 0, w, h, t),
            tag(24, 36, "linguagens", t, "code"),
            text(w - 24, 36, "média por repo público", 11, t["muted"], anchor="end"),
        ]
        for i, (name, share) in enumerate(data["languages"]):
            y = 62 + i * 34
            parts.append(text(24, y + 13, name, 13, t["ink"], weight=700))
            parts.append(f'<rect x="{bar_x + 1}" y="{y + 1}" width="{bar_w - 2}" height="16" rx="4" '
                         f'fill="{t["surface2"]}" stroke="{t["line"]}" stroke-width="2"/>')
            width = max(4, (bar_w - 6) * share / top_share)
            parts.append(f'<rect class="bar" style="animation-delay:{0.1 + i * 0.08:.2f}s" x="{bar_x + 3}" y="{y + 3}" '
                         f'width="{fmt(width)}" height="12" rx="2" fill="{t["accent"]}"/>')
            parts.append(text(w - 24, y + 13, f"{share * 100:.0f}%".replace(".", ","), 13, t["ink"], weight=700,
                              family=DISPLAY, anchor="end"))
        return "".join(parts)

    title = "Linguagens mais usadas nos repositórios públicos: " + ", ".join(
        f"{name} {share * 100:.0f}%" for name, share in data["languages"])
    save("stats-languages", 412, h + SHADOW, title, draw)


def more_repositories(data):
    """The last project card: how many repositories there are.

    With a token that reads private repositories the card counts them all;
    with the workflow's default token it counts, and says, public ones only.
    """
    from gen_assets import PROJECT_H

    w, h = 412 - SHADOW, PROJECT_H
    private = data["private_repositories"]
    count = number(data["public_repositories"] + private)
    label = "repositórios no GitHub" if private else "repositórios públicos no GitHub"

    def draw(t):
        parts = [
            tile(0, 0, w, h, t, fill=t["surface2"]),
            icon("github", 24, 28, 40, t["ink"]),
            icon("arrow-up-right", w - 46, 22, 22, t["ink"], stroke_width=2.6),
            text(22, h - 64, count, 56, t["ink"], weight=700, family=DISPLAY, spacing=-2.5),
            text(24, h - 32, label, 14, t["ink"], weight=700),
        ]
        if private:
            parts.append(text(24, h - 14, f'{number(data["public_repositories"])} públicos · {number(private)} privados',
                              11, t["muted"], weight=700))
        return "".join(parts)

    save("project-more", 412, h + SHADOW, f"{count} {label}", draw)


if __name__ == "__main__":
    data = collect(os.environ["GH_TOKEN"], os.environ.get("GH_USER", "vitorbizarra"))
    heatmap(data)
    totals(data)
    languages(data)
    more_repositories(data)
    print(json.dumps({k: v for k, v in data.items() if k != "weeks"}, ensure_ascii=False))
