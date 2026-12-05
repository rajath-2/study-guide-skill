---
name: study-guide
description: Use when the user asks to make exam notes, a study guide, or revision material from a folder of lecture slides, professor's notes, handouts, question banks or scanned pages, or asks to add newly dropped notes to an existing study guide. Produces one offline interactive HTML file with Explanation and Revision modes in the dark DIP study-guide style.
---

# Study guide from course materials

Turn a folder of course materials into **one self-contained, offline HTML study guide** that teaches each topic from first principles and prepares the user to write exam answers. The user's full requirements are in `references/requirements.md`. Read that file first, every time; it is the spec.

**Core principle:** the professor's material is the source of truth. Teach it, don't summarise it, and label everything you add yourself.

## Files in this skill

| Path | What it is |
|---|---|
| `references/requirements.md` | The user's prompt, verbatim. Every guide must meet all ten sections. |
| `references/components.md` | The HTML vocabulary the template styles: sections, boxes, tables, SVG, revision cards. |
| `assets/template.html` | The full shell: CSS (dark DIP palette plus light theme), header, sidebar TOC, search, Explanation/Revision tabs, progress tracking, print, mobile. Do not rewrite it. |
| `scripts/build.py` | Assembles part files into the template, numbers sections, and resolves `§@id` refs. |
| `scripts/check.py` | Static checks: duplicate ids, broken links, unbalanced tags, placeholders, missing check or exam blocks. |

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
guide/revise/00_howto.html, 10_u1.html …
```
- Write one unit per file, and expect large files. For a big syllabus, write the units in parallel with subagents. Give each one `references/components.md`, `references/requirements.md`, the sources for its unit, and the section-id prefix to use.
- Every major explain topic follows the progression in `references/components.md`: what, why, how, technical, worked example, exam-ready answer box, common mistakes, and a check block. Numericals show every intermediate step in the professor's method.
- Put an errata `box warn` wherever the professor's material is wrong. Show the correct version and what to write in the exam.
- The revision pane mirrors the units as concise cards and must be usable on its own.

**5. Build and check:**
```bash
python3 -I ~/.claude/skills/study-guide/scripts/build.py guide/ <materials-dir>/<Course>_Study_Guide.html
python3 -I ~/.claude/skills/study-guide/scripts/check.py <materials-dir>/<Course>_Study_Guide.html
```
Fix every ERROR. Treat each WARN as a gap to fill unless the section is legitimately different (the map or the exam strategy).

**6. Browser-test.** If playwright or Chromium is available (`ls ~/.cache/ms-playwright`), load the file, collect console errors, then:
- switch tabs, search, toggle the theme, mark a topic done;
- click a cross-mode link;
- at a 390px viewport, check `document.documentElement.scrollWidth <= innerWidth`;
- take screenshots of the diagram-heavy sections and **look at them** for overlapping labels.

If no browser is available, say so in the report.

**7. Report**, briefly: the output path, the topics covered, the errata found in the professor's material, what was skipped and why, and what was not verified.

## Updating an existing guide ("more notes were added")

- Keep the part files. If they are gone, edit the built HTML directly; the template parts are recognisable (`<div class="mode-pane" id="explain">` … `<!-- /explain -->`).
- Diff the folder listing against the sources already used, and read only the new files.
- Integrate new material into the existing sections first. Add new sections only for new topics, in syllabus order. Change SUPPLEMENTARY tags to PROFESSOR once professor material covers a topic.
- Add new question-bank questions to the QB map, and rebuild so the section numbers and `§@` refs stay consistent.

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
| Reusing a localStorage KEY from another guide | Pick a short, unique KEY per guide, otherwise progress and theme leak between guides. |
| Including out-of-portion topics because the files exist | Follow the portions, and list what you skipped. |
