#!/usr/bin/env python3
"""Static site generator for the portfolio. Run: python3 build.py"""
import html
import os
import re
from PIL import Image

from content import SITE, PROJECTS

ROOT = os.path.dirname(os.path.abspath(__file__))
IMG_DIR = os.path.join(ROOT, "assets", "img")
_dims = {}
SCALE = [1.0]  # optional per-project cap, relative to each export's native dimensions


def dims(f):
    if f not in _dims:
        with Image.open(os.path.join(IMG_DIR, f)) as im:
            _dims[f] = im.size
    return _dims[f]


def e(s):
    return html.escape(s, quote=True)


def img_tag(f, prefix, alt="", eager=False, cap_w=True, scale=None):
    w, h = dims(f)
    sc = SCALE[0] if scale is None else scale
    style = f' style="--w:{round(w * sc)}px"' if cap_w else ""
    load = 'fetchpriority="high"' if eager else 'loading="lazy" decoding="async"'
    return (f'<img src="{prefix}assets/img/{f}" width="{w}" height="{h}" alt="{e(alt)}" '
            f'{load}{style} data-zoom>')


def cap_text(cap):
    if isinstance(cap, tuple):
        return cap[0]
    if isinstance(cap, dict):
        return " · ".join(" — ".join(x) for x in cap["split"])
    return cap or ""


def caption(cap):
    if not cap:
        return ""
    if isinstance(cap, dict):
        cells = "".join(f"<span><b>{e(t)}</b>{e(s)}</span>" for t, s in cap["split"])
        return f'<figcaption class="split" style="--n:{len(cap["split"])}">{cells}</figcaption>'
    if isinstance(cap, tuple):
        t, sub = cap
        body = ("<ul>" + "".join(f"<li>{e(x)}</li>" for x in sub) + "</ul>") if isinstance(sub, list) else e(sub)
        return f"<figcaption><b>{e(t)}</b>{body}</figcaption>"
    return f"<figcaption>{e(cap)}</figcaption>"


def ratio(f):
    w, h = dims(f)
    return w / h


def figure(f, cap, prefix, alt, span=None):
    st = f' style="--span:{span}"' if span else ""
    return f'<figure class="fig"{st}>{img_tag(f, prefix, alt or cap_text(cap))}{caption(cap)}</figure>'


def row(items, prefix, alt, gcap=None, span=None, native=False, width=None):
    # equal-height row: flex-grow = aspect ratio, so nothing is cropped or distorted.
    # native=True keeps pieces exported from one slide at their shared scale instead (flex-grow = pixel width).
    hmin = min(dims(f)[1] for f, _ in items)
    total = (sum(dims(f)[0] for f, _ in items) if native else sum(ratio(f) for f, _ in items) * hmin) + 12 * (len(items) - 1)
    out = []
    for f, cap in items:
        grow = dims(f)[0] if native else ratio(f)
        out.append(f'<figure class="fig" style="flex:{grow:.4f} 1 0">{img_tag(f, prefix, alt or cap_text(cap), cap_w=False)}{caption(cap)}</figure>')
    st = f"--span:{span};" if span else ""
    if width:
        st += f"width:{width:.2f}%;"
    return (f'<div class="rowwrap" style="{st}"><div class="row{" native" if native else ""}" style="max-width:{total:.0f}px">' + "".join(out) + "</div>"
            + caption(gcap) + "</div>")


def cols(columns, prefix, alt):
    out = []
    for c in columns:
        cell = []
        for it in c:
            if it[0] == "row":
                cell.append(row(it[1], prefix, alt, it[2] if len(it) > 2 else None))
            else:
                cell.append(figure(it[0], it[1], prefix, alt))
        out.append('<div class="col">' + "".join(cell) + "</div>")
    return f'<div class="cols" style="--n:{len(columns)}">' + "".join(out) + "</div>"


def media(items, prefix, alt):
    out = []
    for it in items:
        if it[0] == "img":
            out.append(figure(it[1], it[2], prefix, alt))
        elif it[0] == "row":
            out.append(row(it[1], prefix, alt, it[2] if len(it) > 2 else None, 7, native=len(it) > 3 and it[3] == "native"))
        elif it[0] == "cols":
            out.append(cols(it[1], prefix, alt))
        elif it[0] == "legend":
            out.append(legend(it[1], it[2], it[3], prefix))
        else:
            raise ValueError(f"Unknown media type: {it[0]}")
    return "\n".join(out)


def legend(logo, name, items, prefix, cls=""):
    # Figma icon legends (icon + label) set as text, so the labels stay live and on the grid
    lg = icon(logo, prefix) if logo else ""
    lis = "".join(f'<li><span class="ic-slot">{icon(ic, prefix)}</span><span>{e(t)}</span></li>' for ic, t in items)
    return f'<div class="legend{cls}"><p class="lg-h">{lg}<b>{e(name)}</b></p><ul>{lis}</ul></div>'


def gcol(c):
    return f"--col:{c}" if isinstance(c, str) else f"--col:span {c}"


def cell(c, prefix, alt):
    k, g = c[0], gcol(c[1])
    if k == "text":
        title, bs = c[2], c[3]
        tag = "h2" if len(c) > 4 and c[4] == "h2" else "h3"
        h = f"<{tag}>{e(title)}</{tag}>" if title else ""
        return f'<div class="cell t" style="{g}">{h}<div class="ch-body">{blocks(bs, prefix)}</div></div>'
    if k == "fig":
        sc = c[4] if len(c) > 4 else None
        return (f'<figure class="cell fig" style="{g}">{img_tag(c[2], prefix, alt or cap_text(c[3]), scale=sc)}'
                f'{caption(c[3])}</figure>')
    if k == "legend":
        return f'<div class="cell" style="{g}">{legend(c[2][0], c[2][1], c[3], prefix)}</div>'
    if k == "step":
        return f'<div class="cell step" style="{g}"><p>{e(c[3])}</p></div>'
    if k == "media":
        return f'<div class="cell plate" style="{g}">{media(c[2], prefix, alt)}</div>'
    raise ValueError(f"Unknown cell type: {k}")


def mods(ms, prefix, alt):
    # editorial rows on the 12-column sheet: each cell names its own columns, so text and
    # annotated plates sit side by side instead of stacking down one narrow column
    return '<div class="mods">' + "".join(
        f'<div class="mod{" " + m[2] if len(m) > 2 else ""}">' + "".join(cell(c, prefix, alt) for c in m[1]) + "</div>"
        for m in ms) + "</div>"


ICON_DIR = os.path.join(ROOT, "assets", "icons")


def icon(spec, prefix):
    # spec: "file.svg" or ("file.svg", rotation_deg); SVGs are Figma exports, shown at their native size
    f, rot = (spec, 0) if isinstance(spec, str) else spec
    with open(os.path.join(ICON_DIR, f)) as fh:
        root = fh.read(400)
    w = re.search(r'width="([\d.]+)"', root).group(1)
    h = re.search(r'height="([\d.]+)"', root).group(1)
    st = f' style="transform:rotate({rot}deg)"' if rot else ""
    return f'<img class="ic" src="{prefix}assets/icons/{f}" width="{w}" height="{h}" alt="" aria-hidden="true"{st}>'


def blocks(bs, prefix=""):
    out = []
    for b in bs:
        k = b[0]
        if k == "p":
            out.append(f"<p>{e(b[1])}</p>")
        elif k == "sub":
            out.append(f'<h3>{e(b[1])}</h3>')
        elif k == "lead" and len(b) > 2:
            out.append(f'<p class="lead has-ic"><span class="ic-slot">{icon(b[2], prefix)}</span><span>{e(b[1])}</span></p>')
        elif k == "lead":
            out.append(f'<p class="lead">{e(b[1])}</p>')
        elif k == "note":
            out.append(f'<p class="note">{e(b[1])}</p>')
        elif k == "hmw":
            out.append(f'<p class="hmw">{e(b[1])}</p>')
        elif k == "stat":
            out.append(f'<p class="stat"><span class="num">{e(b[1])}</span>{e(b[2])}</p>')
        elif k == "list" and all(isinstance(i, tuple) for i in b[1]):
            out.append(f'<ul class="icons" style="--n:{min(4, len(b[1]))}">' + "".join(
                f'<li><span class="ic-slot">{icon(ic, prefix)}</span><span>{e(t)}</span></li>' for ic, t in b[1]) + "</ul>")
        elif k == "olist":
            out.append('<ol class="num">' + "".join(
                "<li>" + ("".join(f"<p>{e(x)}</p>" for x in i) if isinstance(i, list) else e(i)) + "</li>" for i in b[1]) + "</ol>")
        elif k == "list":
            out.append("<ul>" + "".join(f"<li>{e(i)}</li>" for i in b[1]) + "</ul>")
        elif k == "checklist":
            out.append('<ul class="check">' + "".join(
                f'<li class="{"done" if d else ""}"><span aria-hidden="true"></span>{e(t)}</li>' for d, t in b[1]) + "</ul>")
        elif k == "cards" and any(len(c) > 2 for c in b[1]):
            # Figma: icon sits beside the card title, or beside the text when the card has no title
            cells = []
            for t, p, *ic in b[1]:
                i = f'<span class="ic-slot">{icon(ic[0], prefix)}</span>' if ic else ""
                if t:
                    cells.append(f'<div><dt>{i}<span>{e(t)}</span></dt><dd>{e(p)}</dd></div>')
                else:
                    cells.append(f'<div class="ic-row">{i}<dd>{e(p)}</dd></div>')
            n = 3 if len(b[1]) == 6 else min(4, len(b[1]))
            out.append(f'<dl class="pairs with-ic{" solo" if not any(c[0] for c in b[1]) else ""}" style="--n:{n}">' + "".join(cells) + "</dl>")
        elif k == "cards":
            n = 3 if len(b[1]) == 6 else min(4, len(b[1]))
            out.append(f'<dl class="pairs" style="--n:{n}">' + "".join(
                f'<div>{f"<dt>{e(t)}</dt>" if t else ""}<dd>{e(p)}</dd></div>' for t, p in b[1]) + "</dl>")
        elif k == "video":
            out.append(f'<p><a class="cta" href="{e(b[2])}" target="_blank" rel="noopener">{e(b[1])}</a></p>')
    return "\n".join(out)


def head(title, prefix, desc):
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns=%22http://www.w3.org/2000/svg%22 viewBox=%220 0 16 16%22%3E%3Ccircle cx=%228%22 cy=%228%22 r=%226%22 fill=%22%23131313%22/%3E%3C/svg%3E">
<link rel="preload" href="{prefix}assets/fonts/Switzer-Regular.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{prefix}css/style.css">
</head>
"""


def runhead(prefix, mid):
    return f"""<header class="run">
  <a class="r1" href="{prefix}index.html">{e(SITE['name'])}</a>
  <span class="r2">{mid}</span>
  <nav class="r4"><a href="{prefix}index.html#index">Index</a><a href="{prefix}index.html#about">About</a></nav>
</header>"""


def runfoot(mid):
    return f"""<footer class="run foot">
  <span class="r1">{e(SITE['name'])} — {e(SITE['title'])}</span>
  <span class="r2">{mid}</span>
</footer>
<div class="lightbox" hidden><button class="lb-close" aria-label="Close">Close</button><figure><img alt=""><figcaption></figcaption></figure><span class="lb-count"></span></div>"""


def sector(p):
    return dict(p["meta"]).get("Sector", "—")


def build_index():
    prefix = ""
    SCALE[0] = 1.0
    rows = []
    for p in PROJECTS:
        rows.append(f"""<li><a class="item" href="projects/{p['slug']}.html" data-preview="assets/img/{p['thumb']}" data-label="{e(p['full_title'])}">
  <span class="t"><b>{e(p['full_title'])}</b><span class="q">{e(p['lede'])}</span></span>
  <span class="c">{e(sector(p))}</span>
  <span class="y">{e(p['year'])}</span>
</a></li>""")

    # one spread per project: text on the left, a few images snapped to columns
    picks = {"spark": ["spark-extension.png", "spark-app.png"],
             "previewer": ["prev-final-ppt.png", "prev-final-numbered.png"],
             "copilot-review": ["cop-flow-complete.png", "cop-explore-3.png"],
             "borrowed-light": ["lamp-16.png", "lamp-08.png"],
             "scripts": ["scr-scroll.png", "scr-tall.png"],
             "shower-debate": ["sh-photo.png", "sh-frame.png"],
             "text-tone-tax": ["tt-final.png"],
             "calder-mobiles": ["mob-01.png", "mob-03.png"],
             "photography": ["photo-07.png", "photo-02.png"]}
    spreads = []
    for p in PROJECTS:
        cluster = row([(f, "") for f in picks[p["slug"]]], prefix, p["full_title"]).replace(" data-zoom", "")
        spreads.append(f"""<a class="spread" href="projects/{p['slug']}.html">
  <div class="sp-text"><b>{e(p['full_title'])}</b><span class="sp-meta">{e(sector(p))}{'' if p['year'] == '—' else ', ' + e(p['year'])}</span><p>{e(p['lede'])}</p><span class="cta">View project</span></div>
  <div class="sp-media">{cluster}</div>
</a>""")

    page = head(f"{SITE['name']} — {SITE['title']}", prefix, f"{SITE['title']} by {SITE['name']}") + f"""<body class="home">
<div class="sheet">
{runhead(prefix, 'Selected works 2023–26')}
<section class="intro grid">
  <h1 class="i-name"><b>{e(SITE['name'])}</b><span>{e(SITE['title'])}</span></h1>
  <p class="i-statement todo">[Research statement — 2–3 lines on what you investigate and why the Media Lab, e.g. the thread between perception, light, language and making across these projects.]</p>
  <figure class="i-portrait">{img_tag(SITE['portrait'], prefix, SITE['name'], eager=True).replace(" data-zoom", "")}</figure>
</section>

<section id="index" class="index grid">
  <h2 class="label">Index</h2>
  <div class="list-wrap">
    <ol class="list">
{''.join(rows)}
    </ol>
  </div>
  <figure class="pv" aria-hidden="true"><img alt="" src="assets/img/{PROJECTS[0]['thumb']}"><figcaption>{e(PROJECTS[0]['full_title'])}</figcaption></figure>
</section>

<section class="works" aria-label="Selected works">
{''.join(spreads)}
</section>

<section id="about" class="about grid">
  <h2 class="label">About</h2>
  <div class="ab-body">
    <p class="todo">[About — bio to be written. Not in the Figma deck.]</p>
  </div>
  <div class="ab-contact">
    <p class="todo">[Contact — email, CV, LinkedIn / Are.na / GitHub.]</p>
  </div>
</section>
{runfoot('Selected works')}
</div>
<script src="js/main.js"></script>
</body></html>"""
    open(os.path.join(ROOT, "index.html"), "w").write(page)


TEMPLATE_DIR = os.path.join(ROOT, "templates")


def check_template_assets(name, body):
    # every image in an exact-build template must exist and be a 2x export of its CSS slot (never upscaled)
    for src, w, h in re.findall(r'<img[^>]*?src="\.\./(assets/img/[^"]+)"[^>]*?width="(\d+)" height="(\d+)"', body):
        f = src[len("assets/img/"):]
        nw, nh = dims(f)
        if nw < 2 * int(w) or abs(nw / nh - int(w) / int(h)) > 0.01:
            raise ValueError(f"{name}: {f} is {nw}x{nh}, slot {w}x{h} needs a 2x export")
    for src in re.findall(r'src="\.\./(assets/icons/[^"]+)"', body):
        if not os.path.exists(os.path.join(ROOT, src)):
            raise ValueError(f"{name}: missing {src}")


def build_template_project(i, p):
    # pages with a "template" are built exactly to a Figma frame; only the shared chrome comes from here
    prefix = "../"
    next_p = PROJECTS[i % len(PROJECTS)]
    with open(os.path.join(TEMPLATE_DIR, p["template"])) as fh:
        body = fh.read()
    body = (body.replace("{{prefix}}", prefix).replace("{{next_href}}", f"{next_p['slug']}.html")
            .replace("{{next_title}}", e(next_p["full_title"])))
    check_template_assets(p["template"], body)
    title = e(p["full_title"])
    page = head(f"{p['full_title']} — {SITE['name']}", prefix, p["lede"]) + f"""<body class="project {e(p['slug'])} sp-page">
<div class="sp-sheet">
<header class="sp-head">
  <a class="t-ui w" style="--sw:265px" href="{prefix}index.html">{e(SITE['name'])}</a>
  <span class="t-ui w" style="--sw:455px"><span class="w" style="--sw:170px">{title}</span></span>
  <nav class="sp-row sp-justify-end sp-g20 w" style="--sw:360px"><a class="t-ui" href="{prefix}index.html#index">Index</a><a class="t-ui" href="{prefix}index.html#about">About</a></nav>
</header>
{body}
<footer class="sp-foot">
  <span class="t-cap w" style="--sw:265px"><span class="w" style="--sw:170px">{e(SITE['name'])} — {e(SITE['title'])}</span></span>
  <span class="t-cap w" style="--sw:455px"><span class="w" style="--sw:170px">{title}</span></span>
</footer>
</div>
<div class="lightbox" hidden><button class="lb-close" aria-label="Close">Close</button><figure><img alt=""><figcaption></figcaption></figure><span class="lb-count"></span></div>
<script src="../js/main.js"></script>
</body></html>"""
    os.makedirs(os.path.join(ROOT, "projects"), exist_ok=True)
    open(os.path.join(ROOT, "projects", f"{p['slug']}.html"), "w").write(page)


def build_project(i, p):
    if p.get("template"):
        return build_template_project(i, p)
    prefix = "../"
    SCALE[0] = p.get("scale", 1.0)
    n = len(PROJECTS)
    prev_p = PROJECTS[(i - 2) % n]
    next_p = PROJECTS[i % n]
    meta = "".join(f'<div class="{"long" if len(v) > 40 else ""}"><dt>{e(k)}</dt><dd>{e(v)}</dd></div>' for k, v in p["meta"])

    chapters = []
    for ci, ch in enumerate(p["chapters"], 1):
        items = ch.get("media", [])
        layout = ch.get("layout", "split" if items else "wide")
        if layout not in {"split", "wide", "gallery"}:
            raise ValueError(f"Unknown chapter layout: {layout}")
        cls = f"{layout}-ch" + (" spread-ch" if layout == "split" and items else "")
        body = f'<div class="ch-body">{blocks(ch["blocks"], prefix)}</div>' if ch.get("blocks") else ""
        main = ""
        if ch.get("title") or body or items:
            main = f"""<div class="ch-main">
  <div class="ch-text">
    {f'<h2>{e(ch["title"])}</h2>' if ch.get("title") else ""}
    {body}
  </div>"""
        chapters.append(f"""<section class="chapter {cls}" id="c{ci}">
  {main}
  {'<div class="ch-media">' + media(items, prefix, p['full_title']) + '</div>' if items else ''}
  {'</div>' if main else ''}
  {mods(ch['mods'], prefix, p['full_title']) if ch.get('mods') else ''}
</section>""")

    gallery = ""
    if p.get("layout") == "gallery":
        photos = "".join(figure(f, "*" if star else "", prefix, p["full_title"])
                         for r in p["gallery"] for f, star in r)
        gallery = '<section class="gallery"><div class="photo-grid">' + photos + '</div>' + (f'<p class="note">{e(p["footnote"])}</p>' if p.get("footnote") else "") + "</section>"

    page = head(f"{p['full_title']} — {SITE['name']}", prefix, p["lede"]) + f"""<body class="project {e(p['slug'])}">
<div class="sheet">
{runhead(prefix, e(p['full_title']))}
<main>
  <header class="p-head grid">
    <h1>{e(p['full_title'])}</h1>
    <p class="p-lede">{e(p['lede'])}</p>
    {'<dl class="meta">' + meta + '</dl>' if meta else ''}
  </header>
  {gallery}
  {''.join(chapters)}
  <section class="chapter text-ch explore">
    <div class="ch-main"><div class="ch-text">
      <h2>What I’d explore next</h2>
      <div class="ch-body"><p class="todo">[1–2 lines: the open question this project left you with, and how you’d pursue it as research.]</p></div>
    </div></div>
  </section>
  <nav class="pn grid" aria-label="Project navigation">
    <a class="prev" href="{prev_p['slug']}.html"><span class="cta">Previous</span>{e(prev_p['full_title'])}</a>
    <a class="next" href="{next_p['slug']}.html"><span class="cta">Next</span>{e(next_p['full_title'])}</a>
  </nav>
</main>
{runfoot(e(p['full_title']))}
</div>
<script src="../js/main.js"></script>
</body></html>"""
    os.makedirs(os.path.join(ROOT, "projects"), exist_ok=True)
    open(os.path.join(ROOT, "projects", f"{p['slug']}.html"), "w").write(page)


if __name__ == "__main__":
    build_index()
    for i, p in enumerate(PROJECTS, 1):
        build_project(i, p)
    used = set(_dims)
    unused = sorted(set(f for f in os.listdir(IMG_DIR) if f.endswith(".png")) - used)
    print(f"built index + {len(PROJECTS)} projects; {len(used)} images used")
    if unused:
        print("unused images:", ", ".join(unused))
