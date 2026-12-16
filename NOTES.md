# Portfolio v1: review notes

The copy is taken verbatim from the Figma deck (`riri – creative compute`, page "fins"). I chose which passages to include but didn't rewrite any of them. These are the things you should look at.

## How to edit and preview

- All copy, metadata and image placement live in `content.py`. Edit it, then run `python3 build.py` to regenerate `index.html` and `projects/*.html`.
- To preview, run `python3 -m http.server 8765` in this folder and open http://127.0.0.1:8765/
- Images are in `assets/img/`. They're PNG exports from Figma at 2×/3×. None are cropped or stretched. They only ever scale down proportionally, and no image is shown larger than its native size.
- Keyboard shortcuts on project pages: `[` and `]` go to the previous/next project. In the lightbox, `←` and `→` move between images and `Esc` closes it.

## Icons from Figma

The 19 icons that sit beside copy in the deck are in `assets/icons/` as SVG. They're attached in `content.py` (as the first item of a list entry, the third item of a `cards` entry, or the third item of a `lead`). Each one is shown at its native size, in its Figma colour.

- **Spark**: its icons now live in `assets/icons/spark/` (see "Spark: exact Figma build" below).
- **Copilot review**: the three key-insight cards.
- Most of them are SF Symbols set as glyphs in the deck. They were exported from Figma as outlined SVG paths, and only the slide/card background rects in each export were removed. The quote icon is rotated 180° in Figma, so the site rotates it too.
- Icons inside product mockups (chevrons, app logos, Fluent/Material UI icons) are already part of the exported screenshots, so they weren't extracted.
- SF Symbols are Apple's. If the site is hosted publicly, check that their use fits Apple's SF Symbols licence.

## Missing content (needed before sharing)

1. **About / bio.** Not in the deck. The home page shows a visible `[About …]` placeholder.
2. **Contact.** Email, CV link, LinkedIn/Are.na/GitHub, and so on. There's a placeholder on the home page.
3. **Statement or "why Media Lab" line.** The hero currently shows only your name and portrait. For Media Lab, a one-line research interest (e.g. how you connect perception, material and computation) would frame everything else.
4. **Scripts** has no Duration, Type, Sector or Year in the deck, so it shows "—".
5. **Photography** has no Year or Sector, so it shows "—".
6. **Years on the index** were derived from your durations: Spark 2023–24, everything else 2026. Please confirm.

## Media Lab placeholders (added, need your copy)

- **Research statement** under your name on the home page.
- **"What I’d explore next"** at the end of every project page (the heading is mine; rename if you like).
- Each index row now shows the project's own lede/question, verbatim, so the index reads as a list of inquiries.

## Missing segues and storytelling gaps

- **No transitions between projects.** Each page ends with plain Previous / Next links. A sentence linking projects would help, e.g. Borrowed Light → Scripts, both lamps about light and making.
- **Spark** jumps from "Focus Group Discussions" to "Narrative-based gamification" with no line explaining why gamification follows from the findings.
- **Copilot review** has no outcome or impact line (shipped? metrics?). Previewer has one ("Reaching 300K monthly users…"), which reads well; consider pulling it up into the project header.
- **Borrowed Light**'s final chapter is titled "Borrowed Light" with "Reflections:". A photo of the finished lamp switched on would make a strong closer; check whether the last image is the right one.
- **Shower debate**, **Text tone tax** and **Calder mobiles** are personal or experimental. For Media Lab, a short "what I'd explore next" per project would show research intent. That needs new copy from you.
- **Calder mobiles**: the "Video" link goes to Google Drive (`drive.google.com/file/d/1SZMJq…`). Make sure it's shared publicly, or embed the video.

## Media that could not be carried over

- **Spark (slide 101)** has embedded video/media reactions in Figma. Only stills were exported. Add the video files if you have them.
- **Text tone tax** has animated nodes. Only stills were exported. A screen recording of the p5.js output would be much stronger.
- **Spark "Daily challenges"**: a small dot overlay that sat on top of the two cards didn't come through when the pieces were exported separately.

## Captions moved out of images (please verify)

Text that was baked into images (labels, pros/cons, step names) has been removed from the exports and set as HTML captions in the site font. The wording is unchanged.

- **Spark**:
  - The 13 app assets from slide 101 are separate images, grouped into five related flows with source captions.
  - Clip stills, the worksheets, the zine and the recall test each have their own caption.
  - The three heat-map panels are labelled "Lowest / Highest proficiency — Heat map / Gaze map".
  - "Clip selection", "Eye tracking setup" and "Test exercises + interview" are now small subheads above their paragraphs.
  - The duplicate "larger ripples = higher use in context" caption was dropped, because the legend is already inside the diagram.
- **Previewer audit**: the PowerPoint and GSlides phones are shown at the same scale, each with its pros/cons list as a caption.
- **Copilot explorations**: the three exploration panels carry their "Con:" notes as captions. The MVP and prompt images no longer repeat the chapter heading.
- **Shower debate**: the two sketches share the caption "the character looking sideways…".
- **Case:** labels that were set in ALL CAPS in Figma (e.g. "OPT-IN REVIEWING EDITS") are shown in sentence case. The words are unchanged; only the case differs.

## Captions I matched by position (please verify)

- **Borrowed Light**: captions on lamp-01…19 were matched to images by their position on the slide.
- **Scripts**: captions such as "Trying ink on lampshades", "Using origami…", "Exploring different paper textures…" and "Rapid prototype…" were matched by position.

## Chapter headings I added (the slide had no heading)

These are site structure, not your copy. Rename or approve them:

- Spark: "The learning ecosystem"
- Previewer: "Language and accessibility"
- Copilot review: "Testing two models of control"
- Borrowed Light: "Inspiration", "Finding the phenomenon", "Making"
- Scripts: "The scroll is the lamp"
- Text tone tax: "The pipeline", "Making it readable"
- Calder mobiles: "Movement"

## Copy typos (kept verbatim, fix in `content.py` if you want)

- "Academic(Solo)": missing space
- "and and situated"
- "an focused"
- "alot"
- "a way to balancing"
- "keyboard accessibility friendly"
- "Voice-control order and and"
- "reverse unwanted any changes"
- "without needed a prompt"
- "drumroll-like"
- "few of iterations"

## Figma housekeeping

- There's a **hidden** text layer starting "Having understood…" in the deck. It isn't visible and isn't used, but you may want to delete it.

## Technical to-dos for later

- **Mobile layout** uses a linear reading order, responsive insight groups and reflowing image galleries.
- **Weight**: about 63 MB of PNG. Converting to WebP/AVIF with `srcset` before hosting would cut this a lot without visible loss.
- **Hosting**: it's a plain static site, so GitHub Pages, Netlify or Vercel all work as-is.
- **Type:** bundled Switzer, with 12px captions/meta, 15px body, 21px leads, 28px chapter headings and 36px page titles. Edit the size tokens in `css/style.css`.
- **Layout:** a 12-column Swiss grid with 20px gutters.
  - Chapters use authored narrative spreads, full-width plates and galleries, as described below.
  - Image groups follow their native proportions rather than automatically guessing their column spans.
  - No left rail. The running header shows the project, and Previous/Next links sit at the end of each page.

## Curation pass (grid modules, Switzer, heuristics)

**Layout**
- Project pages now use editorial rows ("mods") on the 12-column grid. Text sits beside the plate it explains instead of stacking down one column.
- Spacing and headings separate chapters, without numbering or divider rules. Chapter titles are 28px, leads 21px and body 15px, so the three levels read as distinct.
- The home page "selected works" use one consistent layout: text on the left, images on the right.
- "View project", "Previous" and "Next" are outlined navigation links without arrows.

**Figma exports**
- Annotated phones and screens were exported together with their callouts: Previewer audit and final plates, the Copilot final panel and the clarify/follow-up phones, the Borrowed Light parts photo, and the Spark app collage.
- Headings, key insights, legends and numbered notes are now live HTML.
- Labels whose formatting depends on Figma stay inside the images. They're kept for now to revisit later.

**Scale**
- Images can fill their curated grid slots up to the native export resolution. Mixed-aspect rows use aspect-ratio weights for a shared image height; they are never cropped or stretched.

**Editorial layouts**
- `layout` on a chapter selects `split` (supporting media beside the narrative), `wide` (a short introduction followed by full-width plates), or `gallery` (a compact introduction beside a larger image grid). Without an explicit layout, chapters with media use `split`; text-only chapters use `wide`.
- `mods` still names cells on the 12-column grid. A `media` cell can contain proportional rows or `cols` of stacked images. The `insights` modifier gives groups of three, four or six findings the full width instead of nesting them into the text column.
- Research plates, interface comparisons, material studies and photography now use different compositions. On smaller screens the modules reflow in document order, and insight groups reduce from three/four columns to two and then one.

**Retired images**
- Images that are no longer used were moved to `assets/_retired/`. Nothing was deleted.

**Font**
- Switzer (Fontshare, free licence that allows web use) is bundled as woff2 in `assets/fonts/`, in Light, Regular, Italic, Medium, Semibold and Bold (Bold is used only by the Spark and home pages). The Google Fonts link was removed.

**Still to check**
- Copilot: the "Allow Editing / Chat Only" mode-picker image is not exported.
- Copilot: the project's one-line summary on the home page and the "How might we…" line in chapter 3 are the same sentence.
- Text tone tax: the pipeline's tool list now appears only as labels inside the image.
- Borrowed Light: the 4 part callouts now live in `lamp-parts.png`. Check that the photo pairing in "Making" is right.
- "What I'd explore next" is still a placeholder on every project.

## Spark: exact Figma build

- The Spark page is built 1:1 from `riri-page` frame `101:2890`. It doesn't use the chapter generator. Its body is hand-written in `templates/spark.html`, and the Spark entry in `content.py` points to it with `"template": "spark.html"`. Title, lede and meta in `content.py` still feed the page title and description.
- Images are 2× node exports in `assets/img/spark/`, and icons are in `assets/icons/spark/`. `build.py` checks that each raster is at least 2× its slot and has the same aspect ratio.
- Blending effects:
  - The luminosity-blended icons (Contextual inquiry, Exercise outcomes) use CSS `mix-blend-mode: luminosity`.
  - COLOR_BURN layers, masks, shadows and blurs are inside the flattened 2× exports.
- Diagram labels set in SF Pro are part of their images, not live text.
- Following Figma, the page ends with a "Next" link only. There is no "Previous" link.

## Home: exact Figma build

- The home page is built 1:1 from `riri-page` frame `101:2613`. Its body is hand-written in `templates/index.html`, and `build_index()` wraps it in the same header and footer as the Spark page. Project titles, years and one-line descriptions on the home page come from the template, not from `content.py`.
- Each image is a 2× export of its Figma image node in `assets/img/home/`. Crops, rounded corners and the white rectangles covering parts of the Previewer screens are part of the exports.
- Following Figma, the old hover-preview index list and the About placeholder were removed. The "About" link goes to the intro statement and portrait.
- Two line breaks were added to match Figma's wrapping: before "Gen Z" (Spark), and a break after the dash in "dots –and" (Borrowed Light).
- `cover-portrait.png`, `spark-app.png` and `spark-extension.png` are no longer used on the site.
