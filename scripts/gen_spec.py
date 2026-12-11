"""Animated 'technical specification' blueprint: the car with callouts mapping
each component to part of the tech stack.  python scripts/gen_spec.py <out.svg>"""
import sys
from xml.sax.saxutils import escape as esc
from f1_car import car_defs, car_group, CAR_CSS

SANS = "'Segoe UI', 'Helvetica Neue', Helvetica, Arial, sans-serif"
MONO = "SFMono-Regular, Consolas, 'Liberation Mono', Menlo, monospace"

S, OX, OY = 0.9, 150, 186          # car scale + offset inside the 1200 x 600 canvas


def pt(x, y):
    return OX + S * x, OY + S * y


# (label, value, car-local point, row, column)
CALLOUTS = [
    ("REAR WING · DRS",       "Docker · AWS deploys",        (70, 72),   "top", 0),
    ("POWER UNIT",            "Node.js · Express · NestJS",  (370, 124), "top", 1),
    ("AIRBOX · INTAKE",       "Python · FastAPI · ML",       (512, 80),  "top", 2),
    ("COCKPIT",               "Driver: Samiran #04",         (574, 104), "top", 3),
    ("DIFFUSER",              "Git · GitHub · CI/CD",        (84, 222),  "bot", 0),
    ("FLOOR · GROUND EFFECT", "MongoDB · MySQL · Redis",     (470, 230), "bot", 1),
    ("TYRES · COMPOUND",      "TypeScript, strict mode",     (790, 200), "bot", 2),
    ("FRONT WING · AERO",     "React · Tailwind · HTML/CSS", (960, 214), "bot", 3),
]


def callouts():
    out = []
    for i, (label, value, (cx, cy), row, col) in enumerate(CALLOUTS):
        px, py = pt(cx, cy)
        bx, bw, bh = 40 + col * 285, 260, 64
        by = 78 if row == "top" else 470
        ax = bx + bw / 2
        ay = by + bh if row == "top" else by
        elbow = ay + 14 + (col % 2) * 18 if row == "top" else ay - 14 - (col % 2) * 18
        d = f"M{px:.1f} {py:.1f} L{px:.1f} {elbow:.1f} L{ax:.1f} {elbow:.1f} L{ax:.1f} {ay:.1f}"
        delay = 0.4 + i * 0.22
        out.append(f'''
  <g>
    <path d="{d}" fill="none" stroke="#ff2800" stroke-width="1.5" stroke-opacity=".85" class="ld" style="animation-delay:{delay:.2f}s"/>
    <circle cx="{px:.1f}" cy="{py:.1f}" r="9" fill="none" stroke="#ff2800" stroke-width="1.5" class="ring" style="animation-delay:{i*0.3:.1f}s"/>
    <circle cx="{px:.1f}" cy="{py:.1f}" r="3.5" fill="#fff"/>
    <g class="lb" style="animation-delay:{delay + 0.35:.2f}s">
      <rect x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="8" fill="#0a0c10" fill-opacity=".92" stroke="#2b2f38"/>
      <rect x="{bx}" y="{by}" width="4" height="{bh}" rx="2" fill="#ff2800"/>
      <text x="{bx+18}" y="{by+24}" font-family="{MONO}" font-size="11" fill="#ff2800" letter-spacing="2">{i+1:02d} · {esc(label)}</text>
      <text x="{bx+18}" y="{by+48}" font-family="{SANS}" font-size="17" font-weight="800" fill="#f2f2f2">{esc(value)}</text>
    </g>
  </g>''')
    return "".join(out)


def dims():
    rx, _ = pt(150, 0); fx, _ = pt(790, 0); y = OY + S * 248 + 6
    lx, _ = pt(14, 0); nx, _ = pt(1002, 0); y2 = y + 22
    return f'''
  <g font-family="{MONO}" font-size="10" fill="#8a93a6" letter-spacing="2" class="dm">
    <path d="M{rx:.1f} {y-6} v12 M{fx:.1f} {y-6} v12 M{rx:.1f} {y} H{fx:.1f}" stroke="#8a93a6" stroke-width="1"/>
    <rect x="{(rx+fx)/2-78:.1f}" y="{y-8}" width="156" height="16" fill="#07090d"/>
    <text x="{(rx+fx)/2:.1f}" y="{y+4}" text-anchor="middle">WHEELBASE 3,600 MM</text>
  </g>'''


def svg():
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="600" viewBox="0 0 1200 600" role="img" aria-label="Technical specification of car 04, mapping each component to a technology: rear wing Docker and AWS, power unit Node.js, Express and NestJS, airbox Python, FastAPI and ML, cockpit Samiran, diffuser Git and CI/CD, floor MongoDB, MySQL and Redis, tyres TypeScript, front wing React and Tailwind.">
  <defs>{car_defs()}
    <pattern id="bp" width="24" height="24" patternUnits="userSpaceOnUse"><path d="M24 0H0V24" fill="none" stroke="#5b7bb5" stroke-opacity=".08"/></pattern>
    <pattern id="bp5" width="120" height="120" patternUnits="userSpaceOnUse"><path d="M120 0H0V120" fill="none" stroke="#5b7bb5" stroke-opacity=".14"/></pattern>
    <radialGradient id="spot" cx="50%" cy="52%" r="55%"><stop offset="0%" stop-color="#ff2800" stop-opacity=".16"/><stop offset="100%" stop-color="#ff2800" stop-opacity="0"/></radialGradient>
    <linearGradient id="scan" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="#ff2800" stop-opacity="0"/><stop offset="85%" stop-color="#ff2800" stop-opacity=".18"/><stop offset="100%" stop-color="#ffffff" stop-opacity=".7"/></linearGradient>
    <linearGradient id="red" x1="0" y1="0" x2="1" y2="0"><stop offset="0%" stop-color="#ff3b1f"/><stop offset="100%" stop-color="#c40d00"/></linearGradient>
    <clipPath id="frame"><rect x="1" y="1" width="1198" height="598" rx="17"/></clipPath>
  </defs>
  <style>{CAR_CSS}
    .ld {{ stroke-dasharray: 600; stroke-dashoffset: 600; animation: ld 1s ease-out forwards; }}
    @keyframes ld {{ to {{ stroke-dashoffset: 0; }} }}
    .lb {{ animation: lb .6s cubic-bezier(.2,.9,.2,1) both; }}
    @keyframes lb {{ from {{ opacity: 0; transform: translateY(8px); }} to {{ opacity: 1; transform: none; }} }}
    .ring {{ transform-box: fill-box; transform-origin: center; animation: ring 2.4s ease-out infinite; }}
    @keyframes ring {{ 0% {{ transform: scale(.4); opacity: 1; }} 100% {{ transform: scale(2.2); opacity: 0; }} }}
    .sc {{ animation: sc 5s linear infinite; }}
    @keyframes sc {{ 0% {{ transform: translateX(-200px); }} 100% {{ transform: translateX(1300px); }} }}
    .cr {{ animation: cr .9s cubic-bezier(.2,.9,.2,1) .1s both; }}
    @keyframes cr {{ from {{ opacity: 0; transform: translateX(-60px); }} to {{ opacity: 1; transform: none; }} }}
    .dm {{ animation: lb .8s ease 2.4s both; }}
    .bl {{ animation: bl 1s steps(1) infinite; }}
    @keyframes bl {{ 50% {{ opacity: 0; }} }}
  </style>

  <g clip-path="url(#frame)">
    <rect width="1200" height="600" fill="#07090d"/>
    <rect width="1200" height="600" fill="url(#bp)"/>
    <rect width="1200" height="600" fill="url(#bp5)"/>
    <ellipse cx="600" cy="320" rx="560" ry="200" fill="url(#spot)"/>
    <rect x="0" y="0" width="200" height="600" fill="url(#scan)" class="sc"/>
  </g>
  <rect x="1" y="1" width="1198" height="598" rx="17" fill="none" stroke="#232733" stroke-width="2"/>
  <path d="M18 1H460L440 8H18Z" fill="url(#red)"/>

  <!-- title block -->
  <text x="40" y="48" font-family="{SANS}" font-size="26" font-weight="900" font-style="italic" fill="#fff">SF-04 <tspan fill="#ff2800">TECHNICAL SPECIFICATION</tspan></text>
  <text x="1160" y="36" text-anchor="end" font-family="{MONO}" font-size="10" fill="#8a93a6" letter-spacing="2">DRAWING NO. SS-2026-04</text>
  <text x="1160" y="52" text-anchor="end" font-family="{MONO}" font-size="10" fill="#8a93a6" letter-spacing="2">SHEET 1/1 · SCALE 1:20 · <tspan fill="#27f26b" class="bl">●</tspan> APPROVED</text>

  <!-- car -->
  <g class="cr">
    <g transform="translate({OX},{OY}) scale({S})">{car_group()}</g>
  </g>

  {dims()}
  {callouts()}

  <text x="600" y="584" text-anchor="middle" font-family="{MONO}" font-size="10" fill="#5d6677" letter-spacing="3">EVERY COMPONENT ENGINEERED FOR PERFORMANCE · ZERO DRAG · ZERO TECH DEBT</text>
</svg>
'''


if __name__ == "__main__":
    open(sys.argv[1], "w").write(svg())
    print("wrote", sys.argv[1])
