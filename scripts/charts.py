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


def _fmt(v, d=0):
    return f"{v:,.{d}f}"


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


def hbars(rows, vmax, unit="", fmt_d=1, left=170, bar_h=26, gap=12, colors=None, note_right=None, label_w=None, vmin=0):
    """rows: [(label, value, color)] simple horizontal bars (supports negatives when vmin<0)."""
    H = 20 + len(rows) * (bar_h + gap)
    plot_w = W - left - 80
    span = vmax - vmin

    def X(v):
        return left + (v - vmin) / span * plot_w

    g = []
    zero = X(0)
    g.append(f'<line class="zero" x1="{zero:.1f}" x2="{zero:.1f}" y1="6" y2="{H - 6}"/>')
    for i, (lab, val, col) in enumerate(rows):
        y = 12 + i * (bar_h + gap)
        x0, x1 = sorted([zero, X(val)])
        g.append(f'<text class="row-label" x="{left - 12}" y="{y + bar_h / 2 + 5}" text-anchor="end">{esc(lab)}</text>')
        g.append(f'<rect class="bar" x="{x0:.1f}" y="{y}" width="{max(x1 - x0, 2):.1f}" height="{bar_h}" rx="7" fill="{col}"/>')
        tx = x1 + 8 if val >= 0 else x0 - 8
        anchor = "start" if val >= 0 else "end"
        g.append(f'<text class="val" x="{tx:.1f}" y="{y + bar_h / 2 + 5}" text-anchor="{anchor}">{"+" if (val > 0 and vmin < 0) else ""}{_fmt(val, fmt_d).replace("-", "−")}{unit}</text>')
    return _svg(H, "Bar chart", "".join(g))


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


def paths(series, colors, label_offsets, label_colors=None):
    """Development trajectories: x = income per person (log), y = CO2 per person. series: {name: [(year, gdp, co2)]}"""
    H, L, R, T, B = 470, 62, 20, 20, 52
    xmin, xmax = math.log10(2200), math.log10(95000)
    ymax = 22

    def X(v):
        return L + (math.log10(v) - xmin) / (xmax - xmin) * (W - L - R)

    def Y(v):
        return H - B - v / ymax * (H - T - B)

    g = []
    for t in range(0, 23, 5):
        g.append(f'<line class="grid" x1="{L}" x2="{W - R}" y1="{Y(t):.1f}" y2="{Y(t):.1f}"/>')
        g.append(f'<text class="tick" x="{L - 10}" y="{Y(t) + 4:.1f}" text-anchor="end">{t}</text>')
    for v, lab in [(3000, "$3k"), (10000, "$10k"), (30000, "$30k"), (80000, "$80k")]:
        g.append(f'<line class="grid v" x1="{X(v):.1f}" x2="{X(v):.1f}" y1="{T}" y2="{H - B}"/>')
        g.append(f'<text class="tick" x="{X(v):.1f}" y="{H - B + 20}" text-anchor="middle">{lab}</text>')
    g.append(f'<text class="axis" x="{(L + W - R) / 2}" y="{H - 10}" text-anchor="middle">Income per person (log scale) →  richer</text>')
    g.append(f'<text class="axis" transform="translate(16 {(T + H - B) / 2}) rotate(-90)" text-anchor="middle">Tonnes of CO₂ per person</text>')
    for name, pts in series.items():
        c = colors[name]
        d = " ".join(f'{"M" if i == 0 else "L"}{X(g_):.1f} {Y(c_):.1f}' for i, (_, g_, c_) in enumerate(pts))
        g.append(f'<path class="line" d="{d}" stroke="{c}"/>')
        (_, g0, c0), (_, g1, c1) = pts[0], pts[-1]
        g.append(f'<circle cx="{X(g0):.1f}" cy="{Y(c0):.1f}" r="5" fill="#fff" stroke="{c}" stroke-width="2.4"/>')
        g.append(f'<circle cx="{X(g1):.1f}" cy="{Y(c1):.1f}" r="6" fill="{c}"/>')
        dx, dy, anchor, at = label_offsets[name]
        gx, cy = (g0, c0) if at == "start" else (g1, c1)
        lc = (label_colors or {}).get(name, c)
        g.append(f'<text class="end-label nm" x="{X(gx) + dx:.1f}" y="{Y(cy) + dy:.1f}" fill="{lc}" text-anchor="{anchor}">{esc(name)}</text>')
    g.append(f'<g class="legend"><circle cx="{L + 8}" cy="{T + 8}" r="5" fill="#fff" stroke="#5B6A4B" stroke-width="2"/><text x="{L + 20}" y="{T + 12}">1995</text>'
             f'<circle cx="{L + 78}" cy="{T + 8}" r="6" fill="#5B6A4B"/><text x="{L + 90}" y="{T + 12}">2023</text></g>')
    return _svg(H, "Paths of six countries from 1995 to 2023 in income per person and CO2 per person", "".join(g))


def waffle(items, colors, per_row=20, size=26, gap=6):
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
    return _svg(H, "Each flower is one of 185 economies, grouped by whether growth came with falling emissions", "".join(g), "waffle")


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
        g.append(f'<text class="val" x="{X(a) - 12:.1f}" y="{y + 4}" text-anchor="end">{a:+.0f}%</text>')
        g.append(f'<text class="val" x="{X(b) + 13:.1f}" y="{y + 4}">{b:+.0f}%</text>')
    return _svg(H, "Change in domestic versus consumption-based emissions, 1995 to 2023, for seven economies", "".join(g))


def cluster_scatter(points, colors, labels, xmax=540, ymax=400, ymin=-100, xmin=-40):
    H, L, R, T, B = 440, 62, 24, 40, 52

    def X(v):
        return L + (v - xmin) / (xmax - xmin) * (W - L - R)

    def Y(v):
        return H - B - (v - ymin) / (ymax - ymin) * (H - T - B)

    g = []
    for t in range(ymin + 100 if ymin % 100 == 0 else 0, ymax + 1, 100):
        g.append(f'<line class="grid" x1="{L}" x2="{W - R}" y1="{Y(t):.1f}" y2="{Y(t):.1f}"/>')
        g.append(f'<text class="tick" x="{L - 10}" y="{Y(t) + 4:.1f}" text-anchor="end">{t}%</text>')
    for t in range(0, xmax + 1, 100):
        g.append(f'<text class="tick" x="{X(t):.1f}" y="{H - B + 22}" text-anchor="middle">{t}%</text>')
    g.append(f'<line class="zero" x1="{L}" x2="{W - R}" y1="{Y(0):.1f}" y2="{Y(0):.1f}"/>')
    g.append(f'<text class="axis" x="{(L + W - R) / 2}" y="{H - 10}" text-anchor="middle">Change in income per person, 2000 → 2023</text>')
    g.append(f'<text class="axis" transform="translate(16 {(T + H - B) / 2}) rotate(-90)" text-anchor="middle">Change in CO₂ per person</text>')
    for name, k, gx, cy in sorted(points, key=lambda p: -p[1]):
        g.append(f'<circle class="dot" cx="{X(min(gx, xmax)):.1f}" cy="{Y(min(cy, ymax)):.1f}" r="5.2" fill="{colors[k][0]}" fill-opacity=".88" stroke="{colors[k][1]}" stroke-width="1"><title>{esc(name)}</title></circle>')
    lk = {p[0]: p for p in points}
    for name, dx, dy, anchor in labels:
        p = lk[name]
        g.append(f'<text class="pt-label" x="{X(min(p[2], xmax)) + dx:.1f}" y="{Y(min(p[3], ymax)) + dy:.1f}" text-anchor="{anchor}">{esc(name)}</text>')
    return _svg(H, "Scatter plot of 179 economies grouped into three development pathways", "".join(g))
