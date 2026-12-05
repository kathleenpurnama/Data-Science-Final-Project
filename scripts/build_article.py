#!/usr/bin/env python3
"""Build the plain-language project story (index.html).

Usage (from the repository root):
    python3 scripts/build_article.py
Reads data/site_data.json (see extract_chart_data.py) and writes index.html.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import art  # noqa: E402
import charts as C  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
D = json.loads((ROOT / "data" / "site_data.json").read_text())
REPO = "https://github.com/kathleenpurnama/Data-Science-Final-Project"
NB = f"{REPO}/blob/main/Economic_Growth_and_Environmental_Sustainability.ipynb"

# ---- sanity checks: the prose below quotes these numbers -------------------------------------------------
assert D["q1_n"] == 194 and D["q1_spearman"] == 0.86
assert D["q3_counts"] == {"Absolute decoupling": 37, "Relative decoupling": 83, "Coupled growth": 63, "Contraction or stagnation": 2}
assert D["q2_corr"][0][1:] == [0.767, 0.898] and D["q2_corr"][-1][1:] == [0.616, 0.861]
assert D["q4_median_pp"]["Absolute decoupling"] == 14.51 and D["q4_median_pp"]["Relative decoupling"] == 2.13
assert (D["q5_prod_abs"], D["q5_cons_abs"], len(D["q5_lost"])) == (31, 25, 7)
assert [D["q6_clusters"][str(k)]["n"] for k in range(3)] == [23, 64, 92]

# ---------------------------------------------------------------------------------------------------------
# Charts
# ---------------------------------------------------------------------------------------------------------
fig_scatter = C.scatter_income(
    D["q1_points"],
    [
        ("Qatar", -9, -9, "end", "Qatar"),
        ("United States", 10, 4, "start", "United States"),
        ("Switzerland", 8, -9, "start", "Switzerland"),
        ("Macao SAR, China", 0, 22, "middle", "Macao"),
        ("Sweden", -9, -8, "end", "Sweden"),
        ("China", 10, 4, "start", "China"),
        ("India", 10, -6, "start", "India"),
    ],
)

wealthy = [(n, v, "#B24A62") for n, v in D["q1_wealthy_high"]] + [
    (n.replace(" SAR, China", ""), v, "#8FA375") for n, v in D["q1_wealthy_low"][::-1]
]
fig_wealthy = C.hbars(wealthy, vmax=36, unit=" t", left=190, bar_h=24, gap=10)

fig_corr = C.lines(
    {"Ranking match": [(y, s) for y, p, s in D["q2_corr"]], "Number match": [(y, p) for y, p, s in D["q2_corr"]]},
    ymin=0.5, ymax=1.0, yticks=[0.5, 0.6, 0.7, 0.8, 0.9, 1.0], xmin=1995, xmax=2023, xticks=[1995, 2000, 2005, 2010, 2015, 2020, 2023],
    colors={"Ranking match": "#5E7344", "Number match": "#B24A62"}, ylabel="Strength of the link (1 = perfect)", fmt=lambda v: f"{v:.2f}", height=340,
)

LINE_COLORS = {"Low income": "#5E7344", "Lower middle income": "#A5B68D", "Upper middle income": "#F28BA0", "High income": "#B24A62"}
fig_intensity = C.lines(
    {C.INCOME_LABEL[k] if False else k: [tuple(p) for p in v] for k, v in D["q2_intensity"].items()},
    ymin=0, ymax=0.30, yticks=[0, 0.05, 0.10, 0.15, 0.20, 0.25, 0.30], xmin=1995, xmax=2023, xticks=[1995, 2000, 2005, 2010, 2015, 2020, 2023],
    colors=LINE_COLORS, ylabel="kg of CO₂ per $ of economic output", fmt=lambda v: f"{v:.2f}", ytick_fmt=lambda v: f"{v:.2f}", height=380,
    end_dy={"Upper middle income": -9, "Lower middle income": 9},
)

PATH_COLORS = {"United States": "#8E3248", "United Kingdom": "#D9657F", "Sweden": "#F28BA0", "China": "#4F6538", "India": "#7E9262", "South Africa": "#A9B58A"}
fig_paths = C.paths(
    {k: v for k, v in D["q2_paths"].items()},
    PATH_COLORS,
    {"United States": (-12, 5, "end", "start"), "United Kingdom": (-12, 5, "end", "start"), "Sweden": (10, 24, "start", "end"),
     "China": (12, 5, "start", "end"), "India": (12, 5, "start", "end"), "South Africa": (-12, 5, "end", "start")},
    label_colors={"Sweden": "#C95D78", "South Africa": "#6F8754"},
)

CATS = ["Absolute decoupling", "Relative decoupling", "Coupled growth", "Contraction or stagnation"]
WF = {
    "Absolute decoupling": ("#7E9262", "#5E7344", "#FFD8DF", "#FFFFFF"),
    "Relative decoupling": ("#C1CFA1", "#A5B68D", "#5E7344", "#FFFFFF"),
    "Coupled growth": ("#FFAAB8", "#E98BA0", "#B24A62", "#C1CFA1"),
    "Contraction or stagnation": ("#E9E3E5", "#CFC6C9", "#9A8E92", "#CFC6C9"),
}
fig_waffle = C.waffle([(n, c) for n, _, c in sorted(D["q3_waffle"], key=lambda r: CATS.index(r[2]))], WF)

BAR_COL = {"Absolute decoupling": "#5E7344", "Relative decoupling": "#C1CFA1", "Coupled growth": "#FFAAB8", "Contraction or stagnation": "#E5E0E2"}
fig_income_bars = C.stacked100(
    [(C.INCOME_LABEL[g], D["q3_by_income"][g]) for g in ["High income", "Upper middle income", "Lower middle income", "Low income"]],
    CATS, BAR_COL,
)

e = D["q4_median_pp"]
fig_elec = C.hbars(
    [("Grew and cut emissions", e["Absolute decoupling"], "#5E7344"), ("Grew, emissions rose slower", e["Relative decoupling"], "#A5B68D"),
     ("Grew, emissions rose as fast", e["Coupled growth"], "#FFAAB8")],
    vmax=18, unit=" pts", left=230, bar_h=34, gap=16,
)

ni = D["q5_net_import_by_income"]
fig_netimp = C.hbars(
    [("High income", ni["High income"], "#B24A62"), ("Upper-middle", ni["Upper middle income"], "#8FA375"),
     ("Lower-middle", ni["Lower middle income"], "#8FA375"), ("Low income", ni["Low income"], "#B24A62")],
    vmax=2300, vmin=-2300, unit=" Mt", fmt_d=0, left=160, bar_h=30, gap=14,
)

order = ["Belgium", "Belarus", "Switzerland", "Latvia", "Ireland", "United States", "Malta"]
lost = {n: (a, b) for n, a, b in D["q5_lost"]}
fig_dumbbell = C.dumbbell([(n, *lost[n]) for n in order], xmin=-60, xmax=300, xticks=[-50, 0, 50, 100, 150, 200, 250, 300])

CL = {0: ("#B24A62", "#8E3248"), 1: ("#8FA375", "#5E7344"), 2: ("#FFAAB8", "#E98BA0")}
fig_clusters = C.cluster_scatter(
    D["q6_points"], CL,
    [("China", -10, -10, "end"), ("India", 9, -9, "start"), ("Indonesia", -9, -9, "end"), ("Denmark", 9, 17, "start"), ("Poland", 9, 18, "start")],
)


def cluster_card(k, name, blurb, examples, color):
    c = D["q6_clusters"][str(k)]

    def bar(label, val, unit, scale):
        w = min(abs(val) / scale * 100, 100)
        cls = "neg" if val < 0 else ""
        sign = "+" if val > 0 else "−" if val < 0 else ""
        return (f'<div class="mini"><span>{label}</span><div class="track"><i class="{cls}" style="width:{max(w, 2):.0f}%;background:{color}"></i></div>'
                f'<b>{sign}{abs(val):,.0f}{unit}</b></div>')

    low = c["low_carbon_change_pp"]
    low_w = min(abs(low) / 30 * 100, 100)
    low_sign = "+" if low > 0 else "−"
    return f"""
    <article class="path-card" style="--accent:{color}">
      <header><span class="swatch"></span><h4>{name}</h4><p class="count">{c["n"]} economies</p></header>
      <p>{blurb}</p>
      <div class="minis">
        {bar("Income per person", c["gdp_change_pct"], "%", 250)}
        {bar("CO₂ per person", c["co2_change_pct"], "%", 250)}
        <div class="mini"><span>Clean-power share</span><div class="track"><i class="{"neg" if low < 0 else ""}" style="width:{max(low_w, 2):.0f}%;background:{color}"></i></div><b>{low_sign}{abs(low):.1f} pts</b></div>
      </div>
      <p class="examples"><em>For example:</em> {examples}</p>
    </article>"""


path_cards = (
    cluster_card(0, "Fast growth, fast-rising emissions", "Incomes more than tripled, and emissions per person grew just as fast.", "China, India, Bangladesh, Viet Nam", "#B24A62")
    + cluster_card(1, "Growth with cleaner power", "Incomes grew by about half while emissions per person barely moved, as electricity got much cleaner.", "Denmark, Germany, United Kingdom, Poland, Romania", "#6F8754")
    + cluster_card(2, "Growth, rising emissions, no clean-up", "Similar income growth to the group above, but emissions climbed and the clean share of electricity slipped.", "Indonesia, Philippines, Brazil, Canada, Switzerland", "#F28BA0")
)


def legend_item(cat, n, text):
    p, edge, stamen, heart = WF[cat]
    return (f'<li><svg viewBox="0 0 100 100" width="34" height="34" aria-hidden="true" style="--petal:{p};--petal-edge:{edge};--stamen:{stamen};--heart:{heart}"><use href="#blossom"/></svg>'
            f'<div><b>{cat.replace("Contraction or stagnation", "Shrank or stood still")} <span>· {n}</span></b><p>{text}</p></div></li>')


waffle_legend = '<ul class="wf-legend">' + "".join([
    legend_item("Absolute decoupling", 37, "The economy grew <em>and</em> total CO₂ went down."),
    legend_item("Relative decoupling", 83, "The economy grew; emissions rose, but more slowly."),
    legend_item("Coupled growth", 63, "Emissions rose as fast as (or faster than) the economy."),
    legend_item("Contraction or stagnation", 2, "The economy shrank or stood still."),
]) + "</ul>"

# ---------------------------------------------------------------------------------------------------------
# Page
# ---------------------------------------------------------------------------------------------------------
BADGE = '<span class="badge"><svg viewBox="0 0 100 100" aria-hidden="true"><use href="#blossom"/></svg><b>{n}</b></span>'

PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Can Countries Get Richer Without Costing the Earth? | Kathleen Purnama</title>
<meta name="description" content="A data story about economic growth and carbon emissions: which countries have grown their economies while cutting CO₂, and what set them apart.">
<meta name="theme-color" content="#FFD8DF">
<meta property="og:title" content="Can Countries Get Richer Without Costing the Earth?">
<meta property="og:description" content="Nearly three decades of data from almost 200 economies, and what they say about growth and carbon emissions.">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'%3E%3Ccircle cx='50' cy='50' r='46' fill='%23FFD8DF'/%3E%3Ccircle cx='50' cy='50' r='14' fill='%23A5B68D'/%3E%3Ccircle cx='50' cy='26' r='13' fill='%23FFAAB8'/%3E%3Ccircle cx='73' cy='43' r='13' fill='%23FFAAB8'/%3E%3Ccircle cx='64' cy='70' r='13' fill='%23FFAAB8'/%3E%3Ccircle cx='36' cy='70' r='13' fill='%23FFAAB8'/%3E%3Ccircle cx='27' cy='43' r='13' fill='%23FFAAB8'/%3E%3Ccircle cx='50' cy='50' r='9' fill='%23A5B68D'/%3E%3C/svg%3E">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Fraunces:ital,opsz,wght@0,9..144,400;0,9..144,600;1,9..144,400;1,9..144,500&family=Inter:wght@400;500;600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="assets/article.css">
</head>
<body>
@@SPRITE@@
<div class="progress" id="progress"></div>

<header class="topbar">
  <a class="brand" href="#top"><svg viewBox="0 0 100 100" aria-hidden="true"><use href="#blossom"/></svg>Kathleen Purnama</a>
  <nav>
    <a href="#background">Background</a>
    <a href="#how">How we did it</a>
    <a href="#findings">Findings</a>
    <a href="#takeaways">Takeaways</a>
    <a class="pill" href="notebook.html">Technical walkthrough</a>
  </nav>
</header>

<main id="top">
  <section class="hero">
    @@BRANCH@@
    @@PETALS@@
    <div class="hero-inner">
      <p class="kicker">A data story</p>
      <h1>Can countries get richer <em>without costing the Earth?</em></h1>
      <p class="dek">We followed nearly three decades of data from almost 200 economies to find out whether growing an economy has to mean burning more carbon.</p>
      <p class="byline">By <b>Kathleen Purnama</b> <span>with Tabish Navaid</span> · CS 215, Introduction to Data Science</p>
      <div class="cta"><a class="btn solid" href="#story">Start reading</a><a class="btn outline" href="#findings">Jump to the findings</a></div>
    </div>
    @@SCENE@@
  </section>

  <section class="numbers" aria-label="Key numbers">
    <div class="num"><b>37</b><span>of 185 economies grew their economies <em>while their total CO₂ fell</em> (1995–2023)</span></div>
    <div class="num"><b>47%</b><span>of high-income economies managed it. <em>No low-income economy did.</em></span></div>
    <div class="num"><b>7</b><span>economies lost that title once the pollution <em>in the goods they buy</em> was counted</span></div>
  </section>

  <article class="story" id="story">

    <section class="prose lede reveal">
      <p class="dropcap">For most of modern history, getting richer has meant burning more fuel. Factories, power plants, trucks and heating systems all run on energy, and for generations most of that energy came from coal, oil and gas. Burning them releases carbon dioxide (CO₂), a gas that traps heat in the atmosphere.</p>
      <p>That leaves every country that wants a higher standard of living with an uncomfortable question: <strong>is damaging the environment simply the price of growth?</strong></p>
      <p>We went looking for the answer in public data. The short version is that it is <em>not</em> inevitable. Some economies have grown while their emissions fell. But they are the exception, they are mostly wealthy, and the full story turns out to be more complicated than it first looks.</p>
    </section>

    @@DIV@@

    <!-- ======================= BACKGROUND ======================= -->
    <section class="prose reveal" id="background">
      <p class="eyebrow">Background</p>
      <h2>Why we asked this question</h2>
      <p>Economic development has lifted living standards around the world, but it has also historically come with more energy use and more emissions. As countries continue to develop, it matters whether those two things must travel together.</p>
      <p>We did not want to assume that growth is either good or bad for the environment. Instead, we let the data speak: we compared countries rich and poor, followed them across the years, and looked closely at the ones that broke the usual pattern.</p>
      <h3>A few terms, in plain English</h3>
    </section>

    <section class="glossary reveal">
      <div class="term">@@CORNER@@<h4>Income per person</h4><p>How much a country produces each year, divided by its population (GDP per capita). We use it as a stand-in for how prosperous a country is. Prices are adjusted so a dollar buys about the same thing everywhere and in every year.</p></div>
      <div class="term">@@CORNER@@<h4>CO₂ per person</h4><p>The tonnes of carbon dioxide a country releases in a year, divided by its population. This lets us compare tiny and huge countries fairly.</p></div>
      <div class="term">@@CORNER@@<h4>Carbon intensity</h4><p>How much CO₂ is released for each dollar of economic output. A lower number means the economy is more carbon-efficient.</p></div>
      <div class="term">@@CORNER@@<h4>Decoupling</h4><p>When an economy grows without a matching rise in emissions. <b>Absolute</b> decoupling is the strict version: the economy grows <em>and</em> total CO₂ falls.</p></div>
      <div class="term">@@CORNER@@<h4>Consumption-based emissions</h4><p>The CO₂ behind everything a country <em>buys and uses</em>, even when the goods were made abroad. The usual measure counts only what is released inside its borders.</p></div>
    </section>

    @@DIV@@

    <!-- ======================= PROCESS ======================= -->
    <section class="prose reveal" id="how">
      <p class="eyebrow">How we did it</p>
      <h2>From raw numbers to answers</h2>
      <p>You do not need a statistics background to follow what we did. Think of it as growing a garden, in four steps.</p>
    </section>

    <section class="steps reveal">
      <div class="step">@@S1@@<h4>1 · Gather</h4><p>We collected free public data on emissions and energy from <b>Our World in Data</b>, and on national income from the <b>World Bank</b>.</p></div>
      <div class="step">@@S2@@<h4>2 · Tidy and match</h4><p>Each source names countries differently and covers different years. We lined them up, removed regional totals such as “World” and “Europe,” and kept real economies only.</p></div>
      <div class="step">@@S3@@<h4>3 · Make fair comparisons</h4><p>We turned raw totals into measures that can be compared: emissions <em>per person</em>, emissions <em>per dollar</em>, and <em>change over time</em> since 1995.</p></div>
      <div class="step">@@S4@@<h4>4 · Look for patterns</h4><p>We drew charts, measured how closely things move together, and sorted countries into groups with similar journeys. Then we asked what the patterns mean.</p></div>
    </section>

    <section class="prose reveal">
      <p>Not every country reports every number, especially lower-income ones. So each question below uses the economies that have the data it needs, between about 120 and 195 of them depending on the question. We say how many each time.</p>
    </section>

    @@DIV@@

    <!-- ======================= FINDINGS ======================= -->
    <section class="prose reveal" id="findings">
      <p class="eyebrow">What we found</p>
      <h2>Six things the data showed us</h2>
    </section>

    <!-- ---------- Finding 1 ---------- -->
    <section class="chapter" id="f1">
      <header class="chap-head reveal">@@B1@@<div><p class="eyebrow">Finding one</p><h3>Richer countries pollute more per person. But wealth is not destiny.</h3></div></header>

      <div class="prose reveal">
        <p>We began with a snapshot of 2023. Among 194 economies, the pattern is clear: the higher a country’s income per person, the more CO₂ each resident tends to emit. Our score for how closely the two line up was <strong>0.86 out of 1</strong>, a strong link.</p>
      </div>

      <figure class="figure reveal">
        <figcaption><b>Each dot is a country in 2023</b><span>Income per person vs. CO₂ per person</span></figcaption>
        @@F_SCATTER@@
        <p class="src">Source: Our World in Data; World Bank. Analysis by Kathleen Purnama and Tabish Navaid. Hover over a dot to see the country.</p>
      </figure>

      <div class="read reveal">
        <div><h5>How to read it</h5><p>Dots further right belong to richer countries; dots higher up emit more CO₂ per resident. Colors show the World Bank’s income groups.</p></div>
        <div><h5>What we see</h5><p>The dots climb from lower left to upper right, so richer usually means more emissions. But look at the right-hand side: the cloud <b>fans out</b>. Countries with similar incomes can have wildly different footprints.</p></div>
      </div>

      <div class="prose reveal">
        <p>Zoom in on the wealthiest quarter of countries and the gap is stark. Qatar emits about 33 tonnes of CO₂ per person each year. Macao emits about 1.3. Income alone explained less than half of the differences between countries in our model, so something else is going on. How a country makes its electricity, what its economy is built around and what it imports are the questions we take up next.</p>
      </div>

      <figure class="figure reveal">
        <figcaption><b>Same wealth bracket, very different footprints</b><span>The five highest and five lowest emitters among the richest quarter of economies, 2023</span></figcaption>
        @@F_WEALTHY@@
        <p class="src">t = tonnes of CO₂ per person. Source: Our World in Data; World Bank.</p>
      </figure>

      <div class="read reveal">
        <div><h5>How to read it</h5><p>Each bar is one economy. Long red bars are high emitters; short green bars are low emitters. All ten are among the wealthiest.</p></div>
        <div><h5>What we see</h5><p>Among the wealthiest economies, some emit about 3.5 tonnes per person (Sweden, Portugal, Switzerland) while others emit seven to nine times as much (Bahrain, Qatar). Wealth sets the stage, but it does not write the script.</p></div>
      </div>
    </section>

    @@DIV@@

    <!-- ---------- Finding 2 ---------- -->
    <section class="chapter" id="f2">
      <header class="chap-head reveal">@@B2@@<div><p class="eyebrow">Finding two</p><h3>The link between wealth and emissions is loosening.</h3></div></header>

      <div class="prose reveal">
        <p>A snapshot can hide a lot, so we followed 186 economies year by year from 1995 to 2023. If getting richer has become less tied to polluting more, the link between the two should weaken over time.</p>
      </div>

      <figure class="figure reveal">
        <figcaption><b>How tightly are income and emissions linked?</b><span>186 economies, 1995–2023</span></figcaption>
        @@F_CORR@@
        <p class="src">“Ranking match”: do richer countries tend to rank higher in emissions per person? “Number match”: how closely do the actual values line up? Source: Our World in Data; World Bank.</p>
      </figure>

      <div class="read reveal">
        <div><h5>How to read it</h5><p>A score of 1 means income perfectly predicts emissions; 0 means no relationship. A line sloping downward means the link is getting weaker.</p></div>
        <div><h5>What we see</h5><p>Both lines drift down. The number match slid from <b>0.77 to 0.62</b>, and the ranking match from 0.90 to 0.86. Wealthier countries still emit more on average, but income explains less than it used to.</p></div>
      </div>

      <div class="prose reveal">
        <p>One piece of the puzzle is carbon efficiency: how much CO₂ an economy releases for each dollar it produces. But the improvement is not shared equally.</p>
      </div>

      <figure class="figure reveal">
        <figcaption><b>Carbon per dollar of output has halved in rich economies</b><span>Median carbon intensity by income group</span></figcaption>
        @@F_INTENSITY@@
        <p class="src">Hollow dots mark 1995, solid dots 2023. Income groups are today’s World Bank classifications. Source: Our World in Data; World Bank.</p>
      </figure>

      <div class="read reveal">
        <div><h5>How to read it</h5><p>Lower is cleaner: each line shows how much CO₂ a typical economy in that group releases for every dollar it produces.</p></div>
        <div><h5>What we see</h5><p>High-income economies cut their carbon intensity roughly in half (0.26 to 0.13). Low- and lower-middle-income economies moved the other way, with their carbon intensity creeping up.</p></div>
      </div>

      <div class="callout reveal">
        <p class="callout-title">Efficient is not the same as clean</p>
        <p>Becoming more efficient does not guarantee that emissions fall. China cut its carbon intensity by <b>61%</b>, yet its CO₂ per person still rose by <b>214%</b>, because its economy grew so quickly. Sweden and the United Kingdom, in contrast, grew richer <i>and</i> cut emissions per person.</p>
      </div>

      <figure class="figure reveal">
        <figcaption><b>Six countries, six journeys</b><span>Income per person and CO₂ per person, 1995 to 2023</span></figcaption>
        @@F_PATHS@@
        <p class="src">Each line starts at a hollow dot (1995) and ends at a solid dot (2023). Source: Our World in Data; World Bank.</p>
      </figure>

      <div class="read reveal">
        <div><h5>How to read it</h5><p>Moving right means a country is getting richer. Moving up means each person emits more; moving down means they emit less.</p></div>
        <div><h5>What we see</h5><p>The United States, United Kingdom and Sweden all moved <b>right and down</b>: richer, with lower emissions per person. China and India moved <b>right and up</b>, starting from far lower levels. Different countries, different directions.</p></div>
      </div>
    </section>

    @@DIV@@

    <!-- ---------- Finding 3 ---------- -->
    <section class="chapter" id="f3">
      <header class="chap-head reveal">@@B3@@<div><p class="eyebrow">Finding three</p><h3>Some economies really have grown while cutting emissions. Most have not.</h3></div></header>

      <div class="prose reveal">
        <p>Now to the heart of the question. For each of 185 economies, we compared how much its economy grew between 1995 and 2023 with how its <em>total</em> CO₂ emissions changed, and sorted each one into a category.</p>
      </div>

      <figure class="figure reveal">
        <figcaption><b>185 economies, one flower each</b><span>Did growth come with falling emissions? 1995–2023</span></figcaption>
        @@F_WAFFLE@@
        @@WF_LEGEND@@
        <p class="src">Hover over a flower to see the country. Source: Our World in Data; World Bank.</p>
      </figure>

      <div class="read reveal">
        <div><h5>How to read it</h5><p>Dark green flowers are the economies that pulled off the strict version of decoupling. Light green ones slowed the growth of emissions. Pink ones did not.</p></div>
        <div><h5>What we see</h5><p>Only <b>37 of 185</b> (about one in five) grew while their total CO₂ fell. Another 83 slowed the growth of emissions without reversing it, and 63 saw emissions rise as fast as or faster than their economies.</p></div>
      </div>

      <figure class="figure reveal">
        <figcaption><b>Who gets to decouple?</b><span>Share of economies in each category, by income group</span></figcaption>
        @@F_INCOME_BARS@@
        <p class="src">Colors match the flowers above: dark green = absolute decoupling, light green = relative, pink = coupled growth. Source: Our World in Data; World Bank.</p>
      </figure>

      <div class="read reveal">
        <div><h5>How to read it</h5><p>Each bar is 100% of the economies in one income group, split by outcome. More dark green means more economies grew while cutting emissions.</p></div>
        <div><h5>What we see</h5><p>Success is concentrated at the top. About <b>47%</b> of high-income economies did it, against 11% of upper-middle-income ones and <b>none</b> of the low or lower-middle-income economies in our data.</p></div>
      </div>

      <div class="prose reveal">
        <p>Denmark, Moldova and Estonia posted some of the biggest drops, each cutting total emissions by roughly half while their economies kept growing. But the success is rarely steady. Even Poland, the most consistent long-term decoupler we could track, managed to grow while cutting emissions in just <b>18 of 28 years</b>. Growing without adding emissions is possible, but it has not happened everywhere, or every year.</p>
      </div>
    </section>

    @@DIV@@

    <!-- ---------- Finding 4 ---------- -->
    <section class="chapter" id="f4">
      <header class="chap-head reveal">@@B4@@<div><p class="eyebrow">Finding four</p><h3>Cleaner electricity is a big part of the story.</h3></div></header>

      <div class="prose reveal">
        <p>What did the successful economies do differently? We looked at their electricity. We measured the share of power that comes from low-carbon sources (renewables such as wind, solar and hydro, plus nuclear) between 2000 and 2023, for 177 economies.</p>
      </div>

      <figure class="figure reveal">
        <figcaption><b>The cleaner-power shift</b><span>Typical (median) change in the low-carbon share of electricity, 2000–2023, in percentage points</span></figcaption>
        @@F_ELEC@@
        <p class="src">Source: Our World in Data; World Bank. “Pts” = percentage points.</p>
      </figure>

      <div class="read reveal">
        <div><h5>How to read it</h5><p>Each bar shows how much the clean share of a typical economy’s electricity grew. For example, going from 30% clean to 44% clean is a gain of 14 points.</p></div>
        <div><h5>What we see</h5><p>Economies that grew while cutting emissions added about <b>14.5 points</b> of clean electricity, around <b>seven times</b> as much as those whose emissions merely grew more slowly (2.1 points).</p></div>
      </div>

      <div class="prose reveal">
        <p>We also tested this with a simple statistical model that accounts for how rich a country was to begin with and how clean its electricity already was. A notably bigger shift toward clean power (by a standard statistical yardstick) was linked to about <b>2.5 times the odds</b> of decoupling. Starting out wealthy mattered even more.</p>
      </div>

      <div class="callout soft reveal">
        <p class="callout-title">A note of caution</p>
        <p>This shows an association, not proof of cause and effect. Electricity is only one part of a country’s energy use, so it cannot explain everything on its own.</p>
      </div>
    </section>

    @@DIV@@

    <!-- ---------- Finding 5 ---------- -->
    <section class="chapter" id="f5">
      <header class="chap-head reveal">@@B5@@<div><p class="eyebrow">Finding five</p><h3>Trade can hide where the pollution really goes.</h3></div></header>

      <div class="prose reveal">
        <p>So far we counted emissions where they are released: the smokestacks inside a country’s borders. But rich countries also buy goods made elsewhere, and the carbon released making them is counted in <em>the exporter’s</em> books. When we count the emissions behind what each country actually <em>consumes</em>, the picture shifts.</p>
      </div>

      <figure class="figure reveal">
        <figcaption><b>Who imports and who exports emissions?</b><span>Net CO₂ embodied in trade by income group, 2023 (million tonnes)</span></figcaption>
        @@F_NETIMP@@
        <p class="src">119 economies with data. Positive = the group consumes more CO₂ than it releases (net importer); negative = it releases more than it consumes (net exporter). Source: Our World in Data; World Bank.</p>
      </figure>

      <div class="read reveal">
        <div><h5>How to read it</h5><p>Bars to the right mean a group’s consumption causes more emissions than it produces at home. Bars to the left mean the opposite.</p></div>
        <div><h5>What we see</h5><p>High-income economies together imported about <b>1.8 billion tonnes</b> of CO₂ on balance, while upper-middle-income economies were large net exporters.</p></div>
      </div>

      <div class="prose reveal">
        <p>This changes who counts as a success. Of 117 economies we could compare, <b>31</b> grew while cutting domestic emissions. Once emissions from consumption are used instead, only <b>25</b> do. Seven economies lose the label.</p>
      </div>

      <figure class="figure reveal">
        <figcaption><b>Cleaner at home, not necessarily cleaner overall</b><span>Seven economies that cut domestic emissions but not consumption emissions, 1995–2023</span></figcaption>
        @@F_DUMBBELL@@
        <p class="src">Source: Our World in Data; World Bank.</p>
      </figure>

      <div class="read reveal">
        <div><h5>How to read it</h5><p>Each row compares two numbers for one country: how emissions released at home changed (red) and how emissions from what it consumes changed (green).</p></div>
        <div><h5>What we see</h5><p>Belgium’s domestic emissions fell <b>33%</b> but its consumption-based emissions rose <b>55%</b>. The red dot says “cleaner”; the green dot says the shopping basket got dirtier.</p></div>
      </div>

      <div class="callout soft reveal">
        <p class="callout-title">What we can’t say</p>
        <p>Data on consumption-based emissions is thinner, especially for low-income economies, and we cannot tell whether dirty industries were deliberately moved abroad. We only know the two ways of counting can disagree.</p>
      </div>
    </section>

    @@DIV@@

    <!-- ---------- Finding 6 ---------- -->
    <section class="chapter" id="f6">
      <header class="chap-head reveal">@@B6@@<div><p class="eyebrow">Finding six</p><h3>There is no single path. We found three.</h3></div></header>

      <div class="prose reveal">
        <p>Finally, we stopped imposing our own categories and let the data sort 179 economies into groups, based on how their income, emissions and clean-power share changed from 2000 to 2023. Three distinct paths emerged.</p>
      </div>

      <div class="paths reveal">@@PATH_CARDS@@</div>

      <figure class="figure reveal">
        <figcaption><b>Three paths, 179 economies</b><span>Change in income per person vs. change in CO₂ per person, 2000–2023</span></figcaption>
        @@F_CLUSTERS@@
        <p class="src">Dots below the line moved toward lower emissions per person. Two points above the top edge (Lao PDR, +1,602%, and Cambodia, +840%) are drawn at the edge. Groups were also shaped by clean-power change, which is not shown on these axes. Source: Our World in Data; World Bank.</p>
      </figure>

      <div class="read reveal">
        <div><h5>How to read it</h5><p>Right means incomes grew more; up means emissions per person grew more. Colors show which of the three paths the data assigned each economy to.</p></div>
        <div><h5>What we see</h5><p>The two largest groups grew by about the same amount, roughly half. Yet one added only 7% to emissions per person while the other added 48%. <b>The same growth can lead to very different environmental outcomes.</b></p></div>
      </div>

      <div class="prose reveal">
        <p>These groups describe general patterns, not fixed destinies. Individual economies within each group can have very different experiences.</p>
      </div>
    </section>

    @@DIV@@

    <!-- ======================= TAKEAWAYS ======================= -->
    <section class="prose reveal" id="takeaways">
      <p class="eyebrow">Putting it together</p>
      <h2>So, can countries get richer without costing the Earth?</h2>
      <p>Our answer is a qualified <strong>yes</strong>. Economic growth and falling emissions are not incompatible. But the success stories are uneven, and measuring progress honestly takes care.</p>
    </section>

    <section class="takeaways reveal">
      <div class="tk">@@B1@@<p><b>It can be done, but it is rare.</b> Of 185 economies, 37 grew while emitting less CO₂ overall, mostly wealthy ones.</p></div>
      <div class="tk">@@B2@@<p><b>Efficiency is not enough.</b> An economy can become far more carbon-efficient and still emit more, if it grows fast enough.</p></div>
      <div class="tk">@@B3@@<p><b>How power is made matters.</b> Economies that decoupled added far more clean electricity than the rest.</p></div>
      <div class="tk">@@B4@@<p><b>Where you count changes the answer.</b> Seven apparent success stories disappear once the carbon in imported goods is included.</p></div>
      <div class="tk">@@B5@@<p><b>There are many paths.</b> Economies with similar growth ended up in very different places, depending on how their energy changed.</p></div>
    </section>

    @@DIV@@

    <!-- ======================= LIMITS ======================= -->
    <section class="prose reveal" id="limits">
      <p class="eyebrow">Read with care</p>
      <h2>What this can’t tell us</h2>
      <ul class="plain-list">
        <li><b>Patterns, not proof.</b> We found relationships between money and emissions, not evidence that one causes the other.</li>
        <li><b>Missing data.</b> Some measures are patchy, especially for lower-income economies, so different questions use different sets of countries.</li>
        <li><b>Income is not everything.</b> GDP says nothing about inequality, quality of life or who benefits from growth.</li>
        <li><b>Only carbon.</b> We looked at CO₂, not biodiversity loss, water pollution or land use.</li>
        <li><b>Today’s labels, yesterday’s data.</b> We used current World Bank income groups for the whole period, though some economies have moved between groups.</li>
        <li><b>Simple models.</b> Our statistical models leave a lot unexplained, and the groups we found depend on the choices we made.</li>
      </ul>
    </section>

    <!-- ======================= ABOUT ======================= -->
    <section class="about reveal" id="about">
      <div class="about-card">
        @@CORNER@@
        <p class="eyebrow">Behind the project</p>
        <h2>What surprised us</h2>
        <p>Two findings changed how we think. First, <b>becoming more carbon-efficient does not necessarily mean emitting less</b>: growth can outrun the gains. Second, <b>some economies that looked like climate success stories no longer did</b> once trade was counted. Different ways of measuring the same thing can lead to very different conclusions.</p>
        <p>This project was made by <b>Kathleen Purnama</b> (Economics) and <b>Tabish Navaid</b> (Computer Science) for CS 215, Introduction to Data Science. Kathleen led the economic framing, data cleaning and the questions on change over time, decoupling and trade. Tabish led the modeling and the questions on electricity and development paths.</p>
        <div class="cta left">
          <a class="btn solid" href="notebook.html">Read the technical walkthrough</a>
          <a class="btn outline" href="@@NB@@">Open the notebook on GitHub</a>
        </div>
      </div>
      <div class="sources">
        <h4>Data sources</h4>
        <ul>
          <li><a href="https://github.com/owid/co2-data">Our World in Data: CO₂ and greenhouse gas emissions</a></li>
          <li><a href="https://github.com/owid/energy-data">Our World in Data: global energy</a></li>
          <li><a href="https://data.worldbank.org/indicator/NY.GDP.MKTP.PP.KD">World Bank: GDP, PPP</a></li>
          <li><a href="https://data.worldbank.org/indicator/NY.GDP.PCAP.PP.KD">World Bank: GDP per capita, PPP</a></li>
          <li><a href="https://www.ipcc.ch/report/ar6/wg3/chapter/chapter-2/">IPCC: emissions trends and drivers</a></li>
        </ul>
      </div>
    </section>
  </article>
</main>

<footer class="footer">
  @@FOOT_FLOWERS@@
  @@EARTH@@
  <div class="foot-text">
    <p>© 2026 Kathleen Purnama · CS 215 Final Project</p>
    <p><a href="notebook.html">Technical walkthrough</a> · <a href="@@NB@@">Notebook</a> · <a href="@@REPO@@">GitHub repository</a></p>
  </div>
</footer>

<button class="to-top" id="to-top" aria-label="Back to top" type="button">↑</button>
<script src="assets/article.js"></script>
</body>
</html>
"""


def main():
    page = PAGE
    subs = {
        "@@SPRITE@@": art.SPRITE,
        "@@BRANCH@@": art.branch(),
        "@@PETALS@@": art.petals_layer(),
        "@@SCENE@@": art.hero_scene(),
        "@@EARTH@@": art.earth_layers(),
        "@@FOOT_FLOWERS@@": art.footer_flowers(),
        "@@NB@@": NB,
        "@@REPO@@": REPO,
        "@@F_SCATTER@@": fig_scatter, "@@F_WEALTHY@@": fig_wealthy, "@@F_CORR@@": fig_corr, "@@F_INTENSITY@@": fig_intensity,
        "@@F_PATHS@@": fig_paths, "@@F_WAFFLE@@": fig_waffle, "@@WF_LEGEND@@": waffle_legend, "@@F_INCOME_BARS@@": fig_income_bars,
        "@@F_ELEC@@": fig_elec, "@@F_NETIMP@@": fig_netimp, "@@F_DUMBBELL@@": fig_dumbbell, "@@F_CLUSTERS@@": fig_clusters,
        "@@PATH_CARDS@@": path_cards,
        "@@S1@@": art.seed_stage(1), "@@S2@@": art.seed_stage(2), "@@S3@@": art.seed_stage(3), "@@S4@@": art.seed_stage(4),
    }
    for i in range(1, 7):
        subs[f"@@B{i}@@"] = BADGE.format(n=i)
    for k, v in subs.items():
        page = page.replace(k, v)
    # decorative pieces that repeat
    while "@@DIV@@" in page:
        page = page.replace("@@DIV@@", art.divider(), 1)
    while "@@CORNER@@" in page:
        page = page.replace("@@CORNER@@", art.corner_flower(), 1)
    assert "@@" not in page, [p for p in page.split("@@")[1::2]][:5]
    (ROOT / "index.html").write_text(page)
    print(f"index.html written ({len(page) / 1024:.0f} KB)")


if __name__ == "__main__":
    main()
