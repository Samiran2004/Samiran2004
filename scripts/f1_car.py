"""Detailed side-profile of a modern (ground-effect era) F1 car, as SVG.

car_defs()          -> <defs> content (gradients, filters) — include once per file
car_group(anim)     -> <g> of the car in a 1000 x 250 local box, ground at y=240,
                       facing right. anim=True adds spinning wheels, blinking
                       rain light and exhaust glow (CSS classes, see CAR_CSS).
"""

CAR_CSS = """
    .cw { animation: cwspin .16s linear infinite; transform-box: fill-box; transform-origin: center; }
    @keyframes cwspin { to { transform: rotate(360deg); } }
    .crl { animation: crl .5s steps(1) infinite; }
    @keyframes crl { 50% { opacity: .15; } }
    .cex { animation: cex .12s ease-in-out infinite alternate; }
    @keyframes cex { from { opacity: .35; } to { opacity: .9; } }
"""


def car_defs():
    return """
    <linearGradient id="cBody" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#ff6a4d"/>
      <stop offset="22%" stop-color="#f21a00"/>
      <stop offset="60%" stop-color="#c90800"/>
      <stop offset="100%" stop-color="#6e0300"/>
    </linearGradient>
    <linearGradient id="cBodyDark" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#9c0600"/>
      <stop offset="100%" stop-color="#3d0200"/>
    </linearGradient>
    <linearGradient id="cCarbon" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#34343a"/>
      <stop offset="45%" stop-color="#18181b"/>
      <stop offset="100%" stop-color="#060607"/>
    </linearGradient>
    <linearGradient id="cSheen" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#ffffff" stop-opacity=".75"/>
      <stop offset="100%" stop-color="#ffffff" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="cSheenH" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#ffffff" stop-opacity="0"/>
      <stop offset="50%" stop-color="#ffffff" stop-opacity=".55"/>
      <stop offset="100%" stop-color="#ffffff" stop-opacity="0"/>
    </linearGradient>
    <radialGradient id="cTyre" cx="50%" cy="45%" r="55%">
      <stop offset="70%" stop-color="#1c1c1f"/>
      <stop offset="92%" stop-color="#2a2a2e"/>
      <stop offset="100%" stop-color="#0b0b0c"/>
    </radialGradient>
    <radialGradient id="cRim" cx="40%" cy="35%" r="70%">
      <stop offset="0%" stop-color="#5c5c63"/>
      <stop offset="55%" stop-color="#2a2a2f"/>
      <stop offset="100%" stop-color="#0e0e10"/>
    </radialGradient>
    <radialGradient id="cHelmet" cx="35%" cy="30%" r="75%">
      <stop offset="0%" stop-color="#fff6b0"/>
      <stop offset="45%" stop-color="#ffd400"/>
      <stop offset="100%" stop-color="#b38f00"/>
    </radialGradient>
    <radialGradient id="cExhaust" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#fff2c0"/>
      <stop offset="40%" stop-color="#ff8a00"/>
      <stop offset="100%" stop-color="#ff2800" stop-opacity="0"/>
    </radialGradient>
    <filter id="cShadow" x="-10%" y="-200%" width="120%" height="500%">
      <feGaussianBlur stdDeviation="7"/>
    </filter>
    <filter id="cGlow" x="-100%" y="-100%" width="300%" height="300%">
      <feGaussianBlur stdDeviation="3" result="b"/>
      <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge>
    </filter>
"""


def _wheel(cx, cy, r, anim, far=False):
    rim = r * 0.64
    spin = ' class="cw"' if anim else ""
    dim = ' opacity=".55"' if far else ""
    spokes = "".join(
        f'<path d="M0 {-rim*0.92:.1f} Q{rim*0.18:.1f} {-rim*0.45:.1f} 0 0" fill="none" stroke="#6a6a72" stroke-width="{r*0.05:.1f}" stroke-linecap="round" transform="rotate({a})"/>'
        for a in range(0, 360, 72))
    return f"""
    <g transform="translate({cx},{cy})"{dim}>
      <circle r="{r}" fill="url(#cTyre)"/>
      <circle r="{r-1.5}" fill="none" stroke="#000" stroke-width="3"/>
      <g{spin}>
        <circle r="{r*0.83:.1f}" fill="none" stroke="#2c2c30" stroke-width="{r*0.2:.1f}"/>
        <circle r="{r*0.8:.1f}" fill="none" stroke="#ff2800" stroke-width="{r*0.045:.1f}" stroke-dasharray="{r*0.9:.1f} {r*0.35:.1f}"/>
        <circle r="{r*0.88:.1f}" fill="none" stroke="#e6e6e6" stroke-opacity=".55" stroke-width="{r*0.02:.1f}" stroke-dasharray="{r*0.25:.1f} {r*1.4:.1f}"/>
        <circle r="{rim:.1f}" fill="url(#cRim)" stroke="#0a0a0b" stroke-width="2"/>
        <circle r="{rim*0.96:.1f}" fill="none" stroke="#ff2800" stroke-opacity=".7" stroke-width="1.5"/>
        {spokes}
        <circle r="{rim*0.22:.1f}" fill="#111" stroke="#777" stroke-width="1.5"/>
        <circle r="{rim*0.1:.1f}" fill="#ff2800"/>
      </g>
      <ellipse cx="{-r*0.3:.1f}" cy="{-r*0.42:.1f}" rx="{r*0.45:.1f}" ry="{r*0.16:.1f}" fill="#fff" opacity=".07" transform="rotate(-25)"/>
    </g>"""


def car_group(anim=True, number="04", name="SAMANTA", livery="ZEPHYRUS"):
    rl = ' class="crl"' if anim else ""
    ex = ' class="cex"' if anim else ""
    return f"""
  <g>
    <!-- ground shadow -->
    <ellipse cx="500" cy="240" rx="480" ry="9" fill="#000" opacity=".85" filter="url(#cShadow)"/>
    <rect x="40" y="236" width="900" height="5" rx="2.5" fill="#000" opacity=".6"/>

    <!-- far-side wheels (depth) -->
    {_wheel(166, 170, 62, anim, far=True)}
    {_wheel(806, 172, 60, anim, far=True)}

    <!-- ===== REAR WING ASSEMBLY ===== -->
    <path d="M150 150 C 135 120, 112 104, 96 94 L 104 90 C 122 100, 146 118, 162 146 Z" fill="#141416"/>
    <path d="M38 172 Q 88 166 132 172 L 132 180 Q 88 176 40 182 Z" fill="url(#cCarbon)"/>
    <path d="M28 232 L 132 232 L 132 198 Q 86 200 46 214 Q 32 220 28 232 Z" fill="url(#cCarbon)"/>
    <g stroke="#3a3a40" stroke-width="2">
      <path d="M58 230 L 62 210"/><path d="M82 230 L 86 205"/><path d="M106 230 L 108 201"/>
    </g>
    <!-- endplate -->
    <path d="M14 76 Q 14 62 30 62 L 116 58 Q 132 58 132 74 L 128 148 Q 126 162 110 162 L 42 162 Q 22 162 18 146 Z" fill="url(#cCarbon)"/>
    <path d="M14 76 Q 14 62 30 62 L 116 58 Q 132 58 132 74 L 131 86 L 15 92 Z" fill="url(#cBody)"/>
    <path d="M18 98 Q 70 90 130 94" fill="none" stroke="#ff2800" stroke-width="2.5"/>
    <path d="M18 106 Q 70 99 130 103" fill="none" stroke="#000" stroke-width="3"/>
    <path d="M22 66 L 120 61" stroke="#fff" stroke-opacity=".45" stroke-width="1.5"/>
    <text x="72" y="134" text-anchor="middle" font-family="'Segoe UI', Helvetica, Arial, sans-serif" font-size="18" font-weight="900" font-style="italic" fill="#fff" fill-opacity=".9">{number}</text>
    <rect x="22" y="186" width="10" height="16" rx="2" fill="#ff1a1a" filter="url(#cGlow)"{rl}/>


    <!-- ===== FLOOR ===== -->
    <path d="M118 236 L 880 236 L 880 229 Q 700 226 520 222 L 230 220 Q 160 222 118 230 Z" fill="#0a0a0b"/>
    <path d="M230 222 L 860 228" stroke="#ff2800" stroke-opacity=".6" stroke-width="1.5"/>

    <!-- ===== MAIN BODY ===== -->
    <path d="M104 160 L 136 150
             C 230 138, 340 116, 446 94
             L 474 80 Q 484 72 500 72 L 522 74
             L 532 106 L 552 117 L 614 122
             C 656 124, 694 132, 724 144
             C 806 168, 900 194, 966 202
             Q 984 205 984 212 L 962 216
             C 880 214, 790 206, 724 200
             L 650 202 L 612 210
             C 520 214, 420 218, 330 220
             L 232 214 Q 170 200 132 194 L 104 180 Z" fill="url(#cBody)"/>

    <!-- nose carbon underside + chin -->
    <path d="M724 200 C 790 206, 880 214, 962 216 L 984 212 Q 960 222 900 222 C 820 220, 760 214, 724 208 Z" fill="url(#cCarbon)"/>

    <!-- sidepod: downwash ramp, inlet, undercut -->
    <path d="M612 150 Q 618 146 626 148 L 626 178 Q 618 182 610 180 Z" fill="#050505"/>
    <path d="M612 150 C 540 152, 440 168, 330 196 L 322 206 C 430 190, 540 172, 612 164 Z" fill="url(#cBodyDark)" opacity=".75"/>
    <path d="M626 180 C 560 186, 460 204, 360 214 L 600 212 Q 626 206 626 180 Z" fill="#100100"/>
    <path d="M626 180 C 560 186, 460 204, 360 214" fill="none" stroke="#ff5a3c" stroke-opacity=".5" stroke-width="1.5"/>

    <!-- engine cover cooling louvres -->
    <g stroke="#5a0300" stroke-width="2.5" stroke-linecap="round">
      <path d="M380 124 l 14 -4"/><path d="M402 120 l 14 -4"/><path d="M424 115 l 14 -4"/>
    </g>

    <!-- shark fin -->
    <path d="M470 80 L 236 120 L 168 140 L 190 142 L 300 124 L 472 96 Z" fill="url(#cBody)" opacity=".92"/>
    <path d="M470 80 L 236 120 L 168 140" fill="none" stroke="#ffffff" stroke-opacity=".35" stroke-width="1.5"/>
    <text x="330" y="121" font-family="'Segoe UI', Helvetica, Arial, sans-serif" font-size="20" font-weight="900" font-style="italic" fill="#fff" transform="rotate(-9 330 121)">{number}</text>

    <!-- livery: white pinstripe + accents -->
    <path d="M966 206 C 900 198, 806 174, 724 152 C 690 142, 650 140, 612 142 C 540 146, 420 160, 300 176" fill="none" stroke="#ffffff" stroke-width="3" stroke-linecap="round"/>
    <path d="M300 176 C 260 184, 200 186, 140 176" fill="none" stroke="#ffffff" stroke-opacity=".6" stroke-width="2" stroke-linecap="round"/>
    <path d="M700 150 C 760 166, 820 180, 880 190 L 880 196 C 820 188, 760 174, 700 158 Z" fill="#ffd400"/>
    <text x="520" y="178" font-family="'Segoe UI', Helvetica, Arial, sans-serif" font-size="22" font-weight="900" font-style="italic" fill="#fff" letter-spacing="2" transform="rotate(-6 520 178)">{livery}</text>
    <text x="800" y="186" font-family="'Segoe UI', Helvetica, Arial, sans-serif" font-size="16" font-weight="900" font-style="italic" fill="#fff" transform="rotate(11 800 186)">{number}</text>

    <!-- sheen on top surfaces -->
    <path d="M140 148 C 230 136, 340 114, 446 92 L 474 78 Q 484 71 500 71 L 520 73" fill="none" stroke="url(#cSheenH)" stroke-width="3" stroke-linecap="round"/>
    <path d="M614 121 C 656 123, 694 131, 724 143 C 806 167, 900 193, 966 201" fill="none" stroke="#ffffff" stroke-opacity=".4" stroke-width="2" stroke-linecap="round"/>

    <!-- airbox intake + roll hoop + T-cam -->
    <path d="M506 78 L 522 75 L 530 102 L 514 98 Z" fill="#050505"/>
    <rect x="482" y="64" width="26" height="7" rx="2" fill="#111"/>
    <rect x="486" y="65" width="9" height="5" rx="1" fill="#ffd400"/>

    <!-- cockpit opening, driver -->
    <path d="M540 118 Q 580 108 640 124 L 612 126 Z" fill="#050505"/>
    <g>
      <circle cx="574" cy="106" r="21" fill="url(#cHelmet)"/>
      <path d="M556 98 Q 574 90 594 98 L 594 108 Q 574 104 556 110 Z" fill="#0b0b0d"/>
      <path d="M560 99 Q 574 94 590 99" stroke="#6ad2ff" stroke-opacity=".55" stroke-width="2" fill="none"/>
      <path d="M554 114 Q 574 124 594 112" stroke="#ff2800" stroke-width="4" fill="none"/>
      <circle cx="568" cy="98" r="5" fill="#fff" opacity=".35"/>
    </g>

    <!-- halo -->
    <path d="M652 130 L 638 98 Q 596 80 528 98" fill="none" stroke="#101012" stroke-width="9" stroke-linecap="round" stroke-linejoin="round"/>
    <path d="M650 126 L 637 99 Q 596 83 530 100" fill="none" stroke="#5a5a62" stroke-width="2" stroke-linecap="round"/>

    <!-- mirror -->
    <path d="M648 128 L 660 116" stroke="#111" stroke-width="3"/>
    <path d="M652 108 L 684 110 Q 690 111 688 118 L 656 120 Q 650 119 652 108 Z" fill="url(#cBody)" stroke="#111" stroke-width="1"/>

    <!-- exhaust heat -->
    <ellipse cx="108" cy="154" rx="16" ry="7" fill="url(#cExhaust)"{ex}/>

    <!-- driver name -->
    <text x="660" y="160" font-family="SFMono-Regular, Consolas, Menlo, monospace" font-size="11" font-weight="700" fill="#fff" fill-opacity=".85" letter-spacing="2" transform="rotate(8 660 160)">{name}</text>

    <!-- ===== REAR SUSPENSION + WHEEL ===== -->
    <g stroke="#1e1e22" stroke-width="5" stroke-linecap="round">
      <path d="M150 168 L 250 150"/><path d="M150 186 L 255 196"/>
    </g>
    {_wheel(150, 176, 64, anim)}
    <path d="M104 128 Q 150 112 196 128 L 194 134 Q 150 122 106 134 Z" fill="url(#cCarbon)"/>

    <!-- ===== FRONT SUSPENSION + WHEEL ===== -->
    <g stroke="#1e1e22" stroke-width="4.5" stroke-linecap="round">
      <path d="M720 160 L 790 168"/><path d="M724 192 L 790 186"/><path d="M712 176 L 792 178"/>
    </g>
    {_wheel(790, 178, 62, anim)}
    <path d="M748 140 Q 790 130 832 140 L 830 146 Q 790 138 750 146 Z" fill="url(#cCarbon)"/>

    <!-- ===== FRONT WING ===== -->
    <path d="M862 232 Q 930 230 1000 232 L 1000 238 L 862 238 Z" fill="#0d0d0e"/>
    <path d="M870 226 Q 930 220 996 222 L 996 227 Q 930 226 872 231 Z" fill="url(#cBody)"/>
    <path d="M884 219 Q 930 210 990 212 L 990 217 Q 932 216 886 224 Z" fill="#141416"/>
    <path d="M898 212 Q 936 202 984 202 L 984 207 Q 938 208 900 217 Z" fill="url(#cBody)"/>
    <path d="M912 205 Q 942 196 976 194 L 977 198 Q 944 201 914 209 Z" fill="#ffffff"/>
    <path d="M958 186 Q 1000 188 1002 196 L 1002 238 L 984 238 Q 970 214 958 186 Z" fill="url(#cCarbon)"/>
    <path d="M962 190 Q 996 192 998 200" fill="none" stroke="#ff2800" stroke-width="2.5"/>
  </g>
"""


def car_svg(width=1000, height=260):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="-10 0 1020 260">
  <defs>{car_defs()}</defs>
  <style>{CAR_CSS}</style>
  <rect x="-10" width="1020" height="260" fill="#0b0b0d"/>
  {car_group()}
</svg>
"""


if __name__ == "__main__":
    import sys
    open(sys.argv[1], "w").write(car_svg())
