"""Tiny SVG chart helpers. Charts are styled by assets/article.css and inherit the site's fonts."""
import html
import math

W = 760  # common viewBox width

INCOME_COLORS = {
    "Low income": "#6F8754",
    "Lower middle income": "#C1CFA1",
    "Upper middle income": "#FFAAB8",
    "High income": "#B24A62",
}
INCOME_LABEL = {
    "Low income": "Low income",
    "Lower middle income": "Lower-middle",
    "Upper middle income": "Upper-middle",
    "High income": "High income",
}


def esc(s):
    return html.escape(str(s), quote=True)


def _svg(h, label, body, cls=""):
    return (
        f'<div class="chart-scroll"><svg class="chart {cls}" viewBox="0 0 {W} {h}" role="img" aria-label="{esc(label)}">{body}</svg></div>'
    )


def _signed(v):
    return f"{v:+.0f}%".replace("-", "−")


def scatter_income(points, labels):
    """points: [name, income_group, gdp_pc, co2_pc]. Log x-axis."""
    H, L, R, T, B = 470, 62, 18, 52, 52
    xmin, xmax = math.log10(900), math.log10(160000)
    ymax = 35

    def X(v):
        return L + (math.log10(v) - xmin) / (xmax - xmin) * (W - L - R)

    def Y(v):
        return H - B - v / ymax * (H - T - B)

    g = []
    for t in range(0, 36, 5):
        g.append(f'<line class="grid" x1="{L}" x2="{W - R}" y1="{Y(t):.1f}" y2="{Y(t):.1f}"/>')
        g.append(f'<text class="tick" x="{L - 10}" y="{Y(t) + 4:.1f}" text-anchor="end">{t}</text>')
    for v, lab in [(1000, "$1k"), (3000, "$3k"), (10000, "$10k"), (30000, "$30k"), (100000, "$100k")]:
        g.append(f'<line class="grid v" x1="{X(v):.1f}" x2="{X(v):.1f}" y1="{T}" y2="{H - B}"/>')
        g.append(f'<text class="tick" x="{X(v):.1f}" y="{H - B + 20}" text-anchor="middle">{lab}</text>')
    g.append(f'<text class="axis" x="{(L + W - R) / 2}" y="{H - 10}" text-anchor="middle">Income per person (log scale, adjusted for prices)</text>')
    g.append(f'<text class="axis" transform="translate(16 {(T + H - B) / 2}) rotate(-90)" text-anchor="middle">Tonnes of CO₂ per person</text>')
    order = ["Low income", "Lower middle income", "Upper middle income", "High income"]
    pts = sorted(points, key=lambda p: order.index(p[1]))
    for name, grp, gdp, co2 in pts:
        c = INCOME_COLORS[grp]
        g.append(
            f'<circle class="dot" cx="{X(gdp):.1f}" cy="{Y(co2):.1f}" r="5.4" fill="{c}" fill-opacity=".9"><title>{esc(name)}: '
            f'${gdp:,.0f} per person, {co2:.1f} t CO₂ per person</title></circle>'
        )
    lookup = {p[0]: p for p in points}
    for name, dx, dy, anchor, show in labels:
        p = lookup[name]
        x, y = X(p[2]), Y(p[3])
        g.append(f'<text class="pt-label" x="{x + dx:.1f}" y="{y + dy:.1f}" text-anchor="{anchor}">{esc(show)}</text>')
    lx = L
    for grp in order:
        g.append(f'<circle cx="{lx + 6}" cy="22" r="6" fill="{INCOME_COLORS[grp]}"/>')
        g.append(f'<text class="legend" x="{lx + 17}" y="26">{INCOME_LABEL[grp]}</text>')
        lx += 128 if grp != "Lower middle income" else 134
    return _svg(H, "Scatter plot of income per person against CO2 per person in 2023 for 194 economies", "".join(g))


def lines(series, ymin, ymax, yticks, xmin, xmax, xticks, colors, ylabel="", fmt=lambda v: f"{v:.2f}", end_dy=None, height=380, label_end=True, ytick_fmt=None):
    """series: {name: [(x, y), ...]}."""
    H, L, R, T, B = height, 62, 175, 24, 46

    def X(v):
        return L + (v - xmin) / (xmax - xmin) * (W - L - R)

    def Y(v):
        return H - B - (v - ymin) / (ymax - ymin) * (H - T - B)

    g = []
    for t in yticks:
        g.append(f'<line class="grid" x1="{L}" x2="{W - R}" y1="{Y(t):.1f}" y2="{Y(t):.1f}"/>')
        g.append(f'<text class="tick" x="{L - 10}" y="{Y(t) + 4:.1f}" text-anchor="end">{(ytick_fmt or fmt)(t)}</text>')
    for t in xticks:
        g.append(f'<text class="tick" x="{X(t):.1f}" y="{H - B + 22}" text-anchor="middle">{t}</text>')
    if ylabel:
        g.append(f'<text class="axis" transform="translate(16 {(T + H - B) / 2}) rotate(-90)" text-anchor="middle">{esc(ylabel)}</text>')
    for name, pts in series.items():
        c = colors[name]
        d = " ".join(f'{"M" if i == 0 else "L"}{X(x):.1f} {Y(y):.1f}' for i, (x, y) in enumerate(pts))
        g.append(f'<path class="line" d="{d}" stroke="{c}"/>')
        if label_end:
            x, y = pts[-1]
            x0, y0 = pts[0]
            dy = (end_dy or {}).get(name, 0)
            g.append(f'<circle cx="{X(x):.1f}" cy="{Y(y):.1f}" r="5" fill="{c}"/>')
            g.append(f'<circle cx="{X(x0):.1f}" cy="{Y(y0):.1f}" r="4.5" fill="#fff" stroke="{c}" stroke-width="2.2"/>')
            g.append(f'<text class="end-label" x="{X(x) + 11:.1f}" y="{Y(y) + 4 + dy:.1f}" fill="{c}"><tspan class="nm">{esc(name)}</tspan> <tspan class="num">{fmt(y)}</tspan></text>')
    return _svg(H, "Line chart", "".join(g))


def waffle(items, colors, per_row=20, size=26, gap=6, label="Each flower is one of 185 economies, grouped by whether growth came with falling emissions"):
    """items: [(name, category)] already ordered."""
    rows = math.ceil(len(items) / per_row)
    H = rows * (size + gap) + 8
    ox = (W - per_row * (size + gap) + gap) / 2
    g = []
    for i, (name, cat) in enumerate(items):
        r, c = divmod(i, per_row)
        x, y = ox + c * (size + gap), 4 + r * (size + gap)
        g.append(
            f'<g class="wf"><title>{esc(name)}</title><use href="#blossom" x="{x - 2:.1f}" y="{y - 2:.1f}" width="{size + 4}" height="{size + 4}" '
            f'style="--petal:{colors[cat][0]};--petal-edge:{colors[cat][1]};--stamen:{colors[cat][2]};--heart:{colors[cat][3]}"/></g>'
        )
    return _svg(H, label, "".join(g), "waffle")


def stacked100(rows, cats, colors, left=140, bar_h=34, gap=18):
    """rows: [(label, {cat: n})] -> 100% stacked horizontal bars with counts."""
    H = 14 + len(rows) * (bar_h + gap)
    plot_w = W - left - 30
    g = []
    for i, (lab, counts) in enumerate(rows):
        y = 8 + i * (bar_h + gap)
        total = sum(counts.values())
        g.append(f'<text class="row-label" x="{left - 12}" y="{y + bar_h / 2 - 2}" text-anchor="end">{esc(lab)}</text>')
        g.append(f'<text class="sub" x="{left - 12}" y="{y + bar_h / 2 + 14}" text-anchor="end">{total} economies</text>')
        x = left
        for c in cats:
            n = counts.get(c, 0)
            if not n:
                continue
            w = n / total * plot_w
            g.append(f'<rect x="{x:.1f}" y="{y}" width="{max(w - 2, 1):.1f}" height="{bar_h}" rx="6" fill="{colors[c]}"><title>{esc(c)}: {n} of {total}</title></rect>')
            if w > 34:
                dark = colors[c] in ("#5E7344",)
                g.append(f'<text class="seg {"light" if dark else ""}" x="{x + w / 2 - 1:.1f}" y="{y + bar_h / 2 + 5}" text-anchor="middle">{round(n / total * 100)}%</text>')
            x += w
    return _svg(H, "Share of economies in each decoupling category by income group", "".join(g))


def dumbbell(rows, xmin, xmax, xticks, left=130, c1="#B24A62", c2="#5E7344"):
    """rows: [(label, v1, v2)] dumbbell for production vs consumption change (%)."""
    row_h = 44
    H = 54 + len(rows) * row_h
    plot_w = W - left - 50

    def X(v):
        return left + (v - xmin) / (xmax - xmin) * plot_w

    g = []
    for t in xticks:
        g.append(f'<line class="grid v" x1="{X(t):.1f}" x2="{X(t):.1f}" y1="34" y2="{H - 26}"/>')
        g.append(f'<text class="tick" x="{X(t):.1f}" y="{H - 8}" text-anchor="middle">{t:+d}%</text>' if t else f'<text class="tick" x="{X(t):.1f}" y="{H - 8}" text-anchor="middle">0%</text>')
    g.append(f'<line class="zero" x1="{X(0):.1f}" x2="{X(0):.1f}" y1="34" y2="{H - 26}"/>')
    g.append(f'<circle cx="{left}" cy="14" r="6" fill="{c1}"/><text class="legend" x="{left + 12}" y="18">Emissions made inside the country</text>')
    g.append(f'<circle cx="{left + 250}" cy="14" r="6" fill="{c2}"/><text class="legend" x="{left + 262}" y="18">Emissions from what the country consumes</text>')
    for i, (lab, a, b) in enumerate(rows):
        y = 56 + i * row_h
        g.append(f'<text class="row-label" x="{left - 14}" y="{y + 5}" text-anchor="end">{esc(lab)}</text>')
        g.append(f'<line class="link" x1="{X(a):.1f}" x2="{X(b):.1f}" y1="{y}" y2="{y}"/>')
        g.append(f'<circle cx="{X(a):.1f}" cy="{y}" r="8" fill="{c1}"/>')
        g.append(f'<circle cx="{X(b):.1f}" cy="{y}" r="8" fill="{c2}"/>')
        (lo_x, lo_v), (hi_x, hi_v) = sorted([(X(a), a), (X(b), b)])
        g.append(f'<text class="val" x="{lo_x - 13:.1f}" y="{y + 4}" text-anchor="end">{_signed(lo_v)}</text>')
        g.append(f'<text class="val" x="{hi_x + 13:.1f}" y="{y + 4}">{_signed(hi_v)}</text>')
    return _svg(H, "Change in domestic versus consumption-based emissions, 1995 to 2023, for eight economies", "".join(g))


def _mix(stops, t):
    """Colour at position t (0..1) along evenly described (position, hex) stops."""
    for (p0, c0), (p1, c1) in zip(stops, stops[1:]):
        if t <= p1:
            f = (t - p0) / (p1 - p0)
            return "#" + "".join(f"{round(int(c0[i:i + 2], 16) * (1 - f) + int(c1[i:i + 2], 16) * f):02X}" for i in (1, 3, 5))
    return stops[-1][1]


CLEAN_STOPS = [(0, "#E8708F"), (0.5, "#E6CBA8"), (1, "#4F6B35")]


def two_years(points):
    """Two panels (2000 and 2023). points: [name, iso, gdp0, co2_0, low0, gdp1, co2_1, low1]."""
    H, T, B, gap, left = 480, 78, 56, 22, 48
    pw = (W - left - gap - 8) / 2
    xmin, xmax = math.log10(600), math.log10(160000)
    ymax = 35

    def Y(v):
        return H - B - min(v, ymax) / ymax * (H - T - B)

    g = ['<defs><linearGradient id="clean-grad" x1="0" x2="1">'
         + "".join(f'<stop offset="{p}" stop-color="{c}"/>' for p, c in CLEAN_STOPS) + "</linearGradient></defs>"]
    g.append(f'<text class="legend" x="{left}" y="18">Share of electricity from low-carbon sources</text>')
    g.append(f'<rect x="{left + 330}" y="9" width="180" height="11" rx="5" fill="url(#clean-grad)"/>')
    g.append(f'<text class="legend" x="{left + 322}" y="19" text-anchor="end">0%</text><text class="legend" x="{left + 518}" y="19">100%</text>')
    for k, year in enumerate([2000, 2023]):
        x0 = left + k * (pw + gap)

        def X(v):
            return x0 + (math.log10(v) - xmin) / (xmax - xmin) * pw

        g.append(f'<text class="panel-title" x="{x0 + pw / 2:.1f}" y="{T - 16}" text-anchor="middle">{year}</text>')
        for t in range(0, ymax + 1, 5):
            g.append(f'<line class="grid" x1="{x0:.1f}" x2="{x0 + pw:.1f}" y1="{Y(t):.1f}" y2="{Y(t):.1f}"/>')
            if k == 0:
                g.append(f'<text class="tick" x="{x0 - 9:.1f}" y="{Y(t) + 4:.1f}" text-anchor="end">{t}</text>')
        for v, lab in [(1000, "$1k"), (10000, "$10k"), (100000, "$100k")]:
            g.append(f'<line class="grid v" x1="{X(v):.1f}" x2="{X(v):.1f}" y1="{T}" y2="{H - B}"/>')
            g.append(f'<text class="tick" x="{X(v):.1f}" y="{H - B + 20}" text-anchor="middle">{lab}</text>')
        marked = []
        for p in points:
            name, iso = p[0], p[1]
            gdp, co2, low = p[2:5] if k == 0 else p[5:8]
            dot = (f'<circle class="dot" cx="{X(gdp):.1f}" cy="{Y(co2):.1f}" r="4.6" fill="{_mix(CLEAN_STOPS, low / 100)}">'
                   f'<title>{esc(name)}, {year}: ${gdp:,.0f} per person, {co2:.1f} t CO₂ per person, {low:.0f}% low-carbon electricity</title></circle>')
            if iso in ("CHN", "GBR"):
                marked.append((iso, name, gdp, co2, dot.replace('class="dot"', 'class="dot mark"').replace('r="4.6"', 'r="8"')))
            else:
                g.append(dot)
        for iso, name, gdp, co2, dot in marked:
            g.append(dot)
            g.append(f'<text class="pt-label" x="{X(gdp):.1f}" y="{Y(co2) - 14:.1f}" text-anchor="middle">{"China" if iso == "CHN" else "UK"} {co2:.1f} t</text>')
    g.append(f'<text class="axis" x="{(left + W) / 2}" y="{H - 10}" text-anchor="middle">Income per person (log scale, adjusted for prices) →  richer</text>')
    g.append(f'<text class="axis" transform="translate(14 {(T + H - B) / 2}) rotate(-90)" text-anchor="middle">Tonnes of CO₂ per person</text>')
    return _svg(H, "Income and CO2 per person for 179 economies in 2000 and in 2023, with China and the United Kingdom marked", "".join(g))


def strip(points, groups, xmin=-80, xmax=90):
    """One row per group, one dot per economy. points: [name, group, change_pp]; groups: [(key, label, sublabel, color, median)]."""
    left, row, T = 180, 100, 26
    H = T + row * len(groups) + 56

    def X(v):
        return left + (v - xmin) / (xmax - xmin) * (W - left - 14)

    bottom = T + row * len(groups)
    g = []
    for t in range(-75, 76, 25):
        g.append(f'<line class="grid v" x1="{X(t):.1f}" x2="{X(t):.1f}" y1="{T}" y2="{bottom}"/>')
        g.append(f'<text class="tick" x="{X(t):.1f}" y="{bottom + 20}" text-anchor="middle">{("+" if t > 0 else "") + str(t).replace("-", "−")}</text>')
    g.append(f'<line class="zero dashed" x1="{X(0):.1f}" x2="{X(0):.1f}" y1="{T - 6}" y2="{bottom}"/>')
    for i, (key, lab, sub, col, med) in enumerate(groups):
        cy = T + row * i + row / 2
        g.append(f'<text class="row-label" x="{left - 14}" y="{cy - 2:.1f}" text-anchor="end">{esc(lab)}</text>')
        g.append(f'<text class="sub" x="{left - 14}" y="{cy + 15:.1f}" text-anchor="end">{esc(sub)}</text>')
        members = sorted((p for p in points if p[1] == key), key=lambda p: p[2])
        placed = []
        lanes = [0] + [s * k for k in range(1, 40) for s in (-1, 1)]
        for name, _, v in members:
            # nudge up or down until the dot no longer covers its neighbours
            off = next((n * 2 for n in lanes if abs(n * 2) <= 42 and all(math.hypot(X(v) - px, n * 2 - py) >= 7.6 for px, py in placed)), None)
            if off is None:
                off = max((n * 2 for n in lanes if abs(n * 2) <= 42), key=lambda y: min(math.hypot(X(v) - px, y - py) for px, py in placed))
            placed.append((X(v), off))
            g.append(f'<circle class="dot" cx="{X(v):.1f}" cy="{cy + off:.1f}" r="4.4" fill="{col}" fill-opacity=".85"><title>{esc(name)}: {v:+.1f} points</title></circle>')
        g.append(f'<rect x="{X(med) - 2.5:.1f}" y="{cy - 40:.1f}" width="5" height="80" rx="2.5" fill="#33402A"/>')
        g.append(f'<text class="pt-label" x="{X(med) + 8:.1f}" y="{cy - 34:.1f}">typical: {f"{med:+.1f}" if med else "0"}</text>')
    g.append(f'<text class="axis" x="{X((xmin + xmax) / 2):.1f}" y="{H - 8}" text-anchor="middle">Change in low-carbon share of electricity, 2000 → 2023 (percentage points)</text>')
    return _svg(H, "Change in low-carbon electricity share for each economy, grouped by growth category", "".join(g))


SOURCES = [("Coal", "#8E3248"), ("Gas", "#E0708A"), ("Oil", "#FFC2CC"), ("Nuclear", "#3F5A2E"),
           ("Hydro", "#6F8754"), ("Wind", "#9DB17F"), ("Solar", "#C1CFA1"), ("Bioenergy & other", "#E6EDD8")]


def electricity(data):
    """Stacked area charts. data: {economy: [[year, coal, gas, oil, nuclear, hydro, wind, solar, other, low_carbon], ...]}."""
    H, T, B, gap, left = 440, 112, 40, 30, 44
    pw = (W - left - gap - 8) / 2
    g = []
    for row_y, title, items in [(20, "Fossil fuels", SOURCES[:3]), (44, "Low-carbon", SOURCES[3:])]:
        g.append(f'<text class="legend strong" x="{left}" y="{row_y + 4}">{title}</text>')
        x = left + 92
        for lab, col in items:
            g.append(f'<rect x="{x}" y="{row_y - 7}" width="13" height="13" rx="3" fill="{col}" stroke="#8FA375" stroke-width=".6"/>')
            g.append(f'<text class="legend" x="{x + 18}" y="{row_y + 4}">{esc(lab)}</text>')
            x += 34 + len(lab) * 7
    for k, name in enumerate(["China", "United Kingdom"]):
        rows = data[name]
        x0 = left + k * (pw + gap)

        def X(year):
            return x0 + (year - 2000) / 23 * pw

        def Y(v):
            return H - B - v / 100 * (H - T - B)

        g.append(f'<text class="panel-title" x="{x0 + pw / 2:.1f}" y="{T - 30}" text-anchor="middle">{name}</text>')
        g.append(f'<text class="sub" x="{x0 + pw / 2:.1f}" y="{T - 12}" text-anchor="middle">low-carbon share: {rows[0][-1]:.0f}% in 2000, {rows[-1][-1]:.0f}% in 2023</text>')
        base = [0.0] * len(rows)
        fossil_top = None
        for i, (lab, col) in enumerate(SOURCES):
            top = [b + r[i + 1] for b, r in zip(base, rows)]
            upper = " ".join(f"{X(r[0]):.1f},{Y(min(t, 100)):.1f}" for r, t in zip(rows, top))
            lower = " ".join(f"{X(r[0]):.1f},{Y(min(b, 100)):.1f}" for r, b in zip(reversed(rows), reversed(base)))
            g.append(f'<polygon points="{upper} {lower}" fill="{col}"><title>{esc(name)}: {esc(lab)}, {rows[0][i + 1]:.1f}% in 2000 and {rows[-1][i + 1]:.1f}% in 2023</title></polygon>')
            base = top
            if i == 2:
                fossil_top = upper
        g.append(f'<polyline points="{fossil_top}" fill="none" stroke="#1F2A19" stroke-width="2.2"/>')
        for year in [2000, 2008, 2016, 2023]:
            anchor = "start" if year == 2000 else "end" if year == 2023 else "middle"
            g.append(f'<text class="tick" x="{X(year):.1f}" y="{H - B + 20}" text-anchor="{anchor}">{year}</text>')
        if k == 0:
            for v in [0, 25, 50, 75, 100]:
                g.append(f'<text class="tick" x="{x0 - 8:.1f}" y="{Y(v) + 4:.1f}" text-anchor="end">{v}%</text>')
    return _svg(H, "Electricity generation by source in China and the United Kingdom, 2000 to 2023", "".join(g))

