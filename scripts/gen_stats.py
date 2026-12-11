"""Render F1-themed SVG cards from live GitHub data.

Writes f1-season-stats.svg, f1-career.svg and f1-live-timing.svg into <out_dir>.
Runs in GitHub Actions with GITHUB_TOKEN; stdlib only.
    python scripts/gen_stats.py <user> <out_dir>             # live
    python scripts/gen_stats.py <user> <out_dir> data.json   # from a fixture
"""
import json, os, sys, datetime, urllib.request
from xml.sax.saxutils import escape as esc

SANS = "'Segoe UI', 'Helvetica Neue', Helvetica, Arial, sans-serif"
MONO = "SFMono-Regular, Consolas, 'Liberation Mono', Menlo, monospace"

QUERY = """
query($login: String!) {
  user(login: $login) {
    createdAt
    followers { totalCount }
    recent: repositories(first: 7, ownerAffiliations: OWNER, isFork: false, privacy: PUBLIC,
                         orderBy: {field: PUSHED_AT, direction: DESC}) {
      nodes { name pushedAt stargazerCount description primaryLanguage { name color } }
    }
    pullRequests { totalCount }
    issues { totalCount }
    repositories(first: 100, ownerAffiliations: OWNER, isFork: false, privacy: PUBLIC) {
      totalCount
      nodes {
        stargazerCount
        languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
          edges { size node { name color } }
        }
      }
    }
    contributionsCollection {
      totalCommitContributions
      restrictedContributionsCount
      contributionCalendar {
        totalContributions
        weeks { contributionDays { contributionCount date } }
      }
    }
  }
}"""


def gql(query, variables):
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query, "variables": variables}).encode(),
        headers={"Authorization": f"bearer {os.environ['GITHUB_TOKEN']}", "Content-Type": "application/json"},
    )
    data = json.load(urllib.request.urlopen(req, timeout=60))
    if "errors" in data:
        raise SystemExit(f"GraphQL errors: {data['errors']}")
    return data["data"]["user"]


def fetch(login):
    u = gql(QUERY, {"login": login})
    first, now = int(u["createdAt"][:4]), datetime.date.today().year
    parts = [
        f'y{y}: contributionsCollection(from: "{y}-01-01T00:00:00Z", to: "{y}-12-31T23:59:59Z") '
        "{ totalCommitContributions totalPullRequestContributions restrictedContributionsCount "
        "contributionCalendar { totalContributions } }"
        for y in range(first, now + 1)
    ]
    years = gql("query($login: String!) { user(login: $login) { " + " ".join(parts) + " } }", {"login": login})
    u["seasons"] = [
        {"year": y, "total": years[f"y{y}"]["contributionCalendar"]["totalContributions"],
         "commits": years[f"y{y}"]["totalCommitContributions"] + years[f"y{y}"]["restrictedContributionsCount"],
         "prs": years[f"y{y}"]["totalPullRequestContributions"]}
        for y in range(first, now + 1)
    ]
    return u


def summarize(u):
    cc = u["contributionsCollection"]
    days = [d for w in cc["contributionCalendar"]["weeks"] for d in w["contributionDays"]]
    days.sort(key=lambda d: d["date"])
    langs = {}
    for repo in u["repositories"]["nodes"]:
        for e in repo["languages"]["edges"]:
            n = e["node"]["name"]
            langs.setdefault(n, [0, e["node"]["color"] or "#888"])[0] += e["size"]
    top = sorted(langs.items(), key=lambda kv: -kv[1][0])[:6]
    total = sum(v[0] for _, v in top) or 1
    # current streak (today may still be empty) + best streak
    best = run = 0
    for d in days:
        run = run + 1 if d["contributionCount"] else 0
        best = max(best, run)
    cur, seq = 0, list(reversed(days))
    if seq and seq[0]["contributionCount"] == 0:
        seq = seq[1:]
    for d in seq:
        if not d["contributionCount"]:
            break
        cur += 1
    return {
        "contrib": cc["contributionCalendar"]["totalContributions"],
        "commits": cc["totalCommitContributions"] + cc["restrictedContributionsCount"],
        "prs": u["pullRequests"]["totalCount"],
        "issues": u["issues"]["totalCount"],
        "stars": sum(r["stargazerCount"] for r in u["repositories"]["nodes"]),
        "repos": u["repositories"]["totalCount"],
        "followers": u["followers"]["totalCount"],
        "streak": cur,
        "best": best,
        "last": [d["contributionCount"] for d in days[-60:]],
        "langs": [(n, round(v[0] * 100 / total, 1), v[1]) for n, v in top],
    }


def fmt(n):
    return f"{n/1000:.1f}k" if n >= 10000 else f"{n:,}"


def render(s):
    today = datetime.date.today().isoformat()
    tiles = [
        ("CHAMPIONSHIP PTS", fmt(s["contrib"]), "contributions · 12 mo", "#ff2800"),
        ("LAPS COMPLETED", fmt(s["commits"]), "commits · 12 mo", "#ffffff"),
        ("OVERTAKES", fmt(s["prs"]), "pull requests", "#ffffff"),
        ("PIT STOPS", fmt(s["issues"]), "issues opened", "#ffffff"),
        ("STINT", f'{s["streak"]}d', f'current streak · best {s["best"]}d', "#27f26b"),
        ("PODIUMS", fmt(s["stars"]), f'stars · {s["repos"]} repos', "#ffd400"),
    ]
    t_svg = []
    for i, (k, v, sub, col) in enumerate(tiles):
        x = 30 + i * 192
        t_svg.append(f'''<g transform="translate({x},74)" class="tile" style="animation-delay:{i*0.08:.2f}s">
      <rect width="180" height="104" rx="10" fill="url(#panel)" stroke="#2a2a2e"/>
      <rect width="4" height="104" rx="2" fill="{col}"/>
      <text x="16" y="24" font-family="{MONO}" font-size="10" fill="#7a7a80" letter-spacing="2">{k}</text>
      <text x="16" y="66" font-family="{SANS}" font-size="36" font-weight="900" font-style="italic" fill="{col}">{esc(v)}</text>
      <text x="16" y="88" font-family="{MONO}" font-size="10" fill="#9a9aa0">{esc(sub)}</text>
    </g>''')

    # lap chart: last 60 days
    vals = s["last"] or [0]
    W, H = 700, 210
    mx = max(vals) or 1
    step = W / max(len(vals) - 1, 1)
    pts = [(i * step, H - (v / mx) * (H - 16)) for i, v in enumerate(vals)]
    line = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in pts)
    area = line + f" L{W} {H} L0 {H} Z"
    peak_i = max(range(len(vals)), key=lambda i: vals[i])
    px, py = pts[peak_i]
    bars = "".join(
        f'<rect x="{i*step-3:.1f}" y="{H-4}" width="6" height="4" fill="{"#ff2800" if v else "#1d1d22"}"/>'
        for i, v in enumerate(vals))

    # languages
    l_svg = []
    for i, (name, pct, color) in enumerate(s["langs"]):
        y = 36 + i * 38
        w = max(4, 300 * pct / 100)
        l_svg.append(f'''<g transform="translate(0,{y})">
        <text font-family="{MONO}" font-size="13" fill="#e6e6e6">{esc(name)}</text>
        <text x="300" text-anchor="end" font-family="{MONO}" font-size="12" fill="#9a9aa0">{pct}%</text>
        <rect y="8" width="300" height="8" rx="4" fill="#1d1d22"/>
        <rect y="8" width="{w:.1f}" height="8" rx="4" fill="{color}" class="bar" style="animation-delay:{0.2+i*0.1:.2f}s"/>
      </g>''')

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="520" viewBox="0 0 1200 520" role="img" aria-label="GitHub season standings: {s["contrib"]} contributions in the last year, {s["commits"]} commits, {s["prs"]} pull requests, {s["issues"]} issues, current streak {s["streak"]} days, {s["stars"]} stars.">
  <defs>
    <pattern id="carbon" width="8" height="8" patternUnits="userSpaceOnUse"><rect width="8" height="8" fill="#0b0b0d"/><rect width="4" height="4" fill="#101013"/><rect x="4" y="4" width="4" height="4" fill="#101013"/></pattern>
    <pattern id="grid" width="50" height="42" patternUnits="userSpaceOnUse"><path d="M50 0H0V42" fill="none" stroke="#fff" stroke-opacity=".05"/></pattern>
    <linearGradient id="red" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="#ff3b1f"/><stop offset="100%" stop-color="#c40d00"/></linearGradient>
    <linearGradient id="area" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="#ff2800" stop-opacity=".45"/><stop offset="100%" stop-color="#ff2800" stop-opacity="0"/></linearGradient>
    <linearGradient id="panel" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="#141417"/><stop offset="100%" stop-color="#08080a"/></linearGradient>
    <filter id="glow" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="3" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
  </defs>
  <style>
    .tile {{ animation: up .7s cubic-bezier(.2,.9,.2,1) both; }}
    @keyframes up {{ from {{ opacity: 0; transform: translateY(14px); }} }}
    .tr {{ stroke-dasharray: 3000; stroke-dashoffset: 3000; animation: draw 2.6s ease-out .3s forwards; }}
    @keyframes draw {{ to {{ stroke-dashoffset: 0; }} }}
    .ar {{ animation: fade 1.2s ease 1.4s both; }}
    @keyframes fade {{ from {{ opacity: 0; }} }}
    .bar {{ transform-box: fill-box; transform-origin: left; animation: grow 1.2s cubic-bezier(.2,.9,.2,1) both; }}
    @keyframes grow {{ from {{ transform: scaleX(0); }} }}
    .pk {{ animation: pk 1.4s ease-in-out infinite; }}
    @keyframes pk {{ 50% {{ opacity: .3; }} }}
    .live {{ animation: pk 1s steps(1) infinite; }}
  </style>

  <rect width="1200" height="520" rx="18" fill="url(#carbon)"/>
  <rect x="1" y="1" width="1198" height="518" rx="17" fill="none" stroke="#2a2a2e" stroke-width="2"/>
  <path d="M18 1H420L400 8H18Z" fill="url(#red)"/>
  <text x="30" y="46" font-family="{SANS}" font-size="24" font-weight="900" font-style="italic" fill="#fff">SEASON STANDINGS</text>
  <text x="300" y="46" font-family="{MONO}" font-size="12" fill="#ff2800" letter-spacing="3">LIVE FROM THE GITHUB API</text>
  <circle cx="998" cy="42" r="4" fill="#27f26b" class="live"/>
  <text x="1170" y="46" text-anchor="end" font-family="{MONO}" font-size="11" fill="#777" letter-spacing="1">UPDATED {today}</text>

  {"".join(t_svg)}

  <g transform="translate(30,204)">
    <rect width="760" height="290" rx="10" fill="url(#panel)" stroke="#2a2a2e"/>
    <text x="16" y="26" font-family="{MONO}" font-size="11" fill="#7a7a80" letter-spacing="2">LAP CHART · DAILY CONTRIBUTIONS · LAST 60 DAYS</text>
    <g transform="translate(30,52)">
      <rect width="{W}" height="{H}" fill="url(#grid)"/>
      <path d="{area}" fill="url(#area)" class="ar"/>
      <path d="{line}" fill="none" stroke="#ff2800" stroke-width="2.5" stroke-linejoin="round" class="tr" filter="url(#glow)"/>
      {bars}
      <g class="ar">
        <circle cx="{px:.1f}" cy="{py:.1f}" r="5" fill="#b06cff" filter="url(#glow)" class="pk"/>
        <text x="{min(px, W-90):.1f}" y="{max(py-12, 12):.1f}" font-family="{MONO}" font-size="11" fill="#b06cff" font-weight="700">FASTEST LAP · {vals[peak_i]}</text>
      </g>
    </g>
  </g>

  <g transform="translate(810,204)">
    <rect width="360" height="290" rx="10" fill="url(#panel)" stroke="#2a2a2e"/>
    <text x="16" y="26" font-family="{MONO}" font-size="11" fill="#7a7a80" letter-spacing="2">ENGINE COMPONENTS · LANGUAGES</text>
    <g transform="translate(30,26)">{"".join(l_svg)}</g>
  </g>
</svg>
'''


HEAD = f"""
    <pattern id="carbon" width="8" height="8" patternUnits="userSpaceOnUse"><rect width="8" height="8" fill="#0b0b0d"/><rect width="4" height="4" fill="#101013"/><rect x="4" y="4" width="4" height="4" fill="#101013"/></pattern>
    <linearGradient id="red" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="#ff3b1f"/><stop offset="100%" stop-color="#c40d00"/></linearGradient>
    <linearGradient id="redV" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="#ff5a3c"/><stop offset="100%" stop-color="#8a0a00"/></linearGradient>
    <linearGradient id="purpV" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="#d4a6ff"/><stop offset="100%" stop-color="#6a2fb0"/></linearGradient>
    <linearGradient id="panel" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="#141417"/><stop offset="100%" stop-color="#08080a"/></linearGradient>
    <filter id="glow" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="3" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>"""


def frame(w, h, title, tag, body, css=""):
    today = datetime.date.today().isoformat()
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{esc(title.title())}">
  <defs>{HEAD}</defs>
  <style>
    .live {{ animation: lv 1s steps(1) infinite; }} @keyframes lv {{ 50% {{ opacity: .25; }} }}
    .up {{ animation: up .7s cubic-bezier(.2,.9,.2,1) both; }} @keyframes up {{ from {{ opacity: 0; transform: translateY(12px); }} }}
    {css}
  </style>
  <rect width="{w}" height="{h}" rx="18" fill="url(#carbon)"/>
  <rect x="1" y="1" width="{w-2}" height="{h-2}" rx="17" fill="none" stroke="#2a2a2e" stroke-width="2"/>
  <path d="M18 1H420L400 8H18Z" fill="url(#red)"/>
  <text x="30" y="46" font-family="{SANS}" font-size="24" font-weight="900" font-style="italic" fill="#fff">{esc(title)}</text>
  <text x="{w-30}" y="34" text-anchor="end" font-family="{MONO}" font-size="11" fill="#ff2800" letter-spacing="3">{esc(tag)}</text>
  <circle cx="{w-182}" cy="47" r="4" fill="#27f26b" class="live"/>
  <text x="{w-30}" y="51" text-anchor="end" font-family="{MONO}" font-size="10" fill="#777" letter-spacing="1">UPDATED {today}</text>
  {body}
</svg>
"""


def render_career(seasons):
    now = datetime.date.today().year
    n = len(seasons)
    best = max(seasons, key=lambda s: s["total"]) if seasons else None
    mx = max([s["total"] for s in seasons] + [1])
    colw = min(220, (1140 - 20 * (n - 1)) / max(n, 1))
    x0 = (1200 - (colw * n + 20 * (n - 1))) / 2
    cols = []
    for i, s in enumerate(seasons):
        x = x0 + i * (colw + 20)
        h = max(6, 126 * s["total"] / mx)
        is_best, is_now = s is best, s["year"] == now
        fill = "url(#purpV)" if is_best else "url(#redV)"
        badge = ("FASTEST SEASON" if is_best else "IN PROGRESS" if is_now else ("ROOKIE SEASON" if i == 0 else f"SEASON {i+1}"))
        bcol = "#b06cff" if is_best else "#27f26b" if is_now else "#777"
        cols.append(f'''
  <g class="up" style="animation-delay:{i*0.12:.2f}s">
    <rect x="{x:.1f}" y="76" width="{colw:.1f}" height="246" rx="10" fill="url(#panel)" stroke="{'#6a2fb0' if is_best else '#2a2a2e'}"/>
    <text x="{x+16:.1f}" y="100" font-family="{MONO}" font-size="10" fill="{bcol}" letter-spacing="2">{badge}</text>
    <text x="{x+16:.1f}" y="134" font-family="{SANS}" font-size="30" font-weight="900" font-style="italic" fill="#fff">{s["year"]}</text>
    <rect x="{x+16:.1f}" y="{300-h:.1f}" width="{colw-32:.1f}" height="{h:.1f}" rx="4" fill="{fill}" class="bar" style="animation-delay:{0.3+i*0.12:.2f}s"{' filter="url(#glow)"' if is_best else ''}/>
    <text x="{x+colw-16:.1f}" y="134" text-anchor="end" font-family="{SANS}" font-size="26" font-weight="900" font-style="italic" fill="{'#d4a6ff' if is_best else '#ff2800'}">{s["total"]:,}</text>
    <text x="{x+colw-16:.1f}" y="150" text-anchor="end" font-family="{MONO}" font-size="10" fill="#9a9aa0">contributions</text>
    <text x="{x+16:.1f}" y="316" font-family="{MONO}" font-size="10" fill="#9a9aa0">{s["commits"]:,} commits · {s["prs"]:,} PRs</text>
  </g>''')
    total = sum(s["total"] for s in seasons)
    body = "".join(cols) + f'''
  <text x="600" y="350" text-anchor="middle" font-family="{MONO}" font-size="11" fill="#777" letter-spacing="3">{n} SEASONS · {total:,} CAREER CONTRIBUTIONS · STILL PUSHING</text>'''
    css = ".bar { transform-box: fill-box; transform-origin: bottom; animation: g 1.2s cubic-bezier(.2,.9,.2,1) both; } @keyframes g { from { transform: scaleY(0); } }"
    return frame(1200, 370, "CHAMPIONSHIP HISTORY", "SEASON BY SEASON", body, css)


def ago(iso):
    d = datetime.datetime.now(datetime.timezone.utc) - datetime.datetime.fromisoformat(iso.replace("Z", "+00:00"))
    s = int(d.total_seconds())
    for unit, sec in (("d", 86400), ("h", 3600), ("m", 60)):
        if s >= sec:
            return f"{s // sec}{unit} ago"
    return "just now"


def render_timing(repos):
    rows = []
    for i, r in enumerate(repos[:6]):
        y = 92 + i * 44
        lang = r.get("primaryLanguage") or {"name": "—", "color": "#777"}
        desc = (r.get("description") or "").strip()
        desc = (desc[:58] + "…") if len(desc) > 59 else desc
        sect = ["#b06cff", "#27f26b", "#27f26b"] if i == 0 else ["#27f26b", "#ffd400", "#27f26b"] if i < 3 else ["#ffd400", "#ffd400", "#27f26b"]
        rows.append(f'''
  <g class="up" style="animation-delay:{i*0.1:.2f}s" transform="translate(30,{y})">
    <rect width="1140" height="38" rx="6" fill="{'#1a0a08' if i == 0 else '#0e0e11'}" stroke="{'#5a1a10' if i == 0 else '#1f1f24'}"/>
    <text x="22" y="25" text-anchor="middle" font-family="{SANS}" font-size="17" font-weight="900" font-style="italic" fill="{'#ff2800' if i == 0 else '#fff'}">{i+1}</text>
    <rect x="44" y="8" width="4" height="22" rx="2" fill="{lang['color'] or '#777'}"/>
    <text x="60" y="25" font-family="{SANS}" font-size="16" font-weight="800" fill="#fff">{esc(r["name"])}</text>
    <text x="360" y="24" font-family="{MONO}" font-size="12" fill="{'#8b8b93' if desc else '#4a4a52'}">{esc(desc) if desc else 'no briefing filed'}</text>
    <text x="820" y="24" font-family="{MONO}" font-size="12" fill="#cfcfd4">{esc(lang['name'])}</text>
    <g transform="translate(930,15)"><rect width="34" height="7" rx="2" fill="{sect[0]}"/><rect x="38" width="34" height="7" rx="2" fill="{sect[1]}"/><rect x="76" width="34" height="7" rx="2" fill="{sect[2]}"/></g>
    <text x="1124" y="24" text-anchor="end" font-family="{MONO}" font-size="12" font-weight="700" fill="{'#b06cff' if i == 0 else '#e6e6e6'}">{ago(r["pushedAt"])}</text>
  </g>''')
    head = f'''
  <g font-family="{MONO}" font-size="10" fill="#777" letter-spacing="2" transform="translate(30,80)">
    <text x="10">POS</text><text x="60">REPOSITORY</text><text x="360">BRIEFING</text><text x="820">COMPOUND</text><text x="930">SECTORS</text><text x="1124" text-anchor="end">LAST LAP</text>
  </g>'''
    return frame(1200, 92 + 6 * 44 + 24, "LIVE TIMING", "LATEST LAPS · MOST RECENT PUSHES", head + "".join(rows))


if __name__ == "__main__":
    login, out_dir = sys.argv[1], sys.argv[2]
    raw = json.load(open(sys.argv[3])) if len(sys.argv) > 3 else fetch(login)
    os.makedirs(out_dir, exist_ok=True)
    cards = {
        "f1-season-stats.svg": render(summarize(raw)),
        "f1-career.svg": render_career(raw.get("seasons", [])),
        "f1-live-timing.svg": render_timing([r for r in raw.get("recent", {}).get("nodes", []) if r["name"].lower() != login.lower()]),
    }
    for name, svg in cards.items():
        open(os.path.join(out_dir, name), "w").write(svg)
        print("wrote", os.path.join(out_dir, name))
