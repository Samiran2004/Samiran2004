"""Generates sector headers, kerb divider, race-entry project cards and footer SVGs."""
import os, sys
from xml.sax.saxutils import escape as esc

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)

SANS = "'Segoe UI', 'Helvetica Neue', Helvetica, Arial, sans-serif"
MONO = "SFMono-Regular, Consolas, 'Liberation Mono', Menlo, monospace"

CARBON = '''<pattern id="carbon" width="8" height="8" patternUnits="userSpaceOnUse">
      <rect width="8" height="8" fill="#0b0b0d"/><rect width="4" height="4" fill="#111114"/><rect x="4" y="4" width="4" height="4" fill="#111114"/>
    </pattern>'''
RED = '''<linearGradient id="red" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="#ff3b1f"/><stop offset="100%" stop-color="#c40d00"/></linearGradient>'''
SWEEP = '''<linearGradient id="sweep" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="#fff" stop-opacity="0"/><stop offset="50%" stop-color="#fff" stop-opacity=".22"/><stop offset="100%" stop-color="#fff" stop-opacity="0"/></linearGradient>'''
GLOW = '''<filter id="glow" x="-30%" y="-60%" width="160%" height="220%"><feGaussianBlur stdDeviation="3" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>'''


# ------------------------------------------------------------------ sector headers
SECTORS = [
    ("01", "THE DRIVER", "ABOUT ME", "1:12.004"),
    ("02", "THE CAR", "3D GARAGE + TECH STACK", "1:11.872"),
    ("03", "RACE ENTRIES", "FEATURED BUILDS + LIVE TIMING", "1:11.640"),
    ("04", "RACE TELEMETRY", "GITHUB ANALYTICS", "1:11.533"),
    ("05", "QUALIFYING", "COMPETITIVE PROGRAMMING", "1:11.309"),
    ("06", "PODIUM", "ACHIEVEMENTS + COMMUNITY", "1:11.218"),
    ("07", "TEAM RADIO", "LET'S CONNECT", "1:10.999"),
]

def sector(num, title, sub, lap):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="96" viewBox="0 0 1200 96" role="img" aria-label="Sector {num}: {esc(title.title())} — {esc(sub.title())}">
  <defs>
    {CARBON}{RED}{SWEEP}{GLOW}
    <clipPath id="c"><path d="M18 8H1200V88H0Z"/></clipPath>
  </defs>
  <style>
    .in {{ animation: in .8s cubic-bezier(.2,.9,.2,1) both; }}
    .in2 {{ animation: in .8s cubic-bezier(.2,.9,.2,1) .15s both; }}
    @keyframes in {{ from {{ opacity: 0; transform: translateX(-40px); }} to {{ opacity: 1; transform: none; }} }}
    .sw {{ animation: sw 4.5s ease-in-out infinite; }}
    @keyframes sw {{ 0% {{ transform: translateX(-300px); }} 45%,100% {{ transform: translateX(1400px); }} }}
    .m {{ transform-box: fill-box; transform-origin: left; animation: m 3s cubic-bezier(.4,0,.2,1) infinite; }}
    .m2 {{ animation-delay: .35s; }} .m3 {{ animation-delay: .7s; }}
    @keyframes m {{ 0% {{ transform: scaleX(0); }} 25%,85% {{ transform: scaleX(1); }} 100% {{ transform: scaleX(0); opacity: 0; }} }}
    .blink {{ animation: b 1s steps(1) infinite; }}
    @keyframes b {{ 50% {{ opacity: 0; }} }}
  </style>
  <g clip-path="url(#c)">
    <rect width="1200" height="96" fill="url(#carbon)"/>
    <rect x="0" y="86" width="1200" height="2" fill="url(#red)" opacity=".85"/>
    <g transform="skewX(-18)"><rect x="0" y="0" width="200" height="96" fill="url(#sweep)" class="sw"/></g>
  </g>
  <path d="M30 8H170L152 88H12Z" fill="url(#red)"/>
  <text x="34" y="26" font-family="{MONO}" font-size="11" font-weight="700" fill="#fff" fill-opacity=".8" letter-spacing="3">SECTOR</text>
  <text x="34" y="78" font-family="{SANS}" font-size="50" font-weight="900" font-style="italic" fill="#fff">{num}</text>
  <g class="in">
    <text x="196" y="56" font-family="{SANS}" font-size="38" font-weight="900" font-style="italic" fill="#fff" letter-spacing="1">{esc(title)}</text>
  </g>
  <g class="in2">
    <text x="198" y="76" font-family="{MONO}" font-size="13" fill="#9a9aa0" letter-spacing="4">{esc(sub)}</text>
  </g>
  <g transform="translate(880,26)" font-family="{MONO}">
    <text x="0" y="0" font-size="10" fill="#777" letter-spacing="2">MINI SECTORS</text>
    <rect x="0" y="10" width="86" height="8" rx="2" fill="#1d1d22"/><rect x="0" y="10" width="86" height="8" rx="2" fill="#b06cff" class="m" filter="url(#glow)"/>
    <rect x="92" y="10" width="86" height="8" rx="2" fill="#1d1d22"/><rect x="92" y="10" width="86" height="8" rx="2" fill="#27f26b" class="m m2"/>
    <rect x="184" y="10" width="86" height="8" rx="2" fill="#1d1d22"/><rect x="184" y="10" width="86" height="8" rx="2" fill="#b06cff" class="m m3" filter="url(#glow)"/>
    <text x="0" y="46" font-size="22" font-weight="700" fill="#fff">{lap}</text>
    <circle cx="140" cy="39" r="4" fill="#b06cff" class="blink"/>
    <text x="152" y="45" font-size="12" font-weight="700" fill="#b06cff" letter-spacing="2">PB</text>
  </g>
</svg>
'''

for i, s in enumerate(SECTORS, 1):
    open(os.path.join(OUT, f"sector{i}.svg"), "w").write(sector(*s))


# ------------------------------------------------------------------ kerb divider
def kerb():
    reds = "".join(f'<path d="M{x} 0h30l-8 10h-30z" fill="#e8170a"/><path d="M{x+30} 0h30l-8 10h-30z" fill="#f2f2f2"/>' for x in range(-60, 1320, 60))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="22" viewBox="0 0 1200 22" role="img" aria-label="Kerb divider">
  <defs>
    <linearGradient id="f" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#fff" stop-opacity="0"/><stop offset="12%" stop-color="#fff"/><stop offset="88%" stop-color="#fff"/><stop offset="100%" stop-color="#fff" stop-opacity="0"/>
    </linearGradient>
    <mask id="m"><rect width="1200" height="22" fill="url(#f)"/></mask>
  </defs>
  <style>.k {{ animation: k .6s linear infinite; }} @keyframes k {{ to {{ transform: translateX(-60px); }} }}</style>
  <g mask="url(#m)">
    <g transform="translate(0,6)"><g class="k">{reds}</g></g>
  </g>
</svg>
'''
open(os.path.join(OUT, "kerb.svg"), "w").write(kerb())


# ------------------------------------------------------------------ race-entry project cards
LANG = {"JavaScript": "#f1e05a", "TypeScript": "#3178c6", "Python": "#3572A5", "CSS": "#663399"}
PROJECTS = [
    ("adventurenexus", "AdventureNexus", "AI-powered travel planner that takes the", "hassle out of every step of a trip.", "JavaScript", ["AI", "TRAVEL", "FULL STACK"]),
    ("schoolsync", "SchoolSync", "Modern, intelligent school management", "system on a cutting-edge stack.", "TypeScript", ["SAAS", "EDTECH"]),
    ("echowrite", "EchoWrite", "Social-media blogging web app: write,", "publish and engage with readers.", "CSS", ["SOCIAL", "BLOG"]),
    ("realtime-tracker", "Realtime-Tracker", "Live tracking web app with real-time", "updates pushed to every client.", "JavaScript", ["REALTIME", "SOCKETS"]),
    ("ts-express-cli", "Typescript_Express_CLI", "Published NPM package: a CLI for", "spinning up TypeScript + Express.", "JavaScript", ["NPM", "CLI", "DX"]),
    ("ml-model-api", "ML-Model-as-API", "Machine-learning model served", "behind a clean REST API.", "Python", ["ML", "API"]),
]

def card(idx, name, l1, l2, lang, tags):
    n = f"{idx:02d}"
    size = 34 if len(name) <= 16 else 27
    chips, cx = [], 26
    for t in tags:
        w = 16 + len(t) * 8
        chips.append(f'<rect x="{cx}" y="0" width="{w}" height="22" rx="4" fill="#1a1a1e" stroke="#2e2e34"/><text x="{cx + w/2}" y="15" text-anchor="middle" font-size="11" fill="#cfcfd4" letter-spacing="1">{t}</text>')
        cx += w + 8
    color = LANG.get(lang, "#ff2800")
    delay = (idx - 1) * 0.35
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="600" height="200" viewBox="0 0 600 200" role="img" aria-label="Race entry {n}: {esc(name)} — {esc(l1)} {esc(l2)}">
  <defs>{CARBON}{RED}{SWEEP}{GLOW}
    <clipPath id="c"><rect x="1" y="1" width="598" height="198" rx="14"/></clipPath>
  </defs>
  <style>
    .sw {{ animation: sw 5s ease-in-out {delay}s infinite; }}
    @keyframes sw {{ 0% {{ transform: translateX(-260px); }} 40%,100% {{ transform: translateX(800px); }} }}
    .lap {{ transform-box: fill-box; transform-origin: left; animation: lap 3.2s cubic-bezier(.5,0,.3,1) {delay}s infinite; }}
    @keyframes lap {{ 0% {{ transform: scaleX(0); }} 70% {{ transform: scaleX(1); opacity: 1; }} 100% {{ transform: scaleX(1); opacity: 0; }} }}
    .dot {{ animation: d 1.4s ease-in-out infinite; }}
    @keyframes d {{ 50% {{ opacity: .3; }} }}
  </style>
  <g clip-path="url(#c)">
    <rect width="600" height="200" fill="url(#carbon)"/>
    <text x="590" y="178" text-anchor="end" font-family="{SANS}" font-size="170" font-weight="900" font-style="italic" fill="none" stroke="#ff2800" stroke-opacity=".14" stroke-width="2">{n}</text>
    <rect width="8" height="200" fill="url(#red)"/>
    <g transform="skewX(-18)"><rect x="0" y="0" width="160" height="200" fill="url(#sweep)" class="sw"/></g>
    <rect x="0" y="194" width="600" height="6" fill="#16161a"/>
    <rect x="0" y="194" width="600" height="6" fill="url(#red)" class="lap"/>
  </g>
  <rect x="1" y="1" width="598" height="198" rx="14" fill="none" stroke="#2a2a2e" stroke-width="2"/>
  <g font-family="{MONO}">
    <text x="26" y="34" font-size="11" font-weight="700" fill="#ff2800" letter-spacing="3">ENTRY #{n} · GRID P{idx}</text>
    <circle cx="566" cy="30" r="5" fill="#27f26b" class="dot" filter="url(#glow)"/>
    <text x="554" y="34" text-anchor="end" font-size="10" fill="#27f26b" letter-spacing="2">ON TRACK</text>
  </g>
  <text x="24" y="76" font-family="{SANS}" font-size="{size}" font-weight="900" font-style="italic" fill="#fff">{esc(name)}</text>
  <g font-family="{MONO}" font-size="13.5" fill="#a9a9b0">
    <text x="26" y="106">{esc(l1)}</text>
    <text x="26" y="126">{esc(l2)}</text>
  </g>
  <g font-family="{MONO}" transform="translate(0,150)">
    {''.join(chips)}
    <circle cx="{cx + 14}" cy="11" r="6" fill="{color}"/>
    <text x="{cx + 26}" y="15" font-size="12" fill="#e6e6e6">{lang}</text>
  </g>
</svg>
'''

for i, p in enumerate(PROJECTS, 1):
    open(os.path.join(OUT, f"entry-{p[0]}.svg"), "w").write(card(i, *p[1:]))


# ------------------------------------------------------------------ footer: chequered flag
def footer():
    sq = 14
    cells = "".join(
        f'<rect x="{c*sq}" y="{r*sq}" width="{sq}" height="{sq}" fill="#f2f2f2"/>'
        for r in range(6) for c in range(8) if (r + c) % 2 == 0)
    flag = f'<rect width="{8*sq}" height="{6*sq}" fill="#0b0b0d"/>{cells}'
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="260" viewBox="0 0 1200 260" role="img" aria-label="Chequered flag. Thanks for watching the race — see you at the next Grand Prix.">
  <defs>{CARBON}{RED}{GLOW}
    <filter id="wave" x="-10%" y="-20%" width="120%" height="140%">
      <feTurbulence type="fractalNoise" baseFrequency="0.012 0.03" numOctaves="2" seed="4">
        <animate attributeName="seed" values="1;2;3;4;5;6;7;8;9;10" dur="1s" repeatCount="indefinite"/>
      </feTurbulence>
      <feDisplacementMap in="SourceGraphic" scale="10"/>
    </filter>
  </defs>
  <style>
    .l {{ transform-box: fill-box; transform-origin: 0% 100%; animation: wl 1.2s ease-in-out infinite alternate; }}
    .r {{ transform-box: fill-box; transform-origin: 100% 100%; animation: wr 1.2s ease-in-out infinite alternate; }}
    @keyframes wl {{ from {{ transform: rotate(-14deg); }} to {{ transform: rotate(6deg); }} }}
    @keyframes wr {{ from {{ transform: rotate(14deg); }} to {{ transform: rotate(-6deg); }} }}
    .t {{ animation: t 1s ease both; }}
    @keyframes t {{ from {{ opacity: 0; letter-spacing: 30px; }} to {{ opacity: 1; letter-spacing: 6px; }} }}
    .p {{ animation: p 2s ease-in-out infinite; }}
    @keyframes p {{ 50% {{ opacity: .55; }} }}
    .k {{ animation: k .6s linear infinite; }} @keyframes k {{ to {{ transform: translateX(-60px); }} }}
  </style>
  <rect width="1200" height="260" rx="18" fill="url(#carbon)"/>
  <rect x="1" y="1" width="1198" height="258" rx="17" fill="none" stroke="#2a2a2e" stroke-width="2"/>

  <!-- left flag -->
  <g transform="translate(120,40)">
    <g class="l">
      <rect x="-4" y="0" width="6" height="170" rx="3" fill="#9a9aa0"/>
      <g transform="translate(2,4)" filter="url(#wave)">{flag}</g>
    </g>
  </g>
  <!-- right flag (mirrored) -->
  <g transform="translate(1080,40)">
    <g class="r">
      <rect x="-2" y="0" width="6" height="170" rx="3" fill="#9a9aa0"/>
      <g transform="translate({-2 - 8*sq},4)" filter="url(#wave)">{flag}</g>
    </g>
  </g>

  <text x="600" y="78" text-anchor="middle" font-family="{MONO}" font-size="13" fill="#ff2800" letter-spacing="6" class="p">● CHEQUERED FLAG ●</text>
  <text x="600" y="128" text-anchor="middle" font-family="{SANS}" font-size="44" font-weight="900" font-style="italic" fill="#fff" class="t">THANKS FOR WATCHING</text>
  <text x="600" y="162" text-anchor="middle" font-family="{MONO}" font-size="15" fill="#a9a9b0" letter-spacing="3">The race never stops. See you at the next Grand Prix 🏁</text>

  <clipPath id="kc"><rect x="300" y="200" width="600" height="30"/></clipPath>
  <g clip-path="url(#kc)"><g transform="translate(0,214)">
    <g class="k">{"".join(f'<path d="M{x} 0h30l-8 10h-30z" fill="#e8170a"/><path d="M{x+30} 0h30l-8 10h-30z" fill="#f2f2f2"/>' for x in range(260, 1000, 60))}</g>
  </g></g>
</svg>
'''
open(os.path.join(OUT, "finish.svg"), "w").write(footer())
# ------------------------------------------------------------------ 3D garage call-to-action banner
def garage_banner():
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="130" viewBox="0 0 1200 130" role="img" aria-label="Enter the 3D garage: interactive 360 degree model, six camera presets, night race mode, photo mode">
  <defs>{CARBON}{RED}{SWEEP}{GLOW}
    <clipPath id="c"><rect x="1" y="1" width="1198" height="128" rx="14"/></clipPath>
  </defs>
  <style>
    .sw {{ animation: sw 4s ease-in-out infinite; }}
    @keyframes sw {{ 0% {{ transform: translateX(-300px); }} 45%,100% {{ transform: translateX(1400px); }} }}
    .rot {{ transform-box: fill-box; transform-origin: center; animation: rot 6s linear infinite; }}
    @keyframes rot {{ to {{ transform: rotate(360deg); }} }}
    .pl {{ animation: pl 1.4s ease-in-out infinite; }}
    @keyframes pl {{ 50% {{ opacity: .45; }} }}
    .go {{ transform-box: fill-box; transform-origin: center; animation: go 1.4s ease-in-out infinite; }}
    @keyframes go {{ 50% {{ transform: scale(1.06); }} }}
  </style>
  <g clip-path="url(#c)">
    <rect width="1200" height="130" fill="url(#carbon)"/>
    <g transform="skewX(-18)"><rect x="0" y="0" width="220" height="130" fill="url(#sweep)" class="sw"/></g>
    <rect x="0" y="124" width="1200" height="6" fill="url(#red)"/>
  </g>
  <rect x="1" y="1" width="1198" height="128" rx="14" fill="none" stroke="#2a2a2e" stroke-width="2"/>
  <g transform="translate(78,62)">
    <ellipse rx="40" ry="14" cy="20" fill="none" stroke="#ff2800" stroke-opacity=".35" stroke-width="2"/>
    <g class="rot"><circle r="36" fill="none" stroke="#ff2800" stroke-width="3" stroke-dasharray="40 16" filter="url(#glow)"/></g>
    <text y="10" text-anchor="middle" font-family="{SANS}" font-size="26" font-weight="900" font-style="italic" fill="#fff">3D</text>
  </g>
  <text x="140" y="56" font-family="{SANS}" font-size="34" font-weight="900" font-style="italic" fill="#fff">ENTER THE <tspan fill="#ff2800">3D GARAGE</tspan></text>
  <text x="142" y="88" font-family="{MONO}" font-size="13" fill="#a9a9b0" letter-spacing="3">360° WEBGL · 6 CAMERAS · NIGHT RACE · PHOTO MODE</text>
  <g transform="translate(930,38)"><g class="go">
    <path d="M14 0H236L222 56H0Z" fill="url(#red)" filter="url(#glow)"/>
    <text x="118" y="36" text-anchor="middle" font-family="{SANS}" font-size="20" font-weight="900" font-style="italic" fill="#fff" letter-spacing="1">▶ LIGHTS OUT</text>
  </g></g>
  <text x="1045" y="114" text-anchor="middle" font-family="{MONO}" font-size="10" fill="#ff2800" letter-spacing="3" class="pl">CLICK TO DRIVE IN</text>
</svg>
'''
open(os.path.join(OUT, "garage-banner.svg"), "w").write(garage_banner())
print("ok")
