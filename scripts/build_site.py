#!/usr/bin/env python3
"""Build the technical walkthrough page (notebook.html + assets/img) from the project notebook.

Usage (from the repository root):
    python3 scripts/build_site.py

Requires: markdown-it-py, pygments, beautifulsoup4, pillow
"""
import base64
import html
import json
import re
import shutil
from pathlib import Path

from bs4 import BeautifulSoup
from markdown_it import MarkdownIt
from PIL import Image
from pygments import highlight
from pygments.formatters import HtmlFormatter
from pygments.lexers import PythonLexer

ROOT = Path(__file__).resolve().parent.parent
NOTEBOOK = ROOT / "Economic_Growth_and_Environmental_Sustainability.ipynb"
IMG_DIR = ROOT / "assets" / "img"
REPO_URL = "https://github.com/kathleenpurnama/Data-Science-Final-Project"
NB_URL = f"{REPO_URL}/blob/main/{NOTEBOOK.name}"

md = MarkdownIt("commonmark", {"html": False}).enable("table")
formatter = HtmlFormatter(nowrap=True, classprefix="t-")
ANSI = re.compile(r"\x1b\[[0-9;]*[A-Za-z]")


def slugify(text, used):
    base = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")[:60] or "section"
    slug, n = base, 2
    while slug in used:
        slug, n = f"{base}-{n}", n + 1
    used.add(slug)
    return slug


def join(x):
    return "".join(x) if isinstance(x, list) else x


# --------------------------------------------------------------------------- outputs
def render_table(raw):
    soup = BeautifulSoup(raw, "html.parser")
    table = soup.find("table")
    if table is None:
        return None
    for tag in table.find_all(["style", "script"]):
        tag.decompose()
    for tag in table.find_all(True):
        for attr in ("style", "id", "onclick", "class"):
            tag.attrs.pop(attr, None)
    table.attrs = {}
    return f'<div class="table-wrap">{table}</div>'


def render_outputs(cell, idx, alt):
    out = []
    n_img = 0
    for o in cell.get("outputs", []):
        kind = o["output_type"]
        if kind == "stream":
            text = ANSI.sub("", join(o["text"])).rstrip()
            if text:
                out.append(f'<pre class="out">{html.escape(text)}</pre>')
        elif kind in ("display_data", "execute_result"):
            data = o["data"]
            if "image/png" in data:
                n_img += 1
                name = f"fig-{idx:03d}-{n_img}.png"
                png = base64.b64decode(join(data["image/png"]))
                (IMG_DIR / name).write_bytes(png)
                with Image.open(IMG_DIR / name) as im:
                    w, h = im.size
                out.append(
                    f'<figure class="figure"><img src="assets/img/{name}" width="{w}" height="{h}" '
                    f'loading="lazy" alt="{html.escape(alt)}"></figure>'
                )
            elif "text/html" in data and (tbl := render_table(join(data["text/html"]))):
                out.append(tbl)
            elif "text/plain" in data:
                text = ANSI.sub("", join(data["text/plain"])).rstrip()
                if text and not text.startswith("<IPython.core.display.Javascript"):
                    out.append(f'<pre class="out">{html.escape(text)}</pre>')
    return "".join(out)


def first_comment(src):
    for line in src.splitlines():
        line = line.strip()
        if line.startswith("#"):
            return line.lstrip("# ").strip()
        if line:
            break
    return ""


def render_code(cell, idx):
    src = join(cell["source"]).rstrip()
    note = first_comment(src)
    label = f"Code · {note}" if note else "Code"
    if len(label) > 140:
        label = label[:137].rstrip() + "…"
    code_html = highlight(src, PythonLexer(), formatter)
    body = (
        f'<details class="code"><summary>{html.escape(label)}</summary>'
        f'<pre class="src"><code>{code_html}</code></pre></details>'
    )
    return body + render_outputs(cell, idx, note or "Notebook figure")


# --------------------------------------------------------------------------- markdown
CALLOUT = re.compile(r"^#{3,4}\s+(.*(Conclusion|Observations).*)$", re.M)


def render_markdown(text, headings, used):
    """Render a markdown cell, registering h2/h3 headings for the table of contents."""
    # Colab accepts "###Heading"; standard Markdown needs a space after the #'s.
    text = re.sub(r"^(#{1,6})(?=[^#\s])", r"\1 ", text, flags=re.M)
    tokens = md.parse(text)
    for i, tok in enumerate(tokens):
        if tok.type == "heading_open" and tok.tag in ("h2", "h3"):
            title = tokens[i + 1].content
            slug = slugify(title, used)
            tok.attrSet("id", slug)
            headings.append((tok.tag, title, slug))
        elif tok.type == "heading_open" and tok.tag == "h4":
            tokens[i].attrSet("id", slugify(tokens[i + 1].content, used))
    rendered = md.renderer.render(tokens, md.options, {})
    cls = "md callout" if CALLOUT.search(text) else "md"
    return f'<div class="{cls}">{rendered}</div>'


# --------------------------------------------------------------------------- build
def main():
    nb = json.loads(NOTEBOOK.read_text())
    if IMG_DIR.exists():
        shutil.rmtree(IMG_DIR)
    IMG_DIR.mkdir(parents=True)

    cells = nb["cells"]
    used, toc, sections = set(), [], []
    current = None

    # Cell 0 holds the title block, the introduction and the start of the first section.
    first = join(cells[0]["source"])
    intro_md, first_section = re.split(r"(?m)^(?=## )", first, maxsplit=1)
    intro_md = intro_md[intro_md.index("### A note on our presentation"):]

    def add(source):
        """Add a markdown cell, starting a new section at every level-2 heading."""
        nonlocal current
        for part in re.split(r"(?m)^(?=## )", source):
            if not part.strip():
                continue
            m = re.match(r"## +(.*)", part)
            if m:
                title = m.group(1).strip()
                q = re.match(r"(Q\d):\s*(.*)", title)
                num, title = (q.group(1), q.group(2)) if q else ("✿", title)
                current = {"num": num, "title": title, "slug": slugify(title, used), "subs": [], "html": []}
                sections.append(current)
                part = part.split("\n", 1)[1] if "\n" in part else ""
            if part.strip():
                hs = []
                current["html"].append(render_markdown(part, hs, used))
                current["subs"].extend((t, s) for tag, t, s in hs if tag == "h3")

    add(first_section)
    for idx, cell in enumerate(cells[1:], start=1):
        if cell["cell_type"] == "markdown":
            add(join(cell["source"]))
        elif cell["cell_type"] == "code":
            current["html"].append(render_code(cell, idx))

    # ----- research-question cards, one for each "## Qn:" section
    rq_cards = [(sec["num"][1:], sec["title"], sec["slug"]) for sec in sections if sec["num"].startswith("Q")]
    conclusion = next(sec["slug"] for sec in sections if sec["title"].startswith("Can countries get richer"))

    # ----- table of contents
    toc_html = []
    for sec in sections:
        subs = "".join(f'<li><a href="#{s}">{html.escape(t)}</a></li>' for t, s in sec["subs"])
        sub_html = f'<ul class="toc-sub">{subs}</ul>' if subs else ""
        toc_html.append(
            f'<li class="toc-item" data-target="{sec["slug"]}">'
            f'<a href="#{sec["slug"]}"><span class="toc-num">{sec["num"]}</span>{html.escape(sec["title"])}</a>{sub_html}</li>'
        )

    sections_html = "".join(
        f'<section class="nb-section" id="{s["slug"]}">'
        f'<header class="sec-head"><span class="sec-num">{s["num"]}</span><h2>{html.escape(s["title"])}</h2></header>'
        + "".join(s["html"])
        + "</section>"
        for s in sections
    )

    rq_html = "".join(
        f'<a class="rq-card" href="#{slug}"><span class="rq-n">Q{n}</span><span class="rq-t">{html.escape(t)}</span></a>'
        for n, t, slug in rq_cards
    )

    intro_html = render_markdown(intro_md, [], used)
    n_code = sum(1 for c in cells if c["cell_type"] == "code")
    n_figs = len(list(IMG_DIR.glob("*.png")))

    page = TEMPLATE
    for key, val in {
        "@@TOC@@": "".join(toc_html),
        "@@SECTIONS@@": sections_html,
        "@@RQ@@": rq_html,
        "@@INTRO@@": intro_html,
        "@@NB_URL@@": NB_URL,
        "@@REPO_URL@@": REPO_URL,
        "@@N_CODE@@": str(n_code),
        "@@N_FIGS@@": str(n_figs),
        "@@CONCLUSION@@": conclusion,
    }.items():
        page = page.replace(key, val)
    (ROOT / "notebook.html").write_text(page)
    print(f"Built notebook.html: {len(sections)} sections, {n_code} code cells, {n_figs} figures")


TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Can Countries Get Richer Without Costing the Earth? | Tabish Navaid and Kathleen Purnama</title>
<meta name="description" content="CS 215 final project by Tabish Navaid and Kathleen Purnama on economic growth and carbon emissions, 1995-2023.">
<meta name="theme-color" content="#FFD8DF">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'%3E%3Crect width='100' height='100' rx='28' fill='%23FFAAB8'/%3E%3Ccircle cx='50' cy='50' r='24' fill='%23A5B68D'/%3E%3C/svg%3E">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Fraunces:ital,opsz,wght@0,9..144,500;0,9..144,600;1,9..144,500&family=Inter:wght@400;500;600&family=JetBrains+Mono:wght@400;500&display=swap" rel="stylesheet">
<link rel="stylesheet" href="assets/style.css">
</head>
<body>
<div class="progress" id="progress"></div>

<header class="topbar">
  <a class="brand" href="index.html"><span class="dot"></span>Navaid &amp; Purnama</a>
  <nav>
    <a class="btn outline" href="index.html">← Back to the story</a>
    <button class="btn ghost" id="toggle-code" type="button" aria-pressed="false">Show all code</button>
    <a class="btn solid" href="@@REPO_URL@@">GitHub</a>
  </nav>
</header>

<main id="top">
  <section class="hero">
    <div class="blob b1"></div><div class="blob b2"></div><div class="blob b3"></div>
    <div class="hero-inner">
      <p class="eyebrow">Technical walkthrough · CS 215 · Final Project</p>
      <h1>Can Countries Get Richer <em>Without Costing the Earth?</em></h1>
      <p class="subtitle">Economic growth and carbon emissions, 1995-2023</p>
      <p class="byline">By <strong>Tabish Navaid</strong> and <strong>Kathleen Purnama</strong></p>
      <div class="cta">
        <a class="btn solid" href="#@@CONCLUSION@@">Our conclusion</a>
        <a class="btn outline" href="#getting-to-know-our-data">Read the analysis</a>
        <a class="btn outline" href="@@NB_URL@@">View notebook</a>
      </div>
    </div>
  </section>

  <div class="stats">
    <div class="stat"><b>37</b><span>of 185 economies grew while total CO₂ fell (1995–2023)</span></div>
    <div class="stat"><b>55</b><span>of 179 got richer per person and emitted less per person (2000–2023)</span></div>
    <div class="stat"><b>7</b><span>lost absolute decoupling once trade is counted, and 1 gained it</span></div>
    <div class="stat"><b>6</b><span>research questions</span></div>
  </div>

  <div class="layout">
    <aside class="sidebar">
      <details class="toc-mobile" id="toc-details" open>
        <summary>Contents</summary>
        <ol class="toc" id="toc">@@TOC@@</ol>
      </details>
    </aside>

    <article class="content">
      <section class="intro card">
        @@INTRO@@
        <h3 class="rq-head">Jump to a question</h3>
        <div class="rq-grid">@@RQ@@</div>
        <p class="meta-line">@@N_CODE@@ code cells · @@N_FIGS@@ figures · data from Our World in Data and the World Bank</p>
      </section>

      @@SECTIONS@@
    </article>
  </div>
</main>

<footer class="footer">
  <p>© 2026 Tabish Navaid and Kathleen Purnama · CS 215 Final Project</p>
  <p><a href="@@NB_URL@@">Source notebook</a> · <a href="@@REPO_URL@@">Repository</a></p>
</footer>

<button class="to-top" id="to-top" aria-label="Back to top" type="button">↑</button>
<script src="assets/site.js"></script>
</body>
</html>
"""

if __name__ == "__main__":
    main()
