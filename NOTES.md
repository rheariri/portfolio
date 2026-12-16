# Portfolio v1: review notes

The copy is taken verbatim from the Figma deck (`riri – creative compute`, page "fins"). I chose which passages to include but didn't rewrite any of them. These are the things you should look at.

## Two versions: Original and Redesign

The site has two versions. The Original is the live site at the root. The Redesign is still built into `v2/` (for example `v2/index.html`), but the Original / Redesign switch was removed from every page, so nothing links to it.

- **Original** is the site's own look (Switzer, black on white): `index.html`, `projects/`, `css/style.css` and `js/main.js`, built by `build.py`. Its home page and Spark page are built exactly to their Figma frames (see "Home: exact Figma build" and "Spark: exact Figma build"). Its project pages keep the same look, wording and images, but their layout was rebuilt for readability (see "Project page layout (Original)" below). Blocks on any of its pages can be moved and resized in the browser (see "Moving and resizing blocks (grid editor)").
- **Redesign** lives in `v2/` and is built by `build_v2.py`. It's designed for desktop widths (1280px and up). Mobile and tablet haven't been designed yet.
- `python3 build.py` rebuilds both versions. `python3 build_v2.py` rebuilds only the Redesign.
- Both versions read the same `content.py`. Proposed copy edits are written there in CriticMarkup: `{++added++}`, `{--removed--}` and `{~~old~>new~~}`. The Original always shows the deck's wording.
- New drafted copy is also in `content.py`: the statement under your name (`SITE["statement"]`), the theme tags (`THEMES` and each project's `"tags"`) and each project's "What I'd explore next" (`"explore"`).
- The Redesign shows every edit and draft in orange so you can review them. The **Edits** button (top right) hides the marks, and your browser remembers the choice. When you're happy, run `python3 build.py --final`: every edit is accepted, and the marks and the button disappear.
- The theme tags on the home page filter the project cards. A filtered view has its own link, such as `v2/index.html?theme=light-shadow`.
- The small letters drifting off your name are taken from the project titles and ledes. They gather into place once on load (about a second) and stay still for visitors who have reduced motion turned on. The code is in `v2/js/main.js`.
- The display type uses Switzer Bold, Extrabold and Black, added to `assets/fonts/`.
- About and Contact are still placeholders in both versions.
- Design notes for the Redesign: `PRODUCT.md` (who the site is for), `.impeccable/surfaces/v2-index-html.md` (the direction), and `DESIGN.md` with `.impeccable/design.json` (the type, colour and layout system).
- **Publishing:** pushing to `main` publishes both versions on GitHub Pages. To drop the Redesign completely, delete `v2/` and `build_v2.py`, and remove the last two lines (the `build_v2` import and call) from `build.py`.

## Project page layout (Original)

- 160px margins on both sides (80px below 1200px wide), on the home page as well, and one 12-column grid with 20px gutters. The grid has two axes: text runs from column 1 to column 6 (about 62 characters a line), and companion images, the facts and the second of two side-by-side columns start at column 8.
- Every heading sits directly above the text it introduces.
- One type ramp, each step 4:3 of the one below, from an 18px body:
  - 13.5: captions, facts;
  - 18: body, previous/next titles;
  - 24: lede, lead lines, numbered steps;
  - 32: chapter headings;
  - 42.7: key figures such as "19/22";
  - 56.9: title.

  The running header and footer, the small "Previous"/"Next" labels and the lightbox's Close keep the site's 12px meta size.
- The running header shows the site name and Projects link. The project title stays in the page content, above the lede and facts.
- Images are placed by what they are:
  - **Companions** are illustrative images tied to one passage, such as show stills, research photos, sketches and small diagrams. They sit beside their text in columns 8–12, or 7–12 when there are three or more. The list is `COMPANION` in `build.py`.
  - **Work** is the project itself: screens, flows, artefacts, process shots and finished pieces. It sits under its text on its own span, and the spans vary so the page doesn't repeat one size.
  - `AT` in `build.py` sets the span for particular images. Examples: the Spark subtitle chart on columns 4–12, the Previewer header on 3–12, the Copilot MVP close-up on 1–8.
  - Without an `AT` entry: legends take columns 1–8, portrait images 1–7, very wide images (over 2.25:1) the full width, and other single images 1–10. Rows and column sets take the full width.
  - The legacy Borrowed Light layout placed long artist captions under their text; the active page now uses its exact Figma template.
- Spark's six focus-group findings run in two columns on the same two axes (columns 1–6 and 8–12).
- Photography uses a separate exhibition grid and a three-column gallery, from `templates/photography.html` (Figma `167:35511`). On phones the layouts stack in column order. All twelve photographs use the shared lightbox.
- Generated image rows keep every image whole at one shared height of at most 560px. A row of very wide strips stacks them one under another instead of shrinking them side by side. No image is shown larger than its native size.
- Spacing:
  - 168px between chapters;
  - 72px between parts;
  - 48px from text to its work and between stacked work;
  - 40px between two text parts and between project navigation and the footer;
  - 28px under a heading.
- Only desktop widths are designed and checked. Below 900px everything stacks into one column.
- The layout lives in `build.py` (`COMPANION`, `AT`, `PHOTO_ROWS`, `compose()`, `mod_units()`, `chapter()`, `photo_rows()`) and the project-page section of `css/style.css`. `content.py` and the Redesign are untouched.

## How to edit and preview

- For generated pages, copy, metadata and image order live in `content.py`, and Original project image placements are set in `build.py` (`COMPANION`, `AT`). For Figma pages, edit the corresponding file in `templates/` and its styles in `css/style.css`. Run `python3 build.py` to regenerate the site.
- To preview, run `python3 serve.py` in this folder and open http://127.0.0.1:8765/. On the Original's pages, press `E` to move and resize blocks (see "Moving and resizing blocks (grid editor)" below).
- Images are in `assets/img/`, mostly 2×/3× Figma exports, with original photos reused when they have enough resolution. Figma photo slots preserve their intended crop without stretching the image.
- Keyboard shortcuts on project pages: `[` and `]` go to the previous/next project. In the lightbox, `←` and `→` move between images and `Esc` closes it.

## Moving and resizing blocks (grid editor)

A local editor for the Original's pages. You move and resize blocks on the 12-column grid in the browser, and each change is saved into the build.

- Run `python3 serve.py` in this folder (the same preview as above) and open http://127.0.0.1:8765/ on any page of the Original. Press `E` or click **Edit grid** in the bottom-left corner.
- The 12 columns show in pink. Click a block to select it. Its label shows the columns it covers.
  - Drag it sideways to move it along the columns. Drag it up or down to change the space above it, in 8px steps. Hold Shift to keep to one direction.
  - Drag the grips on its left and right edges to make it narrower or wider.
  - Arrow keys: `←` and `→` move it one column. `Shift`+`←`/`→` moves its right edge and `Alt`+`←`/`→` its left edge. `↑` and `↓` move it 8px, or 40px with Shift.
  - `Cmd`+`Z` undoes, including after the page reloads. **Reset** puts the selected block back where the build places it, and **Reset page** does the same for the whole page.
  - Images beside their text have an **Under text** button that stacks them under it. Images under their text have **Beside text**.
  - For text, the label shows about how many characters fit on a line and flags lines that get too long or too short to read well.
  - `Esc` deselects, then leaves editing. While editing, a click selects instead of opening the lightbox or following a link. The header and the previous/next links still work. The grid editor doesn't apply to the home and Spark pages, which come from fixed Figma templates.
- **Side by side.** Blocks in the same row share it whenever their columns don't overlap, in either order. To put the images left of their text, move the images to columns 1–6 and the text to 8–12. If the columns overlap, the later block drops under the earlier one.
- **Joining the row above.** A block stops one gutter under the row above it. To put it beside that row, first move it to columns the row above leaves empty, then keep dragging it up. The label says "Keep dragging to join the row above", then "Let go to join the row above", and the row above is outlined in pink. Let go and the page reloads with the block in that row, beside its blocks. If the row above uses those columns, the label says "The row above is full in these columns".
  - The block's whole row joins, so any images or text that sat in the same row come along. They take the first free place in the joined row, so text can end up under the paragraph it sat beside: move it where you want it.
  - A joined block has an **Own row** button that puts its row back on its own. `Cmd`+`Z` also undoes a join.
- Every change is written to `layout.json`, and the Original is rebuilt at once (`python3 build.py --v1`), so `index.html` and `projects/*.html` on disk always match what you see. To publish, commit `layout.json` together with the rebuilt pages; pushing to `main` publishes. `python3 build.py` applies `layout.json` too.
- The editor exists only in this preview. `serve.py` adds it to pages as it serves them, so the built pages and the live site never load it. A plain server such as `python3 -m http.server 8000` shows the site without it.
- **Edit on http://127.0.0.1:8765, the tab `serve.py` serves.** A tab left open from an older preview can still show the editor, but nothing you do there is saved: the label in the bottom bar says "Not saved", and the change is gone when the tab reloads.
- Limits:
  - Blocks stay in their chapter. Within it, a block can move sideways, change width, get more or less space above it, and join the row above. It can't move past the row above, or closer than one gutter (20px) under it. To put an image next to its own text, use **Beside text**.
  - Images beside the same text move as one group.
  - Images never grow past their native size. Widening an image's block can leave the image narrower than its columns, and the label says so.
  - Changes apply from 901px wide. Narrower windows keep the stacked layout.
  - A block is recognised by the first words of its text or by its image's file name. If you change those words in `content.py` or rename the image, its saved position stops applying: place the block again, and delete the old entry from `layout.json` if you want to keep the file tidy (a stale entry does nothing).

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
- **Shower debate**, **Text tone tax** and **Calder mobiles** are personal or experimental. For Media Lab, a short "what I'd explore next" per project would show research intent. That needs new copy from you.
- **Calder mobiles**: a Vimeo video is embedded below the project details; the Movement-section Video link still points to a separate Google Drive file. The Movement photo grid follows Figma frame `101:4709` with the original high-resolution images.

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
- "What I'd explore next" is still a placeholder on every project.

## Spark: exact Figma build

- The Spark page is built 1:1 from `riri-page` frame `101:2890`. It doesn't use the chapter generator. Its body is hand-written in `templates/spark.html`, and the Spark entry in `content.py` points to it with `"template": "spark.html"`. Title, lede and meta in `content.py` still feed the page title and description.
- Spark's Reflections section follows Figma `101:3364`: two text columns that stack when space is limited.
- Previewer uses `templates/previewer.html` for `riri-page` frame `101:3395`. Update the copy there and keep annotated mockup groups as 2× exports in `assets/img/previewer/`. The page uses the shared lightbox to show those mockups at full size.
- Copilot Review uses `templates/copilot-review.html` for `riri-page` frame `101:3807`. The grouped 2× exports in `assets/img/copilot-review/` retain Figma’s shadows, masks, and annotation placement. The product mockups are zoomable stills, not an interactive prototype.
- Text Tone Tax uses `templates/text-tone-tax.html` for `riri-page` frame `101:4104`. It keeps the live demo below the project details; the case-study artwork in `assets/img/text-tone-tax/` is exported at 2× and opens in the shared lightbox.
- Shower Debate uses `templates/shower-debate.html` for `riri-page` frame `101:4257`. The existing live demo stays below the project details; the grouped 2× exports in `assets/img/shower-debate/` retain the Figma layer effects and open in the shared lightbox.
- The Shower debate and Text tone tax embedded websites use an “Open site in a new tab” link above the top-right corner of the embed.
- Borrowed Light uses `templates/borrowed-light.html` for `riri-page` frame `101:4417`. Its finished-lamp section follows frame `101:4531`, using three 2× exports in the large-left/two-right composition, with the centred Reflections block from `101:4532` below. The ring-light frame embeds the Vimeo film with its original caption, and the remaining stills open in the shared lightbox.
- Project navigation and footers share the reference layout across both site versions. The footer background is full-width. Home stays at the left content margin, with Email and LinkedIn at the right content margin. Contact destinations are set in `content.py`.
- Images are 2× node exports in `assets/img/spark/`, and icons are in `assets/icons/spark/`. `build.py` checks that each raster is at least 2× its slot and has the same aspect ratio.
- Blending effects:
  - The luminosity-blended icons (Contextual inquiry, Exercise outcomes) use CSS `mix-blend-mode: luminosity`.
  - COLOR_BURN layers, masks, shadows and blurs are inside the flattened 2× exports.
- Diagram labels set in SF Pro are part of their images, not live text. The cross-platform mockups use still exports; the Figma prototype's embedded video controls are not part of the static page.
- Following Figma, the page ends with a "Next" link only. There is no "Previous" link.
- The Spark images and icons from before the Figma build stay in `assets/img` and `assets/icons` because the Redesign's Spark page still uses them. `build.py` lists them as unused because it only checks the Original.

## Home: exact Figma build

- The home page is built 1:1 from `riri-page` frame `101:2613`. Its body is hand-written in `templates/index.html`, and `build_index()` wraps it in the same header and footer as the Spark page. Project titles, years and one-line descriptions on the home page come from the template, not from `content.py`.
- Images in `assets/img/home/` are 2× Figma exports. Composite media is exported as a group to keep layer effects and relative positions intact.
- The running headers link to the project list as "Projects". The intro and portrait remain at `#about` for existing links.
- The line break before "Gen Z" on the Spark card follows Figma.
- `cover-portrait.png`, `spark-app.png` and `spark-extension.png` are no longer used on the site.
