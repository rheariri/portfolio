# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Users

Primary: MIT Media Lab graduate admissions reviewers (faculty and committee) evaluating Rhea Gupta's application. They read the portfolio as evidence of how she researches, makes, and thinks across very different kinds of work. The owner is most interested in three groups: Cyborg Psychology, Tangible Media, and Critical Matter.

Current viewing priority is desktop. Tablet and mobile are deferred by the owner's decision (Dec 2026), not abandoned.

## Product Purpose

"Creative Portfolio 2026" by Rhea Gupta: a static portfolio of nine projects, built for the Media Lab application. It has to let a reviewer take in the whole range of the work and then open any single project to find the process, the artifacts, and the reasoning behind them.

## Positioning

Everything is focused on the Media Lab application and on fit with Cyborg Psychology, Tangible Media, and Critical Matter. Fit is shown through the work itself, balancing technical depth with a human-facing vision. Never paste or paraphrase the groups' own site language, and nothing "wannabe".

The owner has not written the one-line research thread. A drafted statement is allowed only as a marked edit in the owner's voice, built from what the projects actually show; the owner approves or replaces it.

## Operating Context

- Projects span academic research (Spark, IIT Guwahati), professional product design in the Microsoft ecosystem (Previewer, Copilot-assisted editing), personal making (Borrowed Light, Scripts, Calder mobiles), short personal experiments (Shower debate, Text tone tax), and travel photography.
- Static site: `content.py` holds every word, metadata field and image placement; `python3 build.py` regenerates `index.html` and `projects/*.html`. Preview with `python3 serve.py` (http://127.0.0.1:8765/), which also carries the grid editor.
- Deployed to GitHub Pages by `.github/workflows/deploy.yml` on every push to `main`.

## Capabilities and Constraints

- Two site versions, both built from `content.py` by `python3 build.py`, with an Original / Redesign switch on every page that opens the same page in the other version:
  - **Original (v1)** at the site root (`build.py`, `css/`, `js/`): the owner's preferred visual style, kept so they can return to it and improve it. Its project pages were rebuilt for readability on a strict 12-column grid with 160px margins and a 4:3 type ramp. Text runs on columns 1–6 with each heading directly over its text. Illustrative images sit beside their text, and work (screens, artefacts, finished pieces) sits under it at varied spans. Its home page keeps its original layout on the same 160px margins. A local grid editor (`python3 serve.py`) moves and resizes blocks on the 12-column grid and saves them to `layout.json`, which the build applies. It renders the original, unedited wording.
  - **Redesign (v2)** in `v2/` (`build_v2.py`, `v2/css/`, `v2/js/`): carries the marked copy edits, tags and drafts.
- Home page (v1): name, title, research statement slot, portrait, an index of all nine projects with hover/focus image preview, one spread per project, About and Contact.
- Home page (v2): name, drafted statement and portrait, then all nine projects as a three-across grid of uncropped thumbnails with title, year and tags, a theme key that highlights related projects, then About and Contact.
- Project pages: header (title, lede, metadata: Type, Sector, Duration, Team or Supervisors), chapters in `split`, `wide` or `gallery` layouts, editorial modules placed on a 12-column grid, captions, Figma icons beside copy, image lightbox (arrow keys, Esc), and previous/next project links (also `[` and `]`).
- Copy comes from the Figma deck "riri – creative compute" (page "fins"). The owner allows rephrasing and cutting, but every change stays reviewable: inserted or rephrased words are highlighted in orange and cut words are shown struck through. New writing stays close to the owner's voice: first person, plain, specific, lightly conversational.
- Every project carries thematic tags naming its topics and areas so a reviewer can see how projects relate. Tags are nuanced and AI-aware; never discipline labels such as "UX design" or "visual design".
- Images are PNG exports at 2×/3×. Never crop, stretch, or show them larger than native size.
- Bio and Contact stay visible as marked placeholders until the owner supplies them. The research statement and each project's "What I'd explore next" may be drafted as marked edits.
- Unknown metadata (some years and sectors) shows as "—".
- Chapter headings added during the build (listed in NOTES.md) still await the owner's approval.

## Brand Commitments

- Name: Rhea Gupta. Site title: "Creative Portfolio 2026".
- Owner-pinned visual direction: a brutalist web aesthetic, designed with Impeccable and design heuristics. The earlier build was driven by grid-system references and the owner judged the result haphazard. After reviewing the Redesign (v2), the owner chose to keep the Original's visual style and asked for clearer content hierarchy and typography on the project pages first. After approving the grid rebuild, the owner asked for 160px margins, a better type ramp, and images placed by role: illustrative images beside their text, serious work under it, at varied sizes so the pages don't repeat one image size.
- Keep the Switzer typeface.
- Good UX comes first. No eyebrow text, no arrows, no dividers.
- The owner rejects: the neo-brutalist toy look (bright blocks, chunky drop shadows, stickers), a deliberately broken raw-HTML look, a precious and sparse look, density that hurts reading, and gimmicky motion or interactions.
- Orange is reserved for marking copy edits.
- Redesign structure (owner's choice, Dec 2026): the category-standard researcher portfolio, played straight. Name and statement top left, portrait right, all nine projects as a three-across thumbnail grid, image-led case studies. The owner named no reference sites. The v2 home drops the hover-preview index in favour of the grid, also by the owner's choice.
- Redesign visual world (owner's steer: "alphabet storm"): type is the only material. White ground, storm-black ink, rain grey for spent (cut) words and quiet text, mist fields for mats and placeholders. Switzer at its heaviest weights stands in for the storm's condensed grotesk. The storm's single flash colour is the owner's orange edit mark. Letter motion happens at one moment and never runs while someone is reading.

## Evidence on Hand

- Nine projects in `content.py`; images in `assets/img/` (~63 MB PNG); 19 Figma icons in `assets/icons/`; portrait `assets/img/cover-portrait.png`; Switzer font files in `assets/fonts/`.
- Absent, and must not be fabricated: bio, contact details, research statement, "explore next" copy, some years and sectors, outcome metrics for Copilot review, Spark's video reactions, a recording of Text tone tax's animation.

## Product Principles

1. Evidence over claims: show the work and its process as made; never add facts, outcomes or numbers the owner has not supplied.
2. Fidelity to source: every edit visible until the owner accepts it; images whole and at their own proportions.
3. Range, then depth: a reviewer should grasp all nine projects quickly and reach the detail of any one without friction.
4. Honest gaps: missing material reads as clearly marked, never as filler.
