#!/usr/bin/env python3
"""Static site generator for the portfolio. Run: python3 build.py

Builds index.html and projects/*.html.
layout.json, written by the local grid editor (serve.py), overrides where blocks sit on the grid."""
import html
import json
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


CRITIC = re.compile(r"\{\+\+(.*?)\+\+\}|\{--(.*?)--\}|\{~~(.*?)~>(.*?)~~\}", re.S)


def orig(s):
    # content.py marks proposed edits with CriticMarkup; the build keeps the deck's wording
    return CRITIC.sub(lambda m: m.group(2) if m.group(2) is not None else (m.group(3) or ""), s)


def e(s):
    return html.escape(orig(s), quote=True)


# ---------- grid editor overrides (serve.py writes layout.json; build.py bakes it into the pages) ----------
# layout.json: {page: {block key: {"col": "3 / 11", "mt": 24, "role": "beside" | "below", "join": true}}}
# page is "index" or a project slug. Every movable block carries data-k="<block key>".
# "join" sits on the first block of a unit (its head) and merges that unit into the one above it in the chapter,
# so its blocks can share a row with the blocks there (rows() below).
LAYOUT_FILE = os.path.join(ROOT, "layout.json")
KEY_OK = re.compile(r"^[a-z0-9][a-z0-9:._-]*$")
COL_OK = re.compile(r"^-?\d{1,2} / -?\d{1,2}$")
TAGS = re.compile(r"<[^>]+>")
PAGE = [""]
SEEN = {}


def load_layout():
    if not os.path.exists(LAYOUT_FILE):
        return {}
    with open(LAYOUT_FILE) as fh:
        return json.load(fh)


LAYOUT = load_layout()


def set_page(slug_):
    PAGE[0] = slug_
    SEEN.clear()


def slug(s, words=6):
    w = re.findall(r"[a-z0-9]+", html.unescape(TAGS.sub(" ", s)).lower())
    return "-".join(w[:words])[:48] or "x"


def block_key(name):
    # stable and unique on the page: text by its first words, images by file name
    name = re.sub(r"[^a-z0-9:._-]+", "-", name.lower())
    SEEN[name] = SEEN.get(name, 0) + 1
    return name if SEEN[name] == 1 else f"{name}-{SEEN[name]}"


def dk(key):
    return f' data-k="{key}"'


def ov(key):
    return LAYOUT.get(PAGE[0], {}).get(key, {})


def layout_css():
    # desktop only: below 901px every block keeps the stacked phone layout
    rules = []
    for key, o in sorted(LAYOUT.get(PAGE[0], {}).items()):
        d = []
        if COL_OK.match(str(o.get("col", ""))):
            d += [f"grid-column:{o['col']}!important", "max-width:none!important"]
        if type(o.get("mt")) is int and o["mt"]:
            d.append(f"margin-top:{o['mt']}px!important")
        if d and KEY_OK.match(key):
            rules.append(f'[data-k="{key}"]{{{";".join(d)}}}')
    return f'<style id="layout">@media (min-width:901px){{{"".join(rules)}}}</style>\n' if rules else ""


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


def row(items, prefix, alt, gcap=None, span=None, native=False, width=None, gap=12, hmax=None):
    # equal-height row: flex-grow = aspect ratio, so nothing is cropped or distorted.
    # native=True keeps pieces exported from one slide at their shared scale instead (flex-grow = pixel width).
    # hmax caps how tall the row may render (project pages), so a row never turns into a poster.
    hmin = min(dims(f)[1] for f, _ in items)
    gaps = gap * (len(items) - 1)
    total = (sum(dims(f)[0] for f, _ in items) if native else sum(ratio(f) for f, _ in items) * hmin) + gaps
    if hmax:
        cap = (sum(dims(f)[0] for f, _ in items) * hmax / max(dims(f)[1] for f, _ in items) if native
               else sum(ratio(f) for f, _ in items) * hmax) + gaps
        total = min(total, cap)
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


def legend(logo, name, items, prefix, cls=""):
    # Figma icon legends (icon + label) set as text, so the labels stay live and on the grid
    lg = icon(logo, prefix) if logo else ""
    lis = "".join(f'<li><span class="ic-slot">{icon(ic, prefix)}</span><span>{e(t)}</span></li>' for ic, t in items)
    return f'<div class="legend{cls}"><p class="lg-h">{lg}<b>{e(name)}</b></p><ul>{lis}</ul></div>'


# ---------- project pages: text on columns 1-6; images by role ----------
# Images play one of two roles:
#   companion: a film still, photo, sketch, doodle or reference that illustrates the sentence beside it.
#              It sits next to its text (columns 8-12) at a modest size.
#   work:      screens, final designs, research artefacts and finished pieces, i.e. the evidence.
#              It goes under its text on its own span, so sizes vary down the page.
HMAX = 560   # tallest a row of project images may render
WIDE = 2.25  # a lone work image wider than this takes the full sheet by default
STRIP = 7.0  # rows of very wide strips stack instead of shrinking side by side

COMPANION = {
    # Spark: film stills, the inquiry photo, the lab setup, reference games, small inline diagrams
    "spark-parasite.png", "spark-inquiry-photo.png", "spark-learning-loop.png", "spark-clip-a.png",
    "spark-clip-b.png", "spark-eyetracking-setup.png", "spark-fgd.png", "spark-gamification.png",
    "spark-learning-comparison.png",
    # Shower Debate: the illustration, the survey sketch and the hand-drawn wiring doodles
    "sh-heads.png", "sh-photo.png", "sh-pair-a.png", "sh-pair-b.png",
}

# Work placement as grid-column start / end. Anything unlisted falls back to its shape (see place()).
AT = {
    # spark
    "spark-venn.png": "1 / -1", "spark-subtitle-stats.png": "4 / 13", "spark-worksheets.png": "1 / 9",
    "spark-heatmaps.png": "1 / -1", "spark-series-still.png": "1 / -1", "spark-zine.png": "1 / -1",
    "spark-extension.png": "1 / -1",
    # previewer
    "prev-context.png": "1 / 9", "prev-before.png": "1 / 10", "prev-early.png": "1 / -1",
    "prev-header.png": "3 / 13", "prev-final-ppt.png": "1 / -1", "prev-final-numbered.png": "1 / 11",
    # copilot
    "cop-mvp.png": "1 / 9", "cop-prompt-slides.png": "1 / 8", "cop-final-panel.png": "1 / 11",
    "cop-flow-suggested.png": "3 / 13", "cop-scaling.png": "1 / -1",
    # borrowed light (the artist references carry long captions, so they get room under the text)
    "lamp-01.png": "1 / 10", "lamp-19.png": "1 / -1", "lamp-07.png": "3 / 13", "lamp-08.png": "1 / -1", "lamp-10.png": "1 / 11",
    "lamp-parts.png": "1 / -1", "lamp-15.png": "1 / -1",
    # shower debate
    "sh-shot-4.png": "1 / 9", "sh-shot-3.png": "1 / -1", "sh-shot-1.png": "5 / 13", "sh-frame.png": "1 / 8",
    "sh-comeback-1.png": "1 / 10", "sh-comeback-2.png": "1 / 10",
    # text tone tax
    "tt-output-wide.png": "1 / -1", "tt-exp-1.png": "1 / 10", "tt-pipeline.png": "1 / 11",
    "tt-type-grid.png": "3 / 13", "tt-phone.png": "7 / 13", "tt-final.png": "1 / -1",
}

# Photography: equal-height rows on varied spans (files, grid-column)
PHOTO_ROWS = [(["photo-02.png", "photo-01.png"], "1 / -1"), (["photo-09.png"], "4 / 13"),
              (["photo-08.png", "photo-04.png", "photo-10.png"], "1 / 11"), (["photo-05.png", "photo-06.png"], "3 / 13"),
              (["photo-03.png", "photo-07.png"], "1 / -1")]


def p_row(items, prefix, alt, gcap=None, native=False):
    if not native and sum(ratio(f) for f, _ in items) > STRIP:
        return "".join(figure(f, cap, prefix, alt) for f, cap in items) + caption(gcap)
    return row(items, prefix, alt, gcap, native=native, gap=20, hmax=HMAX)


def p_media(items, prefix, alt):
    out = []
    for it in items:
        if it[0] == "img":
            out.append(figure(it[1], it[2], prefix, alt))
        elif it[0] == "row":
            out.append(p_row(it[1], prefix, alt, it[2] if len(it) > 2 else None, native=len(it) > 3 and it[3] == "native"))
        elif it[0] == "cols":
            out.append(cols(it[1], prefix, alt))
        elif it[0] == "legend":
            out.append(legend(it[1], it[2], it[3], prefix))
        else:
            raise ValueError(f"Unknown media type: {it[0]}")
    return "".join(out)


def files_of(it):
    if it[0] == "img":
        return [it[1]]
    if it[0] == "row":
        return [f for f, _ in it[1]]
    if it[0] == "cols":
        return [x[0] if x[0] != "row" else x[1][0][0] for c in it[1] for x in c]
    return []


def is_companion(it):
    fs = files_of(it)
    return bool(fs) and all(f in COMPANION for f in fs)


def item_key(it):
    fs = files_of(it)
    return block_key("i:" + (fs[0] if fs else "legend-" + slug(it[2] if it[0] == "legend" else it[0])))


def is_beside(it, key):
    # the editor can send an image beside its text or under it; otherwise COMPANION decides
    role = ov(key).get("role")
    return role == "beside" if role in ("beside", "below") else is_companion(it)


def place(it):
    fs = files_of(it)
    if fs and fs[0] in AT:
        return AT[fs[0]]
    if it[0] == "legend":
        return "1 / 9"
    if it[0] == "img":
        r = ratio(it[1])
        return "1 / 8" if r < 1.05 else ("1 / -1" if r > WIDE else "1 / 11")
    return "1 / -1"


def many_cards(bs):
    return any(b[0] == "cards" and sum(1 for c in b[1] if c[0]) >= 4 for b in bs)


def tx(parts, wide=False, key=None):
    key = key or block_key("t:" + slug(parts))
    return f'<div class="tx ch-body{" wide" if wide else ""}"{dk(key)}>{parts}</div>'


def text_cell(c, prefix):
    title = f"<h3>{e(c[2])}</h3>" if c[2] else ""
    return title + blocks(c[3], prefix)


UNIT = re.compile(r"\x00([a-z]+)\x01(.*?)\x02", re.S)
FIRST_K = re.compile(r' data-k="([^"]+)"')


def u(kind, inner):
    # a unit, marked up by rows() once the units around it are known
    return f"\x00{kind}\x01{inner}\x02"


def rows(units):
    # each unit is a row of the grid; one the editor joined to the unit above merges into it, keeping that unit's kind
    out = []
    for kind, inner in UNIT.findall(units):
        m = FIRST_K.search(inner)
        head = m.group(1) if m else ""
        if out and head and ov(head).get("join") is True:
            out[-1][2] += FIRST_K.sub(lambda k: f'{k.group(0)} data-joined="{head}"', inner)
        else:
            out.append([kind, head, inner])
    return "".join(f'<div class="u {kind}"' + (f' data-head="{head}"' if head else "") + f">{inner}</div>"
                   for kind, head, inner in out)


def work(pieces):
    # pieces: [(html, grid-column, key)], each on its own line of the grid
    return "".join(u("work", f'<div class="vx" style="grid-column:{at}"{dk(key)} data-role="below" data-items="{key}">{h}</div>')
                   for h, at, key in pieces)


def side_vx(comp, key, broad=False):
    # one column of companions; data-items lists the images so the editor can send them all under the text
    items = " ".join(c[2] for c in comp)
    return (f'<div class="vx{" broad" if broad else ""}"{dk(key)} data-role="beside" data-items="{items}">'
            + "".join(c[0] for c in comp) + "</div>")


def beside(text_html, comp, broad=False):
    key = block_key("t:" + slug(text_html))
    return u("side", tx(text_html, key=key) + side_vx(comp, "b:" + key[2:], broad))


def compose(text_html, comp, pieces, wide_text=False):
    # comp: [(html, n_images, key)] companions; pieces: [(html, grid-column, key)] work
    out = ""
    if text_html and comp:
        out += beside(text_html, comp, broad=sum(c[1] for c in comp) >= 3)
    elif text_html:
        out += u("text", tx(text_html, wide_text))
    elif comp:
        out += u("side", side_vx(comp, block_key("b:" + comp[0][2][2:])))
    return out + work(pieces)


def split_items(items, prefix, alt):
    comp, pieces = [], []
    for it in items:
        h = p_media([it], prefix, alt)
        key = item_key(it)
        if is_beside(it, key):
            comp.append((h, len(files_of(it)), key))
        else:
            pieces.append((h, place(it), key))
    return comp, pieces


def mod_units(m, prefix, alt):
    # the deck placed cells on arbitrary columns; here text keeps one axis and images follow their role
    cells = m[1]
    texts = [c for c in cells if c[0] == "text"]
    vis = [c for c in cells if c[0] not in ("text", "step")]
    steps = [c for c in cells if c[0] == "step"]
    if steps:
        return u("text", tx('<ol class="steps">' + "".join(f"<li>{e(c[3])}</li>" for c in steps) + "</ol>"))
    if not vis:
        wide = any(many_cards(c[3]) for c in texts)
        return u("text", tx("".join(f'<div class="tc">{text_cell(c, prefix)}</div>' for c in texts), wide))
    kinds = [c[0] for c in cells]
    if len(cells) == 4 and kinds[1] == "fig" and kinds[3] == "fig" and kinds[0] in ("text", "legend") and kinds[2] in ("text", "legend"):
        colz = []
        for side, (a, b) in zip(("pc-l", "pc-r"), (cells[0:2], cells[2:4])):
            top = text_cell(a, prefix) if a[0] == "text" else legend(a[2][0], a[2][1], a[3], prefix)
            sc = b[4] if len(b) > 4 else None
            fig = f'<figure class="fig">{img_tag(b[2], prefix, alt or cap_text(b[3]), scale=sc)}{caption(b[3])}</figure>'
            colz.append(f'<div class="pc {side}"{dk(block_key("c:" + b[2]))}><div class="ch-body">{top}</div>{fig}</div>')
        return u("pair", "".join(colz))
    text_html = "".join(f'<div class="tc">{text_cell(c, prefix)}</div>' for c in texts)
    if len(vis) >= 2 and all(c[0] == "fig" for c in vis):
        items = [("row", [(c[2], c[3]) for c in vis])]
    else:
        items = []
        for c in vis:
            if c[0] == "fig":
                items.append(("img", c[2], c[3]) + ((c[4],) if len(c) > 4 else ()))
            elif c[0] == "legend":
                items.append(("legend", c[2][0], c[2][1], c[3]))
            elif c[0] == "media":
                items += c[2]
            else:
                raise ValueError(f"Unknown cell type: {c[0]}")
    comp, pieces = [], []
    for it in items:
        if it[0] == "img" and len(it) > 3:
            h = f'<figure class="fig">{img_tag(it[1], prefix, alt or cap_text(it[2]), scale=it[3])}{caption(it[2])}</figure>'
        else:
            h = p_media([it], prefix, alt)
        key = item_key(it)
        if is_beside(it, key):
            comp.append((h, len(files_of(it)), key))
        else:
            pieces.append((h, place(it), key))
    return compose(text_html, comp, pieces)


def chapter(ci, ch, prefix, alt):
    items = ch.get("media", [])
    layout = ch.get("layout", "split" if items else "wide")
    if layout not in {"split", "wide", "gallery", "movement"}:
        raise ValueError(f"Unknown chapter layout: {layout}")
    text_html = blocks(ch["blocks"], prefix) if ch.get("blocks") else ""
    h2_class = ' class="t-h2"' if layout == "movement" else ""
    h2 = f'<h2{h2_class}{dk(block_key("h:" + slug(e(ch["title"]))))}>{e(ch["title"])}</h2>' if ch.get("title") else ""
    if layout == "movement":
        if len(ch.get("blocks", [])) != 4 or len(items) != 1 or items[0][0] != "cols":
            raise ValueError("Movement layout needs opening copy, materials, reflection copy, and a columns gallery")
        intro, label, materials, reflection = ch["blocks"]
        if [b[0] for b in ch["blocks"]] != ["p", "p", "p", "p-bold"]:
            raise ValueError("Movement layout needs three paragraphs and one bold-emphasis paragraph")
        cols_html = p_media(items, prefix, alt)
        return f'''<section class="chapter calder-movement" id="c{ci}">
  <div class="calder-movement-layout">
    <div class="calder-movement-copy">{h2}
      <div class="calder-movement-body">
        <div class="calder-movement-opening">{blocks([intro], prefix)}
          <div class="calder-movement-materials">{blocks([label, materials], prefix)}</div>
        </div>
        <div class="calder-movement-reflection">{blocks([reflection], prefix)}</div>
      </div>
    </div>
    <div class="calder-movement-gallery">{cols_html}</div>
  </div>
</section>'''
    comp, pieces = split_items(items, prefix, alt)
    units = [compose(text_html, comp, pieces)]
    for m in ch.get("mods", []):
        units.append(mod_units(m, prefix, alt))
    return f'<section class="chapter" id="c{ci}">{h2}{rows("".join(units))}</section>'


def photo_rows(p, prefix):
    stars = {f: s for r in p["gallery"] for f, s in r}
    listed = [f for fs, _ in PHOTO_ROWS for f in fs]
    if sorted(listed) != sorted(stars):
        raise ValueError("PHOTO_ROWS must list every gallery photo exactly once")
    return "".join(f'<div class="g" style="grid-column:{at}"{dk(block_key("i:" + fs[0]))}>'
                   + row([(f, "*" if stars[f] else "") for f in fs], prefix, p["full_title"], gap=20, hmax=HMAX * 1.25)
                   + "</div>" for fs, at in PHOTO_ROWS)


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
        elif k == "p-bold":
            out.append(f"<p>{e(b[1])}<b>{e(b[2])}</b>{e(b[3])}</p>")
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
{layout_css()}</head>
"""


def runhead(prefix):
    return f"""<header class="run">
  <a class="r1" href="{prefix}index.html">{e(SITE['name'])}</a>
  <nav class="r4"><a href="{prefix}index.html#index">Projects</a></nav>
</header>"""


def site_footer(prefix):
    email = f'<a class="footer-email" href="mailto:{e(SITE["email"])}">Email</a>' if SITE.get("email") else '<span class="footer-email">Email</span>'
    linkedin = f'<a class="footer-linkedin" href="{e(SITE["linkedin_url"])}">LinkedIn</a>' if SITE.get("linkedin_url") else '<span class="footer-linkedin">LinkedIn</span>'
    return f"""<footer class="site-footer">
  <nav class="site-footer-links" aria-label="Footer links">
    <a class="footer-home" href="{prefix}index.html">Home</a>
    {email}
    {linkedin}
  </nav>
</footer>"""


def project_navigation(previous, following):
    return f"""<nav class="pn" aria-label="Project navigation">
  <a class="prev" rel="prev" href="{e(previous['slug'])}.html">
    <span class="pn-arrow" aria-hidden="true">←</span>
    <span class="pn-copy"><span class="pn-label">Previous project</span><span class="pn-title">{e(previous['full_title'])}</span></span>
  </a>
  <a class="next" rel="next" href="{e(following['slug'])}.html">
    <span class="pn-copy"><span class="pn-label">Next project</span><span class="pn-title">{e(following['full_title'])}</span></span>
    <span class="pn-arrow" aria-hidden="true">→</span>
  </a>
</nav>"""


def runfoot(prefix):
    return f"""{site_footer(prefix)}
<div class="lightbox" hidden><button class="lb-close" aria-label="Close">Close</button><figure><img alt=""><figcaption></figcaption></figure><span class="lb-count"></span></div>"""


def sector(p):
    return dict(p["meta"]).get("Sector", "—")


def build_index():
    # built exactly to the Figma frame "Index" (node 101:2613); see templates/index.html
    with open(os.path.join(TEMPLATE_DIR, "index.html")) as fh:
        body = fh.read()
    check_template_assets("index.html", body, prefix="")
    name = e(SITE['name'])
    page = head(f"{SITE['name']} — {SITE['title']}", "", f"{SITE['title']} by {SITE['name']}") + f"""<body class="home sp-page hm-page">
<div class="sp-sheet">
<header class="sp-head">
  <a class="t-ui" href="index.html">{name}</a>
  <nav class="sp-row"><a class="t-ui" href="#index">Projects</a></nav>
</header>
{body}
{site_footer("")}
</div>
<script src="js/main.js"></script>
</body></html>"""
    open(os.path.join(ROOT, "index.html"), "w").write(page)


TEMPLATE_DIR = os.path.join(ROOT, "templates")


def check_template_assets(name, body, prefix="../"):
    # every image in an exact-build template must exist and be a 2x export of its CSS slot (never upscaled)
    for src, w, h in re.findall(r'<img[^>]*?src="' + re.escape(prefix) + r'(assets/img/[^"]+)"[^>]*?width="(\d+)" height="(\d+)"', body):
        f = src[len("assets/img/"):]
        nw, nh = dims(f)
        if nw < 2 * int(w) or abs(nw / nh - int(w) / int(h)) > 0.01:
            raise ValueError(f"{name}: {f} is {nw}x{nh}, slot {w}x{h} needs a 2x export")
    for src in re.findall(r'src="' + re.escape(prefix) + r'(assets/icons/[^"]+)"', body):
        if not os.path.exists(os.path.join(ROOT, src)):
            raise ValueError(f"{name}: missing {src}")


def project_demo(p):
    if not p.get("demo_url"):
        return ""
    demo_url = e(p["demo_url"])
    demo_title = e(f"{p['full_title']} live demo")
    demo_link_label = e(p.get("demo_link_label", "Open demo in a new tab"))
    allow = "autoplay; fullscreen" + ("; clipboard-write" if p.get("demo_clipboard") else "")
    player = f"""<iframe src="{demo_url}" title="{demo_title}" loading="lazy"
              allow="{allow}"></iframe>"""
    link = f'<figcaption><a href="{demo_url}" target="_blank" rel="noopener">{demo_link_label}</a></figcaption>'
    first, second = (link, player) if p.get("demo_link_above") else (player, link)
    return f"""
    <figure class="project-demo">
      {first}
      {second}
    </figure>"""


def build_template_project(i, p):
    # pages with a "template" are built exactly to a Figma frame; only the shared chrome comes from here
    prefix = "../"
    previous_p = PROJECTS[(i - 2) % len(PROJECTS)]
    next_p = PROJECTS[i % len(PROJECTS)]
    with open(os.path.join(TEMPLATE_DIR, p["template"])) as fh:
        body = fh.read()
    body = (body.replace("{{prefix}}", prefix)
            .replace("{{project_navigation}}", project_navigation(previous_p, next_p))
            .replace("{{lede}}", e(p["lede"]))
            .replace("{{project_demo}}", project_demo(p)))
    check_template_assets(p["template"], body)
    page = head(f"{p['full_title']} — {SITE['name']}", prefix, p["lede"]) + f"""<body class="project {e(p['slug'])} sp-page">
<div class="sp-sheet">
<header class="sp-head">
  <a class="t-ui" href="{prefix}index.html">{e(SITE['name'])}</a>
  <nav class="sp-row"><a class="t-ui" href="{prefix}index.html#index">Projects</a></nav>
</header>
{body}
{site_footer(prefix)}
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
    set_page(p["slug"])
    n = len(PROJECTS)
    prev_p = PROJECTS[(i - 2) % n]
    next_p = PROJECTS[i % n]
    facts = "".join(f"<dt>{e(k)}</dt><dd>{e(v)}</dd>" for k, v in p["meta"])
    chapters = [chapter(ci, ch, prefix, p["full_title"]) for ci, ch in enumerate(p["chapters"], 1)]
    demo = project_demo(p)
    demo_header = "" if p.get("demo_after_chapters") else demo
    demo_after_chapters = f"  {demo.strip()}" if p.get("demo_after_chapters") else ""
    chapter_suffix = f"\n{demo_after_chapters}" if demo_after_chapters else ""

    gallery = ""
    if p.get("layout") == "gallery":
        note = f'<p class="note">{e(p["footnote"])}</p>' if p.get("footnote") else ""
        gallery = '<section class="gallery">' + photo_rows(p, prefix) + note + "</section>"
    gallery_block = f"  {gallery}" if gallery else ("  " if not p.get("demo_after_chapters") else "")
    explore = rows(u("text", tx('<p class="todo">[1–2 lines: the open question this project left you with, and how you’d pursue it as research.]</p>')))

    page = head(f"{p['full_title']} — {SITE['name']}", prefix, p["lede"]) + f"""<body class="project {e(p['slug'])}" data-page="{e(p['slug'])}">
<div class="sheet">
{runhead(prefix)}
<main>
  <header class="p-head">
    <h1 data-k="title">{e(p['full_title'])}</h1>
    <p class="p-lede" data-k="lede">{e(p['lede'])}</p>
    {'<dl class="facts" data-k="facts">' + facts + '</dl>' if facts else ''}{demo_header}
  </header>
{gallery_block}
  {''.join(chapters)}{chapter_suffix}
  <section class="chapter explore">
    <h2 data-k="h:explore">What I’d explore next</h2>
    {explore}
  </section>
  {project_navigation(prev_p, next_p)}
</main>
{runfoot(prefix)}
</div>
<script src="../js/main.js"></script>
</body></html>"""
    assert "\x00" not in page and "\x02" not in page, f"{p['slug']}: a unit was never laid out by rows()"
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
