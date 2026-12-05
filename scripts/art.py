"""Hand-drawn style SVG illustrations (flowers, leaves, hills, soil) for the project website.

Palette: #FFD8DF blush, #FFAAB8 rose, #A5B68D sage, #C1CFA1 mist (plus deeper tints of the same hues).
"""

# Reusable symbols, placed once in a hidden sprite and referenced with <use href="#...">.
SPRITE = """
<svg width="0" height="0" style="position:absolute" aria-hidden="true" focusable="false">
  <defs>
    <!-- five-petal cherry blossom -->
    <symbol id="blossom" viewBox="-50 -50 100 100">
      <g fill="var(--petal,#FFAAB8)" stroke="var(--petal-edge,#E98BA0)" stroke-width="1.2" stroke-linejoin="round">
        <path id="bp" d="M0 -5 C-19 -12 -22 -37 -6 -47 L0 -41 L6 -47 C22 -37 19 -12 0 -5Z"/>
        <use href="#bp" transform="rotate(72)"/><use href="#bp" transform="rotate(144)"/>
        <use href="#bp" transform="rotate(216)"/><use href="#bp" transform="rotate(288)"/>
      </g>
      <g stroke="var(--stamen,#B24A62)" stroke-width="1.4" stroke-linecap="round">
        <path d="M0 0 L0 -13"/><path d="M0 0 L12 -4"/><path d="M0 0 L7 11"/><path d="M0 0 L-7 11"/><path d="M0 0 L-12 -4"/>
      </g>
      <g fill="var(--stamen,#B24A62)">
        <circle cx="0" cy="-14" r="2.2"/><circle cx="12.5" cy="-4" r="2.2"/><circle cx="7.5" cy="11.5" r="2.2"/>
        <circle cx="-7.5" cy="11.5" r="2.2"/><circle cx="-12.5" cy="-4" r="2.2"/>
      </g>
      <circle r="4" fill="var(--heart,#A5B68D)"/>
    </symbol>

    <!-- daisy-like flower -->
    <symbol id="daisy" viewBox="-50 -50 100 100">
      <g fill="var(--petal,#FFD8DF)" stroke="var(--petal-edge,#F3AEBB)" stroke-width="1.1">
        <ellipse id="dp" cx="0" cy="-30" rx="8" ry="19"/>
        <use href="#dp" transform="rotate(30)"/><use href="#dp" transform="rotate(60)"/><use href="#dp" transform="rotate(90)"/>
        <use href="#dp" transform="rotate(120)"/><use href="#dp" transform="rotate(150)"/><use href="#dp" transform="rotate(180)"/>
        <use href="#dp" transform="rotate(210)"/><use href="#dp" transform="rotate(240)"/><use href="#dp" transform="rotate(270)"/>
        <use href="#dp" transform="rotate(300)"/><use href="#dp" transform="rotate(330)"/>
      </g>
      <circle r="11" fill="var(--heart,#A5B68D)" stroke="#8FA375" stroke-width="1.2"/>
      <g fill="#C1CFA1"><circle cx="-3" cy="-3" r="1.6"/><circle cx="3" cy="-2" r="1.6"/><circle cx="0" cy="4" r="1.6"/></g>
    </symbol>

    <!-- tulip -->
    <symbol id="tulip" viewBox="-30 -50 60 100">
      <path d="M-22 -34 C-22 -6 -12 6 0 6 C12 6 22 -6 22 -34 L11 -22 L0 -40 L-11 -22Z"
            fill="var(--petal,#FFAAB8)" stroke="var(--petal-edge,#E98BA0)" stroke-width="1.4" stroke-linejoin="round"/>
      <path d="M0 -40 C-8 -22 -8 -6 0 6 C8 -6 8 -22 0 -40Z" fill="#FFD8DF" opacity=".75"/>
    </symbol>

    <!-- leaf -->
    <symbol id="leaf" viewBox="-20 -60 40 60">
      <path d="M0 0 C-22 -16 -20 -44 0 -58 C20 -44 22 -16 0 0Z" fill="var(--leaf,#A5B68D)" stroke="#8FA375" stroke-width="1.1"/>
      <path d="M0 -4 L0 -50" stroke="#F3F6EA" stroke-width="1.4" stroke-linecap="round" opacity=".8"/>
    </symbol>

    <!-- small bud -->
    <symbol id="bud" viewBox="-15 -30 30 40">
      <path d="M0 8 C-13 -2 -13 -18 0 -28 C13 -18 13 -2 0 8Z" fill="var(--petal,#FFAAB8)" stroke="#E98BA0" stroke-width="1.1"/>
      <path d="M0 8 C-6 -2 -6 -14 0 -22" stroke="#FFD8DF" stroke-width="1.4" fill="none" stroke-linecap="round"/>
    </symbol>

    <!-- drifting petal -->
    <symbol id="petal" viewBox="-12 -16 24 32">
      <path d="M0 14 C-14 6 -12 -10 0 -15 C12 -10 14 6 0 14Z" fill="var(--petal,#FFD8DF)" stroke="#F3AEBB" stroke-width="1"/>
    </symbol>
  </defs>
</svg>
"""


def flower(kind, x, y, size, rot=0, petal=None, extra=""):
    style = f' style="--petal:{petal}"' if petal else ""
    return (
        f'<use href="#{kind}" x="{x - size / 2:.1f}" y="{y - size / 2:.1f}" width="{size}" height="{size}" '
        f'transform="rotate({rot} {x} {y})"{style}{extra}/>'
    )


def stem_flower(x, base_y, height, kind="blossom", size=44, lean=0, petal=None, leaves=2):
    """A flower on a curved stem with leaves, growing from (x, base_y)."""
    top_x, top_y = x + lean, base_y - height
    mid_x = x + lean * 0.2
    out = [
        f'<path d="M{x} {base_y} C{mid_x} {base_y - height * .45} {x + lean * .9} {base_y - height * .7} {top_x} {top_y}" '
        f'stroke="#7E9262" stroke-width="3.2" fill="none" stroke-linecap="round"/>'
    ]
    for i in range(leaves):
        t = 0.3 + 0.28 * i
        ly = base_y - height * t
        lx = x + lean * t * 0.6
        side = 1 if i % 2 == 0 else -1
        out.append(
            f'<use href="#leaf" x="{lx - 11 + side * 8:.1f}" y="{ly - 30:.1f}" width="22" height="33" '
            f'transform="rotate({side * 58} {lx:.1f} {ly:.1f})"/>'
        )
    out.append(flower(kind, top_x, top_y, size, rot=(x * 7) % 40 - 20, petal=petal))
    return "".join(out)


def grass(x, base_y, n=5, h=26, spread=14):
    d = []
    for i in range(n):
        dx = (i - n / 2) * spread / n * 2
        d.append(f"M{x + dx:.1f} {base_y} q{dx * .4:.1f} {-h * .6:.1f} {dx * .9:.1f} {-h - (i % 3) * 5}")
    return f'<path d="{" ".join(d)}" stroke="#8FA375" stroke-width="2.4" fill="none" stroke-linecap="round"/>'


def hero_scene():
    """Wide meadow with rolling hills, flowers and a blossoming branch."""
    flowers = "".join([
        stem_flower(120, 300, 150, "blossom", 54, lean=-14),
        stem_flower(205, 312, 108, "daisy", 40, lean=10, petal="#FFD8DF"),
        stem_flower(300, 300, 190, "tulip", 52, lean=8),
        stem_flower(395, 318, 96, "blossom", 38, lean=-8, petal="#FFD8DF"),
        stem_flower(520, 305, 140, "daisy", 46, lean=12, petal="#FFFFFF"),
        stem_flower(640, 322, 84, "bud", 30, lean=-6),
        stem_flower(1000, 312, 120, "tulip", 46, lean=-10, petal="#FFD8DF"),
        stem_flower(1100, 300, 176, "blossom", 56, lean=10),
        stem_flower(1205, 318, 100, "daisy", 40, lean=-8),
        stem_flower(1300, 304, 150, "blossom", 48, lean=14, petal="#FFD8DF"),
        stem_flower(1390, 316, 92, "tulip", 38, lean=-6),
    ])
    tufts = "".join(grass(x, 330, 5, 26) for x in (60, 170, 250, 350, 455, 580, 700, 960, 1060, 1160, 1250, 1350))
    return f"""
<svg class="scene" viewBox="0 0 1440 340" preserveAspectRatio="xMidYMax slice" aria-hidden="true">
  <path d="M0 210 C180 150 340 170 520 205 C720 245 900 160 1120 170 C1270 177 1370 205 1440 190 L1440 340 L0 340Z" fill="#E4EBD2"/>
  <path d="M0 250 C200 205 380 235 560 252 C760 270 940 215 1160 230 C1290 240 1380 262 1440 250 L1440 340 L0 340Z" fill="#C1CFA1"/>
  <path d="M0 292 C220 262 420 290 640 296 C860 302 1040 262 1240 276 C1340 283 1400 300 1440 296 L1440 340 L0 340Z" fill="#A5B68D"/>
  <path d="M0 322 C300 306 560 326 820 322 C1060 318 1260 304 1440 320 L1440 340 L0 340Z" fill="#8FA375"/>
  {tufts}
  {flowers}
</svg>"""


def branch():
    """Blossoming branch that sweeps in from the top-right corner."""
    return """
<svg class="branch" viewBox="0 0 420 330" aria-hidden="true">
  <path d="M430 28 C330 40 270 70 214 118 C176 150 140 170 78 178" stroke="#6F7F55" stroke-width="7" fill="none" stroke-linecap="round"/>
  <path d="M300 62 C282 96 270 118 244 142" stroke="#6F7F55" stroke-width="4.5" fill="none" stroke-linecap="round"/>
  <path d="M214 118 C206 150 178 178 150 206" stroke="#6F7F55" stroke-width="4" fill="none" stroke-linecap="round"/>
  <path d="M360 40 C352 18 338 8 318 2" stroke="#6F7F55" stroke-width="3.5" fill="none" stroke-linecap="round"/>
  <use href="#leaf" x="258" y="40" width="26" height="40" transform="rotate(-70 271 60)"/>
  <use href="#leaf" x="168" y="112" width="26" height="40" transform="rotate(-100 181 132)"/>
  <use href="#leaf" x="332" y="62" width="24" height="36" transform="rotate(40 344 80)"/>
  <use href="#blossom" x="292" y="60" width="70" height="70" transform="rotate(12 327 95)"/>
  <use href="#blossom" x="196" y="72" width="62" height="62" transform="rotate(-18 227 103)" style="--petal:#FFD8DF"/>
  <use href="#blossom" x="226" y="118" width="46" height="46" transform="rotate(30 249 141)"/>
  <use href="#blossom" x="124" y="136" width="58" height="58" transform="rotate(-8 153 165)"/>
  <use href="#blossom" x="46" y="140" width="52" height="52" transform="rotate(20 72 166)" style="--petal:#FFD8DF"/>
  <use href="#blossom" x="130" y="186" width="42" height="42" transform="rotate(-30 151 207)"/>
  <use href="#blossom" x="296" y="-6" width="44" height="44" transform="rotate(-12 318 16)" style="--petal:#FFD8DF"/>
  <use href="#bud" x="214" y="150" width="20" height="26" transform="rotate(-30 224 163)"/>
  <use href="#bud" x="334" y="88" width="20" height="26" transform="rotate(30 344 101)"/>
</svg>"""


def divider():
    """A vine with blossoms used between sections."""
    return """
<div class="divider" aria-hidden="true">
<svg viewBox="0 0 420 60">
  <path d="M10 32 C60 8 100 56 150 32 S 250 8 300 32 S 380 52 410 30" stroke="#8FA375" stroke-width="2.6" fill="none" stroke-linecap="round"/>
  <use href="#leaf" x="62" y="2" width="16" height="24" transform="rotate(40 70 22)"/>
  <use href="#leaf" x="120" y="34" width="16" height="24" transform="rotate(200 128 46)"/>
  <use href="#leaf" x="262" y="4" width="16" height="24" transform="rotate(-30 270 24)"/>
  <use href="#leaf" x="338" y="34" width="16" height="24" transform="rotate(160 346 46)"/>
  <use href="#blossom" x="170" y="6" width="36" height="36" transform="rotate(-10 188 24)"/>
  <use href="#daisy" x="196" y="16" width="26" height="26" style="--petal:#FFD8DF"/>
  <use href="#blossom" x="12" y="14" width="22" height="22" style="--petal:#FFD8DF"/>
  <use href="#blossom" x="386" y="12" width="22" height="22"/>
  <use href="#bud" x="98" y="14" width="12" height="16"/>
  <use href="#bud" x="300" y="22" width="12" height="16" transform="rotate(20 306 30)"/>
</svg></div>"""


def corner_flower(cls=""):
    return f"""<svg class="corner {cls}" viewBox="0 0 120 120" aria-hidden="true">
  <path d="M10 120 C14 90 30 66 62 50" stroke="#8FA375" stroke-width="3" fill="none" stroke-linecap="round"/>
  <use href="#leaf" x="14" y="76" width="22" height="34" transform="rotate(-40 25 93)"/>
  <use href="#blossom" x="40" y="14" width="64" height="64" transform="rotate(15 72 46)"/>
  <use href="#bud" x="4" y="50" width="16" height="22" transform="rotate(-20 12 61)"/>
</svg>"""


def seed_stage(n):
    """Process icons: seed -> sprout -> bud -> bloom (inside a 100x110 box)."""
    soil = '<path d="M6 84 C30 76 70 76 94 84 L94 104 L6 104Z" fill="#A5B68D"/><path d="M6 92 C30 86 70 86 94 92 L94 104 L6 104Z" fill="#8FA375"/>'
    if n == 1:  # seed
        art = '<ellipse cx="50" cy="74" rx="9" ry="12" fill="#FFAAB8" stroke="#E98BA0" stroke-width="1.4" transform="rotate(-18 50 74)"/><path d="M50 66 C50 70 48 74 46 77" stroke="#FFD8DF" stroke-width="2" fill="none" stroke-linecap="round"/>'
    elif n == 2:  # sprout
        art = '<path d="M50 84 C50 70 50 62 50 52" stroke="#7E9262" stroke-width="3.4" fill="none" stroke-linecap="round"/><use href="#leaf" x="28" y="34" width="26" height="40" transform="rotate(-55 41 62)"/><use href="#leaf" x="46" y="30" width="26" height="40" transform="rotate(55 59 56)"/>'
    elif n == 3:  # bud
        art = '<path d="M50 84 C50 66 50 50 50 36" stroke="#7E9262" stroke-width="3.4" fill="none" stroke-linecap="round"/><use href="#leaf" x="28" y="52" width="24" height="36" transform="rotate(-60 40 76)"/><use href="#leaf" x="50" y="50" width="24" height="36" transform="rotate(60 62 74)"/><use href="#bud" x="34" y="8" width="32" height="44"/>'
    else:  # bloom
        art = '<path d="M50 84 C50 66 50 50 50 34" stroke="#7E9262" stroke-width="3.4" fill="none" stroke-linecap="round"/><use href="#leaf" x="26" y="54" width="24" height="36" transform="rotate(-60 38 78)"/><use href="#leaf" x="52" y="52" width="24" height="36" transform="rotate(60 64 76)"/><use href="#blossom" x="22" y="0" width="56" height="56" transform="rotate(10 50 28)"/>'
    return f'<svg class="stage" viewBox="0 0 100 110" aria-hidden="true">{art}{soil}</svg>'


def earth_layers():
    """Cross-section of soil with roots, for the footer."""
    return """
<svg class="earth" viewBox="0 0 1440 220" preserveAspectRatio="xMidYMin slice" aria-hidden="true">
  <path d="M0 40 C240 20 480 54 720 40 C960 26 1200 52 1440 36 L1440 220 L0 220Z" fill="#A5B68D"/>
  <path d="M0 96 C260 80 500 108 760 96 C1000 86 1220 106 1440 92 L1440 220 L0 220Z" fill="#8FA375"/>
  <path d="M0 150 C280 138 520 160 780 150 C1020 142 1240 158 1440 148 L1440 220 L0 220Z" fill="#66794E"/>
  <g stroke="#E4EBD2" stroke-width="2.4" fill="none" stroke-linecap="round" opacity=".75">
    <path d="M200 40 C196 70 210 90 200 120 C194 140 206 156 200 176"/>
    <path d="M200 90 C180 100 170 112 160 126"/><path d="M204 110 C226 118 236 132 242 148"/>
    <path d="M720 40 C724 68 710 92 722 118 C730 138 716 160 724 184"/>
    <path d="M722 96 C744 104 758 116 764 132"/><path d="M716 120 C696 128 686 140 682 156"/>
    <path d="M1180 38 C1176 66 1190 88 1180 114 C1174 134 1186 152 1180 172"/>
    <path d="M1180 84 C1158 94 1148 108 1142 124"/>
  </g>
  <g fill="#E4EBD2" opacity=".6"><circle cx="90" cy="120" r="5"/><circle cx="420" cy="170" r="6"/><circle cx="560" cy="124" r="4"/><circle cx="980" cy="176" r="6"/><circle cx="1320" cy="130" r="5"/><circle cx="880" cy="118" r="4"/></g>
</svg>"""


def footer_flowers():
    items = "".join([
        stem_flower(160, 100, 70, "blossom", 38, lean=-6),
        stem_flower(300, 100, 46, "bud", 22, lean=5),
        stem_flower(470, 100, 82, "daisy", 38, lean=8, petal="#FFFFFF"),
        stem_flower(720, 100, 60, "tulip", 34, lean=-6),
        stem_flower(960, 100, 78, "blossom", 40, lean=8, petal="#FFD8DF"),
        stem_flower(1130, 100, 50, "daisy", 30, lean=-6),
        stem_flower(1290, 100, 74, "blossom", 38, lean=6),
    ])
    return f'<svg class="foot-flowers" viewBox="0 0 1440 110" preserveAspectRatio="xMidYMax slice" aria-hidden="true">{items}</svg>'


def petals_layer(n=12):
    import random
    rnd = random.Random(7)
    parts = []
    for i in range(n):
        left = rnd.randint(2, 96)
        size = rnd.randint(14, 26)
        delay = rnd.uniform(0, 14)
        dur = rnd.uniform(14, 24)
        tint = rnd.choice(["#FFD8DF", "#FFAAB8", "#FFFFFF", "#FFD8DF"])
        parts.append(
            f'<svg class="drift" style="left:{left}%;width:{size}px;height:{size * 1.3:.0f}px;'
            f'animation-delay:-{delay:.1f}s;animation-duration:{dur:.1f}s;--petal:{tint}" viewBox="0 0 24 32"><use href="#petal"/></svg>'
        )
    return f'<div class="petals" aria-hidden="true">{"".join(parts)}</div>'
