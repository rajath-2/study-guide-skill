---
name: study-guide
description: Use when the user asks to make exam notes, a study guide, or revision material from a folder of lecture slides, professor's notes, handouts, question banks or scanned pages, or asks to add newly dropped notes to an existing study guide. Produces one offline interactive HTML file with Explanation, Concise and Revision modes in the dark DIP study-guide style.
---

# Study guide from course materials

Turn a folder of course materials into **one self-contained, offline HTML study guide** that teaches each topic from first principles and prepares the user to write exam answers. The user's full requirements are in `references/requirements.md`. Read that file first, every time; it is the spec.

**Core principle:** the professor's material is the source of truth. Teach it, don't summarise it, and label everything you add yourself.

## Files in this skill

| Path | What it is |
|---|---|
| `references/requirements.md` | The user's prompt, verbatim, plus the Concise-mode addendum. Every guide must meet all ten sections and the addendum. |
| `references/components.md` | The HTML vocabulary the template styles: sections, boxes, tables, SVG, the concise layout, revision cards. |
| `assets/template.html` | The full shell: CSS (dark DIP palette plus light theme), header, sidebar TOC, search, Explanation/Concise/Revision tabs, progress tracking, text highlighting (saved per section in localStorage), print, mobile. Do not rewrite it. |
| `scripts/build.py` | Assembles part files into the template, numbers sections (explain 0, 1, 2…; concise C1, C2…), and resolves `§@id` refs. |
| `scripts/check.py` | Static checks: duplicate ids, broken links, unbalanced tags, placeholders, missing check or exam blocks, text-form matrices, concise topics missing or laid out densely. |

## Workflow

**1. Inventory the materials.**
- List every file in the folder.
- Use the `pdf` / `pptx` / `docx` skills or `pdftotext` to read documents.
- For scans and handwritten pages, render the pages to images and **look at them**. Make contact sheets for long scans, then read the relevant pages at full size.
- Find the exam portions: the user may name them, or there may be a syllabus or portions image in the folder. Cover only what is in the portions. Note anything you skip, and say why.

**2. Map the sources before writing anything.** For every in-portion topic, record:
- which files cover it: slides, notes, handouts, question bank;
- what the professor's notation, terminology and solving method are;
- which question-bank questions it answers;
- **errata**: places where the notes contradict the slides or the textbook, or are simply wrong (bad truth tables, swapped converse and contrapositive, arithmetic slips). Check every worked numeric yourself, because handouts are often wrong.

**3. Plan the order.** Follow the syllabus's unit, chapter and topic order. Topics with no professor material are taught from the syllabus textbook and tagged SUPPLEMENTARY.

**4. Write part files** in a working dir outside the repo (the scratchpad):
```
guide/meta.json            {"TITLE":…, "KEY":"<short-unique-localStorage-prefix>", "SHORT_TITLE":…, "SUBTITLE":…,
                            "COURSE_LINE":…, "H1":…, "COVER_BLURB":…, "PROF_SOURCES":…, "SUP_SOURCES":…}
guide/explain/00_map.html  exam map: blocks, topics, sources, how to use, numericals to practise
guide/explain/10_u1.html … one file per unit
guide/explain/90_exam.html exam strategy + question-bank → section map (if a QB exists)
guide/concise/00_howto.html, 10_u1.html …  one file per unit, written after explain
guide/revise/00_howto.html, 10_u1.html …
```
- Write one unit per file, and expect large files.
- **Keep token use down.** Most of the cost is subagents reading whole textbooks and checking their own renders.
  - **Pre-extract sources once.** Before delegating, cut each unit's slide text, textbook section text (with `sed -n` on the `pdftotext` output) and notes into small files such as `scratchpad/src/u4_slides.txt` and `scratchpad/src/u4_book_3.4.txt`. Writers read only those excerpts, never the full textbook.
  - **Writers do not render or screenshot their SVGs.** They follow the label-spacing rules in components.md. Step 6 checks all the diagrams once.
  - **Use as few writers as possible, at most one per unit.** For 1–2 units, or under about 10 sections, write the guide yourself without subagents.
- When you do delegate, give each writer the paths to `references/components.md` and `references/requirements.md`, its excerpt files, the errata you have already verified, and its section-id prefix. Require a short final report.
- Every major explain topic follows the progression in `references/components.md`: what, why, how, technical, worked example, exam-ready answer box, common mistakes, and a check block. Numericals show every intermediate step in the professor's method.
- Put an errata `box warn` wherever the professor's material is wrong. Show the correct version and what to write in the exam.
- The revision pane mirrors the units as concise cards and must be usable on its own.

**4b. Write the Concise pane from the finished explain parts**, not from the raw sources. It is the middle depth: a normal explanation guide with every topic, diagram and worked example, minus the padding.
- **Coverage first, size second.** Every topic, subtopic, definition, list, classification, algorithm, diagram, worked numerical, errata and QB-relevant item in explain must survive. Cut wording, repetition, background narrative, quiz blocks and second examples that repeat the first. Expect about 55–65% of the explain word count; never cut content to hit a size.
- **Fixed layout per topic** (skeleton in components.md): Key idea box (1–2 plain sentences) → h3 sub-topics, each a one-line definition then bullets with one fact each → numbered lists for anything ordered → small tables for comparisons → diagrams beside the sub-topic they show → worked example as numbered steps with a bold result → exam answer as lead sentence + numbered points → common mistakes.
- Copy SVGs, `.mats` figures and Wumpus-style grids verbatim from explain, renaming every id with a `c-` prefix.
- **Delegating:** give each writer its unit's explain parts (pre-split into `scratchpad/src/uN_explain.html`), components.md, and this step. Tell them coverage beats size, and that they must check every h3 heading and bold term of the source against their output before finishing.
- **Verify coverage yourself afterwards.** Script it: for each explain section, extract h3 and `<b>` terms, and flag those whose words (minus stopwords) are under ~60% present in the concise twin; also compare the numbers. Most hits will be reworded labels; read the rest and add the real gaps back.

**5. Build and check:**
```bash
python3 -I ~/.claude/skills/study-guide/scripts/build.py guide/ <materials-dir>/<Course>_Study_Guide.html
python3 -I ~/.claude/skills/study-guide/scripts/check.py <materials-dir>/<Course>_Study_Guide.html
```
Fix every ERROR. Treat each WARN as a gap to fill (including "no concise twin" and long concise paragraphs) unless the section is legitimately different (the map or the exam strategy).

**6. Browser-test.** If playwright or Chromium is available (`ls ~/.cache/ms-playwright`), load the file, collect console errors, then run the checks below. If the Python `playwright` module is missing, use the bundled `chromium_headless_shell-*/…/chrome-headless-shell --headless --dump-dom` on a copy of the guide with an injected test script that writes its results into `document.title`.
- switch all three tabs, search, toggle the theme, mark a topic done;
- click a cross-mode link;
- at a 390px viewport, check `document.documentElement.scrollWidth <= innerWidth`;
- take screenshots of the diagram-heavy sections in both Explanation and Concise and **look at them** for overlapping labels. Hash links don't scroll reliably before a headless screenshot: inject a script that switches mode, hides every other section and scrolls to the target.

If no browser is available, say so in the report.

**7. Report**, briefly: the output path, the topics covered, the errata found in the professor's material, what was skipped and why, and what was not verified.

## Updating an existing guide ("more notes were added")

- Keep the part files. If they are gone, edit the built HTML directly; the template parts are recognisable (`<div class="mode-pane" id="explain">` … `<!-- /explain -->`).
- Diff the folder listing against the sources already used, and read only the new files.
- Integrate new material into the existing sections first. Add new sections only for new topics, in syllabus order. Change SUPPLEMENTARY tags to PROFESSOR once professor material covers a topic.
- Add new question-bank questions to the QB map, and rebuild so the section numbers and `§@` refs stay consistent.
- Update the matching Concise section (`c-<id>`) whenever an explain section changes, and add a Concise twin for every new topic.
- An older guide with no Concise pane: add the tab, pane and mode JS from the current template (`MODE_NAME`, `pane()`, and the three `closest(...)` mode lookups), then write the pane as in step 4b.

## Common mistakes

| Mistake | Fix |
|---|---|
| Summarising the slides as bullets | Teach from first principles. The guide replaces the lecture. |
| Silently "correcting" the professor's material | Flag it in an errata box: what the source says, what is correct, what to write. |
| Copying a handout's numeric answer without recomputing it | Recompute every numeric. Handouts are often wrong. |
| Using the textbook's notation where the professor's differs | Use the professor's notation and note the textbook's alongside it. |
| Hard-coding section numbers in prose | Write `§@section-id`; build.py resolves it. |
| Regex-renumbering refs and corrupting textbook refs like "§9.3" | Don't renumber. Use `§@id` only. |
| An unwrapped wide `<table>` or `<pre>` that overflows on mobile | Wrap tables in `.tbl`. Check scrollWidth at 390px. |
| Duplicate SVG marker ids across diagrams | Give each diagram unique ids; check.py catches duplicates. |
| Writing matrices as text like `[[a, b],[c, d]]`, or naming cells (a·p + e·r) without showing the grid | Use `.im` inline or a `.mats` figure with `.hl` cells (see components.md); check.py fails on text-form matrices. |
| Reusing a localStorage KEY from another guide | Pick a short, unique KEY per guide, otherwise progress and theme leak between guides. |
| Including out-of-portion topics because the files exist | Follow the portions, and list what you skipped. |
| A Concise pane of one-liners, or one trimmed to a byte target | Concise is a full explanation with diagrams and examples; trim words, never topics. |
| Concise topics as dense paragraphs packing several QB items | Key idea box, h3 per sub-topic, one fact per bullet, tables for comparisons. |
| Copying an explain SVG into Concise without renaming its marker ids | Prefix every id with `c-`; check.py flags duplicates. |
