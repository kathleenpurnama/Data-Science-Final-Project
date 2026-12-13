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

CATS = ["Absolute decoupling", "Relative decoupling", "Coupled growth", "Contraction or stagnation"]

# ---- sanity checks: the prose below quotes these numbers -------------------------------------------------
assert (D["q1_n"], D["q1_spearman"], D["q1_pearson"]) == (194, 0.86, 0.622)
assert D["q2_n"] == 186 and D["q2_corr"][0] == [1995, 0.767, 0.898] and D["q2_corr"][-1] == [2023, 0.616, 0.861]
for group, ends in {"Low income": (0.052, 0.064), "Lower middle income": (0.127, 0.146),
                    "Upper middle income": (0.207, 0.173), "High income": (0.256, 0.125)}.items():
    values = D["q2_intensity"][group]
    assert abs(values[0][1] - ends[0]) < 0.0006 and abs(values[-1][1] - ends[1]) < 0.0006, group
assert (D["q3_n"], D["q3_richer_and_lower"]) == (179, 55)
assert [D["q4_counts"][c] for c in CATS] == [37, 83, 63, 2]
assert [(D["q4_by_income"][g][CATS[0]], sum(D["q4_by_income"][g].values()))
        for g in ["High income", "Upper middle income", "Lower middle income", "Low income"]] == [(31, 66), (6, 56), (0, 44), (0, 19)]
assert D["q5_n"] == 177 and [(D["q5_summary"][c]["n"], D["q5_summary"][c]["change"]) for c in CATS[:3]] == [(46, 14.51), (77, 2.13), (54, 0.0)]
assert (D["q6_n"], D["q6_territorial"], D["q6_consumption"], len(D["q6_changed"])) == (117, 31, 25, 8)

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

fig_corr = C.lines(
    {"Ranking match": [(y, s) for y, p, s in D["q2_corr"]], "Straight-line match": [(y, p) for y, p, s in D["q2_corr"]]},
    ymin=0.5, ymax=1.0, yticks=[0.5, 0.6, 0.7, 0.8, 0.9, 1.0], xmin=1995, xmax=2023, xticks=[1995, 2000, 2005, 2010, 2015, 2020, 2023],
    colors={"Ranking match": "#5E7344", "Straight-line match": "#B24A62"}, ylabel="Strength of the link (1 = perfect)", fmt=lambda v: f"{v:.2f}", height=340,
)

LINE_COLORS = {"Low income": "#5E7344", "Lower middle income": "#A5B68D", "Upper middle income": "#F28BA0", "High income": "#B24A62"}
fig_intensity = C.lines(
    {k: [tuple(p) for p in v] for k, v in D["q2_intensity"].items()},
    ymin=0, ymax=0.30, yticks=[0, 0.05, 0.10, 0.15, 0.20, 0.25, 0.30], xmin=1995, xmax=2023, xticks=[1995, 2000, 2005, 2010, 2015, 2020, 2023],
    colors=LINE_COLORS, ylabel="kg of CO₂ per $ of economic output", fmt=lambda v: f"{v:.2f}", ytick_fmt=lambda v: f"{v:.2f}", height=380,
    end_dy={"Upper middle income": -9, "Lower middle income": 9},
)

fig_two_years = C.two_years(D["q3_points"])

WF = {
    "Absolute decoupling": ("#7E9262", "#5E7344", "#FFD8DF", "#FFFFFF"),
    "Relative decoupling": ("#C1CFA1", "#A5B68D", "#5E7344", "#FFFFFF"),
    "Coupled growth": ("#FFAAB8", "#E98BA0", "#B24A62", "#C1CFA1"),
    "Contraction or stagnation": ("#E9E3E5", "#CFC6C9", "#9A8E92", "#CFC6C9"),
}
fig_waffle = C.waffle([(n, c) for n, _, c in sorted(D["q4_waffle"], key=lambda r: CATS.index(r[2]))], WF)

BAR_COL = {"Absolute decoupling": "#5E7344", "Relative decoupling": "#C1CFA1", "Coupled growth": "#FFAAB8", "Contraction or stagnation": "#E5E0E2"}
fig_income_bars = C.stacked100(
    [(C.INCOME_LABEL[g], D["q4_by_income"][g]) for g in ["High income", "Upper middle income", "Lower middle income", "Low income"]],
    CATS, BAR_COL,
)

S = D["q5_summary"]
fig_strip = C.strip(
    D["q5_points"],
    [(key, label, f"{S[key]['n']} economies", color, S[key]["change"]) for key, label, color in [
        ("Absolute decoupling", "Grew and cut emissions", "#5E7344"),
        ("Relative decoupling", "Emissions rose slower", "#A5B68D"),
        ("Coupled growth", "Emissions rose as fast", "#F28BA0"),
    ]],
)
fig_electricity = C.electricity(D["q5_electricity"])

FLOW = {
    "kept": ("#7E9262", "#5E7344", "#FFD8DF", "#FFFFFF"),
    "lost": ("#FFAAB8", "#E98BA0", "#B24A62", "#C1CFA1"),
    "gained": ("#E3EBD3", "#7E9262", "#5E7344", "#FFAAB8"),
}
fig_flow = C.waffle(D["q6_flow"], FLOW, per_row=16, size=34, gap=9, label="31 economies counted at home, of which 7 drop out and 1 is added when trade is counted")
fig_dumbbell = C.dumbbell([tuple(r) for r in D["q6_changed"]], xmin=-60, xmax=300, xticks=[-50, 0, 50, 100, 150, 200, 250, 300])


def legend_item(colors, title, n, text):
    p, edge, stamen, heart = colors
    return (f'<li><svg viewBox="0 0 100 100" width="34" height="34" aria-hidden="true" style="--petal:{p};--petal-edge:{edge};--stamen:{stamen};--heart:{heart}"><use href="#blossom"/></svg>'
            f'<div><b>{title} <span>· {n}</span></b><p>{text}</p></div></li>')


waffle_legend = '<ul class="wf-legend">' + "".join([
    legend_item(WF[CATS[0]], "Absolute decoupling", 37, "The economy grew <em>and</em> total CO₂ went down."),
    legend_item(WF[CATS[1]], "Relative decoupling", 83, "The economy grew and CO₂ stayed the same or rose more slowly."),
    legend_item(WF[CATS[2]], "Coupled growth", 63, "CO₂ rose at least as fast as the economy."),
    legend_item(WF[CATS[3]], "Shrank or stood still", 2, "The economy did not grow."),
]) + "</ul>"

names = lambda kind: ", ".join(n for n, k in D["q6_flow"] if k == kind)
flow_legend = '<ul class="wf-legend">' + "".join([
    legend_item(FLOW["kept"], "Counted both ways", 24, "Still cut emissions when trade is included."),
    legend_item(FLOW["lost"], "Dropped out", 7, names("lost") + "."),
    legend_item(FLOW["gained"], "Added", 1, names("gained") + "."),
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
<title>Can Countries Get Richer Without Costing the Earth? | Tabish Navaid and Kathleen Purnama</title>
<meta name="description" content="Tabish Navaid and Kathleen Purnama look at whether countries can grow their economies and still cut their CO₂ emissions.">
<meta name="theme-color" content="#FFD8DF">
<meta property="og:title" content="Can Countries Get Richer Without Costing the Earth?">
<meta property="og:description" content="What data from 1995 to 2023 says about economic growth and carbon emissions.">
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
  <a class="brand" href="#top"><svg viewBox="0 0 100 100" aria-hidden="true"><use href="#blossom"/></svg>Navaid &amp; Purnama</a>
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
      <p class="kicker">A data story · 1995–2023</p>
      <h1>Can countries get richer <em>without costing the Earth?</em></h1>
      <p class="dek">We looked at almost 30 years of data to see whether getting richer has to mean emitting more carbon.</p>
      <p class="byline">By <b>Tabish Navaid</b> and <b>Kathleen Purnama</b> · CS 215, Introduction to Data Science</p>
      <div class="cta"><a class="btn solid" href="#story">Start reading</a><a class="btn outline" href="#findings">Jump to the findings</a></div>
    </div>
    @@SCENE@@
  </section>

  <section class="numbers" aria-label="Key numbers">
    <div class="num"><b>37</b><span>of 185 economies grew <em>while their total CO₂ went down</em> (1995–2023)</span></div>
    <div class="num"><b>55</b><span>of 179 economies got richer per person <em>while emitting less CO₂ per person</em> (2000–2023)</span></div>
    <div class="num"><b>7</b><span>economies stopped counting as a success <em>once trade was included</em>, and one was added</span></div>
  </section>

  <article class="story" id="story">

    <section class="prose lede reveal">
      <p class="dropcap">In 2000, China emitted about 2.9 tonnes of CO₂ per person. The United Kingdom emitted more than three times that amount. 23 years later, both economies had become richer per person, but their emissions had moved in opposite directions. Why does economic growth look so different in these two places?</p>
      <p>We were interested in this question because much of economic development has depended on fossil fuels like coal, oil and gas. Burning them releases carbon dioxide (CO₂), which traps heat in the atmosphere. For countries still trying to improve living standards, this creates a difficult question: <strong>does getting richer necessarily mean emitting more carbon?</strong></p>
      <p>Our short answer is that it does not have to, but it is still uncommon for an economy to grow while cutting its emissions. The rest of this page explains how we got there.</p>
    </section>

    @@DIV@@

    <!-- ======================= BACKGROUND ======================= -->
    <section class="prose reveal" id="background">
      <p class="eyebrow">Background</p>
      <h2>What we wanted to find out</h2>
      <p>We first wanted to understand the relationship between wealth and emissions, then see whether it has changed over time. From there, we moved from per-person averages to totals for whole economies, because reducing emissions per person is not the same as reducing emissions in total. Our six questions were:</p>
      <ul class="plain-list questions">
        <li>Do richer economies emit more CO₂ per person?</li>
        <li>Is the relationship between wealth and emissions changing over time?</li>
        <li>How have individual economies moved as they became richer?</li>
        <li>Can an economy grow while reducing total emissions?</li>
        <li>What role might cleaner electricity play?</li>
        <li>Does the story change when we count emissions from trade?</li>
      </ul>
      <p>We focused on CO₂ from fossil fuels and industry. It is important for climate change, but it is not a complete measure of environmental sustainability.</p>
      <h3>A few terms to know</h3>
    </section>

    <section class="glossary reveal">
      <div class="term">@@CORNER@@<h4>Income per person</h4><p>How much a country produces in a year divided by its population (GDP per capita). The values are adjusted for prices and inflation, so economies and years can be compared.</p></div>
      <div class="term">@@CORNER@@<h4>CO₂ per person</h4><p>The tonnes of CO₂ a country releases in a year divided by its population. This makes it fair to compare small and large countries.</p></div>
      <div class="term">@@CORNER@@<h4>Carbon intensity</h4><p>How much CO₂ is released for each dollar of economic output. A lower number means less carbon for the same amount of output.</p></div>
      <div class="term">@@CORNER@@<h4>Decoupling</h4><p>A separation between economic growth and environmental harm. <b>Absolute</b> decoupling is the strict version, where the economy grows <em>and</em> total CO₂ goes down.</p></div>
      <div class="term">@@CORNER@@<h4>Low-carbon electricity</h4><p>Electricity from renewables such as wind, solar and hydro, plus nuclear power.</p></div>
      <div class="term">@@CORNER@@<h4>Consumption-based emissions</h4><p>The CO₂ behind what a country <em>buys and uses</em>, even if the goods were made somewhere else.</p></div>
    </section>

    @@DIV@@

    <!-- ======================= PROCESS ======================= -->
    <section class="prose reveal" id="how">
      <p class="eyebrow">How we did it</p>
      <h2>From raw numbers to answers</h2>
      <p>You don’t need to know any statistics to follow what we did. Here is the process in four steps.</p>
    </section>

    <section class="steps reveal">
      <div class="step">@@S1@@<h4>1 · Gather</h4><p>We got economic data from the <b>World Bank</b> and emissions and electricity data from <b>Our World in Data</b>. All of it is public.</p></div>
      <div class="step">@@S2@@<h4>2 · Clean and match</h4><p>We removed entries like “World” and “High income” so nothing was counted twice, which left 217 economies. Then we lined up the sources by economy and year.</p></div>
      <div class="step">@@S3@@<h4>3 · Handle missing data</h4><p>Not every economy reports everything. Dropping every incomplete row would have lost many lower-income economies, so each question uses the ones that have what it needs.</p></div>
      <div class="step">@@S4@@<h4>4 · Compare and chart</h4><p>We compared emissions per person, per dollar and in total, between starting and ending years, and made charts to see the patterns.</p></div>
    </section>

    @@DIV@@

    <!-- ======================= FINDINGS ======================= -->
    <section class="prose reveal" id="findings">
      <p class="eyebrow">What we found</p>
      <h2>Six questions, six findings</h2>
    </section>

    <!-- ---------- Finding 1 ---------- -->
    <section class="chapter" id="f1">
      <header class="chap-head reveal">@@B1@@<div><p class="eyebrow">Do richer economies emit more?</p><h3>Richer economies usually emit more CO₂ per person.</h3></div></header>

      <div class="prose reveal">
        <p>We started with a picture of one year, 2023. Among 194 economies, the ones that rank higher in income also tend to rank higher in emissions per person. We measured this with a score called the Spearman correlation, where 1 would mean the two rankings match perfectly. It came out to <strong>0.86</strong>.</p>
      </div>

      <figure class="figure reveal">
        <figcaption><b>Wealth and emissions per person, 2023</b><span>Each dot is one of 194 economies</span></figcaption>
        @@F_SCATTER@@
        <p class="src">Source: Our World in Data; World Bank. Income groups are the current World Bank classifications. Hover over a dot to see the economy.</p>
      </figure>

      <div class="read reveal">
        <div><h5>How to read it</h5><p>Dots further to the right are richer economies and dots higher up emit more CO₂ per person. The income axis is squeezed at the high end (a log scale) so the lower incomes are easier to see.</p></div>
        <div><h5>What we see</h5><p>The dots go from the lower left to the upper right. They do not form a straight line (a score that tests for that was lower, 0.62), and the spread on the right side caught our attention. Some wealthy economies emit much less per person than others.</p></div>
      </div>
    </section>

    @@DIV@@

    <!-- ---------- Finding 2 ---------- -->
    <section class="chapter" id="f2">
      <header class="chap-head reveal">@@B2@@<div><p class="eyebrow">Is the relationship changing?</p><h3>The link between wealth and emissions has become weaker.</h3></div></header>

      <div class="prose reveal">
        <p>This gives us one year, but has the relationship always been this strong? To make a fair comparison over time, we kept the same 186 economies, the ones with data for all 29 years.</p>
      </div>

      <figure class="figure reveal">
        <figcaption><b>How tightly are income and emissions linked?</b><span>186 economies, 1995–2023</span></figcaption>
        @@F_CORR@@
        <p class="src">“Ranking match” is the Spearman correlation and “straight-line match” is the Pearson correlation. Source: Our World in Data; World Bank.</p>
      </figure>

      <div class="read reveal">
        <div><h5>How to read it</h5><p>A score of 1 is a perfect link and 0 is no link. If a line goes down, the link is getting weaker.</p></div>
        <div><h5>What we see</h5><p>The straight-line match went from <b>0.77 to 0.62</b> and the ranking match from 0.90 to 0.86. The lines go up and down in between, so it was not a steady decline, and the link is still positive.</p></div>
      </div>

      <div class="prose reveal">
        <p>A weaker link does not mean less carbon is being released. So we also looked at carbon intensity, using the middle (median) economy in each income group so that a few very carbon-heavy economies do not dominate the result.</p>
      </div>

      <figure class="figure reveal">
        <figcaption><b>Carbon per dollar roughly halved in high-income economies</b><span>Median carbon intensity by income group, 186 economies</span></figcaption>
        @@F_INTENSITY@@
        <p class="src">Hollow dots mark 1995, solid dots 2023. Source: Our World in Data; World Bank.</p>
      </figure>

      <div class="read reveal">
        <div><h5>How to read it</h5><p>A lower line is better. Each line shows how much CO₂ a typical economy in that group releases for every dollar it produces.</p></div>
        <div><h5>What we see</h5><p>The typical high-income economy went from 0.256 to 0.125 kg of CO₂ per dollar. It went up in the typical low-income and lower-middle-income economy, so the improvement was not evenly shared.</p></div>
      </div>

      <div class="callout reveal">
        <p class="callout-title">Something to be careful about</p>
        <p>An economy can use less carbon for each dollar it produces and still emit more overall, if it produces many more dollars. To see what is really happening, we looked at the actual values of individual economies next.</p>
      </div>
    </section>

    @@DIV@@

    <!-- ---------- Finding 3 ---------- -->
    <section class="chapter" id="f3">
      <header class="chap-head reveal">@@B3@@<div><p class="eyebrow">How have economies moved?</p><h3>Two economies can both get richer and move in opposite directions.</h3></div></header>

      <div class="prose reveal">
        <p>We went back to China and the United Kingdom and compared them with other economies. We start in 2000, when electricity data are more widely available, and use the same 179 economies in both years.</p>
      </div>

      <figure class="figure reveal">
        <figcaption><b>Where 179 economies were in 2000 and in 2023</b><span>Income per person, CO₂ per person and clean electricity, with China and the UK marked</span></figcaption>
        @@F_TWO_YEARS@@
        <p class="src">One economy above 35 tonnes is drawn at the top edge. Source: Our World in Data; World Bank. Hover over a dot to see the economy.</p>
      </figure>

      <div class="read reveal">
        <div><h5>How to read it</h5><p>Each dot is an economy. Right means richer per person and up means more CO₂ per person. Greener dots get more of their electricity from low-carbon sources and pinker dots get less. Both panels use the same scales.</p></div>
        <div><h5>What we see</h5><p>China moved <b>right and up</b>, with emissions per person going from 2.88 to 8.65 tonnes. The United Kingdom moved <b>right and down</b>, from 9.64 to 4.47 tonnes. Both also increased their share of low-carbon electricity, although by different amounts.</p></div>
      </div>

      <div class="prose reveal">
        <p>In total, <b>55 of these 179</b> economies became richer per person while emitting less CO₂ per person. That is encouraging, but a population can also grow. If emissions per person fall while the population grows, total emissions might still go up. This brings us to what we really wanted to know.</p>
      </div>
    </section>

    @@DIV@@

    <!-- ---------- Finding 4 ---------- -->
    <section class="chapter" id="f4">
      <header class="chap-head reveal">@@B4@@<div><p class="eyebrow">Can an economy grow and cut total emissions?</p><h3>Some economies did, but most did not.</h3></div></header>

      <div class="prose reveal">
        <p>For each of 185 economies, we compared total GDP and total CO₂ in 1995 and 2023, then put each one into a category.</p>
      </div>

      <figure class="figure reveal">
        <figcaption><b>185 economies, one flower each</b><span>Did growth come with falling emissions? 1995–2023</span></figcaption>
        @@F_WAFFLE@@
        @@WF_LEGEND@@
        <p class="src">Hover over a flower to see the economy. Source: Our World in Data; World Bank.</p>
      </figure>

      <div class="read reveal">
        <div><h5>How to read it</h5><p>The dark green flowers are the economies that managed absolute decoupling. The light green ones slowed down their emissions compared with their growth, and the pink ones did not.</p></div>
        <div><h5>What we see</h5><p>Only <b>37 of 185</b> (one in five) grew while their total CO₂ went down. Another 83 became more carbon-efficient without necessarily cutting their total, and 63 had emissions that rose at least as fast as their economies.</p></div>
      </div>

      <figure class="figure reveal">
        <figcaption><b>The outcomes are not evenly spread</b><span>Share of economies in each category, by current income group</span></figcaption>
        @@F_INCOME_BARS@@
        <p class="src">Colors match the flowers above: dark green = absolute decoupling, light green = relative, pink = coupled growth. Source: Our World in Data; World Bank.</p>
      </figure>

      <div class="read reveal">
        <div><h5>How to read it</h5><p>Each bar is 100% of the economies in one income group, split by outcome.</p></div>
        <div><h5>What we see</h5><p>Of 66 high-income economies, 31 did it (about <b>47%</b>). Six of 56 upper-middle-income economies did. <b>None</b> of the 44 lower-middle-income or 19 low-income economies met our definition.</p></div>
      </div>

      <div class="prose reveal">
        <p>This compares two years only. It does not mean that every successful economy cut its emissions every single year, or that lower-income economies cannot decouple.</p>
      </div>
    </section>

    @@DIV@@

    <!-- ---------- Finding 5 ---------- -->
    <section class="chapter" id="f5">
      <header class="chap-head reveal">@@B5@@<div><p class="eyebrow">What role might cleaner electricity play?</p><h3>It seems to be part of the story, but not all of it.</h3></div></header>

      <div class="prose reveal">
        <p>What might set the successful economies apart? Electricity is one thing we can compare. We looked at 177 economies that grew between 2000 and 2023 and checked how the low-carbon share of their electricity changed.</p>
      </div>

      <figure class="figure reveal">
        <figcaption><b>How much did clean electricity change?</b><span>177 growing economies, 2000–2023</span></figcaption>
        @@F_STRIP@@
        <p class="src">A change from 20% to 30% is +10 percentage points. Source: Our World in Data; World Bank.</p>
      </figure>

      <div class="read reveal">
        <div><h5>How to read it</h5><p>Each dot is an economy. Right of the dashed line means a larger low-carbon share than before and left means a smaller one. The dark bar marks the typical (median) economy in each group.</p></div>
        <div><h5>What we see</h5><p>The typical absolute decoupler added <b>14.5 points</b>, compared with 2.1 for relative decouplers and zero for coupled growth. The absolute decouplers also started higher (37% compared with 29% and 18%).</p></div>
      </div>

      <div class="callout soft reveal">
        <p class="callout-title">The groups overlap</p>
        <p>Some economies added clean electricity without cutting total emissions, and some absolute decouplers had their share go down. We cannot say cleaner electricity <em>caused</em> decoupling. Transport, heating, climate policy, wealth and industry may all matter.</p>
      </div>

      <div class="prose reveal">
        <p>The chart above only compares two years. To see what happened in between, we went back to China and the United Kingdom and split their electricity by source for every year.</p>
      </div>

      <figure class="figure reveal">
        <figcaption><b>Where the electricity came from</b><span>China and the United Kingdom, 2000–2023</span></figcaption>
        @@F_ELECTRICITY@@
        <p class="src">Source: Our World in Data energy dataset.</p>
      </figure>

      <div class="read reveal">
        <div><h5>How to read it</h5><p>Each color is one source and the full height is 100% of the electricity. Pinks are fossil fuels and greens are low-carbon. The dark line separates the two.</p></div>
        <div><h5>What we see</h5><p>In China, coal is the largest source in every year, going from 78% to 61%. In the UK, coal went from 32% to about 1%, while wind grew to 28%. Gas is still about a third of the UK’s electricity.</p></div>
      </div>

      <div class="prose reveal">
        <p>The UK’s low-carbon share actually dipped around 2008 as nuclear power fell, before climbing again. We would have missed this by only comparing 2000 and 2023. Also, both economies moved toward cleaner electricity, but China emitted more CO₂ per person by 2023 while the UK emitted less, so this is only one part of the explanation.</p>
      </div>
    </section>

    @@DIV@@

    <!-- ---------- Finding 6 ---------- -->
    <section class="chapter" id="f6">
      <header class="chap-head reveal">@@B6@@<div><p class="eyebrow">What about trade?</p><h3>Counting trade changes the answer for some economies.</h3></div></header>

      <div class="prose reveal">
        <p>Imagine a laptop that is made in one country and sold in another. The usual (territorial) count puts the factory’s emissions on the country that made it. The consumption-based count puts them on the country that buys it. For a fair comparison, we used the same 117 economies under both.</p>
      </div>

      <figure class="figure reveal">
        <figcaption><b>From 31 success stories to 25</b><span>Absolute decouplers out of the same 117 economies, 1995–2023</span></figcaption>
        @@F_FLOW@@
        @@FLOW_LEGEND@@
        <p class="src">Hover over a flower to see the economy. Source: Our World in Data; World Bank.</p>
      </figure>

      <div class="read reveal">
        <div><h5>How to read it</h5><p>Dark green flowers count as a success both ways. Pink ones only count if we look at emissions made at home. The pale flower only counts when trade is included.</p></div>
        <div><h5>What we see</h5><p><b>31</b> economies were absolute decouplers using emissions made at home, but only <b>25</b> using consumption-based emissions. Seven lost the label and one gained it.</p></div>
      </div>

      <figure class="figure reveal">
        <figcaption><b>The eight economies that changed</b><span>Change in total CO₂, 1995–2023, counted two ways</span></figcaption>
        @@F_DUMBBELL@@
        <p class="src">These were picked because their status changed, so they are not typical economies. Source: Our World in Data; World Bank.</p>
      </figure>

      <div class="read reveal">
        <div><h5>How to read it</h5><p>The red dot is the change in emissions made inside the country and the green dot is the change in emissions from what it consumes. Left of zero means emissions went down.</p></div>
        <div><h5>What we see</h5><p>Belgium’s emissions at home fell by about <b>33%</b>, but its consumption-based emissions rose by about <b>55%</b>. Malta has an even larger gap. South Africa went in the opposite direction.</p></div>
      </div>

      <div class="callout soft reveal">
        <p class="callout-title">What we can’t say</p>
        <p>We cannot tell from this whether countries moved polluting industries abroad on purpose. What we can say is that the way we count emissions matters for how we judge progress.</p>
      </div>
    </section>

    @@DIV@@

    <!-- ======================= TAKEAWAYS ======================= -->
    <section class="prose reveal" id="takeaways">
      <p class="eyebrow">Putting it together</p>
      <h2>So, can countries get richer without costing the Earth?</h2>
      <p>Our answer is a <strong>cautious yes</strong>. Some countries have grown while cutting their CO₂, but it is still uncommon and has mostly happened in high-income economies.</p>
    </section>

    <section class="takeaways reveal">
      <div class="tk">@@B1@@<p><b>It is possible, but uncommon.</b> Only about one in five economies grew while cutting total CO₂ between 1995 and 2023.</p></div>
      <div class="tk">@@B2@@<p><b>Less carbon per dollar is not the same as less carbon.</b> An economy can become less carbon-intensive and still emit more.</p></div>
      <div class="tk">@@B3@@<p><b>Total emissions are the strictest test.</b> Lower emissions per person do not guarantee that an economy emits less overall.</p></div>
      <div class="tk">@@B4@@<p><b>Cleaner electricity explains only part of it.</b> Successful economies tended to add more of it, but the groups overlap a lot.</p></div>
      <div class="tk">@@B5@@<p><b>How we count matters.</b> A reduction at home does not always mean a reduction in the emissions behind what people consume.</p></div>
    </section>

    @@DIV@@

    <!-- ======================= LIMITS ======================= -->
    <section class="prose reveal" id="limits">
      <p class="eyebrow">Read with care</p>
      <h2>Limitations and what we would explore next</h2>
      <ul class="plain-list">
        <li><b>Missing data are not even.</b> Our results apply to the economies we had data for, not necessarily to every economy in the world.</li>
        <li><b>Current income groups.</b> We used today’s World Bank groups, not the ones each economy had in 1995. Historical ones would help.</li>
        <li><b>Two points in time.</b> Comparing start and end years does not show whether progress was steady in between.</li>
        <li><b>Description, not cause.</b> We would like to add industry, climate policy and other energy use to see what else explains the differences.</li>
        <li><b>Only part of the picture.</b> GDP says nothing about how wealth is shared, and CO₂ is only one part of environmental sustainability.</li>
      </ul>
    </section>

    <!-- ======================= ABOUT ======================= -->
    <section class="about reveal" id="about">
      <div class="about-card">
        @@CORNER@@
        <p class="eyebrow">Behind the project</p>
        <h2>What surprised us</h2>
        <p>Firstly, improvements in carbon efficiency do not necessarily lead to lower total emissions. We had not considered how economic growth could outweigh them.</p>
        <p>Secondly, some economies that looked successful no longer met our definition once emissions from trade were counted. Different ways of measuring the same issue can lead to very different conclusions.</p>
        <p>This project was made by <b>Tabish Navaid</b> and <b>Kathleen Purnama</b> for CS 215, Introduction to Data Science. We worked on the research, analysis and interpretation together, and took the lead on different parts. Kathleen led more of the economic background and the data exploration and cleaning. Tabish led more of the computational work, the statistical and visualization techniques and the conclusion.</p>
        <p>Our presentation did not go quite as we had hoped, but the feedback made us rethink some of our choices. We went back to our data and simplified parts of the analysis.</p>
        <div class="cta left">
          <a class="btn solid" href="notebook.html">Read the technical walkthrough</a>
          <a class="btn outline" href="@@NB@@">Open the notebook on GitHub</a>
        </div>
      </div>
      <div class="sources">
        <h4>Data sources</h4>
        <ul>
          <li><a href="https://databank.worldbank.org/source/world-development-indicators">World Bank: World Development Indicators</a></li>
          <li><a href="https://github.com/owid/co2-data">Our World in Data: CO₂ data</a></li>
          <li><a href="https://github.com/owid/energy-data">Our World in Data: energy data</a></li>
        </ul>
      </div>
    </section>
  </article>
</main>

<footer class="footer">
  @@FOOT_FLOWERS@@
  @@EARTH@@
  <div class="foot-text">
    <p>© 2026 Tabish Navaid and Kathleen Purnama · CS 215 Final Project</p>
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
        "@@F_SCATTER@@": fig_scatter, "@@F_CORR@@": fig_corr, "@@F_INTENSITY@@": fig_intensity, "@@F_TWO_YEARS@@": fig_two_years,
        "@@F_WAFFLE@@": fig_waffle, "@@WF_LEGEND@@": waffle_legend, "@@F_INCOME_BARS@@": fig_income_bars, "@@F_STRIP@@": fig_strip,
        "@@F_ELECTRICITY@@": fig_electricity, "@@F_FLOW@@": fig_flow, "@@FLOW_LEGEND@@": flow_legend, "@@F_DUMBBELL@@": fig_dumbbell,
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
