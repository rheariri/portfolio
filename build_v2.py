#!/usr/bin/env python3
"""Redesign (v2) generator: v2/index.html and v2/projects/*.html.

Run `python3 build.py` to build both versions, or `python3 build_v2.py` for this one alone.
Copy comes from content.py. Proposed edits (CriticMarkup) show as orange insertions and struck
cuts, and drafted copy (statement, tags, "What I'd explore next") shows as orange insertions; the
Edits button hides the marks. `--final` accepts every edit and drops the marks and the button.
Styles and behaviour live in v2/css/style.css and v2/js/main.js (hand-written, not generated)."""
import html
import os
import re
import sys
from PIL import Image

from content import SITE, PROJECTS, THEMES

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "v2")
IMG_DIR = os.path.join(ROOT, "assets", "img")
ICON_DIR = os.path.join(ROOT, "assets", "icons")
CRITIC = re.compile(r"\{\+\+(.*?)\+\+\}|\{--(.*?)--\}|\{~~(.*?)~>(.*?)~~\}", re.S)
FINAL = [False]
_dims = {}


def dims(f):
    if f not in _dims:
        with Image.open(os.path.join(IMG_DIR, f)) as im:
            _dims[f] = im.size
    return _dims[f]


def ratio(f):
    w, h = dims(f)
    return w / h


def esc(s):
    return html.escape(s, quote=True)


def clean(s):
    """The edited wording: additions kept, cuts dropped, substitutions take the new side."""
    return CRITIC.sub(lambda m: m.group(1) if m.group(1) is not None else ("" if m.group(2) is not None else m.group(4)), s)


def ea(s):
    return esc(clean(s))


def r(s):
    """Rich copy: proposed edits as <ins>/<del> (orange), or the accepted wording with --final."""
    if FINAL[0]:
        return ea(s)
    out, i = [], 0
    for m in CRITIC.finditer(s):
        out.append(esc(s[i:m.start()]))
        add, cut, old, new = m.groups()
        if add is not None:
            out.append(f'<ins class="ed">{esc(add)}</ins>' if add.strip() else " ")
        elif cut is not None:
            out.append(f'<del class="ed">{esc(cut)}</del>' if cut.strip() else "")
        else:
            out.append(f'<span class="sub"><del class="ed">{esc(old)}</del><ins class="ed">{esc(new)}</ins></span>')
        i = m.end()
    out.append(esc(s[i:]))
    return "".join(out)


def draft(s):
    # drafted copy (not from the deck) reads as one proposed insertion until accepted
    return ea(s) if FINAL[0] else f'<ins class="ed">{ea(s)}</ins>'


def slug(t):
    return re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")


def img_tag(f, a, alt, load="lazy", zoom=True):
    w, h = dims(f)
    ld = {"lazy": 'loading="lazy" decoding="async"', "eager": 'decoding="async"', "high": 'fetchpriority="high"'}[load]
    return (f'<img src="{a}assets/img/{f}" width="{w}" height="{h}" alt="{ea(alt)}" {ld}'
            + (" data-zoom" if zoom else "") + ">")


def cap_text(cap):
    if not cap or cap == "*":
        return ""
    if isinstance(cap, tuple):
        return cap[0]
    if isinstance(cap, dict):
        return ", ".join(f"{t}: {s}" for t, s in cap["split"])
    return cap


def caption(cap):
    if not cap:
        return ""
    if isinstance(cap, dict):
        cells = "".join(f"<span><b>{r(t)}</b> {r(s)}</span>" for t, s in cap["split"])
        return f'<figcaption class="split" style="--n:{len(cap["split"])}">{cells}</figcaption>'
    if isinstance(cap, tuple):
        t, sub = cap
        body = ("<ul>" + "".join(f"<li>{r(x)}</li>" for x in sub) + "</ul>") if isinstance(sub, list) else f"<span>{r(sub)}</span>"
        return f"<figcaption><b>{r(t)}</b> {body}</figcaption>"
    if cap == "*":
        return '<figcaption class="star"><span aria-hidden="true">*</span><span class="vh">Exhibited, see the note below the photographs</span></figcaption>'
    return f"<figcaption>{r(cap)}</figcaption>"


def figure(f, cap, a, alt):
    # a mat is a mist plate that fills its slot; the image sits centred in it, never upscaled
    return f'<figure class="fig"><div class="mat">{img_tag(f, a, cap_text(cap) or alt)}</div>{caption(cap)}</figure>'


def row(items, a, alt, gcap=None, native=False):
    # equal-height row: flex-grow = aspect ratio over a basis equal to the mats' side padding, so every
    # image lands at the same height and nothing is cropped. Images are capped at the smallest native
    # height (--hmax) so none is upscaled. native=True keeps pieces cut from one slide at their shared
    # scale instead (flex-grow = pixel width) and stretches the mats to one height.
    hmin = min(dims(f)[1] for f, _ in items)
    figs = "".join(
        f'<figure class="fig" style="flex:{(dims(f)[0] if native else ratio(f)):.4f} 1 calc(2 * var(--pad))">'
        f'<div class="mat">{img_tag(f, a, cap_text(cap) or alt)}</div>{caption(cap)}</figure>'
        for f, cap in items)
    inner = f'<div class="row{" native" if native else ""}" style="--hmax:{hmin}px">{figs}</div>'
    if gcap:
        return f'<figure class="rowwrap">{inner}{caption(gcap)}</figure>'
    return f'<div class="rowwrap">{inner}</div>'


def cols(columns, a, alt):
    out = []
    for c in columns:
        parts = []
        for it in c:
            if it[0] == "row":
                parts.append(row(it[1], a, alt, it[2] if len(it) > 2 else None))
            else:
                parts.append(figure(it[0], it[1], a, alt))
        out.append('<div class="col">' + "".join(parts) + "</div>")
    return f'<div class="cols" style="--n:{len(columns)}">' + "".join(out) + "</div>"


def media(items, a, alt):
    out = []
    for it in items:
        if it[0] == "img":
            out.append(figure(it[1], it[2], a, alt))
        elif it[0] == "row":
            out.append(row(it[1], a, alt, it[2] if len(it) > 2 else None, native=len(it) > 3 and it[3] == "native"))
        elif it[0] == "cols":
            out.append(cols(it[1], a, alt))
        elif it[0] == "legend":
            out.append(legend(it[1], it[2], it[3], a))
        else:
            raise ValueError(f"Unknown media type: {it[0]}")
    return "".join(out)


def icon(spec, a):
    # spec: "file.svg" or ("file.svg", rotation_deg); Figma exports, shown at their native size
    f, rot = (spec, 0) if isinstance(spec, str) else spec
    with open(os.path.join(ICON_DIR, f)) as fh:
        top = fh.read(400)
    # HTML width/height must be whole numbers; the exports carry fractions like 22.7649
    w = round(float(re.search(r'width="([\d.]+)"', top).group(1)))
    h = round(float(re.search(r'height="([\d.]+)"', top).group(1)))
    st = f' style="transform:rotate({rot}deg)"' if rot else ""
    return f'<img class="ic" src="{a}assets/icons/{f}" width="{w}" height="{h}" alt=""{st}>'


def legend(logo, name, items, a):
    lg = icon(logo, a) if logo else ""
    lis = "".join(f'<li><span class="ic-slot">{icon(ic, a)}</span><span>{r(t)}</span></li>' for ic, t in items)
    return f'<div class="legend"><p class="lg-h">{lg}<b>{r(name)}</b></p><ul>{lis}</ul></div>'


def blocks(bs, a):
    out = []
    for b in bs:
        k = b[0]
        if k == "p":
            out.append(f"<p>{r(b[1])}</p>")
        elif k == "sub":
            out.append(f"<h3>{r(b[1])}</h3>")
        elif k == "lead" and len(b) > 2:
            out.append(f'<p class="lead has-ic"><span class="ic-slot">{icon(b[2], a)}</span><span>{r(b[1])}</span></p>')
        elif k == "lead":
            out.append(f'<p class="lead">{r(b[1])}</p>')
        elif k == "note":
            out.append(f'<p class="note">{r(b[1])}</p>')
        elif k == "hmw":
            out.append(f'<p class="hmw">{r(b[1])}</p>')
        elif k == "stat":
            out.append(f'<p class="stat"><span class="num">{r(b[1])}</span> {r(b[2])}</p>')
        elif k == "list" and b[1] and all(isinstance(i, tuple) for i in b[1]):
            out.append(f'<ul class="icons" style="--n:{min(4, len(b[1]))}">' + "".join(
                f'<li><span class="ic-slot">{icon(ic, a)}</span><span>{r(t)}</span></li>' for ic, t in b[1]) + "</ul>")
        elif k == "list":
            out.append('<ul class="sq">' + "".join(f"<li>{r(i)}</li>" for i in b[1]) + "</ul>")
        elif k == "olist":
            out.append('<ol class="num">' + "".join(
                "<li>" + ("".join(f"<p>{r(x)}</p>" for x in i) if isinstance(i, list) else r(i)) + "</li>"
                for i in b[1]) + "</ol>")
        elif k == "checklist":
            out.append('<ul class="check">' + "".join(
                f'<li class="{"done" if d else "todo"}"><span class="box" aria-hidden="true"></span>'
                f'<span class="vh">{"Done: " if d else "Not done: "}</span>{r(t)}</li>' for d, t in b[1]) + "</ul>")
        elif k == "cards":
            n = 3 if len(b[1]) == 6 else min(4, len(b[1]))
            if any(c[0] for c in b[1]):
                cells = []
                for t, p, *ic in b[1]:
                    i = f'<span class="ic-slot">{icon(ic[0], a)}</span>' if ic else ""
                    cells.append(f"<div><dt>{i}<span>{r(t or '')}</span></dt><dd>{r(p)}</dd></div>")
                out.append(f'<dl class="pairs" style="--n:{n}">' + "".join(cells) + "</dl>")
            else:
                cells = []
                for _, p, *ic in b[1]:
                    i = f'<span class="ic-slot">{icon(ic[0], a)}</span>' if ic else ""
                    cells.append(f"<li>{i}<span>{r(p)}</span></li>")
                out.append(f'<ul class="pairs solo" style="--n:{n}">' + "".join(cells) + "</ul>")
        elif k == "video":
            out.append(f'<p class="act"><a class="btn" href="{ea(b[2])}" target="_blank" rel="noopener">{r(b[1])}'
                       f'<span class="vh"> (opens in a new tab)</span></a></p>')
        else:
            raise ValueError(f"Unknown block type: {k}")
    return "".join(out)


def gcol(c):
    return f"--col:{c}" if isinstance(c, str) else f"--col:span {c}"


def cell(c, a, alt):
    k, g = c[0], gcol(c[1])
    if k == "text":
        title, bs = c[2], c[3]
        tag = "h2" if len(c) > 4 and c[4] == "h2" else "h3"
        h = f"<{tag}>{r(title)}</{tag}>" if title else ""
        return f'<div class="cell t" style="{g}">{h}<div class="flow">{blocks(bs, a)}</div></div>'
    if k == "fig":
        return (f'<figure class="cell fig" style="{g}"><div class="mat">{img_tag(c[2], a, cap_text(c[3]) or alt)}</div>'
                f"{caption(c[3])}</figure>")
    if k == "legend":
        return f'<div class="cell" style="{g}">{legend(c[2][0], c[2][1], c[3], a)}</div>'
    if k == "step":
        # the deck shows the step text only; the cells' order carries the sequence
        return f'<div class="cell step" style="{g}"><p>{r(c[3])}</p></div>'
    if k == "media":
        return f'<div class="cell plate" style="{g}">{media(c[2], a, alt)}</div>'
    raise ValueError(f"Unknown cell type: {k}")


def mods(ms, a, alt):
    # editorial rows on the 12-column sheet: each cell names its own columns
    return '<div class="mods">' + "".join(
        f'<div class="mod{" " + m[2] if len(m) > 2 else ""}">' + "".join(cell(c, a, alt) for c in m[1]) + "</div>"
        for m in ms) + "</div>"


def justify(photos, width=1344, gap=16, target=520):
    # split the photos, in order, into full-width rows whose heights land closest to `target`
    rs = [ratio(f) for f, _ in photos]
    n = len(photos)
    best, cut = [0.0] + [float("inf")] * n, [0] * (n + 1)
    for j in range(1, n + 1):
        for i in range(j):
            h = (width - gap * (j - i - 1)) / sum(rs[i:j])
            cost = best[i] + (h - target) ** 2
            if cost < best[j]:
                best[j], cut[j] = cost, i
    rows, j = [], n
    while j:
        rows.append(photos[cut[j]:j])
        j = cut[j]
    return rows[::-1]


def edits_btn():
    if FINAL[0]:
        return ""
    return ('<button class="btn edits-btn" type="button" aria-pressed="true" title="Show or hide the proposed copy edits">'
            '<span class="sw" aria-hidden="true"></span>Edits</button>')


def tools(home):
    h = "" if home else "../index.html"
    return (f'<div class="tools"><nav class="nav" aria-label="Sections"><a href="{h}#work">Projects</a>'
            f'<a href="{h}#contact">Contact</a></nav>{edits_btn()}</div>')


def head(title, desc, a, css):
    keep = ("" if FINAL[0] else
            "<script>try{if(localStorage.getItem('rg-edits')==='off')"
            "document.documentElement.classList.add('edits-off')}catch(e){}</script>\n")
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns=%22http://www.w3.org/2000/svg%22 viewBox=%220 0 16 16%22%3E%3Crect width=%2216%22 height=%2216%22 fill=%22%230a0a0a%22/%3E%3C/svg%3E">
<link rel="preload" href="{a}assets/fonts/Switzer-Black.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="{a}assets/fonts/Switzer-Regular.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{css}">
{keep}</head>
"""


def foot(home_href):
    email = f'<a class="footer-email" href="mailto:{esc(SITE["email"])}">Email</a>' if SITE.get("email") else '<span class="footer-email">Email</span>'
    linkedin = f'<a class="footer-linkedin" href="{esc(SITE["linkedin_url"])}">LinkedIn</a>' if SITE.get("linkedin_url") else '<span class="footer-linkedin">LinkedIn</span>'
    resume = f'<a class="footer-resume" href="{esc(SITE["resume_url"])}">Résumé</a>' if SITE.get("resume_url") else '<span class="footer-resume">Résumé</span>'
    return f"""<footer class="site-footer">
  <nav class="site-footer-links" aria-label="Footer links">
    <a class="footer-home" href="{home_href}">Home</a>
    {email}
    {linkedin}
    {resume}
  </nav>
</footer>"""


def project_navigation(previous, following):
    return f"""<nav class="pn grid" aria-label="Project navigation">
  <a class="prev" rel="prev" href="{esc(previous['slug'])}.html" aria-keyshortcuts="[">
    <span class="pn-arrow" aria-hidden="true">←</span>
    <span class="pn-copy"><span class="pn-label">Previous project</span><span class="pn-title">{r(previous['full_title'])}</span></span>
  </a>
  <a class="next" rel="next" href="{esc(following['slug'])}.html" aria-keyshortcuts="]">
    <span class="pn-copy"><span class="pn-label">Next project</span><span class="pn-title">{r(following['full_title'])}</span></span>
    <span class="pn-arrow" aria-hidden="true">→</span>
  </a>
</nav>"""


LIGHTBOX = """<div class="lightbox" role="dialog" aria-modal="true" aria-label="Image viewer" hidden>
  <div class="lb-bar"><span class="lb-count"></span><div class="lb-btns"><button class="btn lb-prev" type="button">Previous</button><button class="btn lb-next" type="button">Next</button><button class="btn lb-close" type="button">Close</button></div></div>
  <figure class="lb-fig"><div class="mat"></div><figcaption></figcaption></figure>
</div>"""


def build_index():
    a = "../"
    words = " ".join(f'{clean(p["full_title"])} {clean(p["lede"])}' for p in PROJECTS)
    count = {t: sum(t in p["tags"] for p in PROJECTS) for t in THEMES}
    keys = "".join(
        f'<button class="tag" type="button" data-theme="{slug(t)}" aria-pressed="false"><span class="tl">{draft(t)}</span>'
        f'<span class="n" aria-hidden="true">{count[t]}</span>'
        f'<span class="vh">, {count[t]} project{"" if count[t] == 1 else "s"}</span></button>' for t in THEMES)
    cards = []
    for i, p in enumerate(PROJECTS):
        yr = "" if p["year"] == "—" else f'<span class="yr"><span class="vh">, </span>{esc(p["year"])}</span>'
        tags = "".join(f'<li><button class="tag sm" type="button" data-theme="{slug(t)}" aria-pressed="false">{draft(t)}</button></li>'
                       for t in p["tags"])
        cards.append(f"""<li class="card" data-themes="{" ".join(slug(t) for t in p["tags"])}">
  <a class="card-link" href="projects/{p["slug"]}.html"><div class="mat">{img_tag(p["thumb"], a, "", "eager" if i < 3 else "lazy", zoom=False)}</div><h3 class="card-t"><span class="ct">{r(p["full_title"])}</span>{yr}</h3></a>
  <ul class="tags" aria-label="Filter by theme">{tags}</ul>
</li>""")
    portrait = img_tag(SITE["portrait"], a, f'Portrait of {SITE["name"]}', "high", zoom=False)
    return head(f'{SITE["name"]} — {SITE["title"]}', f'{SITE["title"]} by {SITE["name"]}', a, "css/style.css") + f"""<body class="home">
<a class="skip" href="#work">Skip to the work</a>
<div class="page">
<header class="hero grid">
  <h1 class="name"><span class="name-t">{esc(SITE["name"])}</span></h1>
  <canvas class="storm" aria-hidden="true" data-words="{esc(words)}"></canvas>
  {tools(True)}
  <div class="hero-l">
    <p class="statement">{draft(SITE["statement"])}</p>
    <div class="key" role="group" aria-label="Filter work by theme">{keys}</div>
    <p class="key-meta"><span class="key-status" aria-live="polite">Filter the work by theme.</span><button class="btn sm clear" type="button" hidden>Clear filter</button></p>
  </div>
  <figure class="portrait"><div class="crop">{portrait}</div></figure>
</header>
<main id="main">
<section id="work" class="work" aria-labelledby="work-h">
  <h2 id="work-h" class="vh">Work</h2>
  <ol class="cards">
{"".join(cards)}
  </ol>
</section>
<section id="about" class="info grid" aria-labelledby="about-h">
  <h2 id="about-h">About</h2>
  <p class="ph">Bio to be written. Not in the Figma deck.</p>
</section>
<section id="contact" class="info grid" aria-labelledby="contact-h">
  <h2 id="contact-h">Contact</h2>
  <p class="ph">Email, CV, LinkedIn, Are.na, GitHub to be added.</p>
</section>
</main>
{foot("index.html")}
</div>
<script src="js/main.js"></script>
</body>
</html>
"""


def build_project(i, p):
    a = "../../"
    alt = p["full_title"]
    n = len(PROJECTS)
    prev_p, next_p = PROJECTS[(i - 1) % n], PROJECTS[(i + 1) % n]

    metas = []
    for k, v in p["meta"]:
        cls = ' class="long"' if len(clean(v)) > 40 else ""
        metas.append(f"<div{cls}><dt>{r(k)}</dt><dd>{r(v)}</dd></div>")
    meta = f'<dl class="meta">{"".join(metas)}</dl>' if metas else ""
    tags = "".join(f'<li><a class="tag sm" href="../index.html?theme={slug(t)}#work">{draft(t)}</a></li>' for t in p["tags"])

    chapters = []
    for ci, ch in enumerate(p["chapters"], 1):
        items = ch.get("media", [])
        layout = ch.get("layout", "split" if items else "wide")
        if layout not in ("split", "wide", "gallery"):
            raise ValueError(f"Unknown chapter layout: {layout}")
        h2 = ""
        if ch.get("title"):
            long_t = ' class="long"' if len(clean(ch["title"])) > 60 else ""
            h2 = f'<h2{long_t}>{r(ch["title"])}</h2>'
        body = f'<div class="ch-body flow">{blocks(ch["blocks"], a)}</div>' if ch.get("blocks") else ""
        med = f'<div class="ch-media">{media(items, a, alt)}</div>' if items else ""
        main = ""
        if h2 or body or med:
            only = "" if (body or med) else " title-only"
            main = f'<div class="ch-main{only}"><div class="ch-text">{h2}{body}</div>{med}</div>'
        ms = mods(ch["mods"], a, alt) if ch.get("mods") else ""
        chapters.append(f'<section class="chapter {layout}-ch" id="c{ci}">{main}{ms}</section>')

    gallery = ""
    if p.get("layout") == "gallery":
        rows_ = []
        for rw in justify([ph for line in p["gallery"] for ph in line]):
            rows_.append('<div class="jrow">' + "".join(
                f'<figure class="ph" style="flex:{ratio(f):.4f} 1 0">{img_tag(f, a, alt)}{caption("*") if star else ""}</figure>'
                for f, star in rw) + "</div>")
        note = f'<p class="note gallery-note">{r(p["footnote"])}</p>' if p.get("footnote") else ""
        gallery = f'<section class="gallery" aria-label="Photographs">{"".join(rows_)}{note}</section>'

    return head(f'{clean(p["full_title"])} — {SITE["name"]}', clean(p["lede"]), a, "../css/style.css") + f"""<body class="project">
<a class="skip" href="#main">Skip to content</a>
<div class="page">
<header class="bar">
  <a class="mark" href="../index.html">{esc(SITE["name"])}</a>
  {tools(False)}
</header>
<main id="main">
<header class="p-head grid">
  <h1>{r(p["full_title"])}</h1>
  <p class="lede">{r(p["lede"])}</p>
  <ul class="tags" aria-label="Themes">{tags}</ul>
  {meta}
</header>
{gallery}
{"".join(chapters)}
<section class="chapter wide-ch explore" id="next">
  <div class="ch-main"><div class="ch-text"><h2>What I’d explore next</h2><div class="ch-body flow"><p class="lead">{draft(p["explore"])}</p></div></div></div>
</section>
{project_navigation(prev_p, next_p)}
</main>
{foot("../index.html")}
</div>
{LIGHTBOX}
<script src="../js/main.js"></script>
</body>
</html>
"""


def write(path, page):
    stray = re.findall(r"\{\+\+|\+\+\}|\{--|--\}|\{~~|~~\}", page)
    if stray:
        raise ValueError(f"{os.path.relpath(path, ROOT)}: unbalanced CriticMarkup {stray[:3]}")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(page)


def build_all(final=False):
    FINAL[0] = final
    for p in PROJECTS:
        bad = [t for t in p.get("tags", []) if t not in THEMES]
        if bad:
            raise ValueError(f"{p['slug']}: tags not listed in THEMES: {bad}")
        if not p.get("explore"):
            raise ValueError(f"{p['slug']}: missing 'explore'")
    os.makedirs(os.path.join(OUT, "projects"), exist_ok=True)
    write(os.path.join(OUT, "index.html"), build_index())
    for i, p in enumerate(PROJECTS):
        write(os.path.join(OUT, "projects", f"{p['slug']}.html"), build_project(i, p))
    print(f"built v2 (Redesign): index + {len(PROJECTS)} projects, "
          + ("edits accepted (--final)" if final else "edits marked"))


if __name__ == "__main__":
    build_all(final="--final" in sys.argv)
