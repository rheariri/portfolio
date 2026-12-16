# -*- coding: utf-8 -*-
"""
All site copy lives here. The wording comes from the Figma deck
("riri - creative compute" / page "fins"). Edit here, then run `python3 build.py`,
which builds both versions of the site:
  Original (index.html, projects/)        build.py
  Redesign (v2/index.html, v2/projects/)  build_v2.py

Proposed copy edits are marked inline with CriticMarkup:
  {++added++}   {--removed--}   {~~old~>new~~}
The Original renders the deck's wording (as if no edits were made). The Redesign
shows each edit in orange, with a toggle to read the edited text. To accept an
edit, write the new text plainly; to reject it, restore the old text.
`python3 build_v2.py --final` accepts every edit and removes the marks.

Drafted, not from the deck (Redesign only, shown as orange insertions until
--final): SITE["statement"], each project's "tags" and "explore". Tags must be
listed in THEMES; the home page filters projects by them.

Block types used inside chapters:
  ("p", text)                 paragraph
  ("lead", text)              larger paragraph
  ("hmw", text)               "How might we" callout
  ("stat", figure, text)      big number + label
  ("list", [items])           bulleted list
  ("cards", [(title, text)])  small insight cards
  ("note", text)              small grey note
Media items:
  ("img", file, caption)      single image (caption may be "")
  ("row", [(file, caption)], group_caption?)  side by side at equal height (never cropped)
  ("cols", [[item, ...], ...])  columns of stacked figures; item = (file, caption) or a ("row", ...)
Captions: "text" | (title, text) | (title, [list]) | {"split": [(title, text), ...]} for multi-panel images
"""

SITE = {
    "name": "Rhea Gupta",
    "title": "Creative Portfolio 2026",
    "updated": "Dec 2026",
    "portrait": "cover-portrait.png",
    "email": "rheagupta0022@gmail.com",
    "linkedin_url": "https://www.linkedin.com/in/rheariguptaa/",
    "statement": "I design for the moment someone notices something new: a word they finally understand, an AI edit they decide to keep, a dark spot where the light should be. I move between research studies, AI products and making by hand, asking how technology can leave people more curious and more in control.",
}

# Recurring themes, in the order the home page lists them.
THEMES = [
    "attention & perception",
    "reading & language",
    "voice & sound",
    "light & shadow",
    "material behaviour",
    "balance & movement",
    "learning by making",
    "play",
    "trust in AI",
    "measured behaviour",
    "at product scale",
]

PROJECTS = [
    # ------------------------------------------------------------------ 01
    {
        "slug": "spark",
        # Original: built exactly to the Figma frame "Spark" (riri-page, node 101:2890), see templates/spark.html.
        # The chapters below still feed the Redesign (v2).
        "template": "spark.html",
        "title": "Spark",
        "full_title": "Spark - language learning system",
        "year": "2023–24",
        "thumb": "spark-extension.png",
        "tags": ["attention & perception", "reading & language", "measured behaviour", "play"],
        "explore": "Live gaze data could show the moment a learner leans on the subtitles instead of listening. I’d like to adapt the challenge right then, while the scene is still playing.",
        "lede": "Designing a learning system to practise and retain languages picked up from watching foreign-language series for Gen Z",
        "meta": [
            ("Type", "Academic{++ ++}(Solo)"),
            ("Sector", "Education"),
            ("Duration", "Jan ‘23 to May{++ ++}’24"),
            ("Supervisors", "Dr. Sharmistha Banerjee & Dr. Bidisha Som at IIT Guwahati"),
        ],
        "chapters": [
            {
                "title": "Context",
                "blocks": [
                    ("p", "Growing up with the internet has made Gen Z particularly curious about different cultures. Cultural moments, such as Parasite’s Oscar wins, have sparked interest in specific languages on platforms like Duolingo. Gen Z is also keen to pick up languages directly through foreign-language media, including web series and movies."),
                ],
                "media": [("img", "spark-parasite.png", "")],
            },
            {
                "title": "The learning ecosystem",
                "layout": "wide",
                "blocks": [
                    ("p", "Curious about the motivations behind this learning approach, {-- --}I zoomed out and{-- and--} situated it within the learning ecosystem."),
                    ("p", "Language learning has evolved significantly since textbooks, to include online translation tools, community-based learning and apps. The exact mix of methods {-- --}is a factor of why the language is learnt."),
                ],
                "media": [
                    ("row", [("spark-venn.png", ""), ("spark-ecosystem.png", "")]),
                ],
            },
            {
                "title": "Contextual inquiry",
                "blocks": [
                    ("p", "I interviewed five graduate students in India from multilingual backgrounds about how they learn languages, then observed them watching a foreign-language clip on Netflix in a short contextual inquiry to see how they inferred word meanings from the dialogues."),
                    ("p", "They shared the view that relying solely on books is insufficient to achieve fluency, which explains why most people use a range of methods. When watching FL media, most preferred subtitles over dubbing."),
                ],
                "media": [("img", "spark-inquiry-photo.png", "")],
                "mods": [
                    ("mod", [
                        ("text", "1/13", None, [
                            ("list", [
                                ("spark-combined-strategies.svg", "Participants combined strategies, like rewatching video clips and drawing on prior knowledge, and were driven by a genuine interest in learning the spoken language."),
                                ("spark-familiar-genres.svg", "Learning common vocabulary was more effective when presented in familiar language genres and interests."),
                                ("spark-social-learning.svg", "Engaging in language learning through social interactions or online communities increased motivation."),
                            ]),
                        ]),
                    ], "insights"),
                    ("mod", [
                        ("text", "1/5", None, [("p", "Web series balanced enjoyment with learnability, keeping learners motivated to absorb the spoken language's nuances through relatable stories.")]),
                        ("fig", "6/13", "spark-learning-loop.png", ""),
                    ]),
                ],
            },
            {
                "title": "Are subtitles a widely preferred tool in comprehending FL dialogues? Who makes them available on media and why?",
                "blocks": [
                    ("p", "Desk research showed subtitling is arguably the cheapest, most accessible way to localise global content for wide audiences. Netflix draws over 70% of Gen Z into foreign-language shows with catered subtitle options. A closer look at subtitles revealed more potential:"),
                    ("p", "Subtitles show promise in formal language learning, but India adds a nuance. {-- --}Most are bilingual English speakers watching foreign-language shows with English subtitles. How much do they rely on subtitles, do they help or distract, and how much is actually learned?"),
                ],
                "media": [("img", "spark-subtitle-stats.png", "")],
            },
            {
                "title": "Eye-tracking experiment at the Linguistics lab - 22 participants",
                "layout": "wide",
                "blocks": [
                    ("p", "I ran an eye-tracking study with a short French clip, a language I'm proficient in. Participants first shared their language background, learning goals and familiarity with French, then watched the clip and completed a short exercise testing what they'd picked up."),
                ],
                "mods": [
                    ("mod", [
                        ("text", "1/5", "Clip selection", [
                            ("p", "I chose a French clip at CEFR A1 for audiovisual comprehension - simple enough that learners can pick out familiar words and infer the topic from visuals and general knowledge. It kept the original French audio, with English subtitles."),
                        ]),
                        ("media", "6/13", [
                            ("row", [("spark-clip-a.png", ("English subtitles", "Easier-to-grasp {~~french~>French~~} accent for novices")), ("spark-clip-b.png", "Repetition of words or phrases")]),
                        ]),
                    ]),
                    ("mod", [
                        ("text", "1/5", "Eye tracking setup", [
                            ("p", "I defined areas of interest{--s--} (AOIs) on Tobii Pro eye-tracking software: Visual content and {-- --}subtitle presentation area{++.++}"),
                        ]),
                        ("fig", "6/12", "spark-eyetracking-setup.png", ""),
                    ]),
                    ("mod", [
                        ("text", "1/5", "Test exercises + interview", [
                            ("p", "To keep the exercise achievable after one viewing, I picked words by CEFR Pre-A1 oral comprehension guidelines: cognates of English, words spoken in isolation, or words clear from their subtitle meaning."),
                        ]),
                        ("fig", "6/13", "spark-worksheets.png", ("Match the following format for approachability and familiarity.", "Participants could ask me for a word's French pronunciation to connect it with what they heard in the clip.")),
                    ]),
                ],
            },
            {
                "title": "Exercise + interview outcomes",
                "layout": "wide",
                "blocks": [
                    ("lead", "Viewers looked at subtitles for only 23% of the viewing time so they do not distract much from the visuals and can serve as a base for teaching."),
                ],
                "media": [("img", "spark-heatmaps.png", {"split": [("Lowest proficiency", "Heat map"), ("Lowest proficiency", "Gaze map"), ("Highest proficiency", "Heat map")]})],
                "mods": [
                    ("mod", [
                        ("text", "1/13", None, [
                            ("list", [
                                ("spark-low-proficiency.svg", "Viewers with the lowest French proficiency scores spent more time looking at subtitles than those with higher proficiency."),
                                ("spark-scanned-subtitles.svg", "Viewers scanned subtitles rather than reading them, glancing back and forth between the text and {-- --}the video."),
                                ("spark-watching-behaviours.svg", "Watching behaviours varied – some viewers checked subtitles when a repeated pattern broke, while others looked to them during silences to fill gaps in understanding."),
                            ]),
                        ]),
                    ], "insights"),
                    ("mod", [
                        ("text", "1/6", None, [("stat", "19/22", "participants achieved a perfect score, highlighting the effectiveness of the correlation-based exercise to decode meanings of French words.")]),
                        ("text", "8/13", None, [("p", "The French-word pronunciation I provided helped associate French words to contextual meaning from the clip.")]),
                    ]),
                ],
            },
            {
                "title": "Focus Group Discussions",
                "layout": "wide",
                "blocks": [
                    ("lead", "15 people in 3 groups to understand: {-- --}What are Gen-Z’s learning preferences, attitudes and expectations?"),
                ],
                "mods": [
                    ("mod", [
                        ("text", "1/13", None, [
                            ("cards", [
                                ("Social and narrative value", "Gen-Z values sharing stories and quirky nuances with peers, enriching the experience through social exchange and storytelling.", ("spark-fgd-social-narrative.svg", 180)),
                                ("Community engagement", "Peer interaction and shared experiences build belonging and commitment, which is key to sustaining engagement and motivation.", "spark-fgd-community.svg"),
                                ("Structured learning", "Formal settings offer rigid learning; self-driven methods lack accountability, hindering commitment. A fitting structure should blend fun with language skills.", "spark-fgd-structured.svg"),
                                ("Tailored content for Gen-Z", "Traditional language lessons cover practical topics, but Gen-Z favors learning through their interests, like complaining, gossiping, or dramatic reactions.", "spark-fgd-tailored-content.svg"),
                                ("Adapting to short attention spans", "Gen-Z’s attention spans last ~8 sec due to short-form online content. Educators can retain attention by delivering info in small, easy-to-consume formats.", "spark-fgd-attention-spans.svg"),
                                ("Cultural bridging", "Learning is easier by drawing connections between known and new languages. This fosters appreciation for diverse cultures, making learning more approachable.", "spark-fgd-cultural-bridging.svg"),
                            ]),
                        ]),
                    ], "insights"),
                    ("mod", [
                        ("text", "1/8", None, [("hmw", "How might we make learning a language through subtitled shows feel like play, using narrative to keep learners engaged and enjoying the process?")]),
                        ("fig", "9/13", "spark-fgd.png", ""),
                    ]),
                ],
            },
            {
                "title": "Narrative-based gamification",
                "blocks": [
                    ("p", "With Gen Z's learning preferences mapped, I explored how motivation, interest and social learning come together to create fulfilment in different setups."),
                    ("p", "Chants of Sennaar has players decode invented languages, modelled on real writing systems, by spotting familiar patterns. Another game teaches chess through the plot and characters of Netflix's The Queen's Gambit."),
                    ("p", "Learning works best through self-paced stories with short checkpoints to reinforce knowledge. Narrative keeps learners engaged and coming back."),
                ],
                "media": [("img", "spark-gamification.png", "")],
                "mods": [
                    ("mod", [
                        ("text", "1/5", "Semi-structured learning", [
                            ("p", "I also tested tools like Anki and Rosetta Stone, with participants learning a language on them over several days. Where gamification missed the mark, participants lost interest in the app, and then in the language."),
                        ]),
                        ("fig", "6/13", "spark-learning-comparison.png", ""),
                    ]),
                ],
            },
            {
                "title": "Cheatable watch-exercises",
                "layout": "wide",
                "blocks": [
                    ("p", "8 min clip from E01 of a dramatic series was shown."),
                    ("p", "Gen-Z content met learners where they already were. {-- --}Instead of strict spelling and grammar tests, I designed decode-friendly, open-book exercises so learners could revisit the media, building confidence and retention while easing the learning curve."),
                    ("p", "Some participants also received a zine of words and stills from notable moments, with pronunciation aids, to test whether flashcards improved recall."),
                ],
                "media": [
                    ("row", [("spark-series-still.png", ""), ("spark-watch-exercises.png", "")]),
                ],
                "mods": [
                    ("mod", [
                        ("fig", "1/7", "spark-zine.png", "Zine featuring 8 stills of notable moments (interactive flashcards)"),
                        ("fig", "7/13", "spark-recall.png", "Recall test (exact spelling not needed to get scores since the words were learnt in a spoken context)"),
                    ]),
                    ("mod", [
                        ("text", "1/9", None, [
                            ("p", "A day after the exercises, learners regrouped for a recall test, which was graded on what they remembered rather than on perfect spelling."),
                        ]),
                    ]),
                    ("mod", [
                        ("text", "1/13", "Insights", [
                            ("olist", [
                                "High average scores suggest the exercises balanced approachability and challenge well.",
                                "Focused rewatching and mimicking on-screen pronunciations improved accuracy and understanding{++.++}",
                                "Profanities were recalled in full, and salutations and basic vocabulary were recalled well, making them the right starting points in language learning.",
                                "Delayed recall was high, especially among those who revised with the zine, which points to the value of flashcards.",
                            ]),
                        ]),
                    ], "insights"),
                ],
            },
            {
                "title": "Cross-platform solution",
                "layout": "wide",
                "blocks": [
                    ("p", "A browser extension designed to layer meaning and nuance onto existing subtitles on streaming platforms. Low-cost user-tested interactions let viewers explore unfamiliar language without shifting their focus from watching to navigation—like hovering over a word or phrase to pause video and pull up the original transcript and meaning breakdown."),
                ],
                "mods": [
                    ("mod", [
                        ("text", "1/13", None, [
                            ("cards", [
                                ("", "An integrated learning system that translates media clips into key learning moments", "spark-integrated-system.svg"),
                                ("", "Subtitles make answers affordable while listening to dialogues and grasping the plot", "spark-subtitles-affordable.svg"),
                                ("", "GenZ-fication of content protects initial interest and sustains engagement as a community", "spark-genz-fication.svg"),
                                ("", "Snackable exercises and bridged learning {~~lends~>lend~~} to storytelling and fulfilment", "spark-snackable.svg"),
                            ]),
                        ]),
                    ], "insights"),
                    ("mod", [
                        ("fig", "2/12", "spark-extension.png", "Browser extension on top of streamed videos"),
                    ]),
                    ("mod", [
                        ("text", "1/8", None, [("p", "Words and phrases explored while watching are saved with the plot moments that made them memorable. Video snippets and stills become prompts for open-book exercises in a companion mobile app, building on the watching-first approach through note-taking, gamified practice, and moments of discovery.")]),
                    ]),
                    ("mod", [
                        ("media", "1/13", [
                            ("cols", [
                                [("spark-app-1a.png", "Exercises based on playable watched clips, memorable moments"), ("spark-app-1b.png", "Show-themed exercises")],
                                [("spark-app-2a.png", "Slang snippets"), ("spark-app-2b.png", "MCQs, match the following for approachability"), ("spark-app-2c.png", "")],
                                [("spark-app-3a.png", "Aha moments or curious words noted down get collected into an answer bank!"), ("spark-app-3b.png", "Speaking guides"), ("spark-app-3c.png", "Cultural cues")],
                                [("spark-app-4a.png", "Listening, speaking, reading, writing - proficiency targeted"), ("spark-app-4b.png", "Mini games and leaderboards for a community learning experience + accountability"), ("row", [("spark-app-4c.png", ""), ("spark-app-4d.png", "")], "Daily challenges")],
                                [("spark-app-5a.png", "Cataloguing language progress with real-world markers and Gen-Z lingo for added fun.")],
                            ]),
                        ]),
                    ]),
                ],
            },
            {
                "title": "Reflections",
                "blocks": [
                    ("p", "Working with 50+ participants deepened my fascination with language learning and taught me to interpret data as useful insights even when they don't go as expected."),
                    ("p", "Embracing an interdisciplinary mindset, I was able to gain a holistic understanding which challenged me to think of the solution as a part of a learning ecosystem, making it truly well-rounded."),
                ],
                "media": [],
            },
        ],
    },
    # ------------------------------------------------------------------ 02
    {
        "slug": "previewer",
        "template": "previewer.html",
        "title": "Simplifying Collaboration in Mobile Presentations",
        "full_title": "Simplifying Collaboration in Mobile Presentations",
        "year": "2026",
        "thumb": "prev-context.png",
        "tags": ["reading & language", "measured behaviour", "at product scale"],
        "explore": "Most entries into the focused view were accidental. I’d like to find out what makes someone choose to go deeper into a file on a small screen, and offer that depth only when they reach for it.",
        "scale": 1.0,
        "lede": "Previewer is a lightweight, transient file viewing surface that opens up within mail, communication and file apps within the Microsoft Ecosystem.",
        "meta": [
            ("Type", "Professional"),
            ("Sector", "Productivity"),
            ("Duration", "Mar ‘26 - Apr ‘26"),
            ("Team", "Design (Rhea Gupta), Product (Saloni Bansal), {-- --}Engineering (Vaibhav Malik, Smriti Kher, Saranya Kanduri)"),
            ("My role", "Primary UX owner, from proposal to engineering handoff to ship. Co-authored the spec, led design reviews, and owned decisions on the tray, navigation, and indicators."),
        ],
        "chapters": [
            {
                "title": "Context",
                "blocks": [
                    ("p", "Previewer loads files super quickly, in view-only mode, ideal for consuming decks, triaging, and reading comments without editing."),
                    ("p", "Research told me that users on the go need to quickly view shared files to find information, catch up on changes, or review decks. They often check progress or skim narratives before presentations, which don’t typically require edits."),
                ],
                "media": [("img", "prev-context.png", "")],
            },
            {
                "title": "The Problem",
                "blocks": [
                    ("p", "Previously, users entered a Level 2 screen (L2) by tapping any slide on the landing screen - a disruptive and atypical pattern. The L2 was {~~an~>a~~} focused slide-by-slide view with comments."),
                    ("stat", "10.1%", "of user sessions entered the L2."),
                    ("p", "Only 0.05% used a core action."),
                    ("p", "I realised L2 entry was mostly accidental{++,++} which was the core insight behind the redesign."),
                    ("sub", "Studies revealed:"),
                    ("list", [
                        "Users were unsure about how they landed in this view and how to exit it.",
                        "Users who sought comments couldn’t find them because L1 icons lacked clear legibility and affordance.",
                        "Users struggled to identify which slides had comments, since they were scattered across the deck.",
                    ]),
                    ("note", "Poor discoverability of comments contributed to low usability scores and <50% task success rates around viewing and navigating comments"),
                ],
                "media": [
                    ("legend", None, "PPT Previewer (before redesign)", [
                        ("prev-eye.svg", "Upfront comment icons on slides"),
                        ("prev-page.svg", "One page per slide"),
                        ("prev-nav.svg", "Navigation across threads on different slides"),
                        ("prev-x.svg", "Disruptive entry to view comments"),
                    ]),
                    ("img", "prev-before.png", ""),
                ],
            },
            {
                "title": "Internal and Compete audit",
                "mods": [
                    ("mod", [
                        ("legend", "1/3", ("logo-ppt.svg", "PowerPoint App"), [
                            ("prev-eye.svg", "Upfront comment icons on slides"),
                            ("prev-page.svg", "One page per thread"),
                            ("prev-nav.svg", "In-sheet navigation limited to current slide threads"),
                            ("prev-x.svg", "Sheet needs to be dismissed and reopened for each slide"),
                        ]),
                        ("fig", "3/7", "prev-audit-ppt.png", ""),
                        ("legend", "7/9", ("logo-gslides.svg", "GSlides App"), [
                            ("prev-eye.svg", "Upfront comment icons on slides"),
                            ("prev-page.svg", "Page per thread"),
                            ("prev-nav.svg", "Navigation across {-- --}threads on diff slides"),
                        ]),
                        ("fig", "9/13", "prev-audit-gs.png", ""),
                    ]),
                    ("mod", [
                        ("text", "1/6", "Key insights and design decisions", [
                            ("p", "Navigation and slide focus emerged as the biggest causes of friction in the audit. Establishing principles to tackle these drove design{--s--} explorations:"),
                            ("olist", [
                                "Enable users to navigate around the canvas to gain deck context - even when the comment sheet is opened",
                                "Help users jump to slides with comments, rather than relying on them to browse and identify scattered slides which have comments",
                            ]),
                        ]),
                        ("text", "7/13", None, [
                            ("hmw", "How might we make comments easy to discover, follow and navigate while keeping users grounded in slide content?"),
                        ]),
                    ]),
                ],
            },
            {
                "title": "Scope and Solutioning",
                "layout": "wide",
                "mods": [
                    ("mod", [
                        ("step", "1/5", "1", "Research-led scope: no edits or new comments."),
                        ("step", "5/9", "2", "Designing for consistency across previewer and app surfaces - to ensure the user doesn’t have to learn new patterns"),
                        ("step", "9/13", "3", "Crafting an experience that meets Microsoft’s language and accessibility standards."),
                    ]),
                ],
            },
            {
                "title": "Early explorations",
                "layout": "wide",
                "mods": [
                    ("mod", [("fig", "1/13", "prev-early.png", "")]),
                    ("mod", [("fig", "1/13", "prev-header.png", "")]),
                ],
            },
            {
                "title": "Final designs",
                "layout": "wide",
                "mods": [
                    ("mod", [
                        ("fig", "1/6", "prev-final-ppt.png", ""),
                        ("fig", "6/10", "prev-final-excel.png", ""),
                        ("text", "10/13", None, [
                            ("p", "In all apps, users can move around the canvas freely as the sheet stays open, which makes the anchor more useful when reading comments."),
                        ]),
                    ], "end"),
                    ("mod", [
                        ("fig", "1/8", "prev-final-numbered.png", ""),
                        ("text", "8/13", None, [
                            ("olist", [
                                "Expanded bottom sheet to read longer threads and comments easily",
                                ["I studied Microsoft’s localisation and RTL guidelines to decide what to translate, mirror, or preserve—from system timestamps, button labels to user comments.",
                                 "I managed mixed-direction text, number ordering and layout to preserve meaning and ease of use across 86 languages."],
                                "Voice-control order and{-- and--} voice-over gestures were defined for accessibility",
                            ]),
                        ]),
                    ]),
                ],
            },
            {
                "title": "Reflections",
                "mods": [
                    ("mod", [
                        ("text", "1/6", None, [("lead", "Reaching 300K monthly users across 9.7× more sessions deepened my understanding of design impact at scale.")]),
                        ("text", "7/13", None, [("p", "I came to see comments not just as a way to catch up, but as a lens for understanding context, urgency, and next steps. Designing for smaller screens taught me to reduce clutter without losing context, keeping people focused on their task. Through cross-functional collaboration, I learned to balance shared patterns with different user needs, making clarity and accessibility central to the experience.")]),
                    ]),
                ],
            },
        ],
    },
    # ------------------------------------------------------------------ 03
    {
        "slug": "copilot-review",
        "template": "copilot-review.html",
        "scale": 1.0,
        "title": "Supporting User Agency in Copilot-Assisted Editing",
        "full_title": "Supporting User Agency in Copilot-Assisted Editing",
        "year": "2026",
        "thumb": "cop-flow-complete.png",
        "tags": ["trust in AI", "measured behaviour", "at product scale"],
        "explore": "As Copilot takes on more of the edit, how much control do people still want? I’d like to follow real use over weeks to see when people stop checking its work, and what brings them back.",
        "lede": "How might we help users feel confident and in control when Copilot changes their deck?",
        "meta": [
            ("Type", "Professional"),
            ("Sector", "Productivity"),
            ("Duration", "May ‘26 - Present"),
            ("Team", "Design (Rhea Gupta, Anushri Sahu, Krushna Shitap), Product Manager (Aparna Jethani), Engineering (Kavita Garg, Pranjal Sharma and team)"),
            ("My role", "Primary designer for PowerPoint on mobile and iPad. Shaped how users review and control Copilot edits, drawing on findings from five user studies and collaborating with teams to define shared review principles across platforms."),
        ],
        "chapters": [
            {
                "title": "Why edit with Copilot?",
                "mods": [
                    ("mod", [
                        ("text", "1/6", None, [("lead", "Users expect fast comprehension, retrieval, and quick fixes to help them stay informed and responsive on the go. 43% of our 5.5M weekly active users asked for lightweight agentic edit capabilities (aka Agent mode)")]),
                        ("text", "7/13", "Key learnings from our consumption-based Copilot:", [
                            ("olist", [
                                "Low usage stemmed {~~in~>from~~} low user awareness of its capabilities",
                                "Users need quick, ready prompts suited to the tasks they try to accomplish on iPads.",
                                "Users want personalised insights that reflect their role, goals, and why they’re engaging with the deck. (Over generic summary, catch ups)",
                            ]),
                        ]),
                    ]),
                ],
            },
            {
                "title": "We rolled out an MVP of Agent Edit Mode with Copilot. What was missing?",
                "layout": "wide",
                "blocks": [
                    ("lead", "Without a clear review experience, users may lose trust in Copilot-generated edits, especially on iPad devices with limited real estate."),
                ],
                "media": [("img", "cop-mvp.png", "")],
                "mods": [
                    ("mod", [
                        ("text", "1/13", None, [
                            ("cards", [
                                ("Limited change visibility", "Users lacked a clear, detailed way to understand and navigate what Copilot changed."),
                                ("Undo disconnected from chat", "Users had to use PowerPoint’s native Undo; there was no explicit Undo control in the chat."),
                                ("All-or-nothing control", "Users couldn’t selectively keep or undo individual changes within a Copilot action."),
                            ]),
                        ]),
                    ], "insights"),
                ],
            },
            {
                "title": "When AI can edit an entire presentation, how do users decide what to keep?",
                "blocks": [
                    ("p", "Within PowerPoint, a single prompt can affect multiple objects and slides. A user study was conducted to understand the mix of trust, control and granularity they sought from reviewing edits."),
                    ("hmw", "How might we help users feel confident and in control when Copilot changes their deck?"),
                ],
                "media": [("img", "cop-prompt-slides.png", "")],
            },
            {
                "title": "Testing two models of control",
                "mods": [
                    ("mod", [
                        ("text", "1/9", None, [
                            ("p", "For this, I tested with 2 mobile prototypes with different models:"),
                            ("olist", [
                                "Corrective control: Copilot auto-applies edits - live and visible to collaborators immediately. Users reverse {~~unwanted any~>any unwanted~~} changes.",
                                "Preventive control: Changes stay temporary and local, until the user explicitly approves them through a review mode.",
                            ]),
                        ]),
                    ]),
                    ("mod", [
                        ("text", "1/13", "Key insights", [
                            ("cards", [
                                ("", "All users want to review Copilot edits, never blindly commit.", "cop-review-edits.svg"),
                                ("", "Visible, reliable recovery options and change previews are crucial to trusting the review process {-- --}(Undo, show original)", "cop-recovery.svg"),
                                ("", "Review granularity depends on the edit: line by line for copy changes, high-level glancing for visual changes.", "cop-granularity.svg"),
                            ]),
                        ]),
                    ], "insights"),
                    ("mod", [
                        ("text", "1/8", None, [("p", "Granular control needs on mobile clearly applies to iPad too - a platform that supports more productivity than mobile surfaces.")]),
                    ]),
                ],
            },
            {
                "title": "Translating granular control into compact UI",
                "layout": "wide",
                "blocks": [
                    ("p", "I designed with mobile’s low real estate as the baseline space constraint. Chat placement occludes deck content so the granular controls still had to fit in compact UI."),
                    ("p", "Explorations lean into the preventive control approach since a third of users were uncomfortable with live-changes."),
                    ("p", "For brevity, only a few {--of --}iterations of UI layout {++are ++}shown exploring: Entry point to review, distribution of commands across related surfaces to support focused decision making"),
                ],
                "media": [
                    ("cols", [
                        [("cop-ipad-exploration.png", ""), ("cop-explore-1.png", ("Opt-in reviewing edits", "Con: Even for auto-applied changes, {-- --}no way to complete the review without the ‘Keep’ option"))],
                        [("cop-explore-2.png", ("Open chat for detailed review", ["Con: low discoverability of global commands on long press", "Con: cluttered, closely placed commands with poor hierarchy"])), ("cop-explore-3.png", "Exploring show original in chat for a side-by-side comparison")],
                    ]),
                ],
            },
            {
                "title": "Final Design",
                "blocks": [
                    ("p", "Users valued the edit summary and per-edit change descriptions, so I surfaced this upfront, and leveraged progressive disclosure to balance space on the mini-chat card with granular controls."),
                ],
                "mods": [
                    ("mod", [
                        ("fig", "1/8", "cop-final-panel.png", ""),
                        ("text", "8/13", None, [
                            ("olist", [
                                "Per-slide edit description",
                                "Show original for before/after comparison",
                                "Keep/Undo this edit provides granular control.",
                                "Button to access Copilot chat.",
                                "Navigation to browse through edits and better edit anchoring.",
                            ]),
                        ]),
                    ], "end"),
                    ("mod", [
                        ("media", "1/9", [
                            ("row", [("cop-flow-suggested.png", "choosing from some suggested user actions"), ("cop-flow-complete.png", "Copilot completes making edits on deck")]),
                        ]),
                        ("text", "10/13", None, [
                            ("p", "Edits are temporary until the user takes review actions"),
                            ("note", "If user edits copilot-edited slide before accepting/reverting, changes are soft kept (auto-kept and transient toast notifies users. user edits apply after this)"),
                        ]),
                    ]),
                ],
            },
            {
                "title": "Other agentic edit features",
                "mods": [
                    ("mod", [
                        ("text", "1/4", "Clarification Questions", [("p", "Copilot asks users for essential, missing information before proceeding, rather than guessing.")]),
                        ("fig", "4/7", "cop-clarify.png", ""),
                        ("text", "7/10", "Follow-up suggestions", [("p", "Contextual follow-up prompts shown after Copilot responds. They suggest what users might want to do next without {~~needed~>needing~~} a prompt to be typed in.")]),
                        ("fig", "10/13", "cop-followup.png", ""),
                    ]),
                ],
            },
            {
                "title": "Scaling a consistent experience across apps and devices",
                "mods": [
                    ("mod", [
                        ("text", "1/4", None, [
                            ("list", [
                                "Review cards with possible left/right docking to view occluded content on iPad. Its compact size also occludes minimum content on mobile phones.",
                                "Navigation arrows relate to canvas movement on each app.",
                                "Excel mentions the cell or range where edits have been applied.",
                            ]),
                        ]),
                        ("fig", "4/13", "cop-scaling.png", ""),
                    ]),
                ],
            },
            {
                "title": "Reflections",
                "mods": [
                    ("mod", [
                        ("text", "1/5", None, [("p", "Designing across platforms taught me to create coherence while respecting each platform’s constraints.")]),
                        ("text", "5/9", None, [("p", "Working with rapidly evolving model capabilities and few established precedents in productivity pushed me to question assumptions and shape new interaction patterns, rather than rely on familiar solutions.")]),
                        ("text", "9/13", None, [("p", "My own collaboration with AI deepened my empathy for users’ need for trust, transparency, and control.")]),
                    ]),
                ],
            },
        ],
    },
    # ------------------------------------------------------------------ 04
    {
        "slug": "borrowed-light",
        "template": "borrowed-light.html",
        "title": "Borrowed Light",
        "full_title": "Borrowed Light",
        "year": "2026",
        "thumb": "lamp-16.png",
        "tags": ["light & shadow", "material behaviour", "attention & perception"],
        "explore": "I still can’t fully explain the dark spot and the colored fringes. I’d like to work out the optics behind them, then build screens that people can tune to find patterns of their own.",
        "lede": "I photograph moments of light – softly glowing edges, delicate shadows, overlapping patterns like halftone dots – and try to understand what creates them.",
        "meta": [
            ("Duration", "May ‘26 - Jun ‘26"),
            ("Type", "Personal (Solo)"),
            ("Sector", "Lighting"),
        ],
        "chapters": [
            {
                "title": "Inspiration",
                "layout": "wide",
                "blocks": [
                    ("p", "I wanted to turn my living room into a softly lit retreat after long working days of bright screens and lights."),
                    ("p", "Two particular works had a hold on me beyond the gallery. I often revisited them with fascination, wonder and discovery{++.++}"),
                    ("p", "The more I looked, the more interesting it got and that’s an emotion I wanted to bring into a lamp I designed."),
                ],
                "media": [
                    ("row", [
                        ("lamp-01.png", "Hanif Kureshi at Gallery XXL, Delhi: {-- --}3D floating look achieved using a painted back reflecting light into shadows, creating a ‘tinted’ shadow."),
                        ("lamp-02.png", "Olafur Eliasson at the MOCA LA: using eccentrically shaped lenses to bend and direct light and create quiet wonder."),
                        ("lamp-03.png", ""),
                    ]),
                ],
            },
            {
                "title": "Early experiments using different textures and materials to diffuse light",
                "layout": "wide",
                "blocks": [
                    ("hmw", "How might I create a wall lamp that captures the moment of discovery, quiet reflection and evolution over time."),
                ],
                "media": [
                    ("row", [
                        ("lamp-19.png", ""),
                        ("lamp-04.png", "Attempting to create halos"),
                        ("lamp-05.png", ""),
                        ("lamp-06.png", "Frosted textures on a found microwave plate"),
                    ]),
                    ("img", "lamp-07.png", "Removed diffuser off a ring light, faced it at wall"),
                ],
            },
            {
                "title": "Finding the phenomenon",
                "layout": "wide",
                "blocks": [
                    ("p", "Playing with light to discover my “phenomenon,” I stripped a ring light of its diffuser, exposing multiple LED light sources."),
                    ("lead", "What I noticed was stunning."),
                    ("p", "Holding up a blank paper, I saw rippling shadows behind it and a simultaneous dark spot in its centre, with colored fringes at its edge. It seemed like the ring’s light couldn’t reach here."),
                ],
                "media": [
                    ("row", [("lamp-08.png", ""), ("lamp-09.png", "")]),
                ],
            },
            {
                "title": "Making",
                "layout": "wide",
                "blocks": [
                    ("p", "I took a friend’s help to measure the ring light, model it and 3D print parts with PLA."),
                    ("p", "The screen placed between the wall and the lamp could always be changed in position, shape, material, transparency."),
                    ("p", "This would keep the playfulness alive and let the lamp’s appearance change over time."),
                ],
                "media": [
                    ("row", [("lamp-10.png", ""), ("lamp-11.png", ""), ("lamp-12.png", "")]),
                ],
                "mods": [
                    ("mod", [
                        ("fig", "1/8", "lamp-parts.png", ""),
                        ("fig", "10/13", "lamp-14.png", ""),
                    ]),
                ],
            },
            {
                "title": "Borrowed Light",
                "layout": "wide",
                "blocks": [
                    ("p", "Reflections:"),
                    ("p", "Working with PLA taught me that even a millimetre or two can affect how the whole lamp comes together. I learnt to leave enough room for screws and adjoining parts, and to think about where extra support was needed so the lamp could hold its own weight without sagging."),
                ],
                "media": [
                    ("row", [("lamp-15.png", ""), ("lamp-16.png", ""), ("lamp-17.png", ""), ("lamp-18.png", "")]),
                ],
            },
        ],
    },
    # ------------------------------------------------------------------ 05
    {
        "slug": "scripts",
        "title": "Scripts",
        "full_title": "Scripts",
        "year": "—",
        "thumb": "scr-scroll.png",
        "tags": ["reading & language", "learning by making", "light & shadow"],
        "explore": "I’d like to make a writing surface that keeps every attempt, so the light shows a hand getting steadier over weeks of practice.",
        "lede": "This lamp grew out of the joy of making things by hand and seeing myself get better. Having practised just one page of calligraphy, I filled a scroll with almost 60 sets of the alphabet. At the top, the letters are hesitant, the spacing uneven, and the lines wander. Towards the bottom, the spacing settles and the letterforms become more consistent, beginning to feel like a cohesive alphabet rather than individual letters.",
        "meta": [],
        "chapters": [
            {
                "title": "The scroll is the lamp",
                "layout": "wide",
                "blocks": [
                    ("p", "The scroll and its construction are the lamp - a record of the ritual of practice: repeating, noticing, and learning. In itself, it holds both the material and the memory of that process, preserving the fumbling beginnings alongside the more confident letters."),
                ],
                "media": [
                    ("cols", [
                        [("scr-scroll.png", "")],
                        [("scr-strip.png", ""), ("row", [
                            ("scr-p1.png", "Constructing a bulb holder with wires and pliers. Metal frame base is a repurposed beverage dispenser stand"),
                            ("scr-p2.png", "Using binder clips to align the cylindrical curved shape with the stand without adhesion"),
                            ("scr-p3.png", "Paperclips to hold the overlap of paper together for an upright cylindrical shape"),
                        ])],
                    ]),
                ],
            },
            {
                "title": "Some more lamps and explorations",
                "layout": "wide",
                "blocks": [
                    ("p", "These projects taught me to work with different materials, find ways to achieve the look I wanted with what I had, and get comfortable figuring things out through prototypes."),
                ],
                "media": [
                    ("row", [("scr-tall.png", "Trying ink on lampshades"), ("scr-wide.png", "Using origami - mounted on a ceiling lamp’s shade")]),
                    ("row", [
                        ("scr-row-1.png", "Exploring different paper textures and outlines"),
                        ("scr-row-2.png", "Rapid prototype - making using wireframes and double sided tape"),
                    ]),
                ],
            },
        ],
    },
    # ------------------------------------------------------------------ 06
    {
        "slug": "shower-debate",
        "template": "shower-debate.html",
        "demo_url": "https://shower-portfolio.vercel.app/",
        "demo_link_label": "Open site in a new tab",
        "demo_link_above": True,
        "title": "Shower debate",
        "full_title": "Shower debate",
        "year": "2026",
        "thumb": "sh-frame.png",
        "tags": ["trust in AI", "play", "voice & sound"],
        "explore": "I’d like to play it with strangers instead of friends, and see whether an AI verdict starts a conversation or ends it.",
        "lede": "Which way do you face in the shower?",
        "meta": [
            ("Duration", "1 {~~Week~>week~~} in May{++ ++}’26"),
            ("Type", "Personal (Solo)"),
            ("Sector", "Entertainment"),
        ],
        "chapters": [
            {
                "title": "Context",
                "blocks": [
                    ("p", "It all started with a healing nose piercing and a dilemma about how to wash my hair without getting the piercing infected."),
                    ("p", "When I brought it up to my flatmate, we found the solution quickly but realised we don’t face the same way showering. Quickly, we started bantering about who showered correctly."),
                ],
                "media": [("img", "sh-heads.png", "")],
            },
            {
                "title": "Surveying with Friends",
                "blocks": [
                    ("p", "We were too biased to settle it ourselves, so we asked friends over lunch and coffee: who faces the wall, who faces the water, who’s the majority, who’s the weirdo?"),
                    ("p", "It was a harmless debate with everyone defending their opinion with honor. Adults rarely debated something so inconsequential with such heart. I wanted to see how far I could stretch it."),
                    ("p", "The vision"),
                    ("lead", "To have an impartial judge and use the output to encourage friendly debate between people in a room, say at a party."),
                ],
                "media": [("img", "sh-photo.png", "")],
            },
            {
                "title": "The wiring",
                "layout": "wide",
                "blocks": [
                    ("p", "I played around with HTML and ASCII art based on some samples I saw, using Copilot on Visual Studio Code."),
                    ("p", "I also used an AI model to judge without bias – by withholding the chosen side from it, and refraining from influencing its metrics with my own biases."),
                ],
                "media": [
                    ("row", [("sh-pair-a.png", ""), ("sh-pair-b.png", "")], "the character looking sideways helped show facing and away as two ends of the shower pendulum", "native"),
                    ("img", "sh-shot-4.png", ""),
                ],
            },
            {
                "title": "Building for the room",
                "layout": "wide",
                "blocks": [
                    ("p", "2 sides of the debate were used to visually swing the showerhead in favor of the winning point so the character was either facing the shower or away from it at any time."),
                    ("p", "Early iterations showed too much text upfront and {~~was~>were~~} not direct in conveying who’s winning. Argument receipts and AI comments on each with points left a lot to read on the screen."),
                    ("p", "The goal was to get people riled up, take a side and get creative with their arguments about why they were right about which way to face in the shower."),
                    ("p", "I designed for how people interact with each other, with the screen as a supporting actor. This meant subtracting elements so it barely took a glance to figure out who’s in the lead."),
                ],
                "media": [
                    ("row", [("sh-shot-3.png", ""), ("sh-shot-2.png", "")]),
                    ("img", "sh-shot-1.png", ""),
                ],
            },
            {
                "title": "Designing for delight",
                "blocks": [
                    ("list", [
                        "Minimalist, bathroom-tiles inspired design",
                        "Handwritten typography to take the pressure off",
                        "Less to read, so people play more in the room.",
                    ]),
                    ("p", "As soon as players {~~scrolled~>scroll~~}, a looping ambient track with falling shower water starts playing."),
                    ("p", "A squeaky tap sound plays during a 3-5 sec delay when the verdict is fetched from the AI model. This creates a drumroll-like suspense and gets players even more hooked."),
                ],
                "media": [("img", "sh-frame.png", "")],
            },
            {
                "title": "Reflections",
                "blocks": [
                    ("p", "I learnt to explore emerging technology by watching how it changes interactions between people. The AI judge gave players something new to debate, not just a verdict."),
                    ("p", "I also learnt to design for mischief. Players wanted to outsmart the AI, so I gave it witty comebacks that made those attempts part of the fun."),
                ],
                "media": [
                    ("img", "sh-comeback-1.png", ""),
                    ("img", "sh-comeback-2.png", ""),
                ],
            },
        ],
    },
    # ------------------------------------------------------------------ 07
    {
        "slug": "text-tone-tax",
        "template": "text-tone-tax.html",
        "demo_url": "https://rheariri.github.io/text-tone-tax/",
        "demo_clipboard": True,
        "demo_link_label": "Open site in a new tab",
        "demo_link_above": True,
        "title": "Text tone tax",
        "full_title": "Text tone tax",
        "year": "2026",
        "thumb": "tt-final.png",
        "tags": ["voice & sound", "reading & language", "play"],
        "explore": "I’d like to test pitch curves inside real conversations: do readers actually hear the sarcasm the sender meant?",
        "lede": "A tool that uses technology and play to retain sarcasm and humor over text messages",
        "meta": [
            ("Duration", "1 week in Jul ‘26"),
            ("Type", "Personal"),
            ("Sector", "Communication"),
        ],
        "chapters": [
            {
                "title": "Context",
                "blocks": [
                    ("p", "Over text, my friends kept missing my sarcasm and jokes, and I'd end up the occasional villain in the group chat. I hated being misunderstood."),
                    ("p", "Voice intonation carries sarcasm, irony and playfulness so well, so I wanted to build a tool that takes your voice and plots the transcribed text along its pitch curve."),
                ],
                "media": [("img", "tt-output-wide.png", "")],
                "layout": "wide",
            },
            {
                "title": "Planning",
                "mods": [
                    ("mod", [
                        ("text", "1/6", None, [
                            ("checklist", [
                                (True, "A way to record voice - Device mic/voice recorder"),
                                (True, "Get the transcript"),
                                (False, "Extract pitch from voicenote"),
                                (False, "Draw pitch curves"),
                                (False, "Plot text on curves"),
                            ]),
                        ]),
                        ("text", "7/13", None, [("lead", "The hard part was going to be extracting the pitch and plotting text on it. My experiments started with checking that feasibility.")]),
                    ], "end"),
                    ("mod", [
                        ("fig", "1/5", "tt-exp-1.png", ""),
                        ("fig", "5/9", "tt-exp-2.png", ""),
                        ("fig", "9/13", "tt-exp-3.png", "Using real voice worked a bit too well - the pitch modulations were frequent and quivering, and the text quickly became unreadable"),
                    ]),
                ],
            },
            {
                "title": "The pipeline",
                "mods": [
                    ("mod", [
                        ("text", "1/5", None, [("p", "After a few rounds of back and forth reading, researching and iterating, I settled on the output produced by this pipeline:")]),
                        ("fig", "5/13", "tt-pipeline.png", ""),
                    ]),
                ],
            },
            {
                "title": "Making it readable",
                "layout": "wide",
                "blocks": [
                    ("p", "With the text extracted from a voice sample and {~~plot~>plotted~~} onto pitch curves, the next step was to make this an enjoyable and readable experience."),
                    ("p", "Experiments with typography, spacing, which elements to animate and how, letter rotation along pitch slopes, legibility, and visual styling:"),
                ],
                "media": [("img", "tt-type-grid.png", "")],
            },
            {
                "title": "Limitations and pivots",
                "mods": [
                    ("mod", [
                        ("text", "1/6", None, [
                            ("p", "I explored a range of integration options and found that neither WhatsApp nor iMessage (the most widely used messaging apps) lets third-party tools plug in directly."),
                            ("p", "That meant my original vision of embedding the {-- --}voice-to-pitch-curve feature inside a texting app {-- --}wasn't possible."),
                        ]),
                        ("text", "7/13", None, [
                            ("p", "Given these limitations, I kept the temporary panel of typography and curve controls I had built to find the right visual balance."),
                            ("p", "Users can experiment with it too – highly modulated phrases would need conservative spacing to be readable. Users then copy the wavy output image to their clipboard and send it to friends over text."),
                        ]),
                    ]),
                    ("mod", [
                        ("media", "7/13", [
                            ("row", [("tt-phone.png", ""), ("tt-panel.png", "")]),
                        ]),
                    ], "end"),
                ],
            },
            {
                "title": "Final output and learnings",
                "layout": "wide",
                "blocks": [
                    ("p", "I learnt to test the hardest part first - getting speech onto a pitch curve before refining how it looked and read. This gave me a working foundation to design around. I also learnt to adapt the idea without losing its intent. When direct messaging integration wasn’t possible, I shifted to a standalone tool where people could adjust and copy the output to share."),
                ],
                "media": [("img", "tt-final.png", "")],
            },
        ],
    },
    # ------------------------------------------------------------------ 08
    {
        "slug": "calder-mobiles",
        "title": "Calder mobiles",
        "full_title": "Calder mobiles",
        "year": "2026",
        "thumb": "mob-03.png",
        "tags": ["material behaviour", "learning by making", "balance & movement"],
        "explore": "I’d like to build a mobile at the scale of a room and pair it with light, so its balance shows up as moving shadows on the walls.",
        "lede": "I carry the principle behind making lamps into making mobiles. Capturing a moment of wonder – from learning how to {~~balancing~>balance~~} elements when constructing the mobile into the final form that enchants viewers in the room.",
        "demo_url": "https://player.vimeo.com/video/1255944540?app_id=122963",
        "meta": [
            ("Duration", "1 day in May ‘26"),
            ("Type", "Personal"),
            ("Sector", "Installation"),
        ],
        "chapters": [
            {
                "title": "Movement",
                "layout": "gallery",
                "blocks": [
                    ("p", "These structures that sway and rotate rhythmically in a gentle breeze evoke a sense of awe and playfulness within the space."),
                    ("p", "Materials used:"),
                    ("p", "Aluminium wire (20 gauge), paper, thread for hanging"),
                    ("p", "Making mobiles taught me to think at the scale of a room and design for movement, not just form. I learnt how weight, balance, and material choices work together to let a structure hold its shape while moving freely."),
                    ("video", "Video", "https://drive.google.com/file/d/1SZMJq_RIFo6kfGAp1ajRcqBBjuRYIhCq/view?usp=drive_link"),
                ],
                "media": [
                    ("cols", [
                        [("mob-01.png", "")],
                        [("mob-02.png", ""), ("mob-03.png", "")],
                    ]),
                ],
            },
        ],
    },
    # ------------------------------------------------------------------ 09
    {
        "slug": "photography",
        "template": "photography.html",
        "title": "Photography",
        "full_title": "Photography",
        "year": "—",
        "thumb": "photo-02.png",
        "tags": ["light & shadow", "attention & perception"],
        "explore": "I’d like to keep a field notebook of light from my travels: the edges, shadows and patterns that could become the next lamp.",
        "lede": "I photograph streets, people, and places on my travels {-- --}with a DSLR as a way of looking more closely at everyday life, and observing cultural stories, and the environments that shape them.",
        "meta": [],
        "layout": "gallery",
        # two rows, same order as the Figma slide; True = shown at 'Material Matters'
        "gallery": [
            [("photo-02.png", True), ("photo-01.png", True), ("photo-09.png", False), ("photo-08.png", False), ("photo-04.png", False)],
            [("photo-10.png", False), ("photo-05.png", False), ("photo-06.png", False), ("photo-03.png", False), ("photo-07.png", False)],
        ],
        "footnote": "* Displayed at the curated exhibition ‘Material Matters’ {-- --}at The Gujral Foundation, New Delhi - Nov 2026",
        "chapters": [],
    },
]
