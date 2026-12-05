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
    cluster_card(0, "Fast growth, fast-rising emissions", "Incomes more than tripled and emissions per person grew just as much.", "China, India, Bangladesh, Viet Nam", "#B24A62")
    + cluster_card(1, "Growth with cleaner power", "Incomes grew by about half while emissions per person barely changed, since electricity got much cleaner.", "Denmark, Germany, United Kingdom, Poland, Romania", "#6F8754")
    + cluster_card(2, "Growth, rising emissions, no cleaner power", "Income grew by about the same amount as the group above, but emissions went up and the clean share of electricity went down.", "Indonesia, Philippines, Brazil, Canada, Switzerland", "#F28BA0")
)


def legend_item(cat, n, text):
    p, edge, stamen, heart = WF[cat]
    return (f'<li><svg viewBox="0 0 100 100" width="34" height="34" aria-hidden="true" style="--petal:{p};--petal-edge:{edge};--stamen:{stamen};--heart:{heart}"><use href="#blossom"/></svg>'
            f'<div><b>{cat.replace("Contraction or stagnation", "Shrank or stood still")} <span>· {n}</span></b><p>{text}</p></div></li>')


waffle_legend = '<ul class="wf-legend">' + "".join([
    legend_item("Absolute decoupling", 37, "The economy grew <em>and</em> total CO₂ went down."),
    legend_item("Relative decoupling", 83, "The economy grew and emissions rose, but more slowly."),
    legend_item("Coupled growth", 63, "Emissions rose as fast as (or faster than) the economy."),
    legend_item("Contraction or stagnation", 2, "The economy shrank or stayed flat."),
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
<meta name="description" content="A look at whether countries can grow their economies and still cut their CO₂ emissions, and what the countries that managed it have in common.">
<meta name="theme-color" content="#FFD8DF">
<meta property="og:title" content="Can Countries Get Richer Without Costing the Earth?">
<meta property="og:description" content="About 30 years of data from almost 200 economies on economic growth and carbon emissions.">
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
      <p class="dek">In this project, we looked at about 30 years of data from almost 200 economies to see whether an economy has to emit more carbon in order to grow.</p>
      <p class="byline">By <b>Kathleen Purnama</b> <span>with Tabish Navaid</span> · CS 215, Introduction to Data Science</p>
      <div class="cta"><a class="btn solid" href="#story">Start reading</a><a class="btn outline" href="#findings">Jump to the findings</a></div>
    </div>
    @@SCENE@@
  </section>

  <section class="numbers" aria-label="Key numbers">
    <div class="num"><b>37</b><span>of 185 economies grew <em>while their total CO₂ went down</em> (1995–2023)</span></div>
    <div class="num"><b>47%</b><span>of high-income economies did this, but <em>none of the low-income economies did.</em></span></div>
    <div class="num"><b>7</b><span>economies stopped counting as a success once the CO₂ <em>in the goods they buy</em> was included</span></div>
  </section>

  <article class="story" id="story">

    <section class="prose lede reveal">
      <p class="dropcap">For a long time, getting richer has gone together with burning more fuel. Factories, power plants, trucks and heating all run on energy, and for most of history that energy came from coal, oil and gas. When these are burned, they release carbon dioxide (CO₂), a gas that traps heat in the atmosphere.</p>
      <p>This leads to a question for any country that wants a higher standard of living: <strong>does growing the economy always mean harming the environment?</strong></p>
      <p>To find out, we used public data. From what we found, the answer is <em>not always</em>, since some economies have grown while their emissions went down. However, these economies are the exception and most of them are wealthy, so the full answer is more complicated than it first looks.</p>
    </section>

    @@DIV@@

    <!-- ======================= BACKGROUND ======================= -->
    <section class="prose reveal" id="background">
      <p class="eyebrow">Background</p>
      <h2>Why we asked this question</h2>
      <p>Economic development has improved living standards around the world, but in the past it has also meant more energy use and more emissions. As more countries continue to develop, it matters whether the two have to go together.</p>
      <p>We did not want to assume that growth is good or bad for the environment, so we compared rich and poor countries, followed them across the years, and looked closely at the ones that did not follow the usual pattern.</p>
      <h3>A few terms to know</h3>
    </section>

    <section class="glossary reveal">
      <div class="term">@@CORNER@@<h4>Income per person</h4><p>How much a country produces in a year divided by its population (GDP per capita). We use it to show how wealthy a country is. The values are adjusted for prices so that a dollar is worth about the same in every country and every year.</p></div>
      <div class="term">@@CORNER@@<h4>CO₂ per person</h4><p>The tonnes of CO₂ a country releases in a year divided by its population. This makes it fair to compare small and large countries.</p></div>
      <div class="term">@@CORNER@@<h4>Carbon intensity</h4><p>How much CO₂ is released for each dollar of economic output. A lower number means the economy emits less for the same amount of output.</p></div>
      <div class="term">@@CORNER@@<h4>Decoupling</h4><p>When an economy grows without emissions growing along with it. <b>Absolute</b> decoupling is the strict version, where the economy grows <em>and</em> total CO₂ goes down.</p></div>
      <div class="term">@@CORNER@@<h4>Consumption-based emissions</h4><p>The CO₂ behind everything a country <em>buys and uses</em>, even if the goods were made in another country. The usual measure only counts what is released inside the country’s borders.</p></div>
    </section>

    @@DIV@@

    <!-- ======================= PROCESS ======================= -->
    <section class="prose reveal" id="how">
      <p class="eyebrow">How we did it</p>
      <h2>From raw numbers to answers</h2>
      <p>You don’t need to know any statistics to follow what we did. Here is the process in four steps.</p>
    </section>

    <section class="steps reveal">
      <div class="step">@@S1@@<h4>1 · Gather</h4><p>We collected free public data on emissions and energy from <b>Our World in Data</b> and on national income from the <b>World Bank</b>.</p></div>
      <div class="step">@@S2@@<h4>2 · Clean and match</h4><p>Each source names countries differently and covers different years, so we lined them up. We also removed regional totals such as “World” and “Europe” so that only real economies were left.</p></div>
      <div class="step">@@S3@@<h4>3 · Make comparisons fair</h4><p>Raw totals can’t be compared directly, so we turned them into emissions <em>per person</em>, emissions <em>per dollar</em>, and <em>change over time</em> since 1995.</p></div>
      <div class="step">@@S4@@<h4>4 · Look for patterns</h4><p>We made charts, measured how closely things move together, and grouped countries with similar paths. Then we looked at what the patterns mean.</p></div>
    </section>

    <section class="prose reveal">
      <p>Not every country reports every number, especially lower-income ones. Because of this, each question below only uses the economies that have the data it needs, which is between about 120 and 195 of them. We say how many each time.</p>
    </section>

    @@DIV@@

    <!-- ======================= FINDINGS ======================= -->
    <section class="prose reveal" id="findings">
      <p class="eyebrow">What we found</p>
      <h2>Six main findings</h2>
    </section>

    <!-- ---------- Finding 1 ---------- -->
    <section class="chapter" id="f1">
      <header class="chap-head reveal">@@B1@@<div><p class="eyebrow">Finding one</p><h3>Richer countries emit more per person, but wealth is not the whole story.</h3></div></header>

      <div class="prose reveal">
        <p>We started with a snapshot of 2023. Among 194 economies, the higher a country’s income per person, the more CO₂ each resident tends to emit. The score for how closely the two line up was <strong>0.86 out of 1</strong>, which is a strong link.</p>
      </div>

      <figure class="figure reveal">
        <figcaption><b>Each dot is a country in 2023</b><span>Income per person vs. CO₂ per person</span></figcaption>
        @@F_SCATTER@@
        <p class="src">Source: Our World in Data; World Bank. Analysis by Kathleen Purnama and Tabish Navaid. Hover over a dot to see the country.</p>
      </figure>

      <div class="read reveal">
        <div><h5>How to read it</h5><p>Dots further to the right are richer countries and dots higher up emit more CO₂ per person. The colors are the World Bank’s income groups.</p></div>
        <div><h5>What we see</h5><p>The dots go from the lower left to the upper right, which means richer countries usually emit more. However, on the right side the dots <b>spread out</b>, so countries with similar incomes can have very different footprints.</p></div>
      </div>

      <div class="prose reveal">
        <p>If we look at the wealthiest quarter of countries, the gap is large. Qatar emits about 33 tonnes of CO₂ per person each year while Macao emits about 1.3. In our model, income alone explained less than half of the differences between countries, so something else is going on. How a country makes its electricity and what it imports are two things we look at next.</p>
      </div>

      <figure class="figure reveal">
        <figcaption><b>Similar wealth, very different emissions</b><span>The five highest and five lowest emitters among the richest quarter of economies, 2023</span></figcaption>
        @@F_WEALTHY@@
        <p class="src">t = tonnes of CO₂ per person. Source: Our World in Data; World Bank.</p>
      </figure>

      <div class="read reveal">
        <div><h5>How to read it</h5><p>Each bar is one economy. The long red bars are high emitters and the short green bars are low emitters. All ten are among the wealthiest.</p></div>
        <div><h5>What we see</h5><p>Some of the wealthiest economies emit about 3.5 tonnes per person (Sweden, Portugal, Switzerland) while others emit seven to nine times as much (Bahrain, Qatar). This shows that being wealthy does not decide how much a country emits.</p></div>
      </div>
    </section>

    @@DIV@@

    <!-- ---------- Finding 2 ---------- -->
    <section class="chapter" id="f2">
      <header class="chap-head reveal">@@B2@@<div><p class="eyebrow">Finding two</p><h3>The link between wealth and emissions is getting weaker.</h3></div></header>

      <div class="prose reveal">
        <p>A single year can hide a lot, so we followed 186 economies year by year from 1995 to 2023. If getting richer has become less tied to emitting more, the link between the two should get weaker over time.</p>
      </div>

      <figure class="figure reveal">
        <figcaption><b>How tightly are income and emissions linked?</b><span>186 economies, 1995–2023</span></figcaption>
        @@F_CORR@@
        <p class="src">“Ranking match”: do richer countries tend to rank higher in emissions per person? “Number match”: how closely do the actual values line up? Source: Our World in Data; World Bank.</p>
      </figure>

      <div class="read reveal">
        <div><h5>How to read it</h5><p>A score of 1 means income perfectly predicts emissions and 0 means there is no relationship. If a line goes down, the link is getting weaker.</p></div>
        <div><h5>What we see</h5><p>Both lines go down. The number match went from <b>0.77 to 0.62</b> and the ranking match went from 0.90 to 0.86. Wealthier countries still emit more on average, but income explains less than it did before.</p></div>
      </div>

      <div class="prose reveal">
        <p>One reason could be carbon efficiency, which is how much CO₂ an economy releases for each dollar it produces. The improvement, however, is not the same for everyone.</p>
      </div>

      <figure class="figure reveal">
        <figcaption><b>Carbon per dollar has about halved in rich economies</b><span>Median carbon intensity by income group</span></figcaption>
        @@F_INTENSITY@@
        <p class="src">Hollow dots mark 1995, solid dots 2023. Income groups are today’s World Bank classifications. Source: Our World in Data; World Bank.</p>
      </figure>

      <div class="read reveal">
        <div><h5>How to read it</h5><p>A lower line is cleaner. Each line shows how much CO₂ a typical economy in that group releases for every dollar it produces.</p></div>
        <div><h5>What we see</h5><p>High-income economies cut their carbon intensity by about half (0.26 to 0.13). In contrast, low and lower-middle-income economies went the other way and their carbon intensity went up slightly.</p></div>
      </div>

      <div class="callout reveal">
        <p class="callout-title">Efficient does not mean low emissions</p>
        <p>Becoming more efficient does not guarantee that emissions go down. China cut its carbon intensity by <b>61%</b>, but its CO₂ per person still went up by <b>214%</b> because its economy grew so fast. In contrast, Sweden and the United Kingdom got richer <i>and</i> cut their emissions per person.</p>
      </div>

      <figure class="figure reveal">
        <figcaption><b>Six countries over time</b><span>Income per person and CO₂ per person, 1995 to 2023</span></figcaption>
        @@F_PATHS@@
        <p class="src">Each line starts at a hollow dot (1995) and ends at a solid dot (2023). Source: Our World in Data; World Bank.</p>
      </figure>

      <div class="read reveal">
        <div><h5>How to read it</h5><p>Moving right means the country is getting richer. Moving up means each person emits more and moving down means each person emits less.</p></div>
        <div><h5>What we see</h5><p>The United States, United Kingdom and Sweden all moved <b>right and down</b>, meaning they got richer and emitted less per person. China and India moved <b>right and up</b>, and both started from much lower levels. So different countries went in different directions.</p></div>
      </div>
    </section>

    @@DIV@@

    <!-- ---------- Finding 3 ---------- -->
    <section class="chapter" id="f3">
      <header class="chap-head reveal">@@B3@@<div><p class="eyebrow">Finding three</p><h3>Some economies grew while cutting emissions, but most did not.</h3></div></header>

      <div class="prose reveal">
        <p>Now, for the main question. For each of 185 economies, we compared how much its economy grew between 1995 and 2023 with how its <em>total</em> CO₂ emissions changed, then put each one into a category.</p>
      </div>

      <figure class="figure reveal">
        <figcaption><b>185 economies, one flower each</b><span>Did growth come with falling emissions? 1995–2023</span></figcaption>
        @@F_WAFFLE@@
        @@WF_LEGEND@@
        <p class="src">Hover over a flower to see the country. Source: Our World in Data; World Bank.</p>
      </figure>

      <div class="read reveal">
        <div><h5>How to read it</h5><p>The dark green flowers are the economies that managed the strict version of decoupling. The light green ones slowed down the growth of their emissions, and the pink ones did not.</p></div>
        <div><h5>What we see</h5><p>Only <b>37 of 185</b> (about one in five) grew while their total CO₂ went down. Another 83 slowed down the growth of emissions without reversing it, and 63 had emissions that rose as fast as or faster than their economies.</p></div>
      </div>

      <figure class="figure reveal">
        <figcaption><b>Which economies decoupled?</b><span>Share of economies in each category, by income group</span></figcaption>
        @@F_INCOME_BARS@@
        <p class="src">Colors match the flowers above: dark green = absolute decoupling, light green = relative, pink = coupled growth. Source: Our World in Data; World Bank.</p>
      </figure>

      <div class="read reveal">
        <div><h5>How to read it</h5><p>Each bar is 100% of the economies in one income group, split by outcome. The more dark green there is, the more economies grew while cutting emissions.</p></div>
        <div><h5>What we see</h5><p>Most of the success is at the top. About <b>47%</b> of high-income economies did it, compared to 11% of upper-middle-income ones and <b>none</b> of the low or lower-middle-income economies in our data.</p></div>
      </div>

      <div class="prose reveal">
        <p>Denmark, Moldova and Estonia had some of the biggest drops, where each cut its total emissions by about half while its economy kept growing. But this was not steady. Even Poland, the most consistent long-term decoupler we could track, grew while cutting emissions in only <b>18 of 28 years</b>. So growing without adding emissions is possible, but it has not happened in every country or in every year.</p>
      </div>
    </section>

    @@DIV@@

    <!-- ---------- Finding 4 ---------- -->
    <section class="chapter" id="f4">
      <header class="chap-head reveal">@@B4@@<div><p class="eyebrow">Finding four</p><h3>Cleaner electricity played a big role.</h3></div></header>

      <div class="prose reveal">
        <p>To see what the successful economies did differently, we looked at electricity. For 177 economies, we measured how much of their power comes from low-carbon sources (renewables such as wind, solar and hydro, plus nuclear) and how that changed from 2000 to 2023.</p>
      </div>

      <figure class="figure reveal">
        <figcaption><b>Change in clean electricity</b><span>Typical (median) change in the low-carbon share of electricity, 2000–2023, in percentage points</span></figcaption>
        @@F_ELEC@@
        <p class="src">Source: Our World in Data; World Bank. “Pts” = percentage points.</p>
      </figure>

      <div class="read reveal">
        <div><h5>How to read it</h5><p>Each bar shows how much the clean share of electricity grew for a typical economy. For example, going from 30% clean to 44% clean is a gain of 14 points.</p></div>
        <div><h5>What we see</h5><p>Economies that grew while cutting emissions added about <b>14.5 points</b> of clean electricity, which is around <b>seven times</b> as much as the economies whose emissions only grew more slowly (2.1 points).</p></div>
      </div>

      <div class="prose reveal">
        <p>We also tested this with a simple statistical model that takes into account how rich a country was at the start and how clean its electricity already was. A bigger shift toward clean power (measured in standard deviations) was linked to about <b>2.5 times the odds</b> of decoupling. Starting out wealthy mattered even more.</p>
      </div>

      <div class="callout soft reveal">
        <p class="callout-title">Keep in mind</p>
        <p>This only shows an association and does not prove cause and effect. Electricity is also just one part of a country’s energy use, so it cannot explain everything by itself.</p>
      </div>
    </section>

    @@DIV@@

    <!-- ---------- Finding 5 ---------- -->
    <section class="chapter" id="f5">
      <header class="chap-head reveal">@@B5@@<div><p class="eyebrow">Finding five</p><h3>Trade can hide where the emissions really come from.</h3></div></header>

      <div class="prose reveal">
        <p>So far, we counted emissions where they are released, which is inside a country’s borders. However, rich countries also buy goods that are made elsewhere, and the CO₂ from making them is counted for <em>the country that exports them</em>. When we count the emissions behind what each country actually <em>consumes</em> instead, the picture changes.</p>
      </div>

      <figure class="figure reveal">
        <figcaption><b>Who imports and who exports emissions?</b><span>Net CO₂ embodied in trade by income group, 2023 (million tonnes)</span></figcaption>
        @@F_NETIMP@@
        <p class="src">119 economies with data. Positive = the group consumes more CO₂ than it releases (net importer); negative = it releases more than it consumes (net exporter). Source: Our World in Data; World Bank.</p>
      </figure>

      <div class="read reveal">
        <div><h5>How to read it</h5><p>Bars to the right mean a group’s consumption causes more emissions than it produces at home. Bars to the left mean the opposite.</p></div>
        <div><h5>What we see</h5><p>Together, high-income economies imported about <b>1.8 billion tonnes</b> of CO₂ on balance, while upper-middle-income economies were large net exporters.</p></div>
      </div>

      <div class="prose reveal">
        <p>This changes which economies count as a success. Out of 117 economies we could compare, <b>31</b> grew while cutting their domestic emissions. When we use emissions from consumption instead, only <b>25</b> do, which means seven economies lose the label.</p>
      </div>

      <figure class="figure reveal">
        <figcaption><b>Cleaner at home, but not overall</b><span>Seven economies that cut domestic emissions but not consumption emissions, 1995–2023</span></figcaption>
        @@F_DUMBBELL@@
        <p class="src">Source: Our World in Data; World Bank.</p>
      </figure>

      <div class="read reveal">
        <div><h5>How to read it</h5><p>Each row compares two numbers for one country: how its emissions released at home changed (red) and how the emissions from what it consumes changed (green).</p></div>
        <div><h5>What we see</h5><p>Belgium’s domestic emissions went down by <b>33%</b> but its consumption-based emissions went up by <b>55%</b>. The red dot makes it look cleaner, but the green dot shows that the goods it consumes caused more emissions.</p></div>
      </div>

      <div class="callout soft reveal">
        <p class="callout-title">What we can’t say</p>
        <p>Data on consumption-based emissions is more limited, especially for low-income economies, and we cannot tell whether dirty industries were moved abroad on purpose. All we know is that the two ways of counting can give different answers.</p>
      </div>
    </section>

    @@DIV@@

    <!-- ---------- Finding 6 ---------- -->
    <section class="chapter" id="f6">
      <header class="chap-head reveal">@@B6@@<div><p class="eyebrow">Finding six</p><h3>There is not just one path. We found three.</h3></div></header>

      <div class="prose reveal">
        <p>For the last question, we stopped using our own categories and let the data group 179 economies based on how their income, emissions and clean-power share changed from 2000 to 2023. This gave us three paths.</p>
      </div>

      <div class="paths reveal">@@PATH_CARDS@@</div>

      <figure class="figure reveal">
        <figcaption><b>Three paths, 179 economies</b><span>Change in income per person vs. change in CO₂ per person, 2000–2023</span></figcaption>
        @@F_CLUSTERS@@
        <p class="src">Dots below the line moved toward lower emissions per person. Two points above the top edge (Lao PDR, +1,602%, and Cambodia, +840%) are drawn at the edge. Groups were also shaped by clean-power change, which is not shown on these axes. Source: Our World in Data; World Bank.</p>
      </figure>

      <div class="read reveal">
        <div><h5>How to read it</h5><p>Right means incomes grew more and up means emissions per person grew more. The colors show which of the three paths each economy was placed in.</p></div>
        <div><h5>What we see</h5><p>The two largest groups grew by about the same amount, roughly half. However, one added only 7% to its emissions per person while the other added 48%. <b>So the same amount of growth can lead to very different results for the environment.</b></p></div>
      </div>

      <div class="prose reveal">
        <p>These groups show general patterns, so individual economies in each group can still have very different experiences.</p>
      </div>
    </section>

    @@DIV@@

    <!-- ======================= TAKEAWAYS ======================= -->
    <section class="prose reveal" id="takeaways">
      <p class="eyebrow">Putting it together</p>
      <h2>So, can countries get richer without costing the Earth?</h2>
      <p>Our answer is <strong>yes, but with conditions</strong>. Economic growth and falling emissions can go together, but only some economies have done it, and how we measure it changes the result.</p>
    </section>

    <section class="takeaways reveal">
      <div class="tk">@@B1@@<p><b>It can be done, but it is rare.</b> Out of 185 economies, 37 grew while emitting less CO₂ overall, and most of them were wealthy.</p></div>
      <div class="tk">@@B2@@<p><b>Efficiency is not enough.</b> An economy can become much more carbon-efficient and still emit more if it grows fast enough.</p></div>
      <div class="tk">@@B3@@<p><b>How power is made matters.</b> Economies that decoupled added a lot more clean electricity than the rest.</p></div>
      <div class="tk">@@B4@@<p><b>Where you count changes the answer.</b> Seven economies stop looking like success stories once the carbon in imported goods is included.</p></div>
      <div class="tk">@@B5@@<p><b>There are many paths.</b> Economies with similar growth ended up in different places depending on how their energy changed.</p></div>
    </section>

    @@DIV@@

    <!-- ======================= LIMITS ======================= -->
    <section class="prose reveal" id="limits">
      <p class="eyebrow">Read with care</p>
      <h2>What this can’t tell us</h2>
      <ul class="plain-list">
        <li><b>Patterns, not proof.</b> We found relationships between money and emissions, but we cannot say that one causes the other.</li>
        <li><b>Missing data.</b> Some measures are incomplete, especially for lower-income economies, so different questions use different sets of countries.</li>
        <li><b>Income is not everything.</b> GDP does not tell us about inequality, quality of life, or who benefits from growth.</li>
        <li><b>Only carbon.</b> We looked at CO₂ only and not at other things like biodiversity loss, water pollution, or land use.</li>
        <li><b>Current labels on past data.</b> We used today’s World Bank income groups for the whole period, even though some economies have moved between groups.</li>
        <li><b>Simple models.</b> Our models leave a lot unexplained, and the groups we found depend on the choices we made.</li>
      </ul>
    </section>

    <!-- ======================= ABOUT ======================= -->
    <section class="about reveal" id="about">
      <div class="about-card">
        @@CORNER@@
        <p class="eyebrow">Behind the project</p>
        <h2>What surprised us</h2>
        <p>Two findings surprised us the most. Firstly, <b>becoming more carbon-efficient does not always mean emitting less</b>, since growth can be faster than the efficiency gains. Secondly, <b>some economies that looked like climate success stories no longer did</b> once trade was included. This shows that measuring the same thing in different ways can lead to different conclusions.</p>
        <p>This project was made by <b>Kathleen Purnama</b> (Economics) and <b>Tabish Navaid</b> (Computer Science) for CS 215, Introduction to Data Science. Kathleen led the economic framing, data cleaning, and the questions on change over time, decoupling, and trade. Tabish led the modeling and the questions on electricity and development paths.</p>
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
